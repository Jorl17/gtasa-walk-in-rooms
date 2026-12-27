"""The Las Brujas museum: the plank house with the porch beside the water tower, west of Las Payasadas (model des_westrn11_04),
as a one-room museum of the ghost town. The last person of Las Brujas keeps it: what was left of the town, a model of the main
street, the ore and the pay safe. He opens every day, whether somebody comes or not.

All positions are in the frame of the building. The porch and the door are at -x."""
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
import life
import pictures
import scene
import txd
from place import Place

p = Place('BrujasMuseumDesert', 'des_westrn11_04', (-675.3, 2703.8), 19340)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', p.name)
UP = np.array((0.0, 0.0, 1.0))

FLOOR = -1.62  # 0.23 above the porch; the sand rises to -1.61 in the far corner, under the ore cart
XF, XB, YS, YN = -2.08, 4.95, -1.93, 1.83  # inner faces: front, back, south and north wall
RIDGE = -0.05
DOOR = (0.49, 1.38)  # along y
DOOR_TOP = FLOOR + 2.07


def ceiling(y):
    """The ceiling follows the roof."""
    return 2.12 - 0.65 * abs(y - RIDGE)


# The windows where the building has painted ones: the axis through the wall, the outer face, the glass and the inner face,
# (from, to) along the wall, the heights and the texture of the building.
WINDOWS = (
    ('front', 0, -2.2, -2.11, XF, (-1.06, -0.32), (-0.98, 0.35), 'des_whitewin1'),
    ('south', 1, -2.05, -1.96, YS, (1.29, 2.16), (-1.25, 0.30), 'des_ntwnwin2'),
    ('north', 1, 1.95, 1.87, YN, (3.47, 4.21), (-0.98, 0.35), 'des_ntwnwin6'),
    ('back', 0, 5.07, 4.98, XB, (-0.58, 0.16), (-0.98, 0.35), 'des_ntwnwin6'),
)


# ------------------------------------------------------------------------------------------------------------------ textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paint(colour, size=(128, 128), grain=7, draw=None, seed=1):
    image = Image.new('RGB', size, colour)
    if draw:
        draw(ImageDraw.Draw(image))
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image) + noise, 0, 255).astype(np.uint8))


INK, PAPER, RED = (38, 30, 24), (228, 218, 190), (140, 40, 28)


def card(size, rows, colour=PAPER, seed=2, border=None):
    """A printed or painted card. rows: (text, size, colour, font), centred and spread over the height."""
    image = paint(colour, size, 5, seed=seed)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((6, 6, size[0] - 7, size[1] - 7), outline=border, width=5)
    faces = []
    for text, s, _, n in rows:  # smaller when a line is too wide for the card
        while ImageDraw.Draw(image).textlength(text, font=font(s, n)) > 0.9 * size[0]:
            s -= 1
        faces.append(font(s, n))
    heights = [f.getbbox('Ag')[3] for f in faces]
    gap = (size[1] - sum(heights)) / (len(rows) + 1)
    assert gap >= 0, 'too many lines: %s' % (rows,)
    y = gap
    for (text, _, ink, _), f, h in zip(rows, faces, heights):
        width = d.textlength(text, font=f)
        d.text(((size[0] - width) / 2, y), text, font=f, fill=ink)
        y += h + gap
    return image


def photo(name, eye, target, size=(480, 420), radius=200, old=True):
    path = os.path.join(OUT, 'photos', name + '.png')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pictures.photo(eye, target, size, radius=radius, fov=55, old=old).save(path)
    return Image.open(path).convert('RGB')


def mounted(picture, caption):
    """A photo on a card with its name under it."""
    w, h = picture.size
    image = paint((222, 212, 184), (w + 32, h + 92), 4)
    image.paste(picture, (16, 16))
    d = ImageDraw.Draw(image)
    f = font(44, 'georgiai')
    assert d.textlength(caption, font=f) <= 0.95 * w, caption
    d.text(((w + 32 - d.textlength(caption, font=f)) / 2, h + 30), caption, font=f, fill=INK)
    return image


for archive, names in (('des_nstuff', ('des_woodslats1', 'des_woodslats2', 'des_greyslats', 'des_ghotwood1', 'des_dustconc')),
                       ('kmb_rckx', ('larock256',)), ('svcunthoose', ('cj_chromepipe', 'cj_sheetmetal2', 'alumox64'))):
    for n in archive and names:
        p.texture(n, like=(archive, n))

for name, colour, grain in (('bm_iron', (36, 34, 32), 5), ('bm_rust', (112, 66, 38), 18), ('bm_felt', (112, 34, 30), 9),
                            ('bm_brass', (170, 138, 66), 9), ('bm_hat', (174, 132, 52), 8), ('bm_green', (44, 92, 70), 6),
                            ('bm_bottle', (62, 100, 80), 12), ('bm_amber', (128, 78, 30), 12), ('bm_rope', (170, 146, 100), 24),
                            ('bm_white', (226, 224, 216), 5), ('bm_silver', (176, 180, 186), 22)):
    p.texture(name, paint(colour, grain=grain), plain=True)

p.texture('bm_sign', card((1024, 256), [('LAS BRUJAS', 118, (232, 216, 170), 'georgiab'), ('M U S E U M', 72, (232, 216, 170), 'georgiab')],
                          (66, 44, 30), 3, (232, 216, 170)))
p.texture('bm_open', card((256, 256), [('OPEN', 58, RED, 'impact'), ('every day', 28, INK, 'georgiab'), ('9 to 5', 36, INK, 'georgiab'),
                                       ('50 cents', 28, INK, 'georgia')], seed=4, border=INK))
p.texture('bm_fee', card((256, 128), [('ADMISSION 50c', 27, INK, 'arialbd'), ('or what you like', 22, INK, 'ariali')], seed=5))
# Why this place is open, in the hand of the keeper.
note = paint((236, 230, 204), (512, 512), 4, seed=6)
d = ImageDraw.Draw(note)
for i, text in enumerate(('When the last mine', 'shut, they all left.', 'I had a key to every', 'door, so I took what',
                          'they forgot.', '', 'Somebody has to', 'say it was here.')):
    f = font(40, 'segoepr')
    assert d.textlength(text, font=f) <= 460, text
    d.text((30, 22 + 58 * i), text, font=f, fill=(30, 34, 80))
p.texture('bm_note', note)
p.texture('bm_pay', card((512, 256), [('BRUJAS SILVER CO.', 38, (228, 210, 160), 'georgiab'), ('PAY OFFICE', 56, (228, 210, 160), 'georgiab')],
                         (52, 40, 32), 7, (228, 210, 160)))
p.texture('bm_years', card((512, 256), [('SILVER FROM THE SHAFT', 31, INK, 'georgiab'), ('1871  -  1911', 66, RED, 'georgiab')],
                           seed=8, border=INK))
p.texture('bm_town', card((512, 128), [('LAS BRUJAS IN 1890', 42, INK, 'georgiab'), ('312 people and one well', 28, INK, 'georgiai')], seed=9))
p.texture('bm_lead', card((256, 128), [('THE LAST SILVER', 24, INK, 'arialbd'), ('out of Las Brujas, 1911.', 20, INK, 'arial'),
                                       ('(The assay says lead.)', 20, INK, 'ariali')], seed=10))
p.texture('bm_ore', card((256, 128), [('SILVER ORE', 30, INK, 'arialbd'), ('No. 2 shaft, 140 feet', 20, INK, 'arial')], seed=11))
p.texture('bm_bottles', card((256, 128), [('BOTTLES', 30, INK, 'arialbd'), ('found behind the saloon', 20, INK, 'arial')], seed=12))
p.texture('bm_key', card((256, 128), [('TELEGRAPH KEY', 28, INK, 'arialbd'), ('The last message out', 20, INK, 'arial'),
                                      ('was never answered.', 20, INK, 'arial')], seed=13))
p.texture('bm_tools', card((512, 128), [("THE MINER'S KIT", 36, INK, 'georgiab'), ('his own, not the company\'s', 24, INK, 'georgiai')], seed=14))

def planks(colour, seed):
    def draw(d):
        rng = np.random.default_rng(seed)
        for y in range(0, 256, 4):
            k = int(rng.integers(-16, 17))
            d.line((0, y, 255, y + int(rng.integers(-3, 4))), fill=tuple(c + k for c in colour), width=3)
    return paint(colour, (256, 256), 4, draw, seed)


p.texture('bm_wood', planks((106, 74, 48), 21), plain=True)
p.texture('bm_handle', planks((186, 148, 98), 22), plain=True)
for name, colour in (('bm_tin', (150, 136, 122)), ('bm_redtin', (128, 76, 52)), ('bm_slate', (66, 58, 54))):
    p.texture(name, paint(colour, (64, 64), 8, lambda d: [d.line((x, 0, x, 63), fill=tuple(c - 30 for c in colour), width=2)
                                                          for x in range(3, 64, 8)], 24), plain=True)
p.texture('bm_plate', card((256, 64), [('BRUJAS SILVER CO.', 24, INK, 'georgiab')], (176, 146, 80), 23, INK))

# the guest book, open, with a few names
book = paint((230, 224, 204), (256, 128), 4, seed=15)
d = ImageDraw.Draw(book)
d.line((128, 0, 128, 127), fill=(120, 100, 80), width=4)
for side in (10, 138):
    for i, y in enumerate(range(16, 116, 16)):
        d.line((side, y + 10, side + 108, y + 10), fill=(170, 160, 140))
        if side == 10 or i < 3:
            x = side + 4
            rng = np.random.default_rng(side + i)
            while x < side + 70 + 30 * rng.random():
                d.line((x, y + 6, x + 5, y + 2, x + 8, y + 8), fill=(40, 44, 90), width=1)
                x += 9
p.texture('bm_book', book)

p.texture('bm_street', mounted(photo('mainstreet', (-350, 2190, 52), (-375, 2232, 45)), 'Main Street'))
p.texture('bm_pump', mounted(photo('windmill', (-440, 2172, 62), (-466, 2190, 54)), 'The town pump'))
p.texture('bm_mine', mounted(photo('shaft', (-640, 2295, 148), (-663, 2310, 142)), 'The upper shaft'))
# a map of the county with the two places marked
low, high = (-1000, 1900), (-100, 2900)
state = pictures.state_map(low, high, (512, 512)).convert('RGB')
d = ImageDraw.Draw(state)
for (x, y), text in (((-375, 2228), 'LAS BRUJAS'), ((-675, 2704), 'YOU ARE HERE')):
    u, v = (x - low[0]) / (high[0] - low[0]) * 512, (high[1] - y) / (high[1] - low[1]) * 512
    d.ellipse((u - 12, v - 12, u + 12, v + 12), fill=RED, outline=(240, 230, 200), width=4)
    f = font(46)
    w = d.textlength(text, font=f)
    left = min(max(u - w / 2, 10), 502 - w)
    d.rectangle((left - 6, v + 18, left + w + 6, v + 74), fill=PAPER)
    d.text((left, v + 20), text, font=f, fill=INK)
p.texture('bm_map', state)

# calendar of the gas station down the road
cal = paint((232, 228, 214), (256, 512), 4, seed=16)
cal.paste(photo('calendar', (-690, 2790, 62), (-735, 2750, 50), (232, 180), old=False), (12, 12))
d = ImageDraw.Draw(cal)
d.text((28, 204), 'DECEMBER 1992', font=font(24), fill=RED)
for i in range(31):
    d.text((18 + 32 * ((i + 2) % 7), 260 + 38 * ((i + 2) // 7)), str(i + 1), font=font(18, 'arial'), fill=INK)
p.texture('bm_cal', cal)

# The window textures of the building with clear glass in them. The frames stay as they are.
PANES = {'des_whitewin1': [(x0, y0, x1, y1) for x0, x1 in ((90, 253), (265, 431)) for y0, y1 in ((57, 151), (160, 249), (265, 352), (361, 451))],
         'des_ntwnwin2': [(x0, y0, x1, y1) for x0, x1 in ((68, 153), (165, 250), (262, 346), (359, 444))
                          for y0, y1 in ((38, 133), (146, 239), (277, 372), (385, 479))],
         'des_ntwnwin6': [(x0, y0, x1, y1) for x0, x1 in ((96, 257), (274, 438)) for y0, y1 in ((152, 296), (313, 456))]
                         + [(104, 43, 263, 112), (279, 43, 440, 112)]}
for name, boxes in PANES.items():
    image = np.array(txd.image(building.archive, name, 512))
    image[..., 3] = 255
    # The painted glass left bright crumbs on the edges of the bars. Paint them in the grey of the bars.
    edge = np.zeros(image.shape[:2], bool)
    for x0, y0, x1, y1 in boxes:
        edge[max(y0 - 6, 0):y1 + 6, max(x0 - 6, 0):x1 + 6] = True
    bar = np.median(image[edge], axis=0)
    image[edge & (image[..., :3].mean(axis=2) > bar[:3].mean() + 10)] = bar
    for x0, y0, x1, y1 in boxes:
        image[y0:y1, x0:x1] = (175, 200, 205, 40)
    p.texture('bm_' + name.replace('des_', ''), Image.fromarray(image, 'RGBA'), plain=True)


# ------------------------------------------------------------------------------------------------------------------ faces
class Mesh:
    """Faces with textures, in the frame of the building, with collision when asked."""

    def __init__(self):
        self.v, self.t, self.uv, self.normal, self.day, self.night, self.mat, self.textures, self.solid = [], [], [], [], [], [], [], [], []
        self.boxes = []

    def quad(self, corners, texture, uv, normal, solid=False, shade=1.0):
        """corners go around the face. It looks along `normal`."""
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
            k = shade * (0.84 + 0.16 * min(1.0, max(0.0, (q[2] - FLOOR) / 0.6)))
            self.v.append(q)
            self.uv.append(t)
            self.normal.append(normal)
            self.day.append([min(255, x * k) for x in (108, 98, 82)] + [255])
            self.night.append([min(255, x * k) for x in (66, 54, 38)] + [255])
        for i in range(1, len(c) - 1):
            self.t.append((base, base + i, base + i + 1))
            self.mat.append(self.textures.index(texture))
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

    def turned(self, centre, rings, texture, sides=10, shade=1.2, along=2):
        """A round thing around an axis. rings: (radius, position on the axis) from one end to the other."""
        x, y, z = centre

        def point(r, h, i):
            a = 2 * math.pi * i / sides
            u, v = r * math.cos(a), r * math.sin(a)
            return np.array({2: (x + u, y + v, z + h), 0: (x + h, y + u, z + v), 1: (x + u, y + h, z + v)}[along])

        for (r0, h0), (r1, h1) in zip(rings, rings[1:]):
            for i in range(sides):
                c = [point(r0, h0, i), point(r0, h0, i + 1), point(r1, h1, i + 1), point(r1, h1, i)]
                middle = sum(c) / 4
                axis_point = np.array((x, y, z), float)
                axis_point[along] = middle[along]
                n = middle - axis_point
                n /= np.linalg.norm(n) + 1e-9
                self.quad(c, texture, [(i / sides * 2, 0), ((i + 1) / sides * 2, 0), ((i + 1) / sides * 2, 1), (i / sides * 2, 1)], n, False, shade)
        for (r, h), sign in ((rings[0], -1), (rings[-1], 1)):
            n = np.zeros(3)
            n[along] = sign
            c = [point(r, h, i) for i in range(sides)]
            self.quad(c, texture, [(0.5 + 0.5 * math.cos(2 * math.pi * i / sides), 0.5 + 0.5 * math.sin(2 * math.pi * i / sides))
                                   for i in range(sides)], n, False, shade)

    def panel(self, centre, normal, width, height, texture, shade=1.25):
        """A picture on a wall: all of the texture on one rectangle."""
        n = np.asarray(normal, float)
        along = np.cross(UP, n)
        c = [np.asarray(centre) + along * width / 2 * i + UP * height / 2 * j for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        self.quad(c, texture, [(0, 0), (1, 0), (1, 1), (0, 1)], n, False, shade)

    def framed(self, centre, normal, width, height, texture, frame='bm_wood'):
        """A picture with a wooden frame. centre: on the face of the wall."""
        n = np.asarray(normal, float)
        along = np.abs(np.cross(UP, n))
        c = np.asarray(centre, float)
        half = along * (width / 2 + 0.035) + UP * (height / 2 + 0.035)
        a, b = c - half, c + half + n * 0.022
        self.box(np.minimum(a, b), np.maximum(a, b), frame, shade=0.8)
        self.panel(c + n * 0.026, n, width, height, texture)

    def bar(self, a, b, width, thick, texture, shade=1.0):
        """A square stick from a to b."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        way = (b - a) / np.linalg.norm(b - a)
        side = np.cross(way, UP if abs(way[2]) < 0.9 else np.array((1.0, 0, 0)))
        side /= np.linalg.norm(side)
        up = np.cross(side, way)
        ring = [side * width / 2 * i + up * thick / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4):
            r, s = ring[k], ring[(k + 1) % 4]
            n = (r + s) / np.linalg.norm(r + s)
            length = np.linalg.norm(b - a)
            self.quad([a + r, a + s, b + s, b + r], texture, [(0, 0), (0.12, 0), (0.12, length), (0, length)], n, False, shade)
        for end, n in ((a, -way), (b, way)):
            self.quad([end + r for r in ring], texture, [(0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)], n, False, shade)

    def part(self):
        materials = [dff.material(t) for t in self.textures]
        return dff.Part(np.array(self.v), self.t, self.mat, materials, self.uv, np.array(self.normal), np.array(self.day, np.uint8),
                        np.array(self.night, np.uint8), 'brujas')

    def collision(self):
        c = col.Collision('new', 0)
        for q in self.solid:
            c.add_faces(q, [(0, i, i + 1) for i in range(1, len(q) - 1)], 0)
        c.boxes = [(*low, *high, 0, 0, 0, 0) for low, high in self.boxes]
        return c


# ------------------------------------------------------------------------------------------------------- walls, floor, ceiling
shell = Mesh()
EAST, WEST, NORTH, SOUTH = (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)
WAINSCOT = FLOOR + 0.9
# (up to height, texture, repeats per metre along, per metre up)
LAYERS = ((FLOOR + 0.9, 'des_woodslats1', 0.45, 0.45), (99.0, 'des_greyslats', 0.55, 0.55))


def wall(axis, at, start, end, normal, holes):
    """A wall face. axis: the axis that the wall runs along. at: its position on the other axis. holes: (from, to, low, high)."""
    top = lambda s: ceiling(s if axis == 1 else at)
    stops = {start, end} | {x for h in holes for x in h[:2] if start < x < end}
    if axis == 1 and start < RIDGE < end:
        stops.add(RIDGE)
    stops = sorted(stops)
    point = (lambda s, z: (s, at, z)) if axis == 0 else (lambda s, z: (at, s, z))
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        low = FLOOR
        for high, texture, rate_u, rate_v in LAYERS:
            last = high > 50
            spans = [(low, None if last else high)]
            if hole:
                spans = [(low, min(high, hole[2])), (max(low, hole[3]), None if last else high)]
            for z0, z1 in spans:
                a, b = (top(s), top(e)) if z1 is None else (z1, z1)
                if max(a, b) - z0 < 0.005:
                    continue
                c = [point(s, z0), point(e, z0), point(e, b), point(s, a)]
                uv = [(q[axis] * rate_u, -q[2] * rate_v) for q in c]
                shell.quad(c, texture, uv, normal, True)
            low = high


door_hole = (*DOOR, FLOOR - 1, DOOR_TOP)
hole_of = {w[0]: (*w[5], *w[6]) for w in WINDOWS}
wall(1, XF, YS, YN, EAST, [door_hole, hole_of['front']])
wall(1, XB, YS, YN, WEST, [hole_of['back']])
wall(0, YS, XF, XB, NORTH, [hole_of['south']])
wall(0, YN, XF, XB, SOUTH, [hole_of['north']])
# the floor: planks
for x in np.arange(XF, XB - 1e-6, 1.2):
    for y in np.arange(YS, YN - 1e-6, 1.25):
        c = [(x, y, FLOOR), (min(x + 1.2, XB), y, FLOOR), (min(x + 1.2, XB), min(y + 1.25, YN), FLOOR), (x, min(y + 1.25, YN), FLOOR)]
        shell.quad(c, 'des_woodslats2', [(q[1] * 0.55, q[0] * 0.55) for q in c], (0, 0, 1), True)
# the ceiling: the boards of the roof
for y0, y1 in ((YS, RIDGE), (RIDGE, YN)):
    for x in np.arange(XF, XB - 1e-6, 1.2):
        x1 = min(x + 1.2, XB)
        c = [(x, y0, ceiling(y0)), (x1, y0, ceiling(y0)), (x1, y1, ceiling(y1)), (x, y1, ceiling(y1))]
        n = np.cross(np.subtract(c[1], c[0]), np.subtract(c[3], c[0]))
        n = -n / np.linalg.norm(n) * (1 if n[2] > 0 else -1)
        shell.quad(c, 'des_ghotwood1', [(q[0] * 0.5, q[1] * 0.5) for q in c], n, True, 0.95)
# rafters, the ridge beam and two tie beams
TIE = 0.92
for x in (-0.9, 0.55, 2.0, 3.45, 4.7):
    for y0 in (YS, YN):
        shell.bar((x, y0 + (0.03 if y0 < 0 else -0.03), ceiling(y0) - 0.04), (x, RIDGE, ceiling(RIDGE) - 0.05), 0.09, 0.08, 'bm_wood', 0.9)
shell.box((XF, RIDGE - 0.07, ceiling(RIDGE) - 0.15), (XB, RIDGE + 0.07, ceiling(RIDGE) - 0.04), 'bm_wood', faces='yYz', shade=0.9)
for x in (0.55, 3.45):
    reach = (2.12 - (TIE + 0.06)) / 0.65
    shell.box((x - 0.06, RIDGE - reach, TIE - 0.06), (x + 0.06, RIDGE + reach, TIE + 0.06), 'bm_wood', shade=1.0)
    shell.box((x - 0.04, RIDGE - 0.04, TIE + 0.06), (x + 0.04, RIDGE + 0.04, ceiling(RIDGE) - 0.1), 'bm_wood', faces='xXyY')
# the rail on the wainscot and the skirting, only where no door or window is
for axis, at, n, gaps in ((1, XF, 1, [DOOR, (-1.06, -0.32)]), (1, XB, -1, [(-0.58, 0.16)]), (0, YS, 1, [(1.29, 2.16)]), (0, YN, -1, [(3.47, 4.21)])):
    start, end = (XF, XB) if axis == 0 else (YS, YN)
    for z0, z1, skip in ((WAINSCOT - 0.02, WAINSCOT + 0.04, gaps), (FLOOR, FLOOR + 0.09, gaps if axis == 1 and at == XF else [])):
        s = start
        for a, b in sorted(skip) + [(end, end)]:
            if a - s > 0.02:
                low, high = sorted((at, at + n * 0.02))
                box = ((s, low, z0), (a, high, z1)) if axis == 0 else ((low, s, z0), (high, a, z1))
                shell.box(*box, 'bm_wood', shade=1.15)
            s = b
# the doorway: its sides, its head, the frame on the room side and the threshold
for y, n in ((DOOR[0], 1), (DOOR[1], -1)):
    shell.quad([(-2.2, y, FLOOR), (XF, y, FLOOR), (XF, y, DOOR_TOP), (-2.2, y, DOOR_TOP)], 'bm_wood', [(0, 1), (0.2, 1), (0.2, 0), (0, 0)], (0, n, 0), True)
shell.quad([(-2.2, DOOR[0], DOOR_TOP), (XF, DOOR[0], DOOR_TOP), (XF, DOOR[1], DOOR_TOP), (-2.2, DOOR[1], DOOR_TOP)], 'bm_wood',
           [(0, 0), (0.2, 0), (0.2, 1), (0, 1)], (0, 0, -1), True)
for y0, y1, z0, z1 in ((DOOR[0] - 0.07, DOOR[0], FLOOR, DOOR_TOP + 0.07), (DOOR[1], DOOR[1] + 0.07, FLOOR, DOOR_TOP + 0.07),
                       (DOOR[0], DOOR[1], DOOR_TOP, DOOR_TOP + 0.07)):
    shell.box((XF, y0, z0), (XF + 0.018, y1, z1), 'bm_wood', shade=1.2)
shell.box((-2.215, DOOR[0], -1.87), (XF + 0.01, DOOR[1], FLOOR), 'bm_wood', solid=True, faces='xXZ', shade=1.1)
# The painted door and its frame are wider than ours. White boards close the difference, flush with the outer wall.
for y0, y1, z0, z1 in ((0.40, DOOR[0], -1.86, DOOR_TOP), (DOOR[1], 1.47, -1.86, DOOR_TOP)):
    shell.box((-2.205, y0, z0), (-2.13, y1, z1), 'bm_white', faces='xyY', shade=1.1)

# ---- windows
panes = Mesh()


def pane(a, b, z0, z1, texture, normal):
    """The glass with its painted frame, from a to b (x, y). It is seen from both sides, with the same picture on the same spot."""
    a, b = np.array((*a, 0.0)), np.array((*b, 0.0))
    panes.quad([a + UP * z0, b + UP * z0, b + UP * z1, a + UP * z1], texture, [(0, 1), (1, 1), (1, 0), (0, 0)], normal, True, 1.6)
    panes.solid.append(panes.solid[-1][::-1])
    first = len(panes.v) - 4
    for values in (panes.v, panes.uv, panes.day, panes.night):
        values.extend(values[first:first + 4])
    panes.normal.extend(-q for q in panes.normal[first:first + 4])
    panes.t += [tuple(i + 4 for i in q[::-1]) for q in panes.t[-2:]]
    panes.mat += panes.mat[-2:]


for name, axis, outer, glass, inner, (s, e), (z0, z1), texture in WINDOWS:
    swap = (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))
    facing = 1 if outer > inner else -1
    pane(swap((glass, s, 0))[:2], swap((glass, e, 0))[:2], z0, z1, 'bm_' + texture.replace('des_', ''), swap((facing, 0, 0)))
    frame = 'bm_white' if name == 'front' else 'des_woodslats2'
    for near, far, texture_ in ((inner, glass, 'bm_wood'), (glass, outer, frame)):
        for value, side in ((s, 1), (e, -1)):
            shell.quad([swap(q) for q in ((near, value, z0), (far, value, z0), (far, value, z1), (near, value, z1))],
                       texture_, [(0, 1), (0.2, 1), (0.2, 0), (0, 0)], swap((0, side, 0)), True, 1.3)
        for z, side in ((z0, 1), (z1, -1)):
            shell.quad([swap(q) for q in ((near, s, z), (far, s, z), (far, e, z), (near, e, z))], texture_,
                       [(0, 0), (0.2, 0), (0.2, 1), (0, 1)], (0, 0, side), True, 1.2)
    for u0, u1, v0, v1 in ((s - 0.05, s, z0 - 0.05, z1 + 0.05), (e, e + 0.05, z0 - 0.05, z1 + 0.05), (s, e, z1, z1 + 0.05), (s, e, z0 - 0.05, z0)):
        low, high = swap((inner, u0, v0)), swap((inner - facing * 0.02, u1, v1))
        shell.box(np.minimum(low, high), np.maximum(low, high), 'bm_wood', shade=1.3)

# ------------------------------------------------------------------------------------------------------------------ furniture
things = Mesh()
glass = Mesh()
Z = FLOOR


def legs(x0, y0, x1, y1, height, size=0.06, texture='bm_wood', z=Z):
    for x in (x0, x1 - size):
        for y in (y0, y1 - size):
            things.box((x, y, z), (x + size, y + size, z + height), texture, faces='xXyY')


def upright_card(x, y, z, facing, width, height, texture):
    """A card that stands on a table."""
    n = np.array((*facing, 0.0))
    along = np.abs(np.cross(UP, n))
    a = np.array((x, y, z)) - along * width / 2 - n * 0.008
    b = np.array((x, y, z)) + along * width / 2 + n * 0.0 + UP * height
    things.box(np.minimum(a, b), np.maximum(a, b), 'bm_white', faces='xXyYZ', shade=0.9)
    things.panel((x + n[0] * 0.004, y + n[1] * 0.004, z + height / 2), n, width, height, texture)


def lantern(x, y, z):
    things.turned((x, y, z), ((0.07, 0), (0.07, 0.03)), 'bm_rust', 8)
    things.turned((x, y, z + 0.03), ((0.035, 0), (0.055, 0.05), (0.035, 0.14)), 'bm_brass', 8, 1.7)
    things.turned((x, y, z + 0.17), ((0.05, 0), (0.02, 0.05)), 'bm_rust', 8)
    for dx in (-0.06, 0.055):
        things.box((x + dx, y - 0.004, z + 0.03), (x + dx + 0.005, y + 0.004, z + 0.25), 'bm_iron')
    things.box((x - 0.06, y - 0.004, z + 0.25), (x + 0.06, y + 0.004, z + 0.258), 'bm_iron')


def rock(mesh, x, y, z, size, seed, texture='larock256'):
    """A lump of ore that lies on z."""
    rng = np.random.default_rng(seed)
    rings = []
    for k, (r, h) in enumerate(((0.75, 0.0), (1.0, 0.35), (0.6, 0.75))):
        ring = []
        for i in range(6):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / 6
            f = r * size / 2 * (0.75 + 0.45 * rng.random())
            ring.append(np.array((x + f * math.cos(a), y + f * math.sin(a), z + h * size * (0.8 + 0.3 * rng.random()) * (1 if k else 0))))
        rings.append(ring)
    top = np.array((x, y, z + size * 0.85))
    middle = np.array((x, y, z + size * 0.35))

    def face(c):
        n = np.cross(c[1] - c[0], c[2] - c[0])
        n /= np.linalg.norm(n) + 1e-9
        if n @ (sum(c) / len(c) - middle) < 0:
            n = -n
        mesh.quad(c, texture, [(q[0] * 2 + q[2], q[1] * 2 + q[2]) for q in c], n, False, 1.5)

    for low, high in zip(rings, rings[1:]):
        for i in range(6):
            face([low[i], low[(i + 1) % 6], high[(i + 1) % 6]])
            face([low[i], high[(i + 1) % 6], high[i]])
    for i in range(6):
        face([rings[-1][i], rings[-1][(i + 1) % 6], top])


# ---- the desk of the keeper, with his chair behind it, against the south wall beside the door
DESK = (-1.68, -0.99, -0.68, -0.45)
things.box((DESK[0], DESK[1], Z + 0.72), (DESK[2], DESK[3], Z + 0.76), 'bm_wood', shade=1.25)
things.box((DESK[0] + 0.05, DESK[3] - 0.06, Z + 0.18), (DESK[2] - 0.05, DESK[3] - 0.035, Z + 0.72), 'des_woodslats1', rate=0.8, shade=1.25)
legs(DESK[0] + 0.03, DESK[1] + 0.03, DESK[2] - 0.03, DESK[3] - 0.03, 0.72)
things.box((DESK[2] - 0.40, DESK[1] + 0.04, Z + 0.36), (DESK[2] - 0.05, DESK[3] - 0.08, Z + 0.72), 'bm_wood', shade=1.0)  # drawers
for z in (0.46, 0.62):
    things.box((DESK[2] - 0.26, DESK[1] + 0.02, Z + z), (DESK[2] - 0.18, DESK[1] + 0.04, Z + z + 0.02), 'bm_brass', shade=1.6)
things.boxes.append(((DESK[0], DESK[1], Z), (DESK[2], DESK[3], Z + 0.77)))
TOP = Z + 0.76
# guest book, turned to the visitors, with its pencil
things.box((-1.02, -0.74, TOP), (-0.66, -0.51, TOP + 0.025), 'bm_felt', shade=1.2)
things.quad([(-1.005, -0.725, TOP + 0.027), (-0.675, -0.725, TOP + 0.027), (-0.675, -0.525, TOP + 0.027), (-1.005, -0.525, TOP + 0.027)],
            'bm_book', [(1, 0), (0, 0), (0, 1), (1, 1)], (0, 0, 1), False, 1.3)
things.box((-1.08, -0.72, TOP), (-1.07, -0.55, TOP + 0.01), 'bm_hat', shade=1.5)
# the fee card and the jar with coins
upright_card(-1.25, -0.55, TOP, (0, 1), 0.2, 0.1, 'bm_fee')
for k, (dx, dy) in enumerate(((0, 0), (0.02, 0.012), (-0.018, 0.016), (0.008, -0.02))):
    things.turned((-1.51 + dx, -0.60 + dy, TOP + 0.004 * k), ((0.018, 0), (0.018, 0.006)), 'bm_brass', 8, 1.8)
glass.turned((-1.51, -0.60, TOP), ((0.065, 0.001), (0.065, 0.14), (0.045, 0.16)), 'bm_glass', 10, 1.4)
# a cup, and the lamp with its green shade
things.turned((-0.82, -0.9, TOP), ((0.036, 0), (0.042, 0.09)), 'bm_white', 8, 1.4)
things.turned((-1.5, -0.86, TOP), ((0.075, 0), (0.06, 0.025)), 'bm_brass', 10, 1.4)
things.turned((-1.5, -0.86, TOP + 0.025), ((0.012, 0), (0.012, 0.24)), 'bm_brass', 8, 1.5)
things.turned((-1.5, -0.86, TOP + 0.23), ((0.12, 0), (0.055, 0.09)), 'bm_green', 10, 1.5)
# the chair: its back is at the wall, the keeper looks north over the desk to the room
CX, CY = -1.02, -1.53
legs(CX - 0.22, CY - 0.21, CX + 0.22, CY + 0.21, 0.43, 0.045)
things.box((CX - 0.23, CY - 0.22, Z + 0.43), (CX + 0.23, CY + 0.22, Z + 0.47), 'bm_wood', shade=1.2)
for x in (CX - 0.22, CX + 0.175):
    things.box((x, CY - 0.21, Z + 0.47), (x + 0.045, CY - 0.165, Z + 0.98), 'bm_wood', shade=1.2)
for z in (0.66, 0.86):
    things.box((CX - 0.18, CY - 0.205, Z + z), (CX + 0.18, CY - 0.17, Z + z + 0.09), 'bm_wood', shade=1.3)
things.boxes.append(((CX - 0.23, CY - 0.22, Z), (CX + 0.23, CY + 0.2, Z + 0.47)))
# behind the keeper: a shelf with his coffee pot and the books of the company
things.box((-1.55, YS, Z + 1.45), (-0.45, YS + 0.2, Z + 1.49), 'bm_wood', shade=1.2)
for x in (-1.5, -0.53):
    things.bar((x, YS + 0.01, Z + 1.33), (x, YS + 0.15, Z + 1.445), 0.025, 0.02, 'bm_iron', 1.4)
things.turned((-1.33, YS + 0.1, Z + 1.49), ((0.075, 0), (0.055, 0.17), (0.025, 0.2)), 'alumox64', 10, 1.5)
things.box((-1.27, YS + 0.09, Z + 1.55), (-1.21, YS + 0.11, Z + 1.64), 'bm_iron', shade=1.6)
for i, (w, h, t) in enumerate(((0.05, 0.27, 'bm_felt'), (0.045, 0.29, 'bm_green'), (0.055, 0.25, 'bm_rust'), (0.05, 0.28, 'bm_felt'), (0.04, 0.24, 'bm_iron'))):
    x = -0.93 + 0.06 * i
    things.box((x, YS + 0.02, Z + 1.49), (x + w, YS + 0.17, Z + 1.49 + h), t, faces='xXYZ', shade=1.3)

# ---- on the front wall: why this place is open, and a calendar
things.framed((XF, 0.085, Z + 1.50), EAST, 0.46, 0.46, 'bm_note')
things.panel((XF + 0.012, -1.5, Z + 1.45), EAST, 0.32, 0.56, 'bm_cal')

# ---- the model of the town on its table, in the middle
TX0, TY0, TX1, TY1 = 1.55, -0.42, 3.15, 0.42
legs(TX0 + 0.03, TY0 + 0.03, TX1 - 0.03, TY1 - 0.03, 0.66, 0.08)
things.box((TX0 + 0.04, TY0 + 0.04, Z + 0.56), (TX1 - 0.04, TY1 - 0.04, Z + 0.66), 'bm_wood', faces='xXyYz')
things.box((TX0, TY0, Z + 0.66), (TX1, TY1, Z + 0.70), 'bm_wood', shade=1.2)
MZ = Z + 0.703
things.quad([(TX0 + 0.03, TY0 + 0.03, MZ), (TX1 - 0.03, TY0 + 0.03, MZ), (TX1 - 0.03, TY1 - 0.03, MZ), (TX0 + 0.03, TY1 - 0.03, MZ)],
            'des_dustconc', [(0, 0), (4, 0), (4, 2), (0, 2)], (0, 0, 1), False, 1.4)
things.quad([(TX0 + 0.05, -0.065, MZ + 0.002), (TX1 - 0.05, -0.065, MZ + 0.002), (TX1 - 0.05, 0.065, MZ + 0.002), (TX0 + 0.05, 0.065, MZ + 0.002)],
            'des_dustconc', [(0, 0), (4, 0), (4, 0.4), (0, 0.4)], (0, 0, 1), False, 0.95)
things.boxes.append(((TX0, TY0, Z), (TX1, TY1, Z + 0.82)))


def house(x, y, w, d, h, front, wall_texture='des_woodslats1', tall=False, roof='bm_tin'):
    """A little house of the model. front: 1 or -1, the side along y on which its door is."""
    things.box((x, y, MZ), (x + w, y + d, MZ + h), wall_texture, faces='xXyY', rate=6, shade=1.4)
    ridge = MZ + h + d * 0.35
    ym = y + d / 2
    for ya, n in ((y - 0.008, -1), (y + d + 0.008, 1)):
        things.quad([(x - 0.008, ya, MZ + h), (x + w + 0.008, ya, MZ + h), (x + w + 0.008, ym, ridge), (x - 0.008, ym, ridge)],
                    roof, [(0, 1), (1, 1), (1, 0), (0, 0)], (0, n * 0.6, 0.8), False, 1.3)
    for xa, n in ((x, -1), (x + w, 1)):
        things.quad([(xa, y, MZ + h), (xa, y + d, MZ + h), (xa, ym, ridge)], wall_texture, [(0, 1), (1, 1), (0.5, 0.4)], (n, 0, 0), False, 1.3)
    face = y + d if front > 0 else y
    door = lambda dx, dz: (x + dx, face + front * 0.002, MZ + dz)
    things.quad([door(w * 0.42, 0), door(w * 0.58, 0), door(w * 0.58, h * 0.6), door(w * 0.42, h * 0.6)], 'bm_iron',
                [(0, 1), (1, 1), (1, 0), (0, 0)], (0, front, 0), False, 1.2)
    if tall:  # the false front of the saloon
        things.box((x - 0.005, face - 0.006, MZ + h), (x + w + 0.005, face + 0.006, MZ + h + d * 0.45), wall_texture, rate=6, shade=1.4)


for x, w, h in ((1.68, 0.17, 0.085), (1.92, 0.24, 0.12), (2.24, 0.15, 0.09), (2.46, 0.2, 0.08)):
    house(x, 0.11, w, 0.17, h, -1, tall=w > 0.19, roof='bm_redtin' if x > 2 else 'bm_slate')
for x, w, h in ((1.78, 0.15, 0.08), (2.0, 0.17, 0.09), (2.24, 0.26, 0.13)):
    house(x, -0.29, w, 0.18, h, 1, 'des_greyslats', tall=w > 0.2)
# the windmill
for dx in (-0.045, 0.045):
    for dy in (-0.045, 0.045):
        things.bar((1.66 + dx, -0.2 + dy, MZ), (1.66 + dx * 0.2, -0.2 + dy * 0.2, MZ + 0.24), 0.008, 0.008, 'bm_iron', 1.6)
for k in range(8):
    a = math.pi * k / 4
    things.bar((1.66, -0.2, MZ + 0.245), (1.66 + 0.065 * math.cos(a), -0.2, MZ + 0.245 + 0.065 * math.sin(a)), 0.02, 0.004, 'bm_silver', 1.3)
house(2.58, -0.3, 0.14, 0.17, 0.11, 1, 'bm_white', roof='bm_slate')  # the chapel with its little tower
things.box((2.62, -0.245, MZ + 0.11), (2.68, -0.185, MZ + 0.23), 'bm_white', shade=1.3)
things.turned((2.65, -0.215, MZ + 0.23), ((0.042, 0), (0.002, 0.07)), 'bm_iron', 4)
# the headframe of the shaft, braced, with its wheel, and the shed of the engine
for dy in (-0.05, 0.05):
    for dx in (-0.07, 0.07):
        things.bar((2.93 + dx, 0.2 + dy, MZ), (2.93 + dx * 0.4, 0.2 + dy, MZ + 0.24), 0.012, 0.012, 'bm_handle', 1.2)
    things.bar((2.87, 0.2 + dy, MZ + 0.04), (2.97, 0.2 + dy, MZ + 0.14), 0.007, 0.007, 'bm_handle', 1.2)
    things.bar((2.99, 0.2 + dy, MZ + 0.04), (2.89, 0.2 + dy, MZ + 0.14), 0.007, 0.007, 'bm_handle', 1.2)
    things.box((2.89, 0.2 + dy - 0.006, MZ + 0.235), (2.97, 0.2 + dy + 0.006, MZ + 0.25), 'bm_handle')
for k in range(10):
    a, b = (2 * math.pi * (k + i) / 10 for i in (0, 1))
    things.bar((2.93 + 0.04 * math.cos(a), 0.2, MZ + 0.27 + 0.04 * math.sin(a)),
               (2.93 + 0.04 * math.cos(b), 0.2, MZ + 0.27 + 0.04 * math.sin(b)), 0.01, 0.01, 'bm_iron', 2.0)
things.bar((2.93, 0.2, MZ + 0.23), (2.93, 0.2, MZ + 0.31), 0.006, 0.006, 'bm_iron', 2.0)
rock(things, 2.95, -0.16, MZ, 0.12, 41, 'des_dustconc')
# the well
things.turned((2.78, 0.02, MZ), ((0.028, 0), (0.028, 0.03)), 'bm_iron', 8)
# its card, on the side of the bench and at the end that one sees from the door
for x, y, facing in ((2.35, TY0 - 0.0, (0, -1)), (TX0, 0.0, (-1, 0))):
    things.panel((x + facing[0] * 0.012, y + facing[1] * 0.012, Z + 0.61), (*facing, 0), 0.42, 0.105, 'bm_town', 1.4)

# ---- the glass case along the north wall
C0, C1, CYF = 0.15, 2.95, YN - 0.38
things.box((C0, CYF, Z + 0.06), (C1, YN - 0.002, Z + 0.80), 'bm_wood', faces='xXy', shade=1.0)
things.box((C0 + 0.04, CYF + 0.04, Z), (C1 - 0.04, YN - 0.002, Z + 0.06), 'bm_iron', faces='xXy')
for x in (C0 + 0.06, C0 + 0.76, C0 + 1.46, C0 + 2.16):  # the doors of the cupboard
    things.box((x, CYF - 0.012, Z + 0.14), (x + 0.56, CYF, Z + 0.70), 'des_woodslats1', faces='xXyzZ', rate=1.0, shade=1.15)
    things.box((x + 0.47, CYF - 0.028, Z + 0.44), (x + 0.5, CYF - 0.012, Z + 0.50), 'bm_brass', shade=1.7)
things.quad([(C0, CYF, Z + 0.80), (C1, CYF, Z + 0.80), (C1, YN - 0.002, Z + 0.80), (C0, YN - 0.002, Z + 0.80)], 'bm_felt',
            [(0, 0), (6, 0), (6, 1), (0, 1)], (0, 0, 1), False, 1.15)
things.boxes.append(((C0, CYF, Z), (C1, YN, Z + 1.14)))
GT = Z + 1.12
glass.quad([(C0, CYF, Z + 0.80), (C1, CYF, Z + 0.80), (C1, CYF, GT), (C0, CYF, GT)], 'bm_glass', [(0, 1), (1, 1), (1, 0), (0, 0)], SOUTH)
for x, n in ((C0, -1), (C1, 1)):
    glass.quad([(x, CYF, Z + 0.80), (x, YN - 0.002, Z + 0.80), (x, YN - 0.002, GT), (x, CYF, GT)], 'bm_glass', [(0, 1), (1, 1), (1, 0), (0, 0)], (n, 0, 0))
for x in (C0, C0 + 0.93, C0 + 1.87, C1):  # the wooden edges of the case
    for y in (CYF, YN - 0.02):
        things.box((x - 0.012, y - 0.008, Z + 0.80), (x + 0.012, y + 0.016, GT + 0.012), 'bm_wood', shade=1.25)
    things.box((x - 0.012, CYF, GT), (x + 0.012, YN - 0.004, GT + 0.012), 'bm_wood', shade=1.25)
for y in (CYF, YN - 0.02):
    things.box((C0, y - 0.008, GT), (C1, y + 0.016, GT + 0.012), 'bm_wood', shade=1.25)
CZ = Z + 0.801
for x, y, s, seed in ((0.34, 1.66, 0.14, 1), (0.54, 1.72, 0.1, 2), (0.72, 1.65, 0.12, 3)):
    rock(things, x, y, CZ, s, seed)
rock(things, 0.94, 1.68, CZ, 0.09, 5, 'bm_silver')
for x, t, h, r in ((1.22, 'bm_bottle', 0.24, 0.04), (1.33, 'bm_amber', 0.19, 0.045), (1.45, 'bm_bottle', 0.14, 0.035), (1.56, 'bm_amber', 0.23, 0.033)):
    glass.turned((x, 1.70, CZ), ((r, 0), (r, h * 0.6), (r * 0.35, h * 0.75), (r * 0.35, h)), t + '_glass', 8, 1.5)
    things.turned((x, 1.70, CZ + h), ((r * 0.38, 0), (r * 0.38, 0.018)), 'bm_wood', 8, 1.5)  # the cork
# the telegraph key
things.box((1.95, 1.60, CZ), (2.21, 1.74, CZ + 0.025), 'bm_wood', shade=1.3)
things.bar((2.0, 1.67, CZ + 0.055), (2.2, 1.67, CZ + 0.055), 0.022, 0.012, 'bm_brass', 1.7)
things.turned((2.2, 1.67, CZ + 0.06), ((0.024, 0), (0.024, 0.02)), 'bm_iron', 8, 1.5)
things.box((2.07, 1.64, CZ + 0.025), (2.11, 1.70, CZ + 0.055), 'bm_brass', shade=1.5)
rock(things, 2.55, 1.68, CZ, 0.11, 7, 'bm_iron')  # the last silver
lantern(2.82, 1.68, CZ)
for x, texture in ((0.36, 'bm_ore'), (1.38, 'bm_bottles'), (1.82, 'bm_key'), (2.38, 'bm_lead')):
    upright_card(x, CYF + 0.05, CZ, (0, -1), 0.2, 0.1, texture)
# three photos above the case
for x, texture in ((0.62, 'bm_street'), (1.55, 'bm_pump'), (2.48, 'bm_mine')):
    things.framed((x, YN, Z + 1.55), SOUTH, 0.56, 0.56, texture)

# ---- the miner's kit on the south wall
things.box((-0.22, YS, Z + 1.02), (1.08, YS + 0.025, Z + 1.92), 'des_ghotwood1', faces='xXYzZ', shade=1.2)
F = YS + 0.05


# his pickaxe and his hammer, each on two nails
things.bar((0.06, F, Z + 1.14), (0.06, F, Z + 1.82), 0.045, 0.032, 'bm_handle', 1.4)
for side in (-1, 1):
    things.bar((0.06, F + 0.01, Z + 1.79), (0.06 + side * 0.13, F + 0.01, Z + 1.775), 0.035, 0.05, 'bm_silver', 1.1)
    things.bar((0.06 + side * 0.13, F + 0.01, Z + 1.775), (0.06 + side * 0.24, F + 0.01, Z + 1.70), 0.03, 0.03, 'bm_silver', 1.1)
things.bar((0.34, F, Z + 1.2), (0.34, F, Z + 1.66), 0.04, 0.03, 'bm_handle', 1.4)
things.box((0.27, F - 0.015, Z + 1.66), (0.41, F + 0.035, Z + 1.74), 'bm_silver', shade=1.0)
things.turned((0.64, YS + 0.13, Z + 1.64), ((0.125, 0), (0.11, 0.06), (0.05, 0.11)), 'bm_hat', 10, 1.5)  # his hard hat on a peg
things.turned((0.64, YS + 0.13, Z + 1.635), ((0.15, 0), (0.15, 0.012)), 'bm_hat', 10, 1.4)
things.turned((0.64, YS + 0.27, Z + 1.66), ((0.03, 0), (0.03, 0.04)), 'bm_brass', 8, 1.8, along=1)
things.box((0.62, YS + 0.025, Z + 1.60), (0.66, YS + 0.14, Z + 1.635), 'bm_wood')
for k in range(3):  # a coil of rope
    ring = [(0.66 + (0.13 - 0.02 * k) * math.cos(a), F + 0.004 * k, Z + 1.36 + (0.13 - 0.02 * k) * math.sin(a))
            for a in np.linspace(0, 2 * math.pi, 13)]
    for a, b in zip(ring, ring[1:]):
        things.bar(a, b, 0.02, 0.02, 'bm_rope', 1.3)
things.box((0.87, YS, Z + 1.55), (0.99, YS + 0.16, Z + 1.57), 'bm_iron')
lantern(0.93, YS + 0.1, Z + 1.57)
things.panel((0.43, YS + 0.03, Z + 1.08), NORTH, 0.64, 0.16, 'bm_tools', 1.4)

# ---- the bench, with its back to the wall, facing the model
B0, B1 = 2.24, 3.36
things.box((B0, YS + 0.03, Z + 0.40), (B1, YS + 0.42, Z + 0.45), 'bm_wood', shade=1.2)
for x in (B0 + 0.06, B1 - 0.12):
    things.box((x, YS + 0.06, Z), (x + 0.06, YS + 0.39, Z + 0.40), 'bm_wood', faces='xXyY')
things.boxes.append(((B0, YS, Z), (B1, YS + 0.42, Z + 0.45)))
things.framed((2.8, YS, Z + 1.55), NORTH, 0.86, 0.86, 'bm_map')

# ---- the pay office corner: the safe of the company
things.framed((XB, -1.28, Z + 1.55), WEST, 0.8, 0.4, 'bm_pay')
# iron, on four feet, with its door to the room
SF = XB - 0.74  # the front
for x in (SF + 0.02, XB - 0.14):
    for y in (-1.74, -1.14):
        things.box((x, y, Z), (x + 0.1, y + 0.1, Z + 0.07), 'bm_iron', faces='xXyY')
things.box((SF, -1.76, Z + 0.07), (XB - 0.02, -1.02, Z + 0.86), 'bm_iron', shade=1.7)
things.box((SF - 0.025, -1.69, Z + 0.14), (SF, -1.09, Z + 0.79), 'bm_iron', faces='xyYzZ', shade=2.3)
things.turned((SF - 0.05, -1.30, Z + 0.53), ((0.065, 0), (0.065, 0.025)), 'bm_brass', 14, 1.7, along=0)
things.turned((SF - 0.07, -1.30, Z + 0.53), ((0.02, 0), (0.02, 0.02)), 'bm_iron', 8, 2.0, along=0)
things.bar((SF - 0.05, -1.55, Z + 0.45), (SF - 0.05, -1.43, Z + 0.33), 0.028, 0.028, 'bm_brass', 1.7)
for z in (0.22, 0.66):
    things.box((SF - 0.04, -1.13, Z + z), (SF - 0.02, -1.08, Z + z + 0.1), 'bm_brass', shade=1.4)
things.panel((SF - 0.028, -1.39, Z + 0.72), WEST, 0.4, 0.1, 'bm_plate', 1.3)
things.boxes.append(((SF - 0.08, -1.76, Z), (XB, -1.02, Z + 0.86)))
things.box((XB - 0.62, -1.68, Z + 0.86), (XB - 0.26, -1.34, Z + 0.89), 'bm_felt', shade=1.2)   # the pay book on the safe
things.box((XB - 0.6, -1.66, Z + 0.89), (XB - 0.28, -1.36, Z + 0.90), 'bm_white', shade=1.2)
lantern(XB - 0.4, -1.14, Z + 0.86)

# ---- the ore cart on its rails, in the far corner where the sand comes up
RX = 4.52
for y in (0.45, 0.72, 0.99, 1.26, 1.53, 1.74):
    things.box((RX - 0.36, y - 0.04, Z), (RX + 0.36, y + 0.04, Z + 0.035), 'des_ghotwood1', faces='xXyYZ', shade=1.1)
for dx in (-0.24, 0.24):
    things.box((RX + dx - 0.018, 0.38, Z + 0.035), (RX + dx + 0.018, YN - 0.01, Z + 0.075), 'bm_rust', faces='xXyZ', shade=1.3)
for y in (0.72, 1.40):
    for dx in (-0.285, 0.245):
        things.turned((RX + dx, y, Z + 0.19), ((0.115, 0), (0.115, 0.04)), 'bm_iron', 12, 1.6, along=0)
    things.box((RX - 0.245, y - 0.02, Z + 0.17), (RX + 0.245, y + 0.02, Z + 0.21), 'bm_iron')


def tub():
    low = [np.array((RX + a, b, Z + 0.28)) for a, b in ((-0.23, 0.62), (0.23, 0.62), (0.23, 1.50), (-0.23, 1.50))]
    high = [np.array((RX + a, b, Z + 0.72)) for a, b in ((-0.34, 0.52), (0.34, 0.52), (0.34, 1.60), (-0.34, 1.60))]
    middle = (sum(low) + sum(high)) / 8
    for i in range(4):
        c = [low[i], low[(i + 1) % 4], high[(i + 1) % 4], high[i]]
        n = np.cross(c[1] - c[0], c[3] - c[0])
        n /= np.linalg.norm(n)
        if n @ (sum(c) / 4 - middle) < 0:
            n = -n
        things.quad(c, 'bm_rust', [(0, 1), (2, 1), (2, 0), (0, 0)], n, False, 1.5)
        things.quad(c, 'bm_rust', [(0, 1), (2, 1), (2, 0), (0, 0)], -n, False, 0.8)
        things.bar(high[i], high[(i + 1) % 4], 0.035, 0.035, 'bm_iron', 1.5)
    things.quad(low, 'bm_rust', [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, 1), False, 0.7)


tub()
for i, (x, y, s) in enumerate(((-0.12, 0.74, 0.27), (0.13, 0.84, 0.24), (-0.08, 1.03, 0.3), (0.12, 1.17, 0.26), (-0.11, 1.32, 0.25), (0.08, 1.4, 0.22))):
    rock(things, RX + x, y, Z + 0.52, s, 20 + i)
things.boxes.append(((RX - 0.37, 0.38, Z), (XB, YN, Z + 0.8)))
things.framed((XB, 1.06, Z + 1.45), WEST, 0.72, 0.36, 'bm_years')


# ------------------------------------------------------------------------------------------------------------ models of the game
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


def make_solid(thing):
    v = building.local(np.vstack([thing.world(q.v) for q in thing.parts]))
    things.boxes.append((tuple(v.min(0)), tuple(v.max(0))))




def lean(number, x, y, towards, degrees):
    """A long tool that leans against a wall. towards: the direction of the wall."""
    thing = stand(number, x, y)
    a = math.radians(degrees)
    axis = np.cross(UP, towards)
    k = np.array(((0, -axis[2], axis[1]), (axis[2], 0, -axis[0]), (-axis[1], axis[0], 0)))
    r = np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k
    middle = building.local(thing.world(np.vstack([q.v for q in thing.parts]))).mean(0)
    thing.rows = thing.rows @ building.rows.T @ r.T @ building.rows
    low = building.local(thing.world(np.vstack([q.v for q in thing.parts])))
    now = low.mean(0)
    thing.position = thing.position + p.world((middle[0] - now[0], middle[1] - now[1], FLOOR - low[:, 2].min()))[0] - p.world((0, 0, 0))[0]


lean(2228, 3.62, YS + 0.17, (0, -1, 0), 9)
lean(2237, 3.92, YS + 0.19, (0, -1, 0), 9)

# ---------------------------------------------------------------------------------------------------------------- our models
p.make([shell.part()], (0, 0, 0), shell.collision(), name='ar_bm_room')
p.make([things.part()], (0, 0, 0), things.collision(), name='ar_bm_things')

# the door
p.door('worn', (-2.155, DOOR[1] + 0.03, FLOOR), 270, (-95, 95))

# the glass is drawn last
p.texture('bm_glass', Image.new('RGBA', (16, 16), (180, 205, 210, 34)), plain=True)
for name, colour in (('bm_bottle', (70, 140, 100)), ('bm_amber', (170, 100, 30))):  # old glass, to look through
    p.texture(name + '_glass', Image.new('RGBA', (16, 16), (*colour, 140)), plain=True)
case_glass = p.make([glass.part()], (0, 0, 0), name='ar_bm_case')
case_glass.flags = 0x4
windows = p.make([panes.part()], (0, 0, 0), panes.collision(), name='ar_bm_windows')
windows.flags = 0x4
for q in windows.parts:
    q.day[:], q.night[:] = (150, 145, 135, 255), (80, 74, 64, 255)

# two hanging lamps from the tie beams
lamp = stand(2074, 0, 0, 0, 0, middle=False)
p.room.remove(lamp)
for q in lamp.parts:
    q.extension = dff.hide_glow_behind_walls(q)
for i, x in enumerate((0.55, 3.45)):
    t = scene.Thing(lamp.name, lamp.archive, p.world((x, RIDGE, TIE - 0.245))[0], building.rows, lamp.parts, copy.copy(lamp.collision), lamp.number)
    p.model(t, 'ar_bm_lamp%d' % i)
    t.archive = lamp.archive
    p.room.append(t)

# The signs on the outside: the name on the front gable, and a card beside the door.
outside = Mesh()
outside.panel((-2.535, RIDGE, 1.16), WEST, 1.9, 0.475, 'bm_sign')
outside.panel((-2.215, 0.04, -0.33), WEST, 0.34, 0.34, 'bm_open')
p.wall_sign([outside.part()], (0, 0, 0), name='ar_bm_signs')

# ------------------------------------------------------------------- the building: its doorway and windows, and the space inside
PAINTED = ('des_whitewin1', 'des_ntwnwin2', 'des_ntwnwin6', 'des_door1')
TOPPED = max(ceiling(RIDGE), 1.0) + 0.05
HOLES = []
for name, axis, outer, glass_at, inner, (s, e), (z0, z1), _ in WINDOWS:
    a, b = sorted((inner, outer))
    HOLES.append(((a, s, z0), (b, e, z1)) if axis == 0 else ((s, a, z0), (e, b, z1)))
STREET = ((-2.215, DOOR[0] - 0.09, FLOOR - 0.24), (XF, DOOR[1] + 0.09, DOOR_TOP))
INSIDE = ((XF - 0.012, YS - 0.012, FLOOR - 0.1), (XB + 0.012, YN + 0.012, 0.90))
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in PAINTED])
    for low_, high_ in [INSIDE, STREET] + HOLES:
        q = cut.part(q, low_, high_)
    parts.append(q)
solid = building.collision
wide = lambda o: ((o[0][0] - 0.05, o[0][1] - 0.05, o[0][2] - 0.04), (o[1][0] + 0.05, o[1][1] + 0.05, o[1][2]))
for low_, high_ in [((XF - 0.012, YS - 0.012, FLOOR - 0.035), (XB + 0.012, YN + 0.012, TOPPED)), wide(STREET)] + HOLES:
    solid = cut.collision(solid, low_, high_)
# The collision of the roof was a flat slab that now would cross the room. It follows the two slopes of the roof instead.
for y in (-2.21, 2.12):
    q = np.array([(-2.5, y, 0.76), (XB + 0.42, y, 0.76), (XB + 0.42, RIDGE, 2.34), (-2.5, RIDGE, 2.34)])
    if np.cross(q[1] - q[0], q[2] - q[0])[2] < 0:
        q = q[::-1]
    solid.add_faces(q, [(0, 1, 2), (0, 2, 3)], 0)
p.change_building(parts, solid)


# ----------------------------------------------------------------------------------------------------------- Open San Andreas
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))


def turned_box(x0, y0, x1, y1):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + FLOOR - 0.2,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + 2.2)


p.ini = '''[Indoor.BrujasMuseumDesert]
Box=%s
Rotation=%.2f
Name=SVCUNT
Sky=12
Windows=1
''' % (turned_box(XF, YS, XB, YN), ANGLE % 180)


# ---------------------------------------------------------------------------------------------------------------------- people
def ground(x, y):
    """The height of the sand at a local point, in the frame of the building."""
    at = p.world((x, y, 0))[0]
    best = -99.0
    for t in p.context:
        if t is not p.building:
            for _, z in scene.heights(t, np.array([at[:2]])):
                best = max(best, z - building.position[2])
    return float(best)


h = life.Home(p)
for name, x, y, z in (('street', -5.6, 0.93, ground(-5.6, 0.93)), ('porch', -3.0, 0.93, -1.85), ('inside', -1.35, 0.93, FLOOR),
                      ('hall', 0.0, 0.6, FLOOR), ('case', 1.3, 0.93, FLOOR), ('photos', 3.3, 0.93, FLOOR), ('end', 3.75, -0.62, FLOOR),
                      ('bench', 2.75, -0.95, FLOOR), ('middle', 0.7, -0.6, FLOOR), ('behind desk', -0.3, -1.45, FLOOR)):
    h.point(name, x, y, z)
h.link('street', 'porch', 'inside', 'hall', 'case', 'photos', 'end', 'bench', 'middle', 'hall')
h.link('middle', 'behind desk')
h.spot('desk', 'behind desk', (CX, CY), (0, 1), 'at_table', FLOOR, up=0.10)
h.spot('dusting', 'case', (1.0, 1.02), (0, 1), 'stand', FLOOR)
h.spot('at the case', 'case', (2.25, 1.02), (0, 1), 'look', FLOOR)
h.spot('at the model', 'middle', (1.15, -0.02), (1, 0), 'look', FLOOR)
h.spot('at the cart', 'photos', (3.6, 1.05), (1, 0), 'talk', FLOOR)
h.spot('bench', 'bench', (2.75, YS + 0.24), (0, 1), 'sit', FLOOR, up=0.08)
h.away(-17.0, 1.0, ground(-17.0, 1.0))
h.away(-14.0, 9.0, ground(-14.0, 9.0))
# The keeper opens at nine. A traveller comes by late in the morning and in the afternoon.
h.person(32, 'man', {9: 'desk', 11: 'dusting', 12: 'bench', 13: 'desk', 16: 'dusting', 17: 'desk', 18: 'out'})
h.person(31, 'woman', {0: 'out', 10: ('at the model', 'at the case'), 11: 'out', 14: ('at the case', 'at the cart'), 15: 'bench', 16: 'out'})

# -------------------------------------------------------------------------------------------------------------- what must work
p.street = p.world((-6.5, 0.93, ground(-6.5, 0.93) + 0.2))[0]
p.opening((-2.2, DOOR[0], FLOOR), (XF, DOOR[1], DOOR_TOP), 0)
for name, axis, outer, glass_at, inner, (s, e), (z0, z1), _ in WINDOWS:
    a, b = sorted((inner, outer))
    p.opening((a, s, z0) if axis == 0 else (s, a, z0), (b, e, z1) if axis == 0 else (e, b, z1), axis)
spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'inside the door': spot(-1.3, 0.93), 'before the case': spot(1.3, 1.0), 'at the far end': spot(3.8, -0.2),
           'before the bench': spot(2.8, -1.05), 'behind the desk': spot(-0.1, -1.45), 'at the safe': spot(3.9, -1.2),
           'at the tools': spot(0.45, -1.35), 'before the cart': spot(3.8, 1.1)}
eye = lambda x, y: p.world((x, y, FLOOR + 1.65))[0]
EYES = [eye(*q) for q in ((-1.5, 0.93), (0.0, 0.2), (1.2, -1.2), (1.3, 1.0), (3.6, -0.6), (3.7, 1.0), (-0.1, -1.4))]


def shot(eye_at, target, fov=85, size=(800, 500), cut_at=None, swings=False):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size=size, fov=fov,
                         cut=None if cut_at is None else building.position[2] + cut_at, swings=p if swings else None)


VIEWS = {
    'outside_front': ((-9.5, -3.0, 0.3), (0.0, 0.3, -0.4), 60),
    'outside_back': ((11.0, 7.5, 0.8), (1.0, 0.0, -0.4), 60),
    'porch': ((-4.6, 0.4, -0.15), (-2.1, 0.4, -0.5), 80),
    'from_door': ((-1.6, 0.95, 0.0), (2.5, -0.5, -1.0), 90),
    'desk': ((0.7, 0.3, -0.1), (-1.3, -1.4, -1.0), 80),
    'keeper_side': ((-1.9, -1.7, 0.0), (1.5, 0.5, -0.9), 90),
    'case': ((0.4, -0.9, 0.0), (1.9, 1.8, -0.7), 80),
    'model': ((1.0, -1.1, 0.0), (2.6, 0.1, -1.0), 75),
    'tools_bench': ((1.3, 1.2, 0.0), (1.6, -1.9, -0.8), 90),
    'far_end': ((2.0, -0.2, 0.1), (4.9, 0.0, -0.7), 90),
    'back_to_door': ((3.6, -0.7, 0.1), (-2.0, 0.4, -0.7), 90),
}


if __name__ == '__main__':
    out = os.path.join(OUT, 'tmp')
    os.makedirs(out, exist_ok=True)
    if 'views' in sys.argv:
        for name, (a, b, fov) in VIEWS.items():
            if len(sys.argv) == 2 or name in sys.argv:
                shot(a, b, fov, (1600, 1000)).save(os.path.join(out, name + '.png'))
    elif 'top' in sys.argv:
        shot((1.45, -0.06, 6.6), (1.45, -0.05, -1.6), 56, (1600, 1000), cut_at=0.6, swings=True).save(os.path.join(out, 'top.png'))
    elif 'progress' in sys.argv:
        shot((-1.75, 1.2, 0.15), (2.2, -0.45, -1.15), 92, (1600, 900)).save(os.path.join(p.save(), 'progress.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.zone_text())
