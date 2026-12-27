"""Misty's, the bar in Garcia, San Fierro: white painted brick, grey planks, a dark wooden bar under its hanging cabinet, a long
tufted bench under the windows, a jukebox, a pool table, two arcade machines and a toilet.

The room is behind the whole painted front of Misty's, two banks of windows with the door between them, and it has a third bank on
the side street. Everything inside is laid out in the frame F of the front: x goes along the front, to the right of someone who looks at it from the street, y goes into the
building, z is the height over the floor.

The bar of the game (BAR2) stays as it is for the other two buildings that use it. Our doors lead back to it during a date.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import looks
import music
import pictures
import scene
import txd
from place import Place
import sets

p = Place('MistysGarcia', 'haightshop_sfs02', (-2232, -91), 18860)
# The game starts its pool script on this model, so it must not be joined with other furniture (kit/pack.py).
looks.MACHINES.add(2964)

# The floor, 2 cm over the pavement. x = 0 is the north end of the front, y = 0 the plane of the painted windows.
ORIGIN = np.array((-9.5, 10.45, -8.045))
F = np.array(((0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)))  # rows: model_point = f @ F + ORIGIN
F_ROWS = F @ p.building.rows


def local(f):
    """From F to the frame of the building."""
    return np.asarray(f, float) @ F + ORIGIN


def world(f):
    return p.world(local(f))[0]


def turn(degrees):
    a = np.radians(degrees)
    return np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])


LEFT, RIGHT, FRONT, BACK, CEILING = 0.41, 16.15, 0.2, 8.5, 3.25
# The painted banks of windows are 6.11 m wide. Under POSTERS there is a wooden panel with bills on it, above it one looks through.
BANK = 6.11
SILL, POSTERS, HEAD = 0.235, 1.0, 2.94
# (the left end of the painting as seen from outside, the direction to its right end, the direction into the room, and from where to
# where our opening goes, in metres along the painting). The third one is on the side street, on the left wall of the room.
WINDOWS = (((0.30, 0.0), (1, 0), (0, 1), 0.25, 6.09),
           ((9.82, 0.0), (1, 0), (0, 1), 0.02, 6.09),
           ((0.21, 8.88), (0, -1), (1, 0), 0.58, 6.11))


def on_window(k, s, d, z):
    """A point of window k: s metres along its painting, d metres from the painted plane into the room."""
    (x, y), a, n, _, _ = WINDOWS[k]
    return np.array((x + a[0] * s + n[0] * d, y + a[1] * s + n[1] * d, z), float)
DOORWAY = (7.09, 8.51)  # the opening that the door covers
DOOR_HIGH = 2.36
TOILET_X, TOILET_Y = 13.9, 6.1
TOILET_DOOR = (14.2, 15.09)

# ---------------------------------------------------------------------------------------------------------------- textures
for name in ('gb_nastybar01', 'gb_nastybar03', 'gb_nastybar04', 'gb_nastybar05', 'gb_nastybar06', 'gb_nastybar08', 'gb_nastybar09', 'gb_nastybar15',
             'gb_nastybar17', 'cj_nastybar_d3', 'cj_nastybar_d5'):
    p.texture(name, like=('cj_bar2', name))
p.texture('mi_sign', like=(p.original.archive, 'ws_mistys_bar'))
for archive, name in (('contachou1_lae2', 'cj_wood1'), ('contachou1_lae2', 'metalic_64')):
    p.texture(name, like=(archive, name))
sets.glass(p)
p.texture('mi_white', Image.new('RGB', (16, 16), (245, 245, 242)), plain=True)

PHOTOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'photos')
VIEWS = {'bridge': ((-2585, 1280, 42), (-2690, 1560, 50)), 'hill': ((-2040, 920, 62), (-2250, 920, 52))}


def photo(name):
    path = os.path.join(PHOTOS, name + '.png')
    if not os.path.exists(path):
        os.makedirs(PHOTOS, exist_ok=True)
        eye, target = VIEWS[name]
        pictures.photo(eye, target, (512, 384), radius=450, old=True, lod=True).save(path)
    return Image.open(path).convert('RGB')


for name in VIEWS:
    mount = Image.new('RGB', (512, 512), (226, 218, 196))
    mount.paste(photo(name).resize((480, 360), Image.LANCZOS), (16, 76))
    p.texture('mi_' + name, mount.crop((0, 56, 512, 456)).resize((512, 512), Image.LANCZOS))


def font(size, name):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(picture, y, text, size, colour, name):
    d = ImageDraw.Draw(picture)
    while d.textlength(text, font=font(size, name)) > picture.size[0] * 0.88:
        size -= 2
    d.text(((picture.size[0] - d.textlength(text, font=font(size, name))) / 2, y), text, font=font(size, name), fill=colour)


def paper(size, colour, seed, grain=5):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


# The one joke, on the slate by the passage to the bar.
slate = paper((512, 256), (38, 46, 44), 3, 4)
centred(slate, 14, "Today's soup:", 62, (228, 228, 214), 'segoepr')
centred(slate, 112, 'BEER', 96, (240, 214, 120), 'segoepr')
p.texture('mi_slate', slate)
note = paper((256, 256), (240, 236, 222), 4)
for i, text in enumerate(('Computer club', 'Tuesdays, 8 pm', 'back table.', 'Bring your own', 'floppies.')):
    centred(note, 30 + 40 * i, text, 30, (30, 45, 100), 'segoepr')
ImageDraw.Draw(note).rectangle((92, 0, 164, 26), fill=(206, 196, 160))
p.texture('mi_note', note)
toilet = paper((256, 128), (232, 226, 208), 5)
centred(toilet, 26, 'TOILET', 66, (150, 40, 30), 'impact')
p.texture('mi_toilet', toilet)
for name, seed, colour, top, big, bottom in (('mi_bill1', 6, (228, 196, 96), 'THURSDAY', 'OPEN MIC', 'bring a song'),
                                             ('mi_bill2', 7, (214, 212, 200), 'SUNDAYS', 'POOL', 'winner stays on')):
    bill = paper((256, 256), colour, seed, 7)
    centred(bill, 24, top, 40, (40, 34, 30), 'impact')
    centred(bill, 88, big, 76, (150, 40, 30), 'impact')
    centred(bill, 196, bottom, 28, (40, 34, 30), 'arialbd')
    p.texture(name, bill)

# ---------------------------------------------------------------------------------------------------------------- meshes
LAMPS = [(1.6, 3.7), (3.3, 1.4), (7.2, 3.2), (4.1, 7.3), (10.6, 1.6), (12.6, 3.7), (14.8, 2.0), (11.2, 7.0), (15.0, 7.3)]
LAMP_Z = 2.76


def lamp_light(points):
    """Warm pools under the lamps, on a darker ground."""
    points = np.atleast_2d(points)
    d = np.stack([np.linalg.norm((points - (x, y, LAMP_Z)) * (1, 1, 0.6), axis=1) for x, y in LAMPS], 1)
    return np.clip(0.66 + 0.36 * np.exp(-(d / 1.8) ** 2).sum(1), 0.66, 1.14)


class Mesh:
    """Flat faces in F, each with a texture and a shade. `solid` faces also go into the collision."""

    def __init__(self):
        self.faces, self.boxes = [], []

    def stop(self, low, high):
        self.boxes.append((tuple(map(float, low)), tuple(map(float, high))))

    def quad(self, points, uv, texture, colour=(255, 255, 255), light=1.0, solid=False, glow=False):
        """points go counter-clockwise as seen from the front. glow: a lamp, which the lamps do not light."""
        points = np.array(points, float)
        light = np.broadcast_to(light, 4).astype(float)
        if not glow:
            light = light * lamp_light(points)
        self.faces.append((points, np.array(uv, float), texture, tuple(colour), light, solid))

    def wall(self, corner, along, up, texture, uv=None, **kw):
        """A rectangle from `corner`, spanned by the edges `along` and `up`. Its front is along x up."""
        c, a, b = np.array(corner, float), np.array(along, float), np.array(up, float)
        if uv is None:
            uv = (0, 0, np.linalg.norm(a), np.linalg.norm(b))
        u0, v0, u1, v1 = uv
        self.quad([c, c + a, c + a + b, c + b], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], texture, **kw)

    def box(self, centre, size, texture, scale=1.0, skip='', uv=None, **kw):
        """A box. skip: faces to leave out, of 'xXyYzZ' (small letter for the low side). uv: the same part of the texture on every face."""
        h = np.array(size, float) / 2
        if kw.pop('solid', False):
            self.stop(np.array(centre) - h, np.array(centre) + h)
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
                self.wall(c + centre, 2 * w * right, 2 * t * up, texture, uv=uv or (0, 0, 2 * w * scale, 2 * t * scale), **kw)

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
            uv = [(i / sides, 1), ((i + 1) / sides, 1), ((i + 1) / sides, 0), (i / sides, 0)]
            side = dict(kw, light=kw.get('light', 1.0) * (1.0 if kw.get('glow') else 0.82 + 0.3 * abs(np.cos(2 * np.pi * (i + 0.5) / sides + 0.6))))
            self.quad(points, uv, texture, **side)
            if inside:
                self.quad(points[::-1], uv[::-1], texture, **side)
            if caps:
                for centre, rr, pts in ((start, radius, (b, a)), (end, r1, (a, b))):
                    self.quad([centre, centre + pts[0] * rr, centre + pts[1] * rr, centre], [(.5, .5), (0, 0), (1, 0), (.5, .5)], texture, **kw)

    def make(self, day=160, night=140):
        v, t, mat, uv, normal, shade_day, shade_night, materials, keys = [], [], [], [], [], [], [], [], {}
        solid_v, solid_t = [], []
        warm = np.array((1.0, 0.91, 0.77))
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
        part = dff.Part(v, t, mat, materials, uv, np.array(normal), np.array(shade_day, np.uint8), np.array(shade_night, np.uint8), 'mistys')
        collision = None
        surface = int(p.original.collision.mat[0]) if len(p.original.collision.mat) else 0
        if solid_t or self.boxes:
            collision = col.Collision('new', 0)
            collision.boxes = [(*low, *high, surface, 0, 0, 0) for low, high in self.boxes]
        if solid_t:
            collision.add_faces(np.array(solid_v), np.array(solid_t), surface)
        return p.make([part], ORIGIN, collision, rows=F_ROWS)


# ---------------------------------------------------------------------------------------------------------------- the shell
shell = Mesh()
CEILING_TINT, FLOOR_TINT = (170, 140, 112), (196, 180, 164)


def pieces(a, b, step=1.0):
    n = max(1, int(np.ceil((b - a) / step - 1e-6)))
    return list(np.linspace(a, b, n + 1))


def panel(a, b, at, z0=0.0, z1=CEILING, mesh=shell):
    """A piece of brick wall with the dark cracked dado of the bar up to 0.95 m. at(s) is the point of the wall at s metres along
    it, and the front of the wall is to the right of the walking direction of s."""
    zs = sorted({z0, z1} | {z for z in (0.95, 1.9, 2.6) if z0 < z < z1})
    shade = lambda z: float(np.interp(z, (0, 0.3, 2.6, CEILING), (0.75, 0.97, 1.0, 0.78)))
    s = pieces(a, b)
    for a0, a1 in zip(s, s[1:]):
        for low, high in zip(zs, zs[1:]):
            points = [at(a0) + (0, 0, low), at(a1) + (0, 0, low), at(a1) + (0, 0, high), at(a0) + (0, 0, high)]
            light = [shade(low), shade(low), shade(high), shade(high)]
            if high <= 0.95:
                uv = [(a0 / 1.6, 1 - low / 0.95), (a1 / 1.6, 1 - low / 0.95), (a1 / 1.6, 1 - high / 0.95), (a0 / 1.6, 1 - high / 0.95)]
                mesh.quad(points, uv, 'gb_nastybar05', light=light, solid=True)
            else:
                uv = [(a0 / 2, -low / 2), (a1 / 2, -low / 2), (a1 / 2, -high / 2), (a0 / 2, -high / 2)]
                mesh.quad(points, uv, 'gb_nastybar03', light=light, solid=True)


panel(LEFT, RIGHT, lambda s: np.array((s, BACK, 0)))
panel(-BACK, -FRONT, lambda s: np.array((RIGHT, -s, 0)))


def wall_with_holes(a, b, holes, at):
    """A wall from a to b metres with openings ((from, z from), (to, z to)). at(s) as for panel()."""
    cuts_s = sorted({a, b} | {h[i][0] for h in holes for i in (0, 1) if a < h[i][0] < b})
    cuts_z = sorted({0, CEILING} | {float(h[i][1]) for h in holes for i in (0, 1) if h[i][1] > 0})
    for s0, s1 in zip(cuts_s, cuts_s[1:]):
        for z0, z1 in zip(cuts_z, cuts_z[1:]):
            middle = ((s0 + s1) / 2, (z0 + z1) / 2)
            if not any(h[0][0] < middle[0] < h[1][0] and h[0][1] < middle[1] < h[1][1] for h in holes):
                panel(s0, s1, at, z0, z1)


# The openings in F: (low corner, high corner, the axis through the wall). From the painted plane to the inner wall.
HOLES = []
for k, (_, _, n, s0, s1) in enumerate(WINDOWS):
    q = np.array((on_window(k, s0, 0.0, SILL), on_window(k, s1, 0.0, HEAD), on_window(k, s0, 0.2, SILL), on_window(k, s1, 0.2, HEAD)))
    HOLES.append((q.min(0), q.max(0), 1 if n[1] else 0))
HOLES.append((np.array((DOORWAY[0], -0.085, -0.3)),  # down to under the floor: one sees the pavement through the door
               np.array((DOORWAY[1], FRONT, DOOR_HIGH)), 1))
# The inner side of the front wall, around the windows and the door.
wall_with_holes(-RIGHT, -LEFT, [((-h[1][0], h[0][2]), (-h[0][0], h[1][2])) for h in (HOLES[0], HOLES[1], HOLES[3])],
                lambda s: np.array((-s, FRONT, 0)))
# The left wall, around the window to the side street.
wall_with_holes(FRONT, BACK, [((HOLES[2][0][1], SILL), (HOLES[2][1][1], HEAD))], lambda s: np.array((LEFT, s, 0)))
# Floor and ceiling in squares, darker along the walls.
for x0, x1 in zip(pieces(LEFT, RIGHT), pieces(LEFT, RIGHT)[1:]):
    for y0, y1 in zip(pieces(FRONT, BACK), pieces(FRONT, BACK)[1:]):
        near = lambda x, y: 0.8 if x in (LEFT, RIGHT) or y in (FRONT, BACK) else 1.0
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        shell.quad([(x, y, 0) for x, y in corners], [(x / 1.7, y / 1.7) for x, y in corners], 'gb_nastybar08', colour=FLOOR_TINT,
                   light=[near(x, y) for x, y in corners], solid=True)
        shell.quad([(x, y, CEILING) for x, y in corners[::-1]], [(y / 1.3, x / 1.3) for x, y in corners[::-1]], 'gb_nastybar04',
                   colour=CEILING_TINT, light=[near(x, y) for x, y in corners[::-1]], solid=True)
for x in (3.3, 6.75, 9.3, 12.6):
    shell.box((x, (FRONT + BACK) / 2, CEILING - 0.08), (0.18, BACK - FRONT, 0.16), 'gb_nastybar06', light=0.8, skip='yYZ')


def between(mesh, p0, p1, texture, **kw):
    """A box between two opposite corners."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    mesh.box((p0 + p1) / 2, np.abs(p1 - p0), texture, **kw)


# The insides of the window openings, from the painted plane to the inner wall, with wooden casings.
for k, (_, a, n, s0, s1) in enumerate(WINDOWS):
    along, deep, up = np.array((*a, 0.0)), np.array((*n, 0.0)) * 0.2, np.array((0, 0, HEAD - SILL))
    shell.wall(on_window(k, s0, 0, SILL), deep, up, 'gb_nastybar06', light=0.85, solid=True)
    shell.wall(on_window(k, s1, 0.2, SILL), -deep, up, 'gb_nastybar06', light=0.85, solid=True)
    shell.wall(on_window(k, s0, 0.2, HEAD), along * (s1 - s0), -deep, 'gb_nastybar06', light=0.7, solid=True)
    shell.wall(on_window(k, s0, 0, SILL), along * (s1 - s0), deep, 'cj_wood1', light=0.9, solid=True)
    for t in (s0 - 0.08, s1):
        between(shell, on_window(k, t, 0.2, SILL), on_window(k, t + 0.08, 0.224, HEAD), 'gb_nastybar06')
    between(shell, on_window(k, s0 - 0.08, 0.2, HEAD), on_window(k, s1 + 0.08, 0.224, HEAD + 0.08), 'gb_nastybar06')
    between(shell, on_window(k, s0 - 0.08, 0.2, SILL - 0.04), on_window(k, s1 + 0.08, 0.24, SILL), 'cj_wood1')
# The same for the doorway.
shell.wall((DOORWAY[0], 0, 0), (0, FRONT, 0), (0, 0, DOOR_HIGH), 'gb_nastybar06', light=0.85, solid=True)
shell.wall((DOORWAY[1], FRONT, 0), (0, -FRONT, 0), (0, 0, DOOR_HIGH), 'gb_nastybar06', light=0.85, solid=True)
shell.wall((DOORWAY[0], FRONT, DOOR_HIGH), (DOORWAY[1] - DOORWAY[0], 0, 0), (0, -FRONT, 0), 'gb_nastybar06', light=0.7, solid=True)
for x in (DOORWAY[0] - 0.04, DOORWAY[1] + 0.04):
    shell.box((x, FRONT + 0.012, DOOR_HIGH / 2), (0.08, 0.024, DOOR_HIGH), 'gb_nastybar06', skip='y')
shell.box(((DOORWAY[0] + DOORWAY[1]) / 2, FRONT + 0.012, DOOR_HIGH + 0.04), (DOORWAY[1] - DOORWAY[0] + 0.16, 0.024, 0.08), 'gb_nastybar06', skip='y')
# The wooden frame that fills the painted doorway around the door: behind the painted surround, up to its old height.
ALU = (150, 154, 156)
for x0, x1, z0, z1 in ((6.72, DOORWAY[0], 0.0, 2.52), (DOORWAY[1], 8.92, 0.0, 2.52), (DOORWAY[0], DOORWAY[1], DOOR_HIGH, 2.52)):
    shell.box(((x0 + x1) / 2, -0.0275, (z0 + z1) / 2), (x1 - x0, 0.115, z1 - z0), 'gb_nastybar01', uv=(0, 0, 1, 1), solid=True, skip='Y')
# A sill of stone under the door, out to the pavement.
shell.wall((DOORWAY[0], -0.15, -0.02), (DOORWAY[1] - DOORWAY[0], 0, 0), (0, FRONT + 0.15, 0.018), 'metalic_64', colour=ALU, light=0.7, solid=True)

# The toilet in the back right corner: two thin walls with a door.
THICK = 0.1


def partition(x0, y0, x1, y1, z0=0.0, z1=CEILING):
    shell.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), 'gb_nastybar03', scale=0.5, solid=True,
              skip='zZ' if z0 == 0 else 'Z')


partition(TOILET_X - THICK, TOILET_Y, TOILET_X, BACK)
partition(TOILET_X, TOILET_Y - THICK / 2, TOILET_DOOR[0], TOILET_Y + THICK / 2)
partition(TOILET_DOOR[1], TOILET_Y - THICK / 2, RIGHT, TOILET_Y + THICK / 2)
partition(TOILET_DOOR[0], TOILET_Y - THICK / 2, TOILET_DOOR[1], TOILET_Y + THICK / 2, 2.07)
shell.make()

# ---------------------------------------------------------------------------------------------------------------- the windows
# Where the map has posters painted on the windows there is now a panel of dark wood with two bills, and glass above it in the
# frames that the painting shows: two units in each bank, the right one with a bar across.
glass, frames = Mesh(), Mesh()
FRAME = (168, 170, 162)
for k, (_, a, n, s0, s1) in enumerate(WINDOWS):
    along = np.array((*a, 0.0))
    frames.wall(on_window(k, s0, 0, SILL), along * (s1 - s0), (0, 0, POSTERS - SILL), 'gb_nastybar01', uv=(0, 0, round((s1 - s0) / 0.76), 1),
                light=1.1, solid=True)
    # its back, seen from the room
    frames.wall(on_window(k, s1, 0.012, SILL), -along * (s1 - s0), (0, 0, POSTERS - SILL), 'gb_nastybar06', light=0.8, solid=True)
    for name, share in (('mi_bill%d' % (k % 2 + 1), 0.12), ('mi_bill%d' % ((k + 1) % 2 + 1), 0.62))[k // 2:]:
        frames.wall(on_window(k, BANK * share, -0.012, SILL + 0.09), along * 0.56, (0, 0, 0.56), name, uv=(0, 0, 1, 1), light=1.15)
    glass.wall(on_window(k, s0, 0.015, POSTERS), along * (s1 - s0), (0, 0, HEAD - POSTERS), 'a51_glass', uv=(0.02, 0.02, 0.14, 0.14),
               colour=(190, 196, 196), solid=True)
    for t, thick in ((s0, 0.09), (BANK * 0.25, 0.05), (BANK * 0.49, 0.14), (BANK * 0.74, 0.05), (s1, 0.09)):
        t = min(max(t, s0 + thick / 2), s1 - thick / 2)
        between(frames, on_window(k, t - thick / 2, -0.003, POSTERS), on_window(k, t + thick / 2, 0.047, HEAD), 'mi_white', colour=FRAME)
    for z in (POSTERS, HEAD - 0.08):
        between(frames, on_window(k, s0 + 0.09, 0.0, z), on_window(k, s1 - 0.09, 0.044, z + 0.08), 'mi_white', colour=FRAME)
    between(frames, on_window(k, BANK * 0.50, 0.002, 2.16), on_window(k, s1 - 0.09, 0.042, 2.22), 'mi_white', colour=FRAME)
glass.make().flags = 0x200004  # seen from both sides, and drawn last
frames.make()

# ---------------------------------------------------------------------------------------------------------------- the things
wood, small = Mesh(), Mesh()
solid_boxes = []  # (what, low, high) in F, to find people who stand in a thing


def solid_thing(what, low, high, mesh=wood):
    mesh.stop(low, high)
    solid_boxes.append((what, np.array(low, float), np.array(high, float)))


def stand(number, x, y, z=0.0, look=(0, -1), what=None):
    """A model of the game with the middle of its box over (x, y) and its lowest point at z. look: where its front faces, in F."""
    thing = p.add(number, (0, 0, 0))
    thing.rows = turn(np.degrees(np.arctan2(look[1], look[0]))) @ p.building.rows
    q = (p.building.local(np.vstack([thing.world(part.v) for part in thing.parts])) - ORIGIN) @ F.T
    move = np.array((x, y, z), float) - ((q.min(0) + q.max(0)) / 2 * (1, 1, 0) + (0, 0, q[:, 2].min()))
    thing.position = p.world(p.building.local(thing.position) + move @ F)[0]
    if what:
        solid_boxes.append((what, q.min(0) + move, q.max(0) + move))
    return thing


# The long tufted bench under the windows and along the back wall, as in the bar of the game.
def bench(x0, x1, wall, towards, mesh=wood):
    """wall: the y of the wall behind it. towards: 1 when people on it look to the back, -1 when they look to the front."""
    y = lambda d: wall + towards * d
    solid_thing('bench', (x0, min(wall, y(0.55)), 0), (x1, max(wall, y(0.55)), 0.46), mesh)
    mesh.stop((x0, min(y(0.0), y(0.17)), 0.46), (x1, max(y(0.0), y(0.17)), 1.02))
    mesh.box(((x0 + x1) / 2, y(0.27), 0.19), (x1 - x0, 0.5, 0.38), 'gb_nastybar06', skip='z')
    cuts = pieces(x0, x1, 1.0)
    for a, b in zip(cuts, cuts[1:]):
        mesh.box(((a + b) / 2, y(0.3), 0.43), (b - a, 0.54, 0.1), 'gb_nastybar09', uv=(0, 0.02, 1, 0.46), skip='z', light=1.1)
        mesh.box(((a + b) / 2, y(0.08), 0.73), (b - a, 0.14, 0.5), 'gb_nastybar09', uv=(0, 0, 1, 0.47), skip='z')
    mesh.box(((x0 + x1) / 2, y(0.08), 1.0), (x1 - x0, 0.17, 0.04), 'cj_wood1', skip='z', light=0.65)


TABLE_TOP = 0.87
bench(0.55, 6.4, FRONT, 1)
bench(9.9, 15.9, FRONT, 1)
bench(9.4, 13.5, BACK, -1)
TABLES = ((1.75, 1.28), (4.9, 1.28), (10.85, 1.28), (14.7, 1.28), (10.35, 7.22), (12.55, 7.22))
for x, y in TABLES:
    stand(2112, x, y)
    solid_boxes.append(('table', np.array((x - 0.6, y - 0.6, 0.0)), np.array((x + 0.6, y + 0.6, 0.9))))
# Stools on the room side of the tables.
for x, y in ((1.75, 2.3), (4.65, 2.32), (10.6, 2.3), (14.9, 2.3), (10.35, 6.28), (12.8, 6.3)):
    stand(1805, x, y, what='stool')
# Bottles and ashtrays on the tables.
for i, (x, y) in enumerate(TABLES):
    if i % 3 != 1:
        stand(1544 if i % 2 else 1543, x - 0.2 + 0.07 * i % 0.4, y + 0.1, TABLE_TOP)
    if i % 4 == 0:
        stand(1543, x + 0.25, y - 0.15, TABLE_TOP)

# ---- the bar: a dark counter with its hanging cabinet, and the shelves behind it.
CX0, CX1, CY0, CY1, TOP = 1.75, 6.5, 5.9, 6.55, 1.1
solid_thing('counter', (CX0, CY0, 0), (CX1, CY1, TOP))
solid_thing('end of the counter', (CX0, CY1, 0), (CX0 + 0.45, BACK, TOP))
for x0, x1, y0, y1 in ((CX0, CX1, CY0, CY1), (CX0, CX0 + 0.45, CY1, BACK - 0.05)):
    wood.box(((x0 + x1) / 2, (y0 + y1) / 2, TOP - 0.03), (x1 - x0 + 0.1, y1 - y0 + (0.1 if y0 == CY0 else 0), 0.06), 'gb_nastybar06', light=1.15)
    wood.box(((x0 + x1) / 2, (y0 + y1) / 2, (TOP - 0.06) / 2), (x1 - x0, y1 - y0, TOP - 0.06), 'gb_nastybar06', skip='zZxXyY')
wood.wall((CX0, CY0, 0), (CX1 - CX0, 0, 0), (0, 0, TOP - 0.06), 'gb_nastybar01', uv=(0, 0, 6, 1), light=1.05)
wood.wall((CX0, BACK - 0.05, 0), (0, CY0 - BACK + 0.05, 0), (0, 0, TOP - 0.06), 'gb_nastybar01', uv=(0, 0, 3, 1), light=1.05)
wood.wall((CX1, CY0, 0), (0, CY1 - CY0, 0), (0, 0, TOP - 0.06), 'gb_nastybar01', uv=(0, 0, 1, 1), light=0.95)
wood.wall((CX1, CY1, 0), (CX0 + 0.45 - CX1, 0, 0), (0, 0, TOP - 0.06), 'gb_nastybar06', light=0.7)
wood.wall((CX0 + 0.45, CY1, 0), (0, BACK - 0.05 - CY1, 0), (0, 0, TOP - 0.06), 'gb_nastybar06', light=0.7)
wood.cylinder((CX0 - 0.02, CY0 - 0.1, 0.16), (CX1 + 0.02, CY0 - 0.1, 0.16), 0.022, 'metalic_64', 8, colour=(190, 160, 90))  # a foot rail
# The hanging cabinet over the counter, with the sign of the house on it.
wood.box(((CX0 + CX1) / 2, CY0 + 0.3, 2.78), (CX1 - CX0 + 0.1, 0.6, 0.06), 'gb_nastybar06')
wood.box(((CX0 + CX1) / 2, CY0 + 0.3, 3.0), (CX1 - CX0, 0.5, 0.42), 'gb_nastybar01', uv=(0, 0, 1, 1), skip='Zy')
wood.wall((CX0, CY0 + 0.05, 2.79), (CX1 - CX0, 0, 0), (0, 0, 0.42), 'gb_nastybar01', uv=(0, 0, 7, 1))
wood.wall((2.75, CY0 - 0.012, 2.81), (2.75, 0, 0), (0, 0, 0.39), 'mi_sign', uv=(0, 0, 1, 1), light=1.25)
# Behind the bar: a cupboard, two shelves of bottles on dark boards, and the optics.
solid_thing('back bar', (CX0 + 0.45, BACK - 0.45, 0), (CX1, BACK, 0.95))
wood.box(((CX0 + 0.45 + CX1) / 2, BACK - 0.22, 0.46), (CX1 - CX0 - 0.45, 0.44, 0.92), 'gb_nastybar01', uv=(0, 0, 3, 1), skip='zY')
wood.box(((CX0 + 0.45 + CX1) / 2, BACK - 0.23, 0.935), (CX1 - CX0 - 0.45, 0.46, 0.03), 'cj_wood1', skip='Y')
wood.wall((2.5, BACK - 0.015, 1.05), (3.6, 0, 0), (0, 0, 1.25), 'gb_nastybar06', light=0.75)
for z in (1.45, 1.92):
    wood.box((4.3, BACK - 0.09, z - 0.015), (3.6, 0.17, 0.03), 'cj_wood1', skip='Y')
for i in range(8):
    stand((1544, 1543)[(i * 5 // 3) % 2], 2.8 + i * 0.43, BACK - 0.1, 1.45)
for i in range(5):
    stand((1543, 1544)[i % 3 == 0], 3.1 + i * 0.6, BACK - 0.1, 1.92)
stand(1545, 5.3, BACK - 0.34, 0.99)
# On the counter.
stand(1542, 3.1, 6.3, TOP)
stand(1542, 5.0, 6.3, TOP)
stand(1548, 3.0, 6.02, TOP)
for x in (2.35, 5.9):
    stand(1543, x, 6.05, TOP)
for x in (2.3, 3.3, 4.3, 5.35):
    stand(2350, x, 5.5, what='stool')

# Kegs in the corner behind the end of the counter.
for x, y, z in ((0.75, 8.18, 0.0), (0.75, 7.67, 0.0), (1.27, 8.18, 0.0), (0.75, 7.95, 0.6)):
    wood.cylinder((x, y, z), (x, y, z + 0.6), 0.23, 'metalic_64', 8, colour=(170, 172, 176))
    for high in (0.1, 0.5):
        wood.cylinder((x, y, z + high - 0.02), (x, y, z + high + 0.02), 0.242, 'metalic_64', 8, caps=False, colour=(96, 98, 102))
solid_thing('kegs', (0.52, 7.44, 0), (1.5, BACK, 1.2))

# ---- the jukebox on the right wall.
JUKE = (RIGHT - 0.29, 5.3)
stand(1732, *JUKE, look=(-1, 0), what='jukebox')

# ---- the pool table under its long lamp, and the arcade machine on the right wall.
POOL = (12.55, 3.75)
stand(2964, *POOL, look=(0, -1), what='pool table')
stand(2778, RIGHT - 0.48, 4.1, look=(-1, 0), what='arcade machine')
for dx in (-0.55, 0.55):
    wood.cylinder((POOL[0] + dx, POOL[1], 2.3), (POOL[0] + dx, POOL[1], CEILING), 0.008, 'metalic_64', 4, caps=False)
wood.box((POOL[0], POOL[1], 2.22), (1.5, 0.42, 0.18), 'mi_white', colour=(46, 92, 66), skip='z')
small.wall((POOL[0] - 0.75, POOL[1] + 0.21, 2.131), (1.5, 0, 0), (0, -0.42, 0), 'mi_white', uv=(0, 0, 1, 1), colour=(255, 234, 180),
           glow=True, light=1.45)

# The cue rack on the side of the toilet, near the pool table: a board, four cues and the balls in their triangle.
RX, RY = TOILET_X - THICK, 6.55
small.box((RX - 0.013, RY, 1.53), (0.025, 0.74, 1.34), 'cj_wood1')
for z in (0.97, 1.82):
    small.box((RX - 0.055, RY, z), (0.06, 0.66, 0.06), 'mi_white', colour=(96, 66, 44))
for i in range(4):
    y = RY + 0.27 - 0.11 * i
    small.cylinder((RX - 0.06, y, 1.0), (RX - 0.06, y, 1.42), 0.016, 'mi_white', 6, colour=(88, 44, 30))
    small.cylinder((RX - 0.06, y, 1.42), (RX - 0.06, y, 2.12), 0.011, 'mi_white', 6, colour=(216, 180, 124))
    small.cylinder((RX - 0.06, y, 2.12), (RX - 0.06, y, 2.15), 0.012, 'mi_white', 6, colour=(62, 92, 172))
small.box((RX - 0.075, RY - 0.20, 1.335), (0.11, 0.29, 0.03), 'mi_white', colour=(96, 66, 44))
BALLS = ((226, 184, 30), (40, 70, 160), (180, 36, 28), (90, 40, 110), (226, 110, 26), (30, 110, 60), (120, 30, 36), (24, 22, 22))
n = 0
for row, count in enumerate((4, 3, 2, 1)):
    for i in range(count):
        y = RY - 0.20 - 0.058 * (i - (count - 1) / 2)
        z = 1.377 + 0.05 * row
        small.cylinder((RX - 0.05, y, z), (RX - 0.095, y, z), 0.028, 'mi_white', 7, colour=BALLS[n % len(BALLS)], light=1.3)
        n += 1

# ---- the toilet.
stand(2525, 15.55, BACK - 0.36, look=(0, -1))
solid_boxes.append(('toilet', np.array((15.25, BACK - 0.7, 0.0)), np.array((15.85, BACK, 1.0))))
stand(2523, RIGHT - 0.31, 6.9, look=(-1, 0))
small.wall((RIGHT - 0.006, 7.2, 1.3), (0, -0.6, 0), (0, 0, 0.75), 'mi_white', uv=(0, 0, 1, 1), colour=(168, 188, 196), light=1.2)
p.mirror('MistysGarcia', [world((RIGHT - 0.026, y, z)) for y, z in ((7.2, 1.3), (6.6, 1.3), (6.6, 2.05), (7.2, 2.05))], deep=2.0)
for dy in (-0.32, 0.32):
    small.box((RIGHT - 0.012, 6.9 + dy, 1.675), (0.022, 0.04, 0.79), 'metalic_64', skip='X')


def hanging(x, y, z, facing, wide, high, texture, uv=(0, 0, 1, 1), frame=True, light=1.05, mesh=small):
    """A picture on a wall. (x, y) is on the wall, z the middle. facing: 'x', '-x', 'y' or '-y'."""
    n = np.array({'x': (1, 0, 0), '-x': (-1, 0, 0), 'y': (0, 1, 0), '-y': (0, -1, 0)}[facing], float)
    right = np.cross((0, 0, 1.0), n)
    c = np.array((x, y, z), float) + n * 0.022
    mesh.wall(c - right * wide / 2 - (0, 0, high / 2), right * wide, (0, 0, high), texture, uv=uv, light=light)
    if frame:
        for side in (-1, 1):
            mesh.box(c + side * right * (wide / 2 + 0.015) - n * 0.01, tuple(abs(right) * 0.03 + abs(n) * 0.022 + np.array((0, 0, high + 0.06))), 'cj_wood1')
            mesh.box(c + (0, 0, side * (high / 2 + 0.015)) - n * 0.01, tuple(abs(right) * wide + abs(n) * 0.022 + np.array((0, 0, 0.03))), 'cj_wood1')


# The paintings on the brick that people know from the bar: the dragon at the right end, the gold stone calendar at the back.
hanging(RIGHT, 2.0, 1.98, '-x', 2.9, 1.9, 'cj_nastybar_d3', frame=False)
hanging(8.0, BACK, 1.95, '-y', 2.2, 2.2, 'cj_nastybar_d5', uv=(0.2, 0, 0.8, 1), frame=False)
hanging(LEFT, 1.0, 1.75, 'x', 0.62, 0.62, 'mi_slate', uv=(0, 0, 1, 1), frame=False)
# The price list of summer 1992, at the passage to the bar.
hanging(6.53, BACK, 1.65, '-y', 0.6, 1.2, 'gb_nastybar17', uv=(0.01, 0.0, 0.49, 1.0))
# Old pictures of the city, and the note of the computer club, over the back table.
hanging(10.35, BACK, 1.75, '-y', 0.86, 0.72, 'mi_bridge')
hanging(12.55, BACK, 1.75, '-y', 0.86, 0.72, 'mi_hill')
hanging(11.45, BACK, 1.62, '-y', 0.3, 0.3, 'mi_note', frame=False)
hanging((TOILET_DOOR[0] + TOILET_DOOR[1]) / 2, TOILET_Y - THICK / 2, 2.3, '-y', 0.5, 0.25, 'mi_toilet', frame=False)
# Beer signs and posters of the game.
stand(2660, 2.0, BACK - 0.03, 2.3, look=(0, -1))
stand(2662, 11.45, BACK - 0.03, 2.18, look=(0, -1))
stand(2695, TOILET_X - THICK - 0.03, 7.3, 1.1, look=(-1, 0))

# ---- hanging lamps with red shades.
for x, y in LAMPS:
    if (x, y) == (12.6, 3.7):
        continue  # the pool table has its own
    small.cylinder((x, y, LAMP_Z + 0.16), (x, y, CEILING - 0.02), 0.006, 'metalic_64', 4, caps=False, colour=(60, 56, 54))
    small.cylinder((x, y, LAMP_Z + 0.17), (x, y, LAMP_Z - 0.02), 0.045, 'mi_white', 10, end_radius=0.19, caps=False, inside=True, colour=(128, 40, 32))
    small.cylinder((x, y, LAMP_Z + 0.01), (x, y, LAMP_Z + 0.09), 0.04, 'mi_white', 8, colour=(255, 232, 170), light=1.6, glow=True)

wood.make()
small.make()

# ---------------------------------------------------------------------------------------------------------------- doors
# The door of the map stays where it is, as a shop door that one looks through.
p.remove_door('BAR2', -2242.7, -88.3)
p.date_door('BAR2')
front_door = p.swap_door('gen_doorext18', 'shop')
toilet_door = p.door('panel', local((TOILET_DOOR[0] - 0.03, TOILET_Y, 0.0)), 270)

# ---------------------------------------------------------------------------------------------------------------- the building
def around_window(k, s0, s1, z0, z1):
    q = np.array((on_window(k, s0, -0.75, z0), on_window(k, s1, 0.22, z1)))
    return tuple(q.min(0)), tuple(q.max(0))


cuts = [around_window(k, w[3], w[4], SILL, HEAD) for k, w in enumerate(WINDOWS)]
door_cut = ((DOORWAY[0] + 0.01, -0.75, -0.05), (DOORWAY[1] - 0.01, FRONT + 0.02, DOOR_HIGH))
room_cut = ((LEFT, FRONT, -0.05), (RIGHT, BACK, CEILING))
tunnel_cut = ((6.6, 0.02, -0.05), (9.0, 2.6, 2.6))  # the dark space behind the painted door
parts = []
for q in p.building.parts:
    for low, high in cuts + [door_cut, room_cut, tunnel_cut]:
        q = cut.part(q, low, high, rows=F, origin=ORIGIN)
    parts.append(q)
solid = p.building.collision
doorway = ((DOORWAY[0] - 0.1, -0.75, -0.05), (DOORWAY[1] + 0.1, FRONT + 0.02, DOOR_HIGH + 0.1))
for low, high in cuts + [doorway, room_cut, tunnel_cut]:
    solid = cut.collision(solid, low, high, rows=F, origin=ORIGIN)
p.change_building(parts, solid)

# The occluder of the game that stands inside this building would hide the room.
p.map_lines.append('NoOccluder=-2230.44, -91.3968, 20.2723')

# ---------------------------------------------------------------------------------------------------------------- people
# (model, (x, y), height over a standing person, look, animation, what they do)
CROWD = [(172, (3.9, 7.25), 0.0, (0, -1), 'BAR, BARman_idle', 'the woman who serves, behind the counter'),
         (101, (4.3, 5.5), 0.25, (0, 1), 'INT_OFFICE, OFF_Sit_Drink', 'drinks on the third stool'),
         (73, (15.1, 5.35), 0.0, (1, 0), 'ON_LOOKERS, lkaround_loop', 'chooses a record at the jukebox'),
         (70, (10.35, 6.28), 0.25, (0, 1), 'INT_OFFICE, OFF_Sit_Idle_Loop', 'sits at the back table, of the computer club'),
         (22, (11.0, 3.75), 0.0, (1, 0), 'POOL, POOL_Idle_Stance', 'plays pool, at the near end of the table')]


def heading(dx, dy):
    x, y = (world((dx, dy, 0)) - world((0, 0, 0)))[:2]
    return round(float(np.degrees(np.arctan2(-x, y)))) % 360


corners = np.array([world((x, y, z)) for x in (LEFT, RIGHT) for y in (0.0, BACK) for z in (-0.5, CEILING + 0.3)])
low, high = corners.min(0), corners.max(0)
p.ini = '''[Indoor.MistysGarcia]
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
Name=BAR2
Sky=4
Windows=1
''' % (*low, *high)
p.ini += '\n[Crowd.MistysGarcia]\nCenter=%.2f,%.2f,%.2f\nRadius=45\n' % tuple(world((8.0, 4.0, 1.0))) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, model, *world((*at, 1.0 + up)), heading(*look), i + 1, anim)
    for i, (model, at, up, look, anim, _) in enumerate(CROWD))

# Guests from the street. 1 is before the door.
MIDDLE = (DOORWAY[0] + DOORWAY[1]) / 2
NODES = ((MIDDLE, -1.8), (MIDDLE, 1.0), (MIDDLE, 3.2), (6.6, 4.7), (6.6, 5.4), (9.6, 5.2), (11.8, 5.2), (14.1, 4.8), (15.0, 4.1),
         (2.4, 3.8), (1.5, 4.6))
way = lambda q: '%.2f,%.2f,%.2f' % tuple(world((*q, 1.0)))
p.ini += '\n[Shop.MistysGarcia]\nCenter=%s\nRadius=45\nPickRadius=30\nMax=2\nInterval=25,60\nOutside=1\nExit1=%s\nExit2=%s\n' % (
    way((8.0, 4.0)), way((30.5, -3.6)), way((31.0, -1.6)))
p.ini += ''.join('Node%d=%s\n' % (i + 1, way(q)) for i, q in enumerate(NODES))
p.ini += 'Links=1-2,2-3,3-4,4-5,3-6,6-7,7-8,8-9,4-10,10-11\nSpot1=7, %d\nSpot2=9, %d\nSpot3=11, %d\nPay=5, %d\n' % (
    heading(0, -1), heading(1, 0), heading(-1, 0), heading(0, 1))

JUKE_FRONT = (JUKE[0] - 0.3, JUKE[1], 1.15)
music.add(p, 'jukebox', local(JUKE_FRONT), 'K-DST', hours=(12, 24), volume=0.55, reach=16)

# ---------------------------------------------------------------------------------------------------------------- checks and pictures
p.street = world((MIDDLE, -2.0, 1.0))
p.goals = {name: world((*at, 0.5)) for name, at in {
    'inside the door': (MIDDLE, 1.0), 'at the bar': (6.0, 5.2), 'behind the counter': (4.5, 7.2), 'at the jukebox': (14.9, 5.35),
    'by the left tables': (2.3, 3.0), 'at the pool table': (12.5, 5.2), 'at the arcade machines': (14.9, 4.1),
    'at the back tables': (11.45, 5.9), 'the toilet': (14.6, 7.2)}.items()}
for low_, high_, axis in HOLES:
    p.openings.append({'low': tuple(low_), 'high': tuple(high_), 'axis': axis, 'rows': F_ROWS, 'origin': world((0, 0, 0))})
EYES = [world((*f, 1.65)) for f in ((MIDDLE, 1.0), (MIDDLE, 3.5), (3.0, 3.6), (1.0, 5.0), (0.9, 7.3), (4.0, 5.0), (4.5, 7.3), (6.9, 7.2),
                                    (9.5, 3.0), (12.5, 2.2), (12.5, 5.6), (15.0, 3.6), (14.6, 7.2), (9.2, 6.2))]


def own_checks():
    """People who stand in furniture, and a floor that is not solid."""
    out = []
    for model, (x, y), up, _, _, _ in CROWD:
        out += ['ped %d stands in %s' % (model, name) for name, lo, hi in solid_boxes
                if not up and lo[2] < 1.7 and hi[2] > 0.1 and lo[0] - 0.2 < x < hi[0] + 0.2 and lo[1] - 0.2 < y < hi[1] + 0.2]
    tri = np.vstack([t.solid() for t in p.room if len(t.solid())])
    tri = (p.building.local(tri.reshape(-1, 3)) - ORIGIN) @ F.T
    tri = tri.reshape(-1, 3, 3)
    flat = tri[(abs(tri[:, :, 2]) < 0.01).all(1)]
    area = np.linalg.norm(np.cross(flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0]), axis=1).sum() / 2
    want = (RIGHT - LEFT) * (BACK - FRONT)  # flat faces at floor height
    print('note: solid floor %.1f m2 of %.1f' % (area, want))
    if area < want - 0.1:
        out.append('the floor of the room is not solid everywhere')
    return out


def views():
    folder = p.save()
    things = p.things()

    def eye(e, t, size=(800, 500), fov=75, **kw):
        return scene.picture(things, world(e), world(t), size, fov, **kw)

    eye((8.4, 0.5, 2.3), (4.0, 6.4, 0.8), (1600, 900), 95).save(os.path.join(folder, 'progress.png'))
    shots = [eye((7.8, -12.0, 2.0), (7.8, 0, 1.7), fov=80), eye((-3.0, -5.0, 1.7), (6.0, 1.0, 1.4)),
             eye((7.8, 0.8, 1.7), (2.0, 5.5, 1.0), fov=90), eye((7.6, 0.8, 1.9), (13.0, 5.0, 0.8), fov=90),
             eye((5.0, 4.0, 1.8), (0.0, 4.0, 1.4), fov=85), eye((4.0, 3.0, 1.7), (4.2, 8.4, 1.5), fov=80),
             eye((9.0, 3.6, 1.8), (11.8, 8.4, 1.1), fov=80), eye((9.0, 5.2, 1.7), (15.8, 2.6, 1.0), fov=80),
             eye((6.0, 5.4, 1.7), (3.0, 0.2, 1.2), fov=85), eye((10.5, 5.8, 1.7), (13.4, 0.2, 1.1), fov=85),
             eye((2.0, 4.8, 1.7), (0.6, 8.4, 1.1), fov=75), eye((14.4, 6.5, 1.9), (15.8, 8.4, 0.8), fov=90),
             eye((7.0, 7.4, 1.7), (1.0, 5.0, 1.0), fov=85), eye((13.5, 5.0, 1.8), (7.5, 8.4, 1.3), fov=80),
             eye((8.1, 8.0, 46), (8.1, 8.05, 0), fov=25, cut=world((0, 0, 2.4))[2]),
             eye((8.1, 8.0, 46), (8.1, 8.05, 0), fov=25, cut=world((0, 0, 1.3))[2], collision=True),
             eye((7.8, -1.9, 1.6), (7.8, 0.0, 1.3)), eye((6.0, -1.3, 1.6), (7.6, 0.2, 1.3)),
             eye((3.3, -2.6, 1.6), (3.3, 0, 1.4), fov=85), eye((12.9, -2.6, 1.6), (12.9, 0, 1.4), fov=85),
             eye((-4.5, 5.6, 1.7), (0.3, 5.6, 1.4), fov=85), eye((-3.0, -2.5, 1.9), (3.0, 4.0, 1.2), fov=80),
             eye((3.6, 4.6, 1.7), (0.3, 5.6, 1.4), fov=85), eye((5.0, 3.0, 1.7), (0.3, 1.5, 1.4), fov=85)]
    sheet = Image.new('RGB', (1600, 500 * len(shots) // 2))
    for i, s in enumerate(shots):
        sheet.paste(s, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(folder, 'views.png'))


if __name__ == '__main__':
    # The kit reads textures from several threads, which fails when two write the same new one. Read each once before.
    for t in p.things():
        for part in t.parts:
            for m in part.materials:
                if m['texture']:
                    txd.image(t.archive, m['texture'])
    views()
    problems = p.check(EYES) + own_checks()
    print('\n'.join(problems) or 'every check passed')
    print('music: jukebox at world %s' % np.round(world(JUKE_FRONT), 2).tolist())
    for model, at, up, look, anim, what in CROWD:
        print('ped %d %s at %s heading %d: %s' % (model, what, np.round(world((*at, 1.0 + up)), 2).tolist(), heading(*look), anim))
