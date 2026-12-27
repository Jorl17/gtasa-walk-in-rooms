"""The grand restaurant behind the three gilded portals with red awnings in San Fierro, on the ground floor of the hotel: dark wood
floor, red walls over dark panelling, round tables under white cloths with candles, a wine rack, a piano on a low stage, a real mirror
and a kitchen behind a swing door.

The chairs, the red walls, the dark planks and the hanging ivy are those of the room FDREST1 of the game, which stays as it is for its
other doors. Our door leads back to it during a date.

The front is at 45 degrees in the building. Everything is laid out in the frame F: x goes along the front, to the right of someone who
looks at it from the street, y goes into the building, z is the height over the floor. x = 0 is the middle of the middle portal.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import col
import cut
import dff
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('SFRestaurant', 'temphotel1_sfs', (-2463, 132), 19020)

S = 0.5 ** 0.5
F = np.array(((-S, S, 0.0), (-S, -S, 0.0), (0.0, 0.0, 1.0)))  # rows: model_point = f @ F + ORIGIN
ORIGIN = np.array((-6.91, -2.99, -15.28))  # the floor, 2 cm over the pavement, in the middle portal
F_ROWS = F @ p.building.rows


def local(f):
    """From F to the frame of the building."""
    return np.asarray(f, float) @ F + ORIGIN


def world(f):
    return p.world(local(f))[0]


def turn(degrees):
    a = np.radians(degrees)
    return np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])


def heading(dx, dy):
    """The heading of the game for a direction in F."""
    x, y = (world((dx, dy, 0)) - world((0, 0, 0)))[:2]
    return round(float(np.degrees(np.arctan2(-x, y)))) % 360


LEFT, RIGHT, FRONT, BACK, CEILING = -9.1, 9.1, 0.25, 11.0, 5.1
PORTALS = (-6.52, 0.0, 6.68)  # the middles of the three painted doors
HALF, TOP = 2.015, 4.92  # half the width of a portal, and its height
DOOR_HALF, DOOR_HIGH = 0.92, 2.07  # the opening behind a pair of swing doors
KITCHEN_X, KITCHEN_Y, THICK = 4.6, 7.5, 0.1
KITCHEN_DOOR = (5.35, 6.24)
STAGE = (LEFT, 7.9, -5.2, BACK)  # x0, y0, x1, y1
STAGE_HIGH = 0.16

# ---------------------------------------------------------------------------------------------------------------- textures
for name, (archive, source) in {
        'rs_floor': ('genintrestrest1', 'rest_floor2_512'), 'rs_red': ('genintrestrest1', 'rest_wall5'),
        'rs_plaster': ('genintrestrest1', 'adobe_wall1'), 'rs_panel': ('cj_bar2', 'gb_nastybar01'),
        'rs_wood': ('cj_bar2', 'gb_nastybar06'), 'rs_gold': ('ab_chande', 'ab_goldpipe'),
        'rs_ivy': ('genintgeneric', 'kb_ivy2_256'), 'rs_city': ('picture_frame', 'cj_painting3'),
        'rs_boats': ('picture_frame', 'cj_painting34'), 'rs_tuft': ('cj_bar2', 'gb_nastybar09')}.items():
    p.texture(name, like=(archive, source))


def font(size, name):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paper(size, colour, seed, grain=4):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


p.texture('rs_white', Image.new('RGB', (16, 16), (246, 244, 238)), plain=True)
# Linen with the soft folds of a pressed table cloth.
x = np.linspace(0, 1, 128)
fold = 238 + 12 * np.sin(x * 2 * np.pi * 5) + 5 * np.sin(x * 2 * np.pi * 13 + 1)
linen = np.repeat(fold[None, :], 128, 0) + np.random.default_rng(2).normal(0, 2.5, (128, 128))
p.texture('rs_linen', Image.fromarray(np.clip(np.dstack((linen, linen - 2, linen - 9)), 0, 255).astype(np.uint8)), plain=True)


def portal_picture():
    """The painted door of the hotel with its glass made see-through: the iron frame and the crest over the arch stay."""
    a = txd.image(p.original.archive, 'ws_hoteldoor1')[..., :3]
    a = np.asarray(Image.fromarray(a).resize((512, 512), Image.BICUBIC)).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(2)
    iron = (b >= r - 4) & (lum > 14)
    gilt = (r > 125) & (g > 88) & (r - b > 38)
    y, x = np.mgrid[0:512, 0:512] * 2  # in the 1024 picture
    pane = lambda x0, y0, x1, y1: (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    arch = 300 + 70 * ((x - 512) / 300.0) ** 2
    transom = pane(20, 20, 186, 440) | pane(838, 20, 1006, 440) | (pane(222, 20, 804, 520) & (y < arch))
    leaves = pane(282, 500, 476, 950) | pane(548, 500, 742, 950)
    sides = pane(20, 440, 180, 955) | pane(850, 440, 1006, 955)
    # The thin ornaments of the picture cannot be cut out cleanly: they would hang in the glass as loose patches.
    crest = pane(400, 232, 628, 320) & (gilt | iron)
    clear = (transom & ~crest) | leaves | sides
    alpha = Image.fromarray(np.where(clear, 40, 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
    alpha = np.asarray(alpha.filter(ImageFilter.GaussianBlur(0.7)))
    return Image.fromarray(np.dstack((a.astype(np.uint8), alpha)), 'RGBA')


p.texture('rs_portal', portal_picture(), plain=True)

# The book of reservations, open on the desk, written by hand.
book = paper((512, 256), (236, 228, 204), 4)
d = ImageDraw.Draw(book)
d.line((256, 0, 256, 256), fill=(150, 135, 110), width=5)
for x0, lines in ((20, ('Friday', '7.00  Harris, 2', '7.30  Dr. Lowe, 4', '8.00  Mrs. Vance, 2', '8.30  Ortiz, 6')),
                  (276, ('Saturday', '7.00  Kim, 2', '8.00  Judge Ames, 3', '8.15  Bell, 2', '9.00  the window'))):
    for i, text in enumerate(lines):
        d.line((x0, 58 + 40 * i, x0 + 216, 58 + 40 * i), fill=(170, 185, 200))
        size = 27 if i else 32
        while d.textlength(text, font=font(size, 'segoepr')) > 208:  # a line stays on its page
            size -= 1
        d.text((x0 + 4, 18 + 40 * i), text, font=font(size, 'segoepr'), fill=(34, 42, 96))
p.texture('rs_book', book)
keys = Image.new('RGB', (512, 64), (232, 228, 214))
d = ImageDraw.Draw(keys)
for i in range(36):
    d.line((i * 512 / 36, 0, i * 512 / 36, 64), fill=(60, 55, 50), width=2)
    if i % 7 not in (2, 6) and i < 35:
        d.rectangle(((i + 0.68) * 512 / 36, 0, (i + 1.32) * 512 / 36, 39), fill=(18, 16, 15))
p.texture('rs_keys', keys, plain=True)
note = paper((256, 256), (242, 232, 150), 6)
d = ImageDraw.Draw(note)
for i, text in enumerate(('Table six', 'wants the soup', 'HOT.', 'Again.')):
    d.text(((256 - d.textlength(text, font=font(30, 'segoepr'))) / 2, 30 + 46 * i), text, font=font(30, 'segoepr'), fill=(30, 40, 90))
d.rectangle((96, 0, 160, 20), fill=(206, 196, 160))
p.texture('rs_note', note)



def bottle_end(rings, shine=True):
    """A round end of a bottle, seen head on. rings: (radius 0..1, grey or colour) from the outside to the middle."""
    y, x = np.mgrid[0:64, 0:64] / 31.5 - 1
    r = np.hypot(x, y)
    a = np.zeros((64, 64, 3))
    for radius, colour in rings:
        a[r <= radius] = colour
    a *= (1 - 0.35 * (y + 0.3 * x))[..., None]  # light from above
    if shine:
        a += (150 * np.exp(-((np.hypot(x + 0.42, y + 0.48)) / 0.16) ** 2))[..., None]
    alpha = np.where(r <= 0.97, 255, 0)
    return Image.fromarray(np.dstack((np.clip(a, 0, 255), alpha)).astype(np.uint8), 'RGBA')


p.texture('rs_punt', bottle_end(((1.0, 120), (0.86, 80), (0.5, 46), (0.34, 24), (0.14, 70))), plain=True)
p.texture('rs_foil', bottle_end(((1.0, (110, 80, 36)), (0.8, (176, 140, 66)), (0.55, (150, 40, 36)), (0.2, (110, 26, 26)))), plain=True)

# ---------------------------------------------------------------------------------------------------------------- meshes
LAMPS = [(-4.4, 4.0), (0.0, 7.0), (4.4, 4.0), (0.0, 2.2), (-7.0, 9.2)]
CHANDELIERS = ((-4.4, 4.0), (0.0, 7.0), (4.4, 4.0))
SCONCES = []


def lamp_light(points):
    """Warm pools under the chandeliers and at the wall lamps, on a darker ground."""
    d = np.stack([np.linalg.norm((points - (x, y, 3.0)) * (1, 1, 0.45), axis=1) for x, y in LAMPS], 1)
    wall = sum((np.exp(-(np.linalg.norm(points - q, axis=1) / 0.9) ** 2) for q in SCONCES), np.zeros(len(points)))
    return np.clip(0.60 + 0.34 * np.exp(-(d / 2.4) ** 2).sum(1) + 0.3 * wall, 0.6, 1.16)


class Mesh:
    """Flat faces in F, each with a texture, a tint and a shade. `solid` faces also go into the collision."""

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
        """A rectangle from `corner`, spanned by the edges `along` and `up`. Its front is along x up."""
        c, a, b = np.array(corner, float), np.array(along, float), np.array(up, float)
        u0, v0, u1, v1 = uv if uv is not None else (0, 0, np.linalg.norm(a), np.linalg.norm(b))
        self.quad([c, c + a, c + a + b, c + b], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], texture, **kw)

    def box(self, centre, size, texture, scale=1.0, skip='', uv=None, **kw):
        """A box. skip: faces to leave out, of 'xXyYzZ' (small letter for the low side)."""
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

    def between(self, p0, p1, texture, **kw):
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        self.box((p0 + p1) / 2, np.abs(p1 - p0), texture, **kw)

    def cylinder(self, start, end, radius, texture, sides=8, end_radius=None, caps=(False, False), inside=False, **kw):
        start, end = np.array(start, float), np.array(end, float)
        axis = (end - start) / np.linalg.norm(end - start)
        x = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        r1 = radius if end_radius is None else end_radius
        ring = [x * np.cos(a) + y * np.sin(a) for a in np.linspace(0, 2 * np.pi, sides + 1)]
        for i in range(sides):
            a, b = ring[i], ring[i + 1]
            side = dict(kw, light=kw.get('light', 1.0) * (1.0 if kw.get('glow') else 0.84 + 0.28 * abs(np.cos(2 * np.pi * (i + 0.5) / sides + 0.6))))
            self.quad([start + a * radius, start + b * radius, end + b * r1, end + a * r1],
                      [(i / sides, 1), ((i + 1) / sides, 1), ((i + 1) / sides, 0), (i / sides, 0)], texture, **side)
            if inside:  # an open glass or cup, also seen from within
                self.quad([start + b * radius, start + a * radius, end + a * r1, end + b * r1],
                          [((i + 1) / sides, 1), (i / sides, 1), (i / sides, 0), ((i + 1) / sides, 0)], texture, **side)
        # The caps as fans, two sides in each quad.
        for wanted, centre, rr, order in ((caps[0], start, radius, -1), (caps[1], end, r1, 1)):
            if wanted:
                around = ring[:-1][::order]
                for i in range(0, sides, 2):
                    q = [centre, centre + around[i] * rr, centre + around[(i + 1) % sides] * rr, centre + around[(i + 2) % sides] * rr]
                    self.quad(q, [(.5, .5), (1, .5), (.8, .8), (.5, 1)], texture, **kw)

    def make(self, day=150, night=135, shade=(1.0, 0.90, 0.76)):
        v, t, mat, uv, normal, shade_day, shade_night, materials, keys = [], [], [], [], [], [], [], [], {}
        solid_v, solid_t = [], []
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
                shade_day.append([int(min(255, day * k * w)) for w in shade] + [255])
                shade_night.append([int(min(255, night * k * w)) for w in shade] + [255])
            for tri in ((0, 1, 2), (0, 2, 3)):
                a, b, c = points[list(tri)]
                if np.linalg.norm(np.cross(b - a, c - a)) < 1e-6:
                    continue
                t.append([base + i for i in tri])
                mat.append(keys[key])
                if solid:
                    solid_t.append([len(solid_v) + i for i in range(3)])
                    solid_v += [a, b, c]
        part = dff.Part(v, t, mat, materials, uv, np.array(normal), np.array(shade_day, np.uint8), np.array(shade_night, np.uint8), 'sfrest')
        collision = None
        surface = int(p.original.collision.mat[0]) if len(p.original.collision.mat) else 0
        if solid_t or self.boxes:
            collision = col.Collision('new', 0)
            collision.boxes = [(*low, *high, surface, 0, 0, 0) for low, high in self.boxes]
        if solid_t:
            collision.add_faces(np.array(solid_v), np.array(solid_t), surface)
        return p.make([part], ORIGIN, collision, rows=F_ROWS)


def pieces(a, b, step):
    n = max(1, int(np.ceil((b - a) / step - 1e-6)))
    return list(np.linspace(a, b, n + 1))


# ---------------------------------------------------------------------------------------------------------------- the shell
shell = Mesh()
WAINSCOT, FRIEZE = 1.2, 4.25
CREAM, RED, WOOD, TRIM = (232, 214, 180), (255, 225, 215), (215, 180, 150), (190, 160, 135)
FLOOR_TINT = (255, 235, 220)


def panel_wall(start, end, holes=(), mesh=shell, z_top=CEILING, plain=None):
    """A wall from `start` to `end` (x, y), seen from its front when `start` is on the left. holes: (from, to, z from, z to) in
    metres along it. plain: (texture, colour) for a wall of one material, as in the kitchen."""
    a, b = np.array((*start, 0.0)), np.array((*end, 0.0))
    long = np.linalg.norm(b - a)
    along = (b - a) / long
    ss = sorted({0.0, long, *pieces(0, long, 2.2), *[h[i] for h in holes for i in (0, 1) if 0 < h[i] < long]})
    zs = sorted({0.0, WAINSCOT, 3.0, FRIEZE, z_top, *[h[i] for h in holes for i in (2, 3) if 0 < h[i] < z_top]})
    for s0, s1 in zip(ss, ss[1:]):
        if s1 - s0 < 1e-3:
            continue
        for z0, z1 in zip(zs, zs[1:]):
            s, z = (s0 + s1) / 2, (z0 + z1) / 2
            if z0 >= z_top or any(h[0] < s < h[1] and h[2] < z < h[3] for h in holes):
                continue
            q = [a + along * s0 + (0, 0, z0), a + along * s1 + (0, 0, z0), a + along * s1 + (0, 0, z1), a + along * s0 + (0, 0, z1)]
            light = [float(np.interp(k, (0, 0.4, 3.0, CEILING), (0.82, 1.0, 1.0, 0.82))) for k in (z0, z0, z1, z1)]
            if plain:
                texture, colour = plain
                uv = [(s0 / 1.5, -z0 / 1.5), (s1 / 1.5, -z0 / 1.5), (s1 / 1.5, -z1 / 1.5), (s0 / 1.5, -z1 / 1.5)]
            elif z1 <= WAINSCOT:
                texture, colour = 'rs_panel', WOOD
                v = lambda k: 1 - k / WAINSCOT
                uv = [(s0, v(z0)), (s1, v(z0)), (s1, v(z1)), (s0, v(z1))]
            else:
                texture, colour = ('rs_red', RED) if z1 <= FRIEZE else ('rs_plaster', CREAM)
                uv = [(s0 / 2.5, -z0 / 2.5), (s1 / 2.5, -z0 / 2.5), (s1 / 2.5, -z1 / 2.5), (s0 / 2.5, -z1 / 2.5)]
            mesh.quad(q, uv, texture, colour=colour, light=light, solid=True)


# The front wall with the three portals. Seen from the room it runs from right to left.
panel_wall((RIGHT, FRONT), (LEFT, FRONT), [(RIGHT - x - HALF, RIGHT - x + HALF, 0, TOP) for x in PORTALS])
panel_wall((LEFT, FRONT), (LEFT, BACK))
panel_wall((RIGHT, KITCHEN_Y), (RIGHT, FRONT))  # the part behind it is in the kitchen and has tiles
panel_wall((LEFT, BACK), (KITCHEN_X - THICK / 2, BACK))
# The kitchen: white tiles inside, red walls towards the guests.
TILES = ('rs_plaster', (235, 240, 240))
door_hole = (KITCHEN_DOOR[0], KITCHEN_DOOR[1], 0, DOOR_HIGH)
x0 = KITCHEN_X - THICK / 2
panel_wall((x0, KITCHEN_Y - THICK / 2), (RIGHT, KITCHEN_Y - THICK / 2), [(door_hole[0] - x0, door_hole[1] - x0, 0, DOOR_HIGH)])
panel_wall((RIGHT, KITCHEN_Y + THICK / 2), (KITCHEN_X + THICK / 2, KITCHEN_Y + THICK / 2),
           [(RIGHT - door_hole[1], RIGHT - door_hole[0], 0, DOOR_HIGH)], plain=TILES)
panel_wall((KITCHEN_X - THICK / 2, BACK), (KITCHEN_X - THICK / 2, KITCHEN_Y - THICK / 2))
panel_wall((KITCHEN_X + THICK / 2, KITCHEN_Y + THICK / 2), (KITCHEN_X + THICK / 2, BACK), plain=TILES)
panel_wall((KITCHEN_X + THICK / 2, BACK), (RIGHT, BACK), plain=TILES)
panel_wall((RIGHT, BACK), (RIGHT, KITCHEN_Y), plain=TILES)
for x, towards in ((KITCHEN_DOOR[0], 1), (KITCHEN_DOOR[1], -1)):
    shell.wall((x, KITCHEN_Y - towards * THICK / 2, 0), (0, towards * THICK, 0), (0, 0, DOOR_HIGH), 'rs_wood', colour=TRIM, solid=True)
shell.wall((KITCHEN_DOOR[0], KITCHEN_Y + THICK / 2, DOOR_HIGH), (KITCHEN_DOOR[1] - KITCHEN_DOOR[0], 0, 0), (0, -THICK, 0), 'rs_wood',
           colour=TRIM, solid=True)
# A frame of dark wood around the kitchen door, towards the guests.
for x0, x1, z0, z1 in ((KITCHEN_DOOR[0] - 0.11, KITCHEN_DOOR[0], 0.0, DOOR_HIGH + 0.11), (KITCHEN_DOOR[1], KITCHEN_DOOR[1] + 0.11, 0.0, DOOR_HIGH + 0.11),
                       (KITCHEN_DOOR[0], KITCHEN_DOOR[1], DOOR_HIGH, DOOR_HIGH + 0.11)):
    shell.between((x0, KITCHEN_Y - THICK / 2 - 0.07, z0), (x1, KITCHEN_Y - THICK / 2, z1), 'rs_wood', colour=(240, 205, 175), skip='Yz')
# The floor, of long dark planks, and the plaster ceiling with its beams.
for x0, x1 in zip(pieces(LEFT, RIGHT, 2.0), pieces(LEFT, RIGHT, 2.0)[1:]):
    for y0, y1 in zip(pieces(FRONT, BACK, 2.0), pieces(FRONT, BACK, 2.0)[1:]):
        near = lambda x, y: 0.78 if x in (LEFT, RIGHT) or y in (FRONT, BACK) else 1.0
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        shell.quad([(x, y, 0) for x, y in corners], [(x / 2.4, y / 2.4) for x, y in corners], 'rs_floor', colour=FLOOR_TINT,
                   light=[near(x, y) * 1.1 for x, y in corners], solid=True)
        shell.quad([(x, y, CEILING) for x, y in corners[::-1]], [(x / 3, y / 3) for x, y in corners[::-1]], 'rs_plaster',
                   colour=CREAM, light=[near(x, y) for x, y in corners[::-1]], solid=True)
# Black and white tiles in the kitchen, just over the planks.
for i, (a_, b_) in enumerate(zip(pieces(KITCHEN_X + THICK / 2, RIGHT, 0.75), pieces(KITCHEN_X + THICK / 2, RIGHT, 0.75)[1:])):
    for k, (c_, d_) in enumerate(zip(pieces(KITCHEN_Y + THICK / 2, BACK, 0.75), pieces(KITCHEN_Y + THICK / 2, BACK, 0.75)[1:])):
        shell.quad([(a_, c_, 0.012), (b_, c_, 0.012), (b_, d_, 0.012), (a_, d_, 0.012)], [(0, 1), (1, 1), (1, 0), (0, 0)], 'rs_white',
                   colour=(190, 188, 180) if (i + k) % 2 else (62, 60, 58), light=1.1)
for x in (-6.1, -2.2, 2.2, 6.1):
    shell.box((x, (FRONT + BACK) / 2, CEILING - 0.11), (0.24, BACK - FRONT, 0.22), 'rs_wood', colour=TRIM, skip='yYZ')
for y in (3.6, 7.4):
    shell.box((0, y, CEILING - 0.08), (RIGHT - LEFT, 0.18, 0.16), 'rs_wood', colour=TRIM, skip='xXZ')


def runs(wall):
    """Stretches of a wall that are free of portals, as (from, to)."""
    if wall == 'front':
        edges = [LEFT] + [e for x in PORTALS for e in (x - HALF, x + HALF)] + [RIGHT]
        return [(a, b) for a, b in zip(edges[::2], edges[1::2]) if b - a > 0.05]


def mould(z, high, deep, texture, colour, skirting=False):
    """A moulding around the dining room at the height z."""
    for a, b in (runs('front') if z < TOP else [(LEFT, RIGHT)]):
        shell.between((a, FRONT, z), (b, FRONT + deep, z + high), texture, colour=colour, skip='y' + ('z' if skirting else ''))
    shell.between((LEFT, FRONT, z), (LEFT + deep, BACK, z + high), texture, colour=colour, skip='x' + ('z' if skirting else ''))
    shell.between((RIGHT - deep, FRONT, z), (RIGHT, KITCHEN_Y - THICK / 2, z + high), texture, colour=colour, skip='X' + ('z' if skirting else ''))
    shell.between((LEFT, BACK - deep, z), (KITCHEN_X - THICK / 2, BACK, z + high), texture, colour=colour, skip='Y' + ('z' if skirting else ''))
    if z < DOOR_HIGH:
        ends = ((KITCHEN_X - THICK / 2, KITCHEN_DOOR[0] - 0.07), (KITCHEN_DOOR[1] + 0.07, RIGHT))
    else:
        ends = ((KITCHEN_X - THICK / 2, RIGHT),)
    for a, b in ends:
        shell.between((a, KITCHEN_Y - THICK / 2 - deep, z), (b, KITCHEN_Y - THICK / 2, z + high), texture, colour=colour,
                      skip='Y' + ('z' if skirting else ''))
    shell.between((KITCHEN_X - THICK / 2 - deep, KITCHEN_Y - THICK / 2, z), (KITCHEN_X - THICK / 2, BACK, z + high), texture,
                  colour=colour, skip='X' + ('z' if skirting else ''))


mould(0.0, 0.14, 0.035, 'rs_wood', TRIM, skirting=True)
mould(WAINSCOT, 0.08, 0.05, 'rs_wood', (240, 205, 175))
mould(FRIEZE, 0.09, 0.06, 'rs_gold', (255, 240, 200))
mould(CEILING - 0.2, 0.2, 0.14, 'rs_wood', TRIM)
# Pilasters of dark wood with gilded heads, between the doors and along the walls.
PILASTERS = [(x, FRONT, (0, 1)) for x in (-3.3, 3.3)] + [(LEFT, y, (1, 0)) for y in (2.4, 6.6)] + \
    [(RIGHT, y, (-1, 0)) for y in (2.0, 6.5)] + [(x, BACK, (0, -1)) for x in (-4.6, 3.6)]
for x, y, (nx, ny) in PILASTERS:
    size = lambda wide, deep: (wide if ny else deep, wide if nx else deep, 0)
    at = lambda deep, z: (x + nx * deep / 2, y + ny * deep / 2, z)
    for wide, deep, z0, z1, texture, colour in ((0.5, 0.11, 0.0, 0.3, 'rs_wood', TRIM), (0.38, 0.08, 0.3, FRIEZE - 0.3, 'rs_wood', WOOD),
                                                (0.52, 0.14, FRIEZE - 0.3, FRIEZE - 0.08, 'rs_gold', (255, 236, 190))):
        sx, sy, _ = size(wide, deep)
        shell.box(at(deep, (z0 + z1) / 2), (sx, sy, z1 - z0), texture, colour=colour, scale=0.8)
# The reveals of the three portals, from the painted door to the room, with a gilded casing.
for x in PORTALS:
    a, b, deep = x - HALF, x + HALF, FRONT + 0.012
    shell.wall((a, -0.012, 0), (0, deep, 0), (0, 0, TOP), 'rs_wood', colour=TRIM, solid=True)
    shell.wall((b, FRONT, 0), (0, -deep, 0), (0, 0, TOP), 'rs_wood', colour=TRIM, solid=True)
    shell.wall((a, FRONT, TOP - 0.02), (b - a, 0, 0), (0, -deep, 0), 'rs_wood', colour=TRIM, solid=True)
    shell.wall((a, -0.012, 0.0), (b - a, 0, 0), (0, deep, 0), 'rs_floor', colour=(200, 180, 165), solid=True)
    for side in (a - 0.09, b):
        shell.box((side + 0.045, FRONT + 0.02, TOP / 2), (0.09, 0.04, TOP), 'rs_gold', colour=(225, 200, 150), skip='yz')
    shell.box((x, FRONT + 0.02, TOP + 0.045), (2 * HALF + 0.18, 0.04, 0.09), 'rs_gold', colour=(225, 200, 150), skip='y')
shell.make()

# ---------------------------------------------------------------------------------------------------------------- the three portals
# The painted doors of the hotel, now with real glass. The middle one has two swing doors in it. They are lit like the wall of the
# hotel around them, so that the front looks as before from the street.
portals = Mesh()
for x in PORTALS:
    holes = [(-DOOR_HALF, DOOR_HALF, 0, DOOR_HIGH)]
    xs = [-HALF, -DOOR_HALF, DOOR_HALF, HALF]
    zs = [-0.03, DOOR_HIGH, TOP]
    for s0, s1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            if s0 == -DOOR_HALF and z0 < 0:
                continue
            u = lambda s: (s + HALF) / (2 * HALF)
            v = lambda z: 1 - z / TOP
            portals.quad([(x + s0, -0.01, z0), (x + s1, -0.01, z0), (x + s1, -0.01, z1), (x + s0, -0.01, z1)],
                         [(u(s0), v(z0)), (u(s1), v(z0)), (u(s1), v(z1)), (u(s0), v(z1))], 'rs_portal', glow=True)
    for s0, s1 in ((-HALF, -DOOR_HALF), (DOOR_HALF, HALF)):
        portals.stop((x + s0, -0.02, -0.03), (x + s1, 0.02, TOP))
    portals.stop((x - DOOR_HALF, -0.02, DOOR_HIGH), (x + DOOR_HALF, 0.02, TOP))
for x in PORTALS:  # the edges of the iron around each pair of doors
    for at, towards in ((x - DOOR_HALF, 1), (x + DOOR_HALF, -1)):
        portals.wall((at, -0.01 if towards > 0 else 0.02, 0), (0, towards * 0.03, 0), (0, 0, DOOR_HIGH), 'rs_wood', colour=(70, 72, 80), glow=True)
# A brass threshold under each pair of doors. It rises from the step of the building, 17 mm under the floor, so that no sky shows
# between the two.
for x in PORTALS:
    a, b = x - DOOR_HALF - 0.05, x + DOOR_HALF + 0.05
    portals.quad([(a, -0.1, -0.017), (b, -0.1, -0.017), (b, -0.012, 0.0), (a, -0.012, 0.0)], [(0, 1), (4, 1), (4, 0), (0, 0)], 'rs_gold',
                 colour=(190, 160, 105))
glazing = portals.make(day=16, night=120, shade=(1.0, 0.92, 0.8))
glazing.flags = 0x200004  # seen from both sides, and drawn last

# ---------------------------------------------------------------------------------------------------------------- the things
wood, cloth, small = Mesh(), Mesh(), Mesh()
solid_boxes = []  # (what, low, high) in F, to find people who stand in a thing
WHITE = (255, 255, 255)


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


# The tables with three chairs of the restaurant of the game, under white cloths.
TABLE_MIDDLE = np.array((-0.14, 0.015, 0.0))  # in the model 1825
SEATS = {'a': (0.62, 0.08), 'b': (-0.50, -0.72), 'c': (-0.58, 0.72)}  # in the model 1825
TABLE_TOP = 0.90


def table(x, y, angle):
    """A table at (x, y), its set of chairs turned by `angle` in F. Returns name -> (where the chair is, from it to the table)."""
    thing = p.add(1825, (0, 0, 0))
    axes = turn(angle)  # rows: the axes of the model in F
    thing.rows = axes @ F @ p.building.rows
    low = min(part.v[:, 2].min() for part in thing.parts)
    origin = np.array((x, y, -low)) - TABLE_MIDDLE @ axes
    thing.position = p.world(local(origin))[0]
    seats = {}
    for name, (sx, sy) in SEATS.items():
        at = origin + np.array((sx, sy, 0)) @ axes
        look = np.array((x, y)) - at[:2]
        seats[name] = (tuple(at[:2]), tuple(look / np.linalg.norm(look)))
    solid_boxes.append(('table', np.array((x - 0.55, y - 0.55, 0.0)), np.array((x + 0.55, y + 0.55, 0.9))))
    cloth.cylinder((x, y, 0.56), (x, y, TABLE_TOP + 0.012), 0.66, 'rs_linen', 12, end_radius=0.585, caps=(False, True), light=1.08)
    cloth.stop((x - 0.45, y - 0.45, 0.56), (x + 0.45, y + 0.45, TABLE_TOP))
    top = TABLE_TOP + 0.012
    # A candle in a holder of brass.
    small.cylinder((x, y, top), (x, y, top + 0.03), 0.055, 'rs_gold', 6, caps=(False, True))
    small.cylinder((x, y, top + 0.03), (x, y, top + 0.2), 0.014, 'rs_white', 6, caps=(False, True), colour=(245, 232, 200), light=1.2)
    small.cylinder((x, y, top + 0.205), (x, y, top + 0.26), 0.014, 'rs_white', 4, end_radius=0.001, caps=(False, False),
                   colour=(255, 200, 90), glow=True, light=1.7)
    for at, look in seats.values():
        d = np.array((*look, 0.0))
        side = np.array((-d[1], d[0], 0.0))
        c = np.array((x, y, top)) - d * 0.37
        small.cylinder(c, c + (0, 0, 0.012), 0.125, 'rs_white', 6, caps=(False, True), colour=(250, 250, 250), light=1.1)
        for k, long in ((-0.17, 0.19), (0.17, 0.19)):  # a fork and a knife
            small.wall(c + side * k - d * long / 2 + (0, 0, 0.004) - side * 0.008, side * 0.016, d * long, 'rs_white', colour=(150, 152, 158),
                       uv=(0, 0, 1, 1))
        g = c + d * 0.13 + side * 0.13
        small.cylinder(g, g + (0, 0, 0.07), 0.006, 'rs_white', 3, colour=(205, 215, 220))
        small.cylinder(g + (0, 0, 0.07), g + (0, 0, 0.16), 0.024, 'rs_white', 5, end_radius=0.036, colour=(196, 214, 220), light=1.15, inside=True)
    return seats


# Front row between the doors, a middle row, and two by the wine rack.
TABLES = {'front left': (-3.35, 2.75, 30), 'front right': (3.6, 2.75, 100), 'left': (-6.5, 5.5, -60), 'mid left': (-2.45, 5.35, 90),
          'mid right': (2.45, 5.35, -20), 'right': (6.5, 4.9, 180), 'back': (-1.9, 8.4, 25)}
seats = {name: table(x, y, angle) for name, (x, y, angle) in TABLES.items()}

# ---- the desk of the head waiter, inside the door, with the book of reservations. He stands behind it and looks at the door.
DESK = (1.75, 1.45)
solid_thing('desk', (DESK[0] - 0.24, DESK[1] - 0.38, 0), (DESK[0] + 0.24, DESK[1] + 0.38, 1.1))
wood.box((DESK[0], DESK[1], 0.52), (0.44, 0.72, 1.04), 'rs_panel', uv=(0, 0, 1, 1), skip='z', colour=WOOD)
wood.box((DESK[0] + 0.2, DESK[1], 0.95), (0.03, 0.68, 0.03), 'rs_wood', colour=TRIM, skip='x')  # a shelf for the menus
wood.box((DESK[0] + 0.21, DESK[1], 0.52), (0.02, 0.68, 0.02), 'rs_wood', colour=TRIM, skip='x')
# The sloping top, higher towards the guests.
a, b = DESK[0] - 0.27, DESK[0] + 0.27
y0, y1 = DESK[1] - 0.4, DESK[1] + 0.4
wood.quad([(b, y0, 1.06), (b, y1, 1.06), (a, y1, 1.14), (a, y0, 1.14)], [(0, 1), (1, 1), (1, 0), (0, 0)], 'rs_wood', colour=(240, 200, 170))
for y in (y0, y1):
    q = [(a, y, 1.04), (b, y, 1.04), (b, y, 1.06), (a, y, 1.14)]
    wood.quad(q if y == y0 else q[::-1], [(0, 1), (1, 1), (1, 0), (0, 0)], 'rs_wood', colour=TRIM)
wood.wall((a, y1, 1.04), (0, y0 - y1, 0), (0, 0, 0.1), 'rs_wood', colour=TRIM)
# The open book, read from behind the desk.
bz = lambda x: 1.06 + (b - x) / (b - a) * 0.08 + 0.006
u0, u1 = DESK[0] - 0.14, DESK[0] + 0.16
small.quad([(u1, y1 - 0.12, bz(u1)), (u1, y0 + 0.12, bz(u1)), (u0, y0 + 0.12, bz(u0)), (u0, y1 - 0.12, bz(u0))][::-1],
           [(1, 1), (0, 1), (0, 0), (1, 0)][::-1], 'rs_book', light=1.15)
small.cylinder((DESK[0] - 0.19, y0 + 0.06, 1.13), (DESK[0] - 0.19, y0 + 0.06, 1.34), 0.012, 'rs_gold', 6)
small.cylinder((DESK[0] - 0.19, y0 + 0.02, 1.32), (DESK[0] - 0.19, y0 + 0.2, 1.32), 0.035, 'rs_gold', 8, caps=(True, True))
small.cylinder((DESK[0] - 0.19, y0 + 0.04, 1.29), (DESK[0] - 0.19, y0 + 0.18, 1.29), 0.02, 'rs_white', 6, colour=(255, 232, 180), glow=True, light=1.4)

# ---- the coat stand by the door, and a potted plant.
CX, CY = -2.55, 0.62
solid_thing('coat stand', (CX - 0.2, CY - 0.2, 0), (CX + 0.2, CY + 0.2, 1.9))
wood.cylinder((CX, CY, 0), (CX, CY, 0.05), 0.2, 'rs_wood', 8, caps=(False, True), colour=TRIM)
wood.cylinder((CX, CY, 0.05), (CX, CY, 1.85), 0.028, 'rs_wood', 6, colour=TRIM)
for k in range(4):
    a_ = np.radians(90 * k + 45)
    wood.cylinder((CX, CY, 1.7), (CX + 0.17 * np.cos(a_), CY + 0.17 * np.sin(a_), 1.82), 0.012, 'rs_gold', 4)
wood.cylinder((CX, CY, 1.85), (CX, CY, 1.862), 0.17, 'rs_white', 8, caps=(True, True), colour=(56, 46, 40))  # a hat that was left
wood.cylinder((CX, CY, 1.862), (CX, CY, 1.97), 0.095, 'rs_white', 8, end_radius=0.085, caps=(False, True), colour=(56, 46, 40))
stand(2011, 4.15, 1.0, what='plant')

# ---- the wine rack at the back: dark wood, squares with the ends of bottles.
R0, R1, DEEP, HIGH = -4.0, 3.0, 0.42, 2.66
solid_thing('wine rack', (R0, BACK - DEEP, 0), (R1, BACK, HIGH))
wood.wall((R0, BACK - 0.075, 0), (R1 - R0, 0, 0), (0, 0, HIGH), 'rs_wood', colour=(150, 120, 100), light=0.7)
wood.box(((R0 + R1) / 2, BACK - DEEP / 2 - 0.02, 0.45), (R1 - R0, DEEP, 0.9), 'rs_panel', uv=(0, 0, 7, 1), colour=WOOD, skip='zY')
wood.box(((R0 + R1) / 2, BACK - DEEP / 2 - 0.04, 0.92), (R1 - R0 + 0.08, DEEP + 0.06, 0.05), 'rs_wood', colour=(240, 205, 175), skip='Y')
wood.box(((R0 + R1) / 2, BACK - DEEP / 2, HIGH), (R1 - R0 + 0.08, DEEP + 0.02, 0.1), 'rs_wood', colour=WOOD, skip='Y')
uprights = np.linspace(R0 + 0.03, R1 - 0.03, 8)
for x in uprights:
    wood.box((x, BACK - 0.22, 1.79), (0.06, 0.34, 1.68), 'rs_wood', colour=WOOD, skip='YzZ')
rows_z = (1.22, 1.5, 1.78, 2.06, 2.34)
for z in rows_z:
    wood.box(((R0 + R1) / 2, BACK - 0.22, z - 0.11), (R1 - R0, 0.34, 0.025), 'rs_wood', colour=(240, 205, 175), skip='YxX')
rng = np.random.default_rng(7)
for x0, x1 in zip(uprights, uprights[1:]):
    for z in rows_z:
        for x in np.linspace(x0 + 0.16, x1 - 0.16, 4):
            if rng.random() < 0.12:
                continue
            tint = ((150, 205, 140), (205, 120, 115), (120, 165, 125))[rng.integers(3)]
            # Only an end of a lying bottle can be seen: the bottom of the glass, or the neck in its foil.
            name, r = ('rs_punt', 0.078) if rng.random() < 0.65 else ('rs_foil', 0.05)
            small.quad([(x - r, BACK - 0.33, z - 0.097), (x + r, BACK - 0.33, z - 0.097), (x + r, BACK - 0.33, z - 0.097 + 2 * r),
                        (x - r, BACK - 0.33, z - 0.097 + 2 * r)], [(0, 1), (1, 1), (1, 0), (0, 0)], name, colour=tint if name == 'rs_punt'
                       else (255, 255, 255), light=1.5)
# Bottles and two bowls on the sideboard of the rack.
for i, x in enumerate((-3.6, 2.5)):
    stand((1669, 1664)[i % 2], x, BACK - 0.3, 0.945)

# ---- the stage in the back left corner, with a grand piano.
sx0, sy0, sx1, sy1 = STAGE
wood.stop((sx0, sy0, 0), (sx1, sy1, STAGE_HIGH))
for a_, b_ in zip(pieces(sx0, sx1, 1.3), pieces(sx0, sx1, 1.3)[1:]):
    wood.quad([(a_, sy0, STAGE_HIGH), (b_, sy0, STAGE_HIGH), (b_, sy1, STAGE_HIGH), (a_, sy1, STAGE_HIGH)],
              [(a_ / 2, sy0 / 2), (b_ / 2, sy0 / 2), (b_ / 2, sy1 / 2), (a_ / 2, sy1 / 2)], 'rs_floor', colour=WHITE, light=1.25)
wood.wall((sx0, sy0, 0), (sx1 - sx0, 0, 0), (0, 0, STAGE_HIGH), 'rs_wood', colour=(235, 195, 160))
wood.wall((sx1, sy0, 0), (0, sy1 - sy0, 0), (0, 0, STAGE_HIGH), 'rs_wood', colour=(235, 195, 160))
BLACK = (26, 24, 28)
# The case, seen from above: the keyboard is at the left end, the long side is straight, and the other side curves in.
OUTLINE = [(-7.95, 8.75), (-6.0, 8.75), (-5.72, 8.95), (-5.78, 9.28), (-6.4, 9.55), (-6.95, 10.0), (-7.3, 10.3), (-7.95, 10.3)]
Z0, Z1 = STAGE_HIGH + 0.66, STAGE_HIGH + 0.98
for (ax, ay), (bx, by) in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]):
    wood.wall((ax, ay, Z0), (bx - ax, by - ay, 0), (0, 0, Z1 - Z0), 'rs_white', colour=BLACK, uv=(0, 0, 1, 1), light=1.3)
for i in range(1, len(OUTLINE) - 1, 2):
    q = [OUTLINE[0], OUTLINE[i], OUTLINE[i + 1], OUTLINE[min(i + 2, len(OUTLINE) - 1)]]
    wood.quad([(x, y, Z1) for x, y in q], [(0, 0), (1, 0), (1, 1), (0, 1)], 'rs_white', colour=(36, 33, 39), light=1.6)
    wood.quad([(x, y, Z0) for x, y in q[::-1]], [(0, 0), (1, 0), (1, 1), (0, 1)], 'rs_white', colour=BLACK)
for (ax, ay), (bx, by) in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]):  # a gilded edge
    small.cylinder((ax, ay, Z1), (bx, by, Z1), 0.012, 'rs_gold', 4)
for x, y in ((-7.75, 8.9), (-7.75, 10.15), (-6.0, 9.02)):
    wood.cylinder((x, y, STAGE_HIGH), (x, y, Z0), 0.045, 'rs_white', 6, end_radius=0.065, colour=BLACK)
    wood.cylinder((x, y, STAGE_HIGH), (x, y, STAGE_HIGH + 0.06), 0.052, 'rs_gold', 6)
# Keys, lid of the keys and the music stand.
wood.box((-8.06, 9.525, Z0 + 0.05), (0.24, 1.55, 0.08), 'rs_white', colour=BLACK, skip='X')
small.quad([(-8.17, 10.24, Z0 + 0.092), (-8.17, 8.81, Z0 + 0.092), (-8.0, 8.81, Z0 + 0.092), (-8.0, 10.24, Z0 + 0.092)],
           [(0, 1), (1, 1), (1, 0), (0, 0)], 'rs_keys', light=1.3)
for y in (8.78, 10.27):
    wood.box((-8.06, y, Z0 + 0.11), (0.24, 0.06, 0.06), 'rs_white', colour=BLACK)
for corner, along in (((-7.82, 9.85, Z1), (0, -0.66, 0)), ((-7.82, 9.19, Z1), (0, 0.66, 0))):  # seen from both sides
    wood.wall(corner, along, (0.1, 0, 0.26), 'rs_white', colour=BLACK, uv=(0, 0, 1, 1), light=1.5)
wood.wall((-7.805, 9.72, Z1 + 0.04), (0, -0.4, 0), (0.07, 0, 0.19), 'rs_white', colour=(232, 224, 200), uv=(0, 0, 1, 1), light=1.1)
solid_thing('piano', (-8.2, 8.7, STAGE_HIGH), (-5.7, 10.35, Z1))
# The bench before the keys.
wood.box((-8.55, 9.52, STAGE_HIGH + 0.45), (0.36, 0.8, 0.1), 'rs_tuft', colour=(170, 110, 110), uv=(0, 0, 1, 0.4))
for dx in (-0.13, 0.13):
    for dy in (-0.33, 0.33):
        wood.box((-8.55 + dx, 9.52 + dy, STAGE_HIGH + 0.2), (0.05, 0.05, 0.4), 'rs_white', colour=BLACK, skip='zZ')
solid_thing('piano bench', (-8.73, 9.12, STAGE_HIGH), (-8.37, 9.92, STAGE_HIGH + 0.5))
# A candelabrum on the piano.
small.cylinder((-6.5, 9.0, Z1), (-6.5, 9.0, Z1 + 0.22), 0.018, 'rs_gold', 6)
small.cylinder((-6.5, 9.0, Z1), (-6.5, 9.0, Z1 + 0.02), 0.08, 'rs_gold', 6, caps=(False, True))
small.box((-6.5, 9.0, Z1 + 0.2), (0.3, 0.02, 0.02), 'rs_gold')
for dx in (-0.14, 0.0, 0.14):
    small.cylinder((-6.5 + dx, 9.0, Z1 + 0.21), (-6.5 + dx, 9.0, Z1 + 0.34), 0.012, 'rs_white', 4, colour=(245, 232, 200), light=1.2)
    small.cylinder((-6.5 + dx, 9.0, Z1 + 0.345), (-6.5 + dx, 9.0, Z1 + 0.4), 0.012, 'rs_white', 4, end_radius=0.001, caps=(False, False),
                   colour=(255, 200, 90), glow=True, light=1.7)
# A curtain of dark red velvet behind the stage.
for wall in ('back', 'left'):
    n = 16 if wall == 'back' else 12
    a_, b_ = ((sx0, sx1) if wall == 'back' else (sy0, sy1))
    for i in range(n):
        s0, s1 = a_ + (b_ - a_) * i / n, a_ + (b_ - a_) * (i + 1) / n
        d0, d1 = (0.05, 0.14) if i % 2 else (0.14, 0.05)
        light = [0.65, 1.0, 1.0, 0.65] if i % 2 else [1.0, 0.65, 0.65, 1.0]
        if wall == 'back':
            q = [(s0, sy1 - d0, STAGE_HIGH), (s1, sy1 - d1, STAGE_HIGH), (s1, sy1 - d1, 3.9), (s0, sy1 - d0, 3.9)]
        else:
            q = [(sx0 + d0, s0, STAGE_HIGH), (sx0 + d1, s1, STAGE_HIGH), (sx0 + d1, s1, 3.9), (sx0 + d0, s0, 3.9)]
        wood.quad(q, [(i / 4, 1), ((i + 1) / 4, 1), ((i + 1) / 4, 0), (i / 4, 0)], 'rs_red', colour=(150, 60, 70), light=light)
wood.box(((sx0 + sx1) / 2, sy1 - 0.09, 3.94), (sx1 - sx0, 0.18, 0.1), 'rs_gold', colour=(225, 200, 150), skip='Y')
wood.box((sx0 + 0.09, (sy0 + sy1) / 2, 3.94), (0.18, sy1 - sy0, 0.1), 'rs_gold', colour=(225, 200, 150), skip='x')

# ---- the left wall: the sideboard with the record player, and pictures.
solid_thing('record sideboard', (LEFT, 3.6, 0), (LEFT + 0.5, 5.2, 0.86))
wood.box((LEFT + 0.25, 4.4, 0.42), (0.48, 1.56, 0.84), 'rs_panel', uv=(0, 0, 2, 1), colour=WOOD, skip='zx')
wood.box((LEFT + 0.27, 4.4, 0.865), (0.54, 1.64, 0.05), 'rs_wood', colour=(240, 205, 175), skip='x')
PLAYER = (LEFT + 0.28, 4.4, 0.95)
small.box((PLAYER[0], PLAYER[1], 0.945), (0.38, 0.46, 0.11), 'rs_wood', colour=(255, 214, 180))
small.cylinder((PLAYER[0], PLAYER[1], 1.0), (PLAYER[0], PLAYER[1], 1.012), 0.155, 'rs_white', 12, caps=(False, True), colour=(24, 22, 24))
small.cylinder((PLAYER[0], PLAYER[1], 1.012), (PLAYER[0], PLAYER[1], 1.018), 0.05, 'rs_white', 8, caps=(False, True), colour=(160, 40, 36))
small.cylinder((PLAYER[0] - 0.12, PLAYER[1] + 0.18, 1.04), (PLAYER[0] + 0.06, PLAYER[1] + 0.07, 1.025), 0.007, 'rs_gold', 4)
for i, y in enumerate((4.86, 4.905, 4.95, 4.995)):  # records in their sleeves
    small.box((LEFT + 0.22, y, 1.045), (0.31, 0.03, 0.31), 'rs_white', colour=((120, 40, 40), (40, 60, 100), (200, 180, 120), (50, 90, 70))[i])


def framed(x, y, z, facing, wide, high, texture, uv=(0, 0, 1, 1), border=0.085, mesh=small):
    """A picture in a gilded frame. (x, y) is on the wall, z the middle. facing: 'x', '-x', 'y' or '-y'."""
    n = np.array({'x': (1, 0, 0), '-x': (-1, 0, 0), 'y': (0, 1, 0), '-y': (0, -1, 0)}[facing], float)
    right = np.cross((0, 0, 1.0), n)
    c = np.array((x, y, z), float) + n * 0.022
    mesh.wall(c - right * wide / 2 - (0, 0, high / 2), right * wide, (0, 0, high), texture, uv=uv, light=1.15)
    for side in (-1, 1):
        mesh.box(c + side * right * (wide + border) / 2 + n * 0.008, tuple(abs(right) * border + abs(n) * 0.05 + np.array((0, 0, high + 2 * border))),
                 'rs_gold', colour=(235, 205, 140))
        mesh.box(c + (0, 0, side * (high + border) / 2) + n * 0.008, tuple(abs(right) * wide + abs(n) * 0.05 + np.array((0, 0, border))), 'rs_gold',
                 colour=(235, 205, 140))


CROP = (0.09, 0.09, 0.91, 0.91)  # the pictures of the game have a white margin
framed(LEFT, 4.4, 2.35, 'x', 2.0, 1.35, 'rs_boats', uv=CROP)
framed(LEFT, 1.35, 2.3, 'x', 0.95, 1.15, 'rs_city', uv=(0.2, 0.09, 0.8, 0.91))
framed(-3.3 + 0.0, FRONT + 0.085, 2.66, 'y', 0.34, 0.44, 'rs_city', uv=(0.25, 0.09, 0.75, 0.91), border=0.04)
framed(3.3, FRONT + 0.085, 2.66, 'y', 0.34, 0.44, 'rs_boats', uv=(0.25, 0.09, 0.75, 0.91), border=0.04)
framed(5.9, KITCHEN_Y - THICK / 2, 2.85, '-y', 1.5, 1.0, 'rs_city', uv=CROP)

# ---- the right wall: the great mirror over the waiters' sideboard.
MIRROR_Y0, MIRROR_Y1, MZ0, MZ1 = 2.6, 5.8, 1.45, 3.35
mx = RIGHT - 0.03
small.wall((RIGHT - 0.006, MIRROR_Y1, MZ0), (0, MIRROR_Y0 - MIRROR_Y1, 0), (0, 0, MZ1 - MZ0), 'rs_white', uv=(0, 0, 1, 1), colour=(150, 170, 178),
           light=1.1)
p.mirror('SFRestaurant', [world((mx, y, z)) for y, z in ((MIRROR_Y1, MZ0), (MIRROR_Y0, MZ0), (MIRROR_Y0, MZ1), (MIRROR_Y1, MZ1))], deep=6.0)
for y in (MIRROR_Y0 - 0.06, MIRROR_Y1 + 0.06):
    small.box((RIGHT - 0.035, y, (MZ0 + MZ1) / 2), (0.07, 0.12, MZ1 - MZ0 + 0.24), 'rs_gold', colour=(235, 205, 140), skip='X')
for z in (MZ0 - 0.06, MZ1 + 0.06):
    small.box((RIGHT - 0.035, (MIRROR_Y0 + MIRROR_Y1) / 2, z), (0.07, MIRROR_Y1 - MIRROR_Y0, 0.12), 'rs_gold', colour=(235, 205, 140), skip='X')
solid_thing('waiters sideboard', (RIGHT - 0.52, 3.2, 0), (RIGHT, 5.2, 0.92))
wood.box((RIGHT - 0.26, 4.2, 0.45), (0.5, 1.96, 0.9), 'rs_panel', uv=(0, 0, 3, 1), colour=WOOD, skip='zX')
wood.box((RIGHT - 0.28, 4.2, 0.925), (0.56, 2.04, 0.05), 'rs_wood', colour=(240, 205, 175), skip='X')
for i, y in enumerate((3.45, 3.7)):
    for k in range(5 - i):
        small.cylinder((RIGHT - 0.27, y, 0.95 + 0.018 * k), (RIGHT - 0.27, y, 0.962 + 0.018 * k), 0.12, 'rs_white', 8, caps=(False, True))
small.cylinder((RIGHT - 0.27, 4.9, 0.95), (RIGHT - 0.27, 4.9, 1.12), 0.1, 'rs_gold', 8, end_radius=0.115, caps=(False, True))
for y in (4.72, 5.08):
    stand(1669, RIGHT - 0.27, y, 1.0 if y == 4.9 else 0.95)

# ---- the kitchen: steel units along its back wall, a work table, and the note of the cook.
sets.kitchen(p, local((6.35, BACK, 0.0)), 45, units=('fridge', 'sink'), style='steel', splash=None, wall_shelf=False, seed=3)
# The cooker, at the end of the units: four rings, four knobs and an oven door with its window and rail.
solid_thing('cooker', (7.87, BACK - 0.64, 0), (8.73, BACK, 0.92))
wood.box((8.3, BACK - 0.32, 0.45), (0.86, 0.62, 0.86), 'rs_white', colour=(176, 180, 184), skip='zY')
wood.box((8.3, BACK - 0.32, 0.9), (0.86, 0.64, 0.04), 'rs_white', colour=(130, 134, 138), skip='Yz')
wood.box((8.3, BACK - 0.635, 0.4), (0.7, 0.015, 0.46), 'rs_white', colour=(150, 154, 158), skip='Y')
wood.box((8.3, BACK - 0.645, 0.4), (0.5, 0.01, 0.24), 'rs_white', colour=(130, 134, 138), skip='Y')
wood.box((8.3, BACK - 0.67, 0.67), (0.6, 0.025, 0.025), 'rs_white', colour=(130, 134, 138), skip='Y')
for k in range(4):
    x = 8.02 + 0.19 * k
    small.cylinder((x, BACK - 0.63, 0.79), (x, BACK - 0.665, 0.79), 0.028, 'rs_white', 6, caps=(False, True), colour=(60, 56, 54))
for x in (8.11, 8.49):
    for y in (BACK - 0.18, BACK - 0.46):
        small.cylinder((x, y, 0.92), (x, y, 0.924), 0.11, 'rs_white', 6, caps=(False, True), colour=(60, 56, 54))
solid_thing('work table', (8.3, 8.0, 0), (RIGHT, 9.6, 0.9))
wood.box((8.7, 8.8, 0.88), (0.8, 1.6, 0.05), 'rs_white', colour=(176, 180, 184))
for x in (8.34, 9.04):
    for y in (8.04, 9.56):
        wood.box((x, y, 0.43), (0.06, 0.06, 0.86), 'rs_white', colour=(130, 134, 138), skip='zZ')
for x, y, count in ((8.55, 8.35, 4), (8.85, 8.7, 2)):  # plates that wait for the soup
    for k in range(count):
        small.cylinder((x, y, 0.905 + 0.016 * k), (x, y, 0.918 + 0.016 * k), 0.12, 'rs_white', 6, caps=(False, True))
def pot(x, y, z, radius, high):
    """A steel pot with its lid, the knob of the lid and two black handles."""
    small.cylinder((x, y, z), (x, y, z + high), radius, 'rs_white', 8, caps=(False, False), colour=(150, 154, 160))
    small.cylinder((x, y, z + high), (x, y, z + high + 0.014), radius * 1.07, 'rs_white', 8, caps=(False, True), colour=(178, 182, 188))
    small.cylinder((x, y, z + high + 0.014), (x, y, z + high + 0.045), 0.022, 'rs_white', 4, caps=(False, True), colour=(60, 56, 54))
    for side in (-1, 1):
        small.box((x, y + side * (radius + 0.03), z + high - 0.04), (0.1, 0.05, 0.025), 'rs_white', colour=(60, 56, 54), skip='z')


pot(8.65, 9.2, 0.905, 0.19, 0.24)
pot(8.12, BACK - 0.19, 0.925, 0.13, 0.18)  # on the cooker
small.cylinder((8.48, BACK - 0.45, 0.925), (8.48, BACK - 0.45, 0.975), 0.11, 'rs_white', 8, caps=(False, False), end_radius=0.14,
               colour=(60, 56, 54))  # a frying pan
small.cylinder((8.48, BACK - 0.45, 0.93), (8.48, BACK - 0.45, 0.935), 0.11, 'rs_white', 8, caps=(False, True), colour=(60, 56, 54))
small.box((8.48, BACK - 0.68, 0.962), (0.035, 0.2, 0.02), 'rs_white', colour=(60, 56, 54))
wood.box((8.95, 9.3, 2.0), (0.28, 1.2, 0.04), 'rs_wood', colour=WOOD, skip='X')
for k in range(5):
    y, top = 8.82 + 0.24 * k, 2.2 + 0.03 * (k % 2)  # tins: steel rims and a label in the colour of what is inside
    label = (('rs_gold', (255, 255, 255)), ('rs_gold', (215, 140, 100)), ('rs_white', (60, 56, 54)))[k % 3]
    for z0, z1, radius, (texture, colour) in ((2.02, top - 0.03, 0.087, label),
                                              (top - 0.03, top, 0.085, ('rs_white', (178, 182, 188)))):
        small.cylinder((8.95, y, z0), (8.95, y, z1), radius, texture, 6, caps=(False, z1 == top), colour=colour)
wood.box((6.9, BACK - 0.05, 2.35), (2.6, 0.04, 0.04), 'rs_white', colour=(150, 154, 158), skip='Y')
for k, (radius, x) in enumerate(((0.17, 5.9), (0.14, 6.35), (0.2, 6.85), (0.12, 7.35), (0.16, 7.8))):
    small.cylinder((x, BACK - 0.07, 2.12 - radius), (x, BACK - 0.13, 2.12 - radius), radius, 'rs_gold', 8, caps=(False, True),
                   colour=(215, 140, 100) if k % 2 else (150, 154, 158))
    small.box((x, BACK - 0.08, 2.24), (0.035, 0.02, 0.24), 'rs_white', colour=(60, 56, 54), skip='Y')
framed(KITCHEN_X + THICK / 2, 8.5, 1.6, 'x', 0.3, 0.3, 'rs_note', border=0.0)

# ---- hanging ivy, as over the tables of the restaurant of the game.
ivy = Mesh()
IVY_Y = 3.6
for x0, x1 in ((-5.95, -2.35), (2.35, 5.95)):
    wood.box(((x0 + x1) / 2, IVY_Y, 3.72), (x1 - x0, 0.3, 0.2), 'rs_wood', colour=TRIM)
    for x in (x0 + 0.2, x1 - 0.2):
        wood.cylinder((x, IVY_Y, 3.8), (x, IVY_Y, CEILING - 0.1), 0.012, 'rs_gold', 4, caps=(False, False))
    for i, (a_, b_) in enumerate(zip(pieces(x0, x1, 1.2), pieces(x0, x1, 1.2)[1:])):
        for dy in (-0.16, 0.16):
            low = 2.95 + 0.18 * ((i + (dy > 0)) % 2)
            ivy.quad([(a_, IVY_Y + dy, low), (b_, IVY_Y + dy, low), (b_, IVY_Y + dy, 3.82), (a_, IVY_Y + dy, 3.82)],
                     [(0, 1), (1, 1), (1, 0), (0, 0)], 'rs_ivy', light=1.1)
ivy.make(day=140, night=120, shade=(1, 1, 1)).flags = 0x200004

# ---- the chandeliers: two rings of brass with candles.
for x, y in CHANDELIERS:
    wood.cylinder((x, y, 3.85), (x, y, CEILING), 0.016, 'rs_gold', 4, caps=(False, False))
    small.cylinder((x, y, 3.7), (x, y, 3.95), 0.07, 'rs_gold', 8, end_radius=0.03, caps=(True, False))
    for radius, z, count in ((0.62, 3.55, 8),):
        ring = [np.array((x + radius * np.cos(2 * np.pi * k / count), y + radius * np.sin(2 * np.pi * k / count), z)) for k in range(count)]
        for k, at in enumerate(ring):
            small.cylinder(at, ring[(k + 1) % count], 0.018, 'rs_gold', 3)
            if k % 2 == 0:
                small.cylinder((x, y, z + 0.22), at, 0.009, 'rs_gold', 4)
            small.cylinder(at, at + (0, 0, 0.04), 0.045, 'rs_gold', 4)
            small.cylinder(at + (0, 0, 0.04), at + (0, 0, 0.17), 0.017, 'rs_white', 4, caps=(False, False), colour=(250, 238, 205), light=1.3)
            small.cylinder(at + (0, 0, 0.175), at + (0, 0, 0.27), 0.024, 'rs_white', 4, end_radius=0.002, caps=(False, False),
                           colour=(255, 214, 120), glow=True, light=1.75)
# Wall lamps on the pilasters.
for x, y, (nx, ny) in PILASTERS:
    out = lambda d, z: np.array((x + nx * d, y + ny * d, z))
    small.cylinder(out(0.07, 2.02), out(0.2, 2.08), 0.012, 'rs_gold', 4)
    small.cylinder(out(0.2, 2.06), out(0.2, 2.1), 0.035, 'rs_gold', 4, caps=(True, False))
    small.cylinder(out(0.2, 2.1), out(0.2, 2.28), 0.075, 'rs_white', 8, end_radius=0.045, caps=(True, False), colour=(255, 214, 150), glow=True, light=1.4)

wood.make()
cloth.make(day=175, night=150, shade=(1.0, 0.94, 0.85))
small.make()

# ---------------------------------------------------------------------------------------------------------------- doors
p.remove_door('FDREST1', -2463.06, 132.287)
p.date_door('FDREST1')
# Two swing doors of glass in the middle of each portal, hinged at both sides.
FY = 0.025
front_angle = float(np.degrees(np.arctan2(F[0, 1], F[0, 0])))
doors = []
for x in PORTALS:
    doors.append(p.door('portal', local((x - 0.95, FY, 0.0)), front_angle, (-90, 90)))
    doors.append(p.door('portal', local((x + 0.95, FY, 0.0)), front_angle + 180, (-90, 90)))
kitchen_door = p.door('kitchen', local((KITCHEN_DOOR[0] - 0.03, KITCHEN_Y, 0.0)), front_angle, (-90, 90))

# ---------------------------------------------------------------------------------------------------------------- the building
cuts = [((x - HALF, -0.012, -0.012), (x + HALF, FRONT + 0.03, TOP)) for x in PORTALS]
room_cut = ((LEFT, FRONT, -0.05), (RIGHT, BACK, CEILING))
parts = []
for q in p.building.parts:
    for low, high in cuts + [room_cut]:
        q = cut.part(q, low, high, rows=F, origin=ORIGIN)
    parts.append(q)
solid = p.building.collision
for low, high in [((x - HALF, -0.012, -0.012), (x + HALF, FRONT + 0.03, TOP)) for x in PORTALS] + [room_cut]:
    solid = cut.collision(solid, low, high, rows=F, origin=ORIGIN)
p.change_building(parts, solid)
# Two occluders of the game stand inside the hotel and would hide the room.
p.map_lines += ['NoOccluder=-2457.29, 116.768, -3.4949', 'NoOccluder=-2477.79, 139.887, -3.4949']

# ---------------------------------------------------------------------------------------------------------------- people
# (model, (x, y), height over a standing person, look, animation, what they do)
couple, alone = seats['front right'], seats['left']
CROWD = [(171, (2.35, 1.45), 0.0, (-1, 0), 'COP_AMBIENT, Coplook_think', 'the head waiter, behind the desk with the book'),
         (91, couple['b'][0], 0.35, couple['b'][1], 'FOOD, FF_Sit_Look', 'the woman of the couple'),
         (187, couple['c'][0], 0.35, couple['c'][1], 'FOOD, FF_Sit_Eat2', 'the man of the couple'),
         (57, alone['a'][0], 0.35, alone['a'][1], 'FOOD, FF_Sit_Eat1', 'eats alone by the piano'),
         (168, (6.85, 10.1), 0.0, (0, 1), 'BD_FIRE, wash_up', 'the cook, at the sink')]

p.opening  # every portal is a window to the street, and each has a pair of doors
for x in PORTALS:
    for low, high in (((x - DOOR_HALF, -0.02, 0.0), (x + DOOR_HALF, FRONT, DOOR_HIGH)),
                      ((x - HALF, -0.02, 0.0), (x - 0.97, FRONT, TOP)), ((x + 0.97, -0.02, 0.0), (x + HALF, FRONT, TOP)),
                      ((x - 0.97, -0.02, 2.12), (x + 0.97, FRONT, TOP))):
        p.openings.append({'low': low, 'high': high, 'axis': 1, 'rows': F_ROWS, 'origin': world((0, 0, 0))})

corners = np.array([world((x, y, z)) for x in (LEFT, RIGHT) for y in (0.0, BACK) for z in (-0.5, CEILING + 0.3)])
low, high = corners.min(0), corners.max(0)
p.ini = '''[Indoor.SFRestaurant]
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
Name=FDREST1
Sky=4
Windows=1
''' % (*low, *high)
p.ini += '\n[Crowd.SFRestaurant]\nCenter=%.2f,%.2f,%.2f\nRadius=45\n' % tuple(world((0.0, 5.5, 1.0))) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, model, *world((*at, 1.0 + up)), heading(*look), i + 1, anim)
    for i, (model, at, up, look, anim, _) in enumerate(CROWD))

# Guests from the street. 1 is on the pavement before the door. They come from behind the two ends of the hotel.
NODES = ((0.0, -1.7), (0.0, 1.2), (0.0, 3.9), (0.0, 6.9), (-4.4, 3.9), (-4.4, 7.0), (4.4, 7.0), (0.0, 9.7), (-4.4, 9.7), (7.9, 6.7))
way = lambda q, z=1.0: '%.2f,%.2f,%.2f' % tuple(world((*q, z)))
EXITS = [(10.4, -1.7), (11.5, -2.3)]  # round the north end of the front; the south side has no point that is both near and unseen
SPOTS = [(7, (0, 1)), (9, (-1, 0)), (8, (0, 1)), (10, (1, -0.6))]  # at the ivy, by the piano, before the wine rack, at the mirror
p.ini += '\n[Shop.SFRestaurant]\nCenter=%s\nRadius=45\nPickRadius=30\nMax=2\nInterval=25,60\nOutside=1\nExit1=%s\nExit2=%s\n' % (
    way((0.0, 5.0)), way(EXITS[0]), way(EXITS[1]))
p.ini += ''.join('Node%d=%s\n' % (i + 1, way(q)) for i, q in enumerate(NODES))
p.ini += 'Links=1-2,2-3,3-4,3-5,5-6,4-7,4-8,6-9,7-10\n' + ''.join(
    'Spot%d=%d, %d\n' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)) + 'Pay=2, %d\n' % heading(1, 0)

# The record player on the sideboard plays quietly.
music.add(p, 'record player', local((PLAYER[0] + 0.25, PLAYER[1], 1.05)), 'Master Sounds 98.3', hours=(12, 24), volume=0.3, reach=13,
          doors=doors[2:4])

# ---------------------------------------------------------------------------------------------------------------- checks and pictures
p.street = world((0.0, -2.0, 1.0))
p.goals = {name: world((*at, 0.5)) for name, at in {
    'inside the door': (0.0, 1.2), 'before the desk': (0.7, 1.45), 'the left door': (PORTALS[0], 1.4), 'the right door': (PORTALS[2], 1.4),
    'at the mirror': (7.6, 2.3), 'by the record player': (-7.9, 3.0), 'before the piano stage': (-5.6, 7.2), 'on the stage': (-6.4, 8.2),
    'before the wine rack': (0.0, 9.7), 'the back left': (-4.4, 9.5), 'the kitchen': (6.9, 9.2)}.items()}
EYES = [world((*f, 1.65)) for f in ((0.0, 1.2), (PORTALS[0], 1.3), (PORTALS[2], 1.3), (-8.3, 2.2), (-7.0, 7.6), (-4.4, 5.0), (0.0, 4.0),
                                    (0.0, 9.6), (4.4, 6.6), (8.3, 1.2), (8.0, 6.4), (6.9, 9.0), (-4.4, 9.6), (3.8, 9.6))]


def own_checks():
    """People who stand in furniture, and a floor that is not solid."""
    out = []
    for model, (x, y), up, _, _, _ in CROWD:
        out += ['ped %d stands in %s' % (model, name) for name, lo, hi in solid_boxes
                if not up and lo[2] < 1.7 and hi[2] > 0.3 and lo[0] - 0.2 < x < hi[0] + 0.2 and lo[1] - 0.2 < y < hi[1] + 0.2]
    tri = np.vstack([t.solid() for t in p.room if len(t.solid())])
    tri = (p.building.local(tri.reshape(-1, 3)) - ORIGIN) @ F.T
    tri = tri.reshape(-1, 3, 3)
    flat = tri[(abs(tri[:, :, 2]) < 0.01).all(1)]
    area = np.linalg.norm(np.cross(flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0]), axis=1).sum() / 2
    want = (RIGHT - LEFT) * (BACK - FRONT)
    print('note: solid floor %.1f m2 of %.1f' % (area, want))
    if area < want - 0.1:
        out.append('the floor of the room is not solid everywhere')
    return out


def shot(things, e, t, size=(800, 500), fov=80, **kw):
    return scene.picture(things, world(e), world(t), size, fov, **kw)


def views():
    folder = p.save()
    things = p.things()
    eye = lambda e, t, size=(800, 500), fov=80, **kw: shot(things, e, t, size, fov, **kw)
    eye((6.9, 1.6, 3.0), (-3.5, 8.0, 0.8), (1600, 900), 92).save(os.path.join(folder, 'progress.png'))
    shots = [eye((0.0, -13.0, 2.6), (0.0, 0, 2.2), fov=80), eye((-9.0, -5.0, 1.7), (0.0, 0.0, 2.2)),
             eye((0.0, -3.0, 1.7), (0.0, 1.0, 1.9), fov=85), eye((6.7, -3.6, 1.7), (5.0, 3.0, 1.6), fov=80),
             eye((0.0, 0.8, 1.7), (-1.0, 9.0, 1.4), fov=95), eye((-8.4, 1.0, 2.2), (2.0, 7.0, 0.9), fov=90),
             eye((-1.0, 4.2, 1.8), (-8.0, 9.8, 1.0), fov=80), eye((-0.5, 5.8, 1.8), (-0.3, 11.0, 1.5), fov=80),
             eye((0.2, 4.0, 1.8), (6.5, 8.5, 1.4), fov=80), eye((2.0, 7.6, 1.9), (9.0, 3.0, 1.6), fov=85),
             eye((-3.0, 6.0, 1.9), (3.0, 0.3, 1.6), fov=90), eye((3.3, 0.6, 1.9), (0.8, 1.6, 1.0), fov=70),
             eye((0.3, 0.7, 1.7), (3.0, 2.3, 0.9), fov=80), eye((3.4, 1.0, 1.8), (3.9, 3.4, 0.8), fov=65),
             eye((4.9, 7.9, 1.9), (8.0, 10.8, 1.0), fov=100), eye((8.6, 8.2, 1.9), (5.0, 10.2, 1.0), fov=95),
             eye((-6.2, 2.6, 1.7), (-9.1, 4.6, 1.4), fov=85), eye((2.0, 2.0, 1.7), (-3.0, 0.3, 1.5), fov=85),
             eye((0.0, 5.0, 40), (0.0, 5.05, 0), fov=32, cut=world((0, 0, 3.0))[2]),
             eye((0.0, 5.0, 40), (0.0, 5.05, 0), fov=32, cut=world((0, 0, 1.3))[2], collision=True),
             eye((-6.0, -2.0, 1.6), (-6.5, 0.0, 1.6)), eye((1.6, -1.2, 1.6), (0.0, 0.2, 1.2)),
             eye((0.0, 6.0, 1.6), (0.0, 0.0, 2.4), fov=95), eye((-6.0, 1.8, 1.7), (-9.0, 9.0, 2.6), fov=90)]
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
    if '--quick' in sys.argv:
        p.save()
    else:
        views()
    problems = sets.clashes(p) + p.check(EYES) + own_checks()
    print('\n'.join(problems) or 'every check passed')
    print('music: record player at world %s' % np.round(world((PLAYER[0] + 0.25, PLAYER[1], 1.05)), 2).tolist())
    for model, at, up, look, anim, what in CROWD:
        print('ped %d %s at %s heading %d: %s' % (model, what, np.round(world((*at, 1.0 + up)), 2).tolist(), heading(*look), anim))
