"""The farmhouse of the hill farm east of Catalina's cabin (model des_westrn9_), as a house that people walk into. A farmer and
his wife live there. The rooms follow the outside of the building: its porch, front wing, doors, windows and stovepipe.

The model stands twice on the map, so this one gets its own number and the other one (in Flint County) stays as it is."""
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
import music
import pictures
import scene
import txd
from place import Place
import sets

p = Place('FarmFernRidge', 'des_westrn9_', (1110, -299), 12500)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'FarmFernRidge')
UP = np.array((0.0, 0.0, 1.0))

# All positions are in the frame of the building. The porch and the front door are at -y.
FLOOR, CEILING = 0.50, 2.92  # the roof of the porch comes down to 2.95 over the front wing
# Inner faces of the outer walls. The house has a main block and a short wing to the front, left of the porch.
LEFT, RIGHT = -3.72, 4.07
FRONT, BACK, WING = -3.27, 5.42, -5.37
# Partitions, 0.1 m thick. PART goes from front to back. West of it are the bedroom, the washroom and the back room.
PART = -0.57
WASH, MUD = -0.20, 2.00
ROOM = PART + 0.1  # the west face of the kitchen and sitting room
DOOR_TOP = FLOOR + 2.07  # the openings of all doors
INNER = {'bed': (-2.75, -1.86), 'wash': (0.95, 1.84), 'mud': (3.10, 4.10)}  # along y, in the long partition
FRONT_DOOR = (0.335, 1.225)  # 3 cm inside the doors on each side
BACK_DOOR = (-1.745, -0.855)

# The windows: the axis through the wall, the outer face, the glass and the inner face there, (from, to) along the wall,
# the heights, and the texture of the building that the window has.
WINDOWS = (
    ('wing side', 0, -3.94, -3.90, LEFT, (-4.93, -4.16), (1.24, 2.50), 'des_whitewin1'),
    ('bedroom', 0, -3.94, -3.79, LEFT, (-2.32, -1.00), (1.11, 2.68), 'des_ntwnwin2'),
    ('back room', 0, -3.94, -3.79, LEFT, (3.44, 4.24), (1.11, 2.68), 'des_whitewin1'),
    ('sitting room', 0, 4.29, 4.14, RIGHT, (-2.14, -0.82), (1.11, 2.68), 'des_ntwnwin2'),
    ('kitchen', 0, 4.29, 4.14, RIGHT, (2.21, 3.53), (1.11, 2.68), 'des_ntwnwin2'),
    ('porch', 1, -3.49, -3.34, FRONT, (2.52, 3.31), (1.15, 2.72), 'des_whitewin1'),
    ('wing front', 1, -5.59, -5.44, WING, (-2.47, -1.87), (1.17, 2.17), 'trail_win2'),
)


# ---- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paint(colour, size=(128, 128), grain=8, draw=None, seed=1):
    """A plain surface with some grain, for paint, cloth and iron."""
    image = Image.new('RGB', size, colour)
    if draw:
        draw(ImageDraw.Draw(image))
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image) + noise, 0, 255).astype(np.uint8))


def like(archive, *names):
    for name in names:
        p.texture(name, like=(archive, name))


like('rylounge', 'mp_apt1_roomfloor', 'mp_apt1_ceiling', 'ah_rywood')
like('sfhsb3', 'ah_wpaper6', 'ah_crakplnk', 'ah_skrtmorebroon', 'mp_diner_woodwall')
like('lahss2int2', 'hs1_wall2', 'hs2_curt3', 'hs2_curt5')
like('lahss2bint2', 'hs3_wall7', 'hs2_floor1')
like('svcunthoose', 'cj_chromepipe', 'cj_sheetmetal2', 'alumox64', 'wall6')
like('logcabincs_t', 'gen_log', 'gen_log_end')
like('cuntcuts', 'newspaper1')
p.texture('ar_wood', paint((112, 78, 48), (256, 256), 6,
                           lambda d: [d.line((0, y, 255, y + 5), fill=(88, 60, 36), width=3) for y in range(0, 256, 23)]), plain=True)
for name, colour, grain in (('ar_iron', (34, 33, 33), 5), ('ar_leather', (70, 45, 28), 9), 
                            ('ar_straw', (176, 146, 84), 26), ('ar_burlap', (146, 120, 82), 22),
                            ('ar_cream', (214, 204, 178), 6), ('ar_red', (130, 40, 30), 10), ('ar_jar', (150, 120, 60), 12),
                            ('ar_towel', (170, 188, 180), 14)):
    p.texture(name, paint(colour, grain=grain), plain=True)


def round_picture(draw, colour):
    """A picture for a round thing: its bottom is at the top, as turned() puts it on."""
    return paint(colour, grain=5, draw=draw).transpose(Image.FLIP_TOP_BOTTOM)


def preserves(name, glass, fruit, wide, high):
    """What one sees in a glass jar: pieces of fruit or vegetables, and two bright lines on the glass."""
    def draw(d):
        rng = np.random.default_rng(len(name) + wide)
        for _ in range(int(9000 / (wide * high))):
            x, y = rng.integers(0, 128), rng.integers(10, 122)
            colour = tuple(int(c * rng.uniform(0.75, 1.2)) for c in fruit)
            d.ellipse((x - wide, y - high, x + wide, y + high), fill=colour, outline=tuple(int(c * 0.55) for c in fruit))
        for x in (20, 84):
            d.rectangle((x, 6, x + 5, 122), fill=(226, 232, 224))
    p.texture(name, round_picture(draw, glass), plain=True)


def labelled(name, colour, band, words, ink):
    """A crock or a tin with a paper label. The picture goes around twice, so that the words show from the front."""
    def draw(d):
        d.rectangle((0, 34, 127, 94), fill=band, outline=(90, 70, 50), width=3)
        d.text((64 - d.textlength(words, font=font(22)) / 2, 52), words, font=font(22), fill=ink)
    p.texture(name, round_picture(draw, colour), plain=True)


preserves('ar_pickles', (120, 132, 72), (84, 112, 36), 7, 20)
preserves('ar_peaches', (190, 140, 56), (232, 150, 40), 15, 12)
preserves('ar_jam', (92, 18, 24), (132, 26, 34), 4, 4)
labelled('ar_flour', (206, 192, 158), (232, 224, 200), 'FLOUR', (60, 46, 34))
labelled('ar_beans', (150, 152, 150), (176, 56, 36), 'BEANS', (244, 228, 190))


def gingham(d):
    for i in range(0, 128, 24):
        d.rectangle((i, 0, i + 11, 127), fill=(190, 66, 56))
        d.rectangle((0, i, 127, i + 11), fill=(190, 66, 56))
        for j in range(0, 128, 24):
            d.rectangle((i, j, i + 11, j + 11), fill=(146, 30, 30))


p.texture('ar_gingham', paint((222, 196, 180), grain=5, draw=gingham), plain=True)


def laced(d):
    """The leg of a work boot: laces over eyelets, a stitched rim at the top."""
    d.rectangle((48, 0, 80, 127), fill=(48, 30, 18))
    for y in range(14, 118, 18):
        d.line((44, y, 84, y + 14), fill=(188, 150, 96), width=4)
        d.line((84, y, 44, y + 14), fill=(188, 150, 96), width=4)
        for x in (44, 84):
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(170, 160, 140))
    d.rectangle((0, 100, 127, 127), fill=(96, 64, 40))
    for x in range(0, 128, 9):
        d.line((x, 104, x + 5, 104), fill=(206, 178, 130), width=2)


p.texture('ar_bootleg', round_picture(laced, (70, 45, 28)), plain=True)


def feed_print():
    """The print on a feed sack: a hen in a ring and large stencil letters on the weave of the sack."""
    def draw(d):
        for k in range(0, 256, 7):
            d.line((k, 0, k, 255), fill=(158, 132, 92))
            d.line((0, k, 255, k), fill=(132, 108, 72))
        ink = (110, 34, 24)
        d.ellipse((80, 20, 176, 116), outline=ink, width=7)
        d.ellipse((100, 58, 150, 96), fill=ink)                              # the body of the hen
        d.ellipse((136, 40, 160, 64), fill=ink)                              # head
        d.polygon(((158, 50), (172, 56), (158, 60)), fill=ink)               # beak
        d.polygon(((104, 70), (90, 42), (118, 62)), fill=ink)                # tail
        for words, y, size in (('HEN FEED', 130, 40), ('50 LB', 182, 36)):
            d.text(((256 - d.textlength(words, font=font(size))) / 2, y), words, font=font(size), fill=ink)
    return paint((152, 126, 86), (256, 256), 9, draw)


p.texture('ar_sack', feed_print(), plain=True)


def farm_photo(name, eye, target, size, old=False):
    """A photo taken in the game, kept in a file so that it is taken once."""
    saved = os.path.join(OUT, name + '.png')
    if not os.path.exists(saved):
        os.makedirs(OUT, exist_ok=True)
        pictures.photo(eye, target, size, radius=140, fov=58, old=old).save(saved)
    return Image.open(saved).convert('RGB')


def framed():
    """An old brown photo of this farm, on a card."""
    card = Image.new('RGB', (512, 256), (224, 213, 186))
    card.paste(farm_photo('old_house', (1088, -312, 78), (1110, -299, 75), (488, 232), old=True), (12, 12))
    return card


def calendar():
    card = Image.new('RGB', (256, 512), (233, 228, 212))
    card.paste(farm_photo('calendar_view', (1118, -262, 92), (1000, -330, 66), (232, 232)), (12, 12))
    d = ImageDraw.Draw(card)
    for text, y, size in (('RED COUNTY', 262, 30), ('DECEMBER 1992', 308, 22)):
        d.text(((256 - d.textlength(text, font=font(size))) / 2, y), text, font=font(size), fill=(40, 34, 30))
    for i in range(31):
        x, y = 18 + 33 * ((i + 2) % 7), 350 + 30 * ((i + 2) // 7)
        d.text((x, y), str(i + 1), font=font(17, 'arial'), fill=(40, 40, 40))
    d.ellipse((111, 374, 145, 402), outline=(180, 20, 20), width=3)
    return card


def note():
    """The one joke of the house: the neighbour is Catalina."""
    def draw(d):
        for i, text in enumerate(('Shooting up at the', 'cabin again.', 'That woman!', 'Keep the hens in.')):
            d.text((16, 20 + 52 * i), text, font=font(23, 'segoepr'), fill=(30, 36, 92))
        d.rectangle((96, 0, 160, 16), fill=(196, 182, 130))
    image = paint((238, 232, 196), (256, 256), 4, draw)
    assert max(ImageDraw.Draw(image).textlength(t, font=font(23, 'segoepr')) for t in ('Shooting up at the', 'Keep the hens in.')) < 228
    return image


def dial():
    def draw(d):
        d.ellipse((4, 4, 123, 123), fill=(26, 25, 24))
        for i in range(10):
            a = math.radians(40 + 30 * i)
            x, y = 64 + 42 * math.cos(a), 64 + 42 * math.sin(a)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(196, 188, 164))
        d.ellipse((44, 44, 84, 84), fill=(214, 204, 178))
    return paint((112, 78, 48), grain=5, draw=draw)


def coat(colour):
    """The front of a coat: collar, buttons, pockets and two long folds."""
    dark = tuple(int(x * 0.6) for x in colour)

    def draw(d):
        for x in (26, 100):
            d.line((x, 30, x - 6 if x < 64 else x + 6, 255), fill=dark, width=5)
        d.line((66, 46, 66, 255), fill=dark, width=3)
        for y in range(70, 250, 42):
            d.ellipse((71, y, 81, y + 10), fill=(40, 34, 28))
        for x in (16, 80):
            d.rectangle((x, 160, x + 32, 196), outline=dark, width=3)
        d.polygon(((30, 0), (64, 50), (44, 54), (24, 14)), fill=dark)
        d.polygon(((98, 0), (64, 50), (84, 54), (104, 14)), fill=dark)
    return paint(colour, (128, 256), 5, draw)


def mirror():
    image = Image.new('RGB', (128, 128), (150, 172, 178))
    d = ImageDraw.Draw(image)
    for x, w in ((20, 14), (44, 5)):
        d.line((x, 118, x + 70, 10), fill=(205, 218, 220), width=w)
    d.rectangle((0, 0, 127, 127), outline=(112, 78, 48), width=10)
    return image


def fire():
    """Embers behind the bars of the stove door."""
    heat = np.random.default_rng(3).random((8, 16))
    image = Image.fromarray((np.dstack([150 + 105 * heat, 30 + 140 * heat ** 2, 10 + 20 * heat])).astype(np.uint8)).resize((128, 64))
    d = ImageDraw.Draw(image)
    for x in range(10, 128, 22):
        d.rectangle((x, 0, x + 7, 63), fill=(30, 28, 27))
    d.rectangle((0, 0, 127, 63), outline=(30, 28, 27), width=8)
    return image


p.texture('ar_dial', dial(), plain=True)
p.texture('ar_mirror', mirror(), plain=True)
p.texture('ar_fire', fire(), plain=True)
p.texture('ar_bark', paint((92, 70, 50), (128, 128), 12, lambda d: [d.line((0, y, 127, y + 3), fill=(52, 38, 28), width=4) for y in range(4, 128, 21)]), plain=True)
for name, colour in (('ar_coat_green', (84, 90, 56)), ('ar_coat_blue', (60, 80, 110)), ('ar_coat_brown', (96, 62, 38))):
    p.texture(name, coat(colour), plain=True)
p.texture('ar_photo', framed())


def sampler():
    """Cross stitch on linen, for the bedroom."""
    card = Image.new('RGB', (256, 256), (214, 204, 178))
    d = ImageDraw.Draw(card)
    for x in range(14, 236, 14):
        for y in (14, 232):
            for a, b in (((x, y), (x + 8, y + 8)), ((x + 8, y), (x, y + 8))):
                d.line((a, b), fill=(150, 52, 44), width=3)
    for y in range(28, 222, 14):
        for x in (14, 232):
            for a, b in (((x, y), (x + 8, y + 8)), ((x + 8, y), (x, y + 8))):
                d.line((a, b), fill=(150, 52, 44), width=3)
    font = ImageFont.truetype('C:/Windows/Fonts/georgia.ttf', 46)
    for text, y, ink in (('HOME', 76, (46, 88, 66)), ('SWEET', 128, (150, 52, 44)), ('HOME', 180, (46, 88, 66))):
        d.text((128, y), text, font=font, fill=ink, anchor='mm')
    return card


p.texture('ar_sampler', sampler())
p.texture('ar_crockery', Image.new('RGB', (32, 32), (232, 228, 214)), plain=True)
p.texture('ar_soup', Image.new('RGB', (32, 32), (150, 92, 48)), plain=True)
p.texture('ar_calendar', calendar())
p.texture('ar_note', note())

# The window textures of the building, with the glass made see-through. The frames stay as they are.
GLASS = {'des_ntwnwin2': ((67, 35, 443, 478), 165), 'des_whitewin1': ((86, 56, 432, 452), 165), 'trail_win2': ((61, 58, 451, 450), 160)}
for name, ((x0, y0, x1, y1), limit) in GLASS.items():
    image = np.array(txd.image(building.archive, name, 512))
    image[..., 3] = 255
    inside = image[y0:y1, x0:x1]
    inside[..., 3][inside[..., :3].mean(2) < limit] = 50
    if name == 'des_ntwnwin2':  # its frame is painted pink, which glares indoors. Grey of the same lightness, a little warm.
        light = image[..., :3].mean(2, keepdims=True)
        image[..., :3] = np.clip(light * (1.0, 0.99, 0.96), 0, 255)
    p.texture('ar_' + name.replace('des_', ''), Image.fromarray(image, 'RGBA'), plain=True)


# ---- our own faces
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
            # Darker towards the floor and the ceiling, as in the rooms of the game.
            k = shade * (0.82 + 0.18 * min(1.0, max(0.0, min(q[2] - FLOOR, CEILING - q[2] + 0.25) / 0.6)))
            self.v.append(q)
            self.uv.append(t)
            self.normal.append(normal)
            self.day.append([min(255, x * k) for x in (96, 89, 78)] + [255])
            self.night.append([min(255, x * k) for x in (62, 52, 38)] + [255])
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

    def turned(self, centre, rings, texture, sides=10, shade=1.2, top=None, along=2):
        """A round thing around an upright or lying axis. rings: (radius, position on the axis) from one end to the other."""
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
        for (r, h), sign, cap in ((rings[0], -1, top[0] if top else texture), (rings[-1], 1, top[1] if top else texture)):
            n = np.zeros(3)
            n[along] = sign
            c = [point(r, h, i) for i in range(sides)]
            self.quad(c, cap, [(0.5 + 0.5 * math.cos(2 * math.pi * i / sides), 0.5 + 0.5 * math.sin(2 * math.pi * i / sides))
                               for i in range(sides)], n, False, shade)

    def panel(self, centre, normal, width, height, texture, shade=1.25):
        """A picture on a wall: all of the texture on one rectangle."""
        n = np.asarray(normal, float)
        along = np.cross(UP, n)
        c = [np.asarray(centre) + along * width / 2 * i + UP * height / 2 * j for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        self.quad(c, texture, [(0, 0), (1, 0), (1, 1), (0, 1)], n, False, shade)

    def part(self):
        materials = [dff.material(t) for t in self.textures]
        return dff.Part(np.array(self.v), self.t, self.mat, materials, self.uv, np.array(self.normal), np.array(self.day, np.uint8),
                        np.array(self.night, np.uint8), 'farm')

    def collision(self):
        c = col.Collision('new', 0)
        for q in self.solid:
            c.add_faces(q, [(0, i, i + 1) for i in range(1, len(q) - 1)], 0)
        c.boxes = [(*low, *high, 0, 0, 0, 0) for low, high in self.boxes]
        return c


# ---- walls, floors and ceiling
shell = Mesh()


def band(a, b, normal, low, high, texture, rate_u, v_low, v_high):
    if high - low < 0.005:
        return
    a, b = np.array((*a, 0.0)), np.array((*b, 0.0))
    start = (a[0] + a[1]) * rate_u
    end = start + np.linalg.norm(b - a) * rate_u
    shell.quad([a + UP * low, b + UP * low, b + UP * high, a + UP * high], texture,
               [(start, v_low), (end, v_low), (end, v_high), (start, v_high)], (*normal, 0), True)


def layers(style):
    """(low, high, texture, repeats per metre, v at low, v at high) from the floor to the ceiling."""
    skirt = (FLOOR, FLOOR + 0.12, 'ah_skrtmorebroon', 1.0, 1.0, 0.0)
    if style == 'main':
        return [skirt, (FLOOR + 0.12, FLOOR + 0.90, 'mp_diner_woodwall', 0.8, 1.0, 0.25), (FLOOR + 0.90, FLOOR + 0.97, 'ah_rywood', 1.0, 0.6, 0.53),
                (FLOOR + 0.97, CEILING, 'ah_wpaper6', 0.8, 1.6, 0.0)]
    if style == 'bed':
        return [skirt, (FLOOR + 0.12, CEILING, 'hs1_wall2', 0.9, 2.2, 0.0)]
    if style == 'wash':
        return [(FLOOR, FLOOR + 1.35, 'hs3_wall7', 0.9, 1.21, 0.0), (FLOOR + 1.35, CEILING, 'wall6', 0.7, 0.85, 0.0)]
    return [(FLOOR, CEILING, 'mp_diner_woodwall', 0.8, 2.4, 0.0)]


def wall(a, b, normal, style, holes=()):
    """A wall face from a to b. holes: (from, to, low, high), from and to along the wall."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    axis = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1
    start, end = sorted((a[axis], b[axis]))
    point = lambda s: (s, a[1]) if axis == 0 else (a[0], s)
    stops = sorted({start, end} | {x for h in holes for x in h[:2] if start < x < end})
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for low, high, texture, rate, v0, v1 in layers(style):
            pieces = [(low, high)] if not hole else [(low, min(high, hole[2])), (max(low, hole[3]), high)]
            for z0, z1 in pieces:
                if z1 > z0:
                    v = lambda z: v0 + (v1 - v0) * (z - low) / (high - low)
                    band(point(s), point(e), normal, z0, z1, texture, rate, v(z0), v(z1))


def window_hole(name):
    w = next(w for w in WINDOWS if w[0] == name)
    return (*w[5], w[6][0], w[6][1])


door_hole = lambda span: (*span, FLOOR - 1, DOOR_TOP)

# the kitchen and sitting room
wall((ROOM, FRONT), (RIGHT, FRONT), (0, 1), 'main', [door_hole(FRONT_DOOR), window_hole('porch')])
wall((RIGHT, FRONT), (RIGHT, BACK), (-1, 0), 'main', [window_hole('sitting room'), window_hole('kitchen')])
wall((ROOM, BACK), (RIGHT, BACK), (0, -1), 'main')
wall((ROOM, FRONT), (ROOM, BACK), (1, 0), 'main', [door_hole(INNER[k]) for k in INNER])
# bedroom, with its wing
wall((LEFT, WING), (PART, WING), (0, 1), 'bed', [window_hole('wing front')])
wall((LEFT, WING), (LEFT, WASH), (1, 0), 'bed', [window_hole('wing side'), window_hole('bedroom')])
wall((PART, WING), (PART, WASH), (-1, 0), 'bed', [door_hole(INNER['bed'])])
wall((LEFT, WASH), (PART, WASH), (0, -1), 'bed')
# washroom
wall((LEFT, WASH + 0.1), (PART, WASH + 0.1), (0, 1), 'wash')
wall((LEFT, WASH + 0.1), (LEFT, MUD), (1, 0), 'wash')
wall((PART, WASH + 0.1), (PART, MUD), (-1, 0), 'wash', [door_hole(INNER['wash'])])
wall((LEFT, MUD), (PART, MUD), (0, -1), 'wash')
# back room
wall((LEFT, MUD + 0.1), (PART, MUD + 0.1), (0, 1), 'mud')
wall((LEFT, MUD + 0.1), (LEFT, BACK), (1, 0), 'mud', [window_hole('back room')])
wall((PART, MUD + 0.1), (PART, BACK), (-1, 0), 'mud', [door_hole(INNER['mud'])])
wall((LEFT, BACK), (PART, BACK), (0, -1), 'mud', [door_hole(BACK_DOOR)])

# the sides of the doorways through the long partition, with a wooden frame on both sides
for s, e in INNER.values():
    for value, facing in ((s, 1), (e, -1)):
        shell.quad([(PART, value, FLOOR), (ROOM, value, FLOOR), (ROOM, value, DOOR_TOP), (PART, value, DOOR_TOP)],
                   'ah_rywood', [(0, 1), (0.1, 1), (0.1, 0), (0, 0)], (0, facing, 0), True)
    shell.quad([(PART, s, DOOR_TOP), (ROOM, s, DOOR_TOP), (ROOM, e, DOOR_TOP), (PART, e, DOOR_TOP)],
               'ah_rywood', [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], (0, 0, -1))
    for x0, x1 in ((PART - 0.015, PART), (ROOM, ROOM + 0.015)):
        for y0, y1, z0, z1 in ((s - 0.07, s, FLOOR, DOOR_TOP + 0.07), (e, e + 0.07, FLOOR, DOOR_TOP + 0.07), (s, e, DOOR_TOP, DOOR_TOP + 0.07)):
            shell.box((x0, y0, z0), (x1, y1, z1), 'ah_rywood', shade=1.2)

# The doors to the outside are smaller than the painted ones. Wood closes the difference, inside the depth of the old frame.
# (opening, painted door, outer end, inner end) along y.
for (s, e), (ps, pe), y0, y1 in ((FRONT_DOOR, (0.27, 1.29), -3.41, FRONT + 0.004), (BACK_DOOR, (-1.84, -0.76), BACK - 0.004, 5.50)):
    for x0, x1, z0, z1 in ((ps, s, FLOOR, 2.70), (e, pe, FLOOR, 2.70), (s, e, DOOR_TOP, 2.70)):
        shell.box((x0, y0, z0), (x1, y1, z1), 'ah_rywood', solid=True, faces='xXyYz', shade=1.25)
    c = [(s, y0, FLOOR), (e, y0, FLOOR), (e, y1, FLOOR), (s, y1, FLOOR)]
    shell.quad(c, 'ah_rywood', [(q[0], q[1]) for q in c], (0, 0, 1), True)


def plane(x0, y0, x1, y1, z, texture, rate, normal, step=1.5, shade=1.0):
    for x in np.arange(x0, x1 - 1e-6, step):
        for y in np.arange(y0, y1 - 1e-6, step):
            c = [(x, y, z), (min(x + step, x1), y, z), (min(x + step, x1), min(y + step, y1), z), (x, min(y + step, y1), z)]
            shell.quad(c, texture, [(q[0] * rate, q[1] * rate) for q in c], (0, 0, normal), normal > 0, shade)


plane(ROOM, FRONT, RIGHT, BACK, FLOOR, 'mp_apt1_roomfloor', 0.6, 1)
plane(LEFT, WING, PART, WASH, FLOOR, 'mp_apt1_roomfloor', 0.6, 1, shade=0.9)
plane(LEFT, WASH + 0.1, PART, MUD, FLOOR, 'hs2_floor1', 1.0, 1)
plane(LEFT, MUD + 0.1, PART, BACK, FLOOR, 'ah_crakplnk', 0.6, 1)
for s, e in INNER.values():
    shell.quad([(PART, s, FLOOR), (ROOM, s, FLOOR), (ROOM, e, FLOOR), (PART, e, FLOOR)], 'ah_rywood',
               [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], (0, 0, 1), True)
for area in ((ROOM, FRONT, RIGHT, BACK), (LEFT, WING, PART, WASH), (LEFT, WASH + 0.1, PART, MUD), (LEFT, MUD + 0.1, PART, BACK)):
    plane(*area, CEILING, 'mp_apt1_ceiling', 0.45, -1)
# beams under the ceiling of the large room
for y in (-2.1, 0.35, 2.0, 4.35):
    shell.box((ROOM, y - 0.07, CEILING - 0.11), (RIGHT, y + 0.07, CEILING), 'ah_rywood', rate=0.8, faces='yYz', shade=1.1)

# ---- windows: the frame through the wall and the pane, where the outside of the building has them
panes = Mesh()


def pane(a, b, z0, z1, texture, normal):
    """The glass with its painted frame, from a to b (x, y). It is seen from both sides, with the same picture."""
    a, b = np.array((*a, 0.0)), np.array((*b, 0.0))
    panes.quad([a + UP * z0, b + UP * z0, b + UP * z1, a + UP * z1], texture, [(0, 1), (1, 1), (1, 0), (0, 0)], normal, True, 1.6)
    panes.solid.append(panes.solid[-1][::-1])
    first = len(panes.v) - 4
    for values in (panes.v, panes.uv, panes.day, panes.night):
        values.extend(values[first:first + 4])
    panes.normal.extend(-q for q in panes.normal[first:first + 4])
    panes.t += [tuple(i + 4 for i in q[::-1]) for q in panes.t[-2:]]
    panes.mat += panes.mat[-2:]


def reveal_end(outer, glass):
    """Where our sides of a window end. Behind a recessed window the building has its own sides. The one window that is painted on the
    wall has none, so ours reach through the wall."""
    return glass if abs(outer - glass) > 0.1 else outer


for name, axis, outer, glass, inner, (s, e), (z0, z1), texture in WINDOWS:
    swap = (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))
    facing = 1 if outer > inner else -1  # towards the outside
    pane(swap((glass, s, 0))[:2], swap((glass, e, 0))[:2], z0, z1, 'ar_' + texture.replace('des_', ''), swap((facing, 0, 0)))
    for value, side in ((s, 1), (e, -1)):
        shell.quad([swap(q) for q in ((inner, value, z0), (reveal_end(outer, glass), value, z0), (reveal_end(outer, glass), value, z1), (inner, value, z1))],
                   'ah_rywood', [(0, 1), (0.2, 1), (0.2, 0), (0, 0)], swap((0, side, 0)), True, 1.5)
    for z, side in ((z0, 1), (z1, -1)):
        shell.quad([swap(q) for q in ((inner, s, z), (reveal_end(outer, glass), s, z), (reveal_end(outer, glass), e, z), (inner, e, z))], 'ar_wood',
                   [(0, 0), (0.2, 0), (0.2, 1), (0, 1)], (0, 0, side), True, 1.4)
    # a frame on the room side of the wall
    for u0, u1, v0, v1 in ((s - 0.05, s, z0 - 0.05, z1 + 0.05), (e, e + 0.05, z0 - 0.05, z1 + 0.05), (s, e, z1, z1 + 0.05), (s, e, z0 - 0.05, z0)):
        low, high = swap((inner, u0, v0)), swap((inner - facing * 0.018, u1, v1))
        shell.box(np.minimum(low, high), np.maximum(low, high), 'ah_rywood', shade=1.35)

# ---- curtains: a rod above each window and a short curtain at each side, computed from the window
cloth = Mesh()
CURTAINS = {'wing side': 'hs2_curt5', 'bedroom': 'hs2_curt5', 'wing front': 'hs2_curt5', 'sitting room': 'hs2_curt3',
            'kitchen': 'hs2_curt3', 'porch': 'hs2_curt3', 'back room': None}
for name, axis, outer, glass, inner, (s, e), (z0, z1), _ in WINDOWS:
    texture = CURTAINS[name]
    if not texture:
        continue
    swap = (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))
    into = -1 if outer > inner else 1  # into the room
    width = max(0.24, min(0.34, 0.28 * (e - s)))
    low, high = z0 - 0.14, min(CEILING - 0.08, z1 + 0.09)
    for a, b in ((s - width + 0.05, s + 0.05), (e - 0.05, e + width - 0.05)):
        steps = 6
        xs = np.linspace(a, b, steps + 1)
        deep = [0.028 if i % 2 == 0 else 0.085 for i in range(steps + 1)]
        for i in range(steps):
            front = [swap((inner + into * deep[i], xs[i], low)), swap((inner + into * deep[i + 1], xs[i + 1], low)),
                     swap((inner + into * deep[i + 1], xs[i + 1], high)), swap((inner + into * deep[i], xs[i], high))]
            n = np.array(swap((into * (xs[i + 1] - xs[i]), -into * into * (deep[i + 1] - deep[i]), 0)), float)
            n /= np.linalg.norm(n)
            uv = [(i / steps, 1), ((i + 1) / steps, 1), ((i + 1) / steps, 0), (i / steps, 0)]
            cloth.quad(front, texture, uv, n, False, 1.3 if i % 2 else 1.1)
            cloth.quad(front, texture, uv, -n, False, 0.8)
    rod = [swap((inner + into * d, u, z)) for d, u, z in ((0.05, s - width + 0.02, high), (0.07, e + width - 0.02, high + 0.025))]
    cloth.box(np.minimum(*rod), np.maximum(*rod), 'ar_iron')

# ---- small things of our own
things = Mesh()
EAST, WEST_FACE, NORTH, SOUTH = (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)

# a bowl of soup in front of each of the three chairs at the table
for x, y in ((2.48, 2.62), (2.48, 3.45), (2.84, 2.44)):
    things.turned((x, y, FLOOR + 0.8), ((0.05, 0), (0.095, 0.055)), 'ar_crockery', 8, 1.5, top=('ar_crockery', 'ar_soup'))
    things.box((x - 0.012, y - 0.09, FLOOR + 0.855), (x + 0.012, y + 0.11, FLOOR + 0.862), 'cj_chromepipe', shade=1.6)

# the wood stove under the stovepipe of the roof, with a kettle and firewood
SX, SY = 1.05, 2.65
for dx in (-0.28, 0.22):
    for dy in (-0.22, 0.16):
        things.box((SX + dx, SY + dy, FLOOR), (SX + dx + 0.06, SY + dy + 0.06, FLOOR + 0.16), 'ar_iron')
things.box((SX - 0.32, SY - 0.26, FLOOR + 0.16), (SX + 0.32, SY + 0.26, FLOOR + 0.74), 'ar_iron', shade=1.15)
things.box((SX - 0.37, SY - 0.31, FLOOR + 0.74), (SX + 0.37, SY + 0.31, FLOOR + 0.80), 'ar_iron', shade=1.4)
things.box((SX - 0.2, SY - 0.285, FLOOR + 0.28), (SX + 0.2, SY - 0.26, FLOOR + 0.6), 'ar_iron', shade=1.8)  # fire door, faces south
things.panel((SX - 0.02, SY - 0.29, FLOOR + 0.44), SOUTH, 0.27, 0.19, 'ar_fire', 2.4)
for z in (0.32, 0.54):
    things.box((SX - 0.23, SY - 0.295, FLOOR + z), (SX - 0.17, SY - 0.275, FLOOR + z + 0.03), 'cj_chromepipe', shade=1.3)
things.box((SX + 0.13, SY - 0.315, FLOOR + 0.42), (SX + 0.19, SY - 0.285, FLOOR + 0.46), 'cj_chromepipe', shade=1.5)
things.turned((SX, SY + 0.05, FLOOR + 0.80), ((0.085, 0), (0.085, CEILING - FLOOR - 0.80)), 'ar_iron', 10, 1.6)
things.turned((SX, SY + 0.05, CEILING - 0.05), ((0.14, 0), (0.14, 0.05)), 'cj_sheetmetal2', 10, 1.2)
things.turned((SX - 0.19, SY - 0.1, FLOOR + 0.80), ((0.09, 0), (0.115, 0.04), (0.10, 0.13), (0.035, 0.17)), 'alumox64', 10, 1.5)
things.boxes.append(((SX - 0.38, SY - 0.32, FLOOR), (SX + 0.38, SY + 0.32, FLOOR + 0.9)))
for row, count in enumerate((3, 2, 1)):
    for i in range(count):
        x = SX + 0.49 + 0.12 * i + 0.06 * row
        length = 0.42 + 0.03 * ((i + row) % 2)
        things.turned((x, SY - 0.22 + 0.02 * ((i + 2 * row) % 3), FLOOR + 0.057 + 0.1 * row), ((0.056, 0), (0.056, length)), 'ar_bark', 9, 1.6,
                      top=('gen_log_end', 'gen_log_end'), along=1)
things.boxes.append(((SX + 0.44, SY - 0.27, FLOOR), (SX + 0.8, SY + 0.27, FLOOR + 0.3)))


def coats(y_wall, facing, x, texture, low, high):
    """A coat on a board on a wall along x, x to x + 0.4 wide. facing: 1 or -1, the direction into the room along y."""
    at = lambda u, depth, z: (x + u, y_wall + facing * depth, z)
    body = [(0.05, low), (0.35, low), (0.33, high - 0.1), (0.26, high), (0.14, high), (0.07, high - 0.1)]
    uv = [(u / 0.4, (high - z) / (high - low)) for u, z in body]
    for depth, n in ((0.13, facing), (0.045, -facing)):
        things.quad([at(u, depth, z) for u, z in body], texture, uv, (0, n, 0), False, 1.35)
    for (u, z), (v, w) in zip(body, body[1:] + body[:1]):
        n = np.array((w - z, 0, u - v))
        things.quad([at(u, 0.045, z), at(v, 0.045, w), at(v, 0.13, w), at(u, 0.13, z)], texture,
                    [(0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)], n / np.linalg.norm(n), False, 1.1)
    for shoulder, cuff in ((0.08, 0.01), (0.32, 0.39)):  # the sleeves hang a little away from the body
        sleeve = [(cuff - 0.04, low + 0.14), (cuff + 0.04, low + 0.14), (shoulder + 0.04, high - 0.12), (shoulder - 0.04, high - 0.12)]
        for depth, n in ((0.165, facing), (0.1, -facing)):
            things.quad([at(u, depth, z) for u, z in sleeve], texture, [(0.02, 1), (0.16, 1), (0.16, 0.25), (0.02, 0.25)], (0, n, 0), False, 1.2)
        for (u, z), (v, w) in zip(sleeve, sleeve[1:] + sleeve[:1]):
            n = np.array((w - z, 0, u - v))
            things.quad([at(u, 0.1, z), at(v, 0.1, w), at(v, 0.165, w), at(u, 0.165, z)], texture,
                        [(0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)], n / np.linalg.norm(n), False, 1.1)
    things.box((x + 0.19, min(y_wall, y_wall + facing * 0.09), high), (x + 0.21, max(y_wall, y_wall + facing * 0.09), high + 0.03), 'ar_iron')


def boots(x, y, toe):
    """A pair of boots with the toes towards toe (1 or -1 along y)."""
    for dx in (0.0, 0.17):
        things.box((x + dx, min(y, y + toe * 0.27), FLOOR + 0.014), (x + dx + 0.12, max(y, y + toe * 0.27), FLOOR + 0.04), 'ar_iron', shade=1.4)
        things.box((x + dx + 0.008, min(y + toe * 0.01, y + toe * 0.26), FLOOR + 0.04), (x + dx + 0.112, max(y + toe * 0.01, y + toe * 0.26), FLOOR + 0.12), 'ar_leather', shade=1.5)
        things.turned((x + dx + 0.06, y + toe * 0.065, FLOOR + 0.10), ((0.056, 0), (0.062, 0.24)), 'ar_bootleg', 6, 1.5, top=('ar_leather', 'ar_iron'))
        things.turned((x + dx + 0.06, y + toe * 0.255, FLOOR + 0.04), ((0.06, 0), (0.04, 0.07)), 'ar_leather', 6, 1.7)  # toe


def hat(x, y, z):
    things.turned((x, y, z), ((0.2, 0), (0.2, 0.012)), 'ar_straw', 10, 1.4)
    things.turned((x, y, z + 0.012), ((0.11, 0), (0.095, 0.11)), 'ar_straw', 10, 1.4)
    things.turned((x, y, z + 0.012), ((0.113, 0), (0.111, 0.03)), 'ar_leather', 10, 1.3)


# by the front door: a board with coats and a hat, boots below, a mat before the door
things.box((1.34, FRONT, FLOOR + 1.62), (2.12, FRONT + 0.035, FLOOR + 1.73), 'ar_wood', shade=1.2)
coats(FRONT, 1, 1.32, 'ar_coat_green', FLOOR + 0.78, FLOOR + 1.63)
coats(FRONT, 1, 1.73, 'ar_coat_blue', FLOOR + 0.92, FLOOR + 1.63)
hat(1.93, FRONT + 0.2, FLOOR + 1.73)
boots(1.42, FRONT + 0.05, 1)
boots(1.8, FRONT + 0.08, 1)


def mat_on_floor(x0, y0, x1, y1, z, texture='ar_burlap'):
    things.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], texture, [(0, 0), (2, 0), (2, 1), (0, 1)], (0, 0, 1), False, 1.0)


mat_on_floor(0.35, FRONT + 0.06, 1.2, FRONT + 0.6, FLOOR + 0.012)
mat_on_floor(-1.75, BACK - 0.62, -0.85, BACK - 0.06, FLOOR + 0.012)
# the photo of the farm over the couch, the calendar and the telephone
things.box((ROOM, -1.02, FLOOR + 1.52), (ROOM + 0.025, -0.16, FLOOR + 1.98), 'ar_wood', faces='XyYzZ', shade=1.3)
things.panel((ROOM + 0.028, -0.6, FLOOR + 1.75), EAST, 0.8, 0.4, 'ar_photo')
things.panel((ROOM + 0.012, 2.18, FLOOR + 1.6), EAST, 0.3, 0.6, 'ar_calendar')
things.box((ROOM, 2.50, FLOOR + 1.34), (ROOM + 0.07, 2.74, FLOOR + 1.70), 'ar_wood', shade=1.4)
things.panel((ROOM + 0.072, 2.62, FLOOR + 1.47), EAST, 0.15, 0.15, 'ar_dial')
for y0, y1, x1, z0, z1 in ((2.52, 2.72, 0.12, 1.62, 1.66), (2.52, 2.57, 0.13, 1.57, 1.64), (2.67, 2.72, 0.13, 1.57, 1.64)):  # the handset
    things.box((ROOM + 0.07, y0, FLOOR + z0), (ROOM + x1, y1, FLOOR + z1), 'ar_iron', shade=1.8)
for i in range(10):  # the cord
    y = 2.53 + 0.012 * (i % 2)
    things.box((ROOM + 0.075, y, FLOOR + 1.08 + 0.049 * i), (ROOM + 0.085, y + 0.012, FLOOR + 1.135 + 0.049 * i), 'ar_iron', shade=1.6)
# a shelf with jars over the sink
things.box((0.62, BACK - 0.22, FLOOR + 1.62), (1.95, BACK, FLOOR + 1.66), 'ar_wood', shade=1.3)
for x in (0.66, 1.9):
    things.box((x, BACK - 0.18, FLOOR + 1.5), (x + 0.03, BACK, FLOOR + 1.62), 'ar_iron')
for x, r, h, inside, lid in ((0.76, 0.065, 0.2, 'ar_pickles', 'cj_chromepipe'), (0.93, 0.065, 0.18, 'ar_jam', 'ar_gingham'),
                             (1.1, 0.065, 0.2, 'ar_peaches', 'cj_chromepipe'), (1.32, 0.085, 0.26, 'ar_flour', 'ar_wood'),
                             (1.56, 0.055, 0.15, 'ar_jam', 'ar_gingham'), (1.74, 0.075, 0.12, 'ar_beans', 'alumox64')):
    z, neck = FLOOR + 1.66, FLOOR + 1.66 + h * 0.85
    things.turned((x, BACK - 0.11, z), ((r, 0), (r, h * 0.85)), inside, 8, 1.5, top=(inside, lid))
    # the lid, or a cloth tied over the jam
    things.turned((x, BACK - 0.11, neck), ((r * (1.08 if lid == 'ar_gingham' else 0.8), 0), (r * (0.75 if lid == 'ar_gingham' else 0.8), h * 0.15)),
                  lid, 8, 1.5)
# a pan on the cooker
things.turned((2.18, BACK - 0.45, FLOOR + 0.925), ((0.12, 0), (0.135, 0.075)), 'ar_iron', 10, 1.7, top=('ar_iron', 'ar_leather'))
things.box((2.16, BACK - 0.73, FLOOR + 0.97), (2.2, BACK - 0.54, FLOOR + 0.99), 'ar_iron', shade=1.6)

# the bedroom: a chest under the front window, lower than its sill
things.box((-2.62, WING + 0.02, FLOOR), (-1.72, WING + 0.46, FLOOR + 0.43), 'ar_wood', solid=True, shade=1.2)
things.box((-2.64, WING + 0.01, FLOOR + 0.43), (-1.70, WING + 0.48, FLOOR + 0.48), 'ah_rywood', shade=1.3)
things.box((-2.2, WING + 0.46, FLOOR + 0.3), (-2.14, WING + 0.475, FLOOR + 0.38), 'cj_chromepipe', shade=1.4)
things.box((-2.5, WING + 0.06, FLOOR + 0.48), (-1.98, WING + 0.4, FLOOR + 0.58), 'ar_red', shade=1.2)  # a folded blanket
things.panel((-2.25, WASH - 0.012, FLOOR + 1.75), SOUTH, 0.5, 0.5, 'ar_sampler')

# an alarm clock with two bells on the night stand
things.turned((PART - 0.37, WASH - 0.36, FLOOR + 0.76), ((0.065, -0.03), (0.065, 0.03)), 'ar_red', 10, 1.3, top=('ar_cream', 'ar_red'), along=1)
for dx in (-0.045, 0.045):
    things.turned((PART - 0.37 + dx, WASH - 0.36, FLOOR + 0.815), ((0.026, 0), (0.008, 0.03)), 'cj_chromepipe', 8, 1.5)
    things.box((PART - 0.385 + dx, WASH - 0.375, FLOOR + 0.67), (PART - 0.355 + dx, WASH - 0.345, FLOOR + 0.70), 'ar_iron')

# the washroom: a mirror cabinet over the basin, a towel on a rail, a mat before the bath
things.box((-2.3, MUD - 0.13, FLOOR + 1.3), (-1.78, MUD, FLOOR + 1.95), 'cj_sheetmetal2', faces='xXyzZ', shade=1.4)
things.panel((-2.04, MUD - 0.134, FLOOR + 1.625), SOUTH, 0.46, 0.59, 'ar_mirror', 1.5)
things.box((LEFT, 1.05, FLOOR + 1.3), (LEFT + 0.07, 1.65, FLOOR + 1.34), 'cj_chromepipe', shade=1.4)
things.box((LEFT + 0.035, 1.15, FLOOR + 0.72), (LEFT + 0.085, 1.55, FLOOR + 1.34), 'ar_towel', shade=1.3)
mat_on_floor(-3.0, 0.92, -2.2, 1.35, FLOOR + 0.012, 'ar_towel')

# the back room: a bench with tools, sacks of feed, coats and boots by the door
BENCH = (-2.75, MUD + 0.1, -1.05, MUD + 0.72)
things.box((BENCH[0], BENCH[1], FLOOR + 0.82), (BENCH[2], BENCH[3], FLOOR + 0.90), 'ar_wood', shade=1.25)
for x in (BENCH[0] + 0.04, BENCH[2] - 0.12):
    for y in (BENCH[1] + 0.02, BENCH[3] - 0.1):
        things.box((x, y, FLOOR), (x + 0.08, y + 0.08, FLOOR + 0.82), 'ah_rywood', shade=1.2)
things.box((BENCH[0] + 0.05, BENCH[1] + 0.02, FLOOR + 0.25), (BENCH[2] - 0.05, BENCH[3] - 0.04, FLOOR + 0.29), 'ar_wood')
things.boxes.append(((BENCH[0], BENCH[1], FLOOR), (BENCH[2], BENCH[3], FLOOR + 0.92)))
things.box((BENCH[0] + 0.1, MUD + 0.1, FLOOR + 1.15), (BENCH[2] - 0.1, MUD + 0.125, FLOOR + 1.85), 'ar_wood', faces='xXYzZ', shade=1.05)  # the board
F = MUD + 0.13
# a hand saw
things.quad([(-2.45, F, FLOOR + 1.32), (-1.85, F, FLOOR + 1.5), (-1.85, F, FLOOR + 1.64), (-2.45, F, FLOOR + 1.38)], 'cj_chromepipe',
            [(0, 1), (1, 1), (1, 0), (0, 0.6)], NORTH, False, 1.6)
things.box((-1.85, F - 0.005, FLOOR + 1.47), (-1.68, F + 0.025, FLOOR + 1.68), 'ar_leather', shade=1.6)
# a hammer and two spanners
things.box((-1.48, F, FLOOR + 1.3), (-1.44, F + 0.025, FLOOR + 1.66), 'ar_leather', shade=1.7)
things.box((-1.53, F, FLOOR + 1.66), (-1.39, F + 0.045, FLOOR + 1.72), 'ar_iron', shade=2.0)
for x, h in ((-1.3, 0.28), (-1.2, 0.22)):
    things.box((x, F, FLOOR + 1.68 - h), (x + 0.028, F + 0.015, FLOOR + 1.68), 'cj_chromepipe', shade=1.3)
    things.box((x - 0.02, F, FLOOR + 1.68), (x + 0.048, F + 0.015, FLOOR + 1.73), 'cj_chromepipe', shade=1.3)
things.box((-2.6, BENCH[1] + 0.1, FLOOR + 0.90), (-2.15, BENCH[1] + 0.34, FLOOR + 1.08), 'ar_red', shade=1.2)  # tool box
things.box((-2.48, BENCH[1] + 0.2, FLOOR + 1.08), (-2.27, BENCH[1] + 0.23, FLOOR + 1.14), 'ar_iron', shade=1.6)
for x, y in ((-1.65, BENCH[1] + 0.2), (-1.48, BENCH[1] + 0.34), (-1.3, BENCH[1] + 0.18)):
    things.turned((x, y, FLOOR + 0.90), ((0.05, 0), (0.05, 0.12)), 'alumox64', 8, 1.4)


def sack(x, y, high):
    """A full feed sack that stands: wider in the middle than at the floor, closed flat at the top, with a printed label."""
    rings = [(0.18, 0.13, 0), (0.23, 0.17, high * 0.25), (0.21, 0.15, high * 0.7), (0.2, 0.025, high), (0.22, 0.02, high + 0.07)]
    corners = lambda w, d, h: [np.array((x + a, y + b, FLOOR + h)) for a, b in ((-d, -w), (d, -w), (d, w), (-d, w))]
    for lower, upper in zip(rings, rings[1:]):
        low, up = corners(*lower), corners(*upper)
        for i in range(4):
            c = [low[i], low[(i + 1) % 4], up[(i + 1) % 4], up[i]]
            n = np.cross(c[1] - c[0], c[3] - c[0])
            things.quad(c, 'ar_burlap', [(0, 1), (1, 1), (1, 0), (0, 0)], n / np.linalg.norm(n), False, 1.35)
    things.quad(corners(*rings[-1]), 'ar_burlap', [(0, 1), (1, 1), (1, 0), (0, 0)], np.array((0.0, 0, 1)), False, 1.35)
    things.panel((x + 0.236, y, FLOOR + high * 0.4), EAST, 0.3, high * 0.62, 'ar_sack', 1.45)
    things.box((x - 0.034, y - 0.206, FLOOR + high - 0.012), (x + 0.034, y + 0.206, FLOOR + high + 0.012), 'ar_straw', shade=1.2)  # the string


sack(LEFT + 0.25, 4.6, 0.62)
sack(LEFT + 0.25, 5.1, 0.56)
sack(LEFT + 0.72, 5.12, 0.5)
things.boxes.append(((LEFT, 4.3, FLOOR), (LEFT + 0.9, BACK, FLOOR + 0.6)))
things.box((-2.95, BACK - 0.035, FLOOR + 1.62), (-2.05, BACK, FLOOR + 1.73), 'ar_wood', shade=1.2)
coats(BACK, -1, -2.95, 'ar_coat_brown', FLOOR + 0.85, FLOOR + 1.63)
coats(BACK, -1, -2.47, 'ar_coat_green', FLOOR + 0.98, FLOOR + 1.63)
boots(-2.82, BACK - 0.05, -1)
boots(-2.36, BACK - 0.12, -1)

# ---- furniture of the game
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


# kitchen: the counter along the back wall, which has no window. Fronts face the room.
fridge = stand(2147, 0.04, BACK - 0.43, 0)
note_at = building.local(np.vstack([fridge.world(q.v) for q in fridge.parts]))[:, 1].min()
door_note = Mesh()
door_note.panel((-0.08, note_at - 0.006, FLOOR + 1.38), (0, -1, 0), 0.24, 0.24, 'ar_note')
stand(2160, 1.29, BACK - 0.37, 0)                    # sink
sets.tap(p, (0.96, BACK - 0.12, 1.57), 270)            # behind the bowl of the sink
sets.cooker(p, (2.34, BACK - 0.02, FLOOR), 270)
stand(2156, 3.37, BACK - 0.37, 0)                    # cupboard with a worktop
stand(2822, 3.15, BACK - 0.4, 0, FLOOR + 1.06)       # clean plates
stand(2830, 3.72, BACK - 0.4, 0, FLOOR + 1.06)       # cups
# the table that they use
TABLE = (2.82, 3.02)
stand(2115, *TABLE, 90)
for x, y, degrees in ((2.02, 2.55, 180), (2.02, 3.5, 172), (2.82, 1.82, -95)):  # none in front of the window
    stand(2788, x, y, degrees)
stand(1486, 2.55, 3.15, 0, FLOOR + 0.8)

# sitting room
stand(2833, 1.67, -0.65, 90, FLOOR + 0.001)          # rug
stand(1763, ROOM + 0.42, -0.6, 90)                   # couch with its back to the bedroom wall
stand(1815, 1.87, -0.82, 0)                          # low table, with a free way between it and the couch
stand(2855, 1.77, -0.6, 25, FLOOR + 0.5)             # magazines
stand(2331, RIGHT - 0.4, 0.08, -90)                  # small table of the television
stand(1748, RIGHT - 0.42, 0.08, -90, FLOOR + 0.67)
stand(2046, RIGHT - 0.17, 1.27, -90, FLOOR + 0.72)   # gun cupboard on the wall
stand(2096, 2.3, -2.4, 143)                          # rocking chair, turned to the television
stand(1735, 2.1, 0.75, -38)                         # armchair that looks at the television

# bedroom
BED = (-2.62, WASH - 1.23)
stand(1801, *BED, 0)                                 # iron bed, head at the washroom wall
stand(2331, PART - 0.37, WASH - 0.34, 0)             # night stand
wardrobe = stand(2025, 0, 0, -90, middle=False)
smaller = []
for q in wardrobe.parts:
    q = copy.copy(q)
    q.v = q.v * (0.7, 0.7, 0.86)
    smaller.append(q)
wardrobe.parts, wardrobe.collision = smaller, None
v = building.local(np.vstack([wardrobe.world(q.v) for q in wardrobe.parts]))
move = np.array((PART - 0.02, WING + 1.05, FLOOR)) - (v[:, 0].max(), (v[:, 1].min() + v[:, 1].max()) / 2, v[:, 2].min())
wardrobe.position = wardrobe.position + p.world(move)[0] - p.world((0, 0, 0))[0]
stand(2842, -2.3, -3.45, 0, FLOOR + 0.001)           # rug at the foot of the bed
stand(2121, -3.3, -3.25, 62)                         # chair with his trousers
stand(2384, -3.28, -3.27, 62, FLOOR + 0.52)

# washroom
stand(2526, LEFT + 1.11, WASH + 0.6, 180)              # bath
stand(2514, -3.0, MUD - 0.31, 0)                     # toilet
stand(2523, -2.04, MUD - 0.23, 0)                    # basin with its taps

# back room
stand(1208, LEFT + 0.36, MUD + 0.46, 90)             # washing machine
stand(2713, -0.83, MUD + 0.34, 0)                    # bucket
stand(1650, -2.95, MUD + 0.22, 0)                    # petrol can


def lean(number, x, y, z, towards, degrees):
    """A long tool that leans against a wall. towards: the direction of the wall."""
    thing = stand(number, x, y, 0, z)
    a = math.radians(degrees)
    axis = np.cross(UP, towards)
    k = np.array(((0, -axis[2], axis[1]), (axis[2], 0, -axis[0]), (-axis[1], axis[0], 0)))
    r = np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k
    middle = building.local(thing.world(np.vstack([q.v for q in thing.parts]))).mean(0)
    thing.rows = thing.rows @ building.rows.T @ r.T @ building.rows
    low = building.local(thing.world(np.vstack([q.v for q in thing.parts])))
    now = low.mean(0)
    thing.position = thing.position + p.world((middle[0] - now[0], middle[1] - now[1], z - low[:, 2].min()))[0] - p.world((0, 0, 0))[0]


lean(2228, -0.7, BACK - 0.16, FLOOR, (0, 1, 0), 9)
lean(2237, -0.66, BACK - 0.45, FLOOR, (1, 0, 0), 9)

p.make([door_note.part()], (0, 0, 0), name='ar_farm_note')


def make_solid(thing):
    """A box around a model of the game that people would otherwise walk through."""
    v = building.local(np.vstack([thing.world(q.v) for q in thing.parts]))
    things.boxes.append((tuple(v.min(0)), tuple(v.max(0))))


for t in [t for t in p.room if t.number in (1208, 1720, 1801, 2788)] + [wardrobe]:
    make_solid(t)
archive = wardrobe.archive
p.model(wardrobe, 'ar_farm_wardrobe')
wardrobe.archive = archive

# ---- our models
p.make([shell.part()], (0, 0, 0), shell.collision(), name='ar_farm_rooms')
p.make([things.part()], (0, 0, 0), things.collision(), name='ar_farm_bits')
p.make([cloth.part()], (0, 0, 0), name='ar_farm_curtains')


# ---- doors
front_door = p.door('dark', (FRONT_DOOR[1] + 0.03, -3.36, FLOOR), 180, (-95, 95))
back_door = p.door('dark', (BACK_DOOR[0] - 0.03, 5.455, FLOOR), 0, (-95, 95))
p.door('panel', (PART + 0.05, INNER['bed'][0] - 0.03, FLOOR), 90)
p.door('panel', (PART + 0.05, INNER['wash'][0] - 0.03, FLOOR), 90)

# the glass is drawn last
glass_thing = p.make([panes.part()], (0, 0, 0), panes.collision(), name='ar_farm_glass')
glass_thing.flags = 0x4
for q in glass_thing.parts:
    q.day[:], q.night[:] = (200, 200, 200, 255), (105, 100, 90, 255)

# lamps: copies of the hanging lamp of the game, so that its glow does not shine through the roof
lamp = stand(2074, 0, 0, 0, 0, middle=False)
p.room.remove(lamp)
for q in lamp.parts:
    q.extension = dff.hide_glow_behind_walls(q)
for i, (x, y) in enumerate(((1.6, -1.1), (2.4, 3.1), (-2.1, -2.0), (-2.1, 1.0), (-2.1, 3.8))):
    t = scene.Thing(lamp.name, lamp.archive, p.world((x, y, CEILING - 0.245))[0], building.rows, lamp.parts, copy.copy(lamp.collision), lamp.number)
    p.model(t, 'ar_farm_lamp%d' % i)
    t.archive = lamp.archive  # the textures are those of the lamp of the game
    p.room.append(t)

# Large furniture of the game is only drawn from 30 to 50 m, and people would see it appear behind the windows.
for i, t in enumerate(p.room):
    size = np.ptp(np.vstack([t.world(q.v) for q in t.parts]), axis=0).max()
    if t not in p.new and t not in p.doors and size > 1.9 and assets.models()[t.number][2] < 60:
        archive = t.archive
        t.collision = copy.copy(t.collision)
        p.model(t, 'ar_farm_far%d' % i)
        t.archive = archive

# ---- the building: its doorways and windows, and the space inside
# The painted windows and doors go. The painted hatch in the washroom wall stays: it is a shutter, and it stays shut.
PAINTED = ('des_ntwnwin2', 'des_whitewin1', 'trail_win2', 'des_adobedoor1', 'des_adobedoor3')


def painted(q, i):
    return q.texture(i) in PAINTED and not (q.texture(i) == 'des_adobedoor3' and q.v[q.t[i]][:, 1].mean() < 3)


INSIDE = [((LEFT - 0.012, FRONT - 0.06, FLOOR - 0.1), (RIGHT + 0.012, BACK + 0.06, CEILING + 0.02)),
          ((LEFT - 0.012, WING - 0.012, FLOOR - 0.1), (PART + 0.012, FRONT, CEILING + 0.02))]  # no higher, so that the roof of the porch stays
STREET = ((0.27, -3.345, FLOOR - 0.03), (1.29, FRONT, 2.70))
YARD = ((-1.84, BACK, FLOOR - 0.03), (-0.76, 5.495, 2.70))
HOLES = []
for name, axis, outer, glass, inner, (s, e), (z0, z1), _ in WINDOWS:
    a, b = sorted((inner, reveal_end(outer, glass)))
    HOLES.append(((a, s, z0), (b, e, z1)) if axis == 0 else ((s, a, z0), (e, b, z1)))
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if not painted(q, i)])
    for low, high in INSIDE + HOLES + [STREET, YARD]:
        q = cut.part(q, low, high)
    parts.append(q)
solid = building.collision
wide = lambda o: ((o[0][0] - 0.05, o[0][1] - 0.05, o[0][2] - 0.04), (o[1][0] + 0.05, o[1][1] + 0.05, o[1][2]))
for low, high in [((LEFT - 0.012, FRONT - 0.012, FLOOR - 0.035), (RIGHT + 0.012, BACK + 0.012, CEILING + 0.02)),
                  ((LEFT - 0.012, WING - 0.012, FLOOR - 0.035), (PART + 0.012, FRONT, CEILING + 0.02)), wide(STREET), wide(YARD)] + HOLES:
    solid = cut.collision(solid, low, high)

# The model is used twice on the map. This placement gets a copy with its own number, and the map puts the copy here.
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_farm_house')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))
# The kit looks up the draw distance of the building by its number. The copy has the map data of the original.
assets.models()[ours.number] = (ours.name, ours.archive) + tuple(assets.models()[building.number][2:])

# ---- Open San Andreas
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))


def turned_box(x0, y0, x1, y1):
    """A box for [Indoor.]: straight sides around its middle, then turned by Rotation."""
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + FLOOR - 0.2,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + CEILING + 0.2)


def heading(dx, dy):
    """The way a person looks in the game, for a direction in the building."""
    d = p.world((dx, dy, 0))[0] - p.world((0, 0, 0))[0]
    return math.degrees(math.atan2(-d[0], d[1])) % 360


p.ini = '''[Indoor.FarmFernRidge]
Box=%(main)s
Rotation=%(angle).2f
Name=SVCUNT
Sky=12
Windows=1

[Indoor.FarmFernRidgeWest]
Box=%(west)s
Rotation=%(angle).2f
Name=SVCUNT
Sky=12
Windows=1
''' % {'main': turned_box(ROOM - 0.05, FRONT, RIGHT, BACK), 'west': turned_box(LEFT, WING, PART + 0.05, BACK), 'angle': ANGLE % 180}

# The farmer and his wife. He works outside during the day. They sit on the couch and look at the television.
h = life.Home(p)
for name, x, y in (('street', 0.78, -4.6), ('hall', 0.8, -2.5), ('by the couch', 0.85, -1.9), ('at the bedroom door', -0.3, -2.3),
                   ('bedroom', -1.1, -2.3), ('before the couch', 0.85, 0.0), ('middle', 1.0, 1.55), ('passage', 0.12, 1.9),
                   ('kitchen', 0.12, 3.6), ('counter', 1.1, 3.85)):
    h.point(name, x, y, FLOOR)
h.link('street', 'hall', 'by the couch', 'at the bedroom door', 'bedroom')
h.link('hall', 'before the couch', 'middle', 'passage', 'kitchen', 'counter')
# The seat of the couch is 0.50 m high, and the mattress 0.62 m.
h.spot('couch', 'by the couch', (0.07, -0.95), (1, 0), 'sit', FLOOR, up=0.13)
h.spot('bed', 'bedroom', (-2.3, -1.2), (1, 0), 'sleep_left', FLOOR, up=-0.09)
h.spot('cooker', 'counter', (1.85, 4.2), (0, 1), 'stand', FLOOR)
h.spot('sink', 'counter', (1.25, 4.2), (0, 1), 'wash', FLOOR)
h.away(0.8, -12, 0)
h.away(2.2, -14, 0)
h.person(158, 'man', {6: 'couch', 7: 'out', 18: 'couch', 22: 'bed'})
h.person(196, 'woman', {6: ('cooker', 'sink'), 22: 'couch'})
music.add(p, 'television', (3.45, 0.08, FLOOR + 1.0), 'WCTR', hours=(18, 22), volume=0.35, reach=9)

# ---- what must work
p.street = p.world((0.35, -7.6, 0.1))[0]
p.opening((FRONT_DOOR[0], -3.49, FLOOR), (FRONT_DOOR[1], FRONT, DOOR_TOP))
p.opening((BACK_DOOR[0], BACK, FLOOR), (BACK_DOOR[1], 5.64, DOOR_TOP))
for name, axis, outer, glass, inner, (s, e), (z0, z1), _ in WINDOWS:
    a, b = sorted((inner, outer))
    p.opening((a, s, z0) if axis == 0 else (s, a, z0), (b, e, z1) if axis == 0 else (e, b, z1), axis)
spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'inside the front door': spot(0.8, -2.6), 'in front of the television': spot(2.6, -0.1),
           'at the gun cupboard': spot(3.4, 1.5), 'at the sink': spot(1.3, 4.2), 'at the fridge': spot(0.1, 4.1), 'behind the table': spot(3.6, 3.0),
           'at the stove': spot(1.05, 1.9), 'bedroom': spot(-0.95, -2.3), 'at the wardrobe': spot(-1.85, -4.3),
           'washroom': spot(-1.6, 1.0), 'back room': spot(-1.6, 3.7), 'behind the back door': p.world((-1.3, 7.2, 0.1))[0]}
eye = lambda x, y: p.world((x, y, FLOOR + 1.65))[0]
EYES = [eye(*q) for q in ((0.8, -2.3), (2.4, -0.9), (0.6, 1.4), (1.6, 4.3), (3.5, 1.9), (-1.5, -2.3), (-2.4, -4.2), (-1.3, 0.9), (-1.6, 3.6),
                          (-1.3, 4.7))]


def shot(eye_at, target, fov=85, size=(800, 500), cut_at=None):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov, cut=None if cut_at is None else building.position[2] + cut_at)


def sheet(shots, size=(800, 500)):
    image = Image.new('RGB', (2 * size[0], (len(shots) + 1) // 2 * size[1]))
    for i, s in enumerate(shots):
        image.paste(shot(s[0], s[1], s[2] if len(s) > 2 else 85, size, *s[3:]), (size[0] * (i % 2), size[1] * (i // 2)))
    return image


VIEWS = (((3.5, -11.5, 3.2), (0.2, -2.0, 2.0), 60), ((-9.5, 10.0, 3.5), (0.0, 1.0, 1.8), 60),
         ((0.3, -2.7, 2.15), (2.6, 2.6, 1.0), 90), ((3.6, -2.7, 2.15), (0.2, 0.3, 1.0), 90),
         ((-0.1, 1.2, 2.25), (2.6, 4.6, 0.9), 90), ((3.7, 4.4, 2.25), (0.2, 1.8, 1.0), 90),
         ((-0.75, -2.5, 2.2), (-3.0, -0.9, 0.9), 95), ((-3.3, -2.9, 2.2), (-1.4, -5.0, 1.0), 95),
         ((-0.8, 1.55, 2.3), (-3.0, 0.5, 0.8), 100), ((-0.75, 4.9, 2.2), (-2.9, 2.6, 0.9), 95),
         ((0.2, 0.0, 17.5), (0.2, 0.02, 0), 45, CEILING - 0.05), ((-3.3, 2.6, 2.2), (-1.0, 5.4, 1.0), 90))


if __name__ == '__main__':
    # With "views" or "progress" we only draw pictures, so that each run stays short.
    if 'views' in sys.argv:
        sheet(VIEWS).save(os.path.join(p.save(), 'views.png'))
    elif 'progress' in sys.argv:
        shot((0.2, -2.6, 2.2), (2.4, 3.0, 1.0), 92, (1600, 900)).save(os.path.join(p.save(), 'progress.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
