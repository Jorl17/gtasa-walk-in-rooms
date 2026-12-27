"""The shed of the old logging yard west of Dillimore (model ce_oldhut02), as the workshop of a woman who has never seen snow
and makes snow globes.

In the frame of the building, the end with the old barn door is at -x and the porch is at +y. The barn door becomes a board
wall with a door of a real size and a window, and the hatch on the porch side becomes a wide window. The shelves with the
globes are along the long wall at -y, so people see them from the door and through the window from the porch."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import cut
import dff
import life
import moving
import pictures
import scene
import sets
from place import Place

p = Place('SnowGlobeMaker', 'ce_oldhut02', (-752, -133), 101100)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'SnowGlobeMaker')
UP = np.array((0.0, 0, 1))

# Heights are in the frame of the building. The ground at the door is at -2.11.
FL = -2.08
X0, X1 = -6.50, 6.37            # inner faces of the walls at the two ends
Y0, Y1 = -3.68, 0.60            # inner faces of the long walls: Y0 has the shelves, Y1 has the porch behind it
OUTER, END_OUTER = 0.96, -6.715  # outer faces of the porch wall and of the end wall with the door


def ceiling(y):
    """The height of the ceiling, which follows the roof down to the porch."""
    return 0.58 - 0.2 * (y - Y1)


def H(z):
    """A height over the floor."""
    return FL + z


# ---------------------------------------------------------------- textures
WHITE = 'ar_sg_white'
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, amount, seed):
    noise = np.random.default_rng(seed).normal(0, amount, (image.height, image.width, 1))
    a = np.asarray(image).astype(float)
    a[..., :3] += noise
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), image.mode)


def boards(base, seam, count, seed, across=False):
    """Planks side by side, each a little lighter or darker."""
    rng = random.Random(seed)
    image = Image.new('RGB', (256, 256), base)
    d = ImageDraw.Draw(image)
    step = 256 // count
    for i in range(count):
        k = rng.uniform(0.9, 1.07)
        d.rectangle((i * step, 0, i * step + step - 1, 255), fill=tuple(min(255, int(c * k)) for c in base))
        d.line((i * step, 0, i * step, 255), fill=seam, width=2)
        for _ in range(7):
            x, y = i * step + rng.randint(5, step - 5), rng.randint(0, 200)
            d.line((x, y, x + rng.randint(-2, 2), y + rng.randint(20, 55)), fill=tuple(int(c * 0.86) for c in base))
        y = rng.randint(20, 236)
        d.line((i * step, y, i * step + step, y), fill=seam, width=2)
    if across:
        image = image.rotate(90)
    return grain(image, 5, seed)


p.texture(WHITE, grain(Image.new('RGB', (32, 32), (250, 250, 250)), 4, 9), plain=True)
p.texture('ar_sg_wall', boards((204, 196, 176), (150, 140, 122), 8, 1), plain=True)
p.texture('ar_sg_floor', boards((138, 100, 66), (80, 56, 36), 8, 2), plain=True)
p.texture('ar_sg_wood', boards((150, 108, 70), (108, 76, 48), 5, 3, across=True), plain=True)
p.texture('ar_sg_barn', boards((92, 82, 70), (48, 42, 36), 8, 4), plain=True)
p.texture('ar_sg_roof', boards((128, 108, 86), (74, 60, 46), 8, 5, across=True), plain=True)


def rug():
    rng = random.Random(8)
    image = Image.new('RGB', (128, 128), (120, 62, 52))
    d = ImageDraw.Draw(image)
    colours = ((150, 70, 56), (70, 86, 110), (190, 170, 130), (96, 56, 50), (86, 108, 92))
    y = 0
    while y < 128:
        h = rng.randint(4, 11)
        d.rectangle((0, y, 127, y + h), fill=rng.choice(colours))
        y += h + 1
    return grain(image, 14, 8)


p.texture('ar_sg_rug', rug(), plain=True)

# ---- the pictures in the globes: photos from the game under falling snow. name -> eye, target, field of view
PHOTOS = {'bridge': ((-2850, 1420, 70), (-2680, 1650, 55), 55), 'letters': ((1413, -960, 110), (1413, -805, 84), 44),
          'ferris': ((445, -2030, 26), (389, -2028, 24), 48), 'cactus': (None, None, None),
          'trailer': ((-128, 843, 24), (-121, 857, 18), 65), 'petrol': ((640, 1668, 12), (622, 1680, 7), 65),
          'windmill': ((-430, 600, 35), (-464, 633, 30), 55), 'church': ((2215, -75, 36), (2257, -52, 32), 60),
          'diner': ((-2154, -2478, 35), (-2154, -2453, 31), 65), 'watertower': ((-135, -105, 18), (-120, -78, 14), 60),
          'sawmill': ((-1960, -2340, 55), (-2001, -2388, 38), 60), 'observatory': ((1185, -1990, 95), (1205, -2040, 75), 60),
          'chiliad': ((-1900, -1200, 250), (-2320, -1640, 420), 55), 'lv': ((2060, 1350, 45), (2100, 1600, 40), 65),
          'sfhill': ((-2100, 900, 110), (-2020, 1110, 65), 50), 'dam': ((-690, 1900, 90), (-750, 2080, 45), 60)}
CELLS = list(PHOTOS)


def photo(name):
    """A photo taken in the game, kept in a file so that it is taken once."""
    saved = os.path.join(OUT, 'photos', name + '.png')
    if not os.path.exists(saved):
        os.makedirs(os.path.dirname(saved), exist_ok=True)
        eye, target, fov = PHOTOS[name]
        if eye is None:  # a clump of cactus before the red hills of the desert
            eye, target, fov = (-752.1, 1573.6, 27.2), (-754, 1575, 26.6), 55
        pictures.photo(eye, target, (256, 256), radius=200, fov=fov, lod=True).save(saved)
    return Image.open(saved).convert('RGB')


def globe_sheet():
    """16 round pictures: a photo, snow on the ground and in the air, and the shine of the glass."""
    sheet = Image.new('RGB', (512, 512), (190, 206, 214))
    for i, name in enumerate(CELLS):
        rng = random.Random(i)
        part = (0, 10, 256, 250) if name == 'letters' else (44, 48, 212, 216)  # the sign is as wide as its photo
        a = np.asarray(photo(name).crop(part).resize((128, 128), Image.LANCZOS)).astype(float)
        # A dark blue evening sky, against which the flakes show.
        sky = (a[..., 2] > 150) & (a[..., 2] > a[..., 0] + 25)
        a[sky] *= (0.5, 0.52, 0.66)
        y, x = np.mgrid[0:128, 0:128]
        # Snow covers what is light or green near the ground, and more the lower it is.
        cover = np.clip((y - 76) / 40.0, 0, 0.4)[..., None]
        a = a * (1 - cover) + np.array((236, 240, 246)) * cover
        drift = y > 108 + 5 * np.sin(x / 13.0 + i) + 3 * np.sin(x / 5.0)
        a[drift] = (238, 242, 248)
        cell = Image.fromarray(a.astype(np.uint8))
        d = ImageDraw.Draw(cell)
        for _ in range(70):
            px, py, r = rng.uniform(8, 120), rng.uniform(8, 108), rng.choice((0.7, 1.0, 1.5))
            d.ellipse((px - r, py - r, px + r, py + r), fill=(250, 252, 255))
        d.ellipse((1, 1, 126, 126), outline=(196, 218, 228), width=4)
        d.arc((34, 24, 94, 84), 195, 250, fill=(255, 255, 255), width=4)  # the shine, inside what the sides repeat
        sheet.paste(cell, (i % 4 * 128, i // 4 * 128))
    return sheet


p.texture('ar_sg_globes', globe_sheet(), plain=True)


# ---- labels, small cards and the sign, on one sheet. name -> (left, top, right, bottom) in pixels
TOWNS = ('LOS SANTOS', 'SAN FIERRO', 'LAS VENTURAS', 'RED COUNTY', 'BONE COUNTY', 'WHETSTONE')
RECTS = {}


def label_sheet():
    image = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)

    def put(name, box, text=None, size=30, face='georgiab', paper=(236, 228, 204), ink=(46, 36, 30)):
        RECTS[name] = box
        if text is None:
            return
        d.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=paper + (255,), outline=(150, 128, 96, 255), width=2)
        lines = text.split('\n')
        f = font(size, face)
        step = size * 1.2
        top = (box[1] + box[3]) / 2 - step * len(lines) / 2
        for i, line in enumerate(lines):
            w = d.textlength(line, font=f)
            assert w < (box[2] - box[0]) * 0.9, line
            d.text(((box[0] + box[2] - w) / 2, top + i * step), line, font=f, fill=ink + (255,))

    for i, town in enumerate(TOWNS):
        put(town, (i % 2 * 256, i // 2 * 48, i % 2 * 256 + 256, i // 2 * 48 + 48), town, 25)
    put('soft', (0, 144, 128, 200), 'soft', 32, 'segoepr')
    put('wet', (128, 144, 256, 200), 'wet', 32, 'segoepr')
    put('stays', (256, 144, 512, 200), 'the kind that stays', 21, 'segoepr')
    put('tag', (0, 200, 256, 328), 'gift, 1976\ndo not eat', 38, 'segoepr', (244, 240, 226), (32, 40, 96))
    put('sign', (0, 328, 512, 420), 'SNOW GLOBES', 52, 'georgiab', (50, 72, 96), (238, 240, 244))
    put('vinewood', (0, 420, 256, 468))
    f = font(40, 'arialbd')
    d.text((128 - d.textlength('VINEWOOD', font=f) / 2, 421), 'VINEWOOD', font=f, fill=(248, 248, 244, 255))
    put('wheel', (256, 200, 384, 328))
    cx, cy = 320, 264
    for k in range(12):
        a = k * math.pi / 6
        d.line((cx, cy, cx + 52 * math.cos(a), cy + 52 * math.sin(a)), fill=(150, 156, 168, 255), width=3)
        d.ellipse((cx + 52 * math.cos(a) - 8, cy + 52 * math.sin(a) - 8, cx + 52 * math.cos(a) + 8, cy + 52 * math.sin(a) + 8),
                  fill=((190, 60, 50, 255), (60, 90, 160, 255), (210, 170, 60, 255))[k % 3])
    d.ellipse((cx - 52, cy - 52, cx + 52, cy + 52), outline=(236, 236, 240, 255), width=5)
    return image


p.texture('ar_sg_labels', label_sheet())


def letter(lines, sign, marks, seed, paper=(238, 232, 212), ink=(36, 42, 88), face='segoepr', size=27):
    """A letter written by hand on a sheet. marks: words to underline, with a red pencil."""
    image = Image.new('RGB', (512, 512), paper)
    d = ImageDraw.Draw(image)
    y = 36
    f = font(size, face)
    for line in lines + ('', sign):
        assert d.textlength(line, font=f) < 450, line
        d.text((34, y), line, font=f, fill=ink)
        for word in marks:
            if word in line:
                left = 34 + d.textlength(line[:line.index(word)], font=f)
                right = left + d.textlength(word, font=f)
                d.line((left, y + size * 1.32, right, y + size * 1.28), fill=(176, 40, 34), width=4)
        y += int(size * 1.6)
    return grain(image, 3, seed)


LETTERS = (
    letter(('Dear friend,', 'You ask what it sounds like.', 'It sounds like nothing at all.', 'That is how you know', 'it has started.'),
           'Astrid, Tromso', ('nothing at all',), 1),
    letter(('Your woman in Norway', 'is wrong. It squeaks.', 'Under boots it squeaks', 'so loud that the dog', 'looks round.'),
           'Piotr, Yakutsk', ('wrong', 'squeaks'), 2, (226, 230, 232), (30, 30, 34), 'segoepr'),
    letter(('At night it is not white.', 'It is blue, and orange', 'under the lamps.', 'Please do not make it', 'all white.'),
           'Mr. Sato, Sapporo', ('not white', 'blue'), 3, (242, 236, 222), (20, 60, 70)),
    letter(('By noon the plows have', 'made it grey. Get up early', 'if you want it the way', 'your globes have it.', 'It is soft then. Not wet.'),
           'June, Liberty City', ('grey', 'soft'), 4, (232, 224, 196)),
)
sheet = Image.new('RGB', (1024, 1024))
for i, image in enumerate(LETTERS):
    sheet.paste(image, (i % 2 * 512, i // 2 * 512))
p.texture('ar_sg_letters', sheet)


def test_sheet(number, results, best):
    image = Image.new('RGB', (256, 256), (240, 238, 228))
    d = ImageDraw.Draw(image)
    d.text((16, 10), 'FLAKES, test %d' % number, font=font(22, 'segoepr'), fill=(36, 36, 40))
    for i, (kind, seconds) in enumerate(results):
        y = 52 + 30 * i
        d.line((10, y, 246, y), fill=(170, 170, 180))
        d.text((16, y + 2), kind, font=font(19, 'segoepr'), fill=(36, 42, 88))
        d.text((180, y + 2), seconds, font=font(19, 'segoepr'), fill=(36, 42, 88))
    d.ellipse((168, 48 + 30 * best, 232, 82 + 30 * best), outline=(176, 40, 34), width=3)
    return image


sheet = Image.new('RGB', (512, 256))
sheet.paste(test_sheet(41, (('wax, fine', '9 s'), ('wax, coarse', '4 s'), ('eggshell', '3 s'), ('soap', 'melts'),
                            ('sugar', 'NO'), ('wax + wax', '14 s')), 5), (0, 0))
sheet.paste(test_sheet(42, (('in cold water', '11 s'), ('in warm water', '6 s'), ('+ one drop oil', '16 s'),
                            ('+ two drops', 'sticks'), ('bone, ground', 'grey'), ('candle stub', '8 s')), 2), (256, 0))
p.texture('ar_sg_test', sheet)
p.texture('ar_sg_reply', letter(('Dear Astrid,', 'if it sounds like nothing,', 'how did you hear', 'that it had started?'), 'yours',
                                ('nothing',), 5))
sets.glass(p, 'ar_sg_glass')


# ---------------------------------------------------------------- faces
s = sets.Set(p, 'snow globes', (0, 0, 0), 270, 7)  # turned like this, a set has the coordinates of the building
m = s.mesh
rng = random.Random(1976)


def face(points, normal, texture=WHITE, colour=(255, 255, 255), light=1.0, mesh=None, **options):
    (mesh or m).face(points, normal, texture, colour, light=light, **options)


def box(low, high, colour=(255, 255, 255), texture=WHITE, skip='', solid=False, tile=1.0, light=1.0, mesh=None):
    (mesh or m).box(low, high, texture, colour, tile, solid, skip, light=light)


def card(centre, normal, width, height, rect, texture='ar_sg_labels', size=(512, 512), up=UP, mesh=None, light=1.05):
    """A flat picture with the part `rect` of a sheet, read correctly from the side of `normal`."""
    n, up = np.asarray(normal, float), np.asarray(up, float)
    right = np.cross(up, n)
    right /= np.linalg.norm(right)
    up = np.cross(n, right)
    up /= np.linalg.norm(up)
    c = np.asarray(centre, float)
    corners = [c - right * width / 2 - up * height / 2, c + right * width / 2 - up * height / 2,
               c + right * width / 2 + up * height / 2, c - right * width / 2 + up * height / 2]
    u0, v0, u1, v1 = (rect[0] / size[0], rect[1] / size[1], rect[2] / size[0], rect[3] / size[1])
    face(corners, n, texture, light=light, mesh=mesh, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


def ring(centre, radius, sides, turn=0.0):
    c = np.asarray(centre, float)
    return [c + radius * np.array((math.cos(turn + 2 * math.pi * k / sides), math.sin(turn + 2 * math.pi * k / sides), 0))
            for k in range(sides)]


def tube(centre, r0, r1, z0, z1, colour, sides=10, texture=WHITE, caps=True, light=1.0, mesh=None):
    """An upright round body from height z0 to z1, around the point (x, y)."""
    low, high = ring((*centre, z0), r0, sides), ring((*centre, z1), r1, sides)
    for i in range(sides):
        j = (i + 1) % sides
        out = (low[i] + low[j]) / 2 - (*centre, z0)
        shade = 0.8 + 0.25 * max(0.0, out[1] / (np.linalg.norm(out) + 1e-9))
        points = [low[i], low[j], high[j], high[i]] if r1 > 0.001 else [low[i], low[j], np.array((*centre, z1))]
        face(points, out, texture, colour, light * shade, mesh=mesh)
    if caps and r1 > 0.001:
        face(high, UP, texture, colour, light * 1.1, mesh=mesh)


# ---------------------------------------------------------------- the small globes
def cell_uv(cell, dx, dz):
    """The point of the globe sheet for a point of a globe, dx and dz from -1 to 1 from its middle."""
    return ((cell % 4 + 0.5 + 0.47 * dx) / 4, (cell // 4 + 0.5 - 0.47 * dz) / 4)


BASES = ((110, 70, 44), (80, 50, 34), (62, 78, 70), (120, 40, 36), (44, 56, 84), (150, 118, 70))
globes = 0


def low_globe(at, radius, cell, front, base, whole=False, mesh=m):
    """A small closed ball on a closed foot, with a picture on its front. at: the middle of the foot on what it stands on.
    front: the direction from which people see it, along y. whole: people can also see it from behind. Without it we leave out
    what looks straight at the wall, except the top, which people can see from above."""
    global globes
    globes += 1
    x, y, z = at
    n = np.array((0.0, front, 0))
    right = np.cross(UP, n)
    foot, low = 0.045, math.radians(-55)
    centre = np.array((x, y, z + foot - radius * math.sin(low)))
    # Five sides, with a flat one at the back.
    angles = [math.radians(a) for a in (18, 90, 162, 234, 306, 378)]
    out = lambda a: right * math.cos(a) + n * math.sin(a)

    def point(a, lat):
        dx, dz = math.cos(lat) * math.cos(a), math.sin(lat)
        return centre + (out(a) * math.cos(lat) + UP * dz) * radius, cell_uv(cell, dx, dz)

    lats = (low, 0.0, math.radians(48), math.pi / 2)
    for i, (a, b) in enumerate(zip(angles, angles[1:])):
        picture = i != 3 or whole  # the picture goes round to the sides, and the back is plain blue
        hidden = i == 3 and not whole
        for lat0, lat1 in zip(lats, lats[1:]):
            if hidden and lat1 < 1.5:  # behind the ball, where the boards hide it from above and below
                continue
            corners = [point(a, lat0), point(b, lat0), point(b, lat1), point(a, lat1)]
            if lat1 > 1.5:
                corners = corners[:3]
            points = [c[0] for c in corners]
            normal = sum(points) / len(points) - centre
            if picture:
                face(points, normal, 'ar_sg_globes', light=1.1, mesh=mesh, uv=[c[1] for c in corners])
            else:
                face(points, normal, WHITE, (80, 112, 170), 0.95 + 0.2 * max(normal[2], 0) / radius, mesh=mesh)
        if hidden:
            continue
        rim, wide = radius * math.cos(low), radius * 0.8
        quad = [np.array((x, y, z)) + out(a) * wide, np.array((x, y, z)) + out(b) * wide,
                np.array((x, y, z + foot)) + out(b) * rim, np.array((x, y, z + foot)) + out(a) * rim]
        face(quad, out((a + b) / 2), WHITE, base, 0.8 + 0.25 * max(0.0, math.sin((a + b) / 2)), mesh=mesh)


# ---------------------------------------------------------------- glass globes with a little scene inside
glass = sets.Set(p, 'globe glass', (0, 0, 0), 270, 7).mesh


def sphere(centre, radius, around, stacks, lowest=-1.0, mesh=glass):
    """A ball of glass seen from outside only, so that there is one sheet of glass before what is inside. lowest: the sine of
    the latitude where it ends at the bottom."""
    centre = np.asarray(centre, float)
    lats = np.linspace(math.asin(lowest), math.pi / 2, stacks + 1)
    point = lambda lat, k: centre + radius * np.array((math.cos(lat) * math.cos(2 * math.pi * k / around),
                                                       math.cos(lat) * math.sin(2 * math.pi * k / around), math.sin(lat)))
    for a, b in zip(lats, lats[1:]):
        for k in range(around):
            corners = [point(a, k), point(a, k + 1), point(b, k + 1), point(b, k)]
            if b > math.pi / 2 - 0.01:
                corners = corners[:3]
            elif a < -math.pi / 2 + 0.01:
                corners = [corners[0], corners[2], corners[3]]
            middle = sum(corners) / len(corners)
            uv = [((q[0] + q[1]) * 3, -q[2] * 3) for q in corners]
            face(corners, middle - centre, 'ar_sg_glass', light=1.4, mesh=mesh, uv=uv)


WHITE_SNOW = (244, 247, 252)


def scene_in(kind, x, y, z, k, front, mesh=m):
    """A tiny scene on the snow at (x, y, z). k: its size, about the radius of the globe. front: the direction along y from
    which people look."""
    n = np.array((0.0, front, 0))
    right = np.cross(UP, n)

    def at(u, d, w):
        return np.array((x, y, z)) + right * u * k + n * d * k + UP * w * k

    def block(u0, u1, d0, d1, w0, w1, colour):
        low, high = np.minimum(at(u0, d0, w0), at(u1, d1, w1)), np.maximum(at(u0, d0, w0), at(u1, d1, w1))
        box(low, high, colour, skip='z', mesh=mesh, light=1.15)

    def tri(corners, colour):
        face([at(*c) for c in corners], n, WHITE, colour, 1.15, mesh=mesh)

    def tree(u, d, size):
        base = at(u, d, 0)
        for i, (w0, w1, r) in enumerate(((0.1, 0.55, 0.22), (0.35, 0.85, 0.16))):
            tube((base[0], base[1]), r * size * k, 0.0, base[2] + w0 * size * k, base[2] + w1 * size * k,
                 (44, 96, 62) if i == 0 else (70, 128, 90), sides=5, mesh=mesh, light=1.1)

    if kind == 'bridge':
        red = (196, 62, 44)
        for u in (-0.38, 0.38):
            block(u - 0.05, u + 0.05, -0.05, 0.05, 0.0, 0.85, red)
        block(-0.8, 0.8, -0.09, 0.09, 0.24, 0.3, (120, 50, 40))
        for a, b in ((-0.8, -0.38), (-0.38, 0.0), (0.0, 0.38), (0.38, 0.8)):
            high_a = abs(abs(a) - 0.38) < 0.01
            tri(((a, 0.06, 0.82 if high_a else 0.34), (b, 0.06, 0.82 if not high_a else 0.34), (b, 0.06, 0.77 if not high_a else 0.3)), red)
    elif kind == 'letters':
        hill = (96, 140, 84)
        tri(((-0.82, -0.2, 0), (0.82, -0.2, 0), (0, -0.2, 0.72)), hill)
        card(at(0, 0.02, 0.3), n, 1.45 * k, 0.27 * k, RECTS['vinewood'], mesh=mesh, light=1.25)
        for u in (-0.4, 0.0, 0.4):
            block(u - 0.015, u + 0.015, -0.02, 0.01, 0.0, 0.2, (90, 80, 70))
    elif kind == 'cactus':
        green = (64, 134, 74)
        block(-0.09, 0.09, -0.09, 0.09, 0.0, 0.85, green)
        for side, low, high in ((-1, 0.3, 0.68), (1, 0.45, 0.78)):
            block(min(side * 0.09, side * 0.3), max(side * 0.09, side * 0.3), -0.055, 0.055, low, low + 0.11, green)
            block(side * 0.3 - 0.055, side * 0.3 + 0.055, -0.055, 0.055, low + 0.11, high, green)
    elif kind == 'ferris':
        card(at(0, 0, 0.55), n, 1.1 * k, 1.1 * k, RECTS['wheel'], mesh=mesh, light=1.2)
        for u in (-0.32, 0.32):
            tri(((u - 0.07, 0.03, 0), (u + 0.07, 0.03, 0), (u * 0.1, 0.03, 0.55)), (200, 204, 214))
    elif kind == 'trailer':
        block(-0.55, 0.55, -0.22, 0.14, 0.13, 0.55, (208, 214, 218))
        block(-0.58, 0.58, -0.25, 0.17, 0.55, 0.62, (120, 140, 160))
        for u, w0, w1, c in ((-0.33, 0.3, 0.46, (70, 96, 130)), (0.3, 0.3, 0.46, (70, 96, 130)), (0.0, 0.13, 0.45, (150, 84, 60))):
            tri(((u - 0.1, 0.15, w0), (u + 0.1, 0.15, w0), (u + 0.1, 0.15, w1)), c)
            tri(((u - 0.1, 0.15, w0), (u + 0.1, 0.15, w1), (u - 0.1, 0.15, w1)), c)
        for u in (-0.3, 0.3):
            block(u - 0.09, u + 0.09, 0.08, 0.16, 0.0, 0.14, (40, 40, 44))
    elif kind == 'petrol':
        block(-0.66, 0.66, -0.3, 0.3, 0.6, 0.73, (196, 52, 44))
        for u in (-0.45, 0.45):
            block(u - 0.035, u + 0.035, -0.05, 0.02, 0.0, 0.6, (220, 222, 226))
        for u in (-0.17, 0.17):
            block(u - 0.08, u + 0.08, -0.03, 0.12, 0.0, 0.34, (232, 196, 60))
    elif kind == 'church':
        block(-0.3, 0.45, -0.22, 0.14, 0.0, 0.36, (232, 228, 216))
        tri(((-0.33, 0.15, 0.36), (0.48, 0.15, 0.36), (0.075, 0.15, 0.62)), (130, 62, 50))
        block(-0.52, -0.3, -0.16, 0.1, 0.0, 0.62, (232, 228, 216))
        tri(((-0.55, 0.11, 0.62), (-0.27, 0.11, 0.62), (-0.41, 0.11, 0.98)), (90, 100, 124))
    elif kind == 'trees':
        for u, d, size in ((-0.4, -0.1, 0.95), (0.05, 0.1, 0.7), (0.42, -0.15, 0.85)):
            tree(u, d, size)
    elif kind == 'watertower':
        for u in (-0.2, 0.2):
            tri(((u - 0.04, 0.05, 0), (u + 0.04, 0.05, 0), (u * 0.6, 0.05, 0.5)), (110, 84, 60))
        c = at(0, 0, 0)
        tube((c[0], c[1]), 0.24 * k, 0.24 * k, c[2] + 0.48 * k, c[2] + 0.74 * k, (170, 130, 86), sides=7, caps=False, mesh=mesh)
        tube((c[0], c[1]), 0.28 * k, 0.0, c[2] + 0.74 * k, c[2] + 0.94 * k, (110, 70, 56), sides=7, mesh=mesh)
    elif kind == 'windmill':
        tri(((-0.18, 0, 0), (0.18, 0, 0), (0, 0, 0.62)), (130, 120, 108))
        for i in range(5):
            a, b = 2 * math.pi * i / 5, 2 * math.pi * i / 5 + 0.5
            tri(((0, 0.03, 0.66), (0.3 * math.cos(a), 0.03, 0.66 + 0.3 * math.sin(a)),
                 (0.3 * math.cos(b), 0.03, 0.66 + 0.3 * math.sin(b))), (214, 214, 220))


def near_globe(at, kind, radius=0.108, front=1, base=(96, 60, 40)):
    """A globe that people look into. at: the middle of its foot on what it stands on."""
    global globes
    globes += 1
    x, y, z = at
    tube((x, y), radius * 0.9, radius * 0.72, z, z + 0.05, base, sides=8)
    centre = np.array((x, y, z + 0.05 + radius * 0.9))
    sphere(centre, radius, 8, 5, lowest=-0.9)
    floor = centre[2] - radius * 0.56
    disc = ring((x, y, floor), radius * 0.8, 8)
    face(disc, UP, WHITE, WHITE_SNOW, 1.2)
    tube((x, y), radius * 0.45, radius * 0.8, z + 0.05, floor, WHITE_SNOW, sides=8, caps=False, light=1.1)
    if kind:
        scene_in(kind, x, y, floor, radius * 0.92, front)


# ---------------------------------------------------------------- the shell of the room
def wall_with_holes(axis, at, span, low, high, facing, holes, texture, tile):
    """An upright wall at `at` on `axis`, from span[0] to span[1] along the other axis, with holes (from, to, z0, z1)."""
    along = sorted({*span, *(h[i] for h in holes for i in (0, 1))})
    up = sorted({low, high, *(h[i] for h in holes for i in (2, 3))})
    normal = np.zeros(3)
    normal[axis] = facing
    for a, b in zip(along, along[1:]):
        for z0, z1 in zip(up, up[1:]):
            if any(h[0] < (a + b) / 2 < h[1] and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                continue
            corners = []
            for u, z in ((a, z0), (b, z0), (b, z1), (a, z1)):
                q = [0, 0, z]
                q[axis], q[1 - axis] = at, u
                corners.append(q)
            face(corners, normal, texture, tile=tile)


# The openings: (from, to, z0, z1) along the wall.
DOOR = (-2.0, -1.11, FL - 0.005, H(2.07))
END_WINDOW = (-0.75, 0.05, H(1.0), H(2.0))
# The porch side of the old shed has a wide hatch, and it becomes the window.
HATCH = (-3.21, 3.12)
WX, WW, SILL, TALL = sum(HATCH) / 2, HATCH[1] - HATCH[0], 1.2, 1.15

wall_with_holes(1, Y1, (X0, X1), FL, ceiling(Y1), -1,
                [(*HATCH, H(SILL), H(SILL + TALL))], 'ar_sg_wall', 1.6)
wall_with_holes(1, Y0, (X0, X1), FL, ceiling(Y0), 1, [], 'ar_sg_wall', 1.6)
for x, facing, holes in ((X0, 1, [DOOR, END_WINDOW]), (X1, -1, [])):
    top = ceiling(Y1)
    wall_with_holes(0, x, (Y0, Y1), FL, top, facing, holes, 'ar_sg_wall', 1.6)
    face([(x, Y0, top), (x, Y1, top), (x, Y0, ceiling(Y0))], (facing, 0, 0), 'ar_sg_wall', tile=1.6)
face([(X0, Y0, ceiling(Y0)), (X1, Y0, ceiling(Y0)), (X1, Y1, ceiling(Y1)), (X0, Y1, ceiling(Y1))], (0, -0.2, -1), 'ar_sg_roof',
     light=0.85, tile=1.6)
for x in (-4.3, -2.0, 0.4, 2.8, 4.9):  # rafters
    lo, hi = x - 0.06, x + 0.06
    a, b = ceiling(Y0), ceiling(Y1)
    for side, fx in ((lo, -1), (hi, 1)):
        face([(side, Y0, a), (side, Y1, b), (side, Y1, b - 0.09), (side, Y0, a - 0.09)], (fx, 0, 0), 'ar_sg_wood', (160, 140, 120), tile=1.0)
    face([(lo, Y0, a - 0.09), (hi, Y0, a - 0.09), (hi, Y1, b - 0.09), (lo, Y1, b - 0.09)], (0, -0.2, -1), 'ar_sg_wood', (150, 130, 110), tile=1.0)
face([(X0, Y0, FL), (X1, Y0, FL), (X1, Y1, FL), (X0, Y1, FL)], UP, 'ar_sg_floor', tile=1.6)
face([(END_OUTER, DOOR[0], FL), (X0, DOOR[0], FL), (X0, DOOR[1], FL), (END_OUTER, DOOR[1], FL)], UP, 'ar_sg_floor', tile=1.6)
m.solid((X0, Y0, FL - 0.12), (X1, Y1, FL))
m.solid((X0, Y0 - 0.1, FL), (X1, Y0, ceiling(Y0)))
m.solid((X1, Y0, FL), (X1 + 0.1, Y1, ceiling(Y1)))
m.solid((END_OUTER, DOOR[0], FL - 0.12), (X0, DOOR[1], FL))
# skirting
box((X0, Y1 - 0.025, FL), (X1, Y1, FL + 0.11), (170, 150, 128), 'ar_sg_wood', skip='zY')
box((X1 - 0.025, Y0, FL), (X1, Y1 - 0.025, FL + 0.11), (170, 150, 128), 'ar_sg_wood', skip='zX')

# The outside of the end wall, where the barn door was: boards, with the lintel over them.
OLD = (-3.34, 0.27)  # the old opening
wall_with_holes(0, END_OUTER, OLD, -2.16, 0.14, -1, [DOOR, END_WINDOW], 'ar_sg_barn', 1.4)
m.solid((END_OUTER, -3.34, 0.13), (X0, 0.27, 0.28))
# The lining of the doorway, and a frame of dark wood around it outside.
for y, fy in ((DOOR[0], 1), (DOOR[1], -1)):
    face([(END_OUTER, y, FL), (X0, y, FL), (X0, y, DOOR[3]), (END_OUTER, y, DOOR[3])], (0, fy, 0), 'ar_sg_wood', tile=1.0)
face([(END_OUTER, DOOR[0], DOOR[3]), (X0, DOOR[0], DOOR[3]), (X0, DOOR[1], DOOR[3]), (END_OUTER, DOOR[1], DOOR[3])], (0, 0, -1),
     'ar_sg_wood', tile=1.0)
for y0, y1, z0, z1 in ((DOOR[0] - 0.09, DOOR[0], FL, DOOR[3] + 0.09), (DOOR[1], DOOR[1] + 0.09, FL, DOOR[3] + 0.09),
                       (DOOR[0], DOOR[1], DOOR[3], DOOR[3] + 0.09)):
    box((END_OUTER - 0.022, y0, z0), (END_OUTER - 0.001, y1, z1), (130, 96, 70), 'ar_sg_wood', skip='X')

# ---------------------------------------------------------------- the shelves along the long wall
SHELF_X = (-6.05, 2.95)
COLUMN = (SHELF_X[1] - SHELF_X[0]) / 6
DEPTH = 0.27
FRONT_Y = Y0 + DEPTH
ROWS = (0.12, 0.48, 0.84, 1.20, 1.62, 1.98, 2.34, 2.70, 3.06)  # the top of each board over the floor
EYE_ROW = 3
# Dark blue cloth behind the globes, so that the snow and the glass show against it.
face([(SHELF_X[0], Y0 + 0.004, FL), (SHELF_X[1], Y0 + 0.004, FL), (SHELF_X[1], Y0 + 0.004, H(3.34)), (SHELF_X[0], Y0 + 0.004, H(3.34))],
     (0, 1, 0), 'ar_sg_wall', (64, 80, 118), tile=1.6)
for z in ROWS:
    box((SHELF_X[0], Y0, H(z) - 0.028), (SHELF_X[1], FRONT_Y, H(z)), (255, 255, 255), 'ar_sg_wood', skip='y', tile=1.2)
for i in range(7):
    x = SHELF_X[0] + COLUMN * i
    box((x - 0.022, Y0, FL), (x + 0.022, FRONT_Y + 0.012, H(3.34)), (196, 170, 140), 'ar_sg_wood', skip='yz')
m.solid((SHELF_X[0] - 0.03, Y0, FL), (SHELF_X[1] + 0.03, FRONT_Y + 0.02, H(3.34)))
for i, town in enumerate(TOWNS):
    x = SHELF_X[0] + COLUMN * (i + 0.5)
    card((x, FRONT_Y + 0.004, H(ROWS[EYE_ROW]) - 0.052), (0, 1, 0), 0.62, 0.11, RECTS[town])

# Which pictures each town has, and which scenes its globes at eye height have, from the end with the door.
PICTURES = (('letters', 'ferris', 'observatory'), ('bridge', 'sfhill'), ('lv',), ('church', 'watertower', 'windmill'),
            ('cactus', 'trailer', 'dam', 'petrol'), ('chiliad', 'diner', 'sawmill'))
SCENES = (('letters', 'ferris', 'letters'), ('bridge', 'bridge', 'church'), ('petrol', 'cactus', 'letters'),
          ('church', 'watertower', 'windmill'), ('cactus', 'trailer', 'petrol'), ('trees', 'church', 'trees'))
for column in range(6):
    left = SHELF_X[0] + COLUMN * column
    for row, z in enumerate(ROWS):
        if row == EYE_ROW:
            for i, kind in enumerate(SCENES[column]):
                near_globe((left + COLUMN * (i + 0.5) / 3, Y0 + 0.14, H(z)), kind, base=BASES[(column + i) % 6])
            continue
        for i in range(5):
            x = left + COLUMN * (i + 0.5) / 5 + rng.uniform(-0.025, 0.025)
            if rng.random() < 0.23:  # sold: the place stays empty, or a box or white wax lies there
                if rng.random() < 0.45:
                    wide, high, colour = rng.choice(((0.16, 0.13, (176, 134, 86)), (0.13, 0.09, (160, 120, 80)),
                                                     (0.11, 0.05, (246, 240, 220))))
                    box((x - wide / 2, Y0 + 0.05, H(z)), (x + wide / 2, Y0 + 0.19, H(z) + high), colour, skip='yz')
                continue
            radius = rng.choice((0.068, 0.074, 0.082))
            if row == 0:
                radius = 0.092
            low_globe((x, Y0 + 0.11 + rng.uniform(0, 0.03), H(z)), radius, CELLS.index(rng.choice(PICTURES[column])), 1,
                      rng.choice(BASES))

# A few stand on the sill of the window, to be seen from the porch.
for x in (-2.7, -2.05, -0.3, 0.45, 1.1):
    low_globe((x, Y1 - 0.045, H(SILL + 0.045)), 0.06, rng.randrange(16), -1, rng.choice(BASES), whole=True)


# ---------------------------------------------------------------- furniture
PAINT_CHAIR = (92, 136, 140)


def chair(x, y, look, colour=PAINT_CHAIR):
    """A painted wooden chair. look: the direction of who sits, along an axis."""
    f = np.array((*look, 0.0))
    r = np.cross(f, UP)

    def block(u0, u1, d0, d1, w0, w1, shade=1.0):
        a = np.array((x, y, FL)) + r * u0 + f * d0 + UP * w0
        b = np.array((x, y, FL)) + r * u1 + f * d1 + UP * w1
        box(np.minimum(a, b), np.maximum(a, b), tuple(int(c * shade) for c in colour))

    block(-0.21, 0.21, -0.2, 0.21, 0.42, 0.455)
    for u in (-0.185, 0.185):
        block(u - 0.022, u + 0.022, 0.15, 0.194, 0, 0.42, 0.9)
        block(u - 0.022, u + 0.022, -0.195, -0.151, 0, 0.92, 0.9)
        block(u - 0.008, u + 0.008, -0.151, 0.15, 0.17, 0.2, 0.8)
    block(-0.163, 0.163, -0.19, -0.162, 0.78, 0.9)
    block(-0.163, 0.163, -0.186, -0.166, 0.6, 0.66)
    centre = np.array((x, y, FL))
    m.solid((centre[0] - 0.2, centre[1] - 0.2, FL), (centre[0] + 0.2, centre[1] + 0.2, H(0.45)))
    back = [centre + r * u - f * d for u in (-0.2, 0.2) for d in (0.15, 0.2)]
    m.solid((min(q[0] for q in back), min(q[1] for q in back), H(0.45)), (max(q[0] for q in back), max(q[1] for q in back), H(0.92)))


def jar(at, label=None, fill=0.09, face_to=(0, -1, 0), high=0.14, radius=0.048, filling=WHITE_SNOW):
    """An open glass jar of flakes, with its label."""
    m.vessel(at, high, radius, radius, fill, (176, 204, 206), filling, WHITE, sides=8)
    tube(at[:2], radius + 0.002, radius + 0.002, at[2] + 0.008, at[2] + fill, filling, sides=8, caps=False)  # seen through the glass
    if label:
        n = np.array(face_to, float)
        rect = RECTS[label]
        wide = 0.052 * (rect[2] - rect[0]) / (rect[3] - rect[1])
        card(np.array(at) + n * (radius + 0.004) + UP * 0.06, n, wide, 0.052, rect)


SEAT_WORK = (2.6, -0.62)
# The work bench under the right window: the maker looks out while she works.
BX0, BX1, BY0 = 1.45, 3.95, -0.14
TOP = H(0.75)
box((BX0, BY0, TOP - 0.045), (BX1, Y1 - 0.03, TOP), (255, 255, 255), 'ar_sg_wood', tile=1.2)
for x in (BX0 + 0.06, BX1 - 0.06):
    for y in (BY0 + 0.06, Y1 - 0.1):
        box((x - 0.03, y - 0.03, FL), (x + 0.03, y + 0.03, TOP - 0.045), (170, 140, 112), 'ar_sg_wood', skip='zZ')
m.solid((BX0, BY0 + 0.2, FL), (BX1, Y1 - 0.03, TOP))  # people put their knees under the front
chair(*SEAT_WORK, (0, 1))
# three jars of flakes, sorted
for x, label, fill in ((1.66, 'soft', 0.1), (1.9, 'wet', 0.055), (2.18, 'stays', 0.085)):
    jar((x, 0.4, TOP), label, fill)
# half balls that wait for their scenes, upturned in a row
for x in (3.2, 3.38, 3.56):
    lats = np.linspace(0, math.pi / 2, 3)
    for a, b in zip(lats, lats[1:]):
        for k in range(8):
            q = [np.array((x, 0.42, TOP + 0.002)) + 0.072 * np.array((math.cos(t) * math.cos(j * math.pi / 4),
                 math.cos(t) * math.sin(j * math.pi / 4), math.sin(t))) for t, j in ((a, k), (a, k + 1), (b, k + 1), (b, k))]
            if b > 1.5:
                q = q[:3]
            face(q, sum(q) / len(q) - (x, 0.42, TOP), 'ar_sg_glass', light=1.5, mesh=glass, uv=[((v[0] + v[1]) * 3, -v[2] * 3) for v in q])
    tube((x, 0.42), 0.076, 0.076, TOP, TOP + 0.006, (200, 206, 210), sides=8)
# white wax: two blocks and a little pot with melted wax
box((3.62, 0.02, TOP), (3.78, 0.12, TOP + 0.05), (246, 240, 220))
box((3.66, 0.15, TOP), (3.8, 0.22, TOP + 0.035), (246, 240, 220))
m.vessel((3.45, 0.1, TOP), 0.07, 0.055, 0.06, 0.045, (90, 92, 98), (240, 234, 214), WHITE, sides=8)
# tweezers, a brush and a globe that is half made: the foot and a tiny house
for dy in (-0.012, 0.012):
    m.rod((2.88, 0.02 + dy * 2.2, TOP + 0.006), (3.03, 0.02, TOP + 0.006), 0.004, WHITE, (190, 196, 205), sides=4)
m.rod((2.9, 0.12, TOP + 0.01), (3.12, 0.15, TOP + 0.01), 0.008, WHITE, (150, 84, 50), sides=5)
tube((2.32, 0.14), 0.085, 0.07, TOP, TOP + 0.045, (96, 60, 40), sides=8)
tube((2.32, 0.14), 0.062, 0.062, TOP + 0.045, TOP + 0.056, WHITE_SNOW, sides=8)
scene_in('church', 2.32, 0.14, TOP + 0.056, 0.07, -1)
# test sheets and the lamp of the bench
card((1.75, 0.03, TOP + 0.004), (0, 0, 1), 0.21, 0.27, (0, 0, 256, 256), 'ar_sg_test', (512, 256), up=(-0.1, 1, 0))
card((2.02, 0.06, TOP + 0.006), (0, 0, 1), 0.21, 0.27, (256, 0, 512, 256), 'ar_sg_test', (512, 256), up=(0.16, 1, 0))
tube((3.86, 0.46), 0.06, 0.06, TOP, TOP + 0.02, (60, 80, 70), sides=8)
m.rod((3.86, 0.46, TOP), (3.86, 0.46, TOP + 0.34), 0.012, WHITE, (60, 80, 70), sides=5)
m.rod((3.86, 0.46, TOP + 0.34), (3.7, 0.3, TOP + 0.4), 0.012, WHITE, (60, 80, 70), sides=5)
m.rod((3.72, 0.32, TOP + 0.42), (3.64, 0.24, TOP + 0.33), 0.03, WHITE, (60, 96, 84), sides=8, end_radius=0.085, inside=True, caps=False)

# Supplies on open shelves in the corner beside the bench.
CX0, CX1 = 4.55, 6.2
for z in (0.35, 0.8, 1.25, 1.7):
    box((CX0, Y1 - 0.3, H(z) - 0.028), (CX1, Y1, H(z)), (255, 255, 255), 'ar_sg_wood', skip='Y')
for x in (CX0 + 0.02, CX1 - 0.02):
    box((x - 0.02, Y1 - 0.3, FL), (x + 0.02, Y1, H(1.72)), (180, 150, 120), 'ar_sg_wood', skip='zY')
m.solid((CX0, Y1 - 0.3, FL), (CX1, Y1, H(1.75)))
for i in range(5):
    jar((CX0 + 0.22 + 0.3 * i, Y1 - 0.16, H(1.25)), fill=rng.uniform(0.05, 0.11), high=0.17, radius=0.065,
        filling=((244, 247, 252), (232, 234, 228), (250, 244, 224))[i % 3])
for i in range(6):
    jar((CX0 + 0.18 + 0.26 * i, Y1 - 0.14, H(0.8)), fill=0.06, high=0.1, radius=0.042,
        filling=((188, 62, 48), (70, 130, 80), (60, 90, 160), (214, 180, 70), (130, 130, 136), (150, 100, 64))[i])
for x0, w, z, c in ((4.65, 0.45, 0.35, (170, 130, 88)), (5.2, 0.34, 0.35, (150, 112, 76)), (5.66, 0.4, 0.35, (180, 142, 98)),
                    (4.7, 0.3, 0.0, (160, 120, 80)), (5.45, 0.55, 0.0, (170, 130, 88))):
    box((x0, Y1 - 0.27, H(z)), (x0 + w, Y1 - 0.04, H(z) + 0.24), c)
for i in range(4):
    low_globe((CX0 + 0.3 + 0.36 * i, Y1 - 0.14, H(1.7)), 0.075, rng.randrange(16), -1, rng.choice(BASES))

# The parcel table between the windows: brown paper, string, the scales.
PX0, PX1 = -3.35, -1.95
box((PX0, 0.0, H(0.83)), (PX1, Y1 - 0.03, H(0.87)), (255, 255, 255), 'ar_sg_wood', tile=1.2)
for x in (PX0 + 0.05, PX1 - 0.05):
    for y in (0.05, Y1 - 0.1):
        box((x - 0.028, y - 0.028, FL), (x + 0.028, y + 0.028, H(0.83)), (170, 140, 112), 'ar_sg_wood', skip='zZ')
m.solid((PX0, 0.0, FL), (PX1, Y1 - 0.03, H(0.87)))
KRAFT, STRING = (176, 134, 86), (226, 214, 180)
for x0, y0, w, d, h in ((-3.28, 0.22, 0.3, 0.26, 0.22), (-2.92, 0.28, 0.24, 0.22, 0.2), (-3.22, 0.26, 0.2, 0.2, 0.17)):
    z = 0.87 + (0.22 if (x0, y0) == (-3.22, 0.26) else 0.0)
    box((x0, y0, H(z)), (x0 + w, y0 + d, H(z + h)), KRAFT, skip='z')
    box((x0 + w / 2 - 0.008, y0 - 0.002, H(z)), (x0 + w / 2 + 0.008, y0 + d + 0.002, H(z + h + 0.002)), STRING, skip='zxX')
    box((x0 - 0.002, y0 + d / 2 - 0.008, H(z)), (x0 + w + 0.002, y0 + d / 2 + 0.008, H(z + h + 0.001)), STRING, skip='zyY')
box((-2.75, 0.04, H(0.872)), (-2.25, 0.4, H(0.874)), (196, 156, 106))  # the sheet of paper
near_globe((-2.5, 0.22, H(0.874)), 'trees', radius=0.095, front=-1)
tube((-2.14, 0.14), 0.05, 0.05, H(0.87), H(0.97), STRING, sides=8)
box((-2.18, 0.34, H(0.87)), (-1.98, 0.52, H(0.93)), (70, 96, 84))
tube((-2.08, 0.43), 0.02, 0.02, H(0.93), H(0.97), (60, 60, 64), sides=6)
tube((-2.08, 0.43), 0.11, 0.11, H(0.97), H(0.98), (190, 196, 204), sides=10)
for i in range(3):  # parcels that are ready, under the table
    box((-3.2 + 0.4 * i, 0.12, FL), (-2.88 + 0.4 * i, 0.46, H(0.26 + 0.05 * (i % 2))), KRAFT)

def envelope(at, turn, flat):
    """A letter still in its envelope, with a stamp and two lines of address. It lies flat or hangs on the board."""
    # On the board people look towards -y, so their right is at -x.
    along = np.array((math.cos(turn), math.sin(turn), 0) if flat else (-math.cos(turn), 0, math.sin(turn)))
    normal = UP if flat else np.array((0.0, 1, 0))
    up = np.cross(normal, along)
    c = np.asarray(at, float)
    for i, (dx, dy, wide, high, colour) in enumerate(((0, 0, 0.2, 0.125, (226, 212, 176)), (0.066, 0.03, 0.036, 0.044, (176, 60, 52)),
                                                      (-0.01, -0.008, 0.096, 0.008, (50, 56, 96)),
                                                      (-0.022, -0.032, 0.07, 0.008, (50, 56, 96)))):
        mid = c + along * dx + up * dy + normal * (0.001 if i else 0)
        face([mid - along * wide / 2 - up * high / 2, mid + along * wide / 2 - up * high / 2,
              mid + along * wide / 2 + up * high / 2, mid - along * wide / 2 + up * high / 2], normal, WHITE, colour, 1.05)


# The table of the letters, with two chairs that face each other over it.
TX, TY = 4.6, -2.75
SEAT_TEA = 0.74
tube((TX, TY), 0.42, 0.42, H(0.71), H(0.74), (168, 124, 84), sides=12, texture='ar_sg_wood')
tube((TX, TY), 0.05, 0.05, H(0.03), H(0.71), (120, 88, 60), sides=8, caps=False)
tube((TX, TY), 0.26, 0.06, FL, H(0.05), (120, 88, 60), sides=8)
m.solid((TX - 0.25, TY - 0.25, FL), (TX + 0.25, TY + 0.25, H(0.74)))
chair(TX - SEAT_TEA, TY, (1, 0))
chair(TX + SEAT_TEA, TY, (-1, 0), (176, 98, 74))


def sheet_of(i):
    return (i % 2 * 512, i // 2 * 512, i % 2 * 512 + 512, i // 2 * 512 + 512)


card((TX - 0.17, TY - 0.05, H(0.742)), (0, 0, 1), 0.2, 0.2, (0, 0, 512, 512), 'ar_sg_reply', (512, 512), up=(1, 0.2, 0))
envelope((TX + 0.16, TY + 0.11, H(0.743)), 2.7, True)
envelope((TX + 0.03, TY - 0.22, H(0.744)), 0.4, True)
for dx, dy, c in ((-0.13, 0.22, (176, 98, 74)), (0.25, -0.14, (92, 136, 140))):
    m.vessel((TX + dx, TY + dy, H(0.74)), 0.09, 0.033, 0.042, 0.07, c, (150, 92, 50), WHITE, sides=8)
# The letters that she keeps in view, pinned to a board over the table.
box((3.35, Y0, H(1.12)), (5.95, Y0 + 0.025, H(2.32)), (176, 140, 96), skip='y')
for i, (x, z, tilt) in enumerate(((3.76, 1.93, 0.05), (4.42, 1.97, -0.06), (5.1, 1.9, 0.03), (5.55, 1.4, -0.04))):
    card((x, Y0 + 0.028 + 0.001 * i, H(z)), (0, 1, 0), 0.52, 0.52, sheet_of(i), 'ar_sg_letters', (1024, 1024), up=(tilt, 0, 1))
    box((x - 0.015, Y0 + 0.03, H(z + 0.235)), (x + 0.015, Y0 + 0.042, H(z + 0.265)), (190, 52, 44), skip='y')


for x, z, turn in ((3.72, 1.32, 0.08), (4.3, 1.38, -0.1), (4.86, 1.3, 0.05)):
    envelope((x, Y0 + 0.029, H(z)), turn, False)
    box((x - 0.012, Y0 + 0.031, H(z + 0.045)), (x + 0.012, Y0 + 0.042, H(z + 0.069)), (190, 52, 44), skip='y')

# The chest freezer at the far end, open, with the one real snowball.
FX0, FX1, FY0, FY1, FZ = 5.66, X1 - 0.02, -1.95, -0.85, 0.86
ENAMEL, INSIDE = (232, 234, 232), (202, 220, 228)
T = 0.06
box((FX0, FY0, FL), (FX0 + T, FY1, H(FZ)), ENAMEL, skip='z')
box((FX1 - T, FY0, FL), (FX1, FY1, H(FZ)), ENAMEL, skip='z')
box((FX0 + T, FY0, FL), (FX1 - T, FY0 + T, H(FZ)), ENAMEL, skip='zxX')
box((FX0 + T, FY1 - T, FL), (FX1 - T, FY1, H(FZ)), ENAMEL, skip='zxX')
face([(FX0 + T, FY0 + T, H(0.66)), (FX1 - T, FY0 + T, H(0.66)), (FX1 - T, FY1 - T, H(0.66)), (FX0 + T, FY1 - T, H(0.66))], UP, WHITE, INSIDE)
m.solid((FX0, FY0, FL), (FX1, FY1, H(FZ)))
# the lid stands open against the wall
box((FX1 - 0.075, FY0, H(FZ + 0.02)), (FX1 - 0.015, FY1, H(FZ + 0.7)), ENAMEL)
box((FX1 - 0.082, FY0 + 0.07, H(FZ + 0.09)), (FX1 - 0.075, FY1 - 0.07, H(FZ + 0.63)), INSIDE, skip='X')
box((FX0 - 0.015, -1.25, H(0.55)), (FX0, -0.95, H(0.59)), (150, 154, 160), skip='X')
for y0, y1, z1, c in ((-1.85, -1.66, 0.82, (150, 186, 204)), (-1.2, -0.94, 0.77, (206, 214, 220))):
    box((FX0 + 0.1, y0, H(0.66)), (FX1 - 0.12, y1, H(z1)), c)


def ball(centre, radius, colour, around=8, stacks=5, light=1.2, rough=0.0):
    centre = np.asarray(centre, float)
    lats = np.linspace(-math.pi / 2, math.pi / 2, stacks + 1)
    bumps = {}

    def point(i, k):
        k %= around
        r = radius * (1 + bumps.setdefault((i, k if 0 < i < stacks else 0), rng.uniform(-rough, rough)))
        return centre + r * np.array((math.cos(lats[i]) * math.cos(2 * math.pi * k / around),
                                      math.cos(lats[i]) * math.sin(2 * math.pi * k / around), math.sin(lats[i])))

    for i in range(stacks):
        for k in range(around):
            q = [point(i, k), point(i, k + 1), point(i + 1, k + 1), point(i + 1, k)]
            if i == stacks - 1:
                q = q[:3]
            elif i == 0:
                q = [q[0], q[2], q[3]]
            out = sum(q) / len(q) - centre
            face(q, out, WHITE, colour, light * (0.85 + 0.2 * max(out[2], 0) / radius))


SNOWBALL = (5.93, -1.43, H(0.8))
ball(SNOWBALL, 0.085, (240, 246, 255), rough=0.09)
bag = sum((ring((SNOWBALL[0], SNOWBALL[1], SNOWBALL[2] + dz), r, 8) for dz, r in ((-0.07, 0.085), (0.02, 0.105))), [])
for k in range(8):
    j = (k + 1) % 8
    for q in ([bag[k], bag[j], bag[8 + j], bag[8 + k]], [bag[8 + k], bag[8 + j], np.array(SNOWBALL) + (0, 0, 0.14)]):
        face(q, sum(q) / len(q) - SNOWBALL, 'ar_sg_glass', light=1.5, mesh=glass, uv=[((v[0] + v[1]) * 3, -v[2] * 3) for v in q])
card((FX0 - 0.012, -1.45, H(0.7)), (-1, 0, 0.25), 0.3, 0.16, RECTS['tag'])
for a, b in (((SNOWBALL[0], -1.43, H(0.94)), (FX0 - 0.016, -1.45, H(0.875))), ((FX0 - 0.016, -1.45, H(0.875)), (FX0 - 0.016, -1.45, H(0.775)))):
    m.rod(a, b, 0.004, WHITE, (170, 50, 44), sides=4, caps=False)  # the string of the tag

# The small story: alone on a bracket by the freezer, a globe with no snow scene, only a small woman who looks up.
STORY = (X1 - 0.13, -0.42, H(1.32))
box((X1 - 0.24, -0.55, H(1.29)), (X1, -0.29, H(1.32)), (255, 255, 255), 'ar_sg_wood', skip='X')
box((X1 - 0.16, -0.43, H(1.14)), (X1, -0.41, H(1.29)), (150, 120, 92), 'ar_sg_wood', skip='XZ')
near_globe(STORY, None, radius=0.11, base=(60, 44, 36))
floor = STORY[2] + 0.05 + 0.11 * (0.9 - 0.56)
x, y = STORY[0], STORY[1]
tube((x, y), 0.02, 0.008, floor, floor + 0.05, (176, 62, 56), sides=6, caps=False, light=1.2)
tube((x, y), 0.008, 0.008, floor + 0.05, floor + 0.056, (176, 62, 56), sides=6, light=1.2)
ball((x + 0.004, y, floor + 0.066), 0.012, (196, 142, 108), around=6, stacks=4)
ball((x + 0.01, y, floor + 0.069), 0.0115, (52, 36, 30), around=6, stacks=4)  # her hair: the face looks up and into the room
for side in (-1, 1):
    m.rod((x, y + side * 0.012, floor + 0.042), (x - 0.012, y + side * 0.024, floor + 0.022), 0.0035, WHITE, (196, 142, 108), sides=4)

# By the door: coats on pegs, boots that have never been in snow, and the mat.
box((X0, -3.3, H(1.7)), (X0 + 0.025, -2.25, H(1.8)), (130, 96, 70), 'ar_sg_wood', skip='x')
for y in (-3.1, -2.48):
    m.rod((X0 + 0.02, y, H(1.74)), (X0 + 0.11, y, H(1.76)), 0.012, WHITE, (90, 70, 56), sides=5)
for y, c in ((-3.1, (92, 104, 76)), (-2.48, (150, 66, 58))):
    neck, hem = H(1.73), H(0.82)
    front = X0 + 0.11
    face([(front, y - 0.09, neck), (front, y + 0.09, neck), (front + 0.02, y + 0.2, hem), (front + 0.02, y - 0.2, hem)], (1, 0, 0), WHITE, c)
    for side in (-1, 1):
        face([(front, y + side * 0.09, neck), (X0 + 0.02, y + side * 0.11, neck), (X0 + 0.02, y + side * 0.22, hem), (front + 0.02, y + side * 0.2, hem)],
             (0, side, 0), WHITE, c, 0.8)
    box((front + 0.012, y - 0.006, hem), (front + 0.03, y + 0.006, neck - 0.08), tuple(int(v * 0.6) for v in c))
    for side in (-1, 1):
        m.rod((front + 0.02, y + side * 0.1, neck - 0.04), (front + 0.04, y + side * 0.23, neck - 0.62), 0.045, WHITE,
              tuple(int(v * 0.85) for v in c), sides=5, end_radius=0.035)
        face([(front + 0.03, y, neck - 0.14), (front + 0.012, y + side * 0.1, neck + 0.01), (front + 0.012, y + side * 0.02, neck + 0.02)],
             (1, 0, 0), WHITE, tuple(int(v * 0.6) for v in c))
for y in (-2.9, -2.74):
    box((X0 + 0.08, y - 0.05, FL), (X0 + 0.3, y + 0.05, H(0.09)), (64, 50, 40))
    box((X0 + 0.08, y - 0.05, H(0.09)), (X0 + 0.18, y + 0.05, H(0.34)), (64, 50, 40), skip='z')
box((X0 + 0.08, DOOR[0], FL), (X0 + 0.7, DOOR[1], H(0.012)), (170, 140, 100), 'ar_sg_rug', skip='z')
face([(-2.6, -2.55, H(0.008)), (0.2, -2.55, H(0.008)), (0.2, -0.55, H(0.008)), (-2.6, -0.55, H(0.008))], UP, 'ar_sg_rug', tile=1.4)

# Lamps with enamel shades on long cords.
for x, y in ((-4.3, -1.5), (0.4, -1.6), (2.8, -0.9), (4.6, -2.4)):
    top = ceiling(y)
    low = H(2.42)
    m.rod((x, y, low + 0.14), (x, y, top), 0.007, WHITE, (40, 40, 44), sides=4, caps=False)
    m.rod((x, y, low + 0.15), (x, y, low), 0.04, WHITE, (70, 110, 96), sides=10, end_radius=0.2, inside=True, caps=False)
    ball((x, y, low + 0.03), 0.045, (255, 236, 180), around=6, stacks=4, light=1.45)

# ---------------------------------------------------------------- the great globe
GX, GY = -1.2, -1.55
R = 0.42
GZ = H(1.17)
WOOD_DARK = (116, 78, 52)
tube((GX, GY), 0.34, 0.2, FL, H(0.1), WOOD_DARK, sides=12, texture='ar_sg_wood')
tube((GX, GY), 0.17, 0.14, H(0.1), H(0.62), WOOD_DARK, sides=10, texture='ar_sg_wood', caps=False)
tube((GX, GY), 0.2, 0.44, H(0.6), H(0.69), WOOD_DARK, sides=14, texture='ar_sg_wood', caps=False)
tube((GX, GY), 0.46, 0.46, H(0.69), H(0.735), (150, 108, 70), sides=14, texture='ar_sg_wood')
BOTTOM = -0.89
collar = GZ + R * BOTTOM
tube((GX, GY), 0.27, 0.235, H(0.755), collar - 0.03, (255, 214, 130), sides=14, caps=False, light=1.4)  # the light under the globe
for z0, z1, r in ((H(0.735), H(0.755), 0.3), (collar - 0.03, collar + 0.012, 0.245)):  # brass rings, closed on top
    tube((GX, GY), r, r, z0, z1, (188, 150, 80), sides=14)
m.solid((GX - 0.36, GY - 0.36, FL), (GX + 0.36, GY + 0.36, GZ + R))
SNOW_Z = GZ - R * 0.52
RS = math.sqrt(R ** 2 - (R * 0.52) ** 2) - 0.015
# The snow is warm and bright where the light below is, and there is a small hill in the middle.
outer, inner = ring((GX, GY, SNOW_Z), RS, 14), ring((GX, GY, SNOW_Z + 0.025), RS * 0.45, 14)
for k in range(14):
    j = (k + 1) % 14
    face([outer[k], outer[j], inner[j], inner[k]], UP, WHITE, (250, 248, 240), 1.25)
    face([inner[k], inner[j], (GX, GY, SNOW_Z + 0.07)], UP, WHITE, (250, 248, 240), 1.2)
    low = ring((GX, GY, collar + 0.012), 0.225, 14)
    face([low[k], low[j], outer[j], outer[k]], (outer[k] + outer[j]) / 2 - (GX, GY, SNOW_Z + 0.1), WHITE, (255, 226, 170), 1.35)


def house(x, y, z, turn, wide, deep, high, walls, roof):
    """A house of the village, with windows that have light."""
    a = math.radians(turn)
    u, v = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    at = lambda i, j, k: np.array((x, y, z)) + u * i * wide / 2 + v * j * deep / 2 + UP * k
    for i0, j0, i1, j1, out in ((-1, 1, 1, 1, v), (1, -1, -1, -1, -v), (1, 1, 1, -1, u), (-1, -1, -1, 1, -u)):
        face([at(i0, j0, 0), at(i1, j1, 0), at(i1, j1, high), at(i0, j0, high)], out, WHITE, walls, 1.2)
        side = (at(i0, j0, 0) + at(i1, j1, 0)) / 2 + out * 0.001 + UP * high * 0.5
        along = (at(i1, j1, 0) - at(i0, j0, 0)) * 0.16
        face([side - along - UP * high * 0.2, side + along - UP * high * 0.2, side + along + UP * high * 0.22, side - along + UP * high * 0.22],
             out, WHITE, (255, 214, 110), 1.6)
    ridge = high + deep * 0.45
    for j in (-1, 1):
        face([at(-1.15, j * 1.15, high - 0.004), at(1.15, j * 1.15, high - 0.004), at(1.15, 0, ridge), at(-1.15, 0, ridge)],
             v * j + UP, WHITE, roof, 1.2)
    for i in (-1, 1):
        face([at(i, 1, high), at(i, -1, high), at(i, 0, ridge)], u * i, WHITE, walls, 1.2)


village = random.Random(3)
for k in range(9):
    a = math.radians(40 * k + village.uniform(-9, 9))
    r = (0.19, 0.245)[k % 2]
    house(GX + r * math.cos(a), GY + r * math.sin(a), SNOW_Z + 0.004, math.degrees(a) + 90, 0.07, 0.05, 0.042,
          ((196, 80, 62), (132, 66, 48), (110, 140, 170), (78, 96, 120), (140, 160, 110))[k % 5], (236, 240, 250))
house(GX - 0.02, GY + 0.03, SNOW_Z + 0.055, 90, 0.08, 0.055, 0.06, (232, 228, 214), (90, 100, 130))
box((GX - 0.02 - 0.02, GY - 0.045, SNOW_Z + 0.05), (GX - 0.02 + 0.02, GY - 0.005, SNOW_Z + 0.16), (232, 228, 214), light=1.2)
tube((GX - 0.02, GY - 0.025), 0.032, 0.0, SNOW_Z + 0.16, SNOW_Z + 0.215, (90, 100, 130), sides=6, light=1.2)
for k in range(11):
    a = math.radians(360 / 11 * k + 20 + village.uniform(-8, 8))
    r = (0.31, 0.12, 0.3)[k % 3]
    x, y = GX + r * math.cos(a), GY + r * math.sin(a)
    z = SNOW_Z + (0.035 if r < 0.2 else 0.0)
    tall = village.uniform(0.07, 0.11)
    tube((x, y), 0.028, 0.0, z + 0.012, z + tall, (56, 106, 76), sides=5, light=1.2)
    tube((x, y), 0.02, 0.0, z + tall * 0.55, z + tall * 1.15, (190, 214, 204), sides=5, light=1.2)
sphere((GX, GY, GZ), R, 16, 10, lowest=BOTTOM)
m.make()
glass.set.mesh = glass

# The flakes are a model of their own, which the add-on turns slowly around the middle of the great globe.
flake_set = sets.Set(p, 'flakes', (GX, GY, GZ), 270, 5)
flakes, drop = flake_set.mesh, random.Random(12)
count = 0
while count < 80:
    q = np.array([drop.uniform(-1, 1) for _ in range(3)]) * (R - 0.035)
    if np.linalg.norm(q) > R - 0.035 or q[2] < -0.04:
        continue
    count += 1
    a, size = drop.uniform(0, math.pi), drop.choice((0.005, 0.006, 0.008))
    side = np.array((math.cos(a), math.sin(a), 0)) * size
    flakes.face([q - side, q - UP * size, q + side, q + UP * size], (-math.sin(a), math.cos(a), 0), WHITE, light=1.4)
flake_thing = p.make([flakes.part()], (GX, GY, GZ), name='ar_sg_flakes')
flake_thing.flags = 0x200000
moving.turn(p, flake_thing, 'z', 9)

# the glass of all the globes is drawn last, from outside only
part = glass.part()
glass_thing = p.make([part], (0, 0, 0), name='ar_sg_glassballs')
glass_thing.flags = 0x4

# the hand-painted board over the door
board = sets.Set(p, 'door sign', (0, 0, 0), 270, 2)
b = board.mesh
box((-6.9, -2.35, 0.3), (-6.87, -0.75, 0.62), (60, 76, 96), skip='X', mesh=b)
card((-6.902, -1.55, 0.46), (-1, 0, 0), 1.5, 0.27, RECTS['sign'], mesh=b)
box((-6.87, -3.34, 0.13), (-6.52, 0.27, 0.28), (150, 130, 108), 'ar_sg_barn', mesh=b)  # the beam of the old barn door
# The back wall of the old shed has two low doorways. Boards close them from outside.
for x0, x1, z1 in ((-4.12, -2.44, -0.04), (3.44, 5.02, 0.29)):
    box((x0, -4.072, -2.19), (x1, -3.984, z1), texture='ar_sg_barn', solid=False, mesh=b, tile=1.4, light=0.9, skip='z')
    for z in (-1.75, z1 - 0.3):
        box((x0 - 0.04, -4.097, z), (x1 + 0.04, -4.072, z + 0.12), (150, 130, 108), 'ar_sg_barn', skip='Y', mesh=b, light=0.9)
# The ground is 2 cm below the back wall, and one would see the floor of the room through that slot.
face([(-6.71, -4.06, -2.19), (6.7, -4.06, -2.19), (6.7, -4.06, -2.13), (-6.71, -4.06, -2.13)], (0, -1, 0), 'ar_sg_barn', light=0.7,
     mesh=b, tile=1.4)
sign = p.wall_sign([b.part()], (0, 0, 0), name='ar_sg_sign')

# ---------------------------------------------------------------- windows, the door and the building
sets.window(p, (WX, Y1, FL), 270, width=WW, sill=SILL, height=TALL, wall=OUTER - Y1, panes=5, frame=(222, 214, 196),
            drapes='open', cloth_colour=(196, 116, 100), seed=3)
sets.window(p, (X0, (END_WINDOW[0] + END_WINDOW[1]) / 2, FL), 0, width=END_WINDOW[1] - END_WINDOW[0], sill=1.0, height=1.0,
            wall=X0 - END_OUTER, frame=(96, 68, 48), drapes='open',
            cloth_colour=(196, 116, 100), seed=5)

building = p.building
holes = [(np.array((-6.93, END_WINDOW[0], END_WINDOW[2])), np.array((-6.4, END_WINDOW[1], END_WINDOW[3])))]
holes += [(np.array((-6.93, DOOR[0], FL - 0.1)), np.array((-6.4, DOOR[1], DOOR[3])))]
parts = []
for q in building.parts:
    # The old inner walls lean, and they would show through ours.
    inside = lambda t: (q.v[t] > (-6.56, -3.95, -9)).all() and (q.v[t] < (6.45, 0.66, 9)).all()
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('sw_barndoor1', 'desertstones256') and not inside(q.t[i])])
    for low, high in holes:
        q = cut.part(q, low, high)
    # The old shed has points where people take cover, some of them where our room is.
    assert all(kind == 9 for _, kind in dff.effects(q.extension))
    q.extension = b''
    parts.append(q)
solid = building.collision
for low, high in holes:
    solid = cut.collision(solid, low, high)
# The same shed is on the map a second time, so ours gets a number of its own and the old model stays as it is.
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number,
                   building.quaternion)
p.model(ours, 'ar_sg_shed')
p.context[p.context.index(building)] = p.building = ours
# The kit looks up the draw distance of the building by its number. The copy has the map data of the original.
assets.models()[ours.number] = (ours.name, ours.archive) + tuple(assets.models()[building.number][2:])
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))


p.door('glass', (-6.63, -2.03, FL), 90)
p.opening((END_OUTER, DOOR[0], FL), (X0, DOOR[1], DOOR[3]), axis=0)

# ---------------------------------------------------------------- the zone, the people
p.street = p.world((-9.0, -1.55, -1.1))[0]
p.goals = {'inside the door': p.world((-5.6, -1.55, H(0.6)))[0], 'before the great globe': p.world((-2.7, -1.6, H(0.6)))[0],
           'at the shelves': p.world((-1.0, -2.8, H(0.6)))[0], 'behind the work chair': p.world((2.6, -1.3, H(0.6)))[0],
           'at the freezer': p.world((5.1, -1.4, H(0.6)))[0], 'at the parcel table': p.world((-2.6, -0.45, H(0.6)))[0]}

h = life.Home(p)
for name, at in (('street', (-8.6, -1.55)), ('in', (-5.6, -1.55)), ('parcels', (-3.0, -0.75)), ('south', (-2.4, -0.55)),
                 ('mid', (0.5, -0.9)), ('aisle', (2.6, -1.45)), ('bench', (3.45, -0.55)), ('east', (3.9, -1.75)),
                 ('west_seat', (4.05, -2.1)), ('east_seat', (5.15, -2.1)), ('north', (-2.9, -2.6)), ('shelves', (-1.2, -2.8))):
    h.point(name, *at, FL)
h.link('street', 'in', 'parcels', 'south', 'mid', 'aisle', 'east', 'west_seat')
h.link('aisle', 'bench')
h.link('east', 'east_seat')
h.link('in', 'north', 'shelves')
h.spot('work', 'bench', SEAT_WORK, (0, 1), 'at_table', FL, up=0.08)
h.spot('tea', 'west_seat', (TX - SEAT_TEA, TY), (1, 0), 'at_table', FL, up=0.08)
h.spot('visit', 'east_seat', (TX + SEAT_TEA, TY), (-1, 0), 'at_table', FL, up=0.08)
h.spot('pack', 'parcels', (-2.75, -0.35), (0, 1), 'stand', FL)
h.spot('watch', 'north', (-1.95, -1.75), (1, 0.25), 'look', FL)
h.spot('shelf', 'shelves', (-1.2, -2.85), (0, -1), 'look', FL)
h.away(-21.0, -5.0, -1.2)
h.away_during('CPRACE', 'TRIA')
h.person(157, 'woman', {7: 'work', 10: 'pack', 11: 'work', 12: 'tea', 13: 'work', 17: 'shelf', 18: 'work', 21: 'watch', 23: 'out'})
h.person(161, 'man', {11: 'visit', 13: 'out', 15: 'watch', 16: 'shelf', 17: 'out'})


EYES = [p.world(q)[0] for q in ((-5.7, -1.55, H(1.65)), (-3.0, -0.6, H(1.65)), (-3.0, -2.6, H(1.65)), (0.6, -1.6, H(1.65)),
                                (2.6, -1.4, H(1.65)), (5.0, -1.4, H(1.65)), (-1.2, -2.7, H(1.65)), (-6.0, -0.5, H(1.65)))]


if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print('globes:', globes)
    print(p.save())
