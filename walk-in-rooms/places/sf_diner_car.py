"""The Last Stop, the metal diner car behind the brick house in San Fierro (teleport DINER2). No shop script: a place to walk into.

A dining car like the old ones: a marble counter with stools along its whole length, navy booths under the windows, a low vaulted
ceiling, quilted steel behind the counter, pink neon and a jukebox. The kitchen is at the far end, with its own door to the car park.

Everything is laid out in the frame of the building: x goes across the car, from the brick house (-) to the car park side with the
long row of windows (+), y along it, from the front door (-) to the kitchen (+). Heights are above the floor of the car, which is
two steps above the doorways, so that people who sit in a booth are seen through the windows.

The room of the game (teleport DINER2) stays as it is for the other diners that use it. Our doors lead back to it during a date.
"""
import copy
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import doors as door_models
import music
import pictures
import scene
import txd
from place import Place
import sets

p = Place('DinerCarSF', 'diner_sfw', (-2524, 1216), 19060)

THRESHOLD = -2.62          # the bottom of the doorways, in the frame of the building
FLOOR = THRESHOLD + 0.25   # the floor of the car
DOWN_AT, STEP_AT = 7.3, 7.0  # |y| beyond DOWN_AT is at the height of the doorway, then one step, then the floor of the car
ORIGIN = np.array((0.0, 0.0, FLOOR))
BACK_X, FRONT_X, END_Y = -3.0, 2.97, 8.35       # the inner faces of the walls
OUTER_X, OUTER_Y = 3.112, 8.492                   # the faces of the building
SILL, HEAD = -1.41 - FLOOR, -0.19 - FLOOR        # the painted windows of the building
DOORWAY = (-0.87, 0.55)
DOOR_TOP = -0.26 - FLOOR
KITCHEN_Y = 6.0                                  # the wall of the kitchen, 0.1 m thick towards +y
KDOOR = (-2.36, -1.47)
HATCH = (-0.55, 1.15, 1.08, 1.72)                # from x, to x, from height, to height
# Window panes of the long side, as |y|: the panes of the painted windows.
PANES = ((0.87, 1.62), (1.91, 3.01), (3.36, 4.44), (4.78, 5.47), (5.87, 7.27))
END_WINDOW = (-2.40, -1.19)                      # the window left of each end door, as seen from the front door


def local(q):
    """(x, y, height over the floor) -> the frame of the building."""
    return np.asarray(q, float) + ORIGIN


def world(q):
    return p.world(local(q))[0]


def turn(degrees):
    a = np.radians(degrees)
    return np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])


# ------------------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(size, colour, seed, amount=4, stains=0.08):
    rng = np.random.default_rng(seed)
    w, h = size
    blotch = np.asarray(Image.fromarray(rng.integers(0, 255, (9, 9), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = np.array(colour, float) * (1 - stains + stains * blotch[..., None] / 255) + rng.normal(0, amount, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def centred(picture, y, words, size, colour, face='arialbd'):
    d = ImageDraw.Draw(picture)
    while d.textlength(words, font=font(size, face)) > picture.size[0] * 0.88:
        size -= 2
    d.text(((picture.size[0] - d.textlength(words, font=font(size, face))) / 2, y), words, font=font(size, face), fill=colour)


def quilt():
    """Stainless steel pressed into diamonds, the wall behind the counter of a dining car."""
    y, x = np.mgrid[0:128, 0:128] / 128.0
    u, v = ((x + y) * 2) % 1.0, ((x - y) * 2) % 1.0
    light = 172 + 18 * (u - 0.5) - 14 * (v - 0.5) + 14 * np.sin(np.pi * u) * np.sin(np.pi * v)
    light[(np.minimum(u, 1 - u) < 0.035) | (np.minimum(v, 1 - v) < 0.028)] = 148
    noise = np.random.default_rng(3).normal(0, 3, light.shape)
    a = np.clip(np.stack([light + noise, light + noise + 2, light + noise + 6], 2), 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def tiles():
    """Small eight-sided tiles of cream stone with a navy dot between them."""
    im = grain((256, 256), (206, 198, 180), 5, 6, 0.14)
    d = ImageDraw.Draw(im)
    for i in range(5):
        for j in range(5):
            x, y = i * 64, j * 64
            d.polygon([(x - 12, y), (x, y - 12), (x + 12, y), (x, y + 12)], fill=(34, 48, 86))
    for k in range(0, 257, 64):
        d.line((k, 0, k, 255), fill=(146, 138, 122), width=2)
        d.line((0, k, 255, k), fill=(146, 138, 122), width=2)
    for i in range(5):
        for j in range(5):
            x, y = i * 64, j * 64
            d.polygon([(x - 12, y), (x, y - 12), (x + 12, y), (x, y + 12)], fill=(34, 48, 86))
    return im


def marble():
    im = grain((256, 256), (212, 208, 200), 8, 3, 0.2)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(9)
    for _ in range(14):
        points = [tuple(rng.integers(0, 256, 2))]
        for _ in range(5):
            points.append((points[-1][0] + rng.integers(-30, 40), points[-1][1] + rng.integers(-14, 15)))
        d.line(points, fill=(150, 148, 146), width=1)
    return im


def chrome():
    y = np.linspace(0, 1, 64)
    light = np.interp(y, (0, 0.18, 0.34, 0.5, 0.72, 0.86, 1), (150, 226, 236, 128, 150, 206, 160))
    a = np.repeat(light[:, None], 64, 1) + np.random.default_rng(4).normal(0, 2, (64, 64))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGB')


def flutes():
    x = np.arange(128) / 128.0
    light = 172 + 34 * np.sin(2 * np.pi * x * 8) + 8 * np.sin(2 * np.pi * x * 16 + 1)
    a = np.repeat(light[None], 64, 0) + np.random.default_rng(6).normal(0, 3, (64, 128))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGB')


def vinyl():
    """Upholstery in rolls with a stitched seam."""
    y, x = np.mgrid[0:128, 0:128] / 128.0
    light = 0.74 + 0.34 * np.sin(np.pi * ((x * 5) % 1.0))
    a = np.array((255, 255, 255)) * np.clip(light + np.random.default_rng(7).normal(0, 0.015, x.shape), 0, 1)[..., None]
    return Image.fromarray(a.astype(np.uint8))


def vault():
    """Cream enamel panels with a seam."""
    im = grain((256, 256), (234, 224, 194), 11, 2, 0.07)
    d = ImageDraw.Draw(im)
    for k in (0, 255):
        d.line((0, k, 255, k), fill=(176, 164, 134), width=2)
    for k in (8, 247):
        for x in range(10, 256, 30):
            d.ellipse((x, k - 2, x + 4, k + 2), fill=(168, 158, 132))
    return im


menu = grain((1024, 256), (28, 40, 74), 12, 3, 0.1)
d = ImageDraw.Draw(menu)
d.rectangle((6, 6, 1017, 249), outline=(214, 190, 130), width=6)
centred(menu, 16, 'THE LAST STOP  -  DINING CAR', 46, (240, 224, 170), 'georgiab')
for x0, items in ((44, (('Two eggs, any way', '1.60'), ('Hash & egg', '2.10'), ('Pancake stack', '1.75'))),
                  (540, (('Patty melt', '2.60'), ('Meat loaf plate', '3.20'), ('Coffee, no limit', '.60')))):
    for i, (what, price) in enumerate(items):
        d.text((x0, 90 + 50 * i), what, font=font(34, 'georgiab'), fill=(236, 236, 228))
        d.text((x0 + 440 - d.textlength(price, font=font(34, 'georgiab')), 90 + 50 * i), price, font=font(34, 'georgiab'), fill=(236, 236, 228))
pies = grain((512, 256), (238, 232, 214), 13, 3, 0.08)
centred(pies, 14, 'PIE BY THE SLICE', 52, (150, 32, 40), 'impact')
for i, words in enumerate(('Cherry  .95', 'Apple  .95', 'Lemon  1.10', 'A la mode, 40 cents more')):
    centred(pies, 82 + 42 * i, words, 34, (34, 44, 80), 'georgiab')
note = grain((256, 256), (240, 232, 205), 14, 4, 0.1)
for i, words in enumerate(('NO CREDIT.', 'Yes, Zero,', 'that means', 'you.', '- the management')):
    centred(note, 24 + 44 * i, words, 36 if i < 4 else 26, (32, 40, 90), 'segoepr')
ImageDraw.Draw(note).rectangle((96, 0, 160, 20), fill=(196, 186, 150))
rest = grain((256, 128), (34, 48, 86), 15, 3)
centred(rest, 34, 'KITCHEN', 56, (236, 228, 204), 'impact')
ImageDraw.Draw(rest).rectangle((5, 5, 250, 122), outline=(236, 228, 204), width=4)
for name, picture in (('nc_quilt', quilt()), ('nc_tiles', tiles()), ('nc_marble', marble()), ('nc_chrome', chrome()),
                      ('nc_flutes', flutes()), ('nc_vinyl', vinyl()), ('nc_vault', vault())):
    p.texture(name, picture, plain=True)
p.texture('nc_menu', menu)
p.texture('nc_pies', pies)
p.texture('nc_note', note)
p.texture('nc_kitchen', rest)
p.texture('nc_white', Image.new('RGB', (16, 16), (245, 245, 242)), plain=True)
sets.glass(p)

PHOTOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'photos')
VIEWS = {'bridge': ((-2585, 1280, 42), (-2690, 1560, 50)), 'hill': ((-2040, 920, 62), (-2250, 920, 52))}
for name, (eye_, target_) in VIEWS.items():
    path = os.path.join(PHOTOS, name + '.png')
    if not os.path.exists(path):
        os.makedirs(PHOTOS, exist_ok=True)
        pictures.photo(eye_, target_, (512, 384), radius=450, old=True, lod=True).save(path)
    mount = Image.new('RGB', (256, 256), (226, 218, 196))
    mount.paste(Image.open(path).convert('RGB').resize((240, 180), Image.LANCZOS), (8, 38))
    p.texture('nc_' + name, mount.crop((0, 30, 256, 226)).resize((256, 256), Image.LANCZOS))


# ------------------------------------------------------------------------------------------------------------- meshes
def amber(points):
    """Warm pools under the lamps on a softer ground."""
    d = np.stack([np.linalg.norm((points - q) * (1, 1, 0.6), axis=1) for q in LIGHTS], 1)
    return np.clip(0.76 + 0.26 * np.exp(-(d / 1.3) ** 2).sum(1), 0.76, 1.12)


BOOTHS = (-4.75, -2.37, 0.0, 2.37, 4.75)
LIGHTS = np.array([(2.1, y, 1.85) for y in BOOTHS] + [(-1.2, y, 2.3) for y in (-4.0, -2.0, 0.0, 2.0, 4.0)] + [(-0.5, 7.2, 2.4), (-0.1, -7.1, 2.4)])


class Mesh:
    """Flat faces over the floor of the car, each with a texture and a shade. `solid` faces also go into the collision."""

    def __init__(self, name):
        self.name, self.faces, self.boxes = name, [], []

    def stop(self, low, high):
        self.boxes.append((tuple(map(float, low)), tuple(map(float, high))))

    def quad(self, points, uv, texture, colour=(255, 255, 255), light=1.0, solid=False, glow=False):
        """points go counter-clockwise as seen from the front. glow: a lamp, which is as bright at night."""
        points = np.array(points, float)
        light = np.broadcast_to(light, 4).astype(float)
        if not glow:
            light = light * amber(points)
        self.faces.append((points, np.array(uv, float), texture, tuple(colour), light, solid, glow))

    def wall(self, corner, along, up, texture, uv=None, scale=1.0, **kw):
        """A rectangle from `corner`, spanned by `along` and `up`. Its front is along x up."""
        c, a, b = np.array(corner, float), np.array(along, float), np.array(up, float)
        if uv is None:
            uv = (0, 0, np.linalg.norm(a) * scale, np.linalg.norm(b) * scale)
        u0, v0, u1, v1 = uv
        self.quad([c, c + a, c + a + b, c + b], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], texture, **kw)

    def toward(self, points, normal, texture, uv=((0, 1), (1, 1), (1, 0), (0, 0)), **kw):
        """A face of four corners in a ring, seen from the side that `normal` points to."""
        points, uv = np.array(points, float), np.array(uv, float)
        n = np.cross(points[1] - points[0], points[2] - points[0]) + np.cross(points[2] - points[0], points[3] - points[0])
        if n @ np.asarray(normal, float) < 0:
            points, uv = points[::-1], uv[::-1]
        self.quad(points, uv, texture, **kw)

    def box(self, low, high, texture, scale=1.0, skip='', uv=None, solid=False, **kw):
        """A box between two corners. skip: faces to leave out, of 'xXyYzZ'. uv: the same part of the texture on every face."""
        low, high = np.minimum(low, high).astype(float), np.maximum(low, high).astype(float)
        centre, h = (low + high) / 2, (high - low) / 2
        if solid:
            self.stop(low, high)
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
                shade = (1.12 if n[2] > 0 else 0.7 if n[2] < 0 else 0.92 if axis == 0 else 1.0) * kw.get('light', 1.0)
                self.wall(c + centre, 2 * w * right, 2 * t * up, texture, uv=uv, scale=scale, **dict(kw, light=1.0 if kw.get('glow') else shade))

    def rod(self, start, end, radius, texture='nc_chrome', sides=8, end_radius=None, caps='top', inside=False, **kw):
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
            side = dict(kw, light=kw.get('light', 1.0) * (1.0 if kw.get('glow') else 0.84 + 0.3 * abs(np.cos(2 * np.pi * (i + 0.5) / sides + 0.6))))
            self.quad(points, uv, texture, **side)
            if inside:
                self.quad(points[::-1], uv[::-1], texture, **side)
            if caps:
                for centre, rr, pts in ((start, radius, (b, a)), (end, r1, (a, b)))[1 if caps == 'top' else 0:]:
                    self.quad([centre, centre + pts[0] * rr, centre + pts[1] * rr, centre], [(.5, .5), (0, 0), (1, 0), (.5, .5)], texture, **kw)

    def make(self):
        v, t, mat, uv, normal, day, night, materials, keys = [], [], [], [], [], [], [], [], {}
        solid_v, solid_t = [], []
        warm = np.array((1.0, 0.93, 0.82))
        for points, q_uv, texture, colour, light, solid, glow in self.faces:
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
                if glow:
                    day.append([int(min(255, 235 * k))] * 3 + [255])
                    night.append([int(min(255, 235 * k))] * 3 + [255])
                else:
                    day.append([int(min(255, 165 * k * w)) for w in warm] + [255])
                    night.append([int(min(255, 138 * k * w)) for w in warm] + [255])
            for tri in ((0, 1, 2), (0, 2, 3)):
                a, b, c = points[list(tri)]
                if np.linalg.norm(np.cross(b - a, c - a)) < 1e-6:
                    continue
                t.append([base + i for i in tri])
                mat.append(keys[key])
                if solid:
                    solid_t.append([len(solid_v) + i for i in range(3)])
                    solid_v += [a, b, c]
        part = dff.Part(v, t, mat, materials, uv, np.array(normal), np.array(day, np.uint8), np.array(night, np.uint8), self.name)
        collision = None
        surface = int(p.original.collision.mat[0]) if len(p.original.collision.mat) else 4
        if solid_t or self.boxes:
            collision = col.Collision('new', 0)
            collision.boxes = [(*low, *high, surface, 0, 140, 0) for low, high in self.boxes]
        if solid_t:
            collision.add_faces(np.array(solid_v), np.array(solid_t), surface)
        return p.make([part], ORIGIN, collision)


shell, glass, frames, fixed, neon = (Mesh(n) for n in ('shell', 'glass', 'frames', 'fixed', 'neon'))
NAVY, CREAM, RED = (40, 58, 108), (236, 226, 196), (168, 40, 46)

# ------------------------------------------------------------------------------------------------------------- the shell
PROFILE = ((-3.0, 2.3), (-2.75, 2.62), (-2.3, 2.86), (-1.5, 2.98), (1.45, 2.98), (2.25, 2.86), (2.72, 2.62), (2.97, 2.3))
# The inner face of the walls, clockwise seen from above, so that every piece faces into the car.
OUTLINE = ((2.97, 7.32), (2.97, 7.3), (2.97, 7.0), (2.97, -7.0), (2.97, -7.3), (2.97, -7.32), (2.90, -7.72), (2.47, -8.19), (1.96, -8.34), (0.57, -8.35), (-0.87, -8.35),
           (-3.0, -8.35), (-3.0, -7.3), (-3.0, -7.0), (-3.0, 7.0), (-3.0, 7.3), (-3.0, 8.35), (-0.87, 8.35), (0.57, 8.35), (1.96, 8.34), (2.47, 8.19), (2.90, 7.72), (2.97, 7.32))


def vault_z(x):
    return float(np.interp(x, *zip(*PROFILE)))


def right_edge(y):
    """The x of the inner face of the long window side at y, which curves in at both ends."""
    pts = sorted((abs(q[1]), q[0]) for q in OUTLINE[:11] if q[0] > 0.6)
    return float(np.interp(abs(y), *zip(*pts)))


def floor_z(y):
    a = abs(y)
    return -0.25 if a > DOWN_AT else -0.125 if a > STEP_AT else 0.0


def wall_holes(a, b):
    """The holes of one piece of the outline, as (from, to, z from, z to) in shares of its length."""
    a, b = np.array(a), np.array(b)
    out = []
    span = lambda axis, lo, hi: sorted(((lo - a[axis]) / (b - a)[axis], (hi - a[axis]) / (b - a)[axis]))
    if abs(a[0] - FRONT_X) < 0.01 and abs(b[0] - FRONT_X) < 0.01:
        for y0, y1 in PANES:
            for sign in (1, -1):
                out.append((*span(1, *sorted((sign * y0, sign * y1))), SILL, HEAD))
    elif a[1] * b[1] > 0 and abs(a[1]) > 7.7:
        ranges = [(*END_WINDOW, SILL, HEAD), (*DOORWAY, -0.25, DOOR_TOP)]
        if a[1] < 0 or a[0] > 0.5 or b[0] > 0.5:
            ranges.append((1.40, 2.84, SILL, HEAD))
        for x0, x1, z0, z1 in ranges:
            if abs(b[0] - a[0]) > 0.02:
                s0, s1 = span(0, x0, x1)
                if s1 > 0 and s0 < 1:
                    out.append((s0, s1, z0, z1))
    return out


def shade(z):
    return float(np.interp(z, (-0.3, 0.1, 1.9, 3.0), (0.78, 0.98, 1.0, 0.86)))


def outline_wall(a, b):
    a3, b3 = np.array((*a, 0.0)), np.array((*b, 0.0))
    length = np.linalg.norm(b3 - a3)
    holes = wall_holes(a, b)
    marks = {0.0, 1.0} | {min(max(h[i], 0), 1) for h in holes for i in (0, 1)}
    marks |= {(x - a[0]) / (b[0] - a[0]) for x, _ in PROFILE if abs(b[0] - a[0]) > 0.02 and 0 < (x - a[0]) / (b[0] - a[0]) < 1}
    marks = sorted(marks)
    for s0, s1 in zip(marks, marks[1:]):
        pa, pb = a3 + (b3 - a3) * s0, a3 + (b3 - a3) * s1
        if s1 - s0 < 1e-4:
            continue
        low = floor_z((pa[1] + pb[1]) / 2)
        tops = vault_z(pa[0]), vault_z(pb[0])
        zs = sorted({low, 0.0, SILL, HEAD, DOOR_TOP, 2.3} | {h[i] for h in holes for i in (2, 3)})
        zs = [z for z in zs if low <= z <= 2.3]
        for z0, z1 in zip(zs, zs[1:] + [None]):
            top = (z1, z1) if z1 is not None else tops
            if max(top) - z0 < 1e-3:
                continue
            middle = ((s0 + s1) / 2, (z0 + top[0]) / 2)
            if any(h[0] < middle[0] < h[1] and h[2] < middle[1] < h[3] for h in holes):
                continue
            # Behind the counter and in the kitchen the wall is quilted steel. Elsewhere wainscot of fluted steel under enamel.
            if a[0] == BACK_X and b[0] == BACK_X:
                texture, colour, k = 'nc_quilt', (255, 255, 255), 1.7
            elif (pa[1] + pb[1]) / 2 > KITCHEN_Y:
                texture, colour, k = 'nc_quilt', (255, 255, 255), 1.7
            elif z0 < SILL - 0.01:
                texture, colour, k = 'nc_flutes', (255, 255, 255), 1.6
            else:
                texture, colour, k = 'nc_vault', (255, 255, 255), 0.6
            points = [pa + (0, 0, z0), pb + (0, 0, z0), pb + (0, 0, top[1]), pa + (0, 0, top[0])]
            u0, u1 = s0 * length * k, s1 * length * k
            uv = [(u0, -z0 * k), (u1, -z0 * k), (u1, -top[1] * k), (u0, -top[0] * k)]
            shell.quad(points, uv, texture, colour, light=[shade(z0), shade(z0), shade(top[1]), shade(top[0])], solid=True)


for a, b in zip(OUTLINE, OUTLINE[1:]):
    outline_wall(a, b)

# The floor, in strips that follow the outline, with the two steps at the doors.
YS = sorted({-END_Y, -8.19, -7.72, -DOWN_AT, -7.32, -STEP_AT, STEP_AT, DOWN_AT, 7.32, 7.72, 8.19, END_Y, -8.34, 8.34}
            | set(np.round(np.arange(-6.5, 6.6, 1.3), 2)))
for y0, y1 in zip(YS, YS[1:]):
    z = floor_z((y0 + y1) / 2)
    for x0, x1 in ((BACK_X, -1.0), (-1.0, 1.0), (1.0, None)):
        points = [(x0, y0, z), (right_edge(y0) if x1 is None else x1, y0, z), (right_edge(y1) if x1 is None else x1, y1, z), (x0, y1, z)]
        shell.quad(points, [(q[0] * 1.25, q[1] * 1.25) for q in points], 'nc_tiles', solid=True,
                   light=[0.8 if q[0] in (BACK_X,) or q[0] > 2.3 else 1.0 for q in points])
for sign in (1, -1):
    for y, z0 in ((DOWN_AT, -0.25), (STEP_AT, -0.125)):
        a, b = (BACK_X, sign * y, z0), (right_edge(y), sign * y, z0)
        shell.toward([a, b, (b[0], b[1], z0 + 0.125), (a[0], a[1], z0 + 0.125)], (0, sign, 0), 'nc_chrome', solid=True)
        # A strip of brass on the nose of each step, so that people see it.
        shell.box((BACK_X, sign * y - 0.04 * sign, z0 + 0.125), (right_edge(y), sign * y, z0 + 0.131), 'nc_white', colour=(176, 140, 72), skip='z')

# The vault. Under the curve of both ends it is cut to the outline.
for y0, y1 in zip(YS, YS[1:]):
    for (xa, za), (xb, zb) in zip(PROFILE, PROFILE[1:]):
        ends = []
        for y in (y0, y1):
            edge = right_edge(y)
            xl, xr = min(xa, edge), min(xb, edge)
            ends.append(((xl, y, vault_z(xl)), (xr, y, vault_z(xr))))
        (a0, b0), (a1, b1) = ends
        if max(b0[0] - a0[0], b1[0] - a1[0]) < 0.01:
            continue
        light = 0.84 if abs(xa + xb) > 3.5 else 0.98
        shell.quad([a0, a1, b1, b0], [(a0[1] * 0.42, a0[0] * 0.9), (a1[1] * 0.42, a1[0] * 0.9), (b1[1] * 0.42, b1[0] * 0.9),
                                      (b0[1] * 0.42, b0[0] * 0.9)], 'nc_vault', light=light, solid=True)
# Chrome ribs across the vault between the booths, and two along it.
for y in (-5.93, -3.56, -1.19, 1.19, 3.56):
    for (xa, za), (xb, zb) in zip(PROFILE, PROFILE[1:]):
        lo, hi = y - 0.045, y + 0.045
        shell.quad([(xa, lo, za - 0.022), (xa, hi, za - 0.022), (xb, hi, zb - 0.022), (xb, lo, zb - 0.022)], [(0, 0), (0, 1), (1, 1), (1, 0)],
                   'nc_chrome', light=1.1)
        for edge, order in ((lo, 1), (hi, -1)):
            points = [(xa, edge, za - 0.022), (xb, edge, zb - 0.022), (xb, edge, zb), (xa, edge, za)]
            shell.quad(points[::order], [(0, 0), (1, 0), (1, 1), (0, 1)][::order], 'nc_chrome', light=0.85)
for x in (-1.5, 1.45):
    shell.box((x - 0.03, -8.3, vault_z(x) - 0.025), (x + 0.03, KITCHEN_Y, vault_z(x)), 'nc_chrome', skip='Z')


# The wall of the kitchen, with its door and the hatch over which the plates go out.
def cross_wall(y, facing, texture, scale):
    holes = ((KDOOR[0], KDOOR[1], 0.0, 2.07), (HATCH[0], HATCH[1], HATCH[2], HATCH[3]))
    xs = sorted({BACK_X, FRONT_X} | {h[i] for h in holes for i in (0, 1)} | {x for x, _ in PROFILE})
    for x0, x1 in zip(xs, xs[1:]):
        zs = sorted({0.0, HATCH[2], HATCH[3], 2.07, 2.3})
        for z0, z1 in zip(zs, zs[1:] + [None]):
            top = (z1, z1) if z1 is not None else (vault_z(x0), vault_z(x1))
            m = ((x0 + x1) / 2, (z0 + top[0]) / 2)
            if max(top) - z0 < 1e-3 or any(h[0] < m[0] < h[1] and h[2] < m[1] < h[3] for h in holes):
                continue
            points = [(x0, y, z0), (x1, y, z0), (x1, y, top[1]), (x0, y, top[0])]
            uv = [(q[0] * scale, -q[2] * scale) for q in points]
            order = 1 if facing < 0 else -1
            shell.quad(points[::order], uv[::order], texture, solid=True,
                       light=[shade(q[2]) for q in points][::order])


cross_wall(KITCHEN_Y, -1, 'nc_quilt', 1.7)
cross_wall(KITCHEN_Y + 0.1, 1, 'nc_quilt', 1.7)
# The ends of that wall, which people in the street see where a window passes it.
for x, facing in ((BACK_X + 0.005, -1), (FRONT_X - 0.005, 1)):
    points = [(x, KITCHEN_Y, 0.0), (x, KITCHEN_Y + 0.1, 0.0), (x, KITCHEN_Y + 0.1, vault_z(x)), (x, KITCHEN_Y, vault_z(x))]
    uv = [(q[1] * 1.7, -q[2] * 1.7) for q in points]
    shell.quad(points[::facing], uv[::facing], 'nc_quilt', light=[shade(q[2]) for q in points][::facing])
for x, sign in ((KDOOR[0], 1), (KDOOR[1], -1)):
    a = np.array((x, KITCHEN_Y if sign > 0 else KITCHEN_Y + 0.1, 0.0))
    shell.wall(a, (0, 0.1 * sign, 0), (0, 0, 2.07), 'nc_chrome', uv=(0, 0, 1, 2), solid=True)
shell.wall((KDOOR[0], KITCHEN_Y + 0.1, 2.07), (KDOOR[1] - KDOOR[0], 0, 0), (0, -0.1, 0), 'nc_chrome', uv=(0, 0, 1, 1))
# The hatch: a steel sill that sticks out on both sides, and its frame.
shell.box((HATCH[0] - 0.06, KITCHEN_Y - 0.16, HATCH[2] - 0.04), (HATCH[1] + 0.06, KITCHEN_Y + 0.26, HATCH[2]), 'nc_chrome', solid=True)
for x0, x1, z0, z1 in ((HATCH[0] - 0.05, HATCH[0], HATCH[2], HATCH[3] + 0.05), (HATCH[1], HATCH[1] + 0.05, HATCH[2], HATCH[3] + 0.05),
                       (HATCH[0], HATCH[1], HATCH[3], HATCH[3] + 0.05)):
    shell.box((x0, KITCHEN_Y - 0.02, z0), (x1, KITCHEN_Y + 0.12, z1), 'nc_chrome')

# ------------------------------------------------------------------------------------------------------------- windows and doorways
FRAME = dict(texture='nc_chrome')
cuts = []        # boxes in the frame of the building that are taken out of the building and its collision


def pane(inner, outer, sill=SILL, head=HEAD, mullions=()):
    """A window along a line: inner points on the wall of the car, outer points on the face of the building, seen from inside left
    to right. Reveals between them, one pane of glass, and a chrome frame."""
    inner, outer = [np.array((*q, 0.0)) for q in inner], [np.array((*q, 0.0)) for q in outer]
    up, top = np.array((0, 0, sill)), np.array((0, 0, head))
    for i0, i1, o0, o1 in zip(inner, inner[1:], outer, outer[1:]):
        shell.toward([i0 + up, o0 + up, o1 + up, i1 + up], (0, 0, 1), 'nc_chrome', light=1.1, solid=True)
        shell.toward([i0 + top, o0 + top, o1 + top, i1 + top], (0, 0, -1), 'nc_chrome', light=0.8, solid=True)
        g0, g1 = i0 + (o0 - i0) * 0.7, i1 + (o1 - i1) * 0.7
        glass.quad([g0 + up, g1 + up, g1 + top, g0 + top], [(0.02, 0.02), (0.14, 0.02), (0.14, 0.14), (0.02, 0.14)], 'a51_glass',
                   colour=(196, 204, 208), solid=True)
        along = (g1 - g0) / np.linalg.norm(g1 - g0)
        inward = np.cross(along, (0, 0, 1.0))
        for z in (sill, head - 0.035):
            frames.wall(g0 + inward * 0.012 + (0, 0, z), g1 - g0, (0, 0, 0.035), uv=(0, 0, 2, 1), **FRAME)
            frames.wall(g1 - inward * 0.012 + (0, 0, z), g0 - g1, (0, 0, 0.035), uv=(0, 0, 2, 1), **FRAME)
            for high_, side in ((z + 0.035, 1), (z, -1)):
                rim = [g0 + inward * 0.012, g1 + inward * 0.012, g1 - inward * 0.012, g0 - inward * 0.012]
                frames.toward([q + (0, 0, high_) for q in rim], (0, 0, side), 'nc_chrome')
    for i, o, next_ in ((inner[0], outer[0], inner[1]), (inner[-1], outer[-1], inner[-2])):
        shell.toward([i + up, o + up, o + top, i + top], next_ - i, 'nc_chrome', solid=True)
        # A round post of the frame at each side, on the face of the wall of the car.
        frames.rod(i + up, i + top, 0.022, sides=6, caps=False)


def opening(low, high, axis):
    p.opening(tuple(local(low)), tuple(local(high)), axis)


for y0, y1 in PANES:
    for sign in (1, -1):
        a, b = sorted((sign * y0, sign * y1))
        pane(((FRONT_X, b), (FRONT_X, a)), ((OUTER_X, b), (OUTER_X, a)))
        cuts.append(((2.5, a, SILL + FLOOR), (3.4, b, HEAD + FLOOR)))
        opening((FRONT_X, a, SILL), (3.095, b, HEAD), 0)
CORNER_IN = ((1.40, -8.34), (1.96, -8.34), (2.47, -8.19), (2.84, -7.79))
CORNER_OUT = ((1.40, -8.49), (1.98, -8.49), (2.545, -8.32), (2.965, -7.87))
for sign in (-1, 1):
    a, b = END_WINDOW
    y_in, y_out = sign * END_Y, sign * OUTER_Y
    # Left to right for someone inside who looks at that end.
    order = 1 if sign > 0 else -1
    pane([(x, y_in) for x in (a, b)][::order], [(x, y_out) for x in (a, b)][::order])
    pane([(x, sign * -y) for x, y in CORNER_IN][::order], [(x, sign * -y) for x, y in CORNER_OUT][::order])
    cuts.append(((a, min(y_in - 0.1 * sign, sign * 9), SILL + FLOOR), (b, max(y_in - 0.1 * sign, sign * 9), HEAD + FLOOR)))
    cuts.append(((1.40, min(sign * 7.72, sign * 9), SILL + FLOOR), (2.93, max(sign * 7.72, sign * 9), HEAD + FLOOR)))
    opening((a, min(sign * END_Y, sign * 8.475), SILL), (b, max(sign * END_Y, sign * 8.475), HEAD), 1)
    opening((DOORWAY[0], min(sign * END_Y, sign * 8.475), -0.25), (DOORWAY[1], max(sign * END_Y, sign * 8.475), DOOR_TOP), 1)
    for i0, i1, o0, o1 in zip(CORNER_IN, CORNER_IN[1:], CORNER_OUT, CORNER_OUT[1:]):
        # One opening for each piece of the curved window, turned with it.
        ends = np.array([(i0[0], -sign * i0[1], 0), (i1[0], -sign * i1[1], 0)])
        outs = np.array([(o0[0], -sign * o0[1], 0), (o1[0], -sign * o1[1], 0)])
        along = ends[1] - ends[0]
        degrees = np.degrees(np.arctan2(along[1], along[0]))
        frame = turn(degrees)
        q = (np.vstack([ends, outs]) - ends[0]) @ frame.T
        deep = q[2:, 1].mean()
        p.opening((q[:, 0].min() - 0.02, min(deep, 0) - 0.01 * (deep > 0), SILL), (q[:, 0].max() + 0.02, max(deep, 0) + 0.01 * (deep < 0), HEAD), 1,
                  degrees=degrees, around=tuple(local(ends[0])))
    # The doorway: the two sides, the top, the sill, and a chrome casing inside.
    xs = DOORWAY
    for x, side in ((xs[0], 1), (xs[1], -1)):
        shell.toward([(x, y_in, -0.25), (x, y_out, -0.25), (x, y_out, DOOR_TOP), (x, y_in, DOOR_TOP)], (side, 0, 0), 'nc_chrome', solid=True)
    shell.toward([(xs[0], y_in, DOOR_TOP), (xs[0], y_out, DOOR_TOP), (xs[1], y_out, DOOR_TOP), (xs[1], y_in, DOOR_TOP)], (0, 0, -1),
                 'nc_chrome', light=0.8, solid=True)
    shell.toward([(xs[0], y_in, -0.25), (xs[0], sign * 8.49, -0.25), (xs[1], sign * 8.49, -0.25), (xs[1], y_in, -0.25)], (0, 0, 1),
                 'nc_chrome', light=0.8, solid=True)
    for x0, x1, z0, z1 in ((xs[0] - 0.07, xs[0], -0.25, DOOR_TOP + 0.07), (xs[1], xs[1] + 0.07, -0.25, DOOR_TOP + 0.07),
                           (xs[0], xs[1], DOOR_TOP, DOOR_TOP + 0.07)):
        shell.box((x0, y_in - 0.02 * sign, z0), (x1, y_in + 0.004 * sign, z1), 'nc_chrome', skip='Y' if sign > 0 else 'y')
    cuts.append(((DOORWAY[0], min(sign * 8.2, sign * 9.0), THRESHOLD), (DOORWAY[1], max(sign * 8.2, sign * 9.0), DOOR_TOP + FLOOR)))
# The dark space behind the front door of the map, and the pieces of metal that close the gaps beside our door there.
recess = ((-0.891, -8.485, -2.70), (0.625, -5.9, -0.085))
for x0, x1, z0, z1 in ((-0.915, -0.87, -0.25, 2.33), (0.55, 0.63, -0.25, 2.33), (-0.87, 0.55, DOOR_TOP, 2.33)):
    frames.box((x0, -8.49, z0), (x1, -8.45, z1), 'nc_chrome', skip='', light=0.9)

# ------------------------------------------------------------------------------------------------------------- the counter
solid_boxes = []


def solid_thing(what, low, high, mesh=fixed):
    mesh.stop(low, high)
    solid_boxes.append((what, np.array(low, float), np.array(high, float)))


CY0, CY1, TOP = -5.2, 4.8, 1.05
solid_thing('counter', (-1.45, CY0, 0), (-0.9, CY1, TOP))
fixed.wall((-0.9, CY0, 0.14), (0, CY1 - CY0, 0), (0, 0, TOP - 0.2), 'nc_flutes', uv=(0, 0, 14, 1), light=1.05)
fixed.box((-1.43, CY0, 0), (-0.93, CY1, 0.14), 'nc_white', colour=(40, 42, 50), skip='zZ')
fixed.wall((-1.45, CY1, 0.14), (0, CY0 - CY1, 0), (0, 0, TOP - 0.2), 'nc_quilt', uv=(0, 0, 17, 1.5), light=0.85)
for y, order in ((CY0, -1), (CY1, 1)):
    a, b = ((-0.9, y, 0.14), (-0.55, 0, 0)) if order > 0 else ((-1.45, y, 0.14), (0.55, 0, 0))
    fixed.wall(a, b, (0, 0, TOP - 0.2), 'nc_flutes', uv=(0, 0, 0.8, 1))
for z0, z1, colour in ((TOP - 0.06, TOP - 0.035, NAVY),):
    fixed.box((-1.47, CY0 - 0.02, z0), (-0.875, CY1 + 0.02, z1), 'nc_white', colour=colour, skip='z')
fixed.box((-1.52, CY0 - 0.06, TOP - 0.035), (-0.80, CY1 + 0.06, TOP + 0.015), 'nc_marble', scale=1.1)
fixed.box((-0.87, CY0 - 0.02, TOP - 0.035), (-0.795, CY1 + 0.02, TOP - 0.005), 'nc_chrome', skip='x')
# The pink neon tube under the lip of the counter, and the foot rail.
neon.rod((-0.868, CY0 + 0.05, TOP - 0.09), (-0.868, CY1 - 0.05, TOP - 0.09), 0.014, 'nc_white', 6, colour=(255, 72, 150), glow=True, light=1.1)
fixed.rod((-0.73, CY0 + 0.1, 0.18), (-0.73, CY1 - 0.1, 0.18), 0.025, sides=8)
for y in np.arange(CY0 + 0.35, CY1, 1.55):
    fixed.rod((-0.9, y, 0.18), (-0.73, y, 0.18), 0.014, sides=5)

# Stools along the whole length: a chrome foot and a round navy seat with a cream edge.
STOOLS = [round(-4.55 + 0.8 * i, 2) for i in range(12)]
for y in STOOLS:
    x = -0.45
    fixed.rod((x, y, 0), (x, y, 0.035), 0.17, sides=8)
    fixed.rod((x, y, 0.03), (x, y, 0.66), 0.035, sides=6, caps=False)
    fixed.rod((x, y, 0.66), (x, y, 0.69), 0.19, sides=8, caps=True)
    fixed.rod((x, y, 0.69), (x, y, 0.72), 0.195, 'nc_white', 8, colour=CREAM, caps=False)
    fixed.rod((x, y, 0.72), (x, y, 0.77), 0.19, 'nc_white', 8, end_radius=0.16, colour=NAVY)
    solid_thing('stool', (x - 0.14, y - 0.14, 0), (x + 0.14, y + 0.14, 0.74))

# ------------------------------------------------------------------------------------------------------------- behind the counter
solid_thing('back bar', (BACK_X, -4.7, 0), (-2.45, CY1, 0.93))
fixed.wall((-2.45, -4.7, 0.1), (0, CY1 + 4.7, 0), (0, 0, 0.8), 'nc_flutes', uv=(0, 0, 13, 1), light=0.9)
for y in np.arange(-4.7, CY1, 0.95):
    fixed.box((-2.455, y, 0.1), (-2.44, y + 0.012, 0.9), 'nc_white', colour=(70, 72, 80), skip='x')
    fixed.box((-2.45, y + 0.4, 0.74), (-2.425, y + 0.56, 0.765), 'nc_chrome', skip='x')
fixed.box((BACK_X, -4.7, 0), (-2.47, CY1, 0.1), 'nc_white', colour=(40, 42, 50), skip='zZx')
fixed.wall((-3.0, -4.7, 0), (0.55, 0, 0), (0, 0, 0.9), 'nc_flutes', uv=(0, 0, 0.8, 1))
fixed.wall((-2.45, CY1, 0), (-0.55, 0, 0), (0, 0, 0.9), 'nc_flutes', uv=(0, 0, 0.8, 1))
fixed.box((BACK_X, -4.72, 0.9), (-2.42, CY1 + 0.02, 0.94), 'nc_chrome', skip='x')
# The griddle with its knobs, under a hood.
fixed.box((-2.94, -0.5, 0.94), (-2.5, 1.1, 0.975), 'nc_white', colour=(46, 46, 50), skip='z')
fixed.box((-2.97, -0.55, 0.94), (-2.93, 1.15, 1.08), 'nc_chrome', skip='x')
for y in (-0.3, 0.1, 0.5, 0.9):
    fixed.rod((-2.445, y, 0.82), (-2.41, y, 0.82), 0.028, 'nc_white', 6, colour=(30, 30, 34))
for y, x in ((-0.15, -2.72), (0.12, -2.66), (0.72, -2.74)):
    fixed.rod((x, y, 0.975), (x, y, 0.99), 0.07, 'nc_white', 8, colour=(122, 74, 44))
hood = ((-3.0, 1.95), (-2.42, 1.78), (-2.42, 1.86), (-2.9, 2.12))
for (xa, za), (xb, zb) in zip(hood, hood[1:] + hood[:1]):
    for side in (-1, 1):
        fixed.toward([(xa, -0.7, za), (xa, 1.3, za), (xb, 1.3, zb), (xb, -0.7, zb)], (side * (za - zb), 0, side * (xb - xa)), 'nc_chrome')
for y in (-0.7, 1.3):
    for side in (-1, 1):
        fixed.toward([(x, y, z) for x, z in hood], (0, side, 0), 'nc_chrome', light=0.9)
# Coffee urns, shelves of cups and glasses, and a bread bin.
for y in (-3.6, -3.25):
    fixed.rod((-2.73, y, 0.94), (-2.73, y, 1.0), 0.13, 'nc_white', 10, colour=(40, 40, 44))
    fixed.rod((-2.73, y, 1.0), (-2.73, y, 1.36), 0.14, sides=10)
    fixed.rod((-2.73, y, 1.36), (-2.73, y, 1.42), 0.12, sides=10, end_radius=0.03)
    fixed.rod((-2.6, y, 1.07), (-2.54, y, 1.07), 0.018, 'nc_white', 5, colour=(30, 30, 34))
for z in (1.38, 1.66):
    for y0, y1 in ((-2.6, -0.9), (1.55, 3.2)):
        fixed.box((-3.0, y0, z), (-2.74, y1, z + 0.025), 'nc_chrome', skip='x')
        for k, y in enumerate(np.arange(y0 + 0.12, y1 - 0.05, 0.19)):
            foot = z + 0.025
            if z < 1.5:  # cups, with a handle
                top = foot + 0.085 - 0.015 * (k % 2)
                fixed.rod((-2.86, y, foot), (-2.86, y, foot + 0.012), 0.033, 'nc_white', 6, colour=CREAM)
                fixed.rod((-2.86, y, foot), (-2.86, y, top), 0.033, 'nc_white', 6, end_radius=0.043, caps=False, inside=True, colour=CREAM)
                for low, high, out0, out1 in ((top - 0.028, top - 0.016, 0.036, 0.062), (foot + 0.018, foot + 0.03, 0.033, 0.062),
                                              (foot + 0.018, top - 0.016, 0.054, 0.066)):
                    fixed.box((-2.866, y + out0, low), (-2.854, y + out1, high), 'nc_white', colour=CREAM)
            else:  # glasses, wider at the mouth
                glass_colour = (170, 196, 210)
                fixed.rod((-2.86, y, foot), (-2.86, y, foot + 0.02), 0.03, 'nc_white', 6, colour=glass_colour)
                fixed.rod((-2.86, y, foot), (-2.86, y, foot + 0.15 - 0.025 * (k % 2)), 0.03, 'nc_white', 6, end_radius=0.045,
                          caps=False, inside=True, colour=glass_colour)
for y in (3.55, 3.95):
    fixed.box((-2.94, y, 0.94), (-2.6, y + 0.32, 1.2), 'nc_chrome', skip='z')
    fixed.box((-2.6, y + 0.06, 1.14), (-2.57, y + 0.26, 1.165), 'nc_white', colour=(40, 40, 44))


def board(x, y, z, facing, wide, high, texture, uv=(0, 0, 1, 1), frame=True, light=1.1):
    """A picture on a wall. (x, y) is on the wall, z the middle. facing: 'x', '-x', 'y' or '-y'."""
    n = np.array({'x': (1, 0, 0), '-x': (-1, 0, 0), 'y': (0, 1, 0), '-y': (0, -1, 0)}[facing], float)
    right = np.cross((0, 0, 1.0), n)
    c = np.array((x, y, z), float) + n * 0.024
    fixed.wall(c - right * wide / 2 - (0, 0, high / 2), right * wide, (0, 0, high), texture, uv=uv, light=light)
    if frame:
        for side in (-1, 1):
            fixed.box(c + side * right * (wide / 2 + 0.012) - n * 0.02 - (0, 0, high / 2), c + side * right * (wide / 2 + 0.012) + n * 0.004
                      + right * 0.022 * side + (0, 0, high / 2), 'nc_chrome')
            fixed.box(c - right * wide / 2 + (0, 0, side * high / 2) - n * 0.02, c + right * wide / 2 + (0, 0, side * (high / 2 + 0.025))
                      + n * 0.004, 'nc_chrome')


# The bill of fare over the shelves on both sides of the hood.
board(BACK_X, -1.75, 2.1, 'x', 1.5, 0.38, 'nc_menu')
board(BACK_X, 2.4, 2.1, 'x', 1.5, 0.38, 'nc_menu')
board(BACK_X, -4.25, 1.55, 'x', 0.8, 0.4, 'nc_pies')


# ------------------------------------------------------------------------------------------------------------- neon
STROKES = {'E': (((1, 1), (0, 1), (0, 0), (1, 0)), ((0, 0.5), (0.75, 0.5))),
           'A': (((0, 0), (0.5, 1), (1, 0)), ((0.2, 0.4), (0.8, 0.4))),
           'T': (((0, 1), (1, 1)), ((0.5, 1), (0.5, 0))),
           'P': (((0, 0), (0, 1), (0.8, 1), (1, 0.85), (1, 0.65), (0.8, 0.5), (0, 0.5)),),
           'I': (((0.5, 0), (0.5, 1)),)}


def tube_word(word, x, y, z, facing, high, colour):
    """Letters of bent glass tube on a wall, readable from the side that they face. (x, y) on the wall: the middle of the word."""
    n = np.array({'x': (1, 0, 0), 'y': (0, 1, 0), '-y': (0, -1, 0)}[facing], float)
    right = np.cross((0, 0, 1.0), n)
    wide, gap = high * 0.6, high * 0.3
    start = -(len(word) * wide + (len(word) - 1) * gap) / 2
    for i, letter in enumerate(word):
        for stroke in STROKES[letter]:
            pts = [np.array((x, y, z - high / 2)) + n * 0.05 + right * (start + i * (wide + gap) + u * wide) + (0, 0, v * high) for u, v in stroke]
            for a, b in zip(pts, pts[1:]):
                neon.rod(a, b, 0.017, 'nc_white', 4, colour=colour, glow=True, light=1.1, caps=False)


# EAT hangs across the back bar and reads from both ends of the car. On the wall the hood hid half of it.
fixed.box((-2.75, -0.75, 2.2), (-1.65, -0.72, 2.6), 'nc_white', colour=(24, 28, 46))
tube_word('EAT', -2.2, -0.75, 2.4, '-y', 0.28, (255, 72, 150))
tube_word('EAT', -2.2, -0.72, 2.4, 'y', 0.28, (255, 72, 150))
for x in (-2.65, -1.75):
    fixed.rod((x, -0.735, 2.6), (x, -0.735, vault_z(x)), 0.008, sides=4, caps=False)
fixed.box((2.0, KITCHEN_Y - 0.025, 1.55), (2.8, KITCHEN_Y, 2.05), 'nc_white', colour=(24, 28, 46), skip='Y')
tube_word('PIE', 2.4, KITCHEN_Y, 1.8, '-y', 0.28, (70, 220, 255))

# ------------------------------------------------------------------------------------------------------------- the booths
TABLE_TOP = 0.775
for y in BOOTHS:
    for side in (-1, 1):
        a, b = sorted((y + side * 0.57, y + side * 1.06))
        back0, back1 = sorted((y + side * 1.03, y + side * 1.17))
        fixed.box((1.40, a + 0.03, 0), (2.93, b - 0.03, 0.3), 'nc_flutes', scale=1.4, skip='zZ')
        fixed.box((1.36, a, 0.3), (2.95, b, 0.47), 'nc_vinyl', colour=NAVY, scale=1.1)
        fixed.box((1.36, back0, 0.0), (2.95, back1, 0.9), 'nc_vinyl', colour=NAVY, scale=1.1)
        fixed.box((1.34, back0 - 0.01, 0.9), (2.95, back1 + 0.01, 0.94), 'nc_white', colour=CREAM)
        fixed.box((1.34, back0 - 0.01, 0.0), (1.36, back1 + 0.01, 0.9), 'nc_chrome', skip='X')
        solid_thing('bench', (1.36, min(a, back0), 0), (2.95, max(b, back1), 0.47))
        fixed.stop((1.36, back0, 0.47), (2.95, back1, 0.93))
    fixed.rod((2.2, y, 0), (2.2, y, 0.03), 0.2, sides=8)
    fixed.rod((2.2, y, 0.03), (2.2, y, 0.73), 0.05, sides=6, caps=False)
    fixed.box((1.52, y - 0.38, 0.73), (2.93, y + 0.38, 0.765), 'nc_chrome')
    fixed.box((1.55, y - 0.35, 0.765), (2.93, y + 0.35, TABLE_TOP + 0.004), 'nc_marble', scale=1.3, skip='z')
    solid_thing('table', (1.52, y - 0.38, 0.7), (2.93, y + 0.38, 0.78))
    # At the window end of each table: ketchup, mustard, sugar and a box of napkins.
    for dy, colour in ((-0.17, RED), (-0.07, (222, 176, 30))):
        fixed.rod((2.84, y + dy, TABLE_TOP), (2.84, y + dy, TABLE_TOP + 0.14), 0.033, 'nc_white', 6, colour=colour, caps=False)
        fixed.rod((2.84, y + dy, TABLE_TOP + 0.14), (2.84, y + dy, TABLE_TOP + 0.19), 0.033, 'nc_white', 6, end_radius=0.006, colour=colour)
    fixed.rod((2.84, y + 0.04, TABLE_TOP), (2.84, y + 0.04, TABLE_TOP + 0.13), 0.035, 'nc_white', 6, colour=(225, 228, 226))
    fixed.box((2.8, y + 0.11, TABLE_TOP), (2.9, y + 0.23, TABLE_TOP + 0.12), 'nc_chrome', skip='z')
# Lamps over the booths: a chrome dome on a thin rod.
for y in BOOTHS:
    x = 2.15
    fixed.rod((x, y, 2.04), (x, y, vault_z(x)), 0.008, sides=4, caps=False)
    fixed.rod((x, y, 2.06), (x, y, 1.9), 0.04, 'nc_white', 10, end_radius=0.18, caps=False, inside=True, colour=(56, 92, 170))
    neon.rod((x, y, 1.9), (x, y, 1.93), 0.09, 'nc_white', 8, colour=(255, 214, 140), glow=True, light=1.05, caps=True)
# Milk glass globes over the counter.
for y in (-4.0, -2.0, 0.0, 2.0, 4.0):
    x = -1.15
    fixed.rod((x, y, 2.5), (x, y, vault_z(x)), 0.008, sides=4, caps=False)
    for z0, z1, r0, r1 in ((2.28, 2.33, 0.07, 0.13), (2.33, 2.44, 0.13, 0.13), (2.44, 2.5, 0.13, 0.05)):
        neon.rod((x, y, z0), (x, y, z1), r0, 'nc_white', 8, end_radius=r1, colour=(255, 236, 196), glow=True, light=1.0, caps=True)

# ------------------------------------------------------------------------------------------------------------- colour and small things
# Over the windows a band of navy enamel and a tube of blue neon, which one sees from the car park at night.
shell.toward([(2.962, -7.3, HEAD + 0.02), (2.962, 7.3, HEAD + 0.02), (2.962, 7.3, 2.3), (2.962, -7.3, 2.3)], (-1, 0, 0), 'nc_white',
             uv=((0, 1), (1, 1), (1, 0), (0, 0)), colour=NAVY)
neon.rod((2.945, -7.2, 2.24), (2.945, 7.2, 2.24), 0.012, 'nc_white', 4, colour=(70, 220, 255), glow=True, light=1.1, caps=False)
# The same band under the boards behind the counter, and on the wall of the kitchen.
shell.toward([(-2.992, -8.3, 1.26), (-2.992, -7.5, 1.26), (-2.992, -7.5, 1.3), (-2.992, -8.3, 1.3)], (1, 0, 0), 'nc_white', colour=NAVY)
for x0, x1 in ((HATCH[1] + 0.07, 2.96), (KDOOR[1] + 0.02, HATCH[0] - 0.07)):
    for z0, z1 in ((0.95, 1.02),):
        fixed.box((x0, KITCHEN_Y - 0.008, z0), (x1, KITCHEN_Y, z1), 'nc_white', colour=NAVY, skip='YxXz')
# Ketchup and napkins along the counter, between the plates.
for y in (-3.9, -0.1, 2.0, 3.8):
    fixed.box((-1.33, y, TOP + 0.015), (-1.23, y + 0.13, TOP + 0.135), 'nc_chrome', skip='z')
    for dy, colour in ((0.19, RED), (0.27, (222, 176, 30))):
        fixed.rod((-1.28, y + dy, TOP + 0.015), (-1.28, y + dy, TOP + 0.16), 0.032, 'nc_white', 5, colour=colour, caps=False)
        fixed.rod((-1.28, y + dy, TOP + 0.16), (-1.28, y + dy, TOP + 0.2), 0.032, 'nc_white', 5, end_radius=0.006, colour=colour)
# Pans on a rail in the kitchen, seen through the hatch.
fixed.rod((-0.7, 6.75, 2.05), (1.3, 6.75, 2.05), 0.018, sides=5, caps=False)
for x in (-0.7, 1.3):
    fixed.rod((x, 6.75, 2.05), (x, 6.75, vault_z(x)), 0.012, sides=4, caps=False)
for x, r, colour in ((-0.45, 0.17, (60, 60, 66)), (0.0, 0.14, (176, 108, 62)), (0.4, 0.2, (60, 60, 66)), (0.9, 0.15, (176, 108, 62))):
    fixed.rod((x, 6.75, 2.05), (x, 6.75, 1.8), 0.012, 'nc_white', 4, colour=(30, 30, 34), caps=False)
    fixed.rod((x, 6.745, 1.8 - r), (x, 6.755, 1.8 - r), 0.78 * r, 'nc_white', 8, colour=colour, caps=True)
    # the rim, seen from both sides of the pan
    for far in (6.69, 6.81):
        fixed.rod((x, 6.75, 1.8 - r), (x, far, 1.8 - r), 0.78 * r, 'nc_white', 8, end_radius=r, caps=False, inside=True,
                  colour=tuple(int(c * 1.35) for c in colour))

# ------------------------------------------------------------------------------------------------------------- by the front door
# A bench for those who wait, under the last window.
fixed.box((2.45, -6.95, 0.3), (2.93, -6.02, 0.47), 'nc_vinyl', colour=(150, 44, 52), scale=1.4)
fixed.box((2.47, -6.9, 0), (2.9, -6.07, 0.3), 'nc_flutes', scale=1.4, skip='zZ')
fixed.box((2.85, -6.95, 0.47), (2.93, -6.02, 0.88), 'nc_vinyl', colour=(150, 44, 52), scale=1.4)  # its back
solid_thing('waiting bench', (2.45, -6.95, 0), (2.93, -6.02, 0.47))
# A newspaper that somebody left, folded, with its head and two columns.
fixed.box((2.52, -6.4, 0.47), (2.8, -6.12, 0.485), 'nc_white', colour=(214, 210, 196))
for x0, x1, y0, y1 in ((2.74, 2.78, -6.38, -6.14), (2.55, 2.72, -6.37, -6.28), (2.55, 2.72, -6.24, -6.15)):
    fixed.box((x0, y0, 0.485), (x1, y1, 0.486), 'nc_white', colour=(96, 92, 88), skip='zxXyY')
# A coat stand in the corner beside it, with a hat and a coat that wait for their owners.
STAND = (2.68, -7.22)
fixed.rod((*STAND, 0.0), (*STAND, 0.03), 0.2, sides=10)
fixed.rod((*STAND, 0.03), (*STAND, 1.72), 0.022, sides=6)
for dx, dy in ((0.13, 0), (-0.13, 0), (0, 0.13), (0, -0.13)):
    fixed.rod((*STAND, 1.6), (STAND[0] + dx, STAND[1] + dy, 1.68), 0.012, sides=4)
fixed.rod((*STAND, 1.72), (*STAND, 1.74), 0.15, 'nc_white', 10, colour=(92, 68, 44))
fixed.rod((*STAND, 1.74), (*STAND, 1.84), 0.085, 'nc_white', 10, end_radius=0.07, colour=(92, 68, 44))
coat = (74, 88, 70)
fixed.rod((STAND[0] - 0.09, STAND[1], 0.75), (STAND[0] - 0.09, STAND[1], 1.55), 0.15, 'nc_white', 8, end_radius=0.08, colour=coat)
for side in (-1, 1):
    fixed.rod((STAND[0] - 0.09, STAND[1] + side * 0.08, 1.5), (STAND[0] - 0.11, STAND[1] + side * 0.18, 0.95), 0.04, 'nc_white', 6, colour=coat)
solid_thing('coat stand', (STAND[0] - 0.22, STAND[1] - 0.2, 0), (STAND[0] + 0.2, STAND[1] + 0.2, 1.75))

# A pay telephone and coat hooks on the wall to the brick house.
BLACK = (34, 34, 38)
fixed.box((BACK_X, -7.35, 1.2), (BACK_X + 0.13, -7.05, 1.65), 'nc_chrome', skip='x')
fixed.box((BACK_X + 0.13, -7.31, 1.45), (BACK_X + 0.145, -7.19, 1.6), 'nc_white', colour=BLACK, skip='x')
for z in (1.3, 1.52):
    fixed.box((BACK_X + 0.13, -7.14, z), (BACK_X + 0.19, -7.08, z + 0.07), 'nc_white', colour=BLACK, skip='x')
fixed.rod((BACK_X + 0.165, -7.11, 1.37), (BACK_X + 0.165, -7.11, 1.52), 0.022, 'nc_white', 6, colour=BLACK)
for a, b in (((0.165, -7.11, 1.3), (0.09, -7.11, 0.98)), ((0.09, -7.11, 0.98), (0.08, -7.22, 1.2))):
    fixed.rod((BACK_X + a[0], a[1], a[2]), (BACK_X + b[0], b[1], b[2]), 0.007, 'nc_white', 4, colour=BLACK)
fixed.box((BACK_X, -8.2, 1.68), (BACK_X + 0.025, -7.6, 1.76), 'nc_marble', skip='x')
for y in (-8.1, -7.9, -7.7):
    fixed.rod((BACK_X + 0.02, y, 1.72), (BACK_X + 0.1, y, 1.75), 0.012, sides=5)

# ------------------------------------------------------------------------------------------------------------- the kitchen
KY = KITCHEN_Y + 0.1
# A range with a pot under a hood on the wall to the brick house.
solid_thing('range', (BACK_X, KY + 0.05, 0), (-2.45, 7.0, 0.9))
fixed.box((BACK_X, KY + 0.05, 0.0), (-2.45, 7.0, 0.88), 'nc_chrome', skip='zx')
fixed.box((BACK_X, KY + 0.05, 0.88), (-2.45, 7.0, 0.91), 'nc_white', colour=(46, 46, 50), skip='zx')
for y in (6.3, 6.55, 6.8):
    fixed.rod((-2.45, y, 0.76), (-2.42, y, 0.76), 0.025, 'nc_white', 6, colour=(30, 30, 34))
fixed.rod((-2.72, 6.45, 0.91), (-2.72, 6.45, 1.18), 0.15, sides=10)
fixed.box((BACK_X, KY, 1.85), (-2.45, 7.1, 2.05), 'nc_chrome', skip='x')
# Shelves with tins and sacks in the far corner.
solid_thing('shelves', (BACK_X, 7.35, -0.25), (-2.55, END_Y, 1.8))
for z in (0.05, 0.55, 1.05, 1.55):
    fixed.box((BACK_X, 7.35, z), (-2.55, END_Y - 0.01, z + 0.03), 'nc_chrome', skip='x')
    for k, y in enumerate(np.arange(7.48, END_Y - 0.08, 0.19)):
        colour = ((166, 44, 40), (222, 214, 190), (52, 96, 70), (196, 150, 60))[(k + int(z * 4)) % 4]
        top = z + 0.22 + 0.05 * ((k + int(z * 2)) % 2)
        fixed.rod((-2.72, y, z + 0.03), (-2.72, y, top), 0.074, sides=7)
        for low, high, band, radius in ((z + 0.055, top - 0.025, colour, 0.078), (z + 0.1, z + 0.14, (236, 232, 220), 0.081)):
            fixed.rod((-2.72, y, low), (-2.72, y, high), radius, 'nc_white', 7, caps=False, colour=band)
for y in (7.36, END_Y - 0.03):
    fixed.box((-2.57, y, -0.25), (-2.54, y + 0.02, 1.6), 'nc_chrome')
# The sink under the window of the end wall: low enough to stay under it.
solid_thing('sink', (-2.45, 7.8, -0.25), (-1.05, END_Y, 0.62))
fixed.box((-2.45, 7.8, 0.45), (-1.05, END_Y, 0.62), 'nc_chrome')
fixed.box((-2.3, 7.9, 0.6205), (-1.75, 8.25, 0.6215), 'nc_white', colour=(70, 76, 84), skip='zxXyY')
for x in (-2.4, -1.1):
    for y in (7.85, 8.28):
        fixed.rod((x, y, -0.25), (x, y, 0.45), 0.022, sides=5, caps=False)
fixed.rod((-2.02, 8.3, 0.62), (-2.02, 8.3, 0.86), 0.018, sides=5)
fixed.rod((-2.02, 8.3, 0.86), (-2.02, 8.1, 0.86), 0.018, sides=5)
# The work table under the hatch, with pies and plates.
solid_thing('work table', (-0.6, KY, 0), (1.2, KY + 0.55, 0.88))
fixed.box((-0.6, KY, 0.84), (1.2, KY + 0.55, 0.88), 'nc_chrome')
for x in (-0.55, 1.15):
    fixed.rod((x, KY + 0.5, 0), (x, KY + 0.5, 0.84), 0.025, sides=5, caps=False)
fixed.box((-0.55, KY + 0.05, 0.3), (1.15, KY + 0.5, 0.33), 'nc_chrome')
for x in (-0.3, 0.05):
    for k in range(3):
        fixed.rod((x, KY + 0.28, 0.33 + 0.05 * k), (x, KY + 0.28, 0.37 + 0.05 * k), 0.13, 'nc_white', 10, colour=CREAM)
# Plates that wait on the sill of the hatch.
for x in (-0.25, 0.75):
    fixed.rod((x, KITCHEN_Y - 0.02, HATCH[2]), (x, KITCHEN_Y - 0.02, HATCH[2] + 0.018), 0.14, 'nc_white', 10, colour=CREAM)
    fixed.rod((x, KITCHEN_Y - 0.02, HATCH[2] + 0.018), (x, KITCHEN_Y - 0.02, HATCH[2] + 0.05), 0.085, 'nc_white', 8, end_radius=0.04, colour=(176, 118, 60))
board((KDOOR[0] + KDOOR[1]) / 2, KITCHEN_Y, 2.22, '-y', 0.42, 0.21, 'nc_kitchen', frame=False)
board(1.55, KITCHEN_Y, 1.45, '-y', 0.34, 0.34, 'nc_note', frame=False)
# Old pictures of the city on the wall of the kitchen.
board(-0.95, KITCHEN_Y, 1.55, '-y', 0.5, 0.42, 'nc_bridge')
board(1.6, KITCHEN_Y, 2.02, '-y', 0.5, 0.42, 'nc_hill')
# A clock over the hatch.
fixed.rod((0.3, KITCHEN_Y, 2.2), (0.3, KITCHEN_Y - 0.05, 2.2), 0.23, sides=14)
fixed.rod((0.3, KITCHEN_Y - 0.05, 2.2), (0.3, KITCHEN_Y - 0.056, 2.2), 0.2, 'nc_white', 14, colour=(244, 240, 226), light=1.2)
for dx, dz, w in ((-0.09, 0.05, 0.012), (0.015, 0.16, 0.008)):
    fixed.rod((0.3, KITCHEN_Y - 0.062, 2.2), (0.3 + dx, KITCHEN_Y - 0.062, 2.2 + dz), w, 'nc_white', 4, colour=(20, 20, 24))


# ------------------------------------------------------------------------------------------------------------- things of the game
def stand(number, x, y, z=0.0, look=(0, -1), what=None):
    """A model of the game with the middle of its box over (x, y) and its lowest point at z. look: where its front faces."""
    thing = p.add(number, (0, 0, 0))
    thing.rows = turn(np.degrees(np.arctan2(look[1], look[0])) + 90) @ p.building.rows
    q = p.building.local(np.vstack([thing.world(part.v) for part in thing.parts])) - ORIGIN
    move = np.array((x, y, z), float) - ((q.min(0) + q.max(0)) / 2 * (1, 1, 0) + (0, 0, q[:, 2].min()))
    thing.position = p.world(p.building.local(thing.position) + move)[0]
    if what:
        solid_boxes.append((what, q.min(0) + move, q.max(0) + move))
    return thing


stand(1732, -2.70, -5.9, look=(1, 0), what='jukebox')
stand(2369, -1.18, -4.85, TOP + 0.015, look=(1, 0))                  # the till, its keys to the waitress


def plate(x, y, z, turn_=0.0):
    """A plate with what is left of a slice of pie, and a mug."""
    fixed.rod((x, y, z), (x, y, z + 0.012), 0.115, 'nc_white', 8, colour=CREAM)
    fixed.rod((x, y, z + 0.012), (x, y, z + 0.045), 0.05, 'nc_white', 3, colour=(176, 118, 60))
    mx, my = x + 0.17 * np.cos(turn_), y + 0.17 * np.sin(turn_)
    fixed.rod((mx, my, z), (mx, my, z + 0.1), 0.042, 'nc_white', 8, colour=(225, 228, 226))
    fixed.rod((mx, my, z + 0.1005), (mx, my, z + 0.101), 0.032, 'nc_white', 8, colour=(70, 42, 24))


for y, angle in ((-3.15, 1.9), (-1.55, -1.2), (1.65, 2.5)):
    plate(-1.12, y, TOP + 0.015, angle)
for y in (-2.45, -0.75, 0.85, 2.45, 3.35):
    if y > 0:
        stand(1544, -1.3, y, TOP + 0.015)
    else:
        fixed.rod((-1.3, y, TOP + 0.015), (-1.3, y, TOP + 0.15), 0.045, 'nc_white', 8, colour=(225, 228, 226))
        fixed.rod((-1.3, y, TOP + 0.15), (-1.3, y, TOP + 0.19), 0.048, sides=8, end_radius=0.012)
stand(2342, -1.18, 4.3, TOP + 0.015, look=(1, 0))                    # donuts under glass
plate(2.0, BOOTHS[1] + 0.16, TABLE_TOP + 0.004, -2.0)
plate(2.0, BOOTHS[1] - 0.16, TABLE_TOP + 0.004, 1.4)
plate(2.05, BOOTHS[3] - 0.12, TABLE_TOP + 0.004, 0.3)
stand(2147, 2.45, KY + 0.47, look=(0, 1), what='fridge')

shell.make()
glass_thing = glass.make()
glass_thing.flags = 0x200004      # seen from both sides, and drawn last
frames.make()
fixed.make()
neon.make()

# ------------------------------------------------------------------------------------------------------------- doors
p.remove_door('DINER2', -2524.11, 1216.16)
p.date_door('DINER2')
front_door = p.swap_door('gen_doorext05', 'shop')
back_door = p.door('shop', (0.59, 8.41, THRESHOLD), 180, (-95, 82))   # the wall beside the steps would stop it at 84
kitchen_door = p.door('kitchen', local((KDOOR[0] - 0.03, KITCHEN_Y + 0.05, 0.0)), 0)

# ------------------------------------------------------------------------------------------------------------- the building
parts = []
for q in p.building.parts:
    for low, high in cuts + [recess]:
        q = cut.part(q, low, high)
    parts.append(q)
solid = p.building.collision
room_cut = ((-3.3, -END_Y, THRESHOLD - 0.05), (FRONT_X, END_Y, 0.85))
for low, high in cuts + [recess, room_cut]:
    solid = cut.collision(solid, low, high)
# The building has no face towards the brick house, 16 cm behind it. Without one the game would draw the room from that side too.
# It uses a texture of the building, because the building looks only in its own archive.
v = np.array([(-3.161, -8.485, THRESHOLD), (-3.161, -8.485, 1.093), (-3.161, 8.485, 1.093), (-3.161, 8.485, THRESHOLD)])
grey = np.full((4, 4), (110, 110, 110, 255), np.uint8)
uv = np.array([(17, 3.7), (17, 0), (0, 0), (0, 3.7)])
metal = next(m for q in parts for m in q.materials if m['texture'] == 'metal1_128')
faces = np.array([(0, 1, 2), (0, 2, 3)])
if np.cross(v[1] - v[0], v[2] - v[0])[0] > 0:
    faces = faces[:, ::-1]
parts.append(dff.Part(v, faces, np.zeros(2, int), [metal], uv, np.tile((-1.0, 0, 0), (4, 1)), grey, grey // 2, parts[0].name, b'', parts[0].flags))
# The model also stands in Bayside, so ours has its own name and number, and only this one is swapped.
building = p.building
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_dinercar_sf')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

# ------------------------------------------------------------------------------------------------------------- people
# (model, (x, y), height over a standing person, look, animation, what they do)
CROWD = [(168, (-1.98, 0.3), 0.0, (-1, 0), 'INT_SHOP, shop_loop', 'the cook, at the griddle'),
         (214, (-1.95, -2.35), 0.0, (1, 0), 'BAR, Barserve_loop', 'the waitress, serves over the counter'),
         (182, (-0.45, STOOLS[2]), 0.28, (-1, 0), 'INT_OFFICE, OFF_Sit_Drink', 'the cab driver, coffee on the third stool'),
         (71, (2.1, BOOTHS[3] - 0.8), 0.0, (0, 1), 'INT_OFFICE, OFF_Sit_Bored_Loop', 'a guard after a night shift, half asleep in the fourth booth'),
         (91, (2.0, BOOTHS[1] - 0.8), 0.35, (0, 1), 'FOOD, FF_Sit_Eat1', 'eats in the second booth'),
         (98, (2.0, BOOTHS[1] + 0.8), 0.35, (0, -1), 'FOOD, FF_Sit_Look', 'sits across from the one who eats')]


def heading(dx, dy):
    x, y = (world((dx, dy, 0)) - world((0, 0, 0)))[:2]
    return round(float(np.degrees(np.arctan2(-x, y)))) % 360


corners = np.array([world((x, y, z)) for x in (BACK_X, FRONT_X) for y in (-END_Y, END_Y) for z in (-0.6, 3.4)])
low, high = corners.min(0), corners.max(0)
p.ini = '''[Indoor.DinerCarSF]
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
Name=DINER2
Sky=4
Windows=1
''' % (*low, *high)
p.ini += '\n[Crowd.DinerCarSF]\nCenter=%.2f,%.2f,%.2f\nRadius=45\n' % tuple(world((0.0, 0.0, 1.0))) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, model, *world((*at, 1.0 + up)), heading(*look), i + 1, anim)
    for i, (model, at, up, look, anim, _) in enumerate(CROWD))


def ground_point(wx, wy):
    """A point 1 m over the car park, from world x and y."""
    return '%.2f,%.2f,%.2f' % (wx, wy, 37.42)


def inside(x, y):
    return '%.2f,%.2f,%.2f' % tuple(world((x, y, floor_z(y) + 1.0)))


DOOR_MID = (DOORWAY[0] + DOORWAY[1]) / 2
# Guests come from behind the brick house, round its corner and along the car park to the front door.
NODES = [ground_point(-2515.0, 1214.8), ground_point(-2522.6, 1216.1), inside(DOOR_MID, -7.75), inside(0.3, -6.5), inside(0.45, -4.75),
         inside(0.45, -2.37), inside(0.45, 0.0), inside(0.45, 2.37), inside(0.45, 4.75)]
p.ini += '''
[Shop.DinerCarSF]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=25,60
Outside=1
Exit1=%s
Exit2=%s
%s
Links=1-2,2-3,3-4,4-5,5-6,6-7,7-8,8-9
Spot1=5, %d
Spot2=7, %d
Spot3=9, %d
Pay=6, %d
''' % (inside(0.0, 0.0), ground_point(-2513.6, 1204.5), ground_point(-2511.0, 1208.0),
       '\n'.join('Node%d=%s' % (i + 1, n) for i, n in enumerate(NODES)), heading(1, 0), heading(1, 0), heading(1, 0), heading(-1, 0))

JUKE_FRONT = (-2.38, -5.9, 1.1)
music.add(p, 'jukebox', tuple(local(JUKE_FRONT)), 'K-Rose', hours=(6, 24), volume=0.5, reach=14)

# ------------------------------------------------------------------------------------------------------------- checks and pictures
p.street = world((DOOR_MID, -10.5, 0.4))
p.goals = {name: world((x, y, floor_z(y) + 0.5)) for name, (x, y) in {
    'inside the front door': (DOOR_MID, -7.75), 'at the jukebox': (-1.85, -5.9), 'at the waiting bench': (1.8, -6.5),
    'at the counter': (0.3, 0.8), 'at the first booth': (0.8, -4.75), 'at the last booth': (0.8, 4.75), 'behind the counter': (-1.95, 3.0),
    'in the kitchen': (-0.6, 7.0), 'at the back door': (DOOR_MID, 7.7)}.items()}
EYES = [world((x, y, floor_z(y) + 1.65)) for x, y in ((DOOR_MID, -7.6), (0.5, -6.3), (1.8, -7.6), (-1.95, -7.2), (0.4, -3.5), (0.4, 1.0),
                                                      (0.4, 5.3), (-1.95, -1.0), (-1.95, 4.0), (-1.9, 6.6), (-0.2, 7.0), (1.4, 7.8),
                                                      (DOOR_MID, 7.6), (2.2, -1.2))]


def own_checks():
    """People who stand in furniture, and a floor that is not solid."""
    out = []
    for model, (x, y), up, _, _, _ in CROWD:
        out += ['ped %d stands in %s' % (model, name) for name, lo, hi in solid_boxes
                if not up and name not in ('bench', 'table') and lo[2] < 1.7 and hi[2] > 0.1 and lo[0] - 0.2 < x < hi[0] + 0.2
                and lo[1] - 0.2 < y < hi[1] + 0.2]
    area = 0.0
    for t in p.new:
        if t.collision is None or not len(t.collision.t):
            continue
        tri = p.building.local(t.world(t.collision.v)) [t.collision.t] - ORIGIN
        flat = tri[(np.ptp(tri[:, :, 2], axis=1) < 0.01) & (tri[:, :, 2].max(1) < 0.01)]
        area += np.linalg.norm(np.cross(flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0]), axis=1).sum() / 2
    want = (FRONT_X - BACK_X) * 2 * END_Y - 1.2
    print('note: solid floor in the .col %.1f m2, the car has about %.1f' % (area, want))
    if area < want:
        out.append('the floor of the car is not solid everywhere')
    return out


def shot(things, e, t, size=(800, 500), fov=75, **kw):
    return scene.picture(things, world(e), world(t), size, fov, **kw)


def by_night(things):
    """Copies of the things with their night colours in the place of the day colours, as the game shows them after dark."""
    out = []
    for t in things:
        parts = []
        for q in t.parts:
            new = copy.copy(q)
            new.day = q.night if q.night is not None else q.day
            parts.append(new)
        out.append(scene.Thing(t.name, t.archive, t.position, t.rows, parts, t.collision, t.number))
        out[-1].flags = getattr(t, 'flags', 0)
    return out


def views():
    folder = p.save()
    things = p.things()
    shot(things, (0.75, -7.4, 1.95), (-0.9, 0.5, 0.85), (1600, 900), 88).save(os.path.join(folder, 'progress.png'))
    shots = [dict(e=(14.0, -15.0, 1.6), t=(0, -1, 0.6), fov=70), dict(e=(15.0, 0.0, 1.4), t=(0, 0, 0.8), fov=70),
             dict(e=(-0.3, -13.5, 1.4), t=(-0.2, 0, 0.9), fov=55), dict(e=(-0.3, 13.5, 1.4), t=(-0.2, 0, 0.9), fov=55),
             dict(e=(0.2, -7.6, 1.6), t=(0.0, 0.0, 1.1), fov=85), dict(e=(0.3, 5.7, 1.7), t=(-0.2, -2.0, 0.9), fov=85),
             dict(e=(0.9, -2.0, 1.6), t=(-3.0, 0.8, 1.2), fov=85), dict(e=(-1.0, -1.2, 1.7), t=(2.8, 1.6, 0.6), fov=85),
             dict(e=(0.6, 2.6, 1.8), t=(0.0, 6.0, 1.3), fov=85), dict(e=(1.4, -4.8, 1.6), t=(-2.8, -6.4, 0.9), fov=85),
             dict(e=(-1.95, -6.8, 1.7), t=(-2.1, 1.0, 0.9), fov=75), dict(e=(1.6, 7.9, 1.7), t=(-3.0, 6.3, 0.7), fov=95),
             dict(e=(-2.6, 6.3, 1.7), t=(1.0, 8.4, 0.6), fov=95), dict(e=(1.5, -6.0, 1.6), t=(0.8, -8.4, 1.0), fov=90),
             dict(e=(5.0, -10.5, 1.3), t=(1.5, -7.5, 0.9), fov=60), dict(e=(5.2, 3.5, 1.3), t=(2.0, 2.0, 1.0), fov=70)]
    sheet = Image.new('RGB', (1600, 500 * len(shots) // 2))
    for i, s in enumerate(shots):
        sheet.paste(shot(things, **s), (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(folder, 'views.png'))
    dark = by_night(things)
    night = Image.new('RGB', (1600, 1000))
    for i, k in enumerate((0, 1, 4, 5)):
        night.paste(shot(dark, **shots[k]), (800 * (i % 2), 500 * (i // 2)))
    night.save(os.path.join(folder, 'night.png'))
    top = Image.new('RGB', (1600, 1200))
    top.paste(shot(things, (0, 0, 24), (0.01, 0, 0), (1600, 600), 45, cut=world((0, 0, 2.0))[2]), (0, 0))
    top.paste(shot(things, (0, 0, 24), (0.01, 0, 0), (1600, 600), 45, cut=world((0, 0, 1.2))[2], collision=True), (0, 600))
    top.save(os.path.join(folder, 'tmp', 'plan.png'))


if __name__ == '__main__':
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'tmp'), exist_ok=True)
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
