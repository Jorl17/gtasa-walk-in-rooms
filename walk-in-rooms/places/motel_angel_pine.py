"""The U Get Inn motel of Angel Pine, as a motel that people walk into: a reception and seven guest rooms on two floors.

The building is 5.2 m deep and 22.7 m long, with four units on each floor, as the doors and windows painted on it show: one at
each end and two in the middle of the front. Every painted door is a real door and every painted window is a real window. The
rooms have the carpet, wallpaper and curtains of the motel room of the game (MOROOM), which stays in the game for the two motels
in Fort Carson.

All positions are in the frame of the building: -x is the front with the walkway, y runs along the building."""
import functools
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import looks
import pictures
import sets
import scene
import txd
from place import Place

# Making the small sizes of a texture is slow and the same every time, so each picture is compressed once for both runs of this file.
_encoded, _encode = {}, txd.encode


def _encode_once(name, picture):
    key = name, picture.size, picture.mode, picture.tobytes()
    if key not in _encoded:
        _encoded[key] = _encode(name, picture)
    return _encoded[key]


txd.encode, txd.ready = _encode_once, functools.lru_cache(None)(txd.ready)

p = Place('MotelAngelPine', 'cuntw_stwnmotel01', (-2189.5, -2252.8), 12380)
B = p.building
# The ground under the motel is a large model of the land whose origin is far away.
p.context += [t for t in scene.around(-2189.5, -2252.8, 250, height=60) if t.name == 'cs_landbit_49']

# ---------------------------------------------------------------------------------------------------- measures
OUT_W, OUT_E, OUT_S, OUT_N = -2.99, 2.21, -10.0, 12.73      # the outer faces of the building
XW, XE, YS, YN = -2.83, 2.05, -9.84, 12.57                  # the inner faces of the outer walls
WALLS_Y = (-4.32, 1.37, 7.05)                               # the middle of the three walls between the units
HALF = 0.06
UNITS = {'A': (YS, WALLS_Y[0] - HALF), 'B': (WALLS_Y[0] + HALF, WALLS_Y[1] - HALF),
         'C': (WALLS_Y[1] + HALF, WALLS_Y[2] - HALF), 'D': (WALLS_Y[2] + HALF, YN)}
FLOORS = (0.25, 2.76)                                       # above the ground, and just above the walkway upstairs
CEILINGS = (2.60, 5.15)
END_BATH = -6.35                                             # the outer face of the bathroom wall in an end unit
MIRROR = 2.74                                               # unit C is unit B seen in a mirror, and D is A: y -> MIRROR - y
# The painted windows, from the textures of the building: along each wall, and the height on the ground floor and upstairs.
WINDOWS = {
    'W': ([(-8.15, -7.05), (-6.39, -5.29), (-2.91, -0.69), (3.43, 5.65), (8.02, 9.13), (9.78, 10.89)], ((1.06, 2.14), (3.76, 4.84))),
    'E': ([(-8.11, -7.0), (-6.35, -5.24), (-2.43, -1.32), (-0.66, 0.44), (2.33, 3.44), (4.1, 5.21), (8.02, 9.13), (9.78, 10.89)],
          ((1.06, 2.14), (3.64, 4.81))),
    'S': ([(-1.72, 0.32)], ((1.05, 2.14), (3.75, 4.84))),
    'N': ([(-1.72, 0.32)], ((1.05, 2.14), (3.75, 4.84))),
}
FRAME_IN = 0.06                                             # the painted frame stays, so the hole is this much smaller
# The painted doors: which wall, from and to along it.
DOORS_PAINTED = {'A': ('S', 0.88, 1.92), 'B': ('W', -0.08, 1.05), 'C': ('W', 1.68, 2.82), 'D': ('N', 0.88, 1.92)}
PAINTED_TOP = (2.16, 4.86)
# wall -> (axis through the wall, outer face, inner face, the direction into the building)
SIDES = {'W': (0, OUT_W, XW, 1), 'E': (0, OUT_E, XE, -1), 'S': (1, OUT_S, YS, 1), 'N': (1, OUT_N, YN, -1)}


def local(*q):
    return p.world(q)[0]


def unit_of(wall, s0, s1):
    if wall in 'SN':
        return 'A' if wall == 'S' else 'D'
    return next(u for u, (a, b) in UNITS.items() if a < (s0 + s1) / 2 < b)


# ---------------------------------------------------------------------------------------------------- textures
for name, archive in (('carp20s', 'skuzzy_motelmain'), ('burglry_wall5', 'skuzzy_motelmain'), ('motel_bathfloor', 'skuzzy_motelmain'),
                      ('mp_cj_laminate1', 'skuzzy_motelmain'), ('motel_curt1', 'motel_skuzwin'), ('ab_curtain_shwr', 'sweets_bit2'),
                      ('cj_wood1', 'cj_beds'), ('cj_wood_dark', 'cj_tables'), ('cj_sheetmetal', 'genintint711_1'),
                      ('mp_apt1_ceiling', 'rybath'), ('tiletop', 'rybath'), 
                      ('gun_ceiling3', 'genintint711_1'), ('cj_pillowcase', 'cj_beds')):
    p.texture(name, like=(archive, name))
# The teal paint of the doors and window frames of the building, taken from its own texture.
p.texture('mo_teal', pictures.crop('cw_motel2cs_t', 'des_motelwall2', (0.78, 0.3, 0.9, 0.42), (64, 64)).convert('RGB'), plain=True)
sets.glass(p, 'mo_glass')
# A mirror: grey-blue with the light across it, in a metal edge. The mirror of the game that was here is only an empty frame.
mirror_picture = Image.new('RGB', (64, 64), (168, 188, 196))
ImageDraw.Draw(mirror_picture).polygon(((8, 63), (38, 0), (52, 0), (22, 63)), fill=(196, 214, 221))
ImageDraw.Draw(mirror_picture).rectangle((0, 0, 63, 63), outline=(92, 96, 100), width=3)
p.texture('mo_mirror', mirror_picture, plain=True)
p.texture('mo_concrete', like=('cw_motel2cs_t', 'upt_conc floorclean'))
p.texture('mo_sign', pictures.crop('cw_motel2cs_t', 'des_motelsigns2', size=(256, 256)).convert('RGB'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None):
    """texts: (y as a share of the height, text, letter height as a share, colour). Text stays inside a margin."""
    w, h = size
    picture = Image.new('RGB', size, background)
    d = ImageDraw.Draw(picture)
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=max(3, h // 30))
    margin = max(h // 20, max(3, h // 30) + 7 if border else 4, w // 20)
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while d.textlength(text, font=font(s)) > w - 2 * margin:
            s -= 1
        left, top, right, bottom = d.textbbox((w / 2, y * h), text, font=font(s), anchor='mm')
        assert left >= margin and right <= w - margin and top >= 4 and bottom <= h - 4, (name, text, 'runs over the border')
        d.text((w / 2, y * h), text, font=font(s), fill=colour, anchor='mm')
    noise = np.random.default_rng(len(name)).normal(0, 4, (h, w, 1))
    return p.texture(name, Image.fromarray(np.clip(np.asarray(picture) + noise, 0, 255).astype(np.uint8)))


CREAM, TEAL, INK, RED = (232, 224, 198), (52, 110, 118), (40, 34, 30), (158, 38, 30)
sign('mo_rates', (256, 256), CREAM, [(0.12, "ROOM RATES", .14, TEAL), (0.32, "Single ......... $19", .10, INK), (0.46, "Double ........ $26", .10, INK),
     (0.60, "By the week .. $99", .10, INK), (0.77, "Cash in advance", .09, INK), (0.89, "Check out by 11 A.M.", .09, INK)], border=TEAL)
sign('mo_office', (256, 64), TEAL, [(0.52, "OFFICE", .66, CREAM)], border=CREAM)
sign('mo_towels', (256, 128), CREAM, [(0.28, "TOWELS ARE COUNTED.", .2, RED), (0.56, "So are the pillows,", .17, INK),
     (0.79, "Mr. and Mrs. Smith.", .17, INK)], border=INK)
sign('mo_keys', (256, 64), (92, 64, 40), [(0.52, "ROOM KEYS", .56, CREAM)])
for n in range(1, 8):
    sign('mo_tag%d' % n, (32, 64), (196, 160, 70), [(0.6, str(n), .5, INK)])
sign('mo_dnd', (64, 128), RED, [(0.42, "DO NOT", .14, CREAM), (0.62, "DISTURB", .14, CREAM)])


# ---------------------------------------------------------------------------------------------------- building blocks
def rows_turn(degrees):
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


class Model:
    """Flat faces in the frame of the building, gathered for one model, with their collision."""

    def __init__(self):
        self.faces, self.solid = {}, col.Collision('new', 0)
        self.baked = []     # parts of models of the game, already in the frame of the building

    def face(self, points, facing, texture, uv, light=(178, 126), solid=False):
        points = np.asarray(points, float)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if np.dot(n, facing) < 0:
            points = points[::-1]
        self.faces.setdefault(texture, []).append((points, np.asarray(facing, float) / np.linalg.norm(facing), uv, light))
        if solid:
            self.collide(points)

    def collide(self, points, both=False):
        t = np.array([(0, k, k + 1) for k in range(1, len(points) - 1)])
        self.solid.add_faces(np.asarray(points, float), t, 4)
        if both:
            self.solid.add_faces(np.asarray(points, float), t[:, ::-1], 4)

    def rect(self, axis, at, low, high, facing, texture, uv=0.5, light=(178, 126), solid=False, fit=False):
        """A rectangle at the coordinate `at` of `axis`. low, high: the other two coordinates. uv: repeats per metre.
        fit: the texture fills it once, and reads correctly from the side that it faces."""
        a, b = [i for i in range(3) if i != axis]
        c = np.full((4, 3), at, float)
        c[:, a] = [low[0], high[0], high[0], low[0]]
        c[:, b] = [low[1], low[1], high[1], high[1]]
        f = np.zeros(3)
        f[axis] = facing
        if fit:
            u = (c[:, a] - low[0]) / (high[0] - low[0])
            v = (c[:, b] - low[1]) / (high[1] - low[1])
            if (axis == 1 and facing > 0) or (axis == 0 and facing < 0):
                u = 1 - u
            v = 1 - v
            table = {tuple(q.round(4)): (s, t) for q, s, t in zip(c, u, v)}
            mapping = lambda pts, table=table: np.array([table[tuple(q.round(4))] for q in pts])
        else:
            mapping = lambda pts, a=a, b=b, k=uv: np.stack([pts[:, a] * k, -pts[:, b] * k], 1)
        self.face(c, f, texture, mapping, light, solid)

    def box(self, low, high, texture, uv=1.0, light=(178, 126), solid=True):
        for axis in range(3):
            a, b = [i for i in range(3) if i != axis]
            for value, side in ((low[axis], -1), (high[axis], 1)):
                self.rect(axis, value, (low[a], low[b]), (high[a], high[b]), side, texture, uv, light, solid)

    def wall(self, axis, at, span, base, top, facing, texture, holes=()):
        """An upright wall at `at` of `axis`, from base to top, with holes (from, to, z from, z to). The wallpaper of the motel has
        its skirting at the bottom, so one repeat is as high as the wall."""
        side = 1 - axis
        along = sorted({span[0], span[1]} | {min(max(h[i], span[0]), span[1]) for h in holes for i in (0, 1)})
        up = sorted({base, top} | {min(max(h[i], base), top) for h in holes for i in (2, 3)})
        for s0, s1 in zip(along, along[1:]):
            for z0, z1 in zip(up, up[1:]):
                if any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                    continue
                c = np.full((4, 3), at, float)
                c[:, side] = [s0, s1, s1, s0]
                c[:, 2] = [z0, z0, z1, z1]
                f = np.zeros(3)
                f[axis] = facing
                self.face(c, f, texture, lambda pts, s=side: np.stack([pts[:, s] * 0.4, (top - pts[:, 2]) / (top - base)], 1))
                self.collide(c, both=True)

    def make(self, name):
        out = []
        for texture, group in self.faces.items():
            v, t, uvs, normals, day, night = [], [], [], [], [], []
            for points, facing, uv, light in group:
                base = len(v)
                v += list(points)
                uvs += list(uv(points))
                normals += [facing] * len(points)
                day += [(light[0], light[0], light[0] - 4, 255)] * len(points)
                night += [(light[1], light[1] - 6, light[1] - 16, 255)] * len(points)
                t += [(base, base + k, base + k + 1) for k in range(1, len(points) - 1)]
            out.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [dff.material(texture)], uvs, np.array(normals),
                                np.array(day, np.uint8), np.array(night, np.uint8)))
        return p.make([dff.merge(out + self.baked)], (0, 0, 0), self.solid, name=name)


# One model for the rooms and one for the furniture of both floors: the game draws each material of a model once, so few models
# cost less. The lists have one entry for each floor.
shells = [Model()] * 2      # walls, floors and ceilings
furn = [Model()] * 2        # furniture and papers
frames, glass = Model(), Model()


def wall_point(wall, s, z, depth):
    """A point at `s` along a wall and `depth` metres from its inner face into the room."""
    axis, _, inner, into = SIDES[wall]
    q = [0, 0, z]
    q[axis], q[1 - axis] = inner + into * depth, s
    return q


# ---------------------------------------------------------------------------------------------------- rooms
def windows_of(floor, unit):
    """(wall, from, to, z from, z to) of the painted windows of a unit."""
    return [(wall, s0, s1, *heights[floor]) for wall, (spans, heights) in WINDOWS.items() for s0, s1 in spans if unit_of(wall, s0, s1) == unit]


def hole(wall, s0, s1, z0, z1):
    return s0 + FRAME_IN, s1 - FRAME_IN, z0 + 0.05, z1 - 0.05


def door_centre(unit):
    wall, s0, s1 = DOORS_PAINTED[unit]
    return (s0 + s1) / 2


def door_hole(floor, unit):
    c, z = door_centre(unit), FLOORS[floor]
    return c - 0.445, c + 0.445, z, z + 2.07


def shell(floor, unit):
    m, z, top = shells[floor], FLOORS[floor], CEILINGS[floor]
    y0, y1 = UNITS[unit]
    holes = {w: [] for w in 'WESN'}
    for wall, s0, s1, z0, z1 in windows_of(floor, unit):
        holes[wall].append(hole(wall, s0, s1, z0, z1))
    holes[DOORS_PAINTED[unit][0]].append(door_hole(floor, unit))
    m.wall(0, XW, (y0, y1), z, top, 1, 'burglry_wall5', holes['W'])
    m.wall(0, XE, (y0, y1), z, top, -1, 'burglry_wall5', holes['E'])
    m.wall(1, y0, (XW, XE), z, top, 1, 'burglry_wall5', holes['S'] if unit == 'A' else [])
    m.wall(1, y1, (XW, XE), z, top, -1, 'burglry_wall5', holes['N'] if unit == 'D' else [])
    floor_texture = ('mp_cj_laminate1', 0.6) if (floor, unit) == (0, 'C') else ('carp20s', 0.55)
    m.rect(2, z, (XW, y0), (XE, y1), 1, floor_texture[0], floor_texture[1], solid=True)
    m.rect(2, top, (XW, y0), (XE, y1), -1, 'mp_apt1_ceiling', 0.5, light=(165, 122), solid=True)
    # A lamp on the ceiling.
    for y in ((y0 + y1) / 2,):
        m.box((-0.55, y - 0.2, top - 0.05), (-0.15, y + 0.2, top), 'gun_ceiling3', 2.0, light=(255, 235), solid=False)


def reveal(wall, s0, s1, z0, z1, texture, floor_texture):
    """The four faces inside a hole through an outer wall."""
    axis, outer, inner, _ = SIDES[wall]
    side = 1 - axis
    low, high = sorted((outer, inner))
    for s, f in ((s0, 1), (s1, -1)):
        frames.rect(side, s, (low, z0), (high, z1), f, texture, 1.0, solid=True)
    for z, f, t in ((z0, 1, floor_texture), (z1, -1, texture)):
        lo, hi = ((low, s0), (high, s1)) if axis == 0 else ((s0, low), (s1, high))
        frames.rect(2, z, lo, hi, f, t, 1.0, solid=True)


def window(floor, wall, s0, s1, z0, z1):
    axis, outer, inner, into = SIDES[wall]
    side = 1 - axis
    a, b, c, d = hole(wall, s0, s1, z0, z1)
    reveal(wall, a, b, c, d, 'mo_teal', 'cj_sheetmetal')
    at = outer + into * 0.05
    for f in (1, -1):
        glass.rect(axis, at, (a, c), (b, d), f, 'mo_glass', light=(200, 120), fit=True)
    q = np.full((4, 3), at, float)
    q[:, side] = [a, b, b, a]
    q[:, 2] = [c, c, d, d]
    glass.collide(q, both=True)
    # The bars between the panes, as on the painted windows.
    for k in range(1, 4 if s1 - s0 > 1.5 else 2):
        s = a + (b - a) * k / (4 if s1 - s0 > 1.5 else 2)
        low, high = [0, 0, c], [0, 0, d]
        low[side], high[side] = s - 0.02, s + 0.02
        low[axis], high[axis] = at - 0.015, at + 0.015
        frames.box(low, high, 'mo_teal', solid=False)


def drapes(floor, wall, s0, s1, z0, z1):
    """Two curtains, drawn aside, that cover the two sides of one window, with their rail. All sizes come from the window."""
    a, b, c, d = hole(wall, s0, s1, z0, z1)
    m = shells[floor]
    axis, _, inner, into = SIDES[wall]
    low, high = c - 0.22, d + 0.1
    for start in (a - 0.16, b - 0.12):
        folds = [(start + 0.28 * k / 4, 0.03 + 0.035 * (k % 2)) for k in range(5)]
        for (u0, d0), (u1, d1) in zip(folds, folds[1:]):
            q = np.array([wall_point(wall, u0, low, d0), wall_point(wall, u1, low, d1), wall_point(wall, u1, high, d1), wall_point(wall, u0, high, d0)])
            normal = np.zeros(3)
            normal[axis], normal[1 - axis] = into * (u1 - u0), -into * (d1 - d0) * into
            normal = np.cross(q[1] - q[0], q[3] - q[0])
            if normal[axis] * into < 0:
                normal = -normal
            uv = lambda pts, s=1 - axis: np.stack([(pts[:, s] - a) * 1.6, (high - pts[:, 2]) / (high - low)], 1)
            m.face(q, normal, 'motel_curt1', uv, (190, 135))
            m.face(q - normal / np.linalg.norm(normal) * 0.004, -normal, 'motel_curt1', uv, (150, 105))
    lo, hi = wall_point(wall, a - 0.18, high, 0.02), wall_point(wall, b + 0.18, high + 0.025, 0.05)
    m.box(np.minimum(lo, hi), np.maximum(lo, hi), 'cj_wood_dark', solid=False)


for level in (0, 1):
    for u in 'ABCD':
        shell(level, u)
        for w in windows_of(level, u):
            window(level, *w)
            drapes(level, *w)
        # The jambs of the door.
        wall = DOORS_PAINTED[u][0]
        a, b, c, d = door_hole(level, u)
        reveal(wall, a, b, c, d, 'mo_teal', 'mo_concrete')
        # The floor of the doorway overlaps the walkway a little, or the collision has a slot of 2 mm between the two.
        side, out_in = 1 - SIDES[wall][0], sorted((SIDES[wall][1] - SIDES[wall][3] * 0.02, SIDES[wall][1] + SIDES[wall][3] * 0.02))
        sill = np.array([[out_in[i], (a, b)[j], c] if side else [(a, b)[j], out_in[i], c] for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))])
        frames.collide(sill, both=True)
        # The painted door is wider than the real one. Teal strips make the frame of the real door from it.
        axis, outer, _, into = SIDES[wall]
        _, s0, s1 = DOORS_PAINTED[u]
        base = 0.0 if level == 0 else 2.711
        top = max(d, PAINTED_TOP[level]) + 0.05 if level == 0 else PAINTED_TOP[level]
        # They stand 16 mm behind the wall, so that nothing flickers. A lip along the edge of the hole closes the step to the wall.
        behind = outer + into * 0.016
        for low, high in (((s0 - 0.01, base), (a, top + 0.01)), ((b, base), (s1 + 0.01, top + 0.01)), ((a, d), (b, top + 0.01))):
            frames.rect(axis, behind, low, high, -into, 'mo_teal', 1.0, light=(160, 100))
        frames.rect(axis, behind, (a, base), (b, c), -into, 'mo_concrete', 1.0, light=(150, 90))     # the step up
        side, deep = 1 - axis, tuple(sorted((outer - into * 0.008, behind)))       # the wall is up to 4 mm before `outer`
        for at, facing in ((s0, 1), (s1, -1)):
            frames.rect(side, at, (deep[0], base), (deep[1], top), facing, 'mo_teal', 1.0, light=(160, 100))
        for at, facing in ((base, 1), (top, -1)):
            lo, hi = ((deep[0], s0), (deep[1], s1)) if axis == 0 else ((s0, deep[0]), (s1, deep[1]))
            frames.rect(2, at, lo, hi, facing, 'mo_concrete' if facing > 0 else 'mo_teal', 1.0, light=(160, 100))


# ---------------------------------------------------------------------------------------------------- furniture of the game
def bake(thing):
    """Put a model of the game into our furniture model, with its textures. Many copies of the same things then cost no more draw
    calls than one. It gets the same light as our own furniture."""
    name, archive = assets.models()[thing.number][:2]
    for part in thing.parts:
        for material in part.materials:
            texture = material['texture'].lower()
            if texture and texture not in txd.own.setdefault(p.archive, {}):
                p.texture(texture, like=(archive, texture))
        count = len(part.v)
        furn[0].baked.append(dff.Part(B.local(thing.world(part.v)), part.t, part.mat, part.materials, part.uv,
                                      np.asarray(part.normal) @ thing.rows @ B.rows.T,
                                      np.tile(np.array([190, 190, 186, 255], np.uint8), (count, 1)),
                                      np.tile(np.array([134, 128, 118, 255], np.uint8), (count, 1))))


def solid_box(low, high):
    """Collision for furniture: the six sides of a box."""
    for axis in range(3):
        a, b = [i for i in range(3) if i != axis]
        for value, side in ((low[axis], -1), (high[axis], 1)):
            q = np.full((4, 3), value, float)
            q[:, a], q[:, b] = [low[a], high[a], high[a], low[a]], [low[b], low[b], high[b], high[b]]
            n = np.cross(q[1] - q[0], q[2] - q[0])
            furn[0].collide(q if n[axis] * side > 0 else q[::-1])


def put(number, x, y, z, turn=0, solid=True):
    """A model of the game, with the middle of its plan at (x, y) and its lowest point at z. turn: counter-clockwise in the frame of
    the building."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), rows_turn(turn) @ B.rows, number=number)
    if number == VENDOR:
        thing.parts = thing.parts[1:]       # the first part is the broken form of the machine
    v = np.vstack([q.v for q in thing.parts]) @ rows_turn(turn)
    middle = (v.min(0) + v.max(0)) / 2
    thing.position = local(x - middle[0], y - middle[1], z - v[:, 2].min())
    size = v.max(0) - v.min(0)
    if solid:
        solid_box((x - size[0] / 2, y - size[1] / 2, z), (x + size[0] / 2, y + size[1] / 2, z + size[2]))
    if number == VENDOR:
        # A large model of its own, which the game draws from 100 m. The original would appear late through the windows. Its
        # collision is the box above.
        thing.collision = col.Collision('new', 0)
        p.model(thing, 'ar_motel_vendor')
        thing.archive = archive     # the textures stay those of the game
        p.room.append(thing)
    else:
        bake(thing)


VENDOR = 1776
LOOSE = {2813, 2894, 2841}    # books, magazines and the rug: no collision
BED = 1794                  # the same bed in every room, as in a motel


class Unit:
    """Places things in a unit, written for unit A or B, and mirrored for D or C."""

    def __init__(self, floor, name):
        self.floor, self.name, self.flip = floor, name, name in 'CD'
        self.z = FLOORS[floor]

    def y(self, y):
        return MIRROR - y if self.flip else y

    def turn(self, t):
        return 180 - t if self.flip else t

    def put(self, number, x, y, z=0.0, turn=0, **kw):
        return put(number, x, self.y(y), self.z + z, self.turn(turn), **kw)

    def box(self, x0, y0, z0, x1, y1, z1, texture, **kw):
        ys = sorted((self.y(y0), self.y(y1)))
        furn[self.floor].box((x0, ys[0], self.z + z0), (x1, ys[1], self.z + z1), texture, **kw)

    def bed(self, number, x, head, **kw):
        """A bed with its head end at y = head, its foot towards -y."""
        name, archive = assets.models()[number][:2]
        v = np.vstack([q.v for q in scene.Thing(name, archive, (0, 0, 0), np.eye(3), number=number).parts])
        return self.put(number, x, head - (v[:, 1].max() - v[:, 1].min()) / 2 - 0.02, 0.0, 0, **kw)

    def cabinet(self, x, y, turn=0, deep=0.77):
        """A low cupboard with two drawers, 0.77 m square and 0.75 m high. turn: 0 for drawers toward -y."""
        furn_cabinet(self.floor, x, self.y(y), self.turn(turn), deep)

    def paper(self, wall, s, z, width, height, texture, depth=0.012):
        """A flat paper on an inner wall. For wall W and E `s` is y, for N and S it is x."""
        if wall in 'WE':
            s = self.y(s)
        elif self.flip:
            wall = {'S': 'N', 'N': 'S'}[wall]
        axis, _, inner, into = SIDES[wall]
        furn[self.floor].rect(axis, inner + into * depth, (s - width / 2, self.z + z - height / 2), (s + width / 2, self.z + z + height / 2),
                              into, texture, fit=True, light=(200, 140))


def furn_cabinet(floor, x, y, turn, deep=0.77):
    z = FLOORS[floor]
    m = furn[floor]
    half = np.abs(rows_turn(turn).T @ np.array([0.385, deep / 2, 0.0]))
    m.box((x - half[0], y - half[1], z), (x + half[0], y + half[1], z + 0.75), 'cj_wood1', 1.0)
    fx, fy = (rows_turn(turn).T @ np.array([0.0, -1.0, 0.0]))[:2].round()      # the way the drawers face
    axis = 0 if fx else 1
    side, middle = (fx, y) if fx else (fy, x)
    front = (x if fx else y) + side * (deep / 2 + 0.003)
    for low in (0.08, 0.42):
        m.rect(axis, front, (middle - 0.34, z + low), (middle + 0.34, z + low + 0.27), side, 'cj_wood1', 1.3, light=(198, 140))
        m.rect(axis, front + side * 0.004, (middle - 0.08, z + low + 0.19), (middle + 0.08, z + low + 0.22), side, 'cj_wood_dark', 1.0)


def card(floor, axis, at, facing, s, z, width, height, texture):
    """A flat paper at any place, facing -1 or 1 along the axis."""
    furn[floor].rect(axis, at, (s - width / 2, z - height / 2), (s + width / 2, z + height / 2), facing, texture, fit=True, light=(200, 140))


def shower(u, x0, x1, y0, y1, curtain, head=1):
    """A tray from (x0, y0) to (x1, y1), and at `curtain` a rail with a curtain that is half open. head: 1 when the wall with the head is the
    east one, -1 for the west one."""
    z = u.z
    u.box(x0, y0, 0.0, x1, y1, 0.08, 'tiletop', solid=False)

    def piece(low, high, faces, solid=False):
        """A metal part of the shower. faces: the sides that people can see, of 'xXyYzZ' (small letter for the low side)."""
        ys = sorted((u.y(low[1]), u.y(high[1])))
        low, high = (low[0], ys[0], z + low[2]), (high[0], ys[1], z + high[2])
        for face in faces:
            axis, upper = 'xyz'.index(face.lower()), face.isupper()
            a, b = [i for i in range(3) if i != axis]
            furn[u.floor].rect(axis, (high if upper else low)[axis], (low[a], low[b]), (high[a], high[b]), 1 if upper else -1,
                               'cj_sheetmetal', solid=solid)

    piece((x0, curtain - 0.015, 1.95), (x1, curtain + 0.015, 1.98), 'yYz')  # the rail of the curtain
    length = (x1 - x0) * 0.6
    start, wall = (x1 - length, x1) if head > 0 else (x0, x0)
    step = length / 5
    for k in range(5):
        a, b = start + k * step, start + (k + 1) * step
        d0, d1 = curtain - 0.03 * (k % 2), curtain - 0.03 * ((k + 1) % 2)
        q = np.array([(a, u.y(d0), z + 0.12), (b, u.y(d1), z + 0.12), (b, u.y(d1), z + 1.95), (a, u.y(d0), z + 1.95)])
        n = np.cross(q[1] - q[0], q[3] - q[0])
        for way in (n, -n):
            furn[u.floor].face(q, way, 'ab_curtain_shwr', lambda pts: np.stack([pts[:, 0] * 2, (z + 1.95 - pts[:, 2]) / 1.83], 1), (195, 140))
    furn[u.floor].collide(np.array([(start, u.y(curtain), z), (start + length, u.y(curtain), z), (start + length, u.y(curtain), z + 1.9),
                                    (start, u.y(curtain), z + 1.9)]), both=True)
    middle = (y0 + y1) / 2
    front, sides = 'x' if head > 0 else 'X', 'yY'

    def fitting(out0, out1, y_, wide, z0, z1, faces, solid=False):
        """A part out0 to out1 metres in front of the wall with the head, y_ beside the middle."""
        xs = sorted((wall - head * out0, wall - head * out1))
        piece((xs[0], middle + y_ - wide / 2, z0), (xs[1], middle + y_ + wide / 2, z1), faces, solid)

    fitting(0.0, 0.05, 0.0, 0.04, 0.9, 2.0, front + sides, True)  # the pipe
    fitting(0.0, 0.23, 0.0, 0.1, 1.98, 2.03, front + sides + 'Z', True)  # its arm
    fitting(0.14, 0.32, 0.0, 0.18, 1.915, 1.98, front + sides + 'z')  # the head, under the end of the arm
    for side in (-0.14, 0.14):  # two taps, each a flat cross a little in front of the wall
        fitting(0.0, 0.03, side, 0.13, 1.084, 1.116, front)
        fitting(0.0, 0.031, side, 0.032, 1.035, 1.165, front)


def bathroom_b(u):
    """The bathroom in the back corner of a middle unit (written for B): walls, shower, toilet, sink and mirror."""
    z, top = u.z, CEILINGS[u.floor]
    m = shells[u.floor]
    north, west = -2.35, 0.05        # outer faces of its two walls
    door = (0.2, 1.09)
    wy = sorted((u.y(north - 0.1), u.y(north)))
    for at, facing in ((wy[0], -1), (wy[1], 1)):
        m.wall(1, at, (west, XE), z, top, facing, 'burglry_wall5', [(*door, z, z + 2.07)])
    span = sorted((u.y(UNITS['B'][0]), u.y(north)))
    m.wall(0, west, span, z, top, -1, 'burglry_wall5')
    m.wall(0, west + 0.1, span, z, top, 1, 'tiletop')
    # Tiles inside, over the wallpaper of the unit.
    inside = sorted((u.y(UNITS['B'][0]), u.y(north - 0.1)))
    for axis, at, lo, hi, f in ((1, u.y(UNITS['B'][0] + 0.004), (west + 0.1, z), (XE, z + 2.0), -1 if u.flip else 1),
                                (0, XE - 0.004, (inside[0], z), (inside[1], z + 2.0), -1)):
        m.rect(axis, at, lo, hi, f, 'tiletop', 1.0)
    m.rect(1, u.y(north - 0.104), (west + 0.1, z), (door[0], z + 2.0), 1 if u.flip else -1, 'tiletop', 1.0)
    m.rect(1, u.y(north - 0.104), (door[1], z), (XE, z + 2.0), 1 if u.flip else -1, 'tiletop', 1.0)
    m.rect(2, z + 0.004, (west + 0.1, inside[0]), (XE, inside[1]), 1, 'motel_bathfloor', 1.2)
    # The frame of the doorway.
    for x, f in ((door[0], 1), (door[1], -1)):
        m.rect(0, x, (wy[0], z), (wy[1], z + 2.07), f, 'cj_wood1', 1.0, solid=True)
    m.rect(2, z + 2.07, (door[0], wy[0]), (door[1], wy[1]), -1, 'cj_wood1', 1.0)
    # Shower in the east end; toilet and basin at the south end, so that there is room inside the door.
    shower(u, 1.3, XE, -4.26, -3.5, -3.51)
    u.put(2514, 0.99, -3.97, 0.0, 180)
    u.put(2523, west + 0.1 + 0.3, -3.92, 0.0, 90)
    my = u.y(-3.92)
    furn[u.floor].rect(0, west + 0.112, (my - 0.28, z + 1.2), (my + 0.28, z + 1.85), 1, 'mo_mirror', light=(215, 160), fit=True)


def bathroom_a(u):
    """The bathroom of an end unit (written for A): in the middle of the wall to the next unit, so that it crosses no window."""
    z, top, m = u.z, CEILINGS[u.floor], shells[u.floor]
    west, east, south = -1.25, 1.05, END_BATH   # outer faces of its three walls
    door = (-5.635, -4.745)
    far = UNITS['A'][1]
    span = sorted((u.y(south), u.y(far)))
    holes = [(*sorted((u.y(door[0]), u.y(door[1]))), z, z + 2.07)]
    m.wall(0, west, span, z, top, -1, 'burglry_wall5')
    m.wall(0, west + 0.1, span, z, top, 1, 'tiletop')
    m.wall(0, east, span, z, top, 1, 'burglry_wall5', holes)
    m.wall(0, east - 0.1, span, z, top, -1, 'tiletop', holes)
    m.wall(1, u.y(south), (west, east), z, top, 1 if u.flip else -1, 'burglry_wall5')
    m.wall(1, u.y(south + 0.1), (west + 0.1, east - 0.1), z, top, -1 if u.flip else 1, 'tiletop')
    m.rect(1, u.y(far - 0.004), (west + 0.1, z), (east - 0.1, z + 2.0), 1 if u.flip else -1, 'tiletop', 1.0)
    inner = sorted((u.y(south + 0.1), u.y(far)))
    m.rect(2, z + 0.004, (west + 0.1, inner[0]), (east - 0.1, inner[1]), 1, 'motel_bathfloor', 1.2)
    for y, f in ((door[0], 1), (door[1], -1)):
        m.rect(1, u.y(y), (east - 0.1, z), (east, z + 2.07), -f if u.flip else f, 'cj_wood1', 1.0, solid=True)
    ys = sorted((u.y(door[0]), u.y(door[1])))
    m.rect(2, z + 2.07, (east - 0.1, ys[0]), (east, ys[1]), -1, 'cj_wood1', 1.0)
    # Shower in the far corner behind a curtain, toilet on the west wall and basin on the south wall.
    shower(u, west + 0.1, -0.3, -5.15, far, -5.16, head=-1)
    u.put(2514, west + 0.1 + 0.3, -5.9, 0.0, 90)
    u.put(2523, 0.05, south + 0.1 + 0.29, 0.0, 180)
    my = u.y(south + 0.112)
    furn[u.floor].rect(1, my, (-0.22, z + 1.2), (0.32, z + 1.85), -1 if u.flip else 1, 'mo_mirror', light=(215, 160), fit=True)


def lamp(u, x, y, z):
    """A table lamp: a foot, a stem and a shade that is wider at the bottom."""
    u.box(x - 0.07, y - 0.07, z, x + 0.07, y + 0.07, z + 0.03, 'cj_wood_dark')
    u.box(x - 0.015, y - 0.015, z + 0.03, x + 0.015, y + 0.015, z + 0.24, 'cj_wood_dark', solid=False)
    m, zz = furn[u.floor], u.z + z
    low = [(x + dx * 0.15, u.y(y) + dy * 0.15, zz + 0.2) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    high = [(x + dx * 0.09, u.y(y) + dy * 0.09, zz + 0.43) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i, out in enumerate(((0, -1, 0.26), (1, 0, 0.26), (0, 1, 0.26), (-1, 0, 0.26))):
        side = [low[i], low[(i + 1) % 4], high[(i + 1) % 4], high[i]]
        m.face(side, out, 'cj_pillowcase', lambda pts, k=i % 2: np.stack([pts[:, k] * 2, pts[:, 2] * 2], 1), (255, 215), solid=True)
    m.face(high, (0, 0, 1), 'cj_pillowcase', lambda pts: pts[:, :2] * 2, (240, 200), solid=True)


def telephone(u, x, y, z):
    """A desk telephone with a handset and its curly cord."""
    u.box(x - 0.09, y - 0.11, z, x + 0.09, y + 0.11, z + 0.06, 'cj_wood_dark', solid=True, light=(90, 60))
    u.box(x - 0.11, y - 0.12, z + 0.08, x - 0.05, y + 0.12, z + 0.12, 'cj_wood_dark', solid=True, light=(70, 45))
    for k in (-0.11, 0.08):
        u.box(x - 0.11, y + k, z + 0.06, x - 0.05, y + k + 0.03, z + 0.08, 'cj_wood_dark', solid=True, light=(70, 45))
    for k in range(5):
        u.box(x - 0.09, y - 0.13 - k * 0.022, z + 0.005 + 0.008 * (k % 2), x - 0.075, y - 0.118 - k * 0.022, z + 0.02 + 0.008 * (k % 2),
              'cj_wood_dark', solid=False, light=(60, 40))


# ---------------------------------------------------------------------------------------------------- the middle units (B and, mirrored, C upstairs)
def middle_room(floor, name, bed, tv=2316, extra=()):
    u = Unit(floor, name)
    bathroom_b(u)
    # The bed with its head on the wall to the next unit, a night table beside it, and a lamp on the table.
    u.bed(bed, -0.7, UNITS['B'][1])
    u.cabinet(0.72, 0.91)
    telephone(u, 0.78, 0.9, 0.76)
    lamp(u, 0.58, 1.08, 0.75)
    # The television on a low cupboard at the foot of the bed.
    u.cabinet(-0.85, -3.86, 180)
    u.put(tv, -0.85, -3.88, 0.75, 180)
    u.paper('W', -3.6, 1.55, 0.02, 0.02, 'cj_wood_dark')
    for number, x, y, z, turn in extra:
        u.put(number, x, y, z, turn, solid=number not in LOOSE)


# ---------------------------------------------------------------------------------------------------- the end units (A and, mirrored, D)
def end_room(floor, name, bed, tv=2316, extra=()):
    u = Unit(floor, name)
    bathroom_a(u)
    # The bed with its head on the wall of the bathroom.
    u.bed(bed, -0.31, END_BATH)
    u.cabinet(-1.95, -6.7)
    lamp(u, -2.05, -6.55, 0.75)
    telephone(u, -1.8, -6.8, 0.76)
    # The television on a cupboard between the window and the door.
    u.cabinet(1.77, -8.5, -90, deep=0.54)
    u.put(tv, 1.75, -8.5, 0.75, -90)
    for number, x, y, z, turn in extra:
        u.put(number, x, y, z, turn, solid=number not in LOOSE)


# Ground floor: A and D are guest rooms at the ends, B is the guest room beside the office.
end_room(0, 'A', BED)
middle_room(0, 'B', BED, extra=((1729, -2.25, -3.55, 0.0, 135), (2841, -1.9, -2.3, 0.01, 90)))
end_room(0, 'D', BED, tv=2316, extra=((1210, -2.55, -9.45, 0.02, 30),))
# Upstairs: four more guest rooms, each with its own bed and things.
end_room(1, 'A', BED, tv=2316)
middle_room(1, 'B', BED, tv=2316, extra=((1729, -2.25, -3.55, -0.02, 135),))
middle_room(1, 'C', BED, tv=2316, extra=((1729, -2.25, -3.55, -0.02, 135), (2813, 0.72, 0.55, 0.77, 0)))
end_room(1, 'D', BED)

# A picture of the game over each bed, on the wall of the bathroom or of the next unit.
for level in (0, 1):
    for u in 'AD':
        Unit(level, u).put(2267, -0.31, END_BATH - 0.04, 1.3, 0, solid=False)
for level, u in ((0, 'B'), (1, 'B'), (1, 'C')):
    Unit(level, u).put(2267, -0.9, UNITS['B'][1] - 0.04, 1.3, 0, solid=False)

# ---------------------------------------------------------------------------------------------------- what tells who sleeps in three rooms
# Room 2: the man who watches television has been here for a while. A row of empty bottles beside his chair.
p.texture('mo_bottle', Image.new('RGB', (8, 8), (58, 88, 44)), plain=True)


def bottle(floor, x, y, z):
    m = furn[floor]
    for half, low, high in ((0.035, 0.0, 0.18), (0.014, 0.18, 0.26)):
        m.box((x - half, y - half, z + low), (x + half, y + half, z + high), 'mo_bottle', 2.0, light=(190, 130), solid=False)


for k in range(5):
    bottle(0, -1.66 + k * 0.1, -4.12 + 0.02 * (k % 2), FLOORS[0])
# Room 5: somebody plans a drive. The map of the game lies open on the bed, with the way to San Fierro in red.
road_map = pictures.state_map((-2900, -2900), (-1200, 600), (512, 1024))
route = [(222, 878), (112, 832), (44, 742), (10, 640), (8, 430), (42, 300), (110, 266), (152, 190), (150, 110)]
pen = ImageDraw.Draw(road_map)
pen.line(route, fill=(200, 24, 24), width=12, joint='curve')
pen.ellipse((128, 88, 172, 132), outline=(200, 24, 24), width=10)
for x in (170, 340):
    pen.line((x, 0, x, 1023), fill=(226, 220, 204), width=3)         # the folds of the paper
pen.line((0, 512, 511, 512), fill=(226, 220, 204), width=3)
p.texture('mo_map', road_map.resize((256, 512), Image.LANCZOS))
furn[1].rect(2, FLOORS[1] + 0.735, (-0.62, -0.62), (-0.2, 0.22), 1, 'mo_map', light=(205, 145), fit=True)
# Room 7: a traveller who has not unpacked. A leather suitcase with two straps and a handle, beside the bed.
p.texture('mo_leather', Image.new('RGB', (8, 8), (112, 66, 38)), plain=True)
case = Unit(1, 'D')
case.box(-2.62, -8.75, 0.0, -2.36, -8.05, 0.46, 'mo_leather')
for y in (-8.62, -8.21):
    case.box(-2.63, y, 0.0, -2.35, y + 0.04, 0.465, 'cj_wood_dark', solid=False)
for y in (-8.48, -8.36):
    case.box(-2.5, y, 0.46, -2.47, y + 0.03, 0.51, 'cj_wood_dark', solid=False)
case.box(-2.5, -8.48, 0.51, -2.47, -8.33, 0.535, 'cj_wood_dark', solid=False)

# ---------------------------------------------------------------------------------------------------- the office (unit C, ground floor)
Z = FLOORS[0]
office, ours = Unit(0, 'C'), furn[0]
c0, c1 = UNITS['C']
# The counter along the room, facing the door. The way behind it is at its south end.
ours.box((0.35, 3.15, Z), (0.8, c1, Z + 1.0), 'mp_cj_laminate1', 0.9)
ours.box((0.26, 3.08, Z + 1.0), (0.86, c1, Z + 1.06), 'cj_wood_dark', 1.0, light=(200, 140))
put(2369, 0.6, 4.55, Z + 1.06, -90)                  # the register, with its keys to the clerk
put(2894, 0.55, 5.35, Z + 1.065, -90, solid=False)   # the guest book
telephone(Unit(0, 'A'), 0.62, 3.6, 0.0 + 1.06)
put(2813, 0.55, 6.6, Z + 1.06, 20, solid=False)
# The key board behind the clerk: a board, two rows of hooks, and a tag with its number on each.
BY = 6.15
ours.box((XE - 0.035, BY - 0.55, Z + 1.15), (XE, BY + 0.55, Z + 2.05), 'cj_wood1', 1.0, solid=False)
card(0, 0, XE - 0.037, -1, BY, Z + 1.94, 0.7, 0.16, 'mo_keys')
for n in range(1, 8):
    column, row = (n - 1) % 4, (n - 1) // 4
    y, zz = BY + 0.36 - column * 0.24, Z + 1.72 - row * 0.32
    ours.box((XE - 0.065, y - 0.008, zz), (XE - 0.035, y + 0.008, zz + 0.016), 'cj_sheetmetal', 1.0, solid=False)
    if n != 2:   # the key of room 2 is with its guest
        ours.box((XE - 0.058, y - 0.004, zz - 0.07), (XE - 0.05, y + 0.004, zz), 'cj_sheetmetal', 1.0, solid=False)
        card(0, 0, XE - 0.06, -1, y, zz - 0.13, 0.065, 0.13, 'mo_tag%d' % n)
# The clerk's side: a filing cabinet and a small television.
put(2197, 1.51, 1.8, Z, -90)
put(2316, 1.62, 1.8, Z + 1.68, -90)
# Coffee for the guests, a drinks machine and two armchairs.
put(VENDOR, -1.2, 1.85, Z, 180)
ours.box((-0.45, c0, Z), (0.3, c0 + 0.5, Z + 0.8), 'cj_wood1', 1.0)
put(2500, -0.1, c0 + 0.27, Z + 0.8, 180, solid=False)
put(1729, -2.0, 6.3, Z, 0)
put(1729, -0.55, 6.3, Z, 0)
# Papers: the sign of the motel and pictures over the armchairs, the rates behind the counter.
card(0, 1, c1 - 0.012, -1, -1.3, Z + 1.75, 0.8, 0.8, 'mo_sign')
card(0, 1, c1 - 0.012, -1, 1.45, Z + 1.78, 0.62, 0.62, 'mo_rates')
card(0, 1, c0 + 0.012, 1, -0.1, Z + 1.65, 0.6, 0.3, 'mo_towels')

# ---------------------------------------------------------------------------------------------------- the sign in the office window
# The kit cannot hang a sign on an outer wall (its checks take it for a thing that sticks out of the building), so it is in the window.
card(0, 0, OUT_W + 0.07, -1, 3.98, Z + 1.17, 0.7, 0.175, 'mo_office')
card(0, 0, OUT_W + 0.074, 1, 3.98, Z + 1.17, 0.7, 0.175, 'mo_office')

shell_thing = shells[0].make('ar_motel_shell')
furn_thing = furn[0].make('ar_motel_furn')
frame_thing = frames.make('ar_motel_frames')
glass_thing = glass.make('ar_motel_glass')
glass_thing.flags = 0x200004            # seen from both sides, and drawn last

# ---------------------------------------------------------------------------------------------------- doors
# Outer doors: wood with a lever handle. The office has a glass door. Each opens into its room.
for level in (0, 1):
    z = FLOORS[level]
    for u in 'ABCD':
        style = 'shop_narrow' if (level, u) == (0, 'C') else 'office'
        c = door_centre(u)
        if u == 'B':
            p.door(style, (OUT_W + 0.08, c + 0.475, z), -90)
        elif u == 'C':
            p.door(style, (OUT_W + 0.08, c - 0.475, z), 90)
        elif u == 'A':
            p.door(style, (c + 0.475, OUT_S + 0.08, z), 180)
        else:
            p.door(style, (c + 0.475, OUT_N - 0.08, z), 180)
# Bathroom doors open into the room.
for level, u in ((0, 'B'), (1, 'B'), (1, 'C')):
    unit = Unit(level, u)
    p.door('office', (1.12, unit.y(-2.40), FLOORS[level]), 180)
for level in (0, 1):
    for u in 'AD':
        unit = Unit(level, u)
        p.door('office', (1.0, unit.y(-4.715), FLOORS[level]), 90 if unit.flip else -90)

# ---------------------------------------------------------------------------------------------------- the building
OPENINGS = []       # (axis, low, high) of every hole through an outer wall
for level in (0, 1):
    for u in 'ABCD':
        for w in windows_of(level, u):
            a, b, c, d = hole(*w)
            OPENINGS.append((w[0], a, b, c, d, False))
        wall, s0, s1 = DOORS_PAINTED[u]
        base = 0.0 if level == 0 else 2.711
        top = max(door_hole(level, u)[3], PAINTED_TOP[level]) + 0.05 if level == 0 else PAINTED_TOP[level]
        OPENINGS.append((wall, s0, s1, base, top, True))


def through(wall, s0, s1, z0, z1, deep=0.1):
    axis, outer, _, _ = SIDES[wall]
    low, high = [0, 0, z0], [0, 0, z1]
    low[1 - axis], high[1 - axis] = s0, s1
    low[axis], high[axis] = outer - deep, outer + deep
    return tuple(low), tuple(high)


parts = []
for q in B.parts:
    q = cut.part(q, (XW + 0.02, YS + 0.02, -0.05), (XE - 0.02, YN - 0.02, 5.18))
    for wall, s0, s1, z0, z1, door in OPENINGS:
        q = cut.part(q, *through(wall, s0, s1, z0, z1))
    parts.append(q)
solid = B.collision
# The inside of the building is one solid box. The rooms have their own floors and walls.
for low, high in (((XW, YS, -0.05), (XE, YN, 5.2)),):
    solid = cut.collision(solid, low, high)
for level in (0, 1):
    for u in 'ABCD':
        a, b, c, d = door_hole(level, u)
        solid = cut.collision(solid, *through(DOORS_PAINTED[u][0], a, b, c if level else -0.05, d, 0.2))
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------- shop, teleport, zone
p.remove_door('MOROOM', -2193.423, -2254.219)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))


def turned_box(x0, y0, x1, y1, z0, z1):
    """A box for [Indoor.]: straight sides around its middle, then turned by Rotation."""
    q = local((x0 + x1) / 2, (y0 + y1) / 2, 0)
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (q[0] - (x1 - x0) / 2, q[1] - (y1 - y0) / 2, B.position[2] + z0,
                                               q[0] + (x1 - x0) / 2, q[1] + (y1 - y0) / 2, B.position[2] + z1)


def heading(dx, dy):
    """The way a person looks in the game, for a direction in the building."""
    x, y = (local(dx, dy, 0) - local(0, 0, 0))[:2]
    return round(math.degrees(math.atan2(-x, y))) % 360


def at(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z))


# Guests arrive one at a time, along the walkway, and pay at the counter. The clerk stands behind it.
CLERK = (1.3, 4.55)
NODES = [(-4.0, 2.25), (-2.2, 2.25), (-1.3, 3.3), (-0.2, 4.55), (-1.2, 3.0)]
LINKS = [(1, 2), (2, 3), (3, 4), (2, 5), (5, 3)]
SPOTS = [(5, (-0.3, -1)), (3, (0, 1))]
EXITS = [(-4.0, -10.6), (-4.0, 13.3)]        # both ends of the walkway, out of sight of the office
# People who are there already: a guest who waits in the office, one who watches television in room 2, and one who smokes on the
# walkway upstairs. (model, x, y, floor height, direction, animation)
CROWD = [(23, -0.55, 6.15, Z, (0, -1), 'INT_OFFICE, OFF_Sit_Drink'),
         (32, -2.15, -3.45, Z, (0.85, -0.5), 'INT_OFFICE, OFF_Sit_Watch'),
         (133, -3.35, -2.2, 2.71, (-1, 0), 'SMOKING, M_smklean_loop')]
box = turned_box(XW - 0.2, YS - 0.2, XE + 0.2, YN + 0.2, -0.3, CEILINGS[1] + 0.2)
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.MotelAngelPine]
Box=%s
Rotation=%.3f
Name=MOROOM
Audio=Motel1
Sky=4
Windows=1

[Shop.MotelAngelPine]
Center=%s
Radius=50
PickRadius=30
Max=1
Interval=40,90
Clerk=57, %s, %d
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %d
''' % (box, ANGLE % 360, at(-1.0, 3.0, Z + 1.0), at(*CLERK, Z + 1.0), heading(-1, 0), at(*EXITS[0], 1.1), at(*EXITS[1], 1.1),
       '\n'.join('Node%d=%s' % (i + 1, at(*n, Z + 1.0)) for i, n in enumerate(NODES)), ','.join('%d-%d' % k for k in LINKS),
       '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)), heading(1, 0))
p.ini += '\n[Crowd.MotelAngelPine]\nCenter=%s\nRadius=45\n' % at(-1.0, 1.4, Z + 1.0) + ''.join(
    'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, model, at(x, y, z + 0.02), heading(*d), i + 1, anim)
    for i, (model, x, y, z, d, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- what must work
p.street = local(-5.5, 2.25, 0.6)
for wall, s0, s1, z0, z1, door in OPENINGS:
    axis, outer, inner, _ = SIDES[wall]
    if door:
        continue
    low, high = [0, 0, z0], [0, 0, z1]
    low[1 - axis], high[1 - axis] = s0, s1
    low[axis], high[axis] = sorted((outer, inner))
    p.opening(tuple(low), tuple(high), axis)
for level in (0, 1):
    for u in 'ABCD':
        axis, outer, inner, _ = SIDES[DOORS_PAINTED[u][0]]
        a, b, c, d = door_hole(level, u)
        low, high = [0, 0, c], [0, 0, d]
        low[1 - axis], high[1 - axis] = a, b
        low[axis], high[axis] = sorted((outer, inner))
        p.opening(tuple(low), tuple(high), axis)

# The goals of each floor: name -> (x, y). Each is checked on its own floor, because the checks for rooms look at one floor.
GOALS = [{'office, inside the door': (-2.0, 2.25), 'office, at the counter': (-0.3, 4.55), 'office, behind the counter': (1.35, 4.55),
          'office, by the armchairs': (-1.3, 5.2), 'room 1, inside': (0.9, -9.3), 'room 1, beside the bed': (-2.2, -7.4),
          'room 1, bathroom': (0.1, -5.3), 'room 2, inside': (-2.2, 0.4), 'room 2, at the television': (-1.0, -2.7),
          'room 2, bathroom': (0.7, -3.2), 'room 3, inside': (0.9, 12.0), 'room 3, bathroom': (0.1, 8.04)},
         {'room 4, inside': (0.9, -9.3), 'room 4, bathroom': (0.1, -5.3), 'room 5, inside': (-2.2, 0.4), 'room 5, bathroom': (0.7, -3.2),
          'room 6, inside': (-2.2, 2.35), 'room 6, bathroom': (0.7, 5.95), 'room 7, inside': (0.9, 12.0), 'room 7, bathroom': (0.1, 8.04),
          }]
GOALS = [{name: local(x, y, FLOORS[i] + 0.3) for name, (x, y) in goals.items()} for i, goals in enumerate(GOALS)]
p.goals = GOALS[0]
EYE_SPOTS = ((-1.5, 3.0), (-0.3, 6.0), (1.4, 4.0), (-2.3, 2.2), (-2.0, -0.2), (-2.3, -2.6), (-0.3, -2.3), (1.2, -1.2), (0.7, -3.0),
             (-2.3, -7.4), (1.4, -8.8), (-1.9, -5.2), (-0.5, -5.4), (-2.3, 9.9), (1.4, 11.5))
EYES = [[local(x, y, z + 1.65) for x, y in EYE_SPOTS] for z in FLOORS]


p.explain('APHSP.cs uses a point', 'the point is 2 m out from the wall, on the walkway under the upper walkway, which is outside the rooms')
p.explain('in front of ar_motel_vendor', 'the machine is on the ground floor, where the first run checks it; the second run looks upstairs only')


def check(level):
    """The checks of rooms look at one floor at a time, so they run once for each floor. The second run would look for a floor in
    front of the openings of the ground floor from upstairs, so its check for sills gets the openings upstairs only."""
    every = list(p.openings)
    p.goals = GOALS[level]
    found = p.check(EYES[level])
    if level:
        p.openings = [o for o in every if o['low'][2] > 2.5]
        found = [x for x in found if not x.startswith('sill:')]
        found += [x for x in looks.plan(p, tuple(t.name for t in p.doors)) if x.startswith('sill:')]
        p.openings = every
    p.goals = dict(GOALS[0], **GOALS[1])
    return ['floor %d: %s' % (level, x) for x in found]


def check_both():
    """Both floors at once: the upstairs floor in a process of its own."""
    upstairs = subprocess.Popen([sys.executable, os.path.abspath(__file__), '--upstairs'], stdout=subprocess.PIPE, text=True)
    problems = check(0)
    said = upstairs.communicate()[0].split('\n')
    assert upstairs.returncode == 0, 'the run for the floor upstairs stopped'
    return problems + [x[2:] for x in said if x.startswith('> ')]


def shot(eye, target, fov=80, size=(800, 500), cut_at=None, things=None):
    return scene.picture(things or p.things(), local(*eye), local(*target), size, fov, cut=None if cut_at is None else B.position[2] + cut_at)


def progress():
    path = os.path.join(p.save(), 'progress.png')
    picture = shot((-13.0, -5.0, 14.0), (-0.4, 1.0, 0.0), 68, (1600, 900), cut_at=2.45)
    picture.save(path + '.new.png')
    os.replace(path + '.new.png', path)


if __name__ == '__main__':
    if '--upstairs' in sys.argv:
        for x in check(1):
            print('>', x)
        sys.exit()
    if '--quick' not in sys.argv:
        problems = check_both()
        print('\n'.join(problems) or 'every check passed')
    print(p.save(), 'zone box:', box)
    progress()
