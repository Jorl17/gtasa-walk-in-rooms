"""The Locals Only, the tavern of Montgomery under the painted flag: a long bar, a pool table, a jukebox, a booth and tables, a
toilet and a store room with its door to the yard.

The room takes the whole south end of the block sw_block12. Everything inside is laid out in the frame F: u goes along the front,
to the right of someone who looks at the building from the street, v goes into the building, z is the height over the floor.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw

import assets
import checks
import col
import cut
import dff
import music
import scene
import sets
import txd
from place import Place

p = Place('LocalsTavern', 'sw_block12', (1384, 304), 18820)

ORIGIN = np.array((-7.09, 32.55, -3.28))  # the floor, 2 cm over the floor of the painted entrance
F = np.array(((0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)))  # rows: model_point = f @ F + ORIGIN
F_ROWS = F @ p.building.rows
STREET = -0.22  # the pavement and the yard, in F


def local(f):
    return np.asarray(f, float) @ F + ORIGIN


def world(f):
    return p.world(local(f))[0]


def turn(degrees):
    a = np.radians(degrees)
    return np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])


def facing_turn(du, dv):
    """How far a model of the game must turn, so that its front (-y) faces the direction (du, dv) of F."""
    return float(np.degrees(np.arctan2(dv, du)))


def heading(du, dv):
    """The direction of a person in the world who looks towards (du, dv) of F."""
    d = world((du, dv, 0)) - world((0, 0, 0))
    return round(float(np.degrees(np.arctan2(-d[0], d[1])))) % 360


# ---------------------------------------------------------------------------------------------------------------- sizes
WIDE, DEEP, HIGH = 12.6, 8.15, 3.2  # the bar room
FRONT = 0.15  # the inner face of the front wall
WINDOWS = ((0.43, 5.19), (7.53, 12.32))  # where the building has its painted windows
SILL, HEAD, TOP_PAINTED = 0.45, 2.72, 2.78
DOOR_MIDDLE, DOOR_HIGH = 6.355, 2.07
DOORWAY = (DOOR_MIDDLE - 0.92, DOOR_MIDDLE + 0.92)
BACK_DOOR = (5.50, 7.35)  # the painted double door to the yard
YARD_DOOR = (9.95, 10.84)  # the painted single door to the yard, in the store room
ANNEX_FRONT, ANNEX_BACK, ANNEX_HIGH = 8.30, 10.69, 2.6
TOILET = (8.30, 9.75)
STORE = (9.85, 12.55)
TOILET_DOOR, STORE_DOOR = (8.45, 9.34), (11.15, 12.04)

# ---------------------------------------------------------------------------------------------------------------- textures
for name, source in (('lt_planks', ('cj_bar2', 'gb_nastybar04')), ('lt_dark', ('cj_bar2', 'gb_nastybar06')),
                     ('lt_brick', ('genintintbarb', 'gb_midbar01')), ('lt_leather', ('cj_bar2', 'gb_nastybar09')),
                     ('lt_floor', ('pirateship01', 'floorboard256128')), ('lt_wood', ('contachou1_lae2', 'cj_wood1')),
                     ('lt_steel', ('contachou1_lae2', 'metalic_64')), ('lt_felt', ('cj_bar2', 'gb_nastybar10')),
                     ('lt_white', ('genintint711_1', 'cj_white_wall2')), ('lt_glass', ('a51_alpha', 'a51_glass'))):
    p.texture(name, like=source)
sets.glass(p, 'lt_glass')  # clear glass, not the wavy one of the game


def part_of(image, box):
    return image.crop(tuple(round(v * image.size[k % 2]) for k, v in enumerate(box)))


def game(archive, name):
    return txd.decode(txd.load(archive)[name]).convert('RGB')


for name, source in (('lt_tiles', ('rybath', 'tiletop')), ('lt_bathfloor', ('rybath', 'mp_apt1_bathfloor1'))):
    p.texture(name, like=source)
p.texture('lt_hide', game('cj_bar2', 'gb_nastybar09').crop((0, 256, 256, 512)).resize((256, 256), Image.BICUBIC))
# The flag of the game hangs on its pole with vertical stripes. We turn it, with the stars still at the top left.
p.texture('lt_flag', game('police_props_un', 'usaflag').transpose(Image.TRANSPOSE))

# The signs are pictures of the game. Six beer signs and the two house signs share one sheet, so that they are one material.
beers, signs = game('cj_bar2', 'bbar_stuff2'), game('cj_bar2', 'bbar_signs1')
SHEET = {
    'jakeys': (beers, (0.00, 0.01, 0.485, 0.245)),
    'benedict': (beers, (0.00, 0.26, 0.485, 0.495)),
    'mount': (beers, (0.00, 0.505, 0.485, 0.76)),
    'logger': (beers, (0.50, 0.505, 1.00, 0.99)),
    'ragga': (beers, (0.00, 0.775, 0.485, 1.00)),
    'dusche': (beers, (0.50, 0.26, 0.745, 0.495)),
    'patches': (signs, (0.015, 0.0, 0.49, 0.245)),
    'hippies': (signs, (0.505, 0.0, 0.995, 0.245)),
    'opens': (signs, (0.755, 0.77, 0.995, 0.99)),
}
sheet = Image.new('RGB', (1024, 1024), (30, 22, 16))
CELLS = {}
for i, (name, (picture, box)) in enumerate(SHEET.items()):
    x, y = (i % 3) * 341, (i // 3) * 341
    cut_out = part_of(picture, box)
    CELLS[name] = ((x / 1024, y / 1024, (x + 340) / 1024, (y + 340) / 1024), cut_out.size[0] / cut_out.size[1])
    sheet.paste(cut_out.resize((340, 340), Image.BICUBIC), (x, y))
p.texture('lt_signs', sheet)
p.texture('lt_prices', part_of(game('cj_bar2', 'gb_nastybar17'), (0.0, 0.0, 0.497, 1.0)).resize((256, 512), Image.BICUBIC))
p.texture('lt_toilets', part_of(game('cj_bar2', 'gb_nastybar15'), (0.09, 0.13, 0.41, 0.27)).resize((128, 64), Image.BICUBIC))

# ---------------------------------------------------------------------------------------------------------------- meshes
LAMPS = [(3.3, 3.0), (3.9, 6.2), (8.9, 1.6), (10.9, 4.2), (1.75, 2.1), (6.4, 5.4)]


def lamp_light(points):
    """Warm pools under the lamps, on a darker ground."""
    d = np.stack([np.linalg.norm((points - (u, v, 2.4)) * (1, 1, 0.55), axis=1) for u, v in LAMPS + [(8.95, 3.4)]], 1)
    light = np.clip(0.68 + 0.36 * np.exp(-(d / 1.8) ** 2).sum(1), 0.68, 1.16)
    return np.where(points[:, 1] > ANNEX_FRONT - 0.01, 0.9, light)


class Mesh:
    """Flat faces in F, each with a texture, a colour and a shade."""

    def __init__(self):
        self.faces, self.boxes = [], []

    def stop(self, low, high):
        self.boxes.append((tuple(map(float, low)), tuple(map(float, high))))

    def quad(self, points, uv, texture, colour=(255, 255, 255), light=1.0, solid=False, glow=False):
        """points go counter-clockwise as seen from the front."""
        points = np.array(points, float)
        light = np.broadcast_to(light, 4).astype(float)
        if not glow:
            light = light * lamp_light(points)
        self.faces.append((points, np.array(uv, float), texture, tuple(colour), light, solid))

    def wall(self, corner, along, up, texture, uv=None, **kw):
        c, a, b = np.array(corner, float), np.array(along, float), np.array(up, float)
        if uv is None:
            uv = (0, 0, np.linalg.norm(a), np.linalg.norm(b))
        u0, v0, u1, v1 = uv
        self.quad([c, c + a, c + a + b, c + b], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], texture, **kw)

    def box(self, centre, size, texture, yaw=0, scale=1.0, skip='', fit=False, **kw):
        """A closed box. yaw turns it counter-clockwise. skip: faces to leave out, of 'xXyYzZ'."""
        h = np.array(size, float) / 2
        r = turn(yaw)
        if kw.pop('solid', False):
            reach = np.abs(r).T @ h
            self.stop(np.array(centre) - reach, np.array(centre) + reach)
        for axis in range(3):
            for sign in (1, -1):
                if 'xXyYzZ'[2 * axis + (sign > 0)] in skip:
                    continue
                n = np.zeros(3)
                n[axis] = sign
                up = np.array((0, 0, 1.0)) if axis < 2 else np.array((0, 1.0, 0))
                right = np.cross(up, n)
                w, t = abs(right) @ h, abs(up) @ h
                c = n * h - right * w - up * t
                uv = (0, 0, 1, 1) if fit else (0, 0, 2 * w * scale, 2 * t * scale)
                self.wall(c @ r + centre, 2 * w * right @ r, 2 * t * up @ r, texture, uv=uv, **kw)

    def cylinder(self, start, end, radius, texture, sides=10, end_radius=None, caps=True, inside=False, **kw):
        start, end = np.array(start, float), np.array(end, float)
        axis = (end - start) / np.linalg.norm(end - start)
        x = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        r1 = radius if end_radius is None else end_radius
        ring = [x * np.cos(a) + y * np.sin(a) for a in np.linspace(0, 2 * np.pi, sides + 1)]
        for i in range(sides):
            a, b = ring[i], ring[i + 1]
            points = [start + a * radius, start + b * radius, end + b * r1, end + a * r1]
            uv = [(i / sides * 2, 1), ((i + 1) / sides * 2, 1), ((i + 1) / sides * 2, 0), (i / sides * 2, 0)]
            self.quad(points, uv, texture, **kw)
            if inside:
                self.quad(points[::-1], uv[::-1], texture, **kw)
            if caps:
                for centre, rr, pts in ((start, radius, (b, a)), (end, r1, (a, b))):
                    self.quad([centre, centre + pts[0] * rr, centre + pts[1] * rr, centre], [(.5, .5), (0, 0), (1, 0), (.5, .5)],
                              texture, **kw)

    def make(self, name, day=160, night=136):
        v, t, mat, uv, normal, shade_day, shade_night, materials, keys = [], [], [], [], [], [], [], [], {}
        solid_v, solid_t = [], []
        warm = np.array((1.0, 0.90, 0.74))
        for points, q_uv, texture, colour, light, solid in self.faces:
            key = (texture, colour)
            if key not in keys:
                keys[key] = len(materials)
                materials.append(dff.material(texture, colour=colour + (255,)))
            base = len(v)
            v += list(points)
            uv += list(q_uv)
            n = np.cross(points[1] - points[0], points[2] - points[0]) + np.cross(points[2] - points[0], points[3] - points[0])
            normal += [n / (np.linalg.norm(n) + 1e-12)] * 4
            for k in light:
                shade_day.append([int(min(255, day * k * w)) for w in warm] + [255])
                shade_night.append([int(min(255, night * k * w)) for w in warm] + [255])
            for tri in ((0, 1, 2), (0, 2, 3)):
                a, b, c = points[list(tri)]
                if np.linalg.norm(np.cross(b - a, c - a)) < 1e-6:
                    continue
                t.append([base + i for i in tri])
                mat.append(keys[key])
                if solid:
                    solid_t.append([len(solid_v) + i for i in range(3)])
                    solid_v += [a, b, c]
        part = dff.Part(v, t, mat, materials, uv, np.array(normal), np.array(shade_day, np.uint8), np.array(shade_night, np.uint8), name)
        surface = int(p.original.collision.mat[0]) if len(p.original.collision.mat) else 0
        collision = col.Collision('new', 0)
        collision.boxes = [(*low, *high, surface, 0, 0, 0) for low, high in self.boxes]
        if solid_t:
            collision.add_faces(np.array(solid_v), np.array(solid_t), surface)
        return p.make([part], ORIGIN, collision, rows=F_ROWS)


def pieces(a, b, step=1.05):
    n = max(1, int(np.ceil((b - a) / step - 1e-6)))
    return list(np.linspace(a, b, n + 1))


# ---------------------------------------------------------------------------------------------------------------- the shell
shell = Mesh()
RAIL = 1.15


def panel(a, b, z0, z1, at, kind='bar'):
    """A piece of wall from a to b metres along it and from z0 to z1. at(s) is the point of the wall at s, and the front of the wall
    is to the right of the walking direction of s. kind 'bar': planks below, brick above. 'plank': planks. 'tile': white."""
    zs = sorted({z0, z1} | {z for z in (0.3, RAIL, 1.5, 2.5) if z0 < z < z1})
    shade = lambda z: float(np.interp(z, (0, 0.3, 2.5, HIGH), (0.74, 0.98, 1.0, 0.78)))
    s = pieces(a, b)
    for a0, a1 in zip(s, s[1:]):
        for low, high in zip(zs, zs[1:]):
            points = [at(a0) + (0, 0, low), at(a1) + (0, 0, low), at(a1) + (0, 0, high), at(a0) + (0, 0, high)]
            light = [shade(low), shade(low), shade(high), shade(high)]
            if kind == 'tile':
                texture, scale, colour = ('lt_tiles', 1.6, (206, 214, 204)) if high <= 1.5 else ('lt_white', 0.8, (222, 214, 190))
            elif kind == 'plank' or high <= RAIL:
                texture, scale, colour = 'lt_planks', 0.8, (232, 214, 196)
            else:
                texture, scale, colour = 'lt_brick', 0.55, (214, 190, 172)
            uv = [(x * scale, -z * scale) for x, z in ((a0, low), (a1, low), (a1, high), (a0, high))]
            shell.quad(points, uv, texture, colour=colour, light=light, solid=True)


def wall_with_holes(a, b, height, at, holes, kind='bar'):
    """holes: (from, to, z0, z1) along the wall."""
    xs = sorted({a, b} | {x for h in holes for x in h[:2] if a < x < b})
    zs = sorted({0.0, height} | {z for h in holes for z in h[2:] if 0 < z < height})
    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            if not any(h[0] <= x0 and x1 <= h[1] and h[2] <= z0 and z1 <= h[3] for h in holes):
                panel(x0, x1, z0, z1, at, kind)


def front_at(s):  # the front wall faces +v, so it is walked from the right to the left
    return np.array((-s, FRONT, 0.0))


wall_with_holes(-WIDE, 0.0, HIGH, front_at,
                [(-x1, -x0, SILL, HEAD) for x0, x1 in WINDOWS] + [(-DOORWAY[1], -DOORWAY[0], 0.0, DOOR_HIGH)])
wall_with_holes(0.0, WIDE, HIGH, lambda s: np.array((s, DEEP, 0.0)),
                [(BACK_DOOR[0], BACK_DOOR[1], 0.0, DOOR_HIGH), (TOILET_DOOR[0], TOILET_DOOR[1], 0.0, DOOR_HIGH),
                 (STORE_DOOR[0], STORE_DOOR[1], 0.0, DOOR_HIGH)])
wall_with_holes(FRONT, DEEP, HIGH, lambda s: np.array((0.0, s, 0.0)), [])
wall_with_holes(-DEEP, -FRONT, HIGH, lambda s: np.array((WIDE, -s, 0.0)), [])


def floor_and_ceiling(u0, u1, v0, v1, height, floor='lt_floor', floor_colour=(205, 185, 165)):
    for a, b in zip(pieces(u0, u1), pieces(u0, u1)[1:]):
        for c, d in zip(pieces(v0, v1), pieces(v0, v1)[1:]):
            near = lambda x, y: 0.76 if x in (u0, u1) or y in (v0, v1) else 1.0
            corners = [(a, c), (b, c), (b, d), (a, d)]
            shell.quad([(x, y, 0) for x, y in corners], [(y / 1.6, x / 1.6) for x, y in corners], floor,
                       colour=floor_colour, light=[near(x, y) for x, y in corners], solid=True)
            shell.quad([(x, y, height) for x, y in corners[::-1]], [(x / 1.3, y / 1.3) for x, y in corners[::-1]], 'lt_dark',
                       colour=(190, 160, 135), light=[near(x, y) for x, y in corners[::-1]], solid=True)


floor_and_ceiling(0.0, WIDE, FRONT, DEEP, HIGH)
# A rail along the top of the planks, and two beams with posts against the side walls.
for u0, u1, v in ((0.0, BACK_DOOR[0] - 0.07, DEEP - 0.02), (BACK_DOOR[1] + 0.07, TOILET_DOOR[0] - 0.07, DEEP - 0.02),
                  (TOILET_DOOR[1] + 0.07, STORE_DOOR[0] - 0.07, DEEP - 0.02), (STORE_DOOR[1] + 0.07, WIDE, DEEP - 0.02)):
    shell.box(((u0 + u1) / 2, v, RAIL), (u1 - u0, 0.04, 0.06), 'lt_wood', colour=(150, 110, 80), skip='Y')
for u in (0.02, WIDE - 0.02):
    shell.box((u, (FRONT + DEEP) / 2, RAIL), (0.04, DEEP - FRONT, 0.06), 'lt_wood', colour=(150, 110, 80))
for v in (2.6, 5.6):
    shell.box((WIDE / 2, v, HIGH - 0.09), (WIDE, 0.18, 0.18), 'lt_wood', colour=(120, 86, 62), skip='Z', scale=0.8)
    shell.box((WIDE - 0.06, v, (HIGH - 0.18) / 2), (0.12, 0.18, HIGH - 0.18), 'lt_wood', colour=(120, 86, 62), skip='zZ', solid=True)

# ---- the openings, from the face of the building to the inner face of the room.
FRAME = (108, 82, 62)


def reveal(u0, u1, z0, z1, v0, v1, floor=True, texture='lt_wood', colour=FRAME):
    shell.wall((u0, v0, z0), (0, v1 - v0, 0), (0, 0, z1 - z0), texture, colour=colour, light=0.85, solid=True)
    shell.wall((u1, v1, z0), (0, v0 - v1, 0), (0, 0, z1 - z0), texture, colour=colour, light=0.85, solid=True)
    shell.wall((u0, v1, z1), (u1 - u0, 0, 0), (0, v0 - v1, 0), texture, colour=colour, light=0.8, solid=True)
    if floor:
        shell.wall((u0, v0, z0), (u1 - u0, 0, 0), (0, v1 - v0, 0), texture, colour=colour, light=0.95, solid=True)


for x0, x1 in WINDOWS:
    reveal(x0, x1, SILL, HEAD, 0.033, FRONT)
    # Below the glass outside: a dark green board with raised panels, down to the floor of the entrance.
    middle, wide = (x0 + x1) / 2, x1 - x0
    shell.box((middle, 0.012, (SILL - 0.04) / 2), (wide + 0.006, 0.108, SILL + 0.04), 'lt_planks', colour=(110, 190, 140), solid=True)
    # The header over the glass, where the painted window went higher.
    shell.box((middle, 0.0, (HEAD + TOP_PAINTED + 0.02) / 2), (wide + 0.04, 0.09, TOP_PAINTED + 0.02 - HEAD), 'lt_wood',
              colour=(62, 84, 66))
    shell.box((middle, FRONT + 0.04, SILL - 0.02), (wide + 0.1, 0.1, 0.04), 'lt_wood', colour=(150, 112, 80))
    for x in (x0 - 0.035, x1 + 0.035):
        shell.box((x, FRONT + 0.012, (SILL + HEAD) / 2), (0.07, 0.024, HEAD - SILL), 'lt_wood', colour=FRAME)
    shell.box((middle, FRONT + 0.012, HEAD + 0.035), (wide + 0.14, 0.024, 0.07), 'lt_wood', colour=FRAME)
# The front door: a metal frame around the two leaves, and the bar over them up to the old top of the painted door.
ALU = (150, 154, 156)
reveal(DOORWAY[0], DOORWAY[1], 0.0, DOOR_HIGH, 0.0, FRONT, floor=False)
shell.wall((DOORWAY[0], -0.02, 0.0), (DOORWAY[1] - DOORWAY[0], 0, 0), (0, FRONT + 0.02, 0), 'lt_steel', colour=(120, 122, 124),
           solid=True)
shell.box((DOOR_MIDDLE, -0.01, (DOOR_HIGH + 2.22) / 2), (DOORWAY[1] - DOORWAY[0] + 0.04, 0.07, 2.22 - DOOR_HIGH), 'lt_steel', colour=ALU,
          solid=True)
for x in (DOORWAY[0] - 0.012, DOORWAY[1] + 0.012):
    shell.box((x, -0.01, DOOR_HIGH / 2), (0.03, 0.07, DOOR_HIGH), 'lt_steel', colour=ALU)
for x in (DOORWAY[0] - 0.035, DOORWAY[1] + 0.035):
    shell.box((x, FRONT + 0.012, DOOR_HIGH / 2), (0.07, 0.024, DOOR_HIGH), 'lt_wood', colour=FRAME)
shell.box((DOOR_MIDDLE, FRONT + 0.012, DOOR_HIGH + 0.035), (DOORWAY[1] - DOORWAY[0] + 0.14, 0.024, 0.07), 'lt_wood', colour=FRAME)
# The doors to the yard. The outer faces of the brick niches are 8.40 and 10.93.
for (x0, x1), inner, outer in ((BACK_DOOR, DEEP, 8.38), (YARD_DOOR, ANNEX_BACK, 10.90)):
    reveal(x0, x1, 0.0, DOOR_HIGH, inner, outer, floor=False, texture='lt_steel', colour=(120, 122, 124))
    shell.wall((x0, inner, 0.0), (x1 - x0, 0, 0), (0, outer - inner, 0), 'lt_steel', colour=(120, 122, 124), solid=True)
    for x in (x0 - 0.035, x1 + 0.035):
        shell.box((x, inner - 0.012, DOOR_HIGH / 2), (0.07, 0.024, DOOR_HIGH), 'lt_wood', colour=FRAME, skip='Y')
    shell.box(((x0 + x1) / 2, inner - 0.012, DOOR_HIGH + 0.035), (x1 - x0 + 0.14, 0.024, 0.07), 'lt_wood', colour=FRAME, skip='Y')
# The painted yard door of the store room is wider and lower than our door: steel strips beside ours close the niche.
for x0, x1 in ((9.79, YARD_DOOR[0]), (YARD_DOOR[1], 11.01)):
    shell.box(((x0 + x1) / 2, 10.86, (DOOR_HIGH + STREET) / 2), (x1 - x0, 0.06, DOOR_HIGH - STREET), 'lt_steel', colour=(96, 98, 100),
              solid=True)
# Steps down to the yard, under both doors.
for (x0, x1), v in ((BACK_DOOR, 8.38), (YARD_DOOR, 10.92)):
    shell.box(((x0 + x1) / 2, v + 0.13, -0.11), (x1 - x0 + 0.1, 0.26, 0.2), 'lt_steel', colour=(130, 128, 122), solid=True)

# ---- the toilet and the store room behind the back wall.
wall_with_holes(-WIDE, -TOILET[0], ANNEX_HIGH, lambda s: np.array((-s, ANNEX_FRONT, 0.0)),
                [(-TOILET_DOOR[1], -TOILET_DOOR[0], 0.0, DOOR_HIGH), (-STORE_DOOR[1], -STORE_DOOR[0], 0.0, DOOR_HIGH)], 'plank')
for x0, x1 in (TOILET_DOOR, STORE_DOOR):
    reveal(x0, x1, 0.0, DOOR_HIGH, DEEP, ANNEX_FRONT, floor=False)
    shell.wall((x0, DEEP, 0.0), (x1 - x0, 0, 0), (0, ANNEX_FRONT - DEEP, 0), 'lt_wood', colour=FRAME, solid=True)
    for x in (x0 - 0.035, x1 + 0.035):
        shell.box((x, DEEP - 0.012, DOOR_HIGH / 2), (0.07, 0.024, DOOR_HIGH), 'lt_wood', colour=FRAME, skip='Y')
    shell.box(((x0 + x1) / 2, DEEP - 0.012, DOOR_HIGH + 0.035), (x1 - x0 + 0.14, 0.024, 0.07), 'lt_wood', colour=FRAME, skip='Y')
for (u0, u1), kind in ((TOILET, 'tile'), (STORE, 'plank')):
    if kind == 'tile':
        wall_with_holes(u0, u1, ANNEX_HIGH, lambda s: np.array((s, ANNEX_BACK, 0.0)), [], kind)
        wall_with_holes(-u1, -u0, ANNEX_HIGH, lambda s: np.array((-s, ANNEX_FRONT + 0.001, 0.0)),
                        [(-TOILET_DOOR[1], -TOILET_DOOR[0], 0.0, DOOR_HIGH)], kind)
    else:
        wall_with_holes(u0, u1, ANNEX_HIGH, lambda s: np.array((s, ANNEX_BACK, 0.0)),
                        [(YARD_DOOR[0], YARD_DOOR[1], 0.0, DOOR_HIGH)], kind)
    wall_with_holes(ANNEX_FRONT, ANNEX_BACK, ANNEX_HIGH, lambda s: np.array((u0, s, 0.0)), [], kind)
    wall_with_holes(-ANNEX_BACK, -ANNEX_FRONT, ANNEX_HIGH, lambda s: np.array((u1, -s, 0.0)), [], kind)
    floor_and_ceiling(u0, u1, ANNEX_FRONT, ANNEX_BACK, ANNEX_HIGH, *(('lt_bathfloor', (190, 190, 182)) if kind == 'tile' else ('lt_floor', (180, 165, 150))))
shell.make('tavern')

# ---------------------------------------------------------------------------------------------------------------- windows
glass, frames = Mesh(), Mesh()
GREEN = (62, 84, 66)
for x0, x1 in WINDOWS:
    wide, high, middle = x1 - x0, HEAD - SILL, (x0 + x1) / 2
    glass.wall((x0, 0.0, SILL), (wide, 0, 0), (0, 0, high), 'lt_glass', uv=(0.02, 0.02, 0.14, 0.14), colour=(170, 180, 180), solid=True)
    for k in range(5):  # four panes
        x = x0 + 0.04 + (wide - 0.08) * k / 4
        deep = (0.0, 0.07) if 0 < k < 4 else (-0.012, 0.095)  # the outer posts also close the step to the pier of the building
        frames.box((x, deep[0], (SILL + HEAD) / 2), (0.09 if deep[0] else 0.08, deep[1], high), 'lt_wood', colour=GREEN)
    for z, tall in ((SILL + 0.04, 0.08), (2.14, 0.06), (HEAD - 0.04, 0.08)):
        for k in range(4):
            frames.box((x0 + 0.04 + (wide - 0.08) * (k + 0.5) / 4, 0.0, z), ((wide - 0.08) / 4 - 0.08, 0.06, tall), 'lt_wood',
                       colour=GREEN, skip='xX')
glass.make('glass').flags = 0x200004  # seen from both sides, and drawn last
frames.make('frames')

# ---------------------------------------------------------------------------------------------------------------- furniture
wood, small, metal = Mesh(), Mesh(), Mesh()
WOOD, DARKWOOD = (178, 130, 92), (110, 78, 56)


def stand(number, u, v, z=0.0, look=(0, -1), size=None):
    """A model of the game with the middle of its box over (u, v) and its lowest point at z. look: where its front faces."""
    thing = p.add(number, (0, 0, 0))
    thing.rows = sets.turn(facing_turn(*look)) @ p.building.rows
    q = p.building.local(np.vstack([thing.world(part.v) for part in thing.parts]))
    move = local((u, v, z)) - ((q.min(0) + q.max(0)) / 2 * (1, 1, 0) + (0, 0, q[:, 2].min()))
    thing.position = p.world(p.building.local(thing.position) + move)[0]
    return thing


def block(u0, v0, u1, v1, high, mesh=wood):
    mesh.stop((u0, v0, 0), (u1, v1, high))


def bottle(mesh, u, v, z, colour, label=(214, 196, 140)):
    mesh.cylinder((u, v, z), (u, v, z + 0.07), 0.04, 'lt_white', 5, caps=False, colour=colour)
    mesh.cylinder((u, v, z + 0.07), (u, v, z + 0.15), 0.04, 'lt_white', 5, caps=False, colour=label)
    mesh.cylinder((u, v, z + 0.15), (u, v, z + 0.23), 0.04, 'lt_white', 5, end_radius=0.014, caps=False, colour=colour)
    mesh.cylinder((u, v, z + 0.23), (u, v, z + 0.30), 0.014, 'lt_white', 4, caps=False, colour=colour)


# ---- the bar along the left wall: the bartender stands between the back bar and the counter.
BAR = (1.35, 1.95)  # u of the counter
BAR_V = (1.35, 6.05)
TOP = 1.09
length, middle = BAR_V[1] - BAR_V[0], sum(BAR_V) / 2
wood.box((sum(BAR) / 2, middle, 0.52), (BAR[1] - BAR[0] - 0.08, length, 1.04), 'lt_planks', colour=(190, 150, 120), skip='zZ')
for k in range(int(length / 0.78)):  # padded leather panels on the side of the guests
    wood.box((BAR[1] - 0.025, BAR_V[0] + 0.1 + 0.39 + k * 0.76, 0.62), (0.03, 0.66, 0.66), 'lt_leather', colour=(200, 140, 120),
             skip='x', scale=1.3)
wood.box((sum(BAR) / 2 + 0.05, middle, TOP - 0.03), (BAR[1] - BAR[0] + 0.14, length + 0.14, 0.07), 'lt_wood', colour=(168, 108, 70))
block(BAR[0] - 0.02, BAR_V[0] - 0.07, BAR[1] + 0.12, BAR_V[1] + 0.07, TOP)
metal.cylinder((BAR[1] + 0.10, BAR_V[0] + 0.1, 0.16), (BAR[1] + 0.10, BAR_V[1] - 0.1, 0.16), 0.025, 'lt_steel', 8, colour=(206, 172, 96))
for v in pieces(BAR_V[0] + 0.3, BAR_V[1] - 0.3, 1.2):
    metal.box((BAR[1] + 0.04, v, 0.16), (0.14, 0.03, 0.03), 'lt_steel', colour=(206, 172, 96))
# The taps, glasses, ash trays and two bottles on the counter.
for v in (3.05, 3.22, 3.39):
    metal.cylinder((1.55, v, TOP), (1.55, v, TOP + 0.26), 0.028, 'lt_steel', 8)
    metal.cylinder((1.55, v, TOP + 0.20), (1.66, v, TOP + 0.20), 0.012, 'lt_steel', 6)
    metal.cylinder((1.55, v, TOP + 0.26), (1.55, v, TOP + 0.43), 0.018, 'lt_white', 8, end_radius=0.032,
                   colour=(150, 40, 34) if v != 3.22 else (60, 96, 70))
metal.box((1.56, 3.22, TOP + 0.006), (0.2, 0.55, 0.012), 'lt_steel', colour=(130, 130, 130))
for u, v in ((1.82, 1.75), (1.88, 3.95), (1.78, 5.35)):
    small.cylinder((u, v, TOP), (u, v, TOP + 0.15), 0.036, 'lt_white', 8, end_radius=0.045, colour=(226, 168, 60))
    small.cylinder((u, v, TOP + 0.15), (u, v, TOP + 0.175), 0.045, 'lt_white', 8, colour=(244, 238, 220))
for v in (2.2, 4.7):
    small.cylinder((1.75, v, TOP), (1.75, v, TOP + 0.03), 0.09, 'lt_steel', 10, colour=(90, 90, 90))
bottle(small, 1.56, 4.35, TOP, (110, 62, 30))
bottle(small, 1.50, 2.55, TOP, (60, 90, 56))
stand(2369, 1.62, 5.65, TOP, look=(1, 0))   # the till, its keys to the bartender
# The back bar: cupboards, a work top, and two shelves of bottles under the price board.
wood.box((0.23, 3.6, 0.45), (0.46, 4.3, 0.9), 'lt_planks', colour=(150, 116, 92), skip='x')
wood.box((0.25, 3.6, 0.92), (0.5, 4.36, 0.05), 'lt_wood', colour=(160, 104, 70))
block(0.0, 1.42, 0.5, 5.78, 0.95)
for v in np.arange(1.95, 5.6, 0.86):
    wood.box((0.47, v, 0.45), (0.02, 0.74, 0.66), 'lt_wood', colour=(124, 88, 62), skip='x')
    metal.box((0.49, v + 0.27, 0.56), (0.02, 0.03, 0.14), 'lt_steel', colour=(206, 172, 96))
BOTTLES = ((110, 62, 30), (60, 90, 56), (196, 206, 200), (130, 36, 30), (176, 122, 40), (44, 50, 80))
rng = np.random.default_rng(18820)
for z, depth, run in ((0.945, 0.16, ((1.6, 2.65), (4.6, 5.6))), (1.45, 0.12, ((1.6, 5.6),)), (1.92, 0.12, ((1.6, 2.55), (4.65, 5.6)))):
    for v0, v1 in run:
        if z > 1:
            wood.box((0.11, (v0 + v1) / 2, z - 0.02), (0.22, v1 - v0 + 0.1, 0.035), 'lt_wood', colour=(130, 92, 64))
        for v in np.arange(v0 + 0.04, v1, 0.21):
            bottle(small, depth, float(v), z, BOTTLES[int(rng.integers(len(BOTTLES)))])

# ---- the booth of worn leather on the back wall, left of the door to the yard.
BOOTH, BOOTH_FRONT = 3.85, 6.55
for side in (-1, 1):
    middle = (BOOTH_FRONT + DEEP) / 2
    deep = DEEP - BOOTH_FRONT
    wood.box((BOOTH + side * 0.86, middle, 0.19), (0.5, deep - 0.06, 0.38), 'lt_planks', colour=(160, 124, 100), skip='z')
    wood.box((BOOTH + side * 0.84, middle, 0.44), (0.54, deep - 0.02, 0.12), 'lt_hide', fit=True, colour=(225, 180, 160))
    wood.box((BOOTH + side * 1.16, middle, 0.62), (0.1, deep, 1.24), 'lt_planks', colour=(200, 160, 130))
    for k in range(3):  # three padded cushions against the back
        v = BOOTH_FRONT + 0.03 + (deep - 0.06) * (k + 0.5) / 3
        wood.box((BOOTH + side * 1.07, v, 0.80), (0.09, (deep - 0.06) / 3 - 0.015, 0.6), 'lt_hide', fit=True, colour=(225, 180, 160))
    wood.box((BOOTH + side * 1.14, middle, 1.26), (0.17, deep + 0.03, 0.05), 'lt_wood', colour=DARKWOOD)
    block(min(BOOTH + side * 0.6, BOOTH + side * 1.22), BOOTH_FRONT, max(BOOTH + side * 0.6, BOOTH + side * 1.22), DEEP, 1.28)
wood.box((BOOTH, BOOTH_FRONT + 0.75, 0.755), (0.74, 1.42, 0.05), 'lt_wood', colour=(152, 100, 66))
metal.cylinder((BOOTH, BOOTH_FRONT + 0.75, 0.0), (BOOTH, BOOTH_FRONT + 0.75, 0.73), 0.05, 'lt_steel', 8, colour=(60, 58, 56))
metal.cylinder((BOOTH, BOOTH_FRONT + 0.75, 0.0), (BOOTH, BOOTH_FRONT + 0.75, 0.03), 0.24, 'lt_steel', 10, colour=(60, 58, 56))
block(BOOTH - 0.34, BOOTH_FRONT + 0.1, BOOTH + 0.34, DEEP, 0.78)
for u, v in ((-0.14, 7.0), (0.16, 7.55)):
    bottle(small, BOOTH + u, v, 0.78, (110, 62, 30))
small.cylinder((BOOTH + 0.05, 7.95, 0.78), (BOOTH + 0.05, 7.95, 0.93), 0.036, 'lt_white', 8, end_radius=0.045, colour=(226, 168, 60))

# ---- round tables with their chairs.


def table(u, v, radius=0.42):
    wood.cylinder((u, v, 0.72), (u, v, 0.77), radius, 'lt_wood', 14, colour=(152, 100, 66))
    metal.cylinder((u, v, 0.02), (u, v, 0.72), 0.04, 'lt_steel', 8, colour=(60, 58, 56))
    metal.cylinder((u, v, 0.0), (u, v, 0.03), 0.23, 'lt_steel', 10, colour=(60, 58, 56))
    block(u - radius * 0.72, v - radius * 0.72, u + radius * 0.72, v + radius * 0.72, 0.77)


def chair(u, v, look):
    """A wooden chair; look: where the person on it looks."""
    yaw = facing_turn(*look)  # the shape below looks towards +u, its back is at -u
    r = turn(yaw)
    at = lambda x, y, z: np.array((x, y, z)) @ r + (u, v, 0)
    for x in (-0.18, 0.18):
        for y in (-0.18, 0.18):
            wood.box(at(x, y, 0.21), (0.045, 0.045, 0.42), 'lt_wood', yaw=yaw, colour=DARKWOOD, skip='zZ')
    wood.box(at(0, 0, 0.44), (0.44, 0.44, 0.045), 'lt_wood', yaw=yaw, colour=WOOD)
    for y in (-0.19, 0.19):
        wood.box(at(-0.20, y, 0.70), (0.045, 0.045, 0.50), 'lt_wood', yaw=yaw, colour=DARKWOOD, skip='z')
    for z in (0.68, 0.88):
        wood.box(at(-0.20, 0, z), (0.035, 0.36, 0.10), 'lt_wood', yaw=yaw, colour=WOOD)
    block(u - 0.23, v - 0.23, u + 0.23, v + 0.23, 0.95)


TABLES = ((3.95, 1.7), (3.95, 4.9), (11.15, 1.65))
for u, v in TABLES:
    table(u, v)
chair(3.95, 0.95, (0, 1))
chair(3.95, 2.45, (0, -1))
chair(3.95, 4.15, (0, 1))
chair(4.70, 4.9, (-1, 0))
chair(10.40, 1.65, (1, 0))
chair(11.90, 1.65, (-1, 0))
for u, v in TABLES:
    bottle(small, u - 0.1, v + 0.08, 0.77, (110, 62, 30))
    small.cylinder((u + 0.14, v - 0.06, 0.77), (u + 0.14, v - 0.06, 0.80), 0.08, 'lt_steel', 8, colour=(80, 80, 80))

# ---- the pool table under its long lamp.
POOL = (8.95, 3.45)
stand(2964, *POOL, look=(1, 0))
block(POOL[0] - 0.68, POOL[1] - 1.14, POOL[0] + 0.68, POOL[1] + 1.14, 0.96)
for number, u, v in ((3003, 8.85, 2.75), (3106, 9.05, 3.9), (2995, 8.72, 3.7), (2997, 9.2, 4.1), (3101, 8.95, 3.35)):
    stand(number, u, v, 0.905)
# Cues in a rack on the right wall, and a shelf with chalk.
for z in (0.55, 1.35):
    wood.box((WIDE - 0.05, 2.95, z), (0.1, 0.62, 0.06), 'lt_wood', colour=DARKWOOD)
for k in range(4):
    v = 2.73 + 0.147 * k
    wood.cylinder((WIDE - 0.09, v, 0.45), (WIDE - 0.09, v, 1.1), 0.017, 'lt_dark', 6, end_radius=0.013, colour=(120, 90, 70))
    wood.cylinder((WIDE - 0.09, v, 1.1), (WIDE - 0.09, v, 1.88), 0.013, 'lt_wood', 6, end_radius=0.007, colour=(228, 190, 130))

# ---- the jukebox on the back wall.
JUKE = (10.25, DEEP - 0.30)
stand(1732, *JUKE, look=(0, -1))
block(JUKE[0] - 0.5, DEEP - 0.58, JUKE[0] + 0.5, DEEP, 1.6)

# ---- on the walls.


def sign(name, centre, look, width, frame=True):
    """One picture of the sign sheet on a wall. centre is on the wall, look points into the room."""
    uv, ratio = CELLS[name]
    n = np.array((*look, 0.0))
    right = np.cross((0, 0, 1.0), n)
    height = width / ratio
    c = np.array(centre, float) + n * 0.035
    small.wall(c - right * width / 2 - (0, 0, height / 2), right * width, (0, 0, height), 'lt_signs', uv=uv, light=1.05)
    size = lambda along, deep, tall: tuple(abs(right) * along + abs(n) * deep + np.array((0, 0, tall)))
    if frame:
        for s in (-1, 1):
            wood.box(c + s * right * (width / 2 + 0.015) - n * 0.017, size(0.03, 0.034, height + 0.06), 'lt_wood', colour=DARKWOOD)
            wood.box(c + (0, 0, s * (height / 2 + 0.015)) - n * 0.017, size(width, 0.034, 0.03), 'lt_wood', colour=DARKWOOD)
    else:
        # A frameless sign may hang on a window, so its back is closed too.
        wood.box(c - n * 0.019, size(width + 0.02, 0.034, height + 0.02), 'lt_dark', colour=(120, 110, 100))


# The price board over the back bar.
small.wall((0.035, 3.43, 1.62), (0, 0.62, 0), (0, 0, 1.24), 'lt_prices', uv=(0, 0, 1, 1), light=1.08)
wood.box((0.016, 3.74, 2.24), (0.03, 0.68, 1.30), 'lt_wood', colour=DARKWOOD, skip='x')
stand(1736, 0.34, 2.9, 1.75, look=(1, 0))  # the head of a stag
sign('jakeys', (0.0, 5.05, 2.55), (1, 0), 0.80)
sign('benedict', (0.0, 1.85, 2.55), (1, 0), 0.80)
sign('opens', (0.0, 0.85, 1.75), (1, 0), 0.40, frame=False)
sign('mount', (2.55, DEEP, 1.95), (0, -1), 0.80)
sign('ragga', (5.0, DEEP, 1.95), (0, -1), 0.66)
sign('logger', (WIDE, 1.45, 1.90), (-1, 0), 0.80)
sign('dusche', (WIDE, 4.0, 1.95), (-1, 0), 0.55)
sign('patches', (5.00, FRONT, 1.62), (0, 1), 0.34, frame=False)  # too near the window for a frame
sign('hippies', (7.40, FRONT + 0.0, 1.62), (0, 1), 0.20, frame=False)
# The word over the toilet door.
small.wall((TOILET_DOOR[0] + 0.21, DEEP - 0.035, 2.19), (0.46, 0, 0), (0, 0, 0.23), 'lt_toilets', uv=(0, 0, 1, 1), light=1.1)
wood.box((TOILET_DOOR[0] + 0.44, DEEP - 0.016, 2.305), (0.5, 0.03, 0.27), 'lt_wood', colour=DARKWOOD, skip='Y')
# A flag over the booth.
small.wall((3.1, DEEP - 0.03, 1.72), (1.5, 0, 0), (0, 0, 0.92), 'lt_flag', uv=(0, 0, 1, 1), light=1.05)
for u in (3.13, 4.57):
    for z in (1.75, 2.61):
        metal.box((u, DEEP - 0.036, z), (0.025, 0.012, 0.025), 'lt_steel', colour=(206, 172, 96))
# The television on a shelf in the corner by the bar, turned to the room.
wood.box((0.36, 7.60, 2.02), (0.72, 0.95, 0.05), 'lt_wood', colour=DARKWOOD)
for v in (7.2, 8.0):
    wood.box((0.24, v, 1.94), (0.48, 0.05, 0.12), 'lt_wood', colour=DARKWOOD)
    wood.box((0.09, v, 1.80), (0.18, 0.05, 0.16), 'lt_wood', colour=DARKWOOD)
stand(1752, 0.40, 7.60, 2.045, look=(1, -0.55))
# ---- the lamps.
for u, v in LAMPS:
    metal.cylinder((u, v, 2.86), (u, v, HIGH), 0.008, 'lt_steel', 4, caps=False, colour=(50, 46, 44))
    metal.cylinder((u, v, 2.68), (u, v, 2.86), 0.23, 'lt_white', 12, end_radius=0.06, caps=False, inside=True, colour=(128, 40, 32))
    small.cylinder((u, v, 2.71), (u, v, 2.74), 0.12, 'lt_white', 10, colour=(255, 232, 170), glow=True, light=1.5)
for dv in (-0.6, 0.6):
    metal.cylinder((POOL[0], POOL[1] + dv, 2.25), (POOL[0], POOL[1] + dv, HIGH), 0.008, 'lt_steel', 4, caps=False, colour=(50, 46, 44))
metal.box((POOL[0], POOL[1], 2.17), (0.46, 1.7, 0.18), 'lt_felt', colour=(70, 150, 90), skip='z')
# The tubes close the lamp from below.
small.wall((POOL[0] - 0.23, POOL[1] + 0.85, 2.081), (0.46, 0, 0), (0, -1.7, 0), 'lt_white', uv=(0, 0, 1, 1), colour=(255, 234, 180),
           glow=True, light=1.45)

# ---- the toilet and the store room.
for u, v in ((sum(TOILET) / 2, 9.5), (sum(STORE) / 2 - 0.2, 9.5)):
    metal.box((u, v, ANNEX_HIGH - 0.03), (0.34, 0.34, 0.06), 'lt_steel', colour=(120, 120, 122), skip='Z')
    small.wall((u - 0.13, v + 0.13, ANNEX_HIGH - 0.062), (0.26, 0, 0), (0, -0.26, 0), 'lt_white', uv=(0, 0, 1, 1), colour=(255, 238, 190),
               glow=True, light=1.45)
# A roll of paper on its holder, and a towel box.
metal.cylinder((TOILET[1] - 0.09, 10.2, 0.75), (TOILET[1] - 0.09, 10.34, 0.75), 0.06, 'lt_white', 8, colour=(240, 238, 230))
metal.box((TOILET[1] - 0.04, 10.27, 0.78), (0.08, 0.03, 0.02), 'lt_steel')
metal.box((TOILET[0] + 0.06, 10.15, 1.35), (0.12, 0.26, 0.34), 'lt_steel', colour=(190, 192, 194))
stand(2514, 8.9, ANNEX_BACK - 0.34, look=(0, -1))
block(8.62, ANNEX_BACK - 0.68, 9.18, ANNEX_BACK, 1.0)
stand(2523, TOILET[0] + 0.30, 9.55, look=(1, 0))
block(TOILET[0], 9.25, TOILET[0] + 0.5, 9.85, 1.0)
wood.box((TOILET[0] + 0.012, 9.55, 1.55), (0.02, 0.42, 0.56), 'lt_wood', colour=DARKWOOD, skip='x')
small.wall((TOILET[0] + 0.024, 9.37, 1.30), (0, 0.36, 0), (0, 0, 0.50), 'lt_white', uv=(0, 0, 1, 1), colour=(168, 188, 196), light=1.2)
p.mirror('LocalsTavern', [world((TOILET[0] + 0.044, v, z)) for v, z in ((9.37, 1.30), (9.73, 1.30), (9.73, 1.80), (9.37, 1.80))], deep=1.5)
# Kegs and crates in the store room, clear of both doors.
for u, v, z in ((12.27, 9.35, 0.0), (12.27, 9.85, 0.0), (12.27, 10.38, 0.0), (12.27, 9.6, 0.62)):
    metal.cylinder((u, v, z), (u, v, z + 0.6), 0.22, 'lt_steel', 12, colour=(168, 170, 172))
    for band in (0.12, 0.46):
        metal.cylinder((u, v, z + band), (u, v, z + band + 0.04), 0.232, 'lt_steel', 12, caps=False, colour=(108, 110, 112))
block(12.03, 9.1, STORE[1], ANNEX_BACK, 1.25)
for z in (0.45, 1.05, 1.65):
    wood.box((STORE[0] + 0.17, 9.03, z), (0.34, 1.2, 0.04), 'lt_wood', colour=WOOD)
    for k, v in enumerate((8.72, 9.33)):
        if (k + int(z * 3)) % 4 == 0:
            continue
        wood.box((STORE[0] + 0.17, v, z + 0.14), (0.3, 0.46, 0.24), 'lt_dark', colour=(200, 160, 120))
        for j in range(3):
            bottle(small, STORE[0] + 0.17, v - 0.13 + 0.13 * j, z + 0.14, BOTTLES[(j + k) % 2], (110, 80, 50))
for v in (8.45, 9.62):
    wood.box((STORE[0] + 0.02, v, 0.9), (0.04, 0.05, 1.8), 'lt_wood', colour=DARKWOOD)
block(STORE[0], 8.42, STORE[0] + 0.34, 9.65, 1.9)
for name, mesh in (('wood', wood), ('small', small), ('metal', metal)):
    mesh.make(name)

# Stools of the game before the bar. They have no collision of their own.
STOOLS = (1.9, 2.9, 3.9, 4.9, 5.6)
for v in STOOLS:
    stand(2350, 2.42, v, look=(-1, 0))
stool_stops = Mesh()
for v in STOOLS:
    stool_stops.stop((2.27, v - 0.15, 0), (2.57, v + 0.15, 0.74))
    stool_stops.cylinder((2.42, v, 0.0), (2.42, v, 0.004), 0.03, 'lt_floor', 6, colour=(150, 120, 100))
stool_stops.make('stoolfeet')

# ---------------------------------------------------------------------------------------------------------------- doors
front_doors = [p.door('shop_narrow', local((DOOR_MIDDLE - 0.95, 0.04, 0)), 270),
               p.door('shop_narrow', local((DOOR_MIDDLE + 0.95, 0.04, 0)), 90)]
yard_doors = [p.door('steel', local((BACK_DOOR[0] - 0.03, 8.32, 0)), 270), p.door('steel', local((BACK_DOOR[1] + 0.03, 8.32, 0)), 90),
              p.door('steel', local((YARD_DOOR[0] - 0.03, 10.86, 0)), 270)]
p.door('panel', local((TOILET_DOOR[0] - 0.03, 8.23, 0)), 270)
p.door('steel', local((STORE_DOOR[1] + 0.03, 8.23, 0)), 90)

# ---------------------------------------------------------------------------------------------------------------- the building
building = p.building
PAINTED = ('sw_storewin01', 'sw_door17', 'alleydoor2')
parts = []
for q in building.parts:
    v = q.v[q.t]
    here = (v[:, :, 1].min(1) > 19.6) & (v[:, :, 1].max(1) < 32.8)
    painted = [i for i in np.flatnonzero(here) if q.texture(i) in PAINTED]
    if painted:
        q = q.keep(np.setdiff1d(np.arange(len(q.t)), painted))
    q = cut.part(q, np.minimum(local((YARD_DOOR[0], 10.6, 0.0)), local((YARD_DOOR[1], 11.0, DOOR_HIGH))),
                 np.maximum(local((YARD_DOOR[0], 10.6, 0.0)), local((YARD_DOOR[1], 11.0, DOOR_HIGH))))
    parts.append(q)

# The building has no end wall below its parapet on the left: only the wall of the next yard hides that. We close it in the building
# model, so that nobody looks into the room from there.
END, END_LOW, END_HIGH = -0.12, STREET, 2.8
v = np.array([local((END, b, z)) for a, b in zip(pieces(-0.04, ANNEX_FRONT), pieces(-0.04, ANNEX_FRONT)[1:])
              for b, z in ((b, END_LOW), (a, END_LOW), (a, END_HIGH), (b, END_HIGH))])
faces = [(i + a, i + b, i + c) for i in range(0, len(v), 4) for a, b, c in ((0, 1, 2), (0, 2, 3))]
along = v @ np.array((1.0, 0.0, 0.0))
uv = np.stack([along * 0.4, -v[:, 2] * 0.4], 1)
like = next(q for q in building.parts for m in q.materials if m['texture'] == 'alleywall3')
parts.append(dff.Part(v, faces, np.zeros(len(faces), int), [dff.material('alleywall3')], uv, np.tile((0.0, 1.0, 0.0), (len(v), 1)),
                      np.tile(like.day.mean(0), (len(v), 1)).astype(np.uint8), np.tile(like.night.mean(0), (len(v), 1)).astype(np.uint8),
                      flags=like.flags))

solid = building.collision


def hollow(solid, a, b):
    a, b = local(a), local(b)
    return cut.collision(solid, np.minimum(a, b), np.maximum(a, b))


solid = hollow(solid, (-0.02, -0.11, -0.03), (WIDE + 0.02, DEEP + 0.02, HIGH))
solid = hollow(solid, (TOILET[0] - 0.02, DEEP, -0.03), (STORE[1] + 0.02, ANNEX_BACK + 0.02, ANNEX_HIGH))
solid = hollow(solid, (BACK_DOOR[0], DEEP - 0.1, 0.0), (BACK_DOOR[1], 8.45, DOOR_HIGH))
solid = hollow(solid, (YARD_DOOR[0], ANNEX_BACK - 0.1, 0.0), (YARD_DOOR[1], 10.98, DOOR_HIGH))
p.change_building(parts, solid)

# A box of the game that stands for this building reaches into the room. It would hide what is behind it.
p.map_lines.append('NoOccluder=1381.41, 301.371, 18.2722')
p.remove_door('X7_11S', 1357.0, 307.9)

# ---------------------------------------------------------------------------------------------------------------- people and sound
low, high = p.box()
p.ini = '''[Indoor.LocalsTavern]
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
Name=BAR1
Sky=4
Windows=1
''' % (low[0], low[1], low[2] - 0.3, high[0], high[1], high[2] + 0.4)

# (model, (u, v), height over a standing person, look, animation, what they do)
CROWD = [(161, (0.88, 3.7), 0.0, (1, 0), 'BAR, Barserve_loop', 'the bartender, behind the counter'),
         (159, (2.42, 1.9), 0.25, (-1, 0), 'INT_OFFICE, OFF_Sit_Drink', 'drinks on the first stool'),
         (202, (3.0, 7.35), 0.0, (1, 0), 'INT_OFFICE, OFF_Sit_Idle_Loop', 'sits in the booth, on its left bench'),
         (158, (8.95, 1.75), 0.0, (0, 1), 'POOL, POOL_Idle_Stance', 'plays pool, at the near end of the table'),
         (198, (10.40, 1.65), 0.35, (1, 0), 'FOOD, FF_Sit_Look', 'sits at the table by the right window')]
p.ini += '\n[Crowd.LocalsTavern]\nCenter=%.2f,%.2f,%.2f\nRadius=45\n' % tuple(world((6.3, 4.0, 1.0))) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, model, *world((*at, 1.0 + up)), heading(*look), i + 1, anim)
    for i, (model, at, up, look, anim, _) in enumerate(CROWD))

# Guests from the street: 1 before the door, 2 inside, then past the tables to the bar and to the jukebox.
NODES = ((DOOR_MIDDLE, -2.3), (DOOR_MIDDLE, 1.0), (DOOR_MIDDLE, 3.4), (3.0, 3.35), (2.9, 5.85), (6.4, 6.2), (10.2, 6.6))
way = lambda q, z=0.0: '%.2f,%.2f,%.2f' % tuple(world((*q, z + 1.0)))
p.ini += '\n[Shop.LocalsTavern]\nCenter=%s\nRadius=45\nPickRadius=30\nMax=2\nInterval=25,60\nOutside=1\nExit1=%s\nExit2=%s\n' % (
    way((6.3, 4.0)), way((-7.0, -2.6), STREET), way((19.0, -2.6), STREET))
p.ini += ''.join('Node%d=%s\n' % (i + 1, way(q, STREET if i == 0 else 0.0)) for i, q in enumerate(NODES))
p.ini += 'Links=1-2,2-3,3-4,4-5,3-6,6-7\nSpot1=5, %d\nSpot2=7, %d\nPay=4, %d\n' % (heading(-1, 0), heading(0, 1), heading(-1, 0))

music.add(p, 'jukebox', local((JUKE[0], DEEP - 0.55, 1.1)), 'K-Rose', hours=(11, 24), volume=0.55, reach=16, doors=front_doors)

# ---------------------------------------------------------------------------------------------------------------- checks and pictures
p.street = world((DOOR_MIDDLE, -2.2, STREET + 1.0))
p.goals = {name: world((*at, 0.5)) for name, at in {
    'inside the front door': (DOOR_MIDDLE, 1.0), 'at the bar': (3.1, 3.35), 'behind the counter': (0.9, 3.0), 'at the booth': (3.85, 6.1),
    'at the pool table': (7.6, 3.4), 'at the jukebox': (10.25, 6.9), 'by the right window': (10.0, 0.9), 'the toilet': (8.9, 9.4),
    'the store room': (11.2, 9.3), 'the yard': (BACK_DOOR[0] + 0.9, 11.6)}.items()}


def opening(u0, v0, z0, u1, v1, z1):
    p.openings.append({'low': (u0, v0, z0), 'high': (u1, v1, z1), 'axis': 1, 'rows': F_ROWS, 'origin': world((0, 0, 0))})


for x0, x1 in WINDOWS:
    opening(x0, 0.0, SILL, x1, FRONT, HEAD)
opening(DOORWAY[0], 0.0, 0.0, DOORWAY[1], FRONT, DOOR_HIGH)
opening(BACK_DOOR[0], DEEP, 0.0, BACK_DOOR[1], 8.38, DOOR_HIGH)
opening(YARD_DOOR[0], ANNEX_BACK, 0.0, YARD_DOOR[1], 10.92, DOOR_HIGH)
EYES = [world((*f, 1.65)) for f in ((DOOR_MIDDLE, 1.0), (DOOR_MIDDLE, 4.0), (DOOR_MIDDLE, 7.3), (3.0, 3.3), (0.9, 4.0), (10.6, 3.0),
                                    (10.2, 6.7), (5.0, 6.8), (10.4, 9.4), (8.9, 9.0), (3.0, 1.0), (10.0, 0.9))]


def views():
    folder = p.save()
    things = p.things()

    def eye(e, t, size=(800, 500), fov=75, **kw):
        return scene.picture(things, world(e), world(t), size, fov, **kw)

    eye((7.3, 0.4, 2.25), (3.4, 6.0, 0.7), (1600, 900), 92).save(os.path.join(folder, 'progress.png'))
    shots = [eye((6.3, -12.0, 2.2), (6.3, 0, 1.6)), eye((-3.0, -5.0, 1.7), (5.0, 1.0, 1.3)),
             eye((6.3, 0.8, 1.7), (2.0, 5.0, 1.0), fov=85), eye((5.6, 1.0, 1.9), (11.0, 6.0, 0.8), fov=88),
             eye((4.0, 6.4, 1.8), (0.0, 2.6, 1.4), fov=80), eye((6.0, 3.2, 1.7), (3.6, 8.1, 1.2), fov=80),
             eye((7.4, 5.8, 1.8), (10.8, 8.0, 1.1), fov=85), eye((5.0, 6.8, 1.7), (7.5, 0.2, 1.3), fov=85),
             eye((11.8, 6.8, 2.2), (4.0, 1.5, 0.8), fov=88), eye((2.6, 4.0, 1.7), (0.0, 7.6, 1.8), fov=80),
             eye((8.8, 8.4, 1.7), (8.9, 10.4, 0.7), fov=90), eye((11.6, 8.5, 1.9), (10.0, 10.3, 0.9), fov=95),
             eye((6.3, 16.0, 3.0), (7.5, 9.0, 1.0)), eye((12.0, 14.5, 1.8), (9.5, 10.0, 1.0)),
             eye((6.3, 4.0, 26), (6.3, 4.1, 0), fov=40, cut=world((0, 0, 2.3))[2]),
             eye((6.3, 4.0, 26), (6.3, 4.1, 0), fov=40, cut=world((0, 0, 1.3))[2], collision=True),
             eye((5.2, -1.6, 1.6), (6.6, 0.1, 1.2)), eye((6.4, 2.2, 1.6), (6.4, 0, 1.4))]
    sheet_ = Image.new('RGB', (1600, 500 * len(shots) // 2))
    for i, s in enumerate(shots):
        sheet_.paste(s, (800 * (i % 2), 500 * (i // 2)))
    sheet_.save(os.path.join(folder, 'views.png'))


p.explain('seats: new at (2.76, 20.28)', 'these are the beer barrels in the yard room, and nobody sits on them')
p.explain('ws_boxhouse_wins1 is still painted glass', 'the high window over the yard is above the ceiling of the room, in the roof space')

if __name__ == '__main__':
    views()
    problems = sets.clashes(p) + p.check(EYES)
    for problem in problems:
        print(problem)
    print('every check passed' if not problems else '%d problems' % len(problems))
