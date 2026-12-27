"""Hollis Marine Engines: a boat engine shop in the brick warehouses of Easter Basin, San Fierro.

The warehouse is L-shaped and nobody could ever enter it. We take the north-east corner of the big wing, behind the green double
door on the side of the open yard and the three arched windows around that corner. The rest of the warehouse stays closed.

Everything is laid out in the room frame: X goes east towards the door wall, Y north towards the two windows, Z up from our floor.
The walls of the building are 3 degrees off the axes of its model.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import col
import cut
import dff
import life
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('BoatEnginesSF', 'gen_whouse02_sfse', (-1711, -48), 19280)
B = p.building

# ------------------------------------------------------------------------------------------------------------- the room frame
ROWS = sets.turn(-3)                       # room point @ ROWS + ORIGIN = model point
FLOOR = -3.01                              # in the model; the yard is at -3.06
ORIGIN = np.array((2.0, 3.5, FLOOR)) @ ROWS
F_ROWS = ROWS @ B.rows

W, D, H = 8.70, 8.16, 3.40                 # inner size of the room
OUT_E, OUT_N = 9.23, 8.46                  # the outer faces of the east and the north wall
# The painted windows: the glass of the painting. The red frame and the stone arch around it stay on the building.
HALF, SILL, SPRING, APEX = 0.80, 0.48, 1.27, 1.865
NORTH_WINDOWS = (2.585, 6.04)              # X of their middles
EAST_WINDOW = 1.99                         # Y of its middle
# The painted double door.
HINGES, DOOR_X, DOOR_H = (4.26, 6.66), 8.78, 2.19
OPEN = (HINGES[0] + 0.03, HINGES[1] - 0.03, DOOR_H - 0.03)


def L(x, y, z=0.0):
    """A point of the room in the frame of the building."""
    return np.array((x, y, z), float) @ ROWS + ORIGIN


def world(x, y, z=0.0):
    return p.world(L(x, y, z))[0]


def heading(dx, dy):
    v = world(dx, dy) - world(0, 0)
    return round(math.degrees(math.atan2(-v[0], v[1]))) % 360


# ------------------------------------------------------------------------------------------------------------- textures
def font(size, name):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


rng = np.random.default_rng(1952)


def game(archive, name, size):
    return txd.decode(txd.find(archive, name)).convert('RGB').resize((size, size), Image.LANCZOS)


def noise(size, cells, seed):
    small = np.random.default_rng(seed).random((cells, cells))
    return np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize(size, Image.BICUBIC), float) / 255 - 0.5


brick = game(B.archive, 'ws_oldwarehouse1', 512)
# A plain part of the wall of the warehouse, about 2 x 2 m of bricks, between its mouldings.
plain_brick = brick.crop((40, 150, 180, 290)).resize((256, 256), Image.LANCZOS)
a = np.asarray(plain_brick, float)
grey = a.mean(2, keepdims=True)


def painted(colour, keep, seed):
    """Paint over brick: the joints still show."""
    relief = (grey - grey.mean()) * keep
    out = np.array(colour, float) + relief + noise((256, 256), 9, seed)[..., None] * 22
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


p.texture('hm_white', painted((204, 201, 188), 0.75, 3), plain=True)
p.texture('hm_green', painted((72, 108, 92), 0.8, 4), plain=True)
p.texture('hm_plain', Image.new('RGB', (16, 16), (240, 240, 240)), plain=True)
for name, source in (('cj_wood1', 'contachou1_lae2'), ('metalic_64', 'contachou1_lae2'), ('a51_glass', 'a51_alpha'),
                     ('mp_diner_woodwall', 'rybath')):
    p.texture(name, like=(source, name))
sets.glass(p)  # clear glass in place of the wavy one copied above

# The floor: concrete with the oil of forty years under the engine, the bench and the tank. One picture for the whole floor.
concrete = np.asarray(game(B.archive, 'ws_rooftarmac1', 256).convert('L'), float)
concrete = np.tile(concrete, (2, 2))
floor = 118 + (concrete - concrete.mean()) * 0.28 + noise((512, 512), 12, 7) * 30
floor = np.stack([floor, floor * 0.98, floor * 0.93], 2)
yy, xx = np.mgrid[0:512, 0:512]
px, py = (xx + 0.5) / 512 * W, (1 - (yy + 0.5) / 512) * D
ragged = noise((512, 512), 60, 8) * 0.9
for cx, cy, rx, ry, dark in ((4.35, 3.6, 1.0, 0.7, 0.55), (3.1, 5.6, 0.9, 0.5, 0.4), (1.1, 3.0, 0.45, 0.9, 0.4), (1.1, 5.4, 0.4, 0.6, 0.35),
                             (6.6, 4.9, 0.35, 0.25, 0.3), (4.3, 7.4, 0.8, 0.35, 0.45), (0.8, 7.2, 0.5, 0.4, 0.4), (3.2, 2.9, 0.2, 0.2, 0.5),
                             (5.3, 2.7, 0.12, 0.12, 0.5), (7.6, 1.0, 0.6, 0.5, 0.35)):
    k = np.clip((1.25 - np.hypot((px - cx) / rx, (py - cy) / ry) + ragged) * 1.6, 0, 1)[..., None] * dark
    floor = floor * (1 - k) + np.array((34, 28, 20)) * k
p.texture('hm_floor', Image.fromarray(np.clip(floor, 0, 255).astype(np.uint8)), plain=True)

# ---- the sheet with every sign and paper.
sheet = Image.new('RGB', (1024, 1024), (128, 128, 128))
SHEET = {}


def paper(name, box, back, lines, border=None, grain=5, pictures_=()):
    """lines: (text, font, size, colour, y of the middle, x of the middle or None)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    base = np.array(back, float) + noise((w, h), 7, len(SHEET) + 20)[..., None] * grain * 3 + rng.normal(0, grain / 2, (h, w, 1))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=4)
    for text, face, size, colour, y, x in lines:
        while d.textlength(text, font=font(size, face)) > w * 0.88:
            size -= 1
        d.text((w / 2 if x is None else x, y), text, font=font(size, face), fill=colour, anchor='mm')
    sheet.paste(im, (x0, y0))
    SHEET[name] = box
    return ImageDraw.Draw(sheet)


INK, RED, CREAM, PEN = (38, 36, 34), (150, 36, 26), (232, 224, 198), (30, 42, 100)
# The board over the door: 2.42 x 0.29 m.
paper('sign', (0, 0, 1024, 124), (38, 66, 56), [('HOLLIS  MARINE  ENGINES', 'georgiab', 66, CREAM, 50, None),
                                                ('INBOARD · OUTBOARD · DIESEL   SINCE 1952', 'georgiab', 38, CREAM, 98, None)], CREAM, 4)
paper('labour', (0, 128, 384, 384), (214, 204, 172), [('SHOP RATE', 'impact', 58, RED, 46, None), ('$30 an hour', 'arialbd', 40, INK, 112, None),
                                                      ('$45 if you watch', 'arialbd', 40, INK, 166, None),
                                                      ('$60 if you help', 'arialbd', 40, INK, 220, None)], INK)
d = paper('tides', (384, 128, 640, 512), (226, 226, 214), [('TIDE TABLE', 'impact', 40, (30, 60, 110), 30, None),
                                                           ('San Fierro Bay', 'georgia', 26, INK, 66, None),
                                                           ('NOVEMBER 1992', 'arialbd', 22, RED, 96, None),
                                                           ('day      high     low', 'cour', 20, INK, 126, None)])
for i in range(15):
    minutes = 252 + i * 49
    d.text((384 + 128, 128 + 148 + i * 15), '%2d     %2d:%02d    %2d:%02d' % (i + 1, (minutes // 60 - 1) % 12 + 1, minutes % 60,
           ((minutes + 372) // 60 - 1) % 12 + 1, (minutes + 372) % 60), font=font(16, 'cour'), fill=INK, anchor='mm')
d = paper('calendar', (640, 128, 896, 512), (238, 236, 228), [('NOVEMBER', 'arialbd', 32, RED, 190, None), ('1992', 'arialbd', 24, INK, 222, None),
                                                              ('BAYSIDE  ROPE  CO.', 'georgiab', 22, (30, 60, 110), 362, None)])
for i in range(30):
    d.text((640 + 30 + (i % 7) * 33, 128 + 250 + (i // 7) * 22), str(i + 1), font=font(17, 'arial'), fill=INK, anchor='mm')
d.line((640 + 20, 128 + 340, 640 + 236, 128 + 340), fill=(120, 120, 120))
PHOTOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'photos')


def photo(name, make):
    path = os.path.join(PHOTOS, name + '.png')
    if not os.path.exists(path):
        os.makedirs(PHOTOS, exist_ok=True)
        make().save(path)
    return Image.open(path).convert('RGB')


bridge = photo('bridge', lambda: pictures.photo((-2585, 1280, 42), (-2690, 1560, 50), (512, 384), radius=450, old=True, lod=True))
ships = photo('ships', lambda: pictures.photo((-1640, 150, 30), (-1560, 75, 8), (512, 384), radius=250, old=True, lod=True))
for name, image, x in (('bridge', bridge, 256), ('ships', ships, 512)):
    mount = Image.new('RGB', (256, 196), (228, 220, 198))
    mount.paste(image.resize((236, 176), Image.LANCZOS), (10, 10))
    sheet.paste(mount, (x, 512))
    SHEET[name] = (x, 512, x + 256, 708)
paper('licence', (768, 512, 1024, 708), (230, 220, 186), [('CITY OF SAN FIERRO', 'georgiab', 20, INK, 30, None),
                                                          ('Trade Certificate', 'georgia', 30, RED, 66, None),
                                                          ('A. Hollis', 'segoesc', 30, PEN, 112, None),
                                                          ('marine engine fitter', 'georgia', 18, INK, 146, None),
                                                          ('March 1952', 'georgia', 18, INK, 170, None)], (120, 90, 40))
paper('note', (256, 708, 512, 900), (240, 230, 150), [('Skipper Ames -', 'segoepr', 30, PEN, 38, None),
                                                      ('new impeller', 'segoepr', 30, PEN, 80, None),
                                                      ('Friday. CASH.', 'segoepr', 30, PEN, 122, None)])
paper('dial', (512, 708, 768, 780), (222, 196, 130), [('55    70    90    120    160', 'arialbd', 16, INK, 24, None),
                                                      ('| | | | | | | | | | | | | | | | |', 'arial', 16, RED, 50, None)], grain=3)
d = paper('grille', (768, 708, 896, 836), (150, 122, 82), [])
for x in range(772, 896, 9):
    d.line((x, 710, x, 834), fill=(96, 74, 48), width=3)
paper('oil', (896, 708, 1024, 836), (170, 40, 30), [('XOOMER', 'impact', 30, CREAM, 44, None), ('2-STROKE OIL', 'arialbd', 15, CREAM, 80, None),
                                                    ('1 quart', 'arial', 14, CREAM, 104, None)])
paper('nosmoke', (0, 900, 384, 1024), (232, 228, 214), [('NO SMOKING', 'impact', 62, RED, 46, None), ('near the wash tank', 'arialbd', 30, INK, 100, None)], RED)
yy, xx = np.mgrid[0:196, 0:256]
glass_ = 112 + yy * 0.22 + noise((256, 196), 5, 40) * 34 + 62 * np.exp(-((xx + yy * 0.8 - 110) / 14) ** 2) \
    + 40 * np.exp(-((xx + yy * 0.8 - 160) / 6) ** 2)
sheet.paste(Image.fromarray(np.clip(np.stack([glass_ * 0.92, glass_, glass_ * 1.05], 2), 0, 255).astype(np.uint8)), (0, 512))
SHEET['mirror'] = (0, 512, 256, 708)
p.texture('hm_sheet', sheet)


# ------------------------------------------------------------------------------------------------------------- our meshes
class Stub:
    def texture(self, name):
        return name


LAMPS = ((1.55, 3.0), (1.55, 5.6), (4.35, 3.0), (4.6, 6.6), (5.7, 1.5), (7.4, 5.3))
LAMP_Z = 2.45


class Mesh(sets.Mesh):
    """A model in the room frame, with warm pools of light under the lamps."""

    def __init__(self):
        super().__init__(Stub())

    def paper(self, name, centre, normal, width, height, turn=0.0, light=1.0):
        """A piece of the sheet on a wall, readable from the side of `normal`."""
        x0, y0, x1, y1 = SHEET[name]
        n = np.array(normal, float)
        right = np.cross((0, 0, 1.0), n) if abs(n[2]) < 0.9 else np.array((1.0, 0, 0))
        up = np.cross(n, right)
        a = math.radians(turn)
        right, up = right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a)
        c = np.array(centre, float)
        ring = [c - right * width / 2 - up * height / 2, c + right * width / 2 - up * height / 2,
                c + right * width / 2 + up * height / 2, c - right * width / 2 + up * height / 2]
        uv = np.array([(x0 + 1, y1 - 1), (x1 - 1, y1 - 1), (x1 - 1, y0 + 1), (x0 + 1, y0 + 1)]) / 1024
        self.face(ring, n, 'hm_sheet', uv=uv, light=light)

    def rod(self, start, end, radius, texture='hm_plain', colour=(255, 255, 255), sides=8, caps=True, **kw):
        """A round bar. We give a thin one fewer sides, and leave the ends of the thinnest open."""
        widest = max(radius, kw.get('end_radius') or 0)
        sides = min(sides, 4 if widest < 0.012 else 5 if widest < 0.025 else 6 if widest < 0.06 else sides)
        super().rod(start, end, radius, texture, colour, sides, caps and widest >= 0.012, **kw)

    def make(self, flags=None, origin=(0, 0, 0), solid=True, lit=True):
        part = self.part()
        v = np.array(part.v)
        if lit:
            d = np.stack([np.linalg.norm((v + origin - (x, y, LAMP_Z)) * (1, 1, 0.7), axis=1) for x, y in LAMPS], 1)
            pool = np.clip(0.74 + 0.34 * np.exp(-(d / 1.7) ** 2).sum(1), 0.74, 1.12)
            for colours, warm in ((part.day, (0.93, 0.92, 0.89)), (part.night, (0.92, 0.82, 0.66))):
                colours[:, :3] = np.clip(colours[:, :3] * pool[:, None] * warm, 0, 255).astype(np.uint8)
        collision = self.collision if solid else col.Collision('new', 0)
        thing = p.make([part], L(*origin), collision, rows=F_ROWS)
        if flags:
            thing.flags = flags
        return thing


def between(m, a, b, texture='hm_plain', colour=(255, 255, 255), **kw):
    a, b = np.array(a, float), np.array(b, float)
    m.box(np.minimum(a, b), np.maximum(a, b), texture, colour, **kw)


STEEL, IRON, DARK, BLACK = (168, 172, 176), (92, 94, 98), (60, 60, 64), (30, 30, 32)
RUST, BRONZE, WOODEN, TIMBER = (140, 88, 58), (196, 150, 82), (190, 160, 125), (150, 116, 84)

# ------------------------------------------------------------------------------------------------------------- the shell
shell = Mesh()


def rect(m, axis, at, a, b, facing, texture, tile=2.0, colour=(255, 255, 255), v0=None, **kw):
    """A rectangle across `axis`; a and b are the ranges on the two other axes, in their order."""
    i, j = [k for k in range(3) if k != axis]
    c = np.full((4, 3), at, float)
    c[:, i] = [a[0], a[1], a[1], a[0]]
    c[:, j] = [b[0], b[0], b[1], b[1]]
    n = np.zeros(3)
    n[axis] = facing
    m.face(c, n, texture, colour, tile=tile, **kw)


def steps(a, b, step=0.9):
    n = max(1, int(math.ceil((b - a) / step - 1e-6)))
    return list(np.linspace(a, b, n + 1))


def arc(centre, i):
    """A point of the arch of a window: (along the wall, height), i from 0 (right) to 12 (left)."""
    a = math.pi * i / 12
    return centre + HALF * math.cos(a), SPRING + (APEX - SPRING) * math.sin(a)


def inner_wall(axis, at, span, facing, holes):
    """A painted brick wall: green up to 1.15 m, white above, with holes (from, to, z from, z to) along the other axis."""
    cuts = sorted(set(steps(*span)) | {h[k] for h in holes for k in (0, 1)})
    heights = sorted({0, 1.15, 2.2, H} | {h[k] for h in holes for k in (2, 3) if 0 < h[k] < H})
    for s0, s1 in zip(cuts, cuts[1:]):
        for z0, z1 in zip(heights, heights[1:]):
            if any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                continue
            shade = 0.86 if z0 == 0 else 1.0 if z1 < H else 0.9
            rect(shell, axis, at, (s0, s1), (z0, z1), facing, 'hm_green' if z1 <= 1.15 else 'hm_white', 1.7, light=shade)


def spandrels(axis, at, facing, centre):
    """The wall between the square cut of a window and its arch."""
    for corner, run in ((centre + HALF, range(0, 6)), (centre - HALF, range(6, 12))):
        for i in run:
            pts = [(corner, APEX), arc(centre, i), arc(centre, i + 1)]
            q = [((at, s, z) if axis == 0 else (s, at, z)) for s, z in pts]
            n = np.zeros(3)
            n[axis] = facing
            shell.face(q, n, 'hm_white', tile=1.7, light=1.0)


NORTH_HOLES = [(c - HALF, c + HALF, SILL, APEX) for c in NORTH_WINDOWS]
EAST_HOLES = [(EAST_WINDOW - HALF, EAST_WINDOW + HALF, SILL, APEX), (OPEN[0], OPEN[1], -0.1, OPEN[2])]
inner_wall(1, D, (0, W), -1, NORTH_HOLES)
inner_wall(0, W, (0, D), -1, EAST_HOLES)
inner_wall(0, 0.0, (0, D), 1, [])
inner_wall(1, 0.0, (0, W), 1, [])
for c in NORTH_WINDOWS:
    spandrels(1, D, -1, c)
spandrels(0, W, -1, EAST_WINDOW)
for low, high in (((-0.2, -0.2, 0), (0, D + 0.2, H)), ((0, -0.2, 0), (W + 0.1, 0, H))):
    shell.solid(low, high)
# The north wall and the east wall are solid around their openings.
for s0, s1 in ((0, NORTH_HOLES[0][0]), (NORTH_HOLES[0][1], NORTH_HOLES[1][0]), (NORTH_HOLES[1][1], W)):
    shell.solid((s0, D, 0), (s1, D + 0.2, H))
for s0, s1 in ((0, EAST_HOLES[0][0]), (EAST_HOLES[0][1], OPEN[0]), (OPEN[1], D)):
    shell.solid((W, s0, 0), (W + 0.1, s1, H))
for h in NORTH_HOLES:
    shell.solid((h[0], D, 0), (h[1], D + 0.2, SILL))
    shell.solid((h[0], D, APEX), (h[1], D + 0.2, H))
shell.solid((W, EAST_HOLES[0][0], 0), (W + 0.1, EAST_HOLES[0][1], SILL))
shell.solid((W, EAST_HOLES[0][0], APEX), (W + 0.1, EAST_HOLES[0][1], H))
shell.solid((W, OPEN[0], OPEN[2]), (W + 0.1, OPEN[1], H))

# Floor in squares for the light, and a ceiling of boards on beams.
for x0, x1 in zip(steps(0, W), steps(0, W)[1:]):
    for y0, y1 in zip(steps(0, D), steps(0, D)[1:]):
        q = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
        shell.face(q, (0, 0, 1), 'hm_floor', uv=[(x / W, 1 - y / D) for x, y, _ in q], light=1.0)
        shell.face([(x, y, H) for x, y, _ in q], (0, 0, -1), 'mp_diner_woodwall', (150, 128, 110), tile=1.8, light=0.85)
shell.solid((0, 0, -0.15), (W, D, 0))
shell.solid((0, 0, H), (W, D, H + 0.1))
for x in (1.7, 3.95, 6.2):
    between(shell, (x - 0.08, 0, H - 0.2), (x + 0.08, D, H), 'cj_wood1', (130, 105, 80), skip='Z', tile=1.2)
# The rail of the hoist, under the beams, over the diesel.
for z0, z1, half in ((2.98, 3.01, 0.07), (3.01, 3.17, 0.018), (3.17, 3.2, 0.07)):
    between(shell, (0.02, 3.62 - half, z0), (W - 0.02, 3.62 + half, z1), 'metalic_64', (196, 150, 40))

# The reveals of the windows, through the thick wall, and the stone floor of the door.
for axis, centre, room, outer in ((1, NORTH_WINDOWS[0], D, OUT_N), (1, NORTH_WINDOWS[1], D, OUT_N), (0, EAST_WINDOW, W, OUT_E)):
    def pt(s, depth, z, axis=axis):
        return (depth, s, z) if axis == 0 else (s, depth, z)

    end = outer - 0.004
    ring = [(centre - HALF, SILL), (centre + HALF, SILL)] + [arc(centre, i) for i in range(13)] + [(centre - HALF, SILL)]
    for (s0, z0), (s1, z1) in zip(ring, ring[1:]):
        if abs(s0 - s1) < 1e-6 and abs(z0 - z1) < 1e-6:
            continue
        middle = np.array(((s0 + s1) / 2, (z0 + z1) / 2))
        inwards = np.array((centre, (SILL + SPRING) / 2)) - middle
        normal = np.array((z1 - z0, s0 - s1))
        if normal @ inwards < 0:
            normal = -normal
        n = pt(normal[0], 0.0, normal[1])
        bottom = abs(z0 - SILL) < 1e-6 and abs(z1 - SILL) < 1e-6
        shell.face([pt(s0, room, z0), pt(s1, room, z1), pt(s1, end, z1), pt(s0, end, z0)], n, 'cj_wood1' if bottom else 'hm_white',
                   (215, 190, 160) if bottom else (255, 255, 255), tile=1.0, light=1.0 if bottom else 0.9)
    # A board as a sill on the room side.
    between(shell, pt(centre - HALF - 0.08, room - 0.07, SILL - 0.045), pt(centre + HALF + 0.08, room + 0.02, SILL + 0.012), 'cj_wood1',
            (200, 170, 135))
rect(shell, 2, 0.0, (W, OUT_E), (OPEN[0] - 0.08, OPEN[1] + 0.08), 1, 'hm_plain', colour=(46, 43, 39))
shell.solid((W, OPEN[0] - 0.08, -0.15), (OUT_E, OPEN[1] + 0.08, 0.0))
# The green wooden frame around the two leaves, and the board above them that carries the name.
for y0, y1 in ((OPEN[0] - 0.09, OPEN[0]), (OPEN[1], OPEN[1] + 0.09)):
    between(shell, (W - 0.015, y0, 0), (DOOR_X + 0.06, y1, 2.47), 'hm_green', solid=True)
between(shell, (W - 0.015, OPEN[0], OPEN[2]), (DOOR_X + 0.035, OPEN[1], 2.47), 'hm_green')
shell.paper('sign', (DOOR_X + 0.042, (OPEN[0] + OPEN[1]) / 2, 2.31), (1, 0, 0), 2.34, 0.283, light=1.0)
shell.make()

# ------------------------------------------------------------------------------------------------------------- the windows
frames, glass = Mesh(), Mesh()
FRAME = (164, 80, 62)
for axis, centre, outer in ((1, NORTH_WINDOWS[0], OUT_N), (1, NORTH_WINDOWS[1], OUT_N), (0, EAST_WINDOW, OUT_E)):
    def pt(s, depth, z, axis=axis):
        return (depth, s, z) if axis == 0 else (s, depth, z)

    y0, y1 = outer - 0.11, outer - 0.06
    for s0, s1, z0, z1 in ((centre - HALF, centre - HALF + 0.055, SILL, SPRING), (centre + HALF - 0.055, centre + HALF, SILL, SPRING),
                           (centre - HALF, centre + HALF, SILL, SILL + 0.07), (centre - HALF, centre + HALF, SPRING - 0.03, SPRING + 0.03),
                           (centre - 0.028, centre + 0.028, SILL, APEX - 0.01), (centre - 0.41, centre - 0.385, SILL, SPRING),
                           (centre + 0.385, centre + 0.41, SILL, SPRING), (centre - HALF, centre + HALF, 0.89, 0.915)):
        between(frames, pt(s0, y0, z0), pt(s1, y1, z1), colour=FRAME)
    for i in range(12):
        (s0, z0), (s1, z1) = arc(centre, i), arc(centre, i + 1)
        low = [(centre + (s - centre) * 0.93, SPRING + (z - SPRING) * 0.9) for s, z in ((s0, z0), (s1, z1))]
        down = pt(centre - (s0 + s1) / 2, 0.0, SPRING - (z0 + z1) / 2)
        frames.face([pt(low[0][0], y0, low[0][1]), pt(low[1][0], y0, low[1][1]), pt(low[1][0], y1, low[1][1]), pt(low[0][0], y1, low[0][1])],
                    down, 'hm_plain', FRAME, light=0.8)
        inner = [(centre + (s - centre) * 0.93, SPRING + (z - SPRING) * 0.9) for s, z in ((s0, z0), (s1, z1))]
        for depth, side in ((y0, -1), (y1, 1)):
            q = [pt(s0, depth, z0), pt(s1, depth, z1), pt(inner[1][0], depth, inner[1][1]), pt(inner[0][0], depth, inner[0][1])]
            frames.face(q, pt(0, side, 0), 'hm_plain', FRAME, light=0.95)
    ring = [(centre - HALF, SILL), (centre + HALF, SILL)] + [arc(centre, i) for i in range(13)]
    at = (y0 + y1) / 2
    for a_, b_ in zip(ring[1:], ring[2:]):
        glass.face([pt(ring[0][0], at, ring[0][1]), pt(a_[0], at, a_[1]), pt(b_[0], at, b_[1])], pt(0, -1, 0), 'a51_glass',
                   uv=[(0.05, 0.05), (0.1, 0.05), (0.1, 0.1)], light=1.0)
    glass.solid(pt(centre - HALF, at - 0.01, SILL), pt(centre + HALF, at + 0.01, APEX))
frames.make(solid=False)
glass.make(flags=0x200004, lit=False)

# ------------------------------------------------------------------------------------------------------------- tools and engines
work, iron, small = Mesh(), Mesh(), Mesh()


def loft(m, pt, levels, colour):
    """A rounded cover. levels: (height, back, front, half width, colour above it or None) from the bottom up."""
    def ring(z, a0, a1, b):
        e, k = min(a1 - a0, 2 * b) * 0.28, 0.3
        outline = ((a0 + e, -b), (a1 - e, -b), (a1 - e * k, -b + e * k), (a1, -b + e), (a1, b - e), (a1 - e * k, b - e * k), (a1 - e, b),
                   (a0 + e, b), (a0 + e * k, b - e * k), (a0, b - e), (a0, -b + e), (a0 + e * k, -b + e * k))
        return [pt(a, s, z) for a, s in outline]

    rings = [ring(*level[:4]) for level in levels]
    for (r0, r1), level in zip(zip(rings, rings[1:]), levels):
        middle = (np.mean(r0, 0) + np.mean(r1, 0)) / 2
        for i in range(12):
            q = [r0[i], r0[(i + 1) % 12], r1[(i + 1) % 12], r1[i]]
            out = np.mean(q, 0) - middle
            n = np.cross(q[1] - q[0], q[3] - q[0])
            n = n / np.linalg.norm(n)
            n = n if n @ out > 0 else -n
            m.face(q, n, 'hm_plain', level[4] or colour, light=0.72 + 0.28 * max(0, n[2]) + 0.16 * abs(n[0]))
    m.face(rings[-1], (0, 0, 1), 'hm_plain', colour, light=1.0)
    m.face(rings[0], (0, 0, -1), 'hm_plain', colour, light=0.55)


def outboard(m, base, out, colour, band=(230, 230, 225), stripped=False):
    """An outboard motor. base: the point of the clamp on a transom. out: the direction from the boat to the propeller, along an axis.
    stripped=True: without its cover."""
    base, out = np.array(base, float), np.array((*out, 0.0))
    side = np.cross((0, 0, 1.0), out)

    def pt(a, b, z):
        return base + out * a + side * b + (0, 0, z)

    def block(a0, a1, b, z0, z1, c, texture='hm_plain'):
        between(m, pt(a0, -b, z0), pt(a1, b, z1), texture, c)

    block(-0.10, 0.25, 0.13, 0.10, 0.17, DARK)
    if stripped:
        block(-0.06, 0.20, 0.09, 0.17, 0.33, STEEL, 'metalic_64')                     # cylinders
        for z in (0.21, 0.27):
            m.rod(pt(0.20, 0, z), pt(0.25, 0, z), 0.018, 'hm_plain', (232, 230, 220), 6)  # spark plugs
            m.rod(pt(0.25, 0, z), pt(0.20, 0.13, 0.12), 0.007, 'hm_plain', BLACK, 4, caps=False)
        m.rod(pt(0.05, 0, 0.33), pt(0.05, 0, 0.39), 0.13, 'metalic_64', IRON, 12)      # flywheel
        m.rod(pt(0.05, 0, 0.39), pt(0.05, 0, 0.43), 0.035, 'metalic_64', STEEL, 8)
        block(-0.11, -0.06, 0.07, 0.19, 0.29, BRONZE, 'metalic_64')                   # carburettor
    else:
        loft(m, pt, ((0.17, -0.12, 0.29, 0.145, None), (0.21, -0.14, 0.31, 0.16, band), (0.25, -0.14, 0.31, 0.16, None),
                     (0.35, -0.13, 0.30, 0.155, None), (0.41, -0.09, 0.26, 0.12, None), (0.43, -0.03, 0.18, 0.07, None)), colour)
        block(0.03, 0.11, 0.032, 0.43, 0.455, BLACK)                                  # filler cap
    m.rod(pt(-0.14, 0.05, 0.22), pt(-0.40, 0.09, 0.27), 0.017, 'metalic_64', IRON, 6)   # tiller
    m.rod(pt(-0.40, 0.09, 0.27), pt(-0.53, 0.11, 0.29), 0.028, 'hm_plain', BLACK, 6)
    block(-0.06, 0.05, 0.11, -0.10, 0.10, IRON, 'metalic_64')     # clamp bracket
    for s in (-0.08, 0.08):
        m.rod(pt(-0.12, s, -0.03), pt(-0.05, s, -0.03), 0.012, 'metalic_64', STEEL, 6)
        m.rod(pt(-0.135, s, -0.07), pt(-0.135, s, 0.01), 0.008, 'metalic_64', STEEL, 4)
    block(0.04, 0.16, 0.038, -0.52, 0.12, colour)            # leg
    block(-0.04, 0.30, 0.085, -0.42, -0.40, colour)          # plate over the propeller
    m.rod(pt(-0.03, 0, -0.56), pt(0.23, 0, -0.56), 0.052, 'hm_plain', colour, 8, end_radius=0.04)
    m.rod(pt(-0.09, 0, -0.56), pt(-0.03, 0, -0.56), 0.012, 'hm_plain', colour, 8, end_radius=0.052)
    for q in ([pt(0.02, 0, -0.60), pt(0.17, 0, -0.60), pt(0.13, 0, -0.69)],):
        for s in (side, -side):
            m.face(q, s, 'hm_plain', colour)
    propeller(m, pt(0.27, 0, -0.56), out, 0.115)


def propeller(m, centre, axis, radius, colour=BRONZE):
    """Three blades on a hub."""
    centre, axis = np.array(centre, float), np.array(axis, float)
    x = np.cross(axis, (0, 0, 1.0))
    x /= np.linalg.norm(x)
    y = np.cross(axis, x)
    m.rod(centre - axis * 0.04, centre + axis * 0.04, radius * 0.22, 'metalic_64', colour, 8)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        r = lambda da, f, lift: centre + (x * math.cos(a + da) + y * math.sin(a + da)) * radius * f + axis * lift * radius
        q = [r(-0.5, 0.18, -0.12), r(-0.55, 0.75, -0.2), r(-0.1, 1.0, 0.0), r(0.45, 0.8, 0.18), r(0.4, 0.2, 0.12)]
        for k in (1, 2, 3):       # triangle by triangle, so that both sides of the twisted blade are cut the same way
            for n in (axis, -axis):
                m.face([q[0], q[k], q[k + 1]], n, 'metalic_64', colour, tile=0.3, light=1.0 if n @ axis > 0 else 0.8)


def mug(x, y, z, colour):
    """A mug of 9 cm with a handle."""
    small.rod((x, y, z), (x, y, z + 0.092), 0.04, 'hm_plain', colour, 8)
    small.face([(x + 0.034 * math.cos(a), y + 0.034 * math.sin(a), z + 0.0925) for a in np.arange(8) * math.pi / 4], (0, 0, 1),
               'hm_plain', (70, 44, 28), light=1.0)
    between(small, (x + 0.038, y - 0.006, z + 0.022), (x + 0.064, y + 0.006, z + 0.07), 'hm_plain', colour, skip='x')


def tin(x, y, z, r, h, colour, m=small):
    m.rod((x, y, z), (x, y, z + h), r, 'metalic_64', colour, 8)


def oil_can(x, y, z, facing):
    """A quart of two-stroke oil with its label towards `facing`."""
    between(small, (x - 0.05, y - 0.035, z), (x + 0.05, y + 0.035, z + 0.19), colour=(170, 40, 30))
    small.rod((x - 0.02, y, z + 0.19), (x - 0.02, y, z + 0.22), 0.016, 'hm_plain', BLACK, 6)
    n = np.array((*facing, 0.0))
    small.paper('oil', np.array((x, y, z + 0.095)) + n * (0.0365 if facing[0] == 0 else 0.0515), n, 0.066 if facing[0] else 0.096, 0.12)


# ---- the long bench on the west wall: the vice, a carburettor in pieces, and the tools on their board.
BY0, BY1, BZ = 1.75, 6.45, 0.92
for y0, y1 in zip(steps(BY0, BY1, 1.2), steps(BY0, BY1, 1.2)[1:]):
    between(work, (0.0, y0, BZ - 0.07), (0.75, y1, BZ), 'cj_wood1', (196, 170, 140), skip='x', tile=1.2)
for y in (BY0 + 0.04, 3.3, 4.9, BY1 - 0.1):
    for x in (0.04, 0.65):
        between(work, (x, y, 0), (x + 0.07, y + 0.06, BZ - 0.07), 'cj_wood1', TIMBER, skip='zZ')
between(work, (0.05, BY0 + 0.05, 0.28), (0.68, BY1 - 0.05, 0.32), 'cj_wood1', TIMBER, skip='x')
work.solid((0, BY0, 0), (0.75, BY1, BZ))
# Under the bench: crates of parts.
for i, (y, c) in enumerate(((2.05, (150, 120, 85)), (2.7, RUST), (3.6, (120, 130, 110)), (5.2, (150, 120, 85)), (5.85, IRON))):
    between(iron, (0.12, y, 0.32), (0.62, y + 0.45, 0.52 + 0.05 * (i % 2)), 'cj_wood1' if c == (150, 120, 85) else 'metalic_64', c, tile=0.6)
# The vice at the far end.
between(iron, (0.48, 5.62, BZ), (0.66, 5.86, BZ + 0.04), 'metalic_64', DARK)
between(iron, (0.52, 5.68, BZ + 0.04), (0.64, 5.80, BZ + 0.10), 'metalic_64', (60, 90, 110))
for x in (0.60, 0.70):
    between(iron, (x, 5.66, BZ + 0.10), (x + 0.04, 5.82, BZ + 0.18), 'metalic_64', (60, 90, 110))
iron.rod((0.74, 5.74, BZ + 0.09), (0.86, 5.74, BZ + 0.09), 0.016, 'metalic_64', STEEL, 6)
iron.rod((0.86, 5.65, BZ + 0.09), (0.86, 5.83, BZ + 0.09), 0.007, 'metalic_64', STEEL, 4)
# A cloth with the parts of a carburettor laid out in order.
rect(small, 2, BZ + 0.004, (0.18, 0.66), (3.35, 4.35), 1, 'hm_plain', colour=(118, 112, 100))
between(small, (0.3, 3.45, BZ), (0.46, 3.62, BZ + 0.09), 'metalic_64', (185, 180, 165))
small.rod((0.38, 3.535, BZ + 0.09), (0.38, 3.535, BZ + 0.13), 0.04, 'metalic_64', STEEL, 8)
for i, (x, y) in enumerate(((0.3, 3.78), (0.45, 3.8), (0.56, 3.74), (0.34, 3.98), (0.5, 4.02), (0.4, 4.18), (0.55, 4.22))):
    small.rod((x, y, BZ), (x, y, BZ + 0.015 + 0.012 * (i % 3)), 0.012 + 0.007 * (i % 2), 'metalic_64', BRONZE if i % 3 == 0 else STEEL, 6)
for y in (2.0, 2.14, 2.29):
    tin(0.16, y, BZ, 0.05, 0.12, (150, 150, 155) if y != 2.14 else (120, 60, 40))
oil_can(0.18, 2.5, BZ, (1, 0))
oil_can(0.18, 2.64, BZ, (1, 0))
mug(0.55, 2.55, BZ, (60, 90, 120))
# The board of tools.
between(work, (0.0, 2.15, 1.2), (0.035, 5.25, 2.2), 'mp_diner_woodwall', (185, 160, 125), skip='x')


def on_board(y0, z0, y1, z1, width, colour, depth=0.016, texture='metalic_64'):
    """A flat bar on the board from (y0, z0) to (y1, z1)."""
    d = np.array((y1 - y0, z1 - z0))
    s = np.array((-d[1], d[0])) / np.linalg.norm(d) * width / 2
    q = [(y0 + s[0], z0 + s[1]), (y1 + s[0], z1 + s[1]), (y1 - s[0], z1 - s[1]), (y0 - s[0], z0 - s[1])]
    x = 0.037 + depth
    iron.face([(x, y, z) for y, z in q], (1, 0, 0), texture, colour, light=1.0)
    for (ya, za), (yb, zb) in zip(q, q[1:] + q[:1]):
        out = np.array((zb - za, ya - yb))
        if out @ (np.array((ya + yb, za + zb)) - (np.array(q).mean(0) * 2)) < 0:
            out = -out
        iron.face([(0.035, ya, za), (0.035, yb, zb), (x, yb, zb), (x, ya, za)], (0, out[0], out[1]), texture, colour, light=0.7)


# Spanners from large to small, each with its open jaws at both ends.
for i in range(8):
    y, long = 2.35 + i * 0.125, 0.40 - i * 0.028
    top = 2.05
    on_board(y, top - 0.04, y, top - long + 0.04, 0.022, STEEL)
    for z, up in ((top - 0.04, 1), (top - long + 0.04, -1)):
        for s in (-1, 1):
            on_board(y + s * 0.006, z, y + s * (0.026 - i * 0.0012), z + up * 0.045, 0.016, STEEL)
# Two hammers, a mallet, pliers and a hacksaw.
for y, z in ((3.5, 2.05), (3.72, 2.02)):
    on_board(y, z - 0.04, y, z - 0.36, 0.032, (190, 150, 105), texture='cj_wood1')
    on_board(y - 0.07, z - 0.02, y + 0.07, z - 0.02, 0.06, DARK, 0.035)
on_board(3.96, 1.98, 3.96, 1.66, 0.035, (190, 150, 105), texture='cj_wood1')
on_board(3.88, 2.0, 4.04, 2.0, 0.11, (170, 130, 90), 0.06, 'cj_wood1')
for y in (4.22, 4.4):
    for s in (-1, 1):
        on_board(y, 1.92, y + s * 0.045, 1.70, 0.018, (170, 40, 30))
        on_board(y, 1.92, y - s * 0.02, 2.04, 0.014, DARK)
on_board(4.6, 2.02, 5.08, 2.02, 0.03, (80, 90, 100))
on_board(4.6, 2.02, 4.62, 1.86, 0.025, (80, 90, 100))
on_board(5.08, 2.02, 5.06, 1.86, 0.025, (80, 90, 100))
on_board(4.62, 1.87, 5.06, 1.87, 0.012, STEEL)
on_board(5.06, 1.87, 5.17, 1.76, 0.04, (170, 40, 30), 0.022, 'hm_plain')
# Screwdrivers in a row below.
for i in range(7):
    y = 2.4 + i * 0.11
    on_board(y, 1.50, y, 1.38, 0.028, ((170, 40, 30), (220, 180, 50))[i % 2], 0.028, 'hm_plain')
    on_board(y, 1.38, y, 1.26 + 0.01 * (i % 3), 0.01, STEEL)
# A shelf above the board with tins and boxes.
between(work, (0.0, 2.0, 2.40), (0.28, 5.9, 2.44), 'cj_wood1', (170, 140, 110), skip='x')
for y in (2.1, 3.9, 5.75):
    between(iron, (0.0, y, 2.22), (0.22, y + 0.03, 2.40), 'metalic_64', IRON, skip='xZ')
y = 2.12
for i in range(14):
    if i % 3 == 2:
        between(small, (0.04, y, 2.44), (0.25, y + 0.30, 2.60), 'mp_diner_woodwall', ((170, 140, 100), (130, 140, 120))[i % 2], skip='x')
        y += 0.36
    else:
        r = 0.065 + 0.015 * (i % 2)
        tin(0.15, y + r, 2.44, r, 0.14 + 0.05 * ((i * 7) % 3), ((140, 140, 148), (150, 60, 40), (90, 110, 80), (60, 80, 120))[i % 4])
        y += 2 * r + 0.06
# Gaskets and drive belts on nails, north of the board.
for y, z, r, c in ((5.55, 1.85, 0.17, BLACK), (5.57, 1.82, 0.15, BLACK), (5.98, 1.9, 0.12, (150, 80, 60)), (6.28, 1.7, 0.09, (185, 165, 130)),
                   (6.0, 1.45, 0.07, (185, 165, 130))):
    for i in range(10):
        a0, a1 = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
        on_board(y + r * math.cos(a0), z + r * math.sin(a0), y + r * math.cos(a1), z + r * math.sin(a1), 0.018, c, 0.008, 'hm_plain')
    between(iron, (0.0, y - 0.008, z + r - 0.008), (0.07, y + 0.008, z + r + 0.008), 'metalic_64', IRON, skip='x')

# ---- the pillar drill beyond the bench.
between(iron, (0.1, 6.72, 0), (0.62, 7.12, 0.07), 'metalic_64', (70, 105, 90), solid=True)
iron.rod((0.24, 6.92, 0.07), (0.24, 6.92, 1.72), 0.04, 'metalic_64', STEEL, 8)
between(iron, (0.24, 6.78, 0.9), (0.62, 7.06, 0.95), 'metalic_64', IRON)
between(iron, (0.12, 6.80, 1.42), (0.56, 7.04, 1.72), 'metalic_64', (70, 105, 90))
iron.rod((0.48, 6.92, 1.42), (0.48, 6.92, 1.26), 0.035, 'metalic_64', STEEL, 8)
iron.rod((0.48, 6.92, 1.26), (0.48, 6.92, 1.10), 0.008, 'metalic_64', DARK, 4)
for a in (-0.9, 0.4, 1.7):
    end = (0.50 + 0.14 * math.cos(a), 7.08, 1.55 + 0.14 * math.sin(a))
    iron.rod((0.50, 7.05, 1.55), end, 0.008, 'metalic_64', STEEL, 4)
    iron.rod(end, (end[0], 7.11, end[2]), 0.017, 'hm_plain', BLACK, 6)
iron.solid((0.1, 6.72, 0), (0.62, 7.12, 1.75))

# ---- the wash tank for parts in the corner, its lid open against the wall, with its own tap.
between(iron, (0.12, 7.52, 0.62), (1.22, D - 0.04, 0.66), 'metalic_64', (130, 70, 50))
for x0, x1, y0, y1 in ((0.12, 0.15, 7.52, D - 0.04), (1.19, 1.22, 7.52, D - 0.04), (0.15, 1.19, 7.52, 7.55), (0.15, 1.19, D - 0.07, D - 0.04)):
    between(iron, (x0, y0, 0.66), (x1, y1, 0.90), 'metalic_64', (170, 90, 60))
rect(small, 2, 0.78, (0.15, 1.19), (7.55, D - 0.07), 1, 'metalic_64', colour=(96, 82, 52))
for x in (0.14, 1.16):
    for y in (7.54, D - 0.09):
        between(iron, (x, y, 0), (x + 0.04, y + 0.04, 0.62), 'metalic_64', IRON, skip='zZ')
small.face([(0.12, D - 0.05, 0.90), (1.22, D - 0.05, 0.90), (1.22, D - 0.01, 1.42), (0.12, D - 0.01, 1.42)], (0, -1, 0.05), 'metalic_64', (170, 90, 60))
iron.rod((0.9, D - 0.03, 0.9), (0.9, D - 0.03, 1.12), 0.014, 'metalic_64', STEEL, 6)
iron.rod((0.9, D - 0.03, 1.12), (0.9, 7.82, 1.12), 0.014, 'metalic_64', STEEL, 6)
iron.rod((0.9, 7.82, 1.12), (0.9, 7.82, 1.04), 0.014, 'metalic_64', STEEL, 6)
between(iron, (0.86, D - 0.08, 1.12), (0.94, D - 0.01, 1.15), 'hm_plain', (170, 40, 30))
small.rod((0.45, 7.7, 0.90), (0.62, 7.66, 0.93), 0.018, 'cj_wood1', TIMBER, 6)        # the brush
iron.solid((0.12, 7.52, 0), (1.22, D, 0.92))
small.paper('nosmoke', (0.67, D - 0.006, 1.72), (0, -1, 0), 0.62, 0.2)

# ---- the outboards on their rack between the two windows.
for x in (3.55, 5.07):
    between(work, (x, 7.62, 0), (x + 0.08, 7.72, 1.02), 'cj_wood1', TIMBER, skip='z')
    between(work, (x, 7.5, 0), (x + 0.08, D - 0.02, 0.07), 'cj_wood1', TIMBER)
    between(work, (x, 7.72, 0.72), (x + 0.08, D - 0.02, 0.8), 'cj_wood1', TIMBER, skip='y')
between(work, (3.55, 7.63, 0.94), (5.15, 7.71, 1.06), 'cj_wood1', (180, 148, 112))
# Their propellers point to the room.
outboard(work, (3.98, 7.67, 1.06), (0, -1), (46, 86, 122))
outboard(work, (4.72, 7.67, 1.06), (0, -1), (168, 52, 40), (235, 230, 214))
work.solid((3.55, 7.1, 0), (5.15, D, 1.5))
work.solid((1.75, 5.9, 0.6), (2.35, 6.2, 1.35))           # the engine on the end of the test tank

# ---- the test tank: a steel trough with water, and an engine clamped to its end.
TX0, TX1, TY0, TY1, TZ = 2.05, 3.75, 5.62, 6.48, 0.84
for x0, x1, y0, y1 in ((TX0, TX0 + 0.04, TY0, TY1), (TX1 - 0.04, TX1, TY0, TY1), (TX0, TX1, TY0, TY0 + 0.04), (TX0, TX1, TY1 - 0.04, TY1)):
    between(iron, (x0, y0, 0.08), (x1, y1, TZ), 'metalic_64', (122, 132, 130), tile=1.0)
    between(iron, (x0 - 0.01, y0 - 0.01, TZ), (x1 + 0.01, y1 + 0.01, TZ + 0.035), 'metalic_64', RUST)
for x in (TX0 + 0.04, TX1 - 0.14):
    between(iron, (x, TY0, 0), (x + 0.1, TY1, 0.08), 'metalic_64', IRON)
for x0, x1 in zip(steps(TX0 + 0.04, TX1 - 0.04, 0.45), steps(TX0 + 0.04, TX1 - 0.04, 0.45)[1:]):
    rect(small, 2, 0.70, (x0, x1), (TY0 + 0.04, TY1 - 0.04), 1, 'metalic_64', colour=(70, 92, 90))
outboard(work, (TX0 + 0.13, (TY0 + TY1) / 2, TZ + 0.06), (1, 0), (222, 216, 200), (46, 86, 122))
between(iron, (TX0 - 0.02, 5.93, TZ - 0.12), (TX0 + 0.2, 6.17, TZ + 0.04), 'cj_wood1', TIMBER)
iron.solid((TX0, TY0, 0), (TX1, TY1, TZ + 0.04))
# A red fuel line from a tank on the floor.
for a_, b_ in zip(((1.83, 6.2, 0.26), (1.86, 6.14, 0.5), (1.96, 6.08, 1.0), (2.05, 6.05, 1.12)),
                  ((1.86, 6.14, 0.5), (1.96, 6.08, 1.0), (2.05, 6.05, 1.12), (2.14, 6.04, 1.14))):
    small.rod(a_, b_, 0.009, 'hm_plain', (130, 30, 25), 5, caps=False)
between(iron, (1.68, 6.1, 0.02), (1.96, 6.45, 0.26), 'hm_plain', (170, 40, 30), solid=True)

# ---- the diesel of a fishing boat on two bearers, waiting for the hoist.
for y in (3.30, 3.82):
    between(work, (3.45, y, 0), (5.30, y + 0.14, 0.22), 'cj_wood1', TIMBER)
ENGINE, COVER = (96, 116, 104), (150, 60, 44)
between(iron, (3.82, 3.42, 0.22), (4.72, 3.80, 0.40), 'metalic_64', DARK)                     # sump
between(iron, (3.70, 3.36, 0.40), (4.86, 3.86, 0.76), 'metalic_64', ENGINE, tile=0.8)         # block
between(iron, (3.76, 3.42, 0.76), (4.80, 3.78, 0.88), 'metalic_64', IRON, tile=0.8)           # head
for k in range(4):
    x = 3.80 + k * 0.25
    between(iron, (x, 3.45, 0.88), (x + 0.22, 3.73, 0.98), 'metalic_64', COVER)
    iron.rod((x + 0.11, 3.59, 0.98), (x + 0.11, 3.59, 1.005), 0.035, 'hm_plain', BLACK, 6)
    iron.rod((x + 0.11, 3.42, 0.84), (x + 0.11, 3.30, 0.84), 0.035, 'metalic_64', RUST, 8)           # exhaust
    for a_, b_ in (((x + 0.11, 3.78, 0.84), (x + 0.11, 3.90, 0.9)), ((x + 0.11, 3.90, 0.9), (x + 0.11, 3.91, 0.62))):
        iron.rod(a_, b_, 0.009, 'metalic_64', BRONZE, 5, caps=False)
iron.rod((3.78, 3.28, 0.84), (4.82, 3.28, 0.84), 0.052, 'metalic_64', RUST, 8)
iron.rod((4.82, 3.28, 0.84), (4.96, 3.28, 0.62), 0.052, 'metalic_64', RUST, 8)
iron.rod((3.95, 3.91, 0.62), (4.75, 3.91, 0.62), 0.04, 'metalic_64', STEEL, 8)                       # fuel pump
iron.rod((3.56, 3.61, 0.54), (3.70, 3.61, 0.54), 0.27, 'metalic_64', (78, 80, 84), 14)               # flywheel
iron.rod((3.52, 3.61, 0.54), (3.56, 3.61, 0.54), 0.07, 'metalic_64', STEEL, 10)
for k in range(5):
    a = 2 * math.pi * k / 5
    iron.rod((3.554, 3.61 + 0.17 * math.cos(a), 0.54 + 0.17 * math.sin(a)), (3.54, 3.61 + 0.17 * math.cos(a), 0.54 + 0.17 * math.sin(a)),
             0.022, 'hm_plain', BLACK, 6)
between(iron, (4.86, 3.44, 0.36), (5.18, 3.78, 0.68), 'metalic_64', ENGINE)                   # gearbox
iron.rod((5.18, 3.61, 0.50), (5.28, 3.61, 0.50), 0.09, 'metalic_64', STEEL, 10)
for x in (3.9, 4.6):
    for z0, z1 in ((0.98, 1.06),):
        iron.rod((x, 3.79, z0 - 0.14), (x, 3.79, z1), 0.02, 'metalic_64', STEEL, 6)          # lifting eyes
iron.solid((3.45, 3.22, 0), (5.30, 3.96, 1.0))
# The pan that catches the oil, and a rag.
for x0, x1, y0, y1, z1 in ((4.05, 4.55, 3.45, 3.80, 0.03),):
    between(small, (x0, y0, 0.004), (x1, y1, z1), 'metalic_64', BLACK)
for q, c in (((( 4.95, 3.31, 0.225), (5.12, 3.29, 0.226), (5.06, 3.40, 0.26), (4.97, 3.43, 0.225)), (160, 60, 50)),
             (((5.06, 3.40, 0.26), (5.12, 3.29, 0.226), (5.19, 3.42, 0.225)), (130, 45, 40))):
    small.face(q, (0, 0, 1), 'hm_plain', c)
iron.rod((4.74, 3.60, 1.06), (4.96, 3.60, 1.06), 0.085, 'metalic_64', BLACK, 10)      # air filter
iron.rod((4.76, 3.60, 0.9), (4.76, 3.60, 1.02), 0.035, 'metalic_64', IRON, 8)
# The chain block on the rail, its chain and its hook over the engine.
between(iron, (4.27, 3.52, 2.84), (4.49, 3.72, 2.98), 'metalic_64', (196, 150, 40))
between(iron, (4.25, 3.50, 2.62), (4.51, 3.74, 2.84), 'metalic_64', (170, 60, 40))
for x, low in ((4.33, 1.52), (4.56, 1.75)):
    z = 2.66
    i = 0
    while z > low:
        half = np.array((0.016, 0, 0) if i % 2 else (0, 0.016, 0))
        link = [np.array((x, 3.62, height)) + s * half for height, s in ((z - 0.06, -1), (z - 0.06, 1), (z, 1), (z, -1))]
        for face in (np.cross(half, (0, 0, 1)), -np.cross(half, (0, 0, 1))):
            small.face(link, face, 'metalic_64', STEEL, light=0.85)
        z -= 0.05
        i += 1
between(iron, (4.29, 3.59, 1.42), (4.37, 3.65, 1.52), 'metalic_64', (196, 150, 40))
for a_, b_ in (((4.33, 3.62, 1.42), (4.33, 3.62, 1.33)), ((4.33, 3.62, 1.33), (4.37, 3.62, 1.30)), ((4.37, 3.62, 1.30), (4.40, 3.62, 1.35))):
    iron.rod(a_, b_, 0.012, 'metalic_64', STEEL, 6)

# ---- the warm corner: an iron stove, its pipe, the kettle, wood, and the chair before it.
SX, SY = 0.72, 0.72
between(iron, (0.3, 0.3, 0), (1.2, 1.2, 0.025), 'metalic_64', (110, 108, 104))
for dx in (-0.17, 0.17):
    for dy in (-0.17, 0.17):
        iron.rod((SX + dx, SY + dy, 0.02), (SX + dx * 0.8, SY + dy * 0.8, 0.17), 0.025, 'metalic_64', BLACK, 6)
iron.rod((SX, SY, 0.16), (SX, SY, 0.24), 0.27, 'metalic_64', BLACK, 12)
iron.rod((SX, SY, 0.24), (SX, SY, 0.74), 0.24, 'metalic_64', DARK, 12, caps=False)
iron.rod((SX, SY, 0.74), (SX, SY, 0.80), 0.28, 'metalic_64', BLACK, 12)
for x, y, r in ((SX + 0.08, SY + 0.07, 0.10), (SX - 0.11, SY - 0.09, 0.08)):
    for radius, z, c in ((r, 0.806, IRON), (r * 0.7, 0.808, DARK), (r * 0.35, 0.810, IRON)):
        iron.face([(x + radius * math.cos(a), y + radius * math.sin(a), z) for a in np.arange(10) * math.pi / 5], (0, 0, 1), 'metalic_64', c, light=1.0)
# The door of the fire looks at the chair, with the glow behind its slots.
between(iron, (SX + 0.22, SY - 0.12, 0.34), (SX + 0.255, SY + 0.12, 0.60), 'metalic_64', IRON)
for z in (0.39, 0.43, 0.47):
    between(small, (SX + 0.255, SY - 0.07, z), (SX + 0.258, SY + 0.07, z + 0.018), 'hm_plain', (255, 150, 50), skip='x', light=1.6)
iron.rod((SX + 0.27, SY + 0.09, 0.53), (SX + 0.27, SY + 0.02, 0.53), 0.01, 'metalic_64', STEEL, 6)
iron.rod((SX - 0.08, SY - 0.08, 0.80), (SX - 0.08, SY - 0.08, H), 0.07, 'metalic_64', (52, 50, 50), 10, caps=False)
iron.rod((SX - 0.08, SY - 0.08, 2.0), (SX - 0.08, SY - 0.08, 2.05), 0.085, 'metalic_64', BLACK, 10)
iron.solid((SX - 0.3, SY - 0.3, 0), (SX + 0.3, SY + 0.3, 0.82))
# The kettle.
kx, ky = SX + 0.08, SY + 0.07
small.rod((kx, ky, 0.81), (kx, ky, 0.93), 0.09, 'metalic_64', (190, 192, 196), 12, end_radius=0.075)
small.rod((kx, ky, 0.93), (kx, ky, 0.95), 0.03, 'hm_plain', BLACK, 8)
small.rod((kx + 0.07, ky, 0.86), (kx + 0.15, ky, 0.94), 0.015, 'metalic_64', (190, 192, 196), 6)
for a_, b_ in (((kx - 0.06, ky, 0.93), (kx - 0.04, ky, 1.0)), ((kx - 0.04, ky, 1.0), (kx + 0.04, ky, 1.0)), ((kx + 0.04, ky, 1.0), (kx + 0.06, ky, 0.93))):
    small.rod(a_, b_, 0.009, 'hm_plain', BLACK, 5)
# Split wood beside the stove.
for i, (y, z) in enumerate(((1.42, 0.07), (1.56, 0.07), (1.70, 0.07), (1.49, 0.19), (1.63, 0.19), (1.56, 0.31))):
    iron.rod((0.04, y, z), (0.40 - 0.02 * (i % 3), y, z), 0.068, 'cj_wood1', (170, 130, 95) if i % 2 else (140, 104, 76), 7)
iron.solid((0.0, 1.34, 0), (0.42, 1.74, 0.38))
# A crate as the table beside the chair, with his mug and the thermos.
CX, CY = 2.15, 1.56
between(work, (CX - 0.22, CY - 0.2, 0), (CX + 0.22, CY + 0.2, 0.44), 'cj_wood1', (185, 150, 115), tile=0.5, solid=True)
mug(CX - 0.08, CY - 0.05, 0.44, (225, 220, 205))
small.rod((CX + 0.1, CY + 0.06, 0.44), (CX + 0.1, CY + 0.06, 0.70), 0.042, 'metalic_64', (60, 100, 80), 8)
small.rod((CX + 0.1, CY + 0.06, 0.70), (CX + 0.1, CY + 0.06, 0.75), 0.03, 'metalic_64', STEEL, 8)

# ---- the sink with its two taps, the towel and the soap.
between(iron, (3.02, 0.0, 1.20), (3.68, 0.022, 1.68), 'cj_wood1', (130, 95, 70), skip='y')
iron.paper('mirror', (3.35, 0.0235, 1.44), (0, 1, 0), 0.58, 0.40)
between(small, (3.56, 0.02, 1.08), (3.68, 0.11, 1.12), 'hm_plain', (222, 190, 90))
between(small, (3.54, 0.0, 1.05), (3.70, 0.12, 1.08), 'metalic_64', STEEL, skip='y')
iron.rod((2.55, 0.07, 1.34), (2.95, 0.07, 1.34), 0.012, 'metalic_64', STEEL, 6)
between(small, (2.60, 0.05, 0.86), (2.90, 0.095, 1.35), 'hm_plain', (120, 140, 150))
between(work, (2.95, 0.0, 1.76), (3.75, 0.2, 1.79), 'cj_wood1', (170, 140, 110), skip='y')
for i, x in enumerate((3.08, 3.3, 3.55)):
    tin(x, 0.1, 1.79, 0.07, 0.13, ((230, 140, 40), (200, 200, 205), (80, 120, 90))[i])

# ---- the desk: the ledger, the telephone, the radio, the lamp. The papers hang above it.
CHAIR = (5.62, 1.45)
DX0, DX1, DZ = 4.55, 6.51, 0.80
work.solid((DX0, 0.0, 0), (DX1, 0.87, 0.80))
# The radio: a wooden set with cloth and a lit dial, its front to the room.
between(small, (4.66, 0.14, DZ), (5.10, 0.36, DZ + 0.27), 'cj_wood1', (170, 110, 70))
between(small, (4.70, 0.14, DZ + 0.27), (5.06, 0.36, DZ + 0.30), 'cj_wood1', (150, 95, 60))
small.paper('grille', (4.78, 0.3615, DZ + 0.15), (0, 1, 0), 0.19, 0.2)
small.paper('dial', (4.985, 0.3615, DZ + 0.185), (0, 1, 0), 0.19, 0.075, light=1.35)
for x in (4.93, 5.04):
    small.rod((x, 0.36, DZ + 0.07), (x, 0.385, DZ + 0.07), 0.022, 'hm_plain', CREAM, 8)
# A black telephone with its cord.
between(small, (6.14, 0.30, DZ), (6.38, 0.52, DZ + 0.07), 'hm_plain', BLACK)
between(small, (6.18, 0.32, DZ + 0.07), (6.34, 0.46, DZ + 0.10), 'hm_plain', BLACK)
small.rod((6.14, 0.36, DZ + 0.135), (6.38, 0.36, DZ + 0.135), 0.018, 'hm_plain', BLACK, 6)
for x in (6.16, 6.36):
    small.rod((x, 0.36, DZ + 0.09), (x, 0.36, DZ + 0.135), 0.032, 'hm_plain', BLACK, 8)
small.face([(6.19 + 0.02, 0.475, DZ + 0.072), (6.33, 0.475, DZ + 0.072), (6.33, 0.515, DZ + 0.072), (6.21, 0.515, DZ + 0.072)], (0, 0, 1),
           'hm_plain', CREAM)
# The open ledger with a pencil, before the chair.
for x0, x1 in ((5.38, 5.60), (5.61, 5.83)):
    between(small, (x0, 0.45, DZ), (x1, 0.75, DZ + 0.022), 'hm_plain', (228, 222, 200))
    for k in range(6):
        between(small, (x0 + 0.02, 0.49 + k * 0.04, DZ + 0.022), (x1 - 0.02, 0.495 + k * 0.04, DZ + 0.023), 'hm_plain', (90, 100, 130), skip='z')
small.rod((5.9, 0.5, DZ + 0.008), (5.99, 0.66, DZ + 0.008), 0.006, 'hm_plain', (220, 170, 40), 5)
mug(5.22, 0.66, DZ, (150, 50, 40))
tin(5.25, 0.22, DZ, 0.045, 0.1, IRON)
for dx, dy, dz in ((0, 0, 0.19), (0.015, 0.01, 0.2), (-0.012, -0.008, 0.21)):
    small.rod((5.25, 0.22, DZ + 0.05), (5.25 + dx * 2, 0.22 + dy * 2, DZ + dz), 0.005, 'hm_plain', (220, 170, 40), 4)
# The chair at the desk, facing it. Only a post under the seat is solid, so that people can walk up to the chair.
cx, cy = CHAIR
for dx in (-0.21, 0.17):
    between(work, (cx + dx, cy - 0.2, 0.0), (cx + dx + 0.04, cy - 0.16, 0.43), 'cj_wood1', (150, 105, 72), skip='z')
    between(work, (cx + dx, cy + 0.18, 0.0), (cx + dx + 0.04, cy + 0.22, 0.96), 'cj_wood1', (150, 105, 72), skip='z')
between(work, (cx - 0.23, cy - 0.22, 0.43), (cx + 0.23, cy + 0.22, 0.47), 'cj_wood1', (170, 122, 84))
between(work, (cx - 0.19, cy - 0.18, 0.47), (cx + 0.19, cy + 0.16, 0.49), 'hm_plain', (96, 52, 44), skip='z')
for z0, z1 in ((0.64, 0.69), (0.82, 0.94)):
    between(work, (cx - 0.17, cy + 0.185, z0), (cx + 0.17, cy + 0.215, z1), 'cj_wood1', (170, 122, 84))
work.solid((cx - 0.08, cy - 0.08, 0.0), (cx + 0.08, cy + 0.08, 0.45))
# Papers on the wall over the desk and beside it.
small.paper('tides', (4.82, 0.004, 1.62), (0, 1, 0), 0.34, 0.5)
small.paper('licence', (5.3, 0.026, 1.93), (0, 1, 0), 0.34, 0.26)
small.paper('bridge', (5.3, 0.026, 1.52), (0, 1, 0), 0.4, 0.31)
small.paper('ships', (5.83, 0.026, 1.86), (0, 1, 0), 0.48, 0.37)
for x, z, w_, h_ in ((5.3, 1.93, 0.34, 0.26), (5.3, 1.52, 0.4, 0.31), (5.83, 1.86, 0.48, 0.37)):
    for x0, x1, z0, z1 in ((-0.02, w_ + 0.02, -0.02, 0), (-0.02, w_ + 0.02, h_, h_ + 0.02), (-0.02, 0, 0, h_), (w_, w_ + 0.02, 0, h_)):
        between(work, (x - w_ / 2 + x0, 0.0, z - h_ / 2 + z0), (x - w_ / 2 + x1, 0.035, z - h_ / 2 + z1), 'cj_wood1', (120, 85, 60), skip='y')
small.paper('note', (5.78, 0.006, 1.38), (0, 1, 0), 0.21, 0.16, turn=-6)
small.paper('calendar', (6.33, 0.004, 1.66), (0, 1, 0), 0.34, 0.51)
small.paper('labour', (7.45, 0.006, 1.86), (0, 1, 0), 0.66, 0.44)
# A life ring high on the wall by the door: one closed ring, in which neighbouring pieces share their corners.
def ring_section(i):
    a = i % 12 * math.pi / 6
    spoke = np.array((0, math.cos(a), math.sin(a)))
    centre = np.array((W - 0.07, 7.5, 2.42)) + 0.28 * spoke
    return [centre + 0.062 * (spoke * math.cos(t) + np.array((-1.0, 0, 0)) * math.sin(t)) for t in np.arange(7) % 6 * math.pi / 3], centre


for i in range(12):
    (one, c0), (two, c1) = ring_section(i), ring_section(i + 1)
    for k in range(6):
        corners = [one[k], two[k], two[k + 1], one[k + 1]]
        small.face(corners, np.mean(corners, axis=0) - (c0 + c1) / 2, 'hm_plain', (230, 228, 220) if i % 3 == 0 else (196, 66, 36))

# ---- a stripped outboard on its stand.
EX, EY = 7.1, 2.4
for x0, x1, y0, y1 in ((EX - 0.3, EX + 0.3, EY - 0.04, EY + 0.04), (EX - 0.3, EX - 0.22, EY - 0.3, EY + 0.3),
                       (EX + 0.22, EX + 0.3, EY - 0.3, EY + 0.3)):
    between(iron, (x0, y0, 0.0), (x1, y1, 0.06), 'metalic_64', (196, 150, 40))
between(iron, (EX - 0.035, EY - 0.035, 0.06), (EX + 0.035, EY + 0.035, 0.9), 'metalic_64', (196, 150, 40), skip='z')
between(iron, (EX - 0.14, EY - 0.04, 0.9), (EX + 0.14, EY + 0.04, 1.02), 'cj_wood1', TIMBER)
outboard(iron, (EX, EY, 1.02), (0, 1), (58, 78, 62), stripped=True)
iron.solid((EX - 0.3, EY - 0.45, 0), (EX + 0.3, EY + 0.4, 1.4))

# ---- under the east window: cans of fuel and a coil of line, lower than the sill.
between(work, (8.22, 1.2, 0.0), (8.68, 2.75, 0.06), 'cj_wood1', TIMBER, solid=True)
for y, c in ((1.32, (170, 40, 30)), (1.60, (170, 40, 30)), (1.88, (80, 100, 70))):
    between(iron, (8.28, y, 0.06), (8.62, y + 0.2, 0.40), 'metalic_64', c)
    between(iron, (8.34, y + 0.07, 0.40), (8.52, y + 0.13, 0.45), 'metalic_64', DARK)
iron.solid((8.25, 1.3, 0), (8.65, 2.72, 0.47))
for k in range(4):
    r, z = 0.2 - 0.008 * k, 0.085 + 0.045 * k
    for i in range(10):
        a0, a1 = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
        small.rod((8.44 + r * math.cos(a0), 2.46 + r * math.sin(a0), z), (8.44 + r * math.cos(a1), 2.46 + r * math.sin(a1), z),
                  0.022, 'hm_plain', (188, 164, 120), 5, caps=False)

# ---- propellers on their board between the window and the door.
between(work, (W - 0.035, 2.95, 1.05), (W, 4.05, 2.25), 'mp_diner_woodwall', (150, 120, 90), skip='X')
for y, z, r in ((3.26, 1.88, 0.23), (3.74, 1.72, 0.18), (3.28, 1.35, 0.17), (3.76, 1.25, 0.12)):
    iron.rod((W - 0.035, y, z), (W - 0.12, y, z), 0.014, 'metalic_64', DARK, 5)
    propeller(iron, (W - 0.1, y, z), (-1, 0, 0), r)

# ---- north of the door: oilskins on their hooks, and the boots below them.
between(work, (W - 0.04, 6.98, 1.72), (W, 8.02, 1.82), 'cj_wood1', TIMBER, skip='X')
for y, c, long in ((7.22, (214, 170, 46), 0.95), (7.72, (60, 74, 58), 0.85)):
    top = 1.76
    iron.rod((W - 0.04, y, top), (W - 0.11, y, top + 0.01), 0.012, 'metalic_64', IRON, 5)
    ring = lambda z, wy, d: [(W - 0.02, y - wy, z), (W - d, y - wy * 0.7, z), (W - d, y + wy * 0.7, z), (W - 0.02, y + wy, z)]
    levels = ((top, 0.06, 0.09), (top - 0.14, 0.21, 0.14), (top - 0.5, 0.17, 0.11), (top - long, 0.24, 0.15))
    for (z0, w0, d0), (z1, w1, d1) in zip(levels, levels[1:]):
        a_, b_ = ring(z0, w0, d0), ring(z1, w1, d1)
        for i in range(3):
            n = (-1, (i - 1) * 0.9, 0)
            small.face([a_[i], a_[i + 1], b_[i + 1], b_[i]], n, 'hm_plain', c, light=1.0 if i == 1 else 0.82)
    between(small, (W - 0.155, y - 0.012, top - long + 0.02), (W - 0.14, y + 0.012, top - 0.18), 'hm_plain', DARK, skip='X')
    for k in range(4):
        between(small, (W - 0.165, y + 0.025, top - 0.26 - k * 0.16), (W - 0.15, y + 0.055, top - 0.29 - k * 0.16), 'metalic_64', STEEL)
    small.rod((W - 0.1, y, top - 0.17), (W - 0.09, y, top + 0.07), 0.1, 'hm_plain', c, 8, end_radius=0.035)     # the hood
    for s in (-1, 1):
        small.rod((W - 0.09, y + s * 0.19, top - 0.14), (W - 0.09, y + s * 0.25, top - 0.72), 0.05, 'hm_plain', c, 6, end_radius=0.038)
for y in (7.1, 7.32, 7.62, 7.84):
    iron.rod((8.52, y, 0.06), (8.55, y, 0.42), 0.065, 'hm_plain', BLACK, 8)
    between(iron, (8.34, y - 0.065, 0.0), (8.58, y + 0.065, 0.1), 'hm_plain', BLACK)
iron.solid((8.3, 7.0, 0), (W, 7.95, 0.45))

# ---- a small shelf of paint and parts in the north-east corner, and the drums in the south-east one.
for x in (7.06, 8.14):
    for y in (7.82, D - 0.05):
        between(work, (x, y, 0), (x + 0.05, y + 0.04, 2.0), 'metalic_64', IRON, skip='z')
for z in (0.12, 0.62, 1.12, 1.62):
    between(work, (7.06, 7.80, z), (8.19, D - 0.01, z + 0.035), 'metalic_64', STEEL)
    x = 7.14
    i = int(z * 10)
    while x < 8.0:
        if (i % 4) == 0:
            between(small, (x, 7.86, z + 0.035), (x + 0.24, D - 0.06, z + 0.21), 'mp_diner_woodwall', (170, 140, 100))
            x += 0.29
        else:
            r = 0.07 if i % 2 else 0.085
            tin(x + r, 7.97, z + 0.035, r, 0.15 + 0.03 * (i % 3), ((46, 86, 122), (190, 190, 186), (150, 50, 40), (60, 100, 70))[i % 4])
            x += 2 * r + 0.05
        i += 1
work.solid((7.06, 7.8, 0), (8.19, D, 2.0))

# ---- lamps with enamel shades.
for x, y in LAMPS:
    top = H - 0.2 if min(abs(x - b) for b in (1.7, 3.95, 6.2)) < 0.1 else H
    iron.rod((x, y, LAMP_Z + 0.15), (x, y, top), 0.006, 'hm_plain', BLACK, 4, caps=False)
    small.rod((x, y, LAMP_Z + 0.17), (x, y, LAMP_Z), 0.05, 'hm_plain', (58, 92, 76), 10, caps=False, end_radius=0.2, inside=True)
    small.rod((x, y, LAMP_Z + 0.02), (x, y, LAMP_Z + 0.1), 0.038, 'hm_plain', (255, 232, 170), 8)

DRUMS = ((8.2, 0.55), (7.45, 0.45))
for x, y in DRUMS:                                       # the drums of the game are not solid by themselves
    iron.solid((x - 0.34, y - 0.34, 0), (x + 0.34, y + 0.34, 1.16))
work.make()
iron.make()
small.make(solid=False)


# ------------------------------------------------------------------------------------------------------------- furniture of the game
def stand(number, x, y, z=0.0, look=(0, -1), front=-90):
    """A model of the game with the middle of its box over (x, y), its lowest point at z, and its front towards `look`.
    front: the direction of the front in the model, in degrees: -90 is -y, 180 is -x."""
    thing = p.add(number, (0, 0, 0))
    spin = sets.turn(math.degrees(math.atan2(look[1], look[0])) - front)
    v = np.vstack([part.v for part in thing.parts]) @ spin
    low, high = v.min(0), v.max(0)
    move = np.array((x, y, z)) - ((low + high) / 2 * (1, 1, 0) + (0, 0, low[2]))
    thing.position = world(*move)
    thing.rows = spin @ F_ROWS
    return thing


stand(1705, 2.22, 0.72, look=(-1, 0))                     # the armchair before the stove
stand(2180, (DX0 + DX1) / 2, 0.44, look=(0, 1))           # the desk
stand(2196, 6.05, 0.2, DZ, look=(0, 1))                   # the lamp on the desk
stand(2000, 6.85, 0.28, look=(0, 1))                      # the filing cabinet
stand(2523, 3.35, 0.3, look=(0, 1))                       # the sink
stand(935, *DRUMS[0])
stand(2062, *DRUMS[1])
stand(1650, 8.3, 1.02, 0.0, look=(-1, 0))

# ------------------------------------------------------------------------------------------------------------- doors
doors = [p.door('barn', L(DOOR_X, HINGES[0]), 87, (-90, 90)), p.door('barn', L(DOOR_X, HINGES[1]), 267, (-90, 90))]


# ------------------------------------------------------------------------------------------------------------- the building
def box_of(x0, x1, y0, y1, z0, z1):
    return (x0, y0, z0), (x1, y1, z1)


room_box = box_of(0, W, 0, D, -0.06, H)
door_box = box_of(8.55, 9.0, OPEN[0] - 0.01, OPEN[1] + 0.01, -0.12, OPEN[2])
door_solid = box_of(8.5, 9.8, OPEN[0] - 0.02, OPEN[1] + 0.02, -0.12, OPEN[2])
window_boxes = [box_of(c - HALF, c + HALF, D - 0.1, OUT_N + 0.25, SILL, APEX) for c in NORTH_WINDOWS] + \
    [box_of(W - 0.1, OUT_E + 0.25, EAST_WINDOW - HALF, EAST_WINDOW + HALF, SILL, APEX)]
parts = []
for q in B.parts:
    for low, high in window_boxes + [door_box]:
        q = cut.part(q, low, high, rows=ROWS, origin=ORIGIN)
    parts.append(q)


def outer_spandrels(q):
    """Fill the corners of each cut above the arch with the bricks of the building, with the same texture places."""
    wall = [m for m, mat in enumerate(q.materials) if mat['texture'] == 'ws_oldwarehouse10'][0]
    room = (q.v - ORIGIN) @ ROWS.T
    add_v, add_t, add_uv, add_n, add_day, add_night = [], [], [], [], [], []
    for axis, centre in ((1, NORTH_WINDOWS[0]), (1, NORTH_WINDOWS[1]), (0, EAST_WINDOW)):
        other = 1 - axis
        # The faces of this wall of the building that are next to the window.
        faces = [i for i in range(len(q.t)) if q.mat[i] == wall and np.ptp(room[q.t[i], axis]) < 0.1
                 and abs(room[q.t[i], axis].mean() - (OUT_E if axis == 0 else OUT_N)) < 0.15
                 and np.abs(room[q.t[i], other] - centre).min() < 2.0]
        points = np.unique(np.array([k for i in faces for k in q.t[i]]))
        base = np.c_[room[points, other], room[points, 2], np.ones(len(points))]
        fit = np.linalg.lstsq(base, np.c_[room[points, axis], q.uv[points]], rcond=None)[0]
        day, night = q.day[points].mean(0), q.night[points].mean(0)
        normal = np.zeros(3)
        normal[axis] = 1
        normal = normal @ ROWS
        for corner, run in ((centre + HALF, range(0, 6)), (centre - HALF, range(6, 12))):
            for i in run:
                pts = [(corner, APEX), arc(centre, i), arc(centre, i + 1)]
                values = np.c_[np.array(pts), np.ones(3)] @ fit
                v3 = [((d, s, z) if axis == 0 else (s, d, z)) for (s, z), d in zip(pts, values[:, 0])]
                v3 = np.array(v3) @ ROWS + ORIGIN
                order = [0, 1, 2] if np.cross(v3[1] - v3[0], v3[2] - v3[0]) @ normal > 0 else [0, 2, 1]
                start = len(q.v) + len(add_v)
                add_v += list(v3[order])
                add_uv += list(values[order, 1:])
                add_n += [normal] * 3
                add_day += [day] * 3
                add_night += [night] * 3
                add_t.append((start, start + 1, start + 2))
    q.v = np.vstack([q.v, add_v])
    q.uv = np.vstack([q.uv, add_uv])
    if q.normal is not None:
        q.normal = np.vstack([q.normal, add_n])
    q.day = np.vstack([q.day, np.array(add_day, np.uint8)])
    q.night = np.vstack([q.night, np.array(add_night, np.uint8)])
    q.t = np.vstack([q.t, add_t])
    q.mat = np.concatenate([q.mat, [wall] * len(add_t)])
    return q


parts = [outer_spandrels(q) for q in parts]
solid = B.collision
for low, high in window_boxes + [door_solid, room_box]:
    solid = cut.collision(solid, low, high, rows=ROWS, origin=ORIGIN)
p.change_building(parts, solid)

for c in NORTH_WINDOWS:
    p.opening((c - HALF, D, SILL), (c + HALF, OUT_N, APEX), 1, -3, ORIGIN)
p.opening((W, EAST_WINDOW - HALF, SILL), (OUT_E, EAST_WINDOW + HALF, APEX), 0, -3, ORIGIN)
p.opening((W, OPEN[0], 0.0), (OUT_E, OPEN[1], OPEN[2]), 0, -3, ORIGIN)

# ------------------------------------------------------------------------------------------------------------- the zone
centre = world(W / 2, D / 2)
FZ = centre[2]
p.ini = '''[Indoor.BoatEnginesSF]
; a corner of a warehouse that never had an enex; the box is turned with the walls
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
Rotation=%.1f
NameText=Hollis Marine Engines
Sky=4
Windows=1
''' % (centre[0] - W / 2 - 0.2, centre[1] - D / 2 - 0.2, FZ - 1, centre[0] + W / 2 + 0.35, centre[1] + D / 2 + 0.2, FZ + H + 0.3,
       math.degrees(math.atan2(F_ROWS[0][1], F_ROWS[0][0])) % 360)

# ------------------------------------------------------------------------------------------------------------- the people
h = life.Home(p)
POINTS = {'street': (10.3, 5.45), 'door': (7.7, 5.45), 'mid': (6.3, 4.9), 'north': (5.2, 5.0), 'gap': (4.3, 4.85), 'bench': (1.45, 4.6),
          'tank': (2.9, 4.9), 'back': (1.4, 5.1), 'far': (1.4, 7.0), 'rack': (5.8, 6.6), 'east': (6.4, 2.6), 'desk': (6.45, 1.55),
          'south': (3.35, 2.4), 'stove': (1.38, 1.9), 'hearth': (1.38, 1.15)}
for name, (x, y) in POINTS.items():
    h.point(name, *L(x, y))
h.link('street', 'door', 'mid', 'north', 'gap', 'tank', 'bench', 'back', 'far')
h.link('north', 'rack')
h.link('mid', 'east', 'desk')
h.link('east', 'south', 'stove', 'bench')
h.link('stove', 'hearth')


def spot(name, point, at, look, action, up=0.0):
    x, y, z = L(*at)
    h.spot(name, point, (x, y), tuple((np.array((*look, 0.0)) @ ROWS)[:2]), action, z, up)


SPOTS = {  # name: (point, where, the way the person looks, action, raise)
    'armchair': ('hearth', (2.14, 0.72), (-1, 0), 'sit', 0.08),
    'bench': ('bench', (1.12, 3.9), (-1, 0), 'stand', 0.0),
    'vice': ('back', (1.12, 5.72), (-1, 0), 'look', 0.0),
    'diesel': ('south', (4.3, 2.65), (0, 1), 'look', 0.0),
    'tank': ('tank', (3.0, 5.2), (0, 1), 'stand', 0.0),
    'ledger': ('desk', CHAIR, (0, -1), 'at_table', 0.08),
    'sink': ('south', (3.35, 0.92), (0, -1), 'wash', 0.0),
    'washer': ('far', (0.85, 7.12), (0, 1), 'wash', 0.0),
    'window': ('rack', (5.95, 7.25), (0, 1), 'stand', 0.0),
}
for name, (point, at, look, action, up) in SPOTS.items():
    spot(name, point, at, look, action, up)
h.away(*L(10.4, -8.0, -0.02))
h.away(*L(10.6, -14.0, -0.02))
# Hollis: the fire first, cold hands at the sink, then the bench, the tank and the books.
h.person(15, 'man', {6: 'armchair', 8: 'bench', 10: 'diesel', 12: 'armchair', 13: 'tank', 15: 'ledger', 17: 'sink', 18: 'armchair', 20: 'out'})
# The young mechanic who helps.
h.person(50, 'man', {8: 'diesel', 10: 'vice', 12: 'out', 13: 'window', 14: 'washer', 16: 'vice', 17: 'out'})

RADIO = (4.88, 0.37, DZ + 0.15)
music.add(p, 'radio', L(*RADIO), 'WCTR', hours=(6, 18), volume=0.35, reach=11)

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = world(10.6, 5.45, 0.3)
p.goals = {name: world(x, y, 0.1) for name, x, y in (
    ('inside the door', 7.7, 5.45), ('at the bench', 1.25, 4.0), ('at the drill', 1.2, 6.9), ('at the wash tank', 0.9, 7.0),
    ('at the tank', 2.9, 5.15), ('at the outboards', 4.35, 6.6), ('at the north window', 6.3, 7.3), ('at the diesel', 4.3, 2.7),
    ('at the desk', 6.4, 1.4), ('at the sink', 3.35, 1.0), ('by the stove', 1.5, 1.9), ('at the east window', 7.6, 2.0))}
EYES = [world(x, y, z) for x, y, z in ((7.6, 5.45, 1.65), (7.9, 2.0, 1.65), (6.04, 7.2, 1.65), (2.6, 7.4, 1.65), (5.5, 5.0, 1.65),
                                       (1.5, 4.5, 1.65), (3.0, 2.4, 1.65), (6.6, 1.8, 1.65), (1.6, 2.0, 1.65), (3.0, 4.6, 2.4))]

p.explain('window: ws_oldwarehouse', 'the painted windows of the other parts of the warehouse, behind our solid walls, and the frames around ours')

# ------------------------------------------------------------------------------------------------------------- pictures
VIEWS = {  # name: (eye, target) in the room frame
    'yard': ((17.0, 11.5, 2.2), (8.0, 4.5, 1.5)),
    'door': ((12.4, 5.45, 1.7), (6.0, 5.0, 1.1)),
    'north_out': ((3.0, 15.0, 2.0), (4.5, 8.2, 1.3)),
    'corner_out': ((15.0, 14.0, 3.0), (6.0, 5.0, 1.0)),
    'in': ((8.35, 5.6, 1.75), (1.5, 3.2, 0.8)),
    'bench': ((4.2, 2.2, 1.7), (0.0, 4.5, 1.1)),
    'north': ((4.6, 2.0, 1.9), (3.4, 8.2, 1.0)),
    'corner_nw': ((3.6, 5.0, 1.8), (0.0, 7.9, 0.8)),
    'tank': ((5.3, 7.3, 1.7), (2.4, 5.8, 0.7)),
    'diesel': ((6.3, 5.3, 1.7), (4.0, 3.3, 0.7)),
    'stove': ((3.9, 3.0, 1.7), (0.9, 0.4, 0.8)),
    'sink': ((3.0, 2.6, 1.6), (3.4, 0.0, 1.1)),
    'desk': ((4.4, 2.7, 1.7), (6.0, 0.0, 1.1)),
    'southeast': ((5.6, 3.6, 1.8), (8.6, 0.4, 0.7)),
    'door_wall': ((4.0, 4.0, 1.7), (8.7, 4.6, 1.3)),
    'coats': ((6.0, 6.0, 1.6), (8.7, 7.7, 1.0)),
    'from_nw': ((0.5, 7.0, 3.0), (6.0, 2.0, 0.4)),
    'from_ne': ((8.3, 7.6, 2.9), (2.5, 2.0, 0.4)),
}


def picture(name, size=(1600, 1000), fov=78, things=None):
    eye, target = VIEWS[name]
    return scene.picture(things or p.things(), world(*eye), world(*target), size, fov)


def views(only=None):
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
    full = os.path.join(folder, 'tmp')
    os.makedirs(full, exist_ok=True)
    things = p.things()
    images = {}
    for name in only or VIEWS:
        images[name] = picture(name, things=things)
        images[name].save(os.path.join(full, name + '.png'))
    top = world(W / 2, D / 2 - 0.01, 16)
    plan = scene.picture(things, top, world(W / 2, D / 2, 0), (1400, 1400), 42, cut=FZ + 2.3)
    plan.save(os.path.join(folder, 'plan.png'))
    for file, names, columns in (('progress.png', ('door', 'in', 'north', 'desk'), 2), ('views.png', tuple(VIEWS), 3)):
        if set(names) <= set(images):
            out = Image.new('RGB', (800 * columns, 450 * ((len(names) + columns - 1) // columns)))
            for i, n in enumerate(names):
                out.paste(images[n].resize((800, 500), Image.LANCZOS).crop((0, 25, 800, 475)), (800 * (i % columns), 450 * (i // columns)))
            out.save(os.path.join(folder, file))


if __name__ == '__main__':
    for t in p.things():
        for part in t.parts:
            for m in part.materials:
                if m['texture']:
                    txd.image(t.archive, m['texture'])
    p.save()
    if 'pictures' in sys.argv[1:]:
        views(sys.argv[2:] or None)
    else:
        problems = sets.clashes(p) + p.check(EYES) + h.check()
        print('\n'.join(problems) or 'every check passed')
        p.save()
        views(('door', 'in', 'north', 'desk'))
        for name, s in h.spots.items():
            print('spot %-9s %-8s at %s heading %d' % (name, s['action'], np.round(s['at'], 2).tolist(), s['heading']))
        print('radio at world %s' % np.round(world(*RADIO), 2).tolist())
