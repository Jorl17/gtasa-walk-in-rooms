"""A mushroom farm in a long corrugated shed (model conhoos1) beside the field road of the hamlet at Hampton Barns, run by two
retired teachers. The street door leads into a bright room with a stove, two reading chairs, class photos and letters. Behind a
second door is the dark growing room with three rows of shelves under red lamps.

The model stands many times on the map, so this one gets its own number. Its painted windows stay as they are in front of the
growing room, because they show closed blinds. The two windows of the front room are real."""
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
import film
import life
import music
import pictures
import scene
import txd
from place import Place

p = Place('MushroomFarm', 'conhoos1', (721.5, 272.7), 100480)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'MushroomFarm')
TMP = os.path.join(OUT, 'tmp')
os.makedirs(TMP, exist_ok=True)
UP = np.array((0.0, 0.0, 1.0))

# All positions are in the frame of the building. The front door is at -y, the long axis is x.
F, C = -1.77, 0.93
LEFT, RIGHT, FRONT, BACK = -5.33, 5.36, -2.62, 2.64
PART = 1.40           # the growing room is west of the partition
EAST = PART + 0.10    # the west face of the front room
STREET_DOOR = (1.90, 2.79)
INNER_DOOR = (-0.40, 0.49)  # along y
DOOR_TOP = F + 2.07
# (name, axis through the wall, outer face, glass, inner face, (from, to) along the wall)
REAL_WINDOWS = (('back window', 1, 2.79, 2.68, BACK, (1.65, 2.55)), ('gable window', 0, 5.54, 5.41, RIGHT, (0.05, 0.89)))
SILL, HEAD = -0.69, 0.58
# The painted windows with closed blinds that are in front of the growing room: (axis, inner face, from, to).
BLINDS = ((1, FRONT, -3.78, -2.84), (1, FRONT, -1.34, -0.44), (1, BACK, -2.60, -1.70), (0, LEFT, -0.79, 0.77))

LEVELS = (F + 0.30, F + 0.92, F + 1.54)   # the undersides of the three beds
SHELVES = ((-5.25, 2.04, -0.95, 2.62, (-1,)),     # x0, y0, x1, y1, the sides where people walk, along y
           (-4.15, -0.36, -1.15, 0.36, (-1, 1)),
           (-5.25, -2.60, -0.95, -2.02, (1,)))
RED_LAMPS = [(x, y, C - 0.36) for x in (-4.3, -2.5, -0.7) for y in (1.2, -1.2)]
TABLE_LAMP = (0.85, 1.55, C - 0.55)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paint(colour, size=(128, 128), grain=8, draw=None, seed=1):
    image = Image.new('RGB', size, colour)
    if draw:
        draw(ImageDraw.Draw(image))
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image) + noise, 0, 255).astype(np.uint8))


def centred(d, x, y, text, f, fill, most):
    width = d.textlength(text, font=f)
    assert width <= most, 'the text "%s" is wider than its paper' % text
    d.text((x - width / 2, y), text, font=f, fill=fill)


# ---- textures of the game
for archive, names in (('sfhsb3', ('ah_wpaper6', 'mp_diner_woodwall', 'ah_skrtmorebroon')), ('rylounge', ('mp_apt1_roomfloor', 'mp_apt1_ceiling', 'ah_rywood')),
                       (building.archive, ('des_dustconc',))):
    for name in names:
        p.texture(name, like=(archive, name))

# ---- our own plain surfaces
for name, colour, grain in (('ar_iron', (38, 36, 36), 5), ('ar_soil', (30, 22, 18), 14), ('ar_white', (232, 226, 214), 7),
                            ('ar_brown', (150, 104, 66), 12), ('ar_gill', (170, 140, 118), 9), ('ar_brass', (176, 140, 70), 8),
                            ('ar_pipe', (140, 146, 148), 7), ('ar_red', (255, 92, 60), 4), ('ar_shade', (104, 30, 24), 6),
                            ('ar_paper', (196, 162, 112), 7), ('ar_terra', (156, 84, 52), 10), ('ar_enamel', (214, 210, 196), 4),
                            ('ar_drop', (188, 214, 228), 3), ('ar_bark', (96, 72, 50), 14)):
    p.texture(name, paint(colour, grain=grain), plain=True)


def boards(d):
    for i, y in enumerate(range(0, 128, 32)):
        d.line((0, y, 127, y), fill=(70, 46, 28), width=3)
        d.line(((i * 47) % 128, y, (i * 47) % 128, y + 31), fill=(78, 52, 32), width=2)


p.texture('ar_wood', paint((124, 88, 54), grain=7, draw=boards), plain=True)
p.texture('ar_barn', paint((86, 74, 66), grain=9, draw=boards).rotate(90), plain=True)


def weave(d):
    for y in range(0, 128, 12):
        for x in range(0, 128, 16):
            shift = 8 if (y // 12) % 2 else 0
            d.ellipse((x + shift - 1, y + 1, x + shift + 14, y + 11), fill=(178, 132, 76), outline=(100, 68, 36))


p.texture('ar_wicker', paint((126, 90, 50), grain=8, draw=weave), plain=True)


def rug(d):
    d.rectangle((6, 6, 249, 121), outline=(196, 164, 110), width=5)
    d.rectangle((18, 18, 237, 109), outline=(52, 38, 60), width=4)
    for x in range(34, 230, 32):
        d.polygon(((x, 64), (x + 14, 46), (x + 28, 64), (x + 14, 82)), fill=(180, 120, 70), outline=(52, 38, 60))


p.texture('ar_rug', paint((126, 46, 40), (256, 128), 12, rug), plain=True)


# ---- mushrooms: a mesh of our own, and pictures of many of them taken with it
class Mesh:
    """Faces with textures, in the frame of the building. light(point, normal) gives the colours of a vertex by day and night."""

    def __init__(self, light):
        self.light = light
        self.v, self.t, self.uv, self.normal, self.day, self.night, self.mat, self.textures, self.solid, self.boxes = [], [], [], [], [], [], [], [], [], []

    def quad(self, corners, texture, uv, normal, solid=False, glow=None):
        """corners go around the face. It looks along `normal`. glow: a fixed colour instead of the light of the room."""
        c, uv, normal = np.asarray(corners, float), np.asarray(uv, float), np.asarray(normal, float)
        normal = normal / (np.linalg.norm(normal) + 1e-9)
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
            day, night = (glow, glow) if glow else self.light(q, normal)
            self.v.append(q)
            self.uv.append(t)
            self.normal.append(normal)
            self.day.append([*np.clip(day, 0, 255), 255])
            self.night.append([*np.clip(night, 0, 255), 255])
        for i in range(1, len(c) - 1):
            self.t.append((base, base + i, base + i + 1))
            self.mat.append(self.textures.index(texture))
        if solid:
            self.solid.append(c)

    def surface(self, a, across, down, normal, texture, rate=1.0, step=0.7, solid=False, v0=0.0):
        """A large rectangle from the corner a, cut into pieces, so that the light can change across it."""
        a, across, down = (np.asarray(q, float) for q in (a, across, down))
        w, h = np.linalg.norm(across), np.linalg.norm(down)
        nx, ny = max(1, math.ceil(w / step)), max(1, math.ceil(h / step))
        for i in range(nx):
            for j in range(ny):
                corners = [a + across * (k / nx) + down * (l / ny) for k, l in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                uv = [(w * k / nx * rate, v0 + h * l / ny * rate) for k, l in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                self.quad(corners, texture, uv, normal, solid)

    def box(self, low, high, texture, solid=False, rate=1.0, faces='xXyYzZ', glow=None):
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
            self.quad(corners, texture, uv, normal, solid, glow)

    def turned(self, centre, rings, texture, sides=8, along=2, caps=(True, True), glow=None, around=1.0, inside=False):
        """A round thing around an axis. rings: (radius, position on the axis) from one end to the other."""
        centre = np.asarray(centre, float)
        others = [i for i in range(3) if i != along]

        def point(r, h, i):
            a = 2 * math.pi * i / sides
            q = centre.copy()
            q[along] += h
            q[others[0]] += r * math.cos(a)
            q[others[1]] += r * math.sin(a)
            return q
        for k, ((r0, h0), (r1, h1)) in enumerate(zip(rings, rings[1:])):
            for i in range(sides):
                c = [point(r0, h0, i), point(r0, h0, i + 1), point(r1, h1, i + 1), point(r1, h1, i)]
                middle = sum(c) / 4
                out = middle - centre
                out[along] = 0
                out /= np.linalg.norm(out) + 1e-9
                slope = np.zeros(3)
                slope[along] = 1
                n = out * (h1 - h0) - slope * (r1 - r0)
                v0, v1 = k / (len(rings) - 1), (k + 1) / (len(rings) - 1)
                if r1 < 1e-4:
                    c, uv = c[:3], [(i / sides * around, v0), ((i + 1) / sides * around, v0), ((i + .5) / sides * around, v1)]
                else:
                    uv = [(i / sides * around, v0), ((i + 1) / sides * around, v0), ((i + 1) / sides * around, v1), (i / sides * around, v1)]
                self.quad(c, texture, uv, n, glow=glow)
                if inside:  # also seen from within, as the shade of a lamp from below
                    self.quad(c, texture, uv, -n, glow=glow)
        for (r, h), sign, wanted in ((rings[0], -1, caps[0]), (rings[-1], 1, caps[1])):
            if wanted and r > 1e-4:
                n = np.zeros(3)
                n[along] = sign
                self.quad([point(r, h, i) for i in range(sides)], texture,
                          [(0.5 + 0.5 * math.cos(2 * math.pi * i / sides), 0.5 + 0.5 * math.sin(2 * math.pi * i / sides)) for i in range(sides)], n, glow=glow)

    def panel(self, centre, normal, width, height, texture, glow=None, tilt=0.0):
        """All of the texture on one upright rectangle, turned by `tilt` degrees in its own plane."""
        n = np.asarray(normal, float)
        along = np.cross(UP, n)
        a = math.radians(tilt)
        right, up = along * math.cos(a) + UP * math.sin(a), UP * math.cos(a) - along * math.sin(a)
        c = [np.asarray(centre, float) + right * width / 2 * i + up * height / 2 * j for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        self.quad(c, texture, [(0, 0), (1, 0), (1, 1), (0, 1)], n, glow=glow)

    def bar(self, a, b, r0, r1, texture, sides=6):
        """A round bar from a to b, thinner or thicker towards its end."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        axis = (b - a) / np.linalg.norm(b - a)
        side = np.cross(axis, (0.0, 0.0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0.0, 0.0))
        side /= np.linalg.norm(side)
        other = np.cross(axis, side)
        ways = [side * math.cos(k * 2 * math.pi / sides) + other * math.sin(k * 2 * math.pi / sides) for k in range(sides + 1)]
        for k in range(sides):
            self.quad([a + ways[k] * r0, a + ways[k + 1] * r0, b + ways[k + 1] * r1, b + ways[k] * r1], texture,
                      [(0, 0), (1, 0), (1, 1), (0, 1)], ways[k] + ways[k + 1])

    def mushroom(self, x, y, z, r, texture, lean=0.0):
        """One mushroom that stands on the height z, with a cap of radius r."""
        stem = r * 0.95
        self.turned((x, y, z), ((r * 0.38, 0), (r * 0.30, stem)), 'ar_white', 4, caps=(False, False))
        cx = x + lean * r
        self.turned((cx, y, z + stem - r * 0.12), ((r, 0), (r * 0.72, r * 0.52), (0.0, r * 0.74)), texture, 6, caps=(False, False))
        self.quad([(cx + r * math.cos(a), y + r * math.sin(a), z + stem - r * 0.12) for a in np.arange(6) * math.pi / 3], 'ar_gill',
                  [(0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)) for a in np.arange(6) * math.pi / 3], (0, 0, -1))

    def part(self, name='mush'):
        materials = [dff.material(t) for t in self.textures]
        return dff.Part(np.array(self.v), self.t, self.mat, materials, self.uv, np.array(self.normal), np.array(self.day, np.uint8),
                        np.array(self.night, np.uint8), name)

    def collision(self):
        c = col.Collision('new', 0)
        for q in self.solid:
            c.add_faces(q, [(0, i, i + 1) for i in range(1, len(q) - 1)], 0)
        c.boxes = [(*low, *high, 0, 0, 0, 0) for low, high in self.boxes]
        return c


def studio(q, n):
    k = 0.22 + 0.9 * max(0.0, float(n @ np.array((-0.55, -0.55, 0.63))))
    return (255 * k,) * 3, (255 * k,) * 3


def mushroom_pictures(name, texture, seed):
    """Two pictures of a bed with many mushrooms: from above on black earth, and from the side with nothing behind them."""
    rng = np.random.default_rng(seed)
    saved = [os.path.join(TMP, name + '_%s.png' % k) for k in ('top', 'row')]
    if not all(map(os.path.exists, saved)):
        def take(mesh, eye, target, size, fov):
            thing = scene.Thing('mushrooms', p.archive, (0, 0, 0), np.eye(3), [mesh.part()], col.Collision('new', 0))
            colour, depth = scene.view([thing], eye, target, (size[0] * 2, size[1] * 2), fov)
            image = np.dstack([np.clip(colour, 0, 255), np.where(depth < 1e8, 255, 0)]).astype(np.uint8)
            return Image.fromarray(image, 'RGBA').resize(size, Image.LANCZOS)

        def clumps(mesh, count, deep, small, large):
            for _ in range(count):
                x, y = rng.uniform(-0.58, 0.58), rng.uniform(-deep, deep)
                for _ in range(rng.integers(2, 5)):
                    mesh.mushroom(x + rng.uniform(-0.05, 0.05), y + rng.uniform(-0.04, 0.04), 0, rng.uniform(small, large), texture, rng.uniform(-0.3, 0.3))
        # 1.2 x 0.6 m from above, so that the caps stay round on a bed
        top = Mesh(studio)
        clumps(top, 46, 0.26, 0.018, 0.042)
        earth = paint((34, 25, 20), (512, 256), 16, seed=seed).convert('RGBA')
        over = take(top, (0, -0.002, 6.0), (0, 0, 0), (512, 256), 11.5)
        Image.alpha_composite(earth, over).save(saved[0])
        side = Mesh(studio)
        clumps(side, 24, 0.05, 0.03, 0.055)
        row = np.array(take(side, (0, -6.0, 2.6), (0, 0, 0.055), (512, 64), 11.5)).astype(float)
        row[..., :3] *= np.linspace(1.0, 0.45, 64)[:, None, None]  # in the shade of each other near the earth
        Image.fromarray(row.astype(np.uint8), 'RGBA').save(saved[1])
    top, row = (Image.open(f).convert('RGBA') for f in saved)
    p.texture('ar_top_' + name, top.convert('RGB'), plain=True)
    pixels = np.array(row)
    pixels[..., 3] = np.where(pixels[..., 3] > 70, 255, 0)
    p.texture('ar_row_' + name, Image.fromarray(pixels, 'RGBA'), plain=True)


mushroom_pictures('white', 'ar_white', 5)
mushroom_pictures('brown', 'ar_brown', 9)


# ---- our signs, papers and pictures
def blackboard():
    image = paint((30, 46, 38), (512, 320), 5, seed=3)
    d = ImageDraw.Draw(image)
    chalk = (226, 228, 214)
    hand = font(24, 'segoesc')
    centred(d, 256, 14, 'Thursday, 10th December 1992', font(24, 'segoesc'), chalk, 470)
    d.line((40, 58, 472, 58), fill=chalk, width=2)
    for i, text in enumerate(('1. Water from the top down.', '2. Pick only the closed caps.', '3. Every thermometer: 57 degrees.',
                              '4. Weigh, fill the bags, fold twice.')):
        d.text((30, 74 + 48 * i), text, font=hand, fill=chalk)
    assert d.textlength('1. Water from the top down.', font=hand) < 460
    d.rectangle((0, 0, 511, 319), outline=(112, 78, 48), width=10)
    return image


PENS = ((28, 40, 110), (30, 30, 34), (90, 40, 30), (26, 66, 80))
LETTERS = (('Dear Miss Abbott,', 'The bridge I drew', 'got built. Come', 'and see it.', 'Leon'),
           ('Dear Mr. Fenwick,', 'I teach now. They', 'do not listen.', 'How did you', 'do it?  June'),
           ('To you both,', 'A girl. 7 lbs.', 'We gave her your', 'name, Miss A.', 'Carla and Ray'),
           ('Dear Sir,', 'You were right', 'about fractions.', 'I run a bakery.', 'Tomas'),
           ('Dear teachers,', 'Sending a tape', 'for your crop.', 'Side B is better.', 'Denise'),
           ('Mr. F,', 'Still have the', 'compass you lent', 'me in 1974.', 'Sorry.  Gil'))


def letter_board():
    image = paint((168, 126, 80), (1024, 768), 20, seed=11)
    d = ImageDraw.Draw(image)
    places = ((28, 28, -3), (352, 16, 2), (688, 36, -2), (40, 392, 2), (368, 408, -3), (692, 380, 3))
    for i, ((x, y, angle), lines) in enumerate(zip(places, LETTERS)):
        sheet = Image.new('RGBA', (304, 336), ((236, 232, 214), (222, 230, 236), (240, 226, 200))[i % 3] + (255,))
        s = ImageDraw.Draw(sheet)
        f = font((30, 34)[i % 2], ('segoepr', 'Inkfree')[i % 2])
        for k, line in enumerate(lines):
            assert s.textlength(line, font=f) <= 280, line
            s.text((16, 32 + 56 * k), line, font=f, fill=PENS[i % 4])
        s.ellipse((140, 4, 164, 28), fill=(170, 40, 34))
        turned = sheet.rotate(angle, expand=True, resample=Image.BICUBIC)
        image.paste(turned, (x, y), turned)
    d.rectangle((0, 0, 1023, 767), outline=(104, 72, 44), width=16)
    return image


def essay():
    """The one small story: an essay of a pupil, and the word that came years later in another pen."""
    image = paint((226, 214, 178), (256, 360), 4, seed=4)
    d = ImageDraw.Draw(image)
    for y in range(72, 340, 30):
        d.line((10, y, 246, y), fill=(150, 170, 190))
    d.line((30, 0, 30, 359), fill=(196, 110, 104))
    pencil = (78, 74, 72)
    centred(d, 140, 4, 'What I will be one day', font(15, 'segoepr'), pencil, 215)
    d.text((140, 24), 'Rosa, grade 5', font=font(14, 'segoepr'), fill=pencil)
    for k, line in enumerate(('One day I will be a', 'doctor for animals.', 'I will have a white', 'coat and a truck.', 'Miss Abbott says I', 'have to do my sums', 'first.')):
        assert d.textlength(line, font=font(18, 'segoepr')) <= 205, line
        d.text((38, 50 + 30 * k), line, font=font(18, 'segoepr'), fill=pencil)
    d.text((110, 270), 'done.', font=font(40, 'Inkfree'), fill=(22, 52, 150))
    d.line((112, 320, 206, 314), fill=(22, 52, 150), width=3)
    d.text((150, 328), 'R. 1991', font=font(15, 'Inkfree'), fill=(22, 52, 150))
    return image


def radio_front():
    image = paint((104, 66, 38), (256, 128), 6, seed=6)
    d = ImageDraw.Draw(image)
    d.rectangle((14, 16, 144, 112), fill=(170, 148, 104))
    for x in range(20, 144, 10):
        d.line((x, 18, x, 110), fill=(84, 58, 36), width=3)
    d.rectangle((160, 20, 242, 58), fill=(232, 214, 160))
    for x in range(166, 240, 9):
        d.line((x, 30, x, 40), fill=(60, 40, 30), width=2)
    d.line((204, 22, 204, 56), fill=(180, 30, 24), width=3)
    for x in (180, 222):
        d.ellipse((x - 14, 74, x + 14, 102), fill=(226, 218, 196), outline=(60, 40, 26), width=3)
        d.line((x, 88, x, 76), fill=(60, 40, 26), width=3)
    return image


def card(lines, size=(256, 160), colour=(236, 230, 208), ink=(30, 36, 92), face='segoepr', high=26):
    image = paint(colour, size, 4, seed=len(lines[0]))
    d = ImageDraw.Draw(image)
    top = (size[1] - len(lines) * (high + 12)) / 2
    for k, line in enumerate(lines):
        centred(d, size[0] / 2, top + (high + 12) * k, line, font(high, face), ink, size[0] * 0.92)
    return image


def thermometer():
    image = paint((226, 220, 200), (64, 256), 4, seed=8)
    d = ImageDraw.Draw(image)
    d.rectangle((27, 24, 37, 214), fill=(180, 190, 196))
    d.rectangle((29, 100, 35, 214), fill=(190, 30, 24))  # 57 degrees, as on the blackboard
    d.ellipse((22, 204, 42, 224), fill=(190, 30, 24))
    for k, y in enumerate(range(34, 200, 20)):
        d.line((39, y, 50, y), fill=(30, 30, 30), width=3)
        if not k % 2:
            d.text((5, y - 9), str(90 - 10 * k), font=font(15), fill=(30, 30, 30))
    return image


def scale_dial():
    def draw(d):
        d.ellipse((4, 4, 123, 123), fill=(232, 228, 212), outline=(60, 56, 50), width=5)
        for i in range(12):
            a = math.radians(i * 30 - 90)
            d.line((64 + 42 * math.cos(a), 64 + 42 * math.sin(a), 64 + 53 * math.cos(a), 64 + 53 * math.sin(a)), fill=(30, 30, 30), width=3)
        d.line((64, 64, 92, 40), fill=(186, 30, 22), width=5)
        d.ellipse((56, 56, 72, 72), fill=(40, 40, 40))
    return paint((60, 110, 90), grain=4, draw=draw)


def globe_map():
    once = pictures.state_map(size=(128, 128)).convert('RGB')
    twice = Image.new('RGB', (256, 128))
    for x in (0, 128):
        twice.paste(once, (x, 0))
    return twice


def paper(name, image, **options):
    """A texture with sides that are powers of two. The quad that shows it gives it back its form."""
    p.texture(name, image.resize([2 ** round(math.log2(q)) if 2 ** round(math.log2(q)) >= q else 2 ** (round(math.log2(q)) + 1) for q in image.size],
                                 Image.LANCZOS), **options)


paper('ar_board', blackboard())
paper('ar_letters', letter_board())
paper('ar_essay', essay())
paper('ar_radio', radio_front())
paper('ar_wish', card(('Please leave the', 'radio where it is.', 'THEY like it.'), high=24))
paper('ar_bagword', card(('MUSHROOMS', '1 lb.'), (128, 128), (196, 162, 112), (60, 40, 24), 'arialbd', 17))
paper('ar_sign', card(('MUSHROOMS', 'picked this morning', 'knock and come in'), (512, 256), (222, 214, 188), (60, 44, 30), 'georgiab', 40))
paper('ar_thermo', thermometer())
paper('ar_scale', scale_dial())
paper('ar_globe', globe_map(), plain=True)


# ---- thirty years of class photos
CLASSES = ('bfyst', 'wmyst', 'hfyst', 'wfyst', 'bmyst', 'hmyst', 'sofyst', 'somyst', 'swmyst', 'swfyst', 'ofyst', 'omyst', 'wfyri', 'wmyri',
           'bfyri', 'bmyri', 'sofyri', 'somyri', 'hfyri', 'hmyri', 'male01', 'wmycr', 'wfycrp', 'bmycr')
SPOTS = ((702.0, 252.0, 0), (750.0, 290.0, 100), (712.0, 318.0, 200), (770.0, 262.0, 300))


def class_photos():
    """One sheet of 4 x 4 prints. Each is a photo of a group, taken in the game."""
    saved = os.path.join(OUT, 'classes.png')
    if os.path.exists(saved):
        return Image.open(saved).convert('RGB')
    there = film.Set((730, 285, 22), radius=90)
    here = {m[0] for m in assets.models().values()}
    names = [n for n in CLASSES if n + '.dff' in assets.files().found]
    assert len(names) >= 8, 'too few people for the class photos: %s %d' % (names, len(here))
    sheet = Image.new('RGB', (1024, 1024), (228, 220, 198))
    rng = np.random.default_rng(1961)
    for i in range(16):
        year = 1960 + 2 * i
        x, y, way = SPOTS[i % 4]
        a = math.radians(way + 7 * i)
        look, side = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        floor = lambda q: (q[0], q[1], there.ground(*q, top=40))
        group = []
        chosen = rng.permutation(len(names))
        count = 7 + i % 3
        for k in range(count):
            back = k >= (count + 1) // 2
            row = count - (count + 1) // 2 if back else (count + 1) // 2
            j = k - (count + 1) // 2 if back else k
            at = np.array((x, y)) + side * (j - (row - 1) / 2) * 0.62 - look * (0.6 if back else 0.0) + rng.uniform(-0.05, 0.05, 2)
            q = floor(at)
            if back:
                q = (q[0], q[1], q[2] + 0.18)
            group.append(film.person(names[chosen[k % len(names)]], q, floor(at + look * 5)))
        base = floor((x, y))[2]
        eye = (x + look[0] * 4.6, y + look[1] * 4.6, base + 1.45)
        photo = Image.fromarray(np.clip(scene.view(there.things + group, eye, (x, y, base + 1.18), (480, 352), 39)[0] * 1.2, 0, 255).astype(np.uint8))
        photo = photo.resize((236, 173), Image.LANCZOS)
        if year < 1972:
            grey = np.asarray(photo.convert('L'), float)[..., None] / 255
            photo = Image.fromarray((np.array((48, 32, 20)) + grey * (196, 190, 168)).astype(np.uint8))
        elif year < 1980:
            photo = Image.fromarray(np.clip(np.asarray(photo, float) * (1.06, 0.98, 0.82) + (14, 8, 0), 0, 255).astype(np.uint8))
        x0, y0 = 256 * (i % 4), 256 * (i // 4)
        sheet.paste(photo, (x0 + 10, y0 + 10))
        d = ImageDraw.Draw(sheet)
        centred(d, x0 + 128, y0 + 186, str(year), font(48, 'georgiab'), (40, 30, 20), 230)
    sheet.save(saved)
    return sheet


p.texture('ar_classes', class_photos())


# ---- the light of the two rooms
def light(q, n):
    """The front room is bright. The growing room is dim, with red pools under its lamps and one warm lamp over the sorting table."""
    height = 0.82 + 0.18 * min(1.0, max(0.0, min(q[2] - F, C - q[2] + 0.25) / 0.6))
    if q[0] > PART + 0.04:
        return tuple(x * height for x in (152, 138, 116)), tuple(x * height for x in (118, 98, 72))
    colour = np.array((54.0, 49.0, 52.0))
    for lamps, hue, reach in ((RED_LAMPS, (150, 34, 20), 1.0), ([TABLE_LAMP], (130, 104, 68), 0.95)):
        for at in lamps:
            away = np.asarray(at) - q
            d = np.linalg.norm(away)
            facing = 0.45 + 0.55 * max(0.0, float(n @ away) / (d + 1e-6))
            colour += np.array(hue) * facing / (1 + (d / reach) ** 2)
    colour *= height
    return tuple(colour), tuple(colour * 0.9)


# ---- walls, floors and ceilings
shell = Mesh(light)


def wall(axis, at, start, end, normal, layers, holes=()):
    """A wall face at `at` on the other axis, from start to end along `axis`. layers: (low, high, texture, rate).
    holes: (from, to, low, high)."""
    stops = sorted({start, end} | {x for h in holes for x in h[:2] if start < x < end})
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for low, high, texture, rate in layers:
            for z0, z1 in ([(low, high)] if not hole else [(low, min(high, hole[2])), (max(low, hole[3]), high)]):
                if z1 - z0 > 0.005:
                    a = (s, at, z1) if axis == 0 else (at, s, z1)
                    across = (e - s, 0, 0) if axis == 0 else (0, e - s, 0)
                    shell.surface(a, across, (0, 0, z0 - z1), normal, texture, rate, solid=True, v0=(high - z1) * rate)


BRIGHT = ((F, F + 0.11, 'ah_skrtmorebroon', 1.0), (F + 0.11, F + 0.95, 'mp_diner_woodwall', 0.8), (F + 0.95, F + 1.0, 'ah_rywood', 1.0),
          (F + 1.0, C, 'ah_wpaper6', 0.8))
DARK = ((F, C, 'ar_barn', 0.8),)
window_hole = {q[0]: (*q[5], SILL, HEAD) for q in REAL_WINDOWS}
inner_hole = (*INNER_DOOR, F - 1, DOOR_TOP)

wall(0, FRONT, LEFT, PART, (0, 1, 0), DARK)
wall(0, BACK, LEFT, PART, (0, -1, 0), DARK)
wall(1, LEFT, FRONT, BACK, (1, 0, 0), DARK)
wall(1, PART, FRONT, BACK, (-1, 0, 0), DARK, [inner_hole])
wall(1, EAST, FRONT, BACK, (1, 0, 0), BRIGHT, [inner_hole])
wall(0, FRONT, EAST, RIGHT, (0, 1, 0), BRIGHT, [(*STREET_DOOR, F - 1, DOOR_TOP)])
wall(0, BACK, EAST, RIGHT, (0, -1, 0), BRIGHT, [window_hole['back window']])
wall(1, RIGHT, FRONT, BACK, (-1, 0, 0), BRIGHT, [window_hole['gable window']])

for x0, x1, floor_texture, rate, ceiling in ((LEFT, PART, 'des_dustconc', 0.45, 'ar_barn'), (EAST, RIGHT, 'mp_apt1_roomfloor', 0.6, 'mp_apt1_ceiling')):
    shell.surface((x0, BACK, F), (x1 - x0, 0, 0), (0, FRONT - BACK, 0), (0, 0, 1), floor_texture, rate, solid=True)
    shell.surface((x0, FRONT, C), (x1 - x0, 0, 0), (0, BACK - FRONT, 0), (0, 0, -1), ceiling, 0.45)
    for x in np.arange(x0 + 1.3, x1 - 0.5, 1.75):
        shell.box((x - 0.07, FRONT, C - 0.12), (x + 0.07, BACK, C), 'ah_rywood', faces='xXz')

# the doorway in the partition, with a wooden frame on both sides
s, e = INNER_DOOR
shell.quad([(PART, s, F), (EAST, s, F), (EAST, e, F), (PART, e, F)], 'ah_rywood', [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], (0, 0, 1), True)
for value, facing in ((s, 1), (e, -1)):
    shell.quad([(PART, value, F), (EAST, value, F), (EAST, value, DOOR_TOP), (PART, value, DOOR_TOP)], 'ah_rywood',
               [(0, 1), (0.1, 1), (0.1, 0), (0, 0)], (0, facing, 0), True)
shell.quad([(PART, s, DOOR_TOP), (EAST, s, DOOR_TOP), (EAST, e, DOOR_TOP), (PART, e, DOOR_TOP)], 'ah_rywood',
           [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], (0, 0, -1))
for x0, x1 in ((PART - 0.015, PART), (EAST, EAST + 0.015)):
    for y0, y1, z0, z1 in ((s - 0.07, s, F, DOOR_TOP + 0.07), (e, e + 0.07, F, DOOR_TOP + 0.07), (s, e, DOOR_TOP, DOOR_TOP + 0.07)):
        shell.box((x0, y0, z0), (x1, y1, z1), 'ah_rywood')

# The street door is smaller than the painted one. Iron closes the difference, inside the depth of the old frame.
PAINTED_DOOR = (1.80, 2.88, -1.93, 0.46)
for x0, x1, z0, z1 in ((PAINTED_DOOR[0], STREET_DOOR[0], F, PAINTED_DOOR[3]), (STREET_DOOR[1], PAINTED_DOOR[1], F, PAINTED_DOOR[3]),
                       (STREET_DOOR[0], STREET_DOOR[1], DOOR_TOP, PAINTED_DOOR[3])):
    shell.box((x0, -2.7702, z0), (x1, FRONT + 0.004, z1), 'ar_iron', solid=True, faces='xXyYz')
shell.quad([(STREET_DOOR[0], -2.77, F), (STREET_DOOR[1], -2.77, F), (STREET_DOOR[1], FRONT, F), (STREET_DOOR[0], FRONT, F)], 'des_dustconc',
           [(0, 0.2), (1, 0.2), (1, 0), (0, 0)], (0, 0, 1), True)

# ---- the two real windows: the sides through the wall, a frame and the pane
panes = Mesh(light)
glass = np.array(txd.image(building.archive, 'des_hooswin1', 512))
glass[..., 3] = 255
for x0, x1 in ((34, 249), (272, 475)):
    glass[36:479, x0:x1, 3] = 45
    glass[36:479, x0:x1, :3] = (178, 196, 204)
p.texture('ar_pane', Image.fromarray(glass, 'RGBA'), plain=True)

for name, axis, outer, at, inner, (s, e) in REAL_WINDOWS:
    swap = (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))
    panes.quad([swap((at, s, SILL)), swap((at, e, SILL)), swap((at, e, HEAD)), swap((at, s, HEAD))], 'ar_pane',
               [(0, 1), (1, 1), (1, 0), (0, 0)], swap((1, 0, 0)), True, glow=(200, 200, 200))
    for value, side in ((s, 1), (e, -1)):
        shell.quad([swap(q) for q in ((inner, value, SILL), (at, value, SILL), (at, value, HEAD), (inner, value, HEAD))], 'ah_rywood',
                   [(0, 1), (0.2, 1), (0.2, 0), (0, 0)], swap((0, side, 0)), True)
    for z, side in ((SILL, 1), (HEAD, -1)):
        shell.quad([swap(q) for q in ((inner, s, z), (at, s, z), (at, e, z), (inner, e, z))], 'ar_wood', [(0, 0), (0.2, 0), (0.2, 1), (0, 1)], (0, 0, side), True)
    for u0, u1, v0, v1 in ((s - 0.05, s, SILL - 0.05, HEAD + 0.05), (e, e + 0.05, SILL - 0.05, HEAD + 0.05), (s, e, HEAD, HEAD + 0.05),
                           (s, e, SILL - 0.05, SILL)):
        a, b = swap((inner, u0, v0)), swap((inner - 0.02, u1, v1))
        shell.box(np.minimum(a, b), np.maximum(a, b), 'ah_rywood')

# ---- the windows of the growing room from inside: a wooden frame and black sacking over the blind
p.texture('ar_sacking', paint((112, 94, 66), grain=16, draw=lambda d: [d.line((x, 0, x + 5 * (x % 3) - 5, 127), fill=(94, 78, 54), width=4) for x in range(6, 128, 19)]),
          plain=True)
for axis, inner, s, e in BLINDS:
    into = -1 if inner > 0 else 1
    at = lambda u, depth, z: (u, inner + into * depth, z) if axis == 1 else (inner + into * depth, u, z)
    normal = (0, into, 0) if axis == 1 else (into, 0, 0)
    for u0, u1, v0, v1 in ((s - 0.06, s, SILL - 0.06, HEAD + 0.06), (e, e + 0.06, SILL - 0.06, HEAD + 0.06), (s, e, HEAD, HEAD + 0.06), (s, e, SILL - 0.06, SILL)):
        a, b = at(u0, 0, v0), at(u1, 0.035, v1)
        shell.box(np.minimum(a, b), np.maximum(a, b), 'ah_rywood')
    shell.quad([at(s, 0.012, SILL), at(e, 0.012, SILL), at(e, 0.012, HEAD), at(s, 0.012, HEAD)], 'ar_sacking', [(0, 1), (1, 1), (1, 0), (0, 0)], normal)

# ---- the growing room
grow = Mesh(light)      # shelves and furniture
crop = Mesh(light)      # the mushrooms that are real shapes
rows = Mesh(light)      # the pictures of mushrooms along the beds, see-through around them
rng = np.random.default_rng(12)


def bed_front(x0, x1, y, z, kind, side):
    """A row of mushrooms along a bed, as a picture, and a few real ones in front of it."""
    for x in np.arange(x0, x1 - 0.05, 1.1):
        end = min(x + 1.1, x1)
        rows.quad([(x, y, z), (end, y, z), (end, y, z + 0.15), (x, y, z + 0.15)], 'ar_row_' + kind,
                  [(0, 1), ((end - x) / 1.1, 1), ((end - x) / 1.1, 0), (0, 0)], (0, side, 0))


for n, (x0, y0, x1, y1, sides) in enumerate(SHELVES):
    for x in np.linspace(x0, x1 - 0.07, 4):
        for y in (y0, y1 - 0.07):
            grow.box((x, y, F), (x + 0.07, y + 0.07, F + 2.12), 'ah_rywood', faces='xXyY')
    grow.boxes.append(((x0, y0, F), (x1, y1, F + 1.9)))
    for level, z in enumerate(LEVELS):
        kind = 'brown' if (n + level) % 3 == 1 else 'white'
        grow.box((x0, y0 + 0.01, z), (x1, y1 - 0.01, z + 0.12), 'ar_wood', faces='xXyYz')
        a, b = y0 + 0.01, y1 - 0.01  # the earth closes the tray up to its sides
        for x in np.arange(x0, x1 - 0.05, 1.1):
            end = min(x + 1.1, x1)
            grow.quad([(x, a, z + 0.12), (end, a, z + 0.12), (end, b, z + 0.12), (x, b, z + 0.12)], 'ar_top_' + kind,
                      [(0, 1), ((end - x) / 1.1, 1), ((end - x) / 1.1, 0), (0, 0)], (0, 0, 1))
        for side in sides:
            front = y0 + 0.07 if side < 0 else y1 - 0.07
            bed_front(x0 + 0.08, x1 - 0.08, front - side * 0.04, z + 0.118, kind, side)
            edge = y0 + 0.055 if side < 0 else y1 - 0.055
            for k in range(3):
                x = x0 + 0.35 + (x1 - x0 - 0.7) * (k + rng.uniform(0.1, 0.9)) / 3
                for j in range(3):
                    crop.mushroom(x + 0.055 * (j - 1) + rng.uniform(-0.01, 0.01), edge + rng.uniform(-0.012, 0.012), z + 0.12,
                                  0.03 + 0.012 * (j == 1) + rng.uniform(-0.004, 0.006), 'ar_white' if kind == 'white' else 'ar_brown', rng.uniform(-0.3, 0.3))
    # a water pipe above each side where people walk, with drops under it, and the thermometer of the row
    for side in sides:
        y = y0 - 0.02 if side < 0 else y1 + 0.02
        grow.turned((x0, y, F + 2.06), ((0.022, 0), (0.022, x1 - x0)), 'ar_pipe', 6, along=0)
        for x in np.arange(x0 + 0.33, x1 - 0.2, 0.71):
            grow.turned((x, y, F + 2.06 - 0.05 - rng.uniform(0, 0.008)), ((0.001, 0), (0.007, 0.012), (0.001, 0.03)), 'ar_drop', 4, caps=(False, False))
    side = sides[0]
    face = (y0 - 0.012) if side < 0 else (y1 + 0.012)
    post = np.linspace(x0, x1 - 0.07, 4)[2] + 0.035
    grow.panel((post, face, F + 1.33), (0, side, 0), 0.085, 0.30, 'ar_thermo', glow=(175, 135, 120))
# the pipe that brings the water, along the gable wall and into the floor
grow.turned((LEFT + 0.06, -2.04, F + 2.06), ((0.022, 0), (0.022, 4.06)), 'ar_pipe', 6, along=1)
grow.turned((LEFT + 0.06, -2.04, F), ((0.022, 0), (0.022, 2.06)), 'ar_pipe', 6)
grow.turned((LEFT + 0.10, -2.04, F + 1.1), ((0.06, 0), (0.06, 0.025)), 'ar_shade', 8, along=0)

# red lamps: an iron shade on a short rod, with a red bulb that is bright at any hour
for x, y, z in RED_LAMPS:
    grow.turned((x, y, z + 0.14), ((0.008, 0), (0.008, C - z - 0.14)), 'ar_iron', 4, caps=(False, False))
    grow.turned((x, y, z + 0.04), ((0.13, 0), (0.035, 0.10)), 'ar_shade', 8, caps=(False, True), inside=True)
    grow.turned((x, y, z - 0.02), ((0.001, 0), (0.042, 0.035), (0.03, 0.09)), 'ar_red', 8, caps=(False, False), glow=(255, 225, 215))
x, y, z = TABLE_LAMP
grow.turned((x, y, z + 0.14), ((0.008, 0), (0.008, C - z - 0.14)), 'ar_iron', 4, caps=(False, False))
grow.turned((x, y, z + 0.02), ((0.19, 0), (0.05, 0.13)), 'ar_iron', 10, caps=(False, True), inside=True)
grow.turned((x, y, z), ((0.001, 0), (0.05, 0.03), (0.03, 0.08)), 'ar_enamel', 8, caps=(False, False), glow=(255, 236, 190))


def basket(x, y, z, r, full, kind='ar_white'):
    crop.turned((x, y, z), ((r * 0.72, 0), (r, r * 0.75), (r * 1.04, r * 0.85), (r * 0.97, r * 0.82)), 'ar_wicker', 10, caps=(True, False), around=3)
    crop.turned((x, y, z), ((0.001, 0.01), (r * 0.69, 0.01), (r * 0.97, r * 0.82)), 'ar_wicker', 10, caps=(False, False), around=3, inside=True)
    for i in range(5):  # the handle
        a0, a1 = math.pi * i / 5, math.pi * (i + 1) / 5
        q = lambda a, w: (x + r * math.cos(a) * (1 - w), y, z + r * 0.8 + r * math.sin(a) * (0.95 - w))
        for facing in (1, -1):
            crop.quad([q(a0, 0), q(a1, 0), q(a1, 0.12), q(a0, 0.12)], 'ar_wicker', [(0, 0), (1, 0), (1, 0.2), (0, 0.2)], (0, facing, 0))
    if full:
        crop.quad([(x + r * 0.92 * math.cos(a), y + r * 0.92 * math.sin(a), z + r * 0.62) for a in np.arange(10) * math.pi / 5], 'ar_top_white',
                  [(0.3 + 0.1 * math.cos(a), 0.5 + 0.4 * math.sin(a)) for a in np.arange(10) * math.pi / 5], (0, 0, 1))
        for i in range(6):
            a = i * 1.05
            crop.mushroom(x + r * 0.55 * math.cos(a) * (i > 0), y + r * 0.55 * math.sin(a) * (i > 0), z + r * 0.6, r * 0.24, kind, 0.2)


# the sorting table with scales and paper bags, below the blackboard
TX0, TY0, TX1, TY1 = 0.80, 0.86, PART - 0.02, 2.34
grow.box((TX0, TY0, F + 0.80), (TX1, TY1, F + 0.86), 'ar_wood')
for x in (TX0 + 0.03, TX1 - 0.09):
    for y in (TY0 + 0.03, TY1 - 0.09):
        grow.box((x, y, F), (x + 0.06, y + 0.06, F + 0.80), 'ah_rywood', faces='xXyY')
grow.boxes.append(((TX0, TY0, F), (TX1, TY1, F + 0.87)))
T = F + 0.86
grow.box((1.04, 1.30, T), (1.26, 1.56, T + 0.07), 'ar_shade')
grow.box((1.12, 1.39, T + 0.07), (1.18, 1.47, T + 0.20), 'ar_shade', faces='xXyY')
grow.turned((1.15, 1.43, T + 0.20), ((0.05, 0), (0.15, 0.035), (0.16, 0.045)), 'ar_brass', 10, caps=(False, True))
grow.panel((1.035, 1.43, T + 0.11), (-1, 0, 0), 0.13, 0.13, 'ar_scale')
for i in range(5):
    crop.mushroom(1.15 + 0.07 * math.cos(i * 1.3), 1.43 + 0.07 * math.sin(i * 1.3), T + 0.245, 0.034, 'ar_brown', 0.25)


def bag(x, y, z, labelled):
    grow.box((x - 0.055, y - 0.07, z), (x + 0.055, y + 0.07, z + 0.19), 'ar_paper', faces='xXyY')
    grow.box((x - 0.028, y - 0.07, z + 0.19), (x + 0.028, y + 0.07, z + 0.23), 'ar_paper', faces='xXyYZ')
    for side in (-1, 1):
        grow.quad([(x + side * 0.055, y - 0.07, z + 0.19), (x + side * 0.055, y + 0.07, z + 0.19), (x + side * 0.028, y + 0.07, z + 0.20),
                   (x + side * 0.028, y - 0.07, z + 0.20)], 'ar_paper', [(0, 0), (1, 0), (1, 1), (0, 1)], (side * 0.3, 0, 1))
    if labelled:
        grow.panel((x - 0.056, y, z + 0.095), (-1, 0, 0), 0.115, 0.115, 'ar_bagword')


for x, y, labelled in ((1.06, 1.80, True), (1.21, 1.98, True), (1.02, 2.13, True)):
    bag(x, y, T, labelled)
for i in range(4):  # folded bags, not yet filled
    grow.box((0.96, 0.95, T + 0.006 * i), (1.16, 1.13, T + 0.006 * i + 0.005), 'ar_paper', faces='xXyYZ')
grow.panel((PART - 0.012, 1.60, F + 1.62), (-1, 0, 0), 1.44, 0.90, 'ar_board', glow=(150, 140, 125))
grow.box((PART - 0.07, 0.95, F + 1.13), (PART, 2.25, F + 1.155), 'ah_rywood')
grow.box((PART - 0.055, 1.15, F + 1.155), (PART - 0.035, 1.24, F + 1.17), 'ar_enamel')  # chalk


def desk(x, y):
    """An old school desk with iron legs, now a potting table. The pupil's side is at +y."""
    top = F + 0.74
    grow.box((x - 0.34, y - 0.24, top - 0.05), (x + 0.34, y + 0.24, top), 'ar_wood')
    grow.box((x - 0.31, y - 0.20, top - 0.20), (x + 0.31, y + 0.20, top - 0.18), 'ah_rywood')
    for dx in (-0.31, 0.27):
        grow.box((x + dx, y - 0.22, F), (x + dx + 0.04, y - 0.18, top - 0.05), 'ar_iron', faces='xXyY')
        grow.box((x + dx, y + 0.18, F), (x + dx + 0.04, y + 0.22, top - 0.05), 'ar_iron', faces='xXyY')
        grow.box((x + dx, y - 0.18, F + 0.14), (x + dx + 0.04, y + 0.18, F + 0.17), 'ar_iron', faces='xXzZ')
    grow.turned((x + 0.26, y - 0.17, top), ((0.028, 0), (0.028, 0.006)), 'ar_iron', 8)  # the hole for the ink
    grow.boxes.append(((x - 0.34, y - 0.24, F), (x + 0.34, y + 0.24, top)))
    return top


for x, y, k in ((-0.25, -1.95, 0), (0.62, -1.95, 1)):
    top = desk(x, y)
    crop.turned((x - 0.14, y - 0.02, top), ((0.15, 0), (0.11, 0.05), (0.05, 0.095), (0.001, 0.11)), 'ar_soil', 9, caps=(False, False))
    for i in range(2 + k):
        px, py = x + 0.07 + 0.11 * (i % 2), y - 0.08 + 0.13 * (i // 2) + 0.05 * (i % 2)
        crop.turned((px, py, top), ((0.038, 0), (0.055, 0.085)), 'ar_terra', 8, caps=(True, False), inside=True)
        crop.turned((px, py, top + 0.07), ((0.05, 0), (0.001, 0.012)), 'ar_soil', 8, caps=(False, False))
        if i % 2 == 0:
            crop.mushroom(px, py, top + 0.075, 0.028, 'ar_white')
    crop.box((x - 0.05, y + 0.13, top), (x + 0.11, y + 0.16, top + 0.018), 'ar_bark')  # a trowel
    crop.box((x + 0.11, y + 0.118, top), (x + 0.22, y + 0.172, top + 0.006), 'ar_pipe')
# empty baskets and full ones by the front shelf
basket(-0.62, -2.34, F, 0.21, True, 'ar_brown')
basket(0.14, -2.38, F, 0.19, True)
basket(LEFT + 0.30, 1.55, F, 0.22, True)
basket(LEFT + 0.30, -1.45, F, 0.2, True, 'ar_brown')
grow.boxes += [((-0.85, -2.60, F), (-0.38, -2.11, F + 0.45)), ((-0.07, -2.62, F), (0.35, -2.2, F + 0.3))]

# the trolley on its narrow rail, in the back aisle
RAIL = 1.70
for y in (RAIL - 0.17, RAIL + 0.17):
    grow.box((LEFT + 0.1, y - 0.015, F), (0.25, y + 0.015, F + 0.03), 'ar_iron', faces='xXyYZ')
for x in np.arange(LEFT + 0.25, 0.25, 0.45):
    grow.box((x, RAIL - 0.23, F), (x + 0.07, RAIL + 0.23, F + 0.012), 'ar_bark', faces='xXyYZ')
CART = -3.10
for x in (CART - 0.32, CART + 0.32):
    for y in (RAIL - 0.17, RAIL + 0.17):
        grow.turned((x, y - 0.02, F + 0.10), ((0.07, 0), (0.07, 0.04)), 'ar_iron', 10, along=1)
    for y in (RAIL - 0.22, RAIL + 0.19):
        grow.box((x - 0.015, y, F + 0.10), (x + 0.015, y + 0.03, F + 0.86), 'ar_pipe', faces='xXyYZ')
for z, kind in ((F + 0.20, 'white'), (F + 0.62, 'brown')):
    grow.box((CART - 0.45, RAIL - 0.23, z), (CART + 0.45, RAIL + 0.23, z + 0.09), 'ar_wood', faces='xXyYz')
    grow.quad([(CART - 0.44, RAIL - 0.22, z + 0.075), (CART + 0.44, RAIL - 0.22, z + 0.075), (CART + 0.44, RAIL + 0.22, z + 0.075),
               (CART - 0.44, RAIL + 0.22, z + 0.075)], 'ar_top_' + kind, [(0, 1), (0.8, 1), (0.8, 0), (0, 0)], (0, 0, 1))
    for i in range(7):
        crop.mushroom(CART - 0.36 + 0.12 * i, RAIL - 0.17 + 0.05 * (i % 3), z + 0.075, 0.032, 'ar_white' if kind == 'white' else 'ar_brown', 0.3)
grow.box((CART + 0.335, RAIL - 0.22, F + 0.86), (CART + 0.365, RAIL + 0.22, F + 0.89), 'ar_pipe')
grow.boxes.append(((CART - 0.45, RAIL - 0.23, F), (CART + 0.45, RAIL + 0.23, F + 0.75)))

# the globe at the end of the room, on a stool, with a mushroom on its north pole
GX, GY = LEFT + 0.33, 0.0
grow.turned((GX, GY, F + 0.62), ((0.21, 0), (0.21, 0.05)), 'ar_wood', 12)
for dx, dy in ((-0.12, -0.12), (0.09, -0.12), (-0.12, 0.09), (0.09, 0.09)):
    grow.box((GX + dx, GY + dy, F), (GX + dx + 0.035, GY + dy + 0.035, F + 0.62), 'ah_rywood', faces='xXyY')
grow.turned((GX, GY, F + 0.67), ((0.10, 0), (0.025, 0.035), (0.018, 0.09)), 'ar_brass', 10)
R, gz = 0.17, F + 0.93
grow.turned((GX, GY, gz), [(R * math.cos(a), R * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 9)], 'ar_globe', 14, caps=(False, False))
crop.mushroom(GX, GY, gz + R - 0.008, 0.075, 'ar_brown', 0.25)
grow.boxes.append(((GX - 0.22, GY - 0.22, F), (GX + 0.22, GY + 0.22, F + 1.1)))

# ---- the front room
room = Mesh(light)
# the class photos on the front wall, behind one of the chairs: frame and print
for i in range(16):
    x, z = 3.32 + 0.52 * (3 - i % 4), F + 2.34 - 0.36 * (i // 4)  # +x is on the left from inside
    room.box((x - 0.23, FRONT, z - 0.172), (x + 0.23, FRONT + 0.018, z + 0.172), 'ah_rywood', faces='xXYzZ')
    c = [(x - 0.215, FRONT + 0.02, z + 0.158), (x + 0.215, FRONT + 0.02, z + 0.158), (x + 0.215, FRONT + 0.02, z - 0.158), (x - 0.215, FRONT + 0.02, z - 0.158)]
    u, v = 0.25 * (i % 4), 0.25 * (i // 4)
    # Seen from the room, +x is on the left.
    room.quad(c, 'ar_classes', [(u + 0.25, v), (u, v), (u, v + 0.25), (u + 0.25, v + 0.25)], (0, 1, 0))
# the board of letters on the partition, and the essay beside it
room.panel((EAST + 0.02, 1.45, F + 1.48), (1, 0, 0), 1.16, 0.87, 'ar_letters')
room.panel((EAST + 0.022, 2.33, F + 1.28), (1, 0, 0), 0.22, 0.31, 'ar_essay', tilt=-4)
# a writing table under the back window
room.box((1.68, 2.12, F + 0.70), (2.55, BACK - 0.02, F + 0.74), 'ar_wood')
for x in (1.71, 2.47):
    for y in (2.15, BACK - 0.09):
        room.box((x, y, F), (x + 0.05, y + 0.05, F + 0.70), 'ah_rywood', faces='xXyY')
room.boxes.append(((1.68, 2.12, F), (2.55, BACK, F + 0.75)))
for k in range(5):
    room.box((2.20 + 0.006 * (k % 2), 2.22, F + 0.74 + 0.008 * k), (2.45, 2.42, F + 0.746 + 0.008 * k), 'ar_enamel', faces='xXyYZ')
room.turned((1.95, 2.33, F + 0.74), ((0.036, 0), (0.041, 0.09)), 'ar_shade', 10)
room.turned((2.06, 2.50, F + 0.74), ((0.04, 0), (0.04, 0.10)), 'ar_brass', 10)
for dx in (-0.015, 0.012):
    room.box((2.06 + dx, 2.49, F + 0.84), (2.06 + dx + 0.008, 2.50, F + 0.95), 'ar_bark')

# the stove in the corner, with its pipe, a kettle and firewood
SX, SY = 4.90, 2.20
for dx in (-0.27, 0.21):
    for dy in (-0.22, 0.16):
        room.box((SX + dx, SY + dy, F), (SX + dx + 0.06, SY + dy + 0.06, F + 0.16), 'ar_iron', faces='xXyY')
room.box((SX - 0.31, SY - 0.26, F + 0.16), (SX + 0.31, SY + 0.26, F + 0.72), 'ar_iron')
room.box((SX - 0.36, SY - 0.31, F + 0.72), (SX + 0.36, SY + 0.31, F + 0.78), 'ar_iron')
room.box((SX - 0.21, SY - 0.28, F + 0.26), (SX + 0.21, SY - 0.26, F + 0.60), 'ar_pipe', faces='xXyzZ')
for i in range(5):  # the fire behind the bars
    room.box((SX - 0.15 + 0.065 * i, SY - 0.285, F + 0.32), (SX - 0.11 + 0.065 * i, SY - 0.28, F + 0.52), 'ar_red', faces='y', glow=(255, 190, 90))
room.turned((SX + 0.10, SY + 0.06, F + 0.78), ((0.075, 0), (0.075, C - F - 0.78)), 'ar_iron', 10, caps=(False, False))
KETTLE = np.array((SX - 0.17, SY - 0.08, F + 0.78))
room.turned(KETTLE, ((0.09, 0), (0.115, 0.04), (0.10, 0.13), (0.035, 0.17)), 'ar_enamel', 10)
room.turned(KETTLE, ((0.04, 0.165), (0.04, 0.18), (0.015, 0.185), (0.02, 0.205)), 'ar_iron', 8)          # the lid and its knob
way = np.array((-0.86, 0.51, 0.0))                                                                   # to where the spout points
room.bar(KETTLE + way * 0.09 + (0, 0, 0.05), KETTLE + way * 0.17 + (0, 0, 0.11), 0.03, 0.018, 'ar_enamel')
room.bar(KETTLE + way * 0.17 + (0, 0, 0.11), KETTLE + way * 0.20 + (0, 0, 0.175), 0.018, 0.012, 'ar_enamel')
arch = [KETTLE + way * u + (0, 0, h) for u, h in ((-0.09, 0.12), (-0.085, 0.215), (-0.04, 0.265), (0.04, 0.265), (0.085, 0.215),
                                                   (0.09, 0.12))]
for a, b in zip(arch, arch[1:]):
    room.bar(a, b, 0.012, 0.012, 'ar_iron', 5)
room.boxes.append(((SX - 0.37, SY - 0.32, F), (SX + 0.37, BACK, F + 0.85)))
for row, count in enumerate((3, 2, 1)):
    for i in range(count):
        room.turned((RIGHT - 0.44, SY - 0.75 - 0.12 * i - 0.06 * row, F + 0.056 + 0.1 * row), ((0.056, 0), (0.056, 0.42)), 'ar_bark', 7, along=0)
room.boxes.append(((RIGHT - 0.45, SY - 1.1, F), (RIGHT, SY - 0.68, F + 0.3)))

# the small table between the chairs, with the radio and the card beside it
TB = (4.98, -0.68)
room.turned((*TB, F + 0.55), ((0.27, 0), (0.27, 0.035)), 'ar_wood', 14)
room.turned((*TB, F), ((0.17, 0), (0.035, 0.05), (0.03, 0.55)), 'ah_rywood', 10)
room.boxes.append(((TB[0] - 0.24, TB[1] - 0.24, F), (TB[0] + 0.24, TB[1] + 0.24, F + 0.6)))
Z = F + 0.585
room.box((TB[0] - 0.02, TB[1] - 0.12, Z), (TB[0] + 0.14, TB[1] + 0.22, Z + 0.19), 'ah_rywood', faces='XyYzZ')
room.panel((TB[0] - 0.022, TB[1] + 0.05, Z + 0.095), (-1, 0, 0), 0.34, 0.19, 'ar_radio')
room.box((TB[0] + 0.05, TB[1] + 0.20, Z + 0.19), (TB[0] + 0.056, TB[1] + 0.206, Z + 0.55), 'ar_pipe', faces='xXyYZ')  # the aerial
room.panel((TB[0] - 0.15, TB[1] - 0.14, Z + 0.047), (-1, -0.45, 0) / np.linalg.norm((-1, -0.45, 0)), 0.15, 0.094, 'ar_wish')
# the rug
room.quad([(3.35, -1.55, F + 0.008), (4.9, -1.55, F + 0.008), (4.9, 0.25, F + 0.008), (3.35, 0.25, F + 0.008)], 'ar_rug',
          [(0, 0), (0, 1), (1, 1), (1, 0)], (0, 0, 1))


# ---- furniture of the game
def turn(degrees):
    a = math.radians(degrees)
    return np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))


def stand(number, x, y, degrees=0, z=F):
    """A model of the game, turned counter-clockwise, with the middle of its outline at (x, y) and its underside at z."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), turn(degrees) @ building.rows, number=number)
    v = np.vstack([q.v for q in thing.parts]) @ turn(degrees)
    thing.position = p.world(np.array((x, y, z)) - (*((v.min(0) + v.max(0))[:2] / 2), v.min(0)[2]))[0]
    p.room.append(thing)
    return thing


def make_solid(thing):
    v = building.local(np.vstack([thing.world(q.v) for q in thing.parts]))
    room.boxes.append((tuple(v.min(0)), tuple(v.max(0))))


CHAIR_A, CHAIR_B = (4.12, -1.65), (4.12, 0.42)
make_solid(stand(1735, *CHAIR_A, 180))        # looks to +y, at the other chair
make_solid(stand(1735, *CHAIR_B, 0))          # looks to -y
make_solid(stand(1742, 3.45, BACK - 0.20, 0))  # the bookshelf

# ---- our models
p.make([shell.part('farm')], (0, 0, 0), shell.collision(), name='ar_mush_shell')
p.make([grow.part('farm')], (0, 0, 0), grow.collision(), name='ar_mush_grow')
p.make([crop.part('farm')], (0, 0, 0), name='ar_mush_crop')
p.make([room.part('farm')], (0, 0, 0), room.collision(), name='ar_mush_room')
for name, mesh, collision in (('ar_mush_rows', rows, None), ('ar_mush_glass', panes, panes.collision())):
    thing = p.make([mesh.part('farm')], (0, 0, 0), collision, name=name)
    thing.flags = 0x4 | 0x200000  # see-through, drawn last and from both sides

# the sign on the outer wall, beside the door
sign = Mesh(lambda q, n: ((190, 185, 170), (80, 76, 70)))
sign.box((0.02, -2.81, F + 1.02), (1.42, -2.775, F + 1.74), 'ar_wood', faces='xXyzZ')
sign.panel((0.72, -2.812, F + 1.38), (0, -1, 0), 1.34, 0.66, 'ar_sign')
p.wall_sign([sign.part('farm')], (0, 0, 0), name='ar_mush_sign')

# ---- doors
front_door = p.door('worn', (STREET_DOOR[1] + 0.03, -2.68, F), 180, (-95, 95))
inner_door = p.door('dark', (PART + 0.05, INNER_DOOR[0] - 0.03, F), 90, (-95, 95))

# ---- the building: its front doorway, the two real windows, and the space inside
PAINTED = ('trail_door', 'des_hooswin1')


def in_box(q, i, low, high):
    middle = q.v[q.t[i]].mean(0)
    return ((middle > np.array(low)) & (middle < np.array(high))).all()


STREET = ((PAINTED_DOOR[0], -2.775, F - 0.02), (PAINTED_DOOR[1], FRONT, PAINTED_DOOR[3]))
HOLES = [((s, a, SILL), (e, b, HEAD)) if axis == 1 else ((a, s, SILL), (b, e, HEAD))
         for _, axis, outer, at, inner, (s, e) in REAL_WINDOWS for a, b in [sorted((inner, at))]]
GONE = [((PAINTED_DOOR[0] - 0.05, -2.8, -2.0), (PAINTED_DOOR[1] + 0.05, -2.5, 0.5))] + [
    ((s - 0.05, 2.6, SILL - 0.05), (e + 0.05, 2.75, HEAD + 0.05)) if axis == 1 else ((5.35, s - 0.05, SILL - 0.05), (5.5, e + 0.05, HEAD + 0.05))
    for _, axis, _, _, _, (s, e) in REAL_WINDOWS]
INSIDE = ((LEFT - 0.012, FRONT - 0.012, F - 0.1), (RIGHT + 0.012, BACK + 0.012, C + 0.012))
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if not (q.texture(i) in PAINTED and any(in_box(q, i, *box) for box in GONE))])
    for low, high in [INSIDE, STREET] + HOLES:
        q = cut.part(q, low, high)
    parts.append(q)
solid = building.collision
for low, high in [((INSIDE[0][0], INSIDE[0][1], F - 0.04), INSIDE[1]),
                  ((STREET_DOOR[0] - 0.02, -2.9, F - 0.02), (STREET_DOOR[1] + 0.02, FRONT, DOOR_TOP + 0.02))] + HOLES:
    solid = cut.collision(solid, low, high)

# The model is used many times on the map. This placement gets a copy with its own number, and the map puts the copy here.
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_mush_shed')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))
assets.models()[ours.number] = (ours.name, ours.archive) + tuple(assets.models()[building.number][2:])

p.explain('des_hooswin1 is still painted glass', 'these windows show closed blinds, and behind them is the dark growing room with sacking over each one')

# ---- Open San Andreas
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))


def turned_box(x0, y0, x1, y1):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    z = building.position[2]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, z + F - 0.2,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, z + C + 0.2)


p.ini = '''[Indoor.MushroomFarm]
Box=%s
Rotation=%.2f
NameText=Mushroom Farm
Sky=4
Windows=1
''' % (turned_box(LEFT, FRONT, RIGHT, BACK), ANGLE % 180)

# ---- the two teachers. She reads and pots, he waters and weighs.
h = life.Home(p)
for name, x, y in (('street', 2.34, -4.6), ('door', 2.34, -1.9), ('hall', 2.34, 0.0), ('by the chairs', 3.25, -0.45),
                   ('writing', 2.25, 1.6), ('passage', 0.55, 0.05), ('desks', 0.2, -0.95), ('table', 0.3, 1.0),
                   ('cross', -0.65, 0.4), ('front aisle', -0.8, -1.15), ('front far', -4.6, -1.15), ('back aisle', -0.8, 0.95),
                   ('back far', -4.6, 0.95)):
    h.point(name, x, y, F)
h.link('street', 'door', 'hall', 'by the chairs')
h.link('hall', 'writing')
h.link('hall', 'passage', 'cross', 'front aisle', 'front far')
h.link('passage', 'desks', 'front aisle')
h.link('passage', 'table', 'back aisle', 'back far')
h.link('cross', 'back aisle')
# The seat of the armchair is 0.45 m high.
h.spot('her chair', 'by the chairs', CHAIR_A, (0, 1), 'sit', F, up=0.08)
h.spot('his chair', 'by the chairs', CHAIR_B, (0, -1), 'sit', F, up=0.08)
h.spot('potting', 'desks', (-0.25, -1.45), (0, -1), 'stand', F)
h.spot('weighing', 'table', (0.48, 1.45), (1, 0), 'stand', F)
h.spot('mushrooms in front', 'front far', (-3.2, -1.55), (0, -1), 'look', F)
h.spot('mushrooms at the back', 'back far', (-4.45, 1.15), (0.2, 1), 'look', F)
h.spot('post', 'writing', (2.1, 1.75), (0, 1), 'look', F)
h.away(2.34, -13.0, -1.9)
# The armchairs have one sitting animation, so only one of them sits at a time.
h.person(54, 'woman', {7: 'potting', 10: 'her chair', 11: 'mushrooms at the back', 13: 'weighing', 16: 'her chair', 19: 'post', 21: 'out'})
h.person(95, 'man', {7: 'mushrooms in front', 9: 'weighing', 12: 'his chair', 14: 'mushrooms in front', 16: 'potting', 19: 'his chair', 23: 'out'})
music.add(p, 'radio', (TB[0] - 0.05, TB[1] + 0.05, F + 0.68), 'Master Sounds 98.3', hours=(7, 22), volume=0.3, reach=10)

# ---- what must work
p.street = p.world((2.34, -7.0, -1.8))[0]
p.opening((STREET_DOOR[0], -2.77, F), (STREET_DOOR[1], FRONT, DOOR_TOP))
for _, axis, outer, at, inner, (s, e) in REAL_WINDOWS:
    a, b = sorted((inner, outer))
    p.opening((s, a, SILL) if axis == 1 else (a, s, SILL), (e, b, HEAD) if axis == 1 else (b, e, HEAD), axis)
spot = lambda x, y: p.world((x, y, F + 0.2))[0]
p.goals = {'inside the front door': spot(2.34, -1.9), 'between the chairs': spot(3.6, -0.6), 'at the letters': spot(2.0, 1.4),
           'at the stove': spot(4.2, 1.6), 'at the bookshelf': spot(3.4, 1.85), 'at the blackboard': spot(0.4, 1.5),
           'at the desks': spot(0.2, -1.3), 'end of the front aisle': spot(-4.7, -1.2), 'end of the back aisle': spot(-4.7, 0.9),
           'at the globe': spot(-4.55, 0.0)}
eye = lambda x, y: p.world((x, y, F + 1.65))[0]
EYES = [eye(*q) for q in ((2.34, -1.8), (2.2, 0.2), (3.4, -0.6), (3.6, 1.6), (2.1, 1.7), (0.6, 0.0), (0.3, 1.4), (-0.2, -1.2), (-4.7, 0.0),
                          (-2.6, 1.0), (-2.6, -1.2))]


def shot(eye_at, target, fov=85, size=(1600, 1000), cut_at=None, night=False, extra=()):
    things = p.things() + list(extra)
    if night:
        for t in p.new:
            for q in t.parts:
                q.day, q.night = q.night, q.day
    image = scene.picture(things, p.world(eye_at)[0], p.world(target)[0], size, fov, cut=None if cut_at is None else building.position[2] + cut_at)
    if night:
        for t in p.new:
            for q in t.parts:
                q.day, q.night = q.night, q.day
    return image


E = F + 1.65
VIEWS = {
    'outside': ((7.5, -11.0, 0.8), (0.0, 0.0, -0.6), 58),
    'outside_back': ((9.5, 8.5, 1.0), (0.5, 0.0, -0.6), 62),
    'front_door': ((2.0, -2.35, E), (4.5, 0.8, F + 0.8), 92),
    'chairs': ((1.9, -0.3, E), (5.0, -0.7, F + 0.8), 80),
    'photos': ((3.9, 0.9, E), (3.9, -2.62, F + 1.5), 70),
    'letters': ((3.3, 1.2, E), (1.5, 1.7, F + 1.3), 66),
    'essay': ((2.15, 2.0, F + 1.45), (1.5, 2.33, F + 1.25), 50),
    'radio': ((4.0, -0.4, F + 1.15), (5.0, -0.72, F + 0.65), 55),
    'stove': ((2.6, -1.4, E), (4.6, 2.3, F + 0.7), 78),
    'into_growing': ((1.3, 0.05, E), (-3.0, 0.0, F + 0.8), 95),
    'back_aisle': ((-0.45, 1.05, E), (-4.0, 1.6, F + 0.8), 85),
    'front_aisle': ((-0.45, -1.2, E), (-4.0, -1.4, F + 0.8), 85),
    'globe': ((-3.9, 0.9, F + 1.5), (-5.0, 0.0, F + 0.9), 70),
    'from_far_end': ((-5.0, -0.9, E), (0.0, 0.3, F + 0.8), 92),
    'sorting': ((-0.55, 0.5, E), (1.4, 1.7, F + 1.0), 78),
    'desks': ((-0.6, -0.5, E), (0.3, -2.1, F + 0.6), 78),
    'blinds': ((-2.6, -0.9, E), (-1.3, -2.6, F + 1.6), 80),
}


if __name__ == '__main__':
    # With "views", "night", "plan" or "progress" we only draw pictures, so that each run stays short.
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode in ('views', 'night'):
        for name, (at, target, fov) in VIEWS.items():
            if len(sys.argv) < 3 or name in sys.argv[2:]:
                shot(at, target, fov, night=mode == 'night').save(os.path.join(TMP, '%s_%s.png' % (mode, name)))
    elif mode == 'plan':
        shot((0.0, -0.02, 11.5), (0.0, 0.0, F), 58, cut_at=C - 0.02, extra=__import__('swings').marks(p)).save(os.path.join(p.save(), 'plan.png'))
    elif mode == 'progress':
        sheet = Image.new('RGB', (1600, 900))
        for i, name in enumerate(('outside', 'front_door', 'photos', 'into_growing', 'back_aisle', 'sorting')):
            at, target, fov = VIEWS[name]
            sheet.paste(shot(at, target, fov).resize((800, 500)).crop((0, 100, 800, 400)), (800 * (i % 2), 300 * (i // 2)))
        sheet.save(os.path.join(p.save(), 'progress.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.zone_text())
