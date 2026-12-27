"""One half of the double barn in the woods west of Palomino Creek (model ce_dblbarn01), where a retired showman has set up
his old carousel because it had nowhere else to go.

In the frame of the building this half is at +x. Its big double door is at +y, with a small door in the long wall beside a
strip of eight windows. The barn is only an outer skin, so we build the floor, the walls and the roof from inside. The part
behind the wall at the south end, the other half of the barn and the painted back doors stay closed.

The model stands on the map four times, so only this barn changes: it has its own number, and `Swap` puts it in this place."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import col
import cut
import dff
import life
import moving
import music
import pictures
import scene
import sets
from place import Place

p = Place('CarouselBarn', 'ce_dblbarn01', (1925.1, 160.1), 100580)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'CarouselBarn')
os.makedirs(os.path.join(OUT, 'tmp'), exist_ok=True)
building = p.building
UP = np.array((0.0, 0.0, 1.0))

F = -4.34                                   # the floor, a little above the highest ground inside
WEST, EAST, SOUTH, NORTH = 6.0, 20.35, -6.2, 8.55  # the inner faces of our walls
# The ceiling follows the roof: (x, height).
ROOF = ((WEST, 0.70), (10.7, 4.25), (15.1, 0.85), (EAST, -1.55))
DOOR_X, DOOR_HALF, DOOR_TOP = 10.7, 1.17, F + 2.16
SIDE_Y, SIDE_HALF, SIDE_TOP = 7.01, 0.445, F + 2.07
WIN_Y0, WIN_Y1, WIN_Z0, WIN_Z1 = -5.79, 3.27, -3.30, -2.35
CX, CY = 12.9, -0.2                         # the axis of the carousel
FENCE = 3.85


def roof(x):
    return float(np.interp(x, [q[0] for q in ROOF], [q[1] for q in ROOF]))


# ---- the building: a number of its own, holes for the two doors and the windows
parts = []
for q in building.parts:
    centre = q.v[q.t].mean(1)
    gone = {i for i in range(len(q.t)) if q.texture(i) == 'sw_barnwind01' and centre[i, 0] > 19}
    q = q.keep([i for i in range(len(q.t)) if i not in gone])
    q = cut.part(q, (DOOR_X - DOOR_HALF, 8.5, -4.62), (DOOR_X + DOOR_HALF, 9.05, DOOR_TOP))
    q = cut.part(q, (20.4, SIDE_Y - SIDE_HALF, -4.62), (20.8, SIDE_Y + SIDE_HALF, SIDE_TOP))
    parts.append(q)
solid = building.collision
for low, high in (((WEST, SOUTH, -4.6), (EAST, NORTH, 5.0)),
                  ((DOOR_X - DOOR_HALF, 8.4, -4.6), (DOOR_X + DOOR_HALF, 9.6, DOOR_TOP)),
                  ((20.2, SIDE_Y - SIDE_HALF, -4.6), (21.2, SIDE_Y + SIDE_HALF, SIDE_TOP))):
    solid = cut.collision(solid, low, high)
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_carousel_barn')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))
# A piece of paddock fence stands in front of the big door, so we move it 6.5 m along its own line.
p.move('cxreffencesld', (1912.9, 151.4), tuple(p.world((-6.5, 0, 0))[0] - p.world((0, 0, 0))[0]))


# ---- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(d, box, text, f, fill):
    x0, y0, x1, _ = box
    w = d.textlength(text, font=f)
    assert w <= (x1 - x0) * 0.92, (text, w, x1 - x0)
    d.text((x0 + (x1 - x0 - w) / 2, y0), text, font=f, fill=fill)


def photo(name, eye, target, size=(512, 384), **options):
    """A picture of the land of the game, kept in a file, because taking one takes a while."""
    path = os.path.join(OUT, 'photo_%s.png' % name)
    if not os.path.exists(path):
        pictures.photo(eye, target, size, lod=True, **options).save(path)
    return Image.open(path).convert('RGB')


def painted(image, size):
    """The photo as a sign painter would copy it: few colours, and strong ones. We keep only colours of the photo, so edges stay clean."""
    image = image.resize(size, Image.LANCZOS).quantize(56, dither=Image.Dither.NONE).convert('RGB').filter(ImageFilter.SMOOTH)
    return ImageEnhance.Contrast(ImageEnhance.Color(image).enhance(1.25)).enhance(1.08)


def with_water(image, horizon):
    """Put water where the photo has sky below the horizon, because the photo is taken without the sea."""
    a = np.array(image, float)
    rows = np.arange(len(a))[:, None]
    sea = (rows >= horizon) & (a[..., 2] > a[..., 0] + 3) & (a[..., 2] > 150)
    depth = np.clip((rows - horizon) / (len(a) - horizon), 0, 1)[..., None]
    water = (1 - depth) * np.array((128, 168, 190)) + depth * np.array((28, 72, 108))
    water = np.broadcast_to(water, a.shape).copy()
    ripples = np.random.default_rng(3)
    for _ in range(260):
        y = int(ripples.integers(horizon + 2, len(a) - 1))
        x, long = int(ripples.integers(0, a.shape[1])), 4 + (y - horizon) // 6
        water[y:y + 2, x:x + long] += 38
    a[sea] = water[sea]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


rng = np.random.default_rng(1911)


def noisy(colour, w, h, amount=9):
    a = np.array(colour, float) + rng.normal(0, amount, (h // 4 + 1, w // 4 + 1, 1))
    image = Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
    return image


# One sheet for the carousel, its animals and everything painted: name -> (left, top, width, height) in pixels.
SHEET = {}
sheet = Image.new('RGB', (1024, 1024), (90, 60, 40))


def put(name, image, x, y):
    SHEET[name] = (x, y, image.width, image.height)
    sheet.paste(image, (x, y))


COATS = {'white': (226, 220, 208), 'chestnut': (150, 78, 40), 'black': (44, 38, 36), 'palomino': (214, 166, 88),
         'dapple': (168, 170, 172), 'bay': (112, 60, 34), 'faded': (176, 156, 138), 'primer': (196, 196, 190)}
for i, (name, colour) in enumerate(COATS.items()):
    image = noisy(colour, 128, 128)
    d = ImageDraw.Draw(image)
    if name == 'dapple':
        for _ in range(90):
            x, y, r = *rng.integers(4, 124, 2), rng.integers(2, 6)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(206, 208, 208))
    if name == 'faded':  # old paint that comes off down to the wood
        for _ in range(46):
            x, y, r = *rng.integers(6, 122, 2), rng.integers(2, 7)
            d.ellipse((x - r, y - r / 2, x + r, y + r / 2), fill=(138, 104, 72) if rng.random() < 0.6 else (214, 198, 176))
    put(name, image, i * 128, 0)
CLOTHS = ((168, 34, 30), (34, 62, 128), (40, 110, 70), (196, 140, 30), (110, 40, 110), (20, 110, 120), (170, 80, 30), (150, 122, 120))
for i, colour in enumerate(CLOTHS):
    image = noisy(colour, 128, 128, 5)
    d = ImageDraw.Draw(image)
    d.rectangle((3, 3, 124, 124), outline=(232, 190, 80), width=9)
    for x in range(22, 100, 30):
        d.polygon(((x, 64), (x + 12, 46), (x + 24, 64), (x + 12, 82)), fill=(232, 190, 80))
    put('cloth%d' % i, image, i * 128, 128)
SWATCHES = {'mane_dark': (40, 30, 26), 'mane_light': (232, 214, 170), 'mane_red': (112, 46, 24), 'gold': (222, 172, 56),
            'hoof': (58, 46, 38), 'red': (164, 34, 28), 'cream': (232, 220, 188), 'blue': (38, 68, 132), 'green': (44, 104, 70),
            'pink': (222, 146, 136), 'swan': (236, 234, 226), 'orange': (220, 116, 30), 'eye': (16, 12, 10), 'comb': (186, 26, 22),
            'teal': (20, 96, 92), 'iron': (62, 62, 66), 'silver': (184, 188, 192), 'lamp': (255, 224, 140), 'lamp_red': (255, 92, 60),
            'lamp_green': (130, 230, 140), 'skin': (214, 160, 124), 'straw': (192, 160, 92), 'canvas': (172, 160, 128),
            'brown': (104, 66, 38), 'wood': (170, 122, 76), 'pipe': (150, 152, 150)}
for i, (name, colour) in enumerate(SWATCHES.items()):
    put(name, noisy(colour, 64, 64, 4 if name.startswith('lamp') else 7), (i % 16) * 64, 256 + (i // 16) * 64)

# The four landscapes on the carousel: views of the land, painted.
VIEWS_PAINTED = (('mountain', (-1750, -1250, 130), (-2300, -1650, 260), dict(radius=700)),
                 ('bridge', (-2860, 1330, 70), (-2680, 1650, 60), dict(radius=500)),
                 ('desert', (-330, 2250, 75), (-620, 2620, 50), dict(radius=450)),
                 ('lagoon', (2060, -10, 45), (2190, -130, 2), dict(radius=350)))
for i, (name, eye, target, options) in enumerate(VIEWS_PAINTED):
    view = photo(name, eye, target, **options)
    horizon = {'bridge': 196, 'mountain': 182}.get(name)  # the rows of the photo where the sea begins
    image = painted(with_water(view, horizon) if horizon else view, (232, 168))
    frame = Image.new('RGB', (256, 192), (222, 172, 56))
    d = ImageDraw.Draw(frame)
    d.rectangle((6, 6, 249, 185), fill=(120, 30, 26))
    frame.paste(image, (12, 12))
    d.rectangle((11, 11, 244, 180), outline=(240, 210, 120), width=3)
    for x, y in ((12, 12), (243, 12), (12, 179), (243, 179)):
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(232, 190, 80), outline=(120, 80, 20))
    put(name, frame, i * 256, 384)
# the mirrors: glass that shows a little of the room, with streaks of light
mirror = np.zeros((256, 128, 3))
for y in range(256):
    mirror[y] = np.array((150, 168, 176)) * (1 - y / 256) + np.array((86, 72, 62)) * (y / 256)
xx, yy = np.meshgrid(np.arange(128), np.arange(256))
for at, width, light in ((60, 16, 70), (100, 6, 90), (250, 24, 45)):
    mirror += light * np.clip(1 - abs(xx * 1.4 + yy * 0.7 - at) / width, 0, 1)[..., None]
image = Image.fromarray(mirror.clip(0, 255).astype(np.uint8))
d = ImageDraw.Draw(image)
d.rectangle((0, 0, 127, 255), outline=(222, 172, 56), width=9)
d.rectangle((11, 11, 116, 244), outline=(120, 80, 20), width=2)
put('mirror', image, 0, 576)
# the ornament of the rounding boards, of the deck rim and of the organ
image = noisy((140, 28, 26), 512, 96, 5)
d = ImageDraw.Draw(image)
for y in (6, 89):
    d.line((0, y, 511, y), fill=(232, 190, 80), width=7)
for x in range(0, 512, 128):
    for s in (1, -1):
        for k in range(3):
            r = 30 - 8 * k
            cx = x + 64 + s * (14 + 17 * k)
            d.arc((cx - r / 2, 48 - r / 2, cx + r / 2, 48 + r / 2), 0 if s > 0 else 180, 270 if s > 0 else 90, fill=(240, 204, 100), width=5)
    d.ellipse((x + 52, 36, x + 76, 60), fill=(240, 210, 120), outline=(90, 50, 10), width=3)
    d.ellipse((x + 60, 44, x + 68, 52), fill=(36, 62, 120))
put('ornament', image, 128, 576)
image = noisy((150, 108, 70), 256, 256, 10)
d = ImageDraw.Draw(image)
for x in range(0, 256, 32):
    d.line((x, 0, x, 255), fill=(72, 48, 30), width=2)
    y = int(rng.integers(20, 230))
    d.line((x, y, x + 32, y), fill=(72, 48, 30), width=2)
put('planks', image, 640, 576)
image = Image.new('RGB', (256, 64), (236, 222, 180))
d = ImageDraw.Draw(image)
d.rectangle((2, 2, 253, 61), outline=(150, 110, 50), width=4)
centred(d, (0, 4, 256, 64), 'Lottie', font(40, 'segoesc'), (110, 36, 30))
LOTTIE = image
image = noisy((34, 56, 104), 512, 64, 4)
d = ImageDraw.Draw(image)
d.rectangle((4, 4, 507, 59), outline=(232, 190, 80), width=6)
centred(d, (2, 10, 514, 64), "HOBSON'S  GALLOPERS", font(36, 'georgiab'), (90, 50, 10))
centred(d, (0, 7, 512, 64), "HOBSON'S  GALLOPERS", font(36, 'georgiab'), (244, 204, 92))
NAME = image
image = noisy(SWATCHES['skin'], 64, 64, 3)
d = ImageDraw.Draw(image)
for x in (20, 44):
    d.ellipse((x - 6, 20, x + 6, 32), fill=(244, 236, 224))
    d.ellipse((x - 3, 23, x + 3, 30), fill=(30, 24, 22))
    d.line((x - 8, 15, x + 8, 14), fill=(90, 50, 30), width=3)
    d.ellipse((x - 9 if x < 32 else x, 34, x if x < 32 else x + 9, 43), fill=(214, 110, 96))
d.line((32, 28, 29, 40, 34, 40), fill=(150, 96, 70), width=2)
d.arc((20, 36, 44, 54), 20, 160, fill=(140, 30, 28), width=4)
put('face', image, 0, 832)
# the door at the back of the ticket box
image = noisy((150, 36, 28), 128, 256, 5)
d = ImageDraw.Draw(image)
d.rectangle((2, 2, 125, 253), outline=(222, 172, 56), width=8)
for y0, y1 in ((22, 112), (132, 232)):
    d.rectangle((22, y0, 105, y1), outline=(96, 20, 16), width=6)
    d.rectangle((29, y0 + 7, 98, y1 - 7), outline=(222, 172, 56), width=3)
for y in (44, 204):
    d.rectangle((8, y, 40, y + 7), fill=(50, 48, 50))
d.ellipse((94, 116, 112, 134), fill=(240, 204, 100), outline=(90, 60, 20), width=3)
d.rectangle((100, 140, 106, 152), fill=(30, 24, 22))
put('door', image.resize((128, 192), Image.LANCZOS), 128, 832)
p.texture('ar_csheet', sheet, plain=True)

# ---- the papers
PAPER = {}
papers = Image.new('RGB', (1024, 1024), (200, 188, 160))


def place_paper(name, image, x, y):
    PAPER[name] = (x, y, image.width, image.height)
    papers.paste(image, (x, y))


def poster(town, year, extra, paper, ink, accent, view=None):
    image = noisy(paper, 256, 384, 6)
    d = ImageDraw.Draw(image)
    d.rectangle((7, 7, 248, 376), outline=accent, width=5)
    centred(d, (0, 16, 256, 0), "HOBSON'S", font(30, 'georgiab'), ink)
    centred(d, (0, 52, 256, 0), 'GALLOPERS', font(31, 'impact'), accent)
    if view:
        picture = view.resize((216, 162), Image.LANCZOS)
        grey = picture.convert('L')
        picture = Image.blend(picture, Image.merge('RGB', (grey, grey.point(lambda v: v * 0.9), grey.point(lambda v: v * 0.72))), 0.65)
        image.paste(picture, (20, 98))
        d.rectangle((19, 97, 236, 260), outline=ink, width=2)
    else:
        centred(d, (0, 106, 256, 0), 'THE ORIGINAL', font(22, 'georgia'), ink)
        centred(d, (0, 134, 256, 0), 'STEAM', font(46, 'impact'), accent)
        centred(d, (0, 188, 256, 0), 'CAROUSEL' if year > 1920 else 'RIDING', font(34, 'impact'), ink)
        centred(d, (0, 234, 256, 0), extra, font(19, 'georgiai'), ink)
    size = 34
    while d.textlength(town, font=font(size, 'georgiab')) > 226:
        size -= 1
    centred(d, (0, 272, 256, 0), town, font(size, 'georgiab'), ink)
    centred(d, (0, 318, 256, 0), str(year), font(42, 'impact'), accent)
    return image


town = lambda name, x, y, z: photo(name, (x + 75, y - 70, z + 32), (x, y, z + 4), radius=180)
POSTERS = (('BLUEBERRY', 1911, 'One penny a ride', (226, 208, 164), (60, 36, 24), (150, 40, 30), None),
           ('DILLIMORE', 1923, 'With the steam organ', (214, 180, 130), (44, 34, 30), (30, 80, 70), None),
           ('FORT CARSON', 1936, '', (224, 214, 190), (40, 36, 60), (170, 90, 30), town('carson', -150, 1110, 20)),
           ('ANGEL PINE', 1949, '', (210, 214, 190), (30, 50, 40), (150, 40, 30), town('pine', -2090, -2340, 30)),
           ('MONTGOMERY', 1957, 'County Fair Week', (232, 196, 90), (60, 24, 20), (30, 60, 130), None),
           ('PALOMINO CREEK', 1964, '', (226, 208, 176), (60, 36, 24), (40, 90, 60), town('creek', 2300, 30, 26)),
           ('BAYSIDE', 1973, 'By the water', (196, 214, 220), (24, 40, 80), (170, 40, 40), None),
           ('LAS BARRANCAS', 1981, 'Ten days only', (228, 170, 120), (64, 24, 16), (44, 60, 100), None))
for i, q in enumerate(POSTERS):
    place_paper('poster%d' % i, poster(*q), (i % 4) * 256, (i // 4) * 384)
image = noisy((230, 224, 204), 512, 128, 4)
d = ImageDraw.Draw(image)
d.rectangle((5, 5, 506, 122), outline=(150, 36, 28), width=7)
centred(d, (0, 10, 512, 0), 'NO RIDERS', font(52, 'impact'), (150, 36, 28))
centred(d, (0, 74, 512, 0), 'They are older than you and their legs are glued.', font(19), (40, 30, 24))
place_paper('gate', image, 0, 768)
image = noisy((36, 56, 100), 256, 128, 4)
d = ImageDraw.Draw(image)
d.rectangle((4, 4, 251, 123), outline=(232, 190, 80), width=5)
centred(d, (0, 14, 256, 0), 'TICKETS', font(46, 'impact'), (244, 206, 96))
centred(d, (0, 78, 256, 0), 'one ride 25c', font(26, 'georgiab'), (232, 224, 204))
place_paper('tickets', image, 512, 768)
# the list of the painter, by hand
image = noisy((236, 230, 208), 192, 256, 3)
d = ImageDraw.Draw(image)
hand = font(17, 'segoepr')
d.text((12, 6), 'Repainting, 1992', font=font(18, 'segoeprb'), fill=(34, 40, 90))
for i, line in enumerate(('Duke  - done', 'Major - done', 'Bess  - done', 'the swan - done', 'Prince - March', 'the pig - ears!',
                          'Captain - half', 'Lottie - no.', '   Leave her.')):
    d.text((14, 36 + 23 * i), line, font=hand, fill=(34, 40, 90))
place_paper('list', image, 768, 768)
image = noisy((150, 104, 62), 256, 64, 8)
d = ImageDraw.Draw(image)
centred(d, (0, 6, 256, 0), 'BUTTONS', font(40, 'segoeprb'), (44, 26, 14))
place_paper('buttons', image, 0, 896)
place_paper('lottie', LOTTIE, 256, 896)
place_paper('name', NAME, 0, 960)
p.texture('ar_cpapers', papers)

for name, archive in (('sw_barnwood4', 'ce_farmxref'), ('sw_barnfloor1', 'sw_farm1'), ('cj_darkwood', 'break_farm'),
                      ('forestfloorbranch256', 'ce_farmxref')):
    p.texture(name, like=(archive, name))
WOOD, PLANK, DARK, STRAW = 'sw_barnwood4', 'sw_barnfloor1', 'cj_darkwood', 'forestfloorbranch256'


# ---- our own faces
class Mesh:
    """Faces in the frame of the building (or around `origin`), with one part for each texture."""

    def __init__(self):
        self.faces, self.solid = {}, col.Collision('new', 0)

    def face(self, points, facing, texture, uv, colour=(255, 255, 255), glow=False, normals=None, shade=1.0):
        c, uv = np.asarray(points, float), np.asarray(uv, float)
        f = np.asarray(facing, float)
        f = f / (np.linalg.norm(f) + 1e-12)
        n = sum(np.cross(c[i], c[(i + 1) % len(c)]) for i in range(len(c)))
        normals = np.tile(f, (len(c), 1)) if normals is None else np.asarray(normals, float)
        if np.dot(n, f) < 0:
            c, uv, normals = c[::-1], uv[::-1], normals[::-1]
        self.faces.setdefault(texture, []).append((c, normals, uv, colour, glow, shade))

    # ---- textures that repeat
    def flat(self, points, facing, texture, rate=0.5, colour=(255, 255, 255), shade=1.0, along=None):
        """A face with a texture that repeats `rate` times a metre. along: the axis of the building that runs across the picture."""
        c = np.asarray(points, float)
        axis = int(np.argmax(abs(np.asarray(facing, float))))
        a, b = [i for i in range(3) if i != axis]
        if along is not None and along != a:
            a, b = b, a
        self.face(c, facing, texture, np.stack([c[:, a] * rate, -c[:, b] * rate], 1), colour, shade=shade)

    def box(self, low, high, texture, colour=(255, 255, 255), solid=False, faces='xXyYzZ', rate=0.7, turn=0, shade=1.0, glow=False):
        """texture: a tile of the sheet by name, or a texture that repeats."""
        low, high = np.asarray(low, float), np.asarray(high, float)
        middle = (low + high) / 2
        a = math.radians(turn)
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        for name in faces:
            axis, end = 'xyz'.index(name.lower()), name.isupper()
            i, j = [k for k in range(3) if k != axis]
            c = []
            for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
                q = np.empty(3)
                q[axis] = (high if end else low)[axis]
                q[i], q[j] = (low, high)[u][i], (low, high)[v][j]
                c.append(q)
            normal = np.zeros(3)
            normal[axis] = 1 if end else -1
            spun = (np.array(c) - middle) @ R.T + middle
            if texture in SHEET:
                self.tile(spun, normal @ R.T, texture, ((0, 1), (1, 1), (1, 0), (0, 0)), colour, glow=glow, shade=shade)
            else:
                uv = np.array([(q[i] * rate, -q[j] * rate) for q in c])
                self.face(spun, normal @ R.T, texture, uv, colour, glow, shade=shade)
        if solid:
            self.collide(low, high, turn)

    def collide(self, low, high, turn=0):
        low, high = np.asarray(low, float), np.asarray(high, float)
        if not turn:
            self.solid.boxes.append((*low, *high, 0, 0, 0, 0))
            return
        a = math.radians(turn)
        middle = (low + high) / 2
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        c = np.array([[(low, high)[i][0], (low, high)[j][1], (low, high)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
        c = (c - middle) @ R.T + middle
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            self.solid.add_faces(c[list(q)], [(0, 1, 2), (0, 2, 3)], 4)

    # ---- tiles of the sheets
    def tile(self, points, facing, name, st, colour=(255, 255, 255), glow=False, normals=None, shade=1.0, sheet='ar_csheet'):
        """st: the place of each corner on the tile, 0 to 1 from its left top."""
        x, y, w, h = (SHEET if sheet == 'ar_csheet' else PAPER)[name]
        inset = 1.5 if sheet == 'ar_csheet' else 0.5
        uv = [((x + inset + s * (w - 2 * inset)) / 1024, (y + inset + t * (h - 2 * inset)) / 1024) for s, t in st]
        self.face(points, facing, sheet, uv, colour, glow, normals, shade)

    def card(self, centre, normal, width, height, name, up=UP, sheet='ar_csheet', shade=1.0, glow=False):
        """A tile on an upright face (or a lying one, then `up` is its far edge)."""
        n = np.asarray(normal, float) / np.linalg.norm(normal)
        top = np.asarray(up, float)
        right = np.cross(top, n)
        right /= np.linalg.norm(right)
        top = np.cross(n, right)
        c = [np.asarray(centre) + right * width / 2 * i + top * height / 2 * j for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        self.tile(c, n, name, ((0, 0), (1, 0), (1, 1), (0, 1)), shade=shade, sheet=sheet, glow=glow)

    def rod(self, a, b, radius, name, sides=5, radius_b=None, ends='', glow=False, shade=1.0, colour=(255, 255, 255)):
        a, b = np.asarray(a, float), np.asarray(b, float)
        axis = (b - a) / np.linalg.norm(b - a)
        u = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(axis, u)
        r1 = radius if radius_b is None else radius_b
        ring = [u * math.cos(2 * math.pi * i / sides) + v * math.sin(2 * math.pi * i / sides) for i in range(sides)]
        for i in range(sides):
            m, n = ring[i], ring[(i + 1) % sides]
            pts, st, nn = [a + m * radius, a + n * radius], [(i / sides, 0), ((i + 1) / sides, 0)], [m, n]
            if r1 > 1e-4:
                pts += [b + n * r1, b + m * r1]
                st += [((i + 1) / sides, 1), (i / sides, 1)]
                nn += [n, m]
            else:
                pts.append(b)
                st.append(((i + 0.5) / sides, 1))
                nn.append(m + n)
            self.tile(pts, m + n, name, st, colour, glow, [q / np.linalg.norm(q) for q in nn], shade)
        for flag, q, r, f in (('a', a, radius, -axis), ('b', b, r1, axis)):
            if flag in ends:
                self.tile([q + m * r for m in ring], f, name, [(0.5 + 0.4 * m @ u, 0.5 + 0.4 * m @ v) for m in ring], colour, glow, shade=shade)

    def loft(self, rings, name, sides=6, caps='ab', frame=None, colour=(255, 255, 255), shade=1.0, side=(0, 1, 0)):
        """A smooth body through rings (centre, radius sideways, radius the other way). frame: from the frame of an animal to
        the frame of the model. name: a tile, or a function of the middle of a ring piece that gives one."""
        at = frame or (lambda q: np.asarray(q, float))
        origin = at((0, 0, 0))
        turn = lambda d: at(d) - origin
        centres = [np.asarray(q[0], float) for q in rings]
        points, normals = [], []
        lateral = np.asarray(side, float)
        for k, (c, ra, rb) in enumerate(rings):
            along = centres[min(k + 1, len(rings) - 1)] - centres[max(k - 1, 0)]
            along /= np.linalg.norm(along)
            u = lateral - along * (lateral @ along)
            u /= np.linalg.norm(u)
            v = np.cross(along, u)
            angles = [2 * math.pi * (i + 0.5) / sides for i in range(sides)]
            points.append([np.asarray(c) + u * ra * math.cos(t) + v * rb * math.sin(t) for t in angles])
            out = [u * math.cos(t) / ra + v * math.sin(t) / rb for t in angles]
            normals.append([n / np.linalg.norm(n) for n in out])
        for k in range(len(rings) - 1):
            tile = name((centres[k] + centres[k + 1]) / 2) if callable(name) else name
            for i in range(sides):
                j = (i + 1) % sides
                q = [points[k][i], points[k][j], points[k + 1][j], points[k + 1][i]]
                n = [normals[k][i], normals[k][j], normals[k + 1][j], normals[k + 1][i]]
                st = [(i / sides, k / (len(rings) - 1)), ((i + 1) / sides, k / (len(rings) - 1)),
                      ((i + 1) / sides, (k + 1) / (len(rings) - 1)), (i / sides, (k + 1) / (len(rings) - 1))]
                self.tile([at(x) for x in q], turn(sum(n)), tile, st, colour, normals=[turn(x) for x in n], shade=shade)
        for flag, k, sign in (('a', 0, -1), ('b', len(rings) - 1, 1)):
            if flag in caps:
                tile = name(centres[k]) if callable(name) else name
                along = centres[min(k + 1, len(rings) - 1)] - centres[max(k - 1, 0)]
                self.tile([at(x) for x in points[k]], turn(sign * along), tile,
                          [(0.5 + 0.4 * math.cos(2 * math.pi * i / sides), 0.5 + 0.4 * math.sin(2 * math.pi * i / sides)) for i in range(sides)],
                          colour, shade=shade)

    def plate(self, outline, name, thick, frame, plane=1, colour=(255, 255, 255)):
        """A flat shape with thickness: corners (a, b), convex, in the plane across the axis `plane` of the animal."""
        at = frame or (lambda q: np.asarray(q, float))
        origin = at((0, 0, 0))
        a, b = [i for i in range(3) if i != plane]

        def point(q, off):
            out = np.zeros(3)
            out[a], out[b], out[plane] = q[0], q[1], off
            return out
        low, high = np.min(outline, 0), np.max(outline, 0)
        st = [tuple((np.asarray(q) - low) / (high - low + 1e-9)) for q in outline]
        middle = np.mean(outline, 0)
        for off, sign in ((thick[0], -1), (thick[1], 1)):
            n = np.zeros(3)
            n[plane] = sign
            self.tile([at(point(q, off)) for q in outline], at(n) - origin, name, st, colour)
        for q, r in zip(outline, list(outline[1:]) + [outline[0]]):
            out = point(((q[0] + r[0]) / 2 - middle[0], (q[1] + r[1]) / 2 - middle[1]), 0)
            self.tile([at(point(q, thick[0])), at(point(r, thick[0])), at(point(r, thick[1])), at(point(q, thick[1]))],
                      at(out) - origin, name, ((0, 0), (1, 0), (1, 0.2), (0, 0.2)), colour, shade=0.85)

    def parts(self, floor, glow_day=1.0):
        out = []
        for texture, group in self.faces.items():
            v, t, uvs, normals, day, night = [], [], [], [], [], []
            for c, nn, uv, colour, glow, shade in group:
                base = len(v)
                v += list(c)
                uvs += list(uv)
                normals += list(nn)
                for q, n in zip(c, nn):
                    k = shade * (0.84 + 0.16 * min(1.0, max(q[2] - floor, 0) / 0.8)) * (0.86 + 0.14 * n[2] + 0.06 * n[1] + 0.03 * n[0])
                    d, m = ((1.0, 1.0, 1.0), (1.0, 1.0, 1.0)) if glow else ((0.72, 0.68, 0.60), (0.56, 0.45, 0.32))
                    k = 1.0 if glow else k
                    day.append([min(255, colour[i] * d[i] * k) for i in range(3)] + [255])
                    night.append([min(255, colour[i] * m[i] * k) for i in range(3)] + [255])
                t += [(base, base + i, base + i + 1) for i in range(1, len(c) - 1)]
            out.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [dff.material(texture)], uvs, np.array(normals),
                                np.array(day, np.uint8), np.array(night, np.uint8)))
        return out

    def triangles(self):
        return sum(len(f[0]) - 2 for group in self.faces.values() for f in group)

    def make(self, name, at=(0, 0, 0), floor=F):
        return p.make([dff.merge(self.parts(floor))], at, self.solid if (self.solid.boxes or len(self.solid.t)) else None, name=name)


# ================= the animals. Each one is made along +x with the middle of its body at 0, and `frame` puts it in its place.
def frame_at(position, heading, scale=1.0):
    a = math.radians(heading)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    position = np.asarray(position, float)
    return lambda q: R @ (np.asarray(q, float) * scale) + position


def horse_neck(m, at, coat, mane, caps=''):
    m.loft([((0.27, 0, 0.04), 0.11, 0.14), ((0.41, 0, 0.25), 0.075, 0.115), ((0.50, 0, 0.43), 0.062, 0.088)], coat, 6, caps, at)
    # the head
    m.loft([((0.46, 0, 0.48), 0.055, 0.065), ((0.555, 0, 0.475), 0.078, 0.095), ((0.67, 0, 0.375), 0.048, 0.062),
            ((0.755, 0, 0.29), 0.045, 0.048)], coat, 6, 'ab', at)
    for s in (-1, 1):
        base = [(0.49, s * 0.025, 0.545), (0.535, s * 0.06, 0.54), (0.50, s * 0.068, 0.535)]
        tip = (0.485, s * 0.058, 0.655)
        for a, b in zip(base, base[1:] + base[:1]):
            out = (np.add(a, b) / 2 - np.mean(base, 0)) * (1, 1, 0)
            m.tile([at(a), at(b), at(tip)], at(out) - at((0, 0, 0)), mane, ((0, 1), (1, 1), (0.5, 0)))
        eye = [(0.585, s * 0.076, 0.485), (0.61, s * 0.075, 0.475), (0.598, s * 0.074, 0.51)]
        m.tile([at(q) for q in eye], at((0, s, 0)) - at((0, 0, 0)), 'eye', ((0, 0), (1, 0), (0.5, 1)))
    # the carved mane down the neck, and a lock on the forehead
    m.plate([(0.22, 0.14), (0.31, 0.11), (0.47, 0.44), (0.48, 0.57), (0.36, 0.45), (0.25, 0.27)], mane, (-0.028, 0.028), at)


def horse(m, at, coat, cloth, mane='mane_dark', half=None, name=None):
    """A galloping carousel horse of about 370 triangles. half: the coat of its hind part, while it is being painted."""
    tile = (lambda c: coat if c[0] > -0.06 else half) if half else coat
    m.loft([((-0.50, 0, 0.04), 0.055, 0.07), ((-0.41, 0, 0.035), 0.15, 0.17), ((-0.19, 0, 0.0), 0.165, 0.165),
            ((0.07, 0, -0.01), 0.15, 0.17), ((0.27, 0, 0.02), 0.165, 0.195), ((0.41, 0, 0.05), 0.085, 0.12)], tile, 8, 'ab', at)
    horse_neck(m, at, coat, mane)
    m.loft([((-0.47, 0, 0.11), 0.035, 0.035), ((-0.62, 0, 0.11), 0.065, 0.075), ((-0.70, 0, -0.08), 0.05, 0.075),
            ((-0.67, 0, -0.30), 0.012, 0.012)], mane, 5, 'b', at)
    rear = half or coat
    for s, lift in ((-1, 0.0), (1, 0.07)):
        y = s * 0.09
        for points, radii, skin in (([(0.27, y, -0.05), (0.47 + lift, y, -0.23 + lift), (0.39 + lift, y, -0.43 + lift),
                                      (0.39 + lift, y, -0.52 + lift)], (0.068, 0.038, 0.028, 0.046), coat),
                                    ([(-0.34, y, -0.03), (-0.31 + lift / 2, y, -0.27), (-0.48 + lift, y, -0.44 + lift / 2),
                                      (-0.50 + lift, y, -0.53 + lift / 2)], (0.085, 0.042, 0.028, 0.046), rear)):
            m.loft([(points[0], radii[0], radii[0]), (points[1], radii[1], radii[1]), (points[2], radii[2], radii[2])], skin, 4, '', at)
            m.loft([(points[2], 0.034, 0.034), (points[3], 0.048, 0.048)], 'hoof', 4, 'b', at)
    # saddle cloth and saddle
    arc = lambda x, t, r: (x, 0.165 * r * math.sin(t), 0.0 + 0.173 * r * math.cos(t))
    angles = np.radians((-112, -68, -30, 0, 30, 68, 112))
    for i, (a, b) in enumerate(zip(angles, angles[1:])):
        q = [arc(-0.23, a, 1.045), arc(0.14, a, 1.045), arc(0.14, b, 1.045), arc(-0.23, b, 1.045)]
        normal = at((0, math.sin((a + b) / 2), math.cos((a + b) / 2))) - at((0, 0, 0))
        m.tile([at(x) for x in q], normal, cloth, ((0, i / 6), (1, i / 6), (1, (i + 1) / 6), (0, (i + 1) / 6)))
    m.loft([((-0.17, 0, 0.215), 0.085, 0.035), ((-0.09, 0, 0.19), 0.095, 0.028), ((0.05, 0, 0.19), 0.075, 0.028),
            ((0.11, 0, 0.235), 0.035, 0.03)], 'brown', 6, 'ab', at)
    if name:  # on both sides of the saddle cloth
        for s in (-1, 1):
            c = [(-0.20, s * 0.181, 0.045), (0.11, s * 0.181, 0.045), (0.11, s * 0.181, -0.04), (-0.20, s * 0.181, -0.04)]
            left = ((0, 0), (1, 0), (1, 1), (0, 1)) if s < 0 else ((1, 0), (0, 0), (0, 1), (1, 1))
            m.tile([at(q) for q in c], at((0, s, 0)) - at((0, 0, 0)), name, left, sheet='ar_cpapers')


def swan(m, at):
    m.loft([((-0.55, 0, 0.12), 0.03, 0.03), ((-0.38, 0, 0.0), 0.2, 0.15), ((-0.08, 0, -0.08), 0.27, 0.17), ((0.2, 0, -0.05), 0.21, 0.16),
            ((0.36, 0, 0.02), 0.08, 0.1)], 'swan', 8, 'ab', at)
    m.loft([((0.3, 0, -0.01), 0.075, 0.09), ((0.44, 0, 0.17), 0.05, 0.055), ((0.40, 0, 0.35), 0.043, 0.045), ((0.34, 0, 0.5), 0.04, 0.042),
            ((0.40, 0, 0.61), 0.05, 0.052), ((0.50, 0, 0.60), 0.055, 0.05)], 'swan', 6, 'b', at)
    m.loft([((0.50, 0, 0.60), 0.035, 0.032), ((0.62, 0, 0.53), 0.008, 0.008)], 'orange', 5, 'b', at)
    for s in (-1, 1):
        # a raised wing of carved feathers on each side of the seat
        for k, (dx, dz) in enumerate(((0.0, 0.0), (-0.1, -0.04), (-0.2, -0.09))):
            m.plate([(0.16 + dx, -0.04 + dz), (-0.20 + dx, -0.10 + dz), (-0.48 + dx, 0.30 + dz), (-0.14 + dx, 0.17 + dz)],
                    'swan' if k != 1 else 'cream', sorted((s * (0.225 + 0.016 * k), s * (0.245 + 0.016 * k))), at)
        eye = [(0.445, s * 0.05, 0.62), (0.475, s * 0.052, 0.615), (0.46, s * 0.05, 0.645)]
        m.tile([at(q) for q in eye], at((0, s, 0)) - at((0, 0, 0)), 'eye', ((0, 0), (1, 0), (0.5, 1)))
    m.plate([(-0.18, -0.19), (0.14, -0.19), (0.14, 0.19), (-0.18, 0.19)], 'cloth0', (0.085, 0.12), at, plane=2)


def pig(m, at):
    m.loft([((-0.42, 0, -0.02), 0.09, 0.09), ((-0.32, 0, -0.01), 0.21, 0.21), ((-0.04, 0, -0.04), 0.235, 0.225), ((0.22, 0, -0.01), 0.2, 0.2),
            ((0.33, 0, 0.04), 0.12, 0.13)], 'pink', 8, 'ab', at)
    m.loft([((0.3, 0, 0.07), 0.13, 0.135), ((0.45, 0, 0.11), 0.115, 0.11), ((0.55, 0, 0.09), 0.07, 0.065), ((0.63, 0, 0.09), 0.072, 0.068)],
           'pink', 7, 'ab', at)
    for s in (-1, 1):
        ear = [(0.37, s * 0.06, 0.19), (0.47, s * 0.13, 0.18), (0.44, s * 0.13, 0.31)]
        for n in ((1, 0, 0), (-1, 0, 0)):
            m.tile([at(q) for q in ear], at(n) - at((0, 0, 0)), 'pink', ((0, 1), (1, 1), (0.5, 0)), shade=0.85)
        eye = [(0.47, s * 0.108, 0.135), (0.50, s * 0.102, 0.135), (0.485, s * 0.103, 0.17)]
        m.tile([at(q) for q in eye], at((0, s, 0)) - at((0, 0, 0)), 'eye', ((0, 0), (1, 0), (0.5, 1)))
        nostril = [(0.632, s * 0.035, 0.08), (0.632, s * 0.012, 0.075), (0.632, s * 0.025, 0.115)]
        m.tile([at(q) for q in nostril], at((1, 0, 0)) - at((0, 0, 0)), 'eye', ((0, 0), (1, 0), (0.5, 1)))
        for x, reach in ((0.2, 0.12), (-0.28, -0.1)):
            m.loft([((x, s * 0.12, -0.14), 0.075, 0.075), ((x + reach, s * 0.13, -0.29), 0.045, 0.045),
                    ((x + reach * 1.2, s * 0.13, -0.40), 0.038, 0.038)], 'pink', 4, '', at)
            m.loft([((x + reach * 1.2, s * 0.13, -0.40), 0.043, 0.043), ((x + reach * 1.3, s * 0.13, -0.46), 0.046, 0.046)], 'hoof', 4, 'b', at)
    for a, b in zip(((-0.42, 0, 0.02), (-0.5, 0.03, 0.08), (-0.52, -0.02, 0.14), (-0.46, -0.03, 0.12)),
                    ((-0.5, 0.03, 0.08), (-0.52, -0.02, 0.14), (-0.46, -0.03, 0.12), (-0.48, 0.02, 0.07))):
        m.rod(at(a), at(b), 0.018, 'pink', 3)
    # The blanket has its corners over the edges of the body, a little further out, so that the body does not show through.
    stations = [(x, np.interp(x, (-0.32, -0.04, 0.22), (-0.01, -0.04, -0.01)), np.interp(x, (-0.32, -0.04, 0.22), (0.21, 0.235, 0.20)),
                 np.interp(x, (-0.32, -0.04, 0.22), (0.21, 0.225, 0.20))) for x in (-0.18, -0.04, 0.12)]
    angles = np.radians((-22.5, 22.5, 67.5, 112.5, 157.5, 202.5))
    point = lambda st, t: (st[0], 1.07 * st[2] * math.cos(t), st[1] + 1.07 * st[3] * math.sin(t))
    for k, (near, far) in enumerate(zip(stations, stations[1:])):
        for i, (a, b) in enumerate(zip(angles, angles[1:])):
            q = [point(near, a), point(far, a), point(far, b), point(near, b)]
            normal = at((0, math.cos((a + b) / 2), math.sin((a + b) / 2))) - at((0, 0, 0))
            m.tile([at(x) for x in q], normal, 'cloth2', ((k / 2, i / 5), ((k + 1) / 2, i / 5), ((k + 1) / 2, (i + 1) / 5), (k / 2, (i + 1) / 5)))


def rooster(m, at):
    m.loft([((-0.34, 0, 0.12), 0.07, 0.08), ((-0.16, 0, -0.03), 0.17, 0.18), ((0.08, 0, -0.06), 0.19, 0.2), ((0.28, 0, 0.05), 0.11, 0.13)],
           'brown', 8, 'ab', at)
    m.loft([((0.22, 0, 0.05), 0.11, 0.13), ((0.35, 0, 0.28), 0.07, 0.08), ((0.37, 0, 0.43), 0.062, 0.065), ((0.46, 0, 0.47), 0.042, 0.045)],
           'orange', 6, 'b', at)
    m.loft([((0.46, 0, 0.47), 0.03, 0.03), ((0.58, 0, 0.42), 0.006, 0.006)], 'gold', 4, 'b', at)
    m.plate([(0.28, 0.47), (0.33, 0.59), (0.37, 0.53), (0.41, 0.60), (0.45, 0.50)], 'comb', (-0.02, 0.02), at)
    m.plate([(0.42, 0.42), (0.46, 0.43), (0.44, 0.33)], 'comb', (-0.018, 0.018), at)
    for k, (tile, tip, high) in enumerate((('teal', -0.72, 0.50), ('blue', -0.79, 0.34), ('green', -0.76, 0.16), ('teal', -0.62, 0.62))):
        m.plate([(-0.24, 0.02), (-0.30, 0.14), (tip + 0.14, high + 0.03), (tip, high - 0.12)], tile, (-0.05 + 0.032 * k, -0.02 + 0.032 * k), at)
    for s in (-1, 1):
        m.plate([(0.14, 0.04), (-0.2, 0.08), (-0.34, -0.04), (-0.05, -0.14)], 'comb', sorted((s * 0.18, s * 0.215)), at)
        eye = [(0.385, s * 0.066, 0.45), (0.41, s * 0.063, 0.45), (0.398, s * 0.063, 0.478)]
        m.tile([at(q) for q in eye], at((0, s, 0)) - at((0, 0, 0)), 'eye', ((0, 0), (1, 0), (0.5, 1)))
        m.rod(at((0.04, s * 0.08, -0.2)), at((0.12 + s * 0.05, s * 0.09, -0.42)), 0.028, 'gold', 4)
        for toe in ((0.11, 0.0), (0.02, 0.07), (0.02, -0.07)):
            m.rod(at((0.12 + s * 0.05, s * 0.09, -0.42)), at((0.12 + s * 0.05 + toe[0], s * 0.09 + toe[1], -0.45)), 0.014, 'gold', 3)


# ================= the carousel: one model around its axis, which turns in the evening. It has no collision, and the fence keeps
# people away.
merry = Mesh()
DECK, DECK_R, DRUM_R = 0.28, 3.3, 1.05
BOARD_Z0, BOARD_Z1, BOARD_R, PEAK = 2.92, 3.34, 3.42, 4.42
circle = lambda r, a, z: np.array((r * math.cos(a), r * math.sin(a), z))
SEG = 24
for i in range(SEG):
    a, b = 2 * math.pi * i / SEG, 2 * math.pi * (i + 1) / SEG
    mid = circle(1, (a + b) / 2, 0)
    # the deck and its painted edge
    merry.tile([circle(DRUM_R, a, DECK), circle(DECK_R, a, DECK), circle(DECK_R, b, DECK), circle(DRUM_R, b, DECK)], UP, 'planks',
               ((0.36, 0), (0, 1), (1, 1), (0.64, 0)), shade=1.0 if i % 2 else 0.93)
    merry.tile([circle(DECK_R, a, 0.06), circle(DECK_R, b, 0.06), circle(DECK_R, b, DECK), circle(DECK_R, a, DECK)], mid, 'ornament',
               ((i % 4 / 4, 1), (i % 4 / 4 + 0.25, 1), (i % 4 / 4 + 0.25, 0), (i % 4 / 4, 0)))
    merry.rod(circle(DECK_R, a, DECK), circle(DECK_R, b, DECK), 0.025, 'gold', 4)
    # the rounding boards under the roof, with a scalloped gold edge below
    board = [circle(BOARD_R, a, BOARD_Z0), circle(BOARD_R, b, BOARD_Z0), circle(BOARD_R, b, BOARD_Z1), circle(BOARD_R, a, BOARD_Z1)]
    merry.tile(board, mid, 'ornament', ((i % 4 / 4, 1), (i % 4 / 4 + 0.25, 1), (i % 4 / 4 + 0.25, 0), (i % 4 / 4, 0)), glow=False)
    merry.tile([q - mid * 0.004 for q in board], -mid, 'cream' if i % 2 else 'red', ((0, 1), (1, 1), (1, 0), (0, 0)), shade=0.8)
    merry.tile([circle(BOARD_R, a, BOARD_Z0), circle(BOARD_R, b, BOARD_Z0), circle(BOARD_R, (a + b) / 2, BOARD_Z0 - 0.16)], mid, 'gold',
               ((0, 0), (1, 0), (0.5, 1)))
    merry.tile([circle(BOARD_R - 0.004, a, BOARD_Z0), circle(BOARD_R - 0.004, b, BOARD_Z0), circle(BOARD_R - 0.004, (a + b) / 2, BOARD_Z0 - 0.16)],
               -mid, 'gold', ((0, 0), (1, 0), (0.5, 1)), shade=0.7)
    # the striped tent roof, seen from below as well
    stripe = 'red' if i % 2 else 'cream'
    for (r0, z0), (r1, z1) in (((BOARD_R + 0.08, BOARD_Z1), (1.9, 3.82)), ((1.9, 3.82), (0.14, PEAK))):
        c = [circle(r0, a, z0), circle(r0, b, z0), circle(r1, b, z1), circle(r1, a, z1)]
        st = ((0, 1), (1, 1), (1, 0), (0, 0))
        merry.tile(c, mid + UP * 1.5, stripe, st, shade=1.05)
        merry.tile([q - UP * 0.025 for q in c], -(mid + UP * 1.5), stripe, st, shade=0.92, glow=False)
    merry.rod(circle(BOARD_R + 0.08, a, BOARD_Z1), circle(BOARD_R + 0.08, b, BOARD_Z1), 0.03, 'gold', 4)
    # bulbs under the boards and on the edge of the roof
    for r, z, k in ((BOARD_R + 0.03, BOARD_Z0 + 0.02, 0.0), (BOARD_R + 0.11, BOARD_Z1 + 0.035, 0.5)):
        q = circle(r, a + (b - a) * k, z)
        tile = ('lamp', 'lamp', 'lamp_red', 'lamp', 'lamp', 'lamp_green')[i % 6]
        for up in (1, -1):
            for n in range(4):
                s0, s1 = circle(0.045, n * math.pi / 2, 0), circle(0.045, (n + 1) * math.pi / 2, 0)
                merry.tile([q + s0, q + s1, q + UP * 0.055 * up], s0 + s1 + UP * up * 0.03, tile, ((0, 0), (1, 0), (0.5, 1)), glow=True)
# the gold ball and the flag
merry.rod((0, 0, PEAK - 0.06), (0, 0, PEAK + 0.2), 0.04, 'gold', 6)
merry.rod((0, 0, PEAK + 0.02), (0, 0, PEAK + 0.11), 0.05, 'gold', 8, radius_b=0.11)
merry.rod((0, 0, PEAK + 0.11), (0, 0, PEAK + 0.2), 0.11, 'gold', 8, radius_b=0.04)
for n in ((0, 1, 0), (0, -1, 0)):
    merry.tile([(0, 0, PEAK + 0.42), (0.34, 0, PEAK + 0.33), (0, 0, PEAK + 0.24)], n, 'red', ((0, 0), (1, 0.5), (0, 1)))
merry.rod((0, 0, PEAK + 0.2), (0, 0, PEAK + 0.43), 0.012, 'iron', 4)
# the middle: eight sides with mirrors and painted landscapes in turn
merry.rod((0, 0, DECK), (0, 0, DECK + 0.62), DRUM_R + 0.04, 'red', 8)
for i in range(8):
    a, b = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8
    mid = circle(1, (a + b) / 2, 0)
    face = [circle(DRUM_R, a, DECK + 0.62), circle(DRUM_R, b, DECK + 0.62), circle(DRUM_R, b, 2.5), circle(DRUM_R, a, 2.5)]
    merry.tile(face, mid, 'cream' if i % 2 == 0 else 'blue', ((0, 1), (1, 1), (1, 0), (0, 0)))
    centre = mid * (DRUM_R * math.cos(math.pi / 8) + 0.012)
    if i % 2 == 0:
        merry.card(centre + UP * 1.75, mid, 0.68, 1.55, 'mirror')
    else:
        name = VIEWS_PAINTED[i // 2][0]
        merry.card(centre + UP * 1.82, mid, 0.76, 0.6, name)
        for z in (1.2, 2.34):
            merry.card(centre + UP * z, mid, 0.72, 0.16, 'ornament')
    merry.rod(circle(DRUM_R, a, DECK), circle(DRUM_R, a, 2.5), 0.035, 'gold', 5)
    # the canopy over the middle reaches up to the roof
    cone = [circle(DRUM_R + 0.12, a, 2.5), circle(DRUM_R + 0.12, b, 2.5), circle(0.3, b, 3.05), circle(0.3, a, 3.05)]
    for facing_, lift in ((mid + UP, 0), (-mid - UP, -0.02)):
        merry.tile([q + UP * lift for q in cone], facing_, 'red' if i % 2 else 'cream', ((0, 1), (1, 1), (1, 0), (0, 0)))
merry.rod((0, 0, 3.0), (0, 0, PEAK), 0.09, 'gold', 6)
# rafters of the roof, seen from below
for i in range(8):
    a = 2 * math.pi * i / 8
    merry.rod((0, 0, 3.55), circle(BOARD_R - 0.05, a, BOARD_Z1 - 0.07), 0.035, 'gold', 4)
# the twelve animals: eight outside and four inside, all go the same way
ANIMALS = []


def mount(angle, radius, height, kind, *args, **options):
    a = math.radians(angle)
    at = frame_at((radius * math.cos(a), radius * math.sin(a), height), angle + 90)
    before = merry.triangles()
    kind(merry, at, *args, **options)
    ANIMALS.append((kind.__name__, merry.triangles() - before))
    top = BOARD_Z1 if radius > 2 else 3.4
    pole = at((0.12, 0, 0))
    merry.rod((pole[0], pole[1], DECK), (pole[0], pole[1], top), 0.024, 'gold', 6)


mount(0, 2.62, 1.12, horse, 'white', 'cloth0', 'mane_light')
mount(45, 2.62, 1.00, horse, 'chestnut', 'cloth1', 'mane_red')
mount(90, 2.62, 1.14, swan)
mount(135, 2.62, 0.98, horse, 'black', 'cloth3', 'mane_light')
# Lottie, the one that nobody paints again. She stands low, so that her name is at the height of the eyes of a child.
mount(180, 2.62, 1.06, horse, 'faded', 'cloth7', 'mane_light', name='lottie')
mount(225, 2.62, 0.96, pig)
mount(270, 2.62, 1.12, horse, 'palomino', 'cloth4', 'mane_light')
mount(315, 2.62, 1.00, horse, 'dapple', 'cloth2', 'mane_dark')
mount(22, 1.62, 0.95, horse, 'bay', 'cloth5', 'mane_dark')
mount(112, 1.62, 1.00, rooster)
mount(202, 1.62, 1.10, horse, 'white', 'cloth6', 'mane_red')
mount(292, 1.62, 0.98, horse, 'black', 'cloth1', 'mane_dark')
carousel = merry.make('ar_cb_carousel', (CX, CY, F), floor=0.0)

# ================= the barn from inside: floor, walls, roof, beams
shell = Mesh()
g = lambda x, y, z=F: (x, y, z)
for x0, x1 in zip(np.linspace(WEST, EAST, 9), np.linspace(WEST, EAST, 9)[1:]):
    for y0, y1 in zip(np.linspace(SOUTH, NORTH, 9), np.linspace(SOUTH, NORTH, 9)[1:]):
        # worn light where people walk around the carousel
        k = [1.0 + 0.22 * max(0, 1 - abs(math.hypot(x - CX, y - CY) - 4.6) / 1.6) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        shell.face([g(x0, y0), g(x1, y0), g(x1, y1), g(x0, y1)], UP, PLANK,
                   [(x * 0.42, y * 0.3) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))],
                   (int(150 * np.mean(k)), int(142 * np.mean(k)), int(134 * np.mean(k))))
shell.solid.add_faces(np.array([g(WEST, SOUTH), g(EAST, SOUTH), g(EAST, NORTH), g(WEST, NORTH)]), [(0, 1, 2), (0, 2, 3)], 4)
TINT = (205, 190, 172)


def boards(axis, at, facing, span, low, high, shade=1.0):
    """A piece of wall of upright boards, from `low` to `high` metres of the building."""
    s0, s1 = span
    c = np.full((4, 3), float(at))
    c[:, 1 - axis] = [s0, s1, s1, s0]
    c[:, 2] = [low, low, high, high]
    n = np.zeros(3)
    n[axis] = facing
    shell.face(c, n, WOOD, np.stack([c @ np.cross(UP, n) * 0.34, (1.6 - c[:, 2]) / 3.2 * 0.93], 1), TINT, shade=shade)


# the gable walls at the north and south, up to the roof
for y, facing in ((NORTH, -1), (SOUTH, 1)):
    cuts = sorted({q[0] for q in ROOF} | {DOOR_X - DOOR_HALF, DOOR_X + DOOR_HALF} | set(np.arange(WEST, EAST, 2.4)))
    for x0, x1 in zip(cuts, cuts[1:]):
        low = DOOR_TOP if y == NORTH and abs((x0 + x1) / 2 - DOOR_X) < DOOR_HALF else F
        c = [(x0, y, low), (x1, y, low), (x1, y, roof(x1)), (x0, y, roof(x0))]
        shell.face(c, (0, facing, 0), WOOD, [(-facing * x * 0.34, (1.6 - z) / 3.2 * 0.93) for x, _, z in c], TINT)
# the long walls
boards(0, WEST, 1, (SOUTH, NORTH), F, roof(WEST))
for span, low, high in (((SOUTH, WIN_Y0), F, roof(EAST)), ((WIN_Y0, WIN_Y1), F, WIN_Z0), ((WIN_Y0, WIN_Y1), WIN_Z1, roof(EAST)),
                        ((WIN_Y1, SIDE_Y - SIDE_HALF), F, roof(EAST)), ((SIDE_Y - SIDE_HALF, SIDE_Y + SIDE_HALF), SIDE_TOP, roof(EAST)),
                        ((SIDE_Y + SIDE_HALF, NORTH), F, roof(EAST))):
    boards(0, EAST, -1, span, low, high)
# collision of the walls, behind their faces
for low, high in (((WEST - 0.12, SOUTH, F), (WEST, NORTH, roof(WEST))), ((WEST, SOUTH - 0.12, F), (EAST, SOUTH, -1.55)),
                  ((WEST, NORTH, F), (DOOR_X - DOOR_HALF, NORTH + 0.12, -1.55)), ((DOOR_X + DOOR_HALF, NORTH, F), (EAST, NORTH + 0.12, -1.55)),
                  ((DOOR_X - DOOR_HALF, NORTH, DOOR_TOP), (DOOR_X + DOOR_HALF, NORTH + 0.12, -1.55)),
                  ((EAST, SOUTH, F), (EAST + 0.12, SIDE_Y - SIDE_HALF, -1.6)), ((EAST, SIDE_Y + SIDE_HALF, F), (EAST + 0.12, NORTH, -1.6)),
                  ((EAST, SIDE_Y - SIDE_HALF, SIDE_TOP), (EAST + 0.12, SIDE_Y + SIDE_HALF, -1.6))):
    shell.collide(low, high)
# the roof, and the beams below it
for (x0, z0), (x1, z1) in zip(ROOF, ROOF[1:]):
    for y0, y1 in zip(np.linspace(SOUTH, NORTH, 5), np.linspace(SOUTH, NORTH, 5)[1:]):
        c = [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)]
        shell.face(c, np.cross((x1 - x0, 0, z1 - z0), (0, 1, 0)) * -1, WOOD, [(q[1] * 0.34, q[0] * 0.3) for q in c], (150, 134, 118))
for x, z in ((WEST + 0.09, roof(WEST) - 0.1), (10.7, roof(10.7) - 0.14), (15.1, roof(15.1) - 0.02), (EAST - 0.09, roof(EAST) - 0.09)):
    shell.box((x - 0.09, SOUTH, z - 0.12), (x + 0.09, NORTH, z + 0.02), DARK, faces='xXz')
for y in (SOUTH + 0.08, NORTH - 0.08):  # tie beams at the two ends only, so that the roof of the carousel is in full view
    shell.box((WEST, y - 0.08, -1.75), (EAST, y + 0.08, -1.55), DARK, faces='yYzZ')
    for x in (WEST + 0.08, EAST - 0.08):
        shell.box((x - 0.08, y - 0.08, F), (x + 0.08, y + 0.08, -1.75), WOOD, (170, 140, 112), solid=True, faces='xXyY')
# the frame of the big door, from our wall to the painted boards, and its sill
for s in (-1, 1):
    a, b = sorted((DOOR_X + s * DOOR_HALF, DOOR_X + s * (DOOR_HALF + 0.12)))
    shell.box((a, NORTH - 0.03, F), (b, 8.76, DOOR_TOP + 0.12), DARK, solid=True, faces='xXyY')
shell.box((DOOR_X - DOOR_HALF, NORTH - 0.03, DOOR_TOP), (DOOR_X + DOOR_HALF, 8.76, DOOR_TOP + 0.12), DARK, solid=True, faces='yYz')
for x0, x1, y0, y1, axis in ((DOOR_X - DOOR_HALF, DOOR_X + DOOR_HALF, NORTH, 8.95, 1), (EAST, 20.72, SIDE_Y - SIDE_HALF, SIDE_Y + SIDE_HALF, 0)):
    shell.flat([g(x0, y0), g(x1, y0), g(x1, y1), g(x0, y1)], UP, DARK)
    shell.solid.add_faces(np.array([g(x0, y0), g(x1, y0), g(x1, y1), g(x0, y1)]), [(0, 1, 2), (0, 2, 3)], 4)
    front = [g(x0, y1), g(x1, y1), g(x1, y1, -4.6), g(x0, y1, -4.6)] if axis else [g(x1, y0), g(x1, y1), g(x1, y1, -4.6), g(x1, y0, -4.6)]
    shell.flat(front, (0, 1, 0) if axis else (1, 0, 0), DARK)
# the side door: its lining, and a frame of dark wood outside
for y0, y1 in ((SIDE_Y - SIDE_HALF - 0.09, SIDE_Y - SIDE_HALF), (SIDE_Y + SIDE_HALF, SIDE_Y + SIDE_HALF + 0.09)):
    shell.box((EAST - 0.025, y0, F), (20.73, y1, SIDE_TOP + 0.09), DARK, solid=True, faces='xXyY')
shell.box((EAST - 0.025, SIDE_Y - SIDE_HALF, SIDE_TOP), (20.73, SIDE_Y + SIDE_HALF, SIDE_TOP + 0.09), DARK, solid=True, faces='xXz')
# the eight windows: a sill, a head, posts between them and a bar in each
span = WIN_Y1 - WIN_Y0
shell.box((EAST - 0.07, WIN_Y0 - 0.06, WIN_Z0 - 0.05), (20.52, WIN_Y1 + 0.06, WIN_Z0 + 0.03), DARK, faces='xyYzZ')
shell.box((EAST - 0.025, WIN_Y0 - 0.06, WIN_Z1 - 0.02), (20.52, WIN_Y1 + 0.06, WIN_Z1 + 0.07), DARK, faces='xyYzZ')
for i in range(9):
    y = WIN_Y0 + span * i / 8
    shell.box((EAST - 0.02, y - 0.06, WIN_Z0), (20.5, y + 0.06, WIN_Z1), DARK, faces='xXyY', solid=i in (0, 8))
for z in ((WIN_Z0 + WIN_Z1) / 2,):
    shell.box((20.455, WIN_Y0, z - 0.018), (20.49, WIN_Y1, z + 0.018), DARK, faces='xXzZ')
shell.collide((20.44, WIN_Y0, WIN_Z0), (20.5, WIN_Y1, WIN_Z1))
shell.make('ar_cb_shell')
glass = dff.material('', (150, 175, 175, 50))
pane = np.array([(20.47, WIN_Y0, WIN_Z0), (20.47, WIN_Y1, WIN_Z0), (20.47, WIN_Y1, WIN_Z1), (20.47, WIN_Y0, WIN_Z1)])
p.make([dff.Part(pane, [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], np.zeros(4, int), [glass], np.zeros((4, 2)),
                 np.tile((-1.0, 0, 0), (4, 1)), np.full((4, 4), 160, np.uint8), np.full((4, 4), 90, np.uint8))], (0, 0, 0), name='ar_cb_glass')

# ================= the fence around the carousel, with its shut gate
fence = Mesh()
POSTS = 20
GATE = 5  # the piece of the fence that faces the big door
corner = lambda i, r=FENCE, z=F: np.array((CX + r * math.cos(2 * math.pi * i / POSTS), CY + r * math.sin(2 * math.pi * i / POSTS), z))
for i in range(POSTS):
    a, b = corner(i), corner(i + 1)
    fence.rod(a, a + UP * 0.98, 0.04, 'red', 6)
    fence.rod(a + UP * 0.98, a + UP * 1.05, 0.055, 'gold', 6, radius_b=0.01)
    if i == GATE:
        # the gate: its own colour, a little inside the line, with a chain and a lock
        c, d = a * 0.94 + b * 0.06 + UP * 0.1, a * 0.06 + b * 0.94 + UP * 0.1
        for z in (0.0, 0.76):
            fence.rod(c + UP * z, d + UP * z, 0.028, 'blue', 4)
        for k in range(6):
            q = c + (d - c) * k / 5
            fence.rod(q, q + UP * 0.76, 0.018, 'blue', 4)
        fence.rod(d + UP * 0.6, b + UP * 0.72, 0.012, 'iron', 3)
        fence.rod(d + UP * 0.56, d + UP * 0.64, 0.035, 'gold', 6, ends='ab')
    else:
        for z in (0.42, 0.86):
            fence.rod(a + UP * z, b + UP * z, 0.028, 'cream', 4)
        for k in (1, 2, 3):
            q = a + (b - a) * k / 4
            fence.rod(q + UP * 0.12, q + UP * 0.86, 0.015, 'cream', 3)
    # The collision is higher than the fence, so that nobody climbs onto the turning deck.
    wall = np.array([a, b, b + UP * 2.3, a + UP * 2.3])
    fence.solid.add_faces(wall, [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], 52)  # SCAFFOLD_POLE: bullets and the camera pass, nobody can climb
a, b = corner(GATE), corner(GATE + 1)
mid = (a + b) / 2
out = (mid - (CX, CY, mid[2])) / np.linalg.norm(mid - (CX, CY, mid[2]))
GATE_AT = mid + out * 0.06 + UP * 0.6
fence.card(GATE_AT, out, 0.94, 0.235, 'gate', sheet='ar_cpapers')
fence.card(GATE_AT - out * 0.012, -out, 0.94, 0.235, 'gate', sheet='ar_cpapers')
fence.make('ar_cb_fence')

# ================= the organ front at the west wall, facing the carousel
organ = Mesh()
OY = 0.3
X0, X1 = WEST + 0.02, WEST + 0.62
organ.box((X0, OY - 1.55, F), (X1, OY + 1.55, F + 0.85), 'blue', solid=True, faces='yYXZ')
for i in range(3):
    organ.card((X1 + 0.012, OY + (i - 1) * 1.0, F + 0.43), (1, 0, 0), 0.92, 0.5, 'ornament')
organ.box((X0, OY - 1.6, F + 0.85), (X1 + 0.06, OY + 1.6, F + 0.93), 'gold', faces='yYXzZ')
organ.box((X0, OY - 1.55, F + 0.93), (X0 + 0.06, OY + 1.55, F + 2.45), 'red', faces='X')
for k, (y, count, top) in enumerate(((-1.05, 6, 1.75), (0.0, 9, 2.15), (1.05, 6, 1.75))):
    for i in range(count):
        q = OY + y + (i - (count - 1) / 2) * 0.095
        high = F + top - 0.09 * abs(i - (count - 1) / 2)
        organ.rod((X0 + 0.2, q, F + 0.95), (X0 + 0.2, q, high), 0.037, 'pipe' if k == 1 else 'gold', 5, ends='b')
        organ.box((X0 + 0.232, q - 0.022, F + 1.12), (X0 + 0.242, q + 0.022, F + 1.17), 'eye', faces='X')
for y in (-1.55, -0.55, 0.55, 1.55):
    organ.rod((X1 - 0.08, OY + y, F + 0.93), (X1 - 0.08, OY + y, F + 2.45), 0.05, 'gold', 8)
    organ.rod((X1 - 0.08, OY + y, F + 2.45), (X1 - 0.08, OY + y, F + 2.62), 0.09, 'gold', 8, radius_b=0.001, ends='a')
organ.box((X0, OY - 1.6, F + 2.3), (X1, OY + 1.6, F + 2.45), 'gold', faces='XzZyY')
organ.box((X0, OY - 1.4, F + 2.45), (X1 - 0.12, OY + 1.4, F + 2.95), 'blue', faces='XZyY')
organ.card((X1 - 0.105, OY, F + 2.7), (1, 0, 0), 2.4, 0.45, 'name', sheet='ar_cpapers')
for i in range(15):
    q = OY - 1.45 + i * 0.207
    organ.rod((X1 - 0.02, q, F + 2.375), (X1 + 0.03, q, F + 2.375), 0.03, 'lamp' if i % 3 else 'lamp_red', 6, ends='b', glow=True)


def figure(y, coat, hat, arm):
    """A carved figure of 40 cm on the ledge: a bandsman with a drum, a bell, or a baton."""
    x, z = X1 - 0.05, F + 0.93
    for s in (-1, 1):
        organ.rod((x, y + s * 0.035, z), (x, y + s * 0.035, z + 0.14), 0.025, 'cream', 5)
    organ.rod((x, y, z + 0.14), (x, y, z + 0.33), 0.07, coat, 7, radius_b=0.055, ends='b')
    organ.rod((x, y, z + 0.33), (x, y, z + 0.43), 0.045, 'skin', 7, ends='b')
    organ.card((x + 0.047, y, z + 0.378), (1, 0, 0), 0.07, 0.082, 'face')
    organ.rod((x, y, z + 0.42), (x, y, z + 0.5), 0.05, hat, 7, ends='b')
    for s in (-1, 1):
        hand = (x + 0.11, y + s * 0.09, z + (0.36 if arm == 'baton' and s > 0 else 0.22))
        organ.rod((x, y + s * 0.065, z + 0.3), hand, 0.018, coat, 4)
        organ.box((hand[0] - 0.008, hand[1] - 0.022, hand[2] - 0.022), (hand[0] + 0.036, hand[1] + 0.022, hand[2] + 0.022), 'skin')
        if arm == 'bell' and s > 0:
            organ.rod(hand, (hand[0], hand[1], hand[2] - 0.08), 0.01, 'gold', 6, radius_b=0.05)
        if arm == 'baton' and s > 0:
            organ.rod(hand, (hand[0] + 0.08, hand[1] + 0.04, hand[2] + 0.1), 0.006, 'cream', 3)
    if arm == 'drum':
        organ.rod((x + 0.14, y - 0.07, z + 0.19), (x + 0.14, y + 0.07, z + 0.19), 0.065, 'red', 9, ends='ab')


figure(OY - 0.53, 'red', 'blue', 'drum')
figure(OY, 'blue', 'red', 'baton')
figure(OY + 0.53, 'green', 'gold', 'bell')
organ.collide((X0, OY - 1.6, F + 0.85), (X1 + 0.06, OY + 1.6, F + 2.45))
# SOUTH-west corner: the showman's trunk, the rolled tent and a stack of spare poles
organ.box((WEST + 0.15, -4.4, F), (WEST + 0.85, -3.0, F + 0.6), 'green', solid=True, faces='xXyYZ')
for y in (-4.2, -3.2):
    organ.box((WEST + 0.14, y - 0.035, F), (WEST + 0.865, y + 0.035, F + 0.615), 'iron', faces='XyYZ')
organ.card((WEST + 0.857, -3.7, F + 0.33), (1, 0, 0), 0.85, 0.16, 'name', sheet='ar_cpapers')
for k, (dx, z) in enumerate(((0.2, 0.17), (0.54, 0.17), (0.37, 0.47))):
    organ.rod((WEST + dx, -6.1, F + z), (WEST + dx, -4.6, F + z), 0.17, 'canvas' if k != 1 else 'red', 9, ends='b', shade=1.0 - 0.1 * k)
    for y in (-5.7, -5.0):
        organ.rod((WEST + dx, y, F + z), (WEST + dx, y + 0.05, F + z), 0.176, 'brown', 9)
organ.collide((WEST, -6.15, F), (WEST + 0.75, -4.55, F + 0.64))
for k in range(5):
    organ.rod((WEST + 0.1 + 0.07 * k, -2.55 + 0.07 * (k % 2), F), (WEST + 0.03, -2.6 + 0.1 * k, F + 2.3), 0.022, 'gold', 6, ends='b')
organ.collide((WEST, -2.7, F), (WEST + 0.45, -2.0, F + 1.0))
organ.make('ar_cb_organ')

# ================= the paint shop along the south wall
shop = Mesh()
S = SOUTH
# the bench
shop.box((9.0, S, F + 0.84), (11.6, S + 0.68, F + 0.9), DARK, (255, 236, 205), faces='xXYZz', rate=0.9)
for x in (9.08, 11.46):
    for y in (S + 0.06, S + 0.56):
        shop.box((x, y, F), (x + 0.07, y + 0.07, F + 0.84), DARK, faces='xXyY')
shop.box((9.1, S + 0.05, F + 0.25), (11.5, S + 0.6, F + 0.29), DARK, faces='YZ')
shop.collide((9.0, S, F), (11.6, S + 0.68, F + 0.9))
TOP = F + 0.9
for i, (x, y, tile) in enumerate(((9.25, 0.18, 'red'), (9.43, 0.2, 'blue'), (9.6, 0.16, 'cream'), (9.34, 0.38, 'gold'), (9.53, 0.4, 'green'),
                                  (9.75, 0.22, 'eye'), (9.9, 0.18, 'pink'))):
    shop.rod((x, S + y, TOP), (x, S + y, TOP + 0.13), 0.065, 'silver', 8)
    shop.rod((x, S + y, TOP + 0.13), (x, S + y, TOP + 0.133), 0.065, tile, 8, ends='b')
    shop.box((x - 0.012, S + y + 0.062, TOP + 0.05), (x + 0.012, S + y + 0.069, TOP + 0.129), tile, faces='Y')
shop.rod((10.2, S + 0.25, TOP), (10.2, S + 0.25, TOP + 0.16), 0.055, 'silver', 8, ends='b')
for k, (dx, dy) in enumerate(((-0.06, 0.02), (0.02, 0.07), (0.07, -0.02), (-0.02, -0.05))):
    shop.rod((10.2, S + 0.25, TOP + 0.02), (10.2 + dx, S + 0.25 + dy, TOP + 0.3), 0.008, 'wood', 4)
    shop.rod((10.2 + dx, S + 0.25 + dy, TOP + 0.3), (10.2 + dx * 1.2, S + 0.25 + dy * 1.2, TOP + 0.36), 0.016, ('red', 'blue', 'gold', 'eye')[k], 4)
shop.box((10.45, S + 0.2, TOP), (10.8, S + 0.45, TOP + 0.02), 'canvas', turn=18, faces='xXyYZ')
# the list, lying on the bench with a brush across it
shop.card((11.15, S + 0.38, TOP + 0.004), UP, 0.24, 0.32, 'list', up=(0.12, -0.99, 0), sheet='ar_cpapers')
shop.rod((11.3, S + 0.2, TOP + 0.012), (11.38, S + 0.5, TOP + 0.012), 0.009, 'wood', 4)
# shelves with pots above the bench
for z in (1.45, 1.85):
    shop.box((9.0, S, F + z), (11.6, S + 0.24, F + z + 0.035), DARK, faces='xXYzZ', solid=True)
    for i in range(9):
        x = 9.15 + i * 0.28 + 0.03 * (i % 2)
        if (i + int(z * 10)) % 3 == 2:
            continue
        shop.rod((x, S + 0.12, F + z + 0.035), (x, S + 0.12, F + z + 0.19), 0.06, ('silver', 'cream', 'silver', 'iron')[i % 4], 6, ends='b')
        shop.box((x - 0.04, S + 0.172, F + z + 0.07), (x + 0.04, S + 0.182, F + z + 0.15), ('red', 'blue', 'green', 'gold')[(i + 1) % 4], faces='Y')
# the half finished horse on its two trestles
HX, HY = 13.1, S + 0.62
horse(shop, frame_at((HX, HY, F + 1.14), 0), 'chestnut', 'primer', 'mane_red', half='primer')
shop.rod((HX + 0.12, HY, F + 0.9), (HX + 0.12, HY, F + 1.0), 0.03, 'iron', 6)
for x in (HX - 0.42, HX + 0.4):
    shop.box((x - 0.05, HY - 0.28, F + 0.5), (x + 0.05, HY + 0.28, F + 0.58), DARK)
    for s in (-1, 1):
        shop.rod((x, HY + s * 0.2, F + 0.52), (x, HY + s * 0.3, F), 0.03, 'wood', 4)
shop.box((HX - 0.45, HY - 0.05, F + 0.58), (HX + 0.45, HY + 0.05, F + 0.66), 'wood')
shop.rod((HX + 0.12, HY, F + 0.62), (HX + 0.12, HY, F + 0.9), 0.025, 'iron', 6)
shop.collide((HX - 0.72, HY - 0.32, F), (HX + 0.78, HY + 0.32, F + 1.45))
# a stool with a pot, beside it
shop.rod((14.25, HY + 0.1, F + 0.42), (14.25, HY + 0.1, F + 0.46), 0.17, 'wood', 10, ends='b')
for k in range(3):
    a = 2 * math.pi * k / 3
    shop.rod((14.25, HY + 0.1, F + 0.42), (14.25 + 0.16 * math.cos(a), HY + 0.1 + 0.16 * math.sin(a), F), 0.022, 'wood', 4)
shop.rod((14.22, HY + 0.08, F + 0.46), (14.22, HY + 0.08, F + 0.58), 0.06, 'silver', 9)
shop.rod((14.22, HY + 0.08, F + 0.58), (14.22, HY + 0.08, F + 0.583), 0.06, 'mane_red', 9, ends='b')
shop.collide((14.05, HY - 0.1, F), (14.45, HY + 0.3, F + 0.6))
# a row of horse heads on a shelf, waiting for paint
SHELF = F + 1.02
shop.box((14.6, S, SHELF - 0.05), (17.4, S + 0.44, SHELF), DARK, faces='xXYzZ')
for x in (14.75, 16.0, 17.25):
    shop.rod((x, S + 0.02, SHELF - 0.4), (x, S + 0.34, SHELF - 0.05), 0.025, 'brown', 4)
for i, (coat, mane) in enumerate((('primer', 'primer'), ('white', 'mane_dark'), ('wood', 'brown'), ('bay', 'mane_dark'), ('primer', 'mane_light'))):
    # the head looks into the room, and the neck stands on a turned wooden stand
    at = frame_at((14.65 + i * 0.57, S - 0.08, SHELF + 0.1), 38, 0.9)
    horse_neck(shop, at, coat if coat in SHEET else 'wood', mane, caps='a')
    base = at((0.27, 0, 0.04))
    shop.rod((base[0], base[1], SHELF), (base[0], base[1], base[2]), 0.075, 'brown', 6)
shop.collide((14.6, S, SHELF - 0.05), (17.4, S + 0.44, F + 1.75))
shop.make('ar_cb_paint')

# ================= the ticket box, the pony's corner and the corner where the showman sits
goods = Mesh()
# the ticket box, with its window to the west, where people come in
TX0, TX1, TY0, TY1 = 13.75, 14.85, 6.25, 7.35
goods.box((TX0, TY0, F), (TX1, TY1, F + 1.05), 'red', faces='xXyY')
for x, y, n in ((TX0 - 0.012, 6.8, (-1, 0, 0)), (14.3, TY0 - 0.012, (0, -1, 0)), (14.3, TY1 + 0.012, (0, 1, 0))):
    goods.card((x, y, F + 0.55), n, 0.95, 0.55, 'ornament')
goods.card((TX1 + 0.012, 6.8, F + 0.96), (1, 0, 0), 0.66, 1.92, 'door')
goods.box((TX0 - 0.14, TY0, F + 1.05), (TX0 + 0.12, TY1, F + 1.1), 'gold', faces='xyYzZ')
for x in (TX0 + 0.04, TX1 - 0.04):
    for y in (TY0 + 0.04, TY1 - 0.04):
        goods.rod((x, y, F + 1.05), (x, y, F + 2.05), 0.04, 'gold', 6)
goods.box((TX1 - 0.03, TY0, F + 1.05), (TX1, TY1, F + 2.05), 'cream', faces='xX')
for y in (TY0, TY1 - 0.03):
    goods.box((TX0 + 0.08, y, F + 1.05), (TX1, y + 0.03, F + 2.05), 'cream', faces='xXyY')
goods.box((TX0 - 0.03, TY0 - 0.03, F + 2.05), (TX1 + 0.03, TY1 + 0.03, F + 2.12), 'gold', faces='xXyYz')
goods.card((TX0 - 0.11, 6.8, F + 2.31), (-1, 0, 0), 0.78, 0.39, 'tickets', sheet='ar_cpapers')
apex = np.array(((TX0 + TX1) / 2, (TY0 + TY1) / 2, F + 2.95))
ring = [np.array(q) for q in ((TX0 - 0.08, TY0 - 0.08, F + 2.12), (TX1 + 0.08, TY0 - 0.08, F + 2.12), (TX1 + 0.08, TY1 + 0.08, F + 2.12),
                              (TX0 - 0.08, TY1 + 0.08, F + 2.12))]
for a, b in zip(ring, ring[1:] + ring[:1]):
    for k in range(4):
        c, d = a + (b - a) * k / 4, a + (b - a) * (k + 1) / 4
        out = (c + d) / 2 - apex
        goods.tile([c, d, apex], (out[0], out[1], 0.5), 'red' if k % 2 else 'cream', ((0, 1), (1, 1), (0.5, 0)))
goods.flat([(TX0, TY0, F + 1.05), (TX1, TY0, F + 1.05), (TX1, TY1, F + 1.05), (TX0, TY1, F + 1.05)], UP, DARK)
goods.flat([tuple(q) for q in ring], -UP, DARK)
goods.rod(apex - UP * 0.04, apex + UP * 0.12, 0.05, 'gold', 8, radius_b=0.01)
# the roll of tickets and the tin for the money
goods.rod((TX0 - 0.03, 6.55, F + 1.145), (TX0 + 0.05, 6.55, F + 1.145), 0.045, 'pink', 10, ends='ab')
goods.box((TX0 - 0.06, 6.9, F + 1.1), (TX0 + 0.1, 7.15, F + 1.19), 'iron')
goods.collide((TX0 - 0.14, TY0, F), (TX1, TY1, F + 2.1))

# the pony's corner: a low wall of boards, its straw, the bales that nobody needs now
PX, PY = 8.55, 5.45
for i in range(8):
    y = PY + 0.02 + i * (NORTH - PY) / 8
    if 3 <= i <= 6:
        continue  # the way in stands open
    goods.box((PX - 0.03, y, F), (PX + 0.03, y + (NORTH - PY) / 8 - 0.03, F + 1.05 - 0.02 * (i % 2)), WOOD, TINT)
goods.collide((PX - 0.05, PY, F), (PX + 0.05, PY + 3 * (NORTH - PY) / 8, F + 1.05))
goods.collide((PX - 0.05, PY + 7 * (NORTH - PY) / 8, F), (PX + 0.05, NORTH, F + 1.05))
for i in range(12):
    x = WEST + 0.02 + i * (PX - WEST) / 12
    goods.box((x, PY - 0.03, F), (x + (PX - WEST) / 12 - 0.03, PY + 0.03, F + 1.05 - 0.02 * (i % 2)), WOOD, TINT)
goods.collide((WEST, PY - 0.05, F), (PX, PY + 0.05, F + 1.05))
for x, y in ((PX, PY), (PX, PY + 3 * (NORTH - PY) / 8), (PX, PY + 7 * (NORTH - PY) / 8)):
    goods.box((x - 0.06, y - 0.06, F), (x + 0.06, y + 0.06, F + 1.18), DARK)
goods.box((PX + 0.032, PY + 0.25, F + 0.72), (PX + 0.052, PY + 0.95, F + 0.9), DARK, faces='XyYzZ')
goods.card((PX + 0.056, PY + 0.6, F + 0.81), (1, 0, 0), 0.66, 0.165, 'buttons', sheet='ar_cpapers')
goods.flat([(WEST + 0.03, PY + 0.06, F + 0.012), (PX - 0.06, PY + 0.06, F + 0.012), (PX - 0.06, NORTH - 0.03, F + 0.012),
            (WEST + 0.03, NORTH - 0.03, F + 0.012)], UP, STRAW, 0.8, (210, 190, 130))


def bale(x, y, z, turn=0):
    goods.box((x - 0.5, y - 0.27, z), (x + 0.5, y + 0.27, z + 0.45), STRAW, (255, 232, 168), faces='xXyYZ', rate=1.1, turn=turn)
    for k in (-0.26, 0.26):
        goods.box((x + k - 0.008, y - 0.275, z), (x + k + 0.008, y + 0.275, z + 0.454), 'brown', faces='yYZ', turn=0) if not turn else None


for x, y, z in ((6.55, 8.2, 0), (7.6, 8.2, 0), (6.55, 8.2, 0.45), (6.55, 7.6, 0)):
    bale(x, y, F + z)
goods.collide((WEST, 7.35, F), (8.1, NORTH, F + 0.9))
goods.rod((7.9, 6.1, F), (7.9, 6.1, F + 0.3), 0.15, 'silver', 12, radius_b=0.19)
goods.rod((7.9, 6.1, F + 0.29), (7.9, 6.1, F + 0.295), 0.187, 'blue', 12, ends='b')  # full of water
# its halter and a bell, on a nail above the bales
goods.rod((WEST, 6.5, F + 1.75), (WEST + 0.1, 6.5, F + 1.76), 0.016, 'iron', 5, ends='b')


def loop(centre, ry, rz, thick, tile, sides=10, mesh=goods):
    q = [np.asarray(centre) + np.array((0, ry * math.cos(a), rz * math.sin(a))) for a in np.linspace(0, 2 * math.pi, sides + 1)]
    for a, b in zip(q, q[1:]):
        mesh.rod(a, b, thick, tile, 4)


loop((WEST + 0.06, 6.5, F + 1.52), 0.13, 0.23, 0.016, 'brown', 8)
loop((WEST + 0.06, 6.5, F + 1.36), 0.09, 0.07, 0.014, 'brown', 8)
goods.rod((WEST + 0.07, 6.5, F + 1.29), (WEST + 0.07, 6.5, F + 1.22), 0.02, 'gold', 8, radius_b=0.045, ends='b')

# posters of the towns, on the north wall east of the ticket box, and over the windows
def poster_at(i, x, y, z, normal, wide=0.62, tilt=0.0):
    n = np.asarray(normal, float)
    a = math.radians(tilt)
    top = np.array((0, 0, math.cos(a))) + np.cross(UP, n) * math.sin(a)
    goods.card(np.array((x, y, z)) + n * 0.012, n, wide, wide * 1.5, 'poster%d' % i, up=top, sheet='ar_cpapers')


for i, (x, z, tilt) in enumerate(((15.55, 1.65, 1.2), (16.35, 1.75, -1.5), (17.15, 1.62, 0.6), (17.95, 1.73, -0.8), (18.75, 1.65, 1.6))):
    poster_at(i, x, NORTH, F + z, (0, -1, 0), 0.66, tilt)
poster_at(5, 19.4, SOUTH, F + 1.8, (0, 1, 0), 0.66, -1.0)
for i, y, tilt in ((6, 4.55, 1.0), (7, 5.6, -1.4)):
    poster_at(i, EAST, y, F + 1.6, (-1, 0, 0), 0.66, tilt)

# the little cart that the pony pulled, with its shafts resting on the floor
KX, KY = 18.75, 4.55
goods.box((KX - 0.55, KY - 0.42, F + 0.46), (KX + 0.55, KY + 0.42, F + 0.52), PLANK, (240, 205, 160), faces='xXyYZ', rate=1.0)
for y in (KY - 0.42, KY + 0.39):
    goods.box((KX - 0.55, y, F + 0.52), (KX + 0.55, y + 0.03, F + 0.8), 'green', faces='xXyYZ')
goods.box((KX + 0.52, KY - 0.39, F + 0.52), (KX + 0.55, KY + 0.39, F + 0.8), 'green', faces='xXZ')
for side in (-0.5, 0.5):
    rim = [(KX + 0.05 + 0.38 * math.cos(a), KY + side, F + 0.39 + 0.38 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)]
    for a, b in zip(rim, rim[1:]):
        goods.rod(a, b, 0.028, 'red', 3)
    for a, b in zip(rim[:4], rim[4:8]):
        goods.rod(a, b, 0.016, 'gold', 3)
    goods.rod((KX - 0.55, KY + side * 0.66, F + 0.48), (KX - 1.45, KY + side * 0.56, F + 0.03), 0.026, 'wood', 4)
goods.rod((KX + 0.05, KY - 0.55, F + 0.39), (KX + 0.05, KY + 0.55, F + 0.39), 0.022, 'iron', 4)
goods.collide((KX - 0.6, KY - 0.55, F), (KX + 0.6, KY + 0.55, F + 0.66))
goods.collide((KX - 1.45, KY - 0.38, F), (KX - 0.6, KY + 0.38, F + 0.5))

# two benches under the windows, to watch from
for y in (-1.9, 1.9):
    goods.box((19.62, y - 0.9, F + 0.40), (20.1, y + 0.9, F + 0.45), WOOD, (255, 226, 190), rate=1.0)
    goods.box((20.12, y - 0.9, F + 0.55), (20.17, y + 0.9, F + 0.85), WOOD, (255, 226, 190), rate=1.0)
    for dy in (-0.78, 0.78):
        goods.box((19.66, y + dy - 0.03, F), (19.72, y + dy + 0.03, F + 0.40), DARK, faces='xXyY')
        goods.box((20.1, y + dy - 0.03, F), (20.16, y + dy + 0.03, F + 0.86), DARK, faces='xXyYZ')
    goods.collide((19.62, y - 0.9, F), (20.17, y + 0.9, F + 0.46))
# the showman's corner: a stove with its pipe, a small table with the radio, a rug
ST = (19.6, -5.45)
goods.rod((*ST, F + 0.12), (*ST, F + 0.75), 0.27, 'iron', 12, ends='b')
goods.rod((*ST, F + 0.75), (*ST, F + 0.8), 0.31, 'iron', 12, ends='b')
goods.rod((*ST, F + 0.8), (ST[0], ST[1], roof(ST[0]) - 0.02), 0.075, 'iron', 8)
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    goods.rod((ST[0] + 0.2 * math.cos(a), ST[1] + 0.2 * math.sin(a), F), (ST[0] + 0.18 * math.cos(a), ST[1] + 0.18 * math.sin(a), F + 0.13), 0.035, 'iron', 4)
goods.box((19.31, -5.52, F + 0.3), (19.34, -5.38, F + 0.45), 'lamp_red', faces='x', glow=True)
goods.rod((19.52, -5.5, F + 0.8), (19.52, -5.5, F + 0.95), 0.085, 'silver', 10, radius_b=0.06, ends='b')  # the kettle
goods.rod((19.45, -5.5, F + 0.86), (19.35, -5.5, F + 0.95), 0.015, 'silver', 4)
goods.collide((19.28, -5.77, F), (19.92, -5.13, F + 0.95))
# the table between the two seats
TAB = (17.75, -3.9)
ROCKER, CHAIR = (TAB[0] + 0.12, TAB[1] - 0.84), (TAB[0] + 0.84, TAB[1] + 0.12)
goods.rod((*TAB, F + 0.66), (*TAB, F + 0.70), 0.32, 'wood', 14, ends='ab')
goods.rod((*TAB, F), (*TAB, F + 0.66), 0.045, 'brown', 8)
goods.rod((*TAB, F), (*TAB, F + 0.04), 0.22, 'brown', 10, ends='b')
goods.collide((TAB[0] - 0.26, TAB[1] - 0.26, F), (TAB[0] + 0.26, TAB[1] + 0.26, F + 0.7))


def radio(x, y, z, turn):
    """A small wooden table radio. turn: the direction its front faces, in degrees."""
    at = frame_at((x, y, z), turn)
    out = at((1, 0, 0)) - at((0, 0, 0))
    goods.box((x - 0.065, y - 0.17, z), (x + 0.065, y + 0.17, z + 0.2), 'brown', turn=turn, faces='xXyYZ')
    for name, side, high, wide, tall in (('canvas', -0.055, 0.105, 0.17, 0.14), ('cream', 0.095, 0.135, 0.1, 0.05)):
        goods.card(at((0.067, side, high)), out, wide, tall, name)
    for side in (0.065, 0.125):
        goods.rod(at((0.065, side, 0.06)), at((0.085, side, 0.06)), 0.017, 'gold', 7, ends='b')


radio(TAB[0] - 0.11, TAB[1] + 0.11, F + 0.70, 318)
for dx, dy, tile in ((0.03, -0.2, 'cream'), (0.2, 0.03, 'blue')):
    x, y = TAB[0] + dx, TAB[1] + dy
    goods.rod((x, y, F + 0.70), (x, y, F + 0.79), 0.042, tile, 9)
    goods.rod((x, y, F + 0.775), (x, y, F + 0.776), 0.037, 'brown', 9, ends='b')
goods.flat([(16.7, -5.9, F + 0.008), (19.2, -5.9, F + 0.008), (19.2, -3.6, F + 0.008), (16.7, -3.6, F + 0.008)], UP, DARK, 0.5, (190, 90, 70))
# a lamp on a cord over the table, and a string of bulbs from beam to beam over the way in
goods.rod((TAB[0], TAB[1], F + 2.05), (TAB[0], TAB[1], roof(TAB[0]) - 0.02), 0.008, 'eye', 3)
goods.rod((TAB[0], TAB[1], F + 2.05), (TAB[0], TAB[1], F + 1.9), 0.04, 'green', 10, radius_b=0.19)
for a, b in zip(np.linspace(0, 2 * math.pi, 11), np.linspace(0, 2 * math.pi, 11)[1:]):  # the inside of the shade
    q = [(TAB[0] + r * math.cos(t), TAB[1] + r * math.sin(t), F + z) for r, t, z in ((0.19, a, 1.9), (0.19, b, 1.9), (0.04, b, 2.045), (0.04, a, 2.045))]
    goods.tile(q, (-math.cos((a + b) / 2), -math.sin((a + b) / 2), -1), 'cream', ((0, 1), (1, 1), (1, 0), (0, 0)), glow=True)
goods.rod((TAB[0], TAB[1], F + 1.93), (TAB[0], TAB[1], F + 1.86), 0.045, 'lamp', 8, ends='b', glow=True)


def string(mesh, a, b, sag, count):
    a, b = np.asarray(a, float), np.asarray(b, float)
    at = lambda t: a + (b - a) * t - UP * sag * 4 * t * (1 - t)
    for i in range(6):
        mesh.rod(at(i / 6), at((i + 1) / 6), 0.006, 'eye', 3)
    for i in range(count):
        q = at((i + 0.5) / count)
        tile = ('lamp', 'lamp_red', 'lamp', 'lamp_green')[i % 4]
        mesh.rod(q - UP * 0.01, q - UP * 0.035, 0.012, 'eye', 4)
        mesh.rod(q - UP * 0.035, q - UP * 0.095, 0.028, tile, 5, radius_b=0.008, ends='a', glow=True)


string(goods, (WEST + 0.1, NORTH - 0.1, -1.72), (EAST - 0.1, NORTH - 0.1, -1.72), 0.14, 15)
string(goods, (WEST + 0.08, SOUTH + 0.1, -1.72), (WEST + 0.08, NORTH - 0.1, -1.72), 0.16, 13)
for x, y in (ROCKER, CHAIR):
    goods.collide((x - 0.25, y - 0.25, F), (x + 0.25, y + 0.25, F + 0.95))
goods.make('ar_cb_goods')

# chairs of the game: the rocking chair of the showman and a chair for the neighbour. Both look at the carousel.


def chair(number, x, y, look, front):
    """front: the direction of the front of the model, in degrees."""
    t = p.add(number, (x, y, F))
    v = np.vstack([q.v for q in t.parts])
    t.position = p.world((x, y, F - v[:, 2].min()))[0]
    a = math.radians(look - front)
    t.rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ p.building.rows
    return t


def facing(x, y, tx=CX, ty=CY):
    return math.degrees(math.atan2(ty - y, tx - x))


chair(2096, *ROCKER, facing(*ROCKER, *TAB), -90)
chair(1721, *CHAIR, facing(*CHAIR, *TAB), 90)
# ================= the doors
LEFT_DOOR = p.door('barn', (DOOR_X - 1.2, 8.70, F), 0)
RIGHT_DOOR = p.door('barn', (DOOR_X + 1.2, 8.70, F), 180)
SIDE_DOOR = p.door('dark', (20.50, SIDE_Y + 0.475, F), -90)
p.opening((DOOR_X - DOOR_HALF, NORTH, F), (DOOR_X + DOOR_HALF, 8.74, DOOR_TOP))
p.opening((EAST, SIDE_Y - SIDE_HALF, F), (20.72, SIDE_Y + SIDE_HALF, SIDE_TOP), 0)
p.opening((EAST, WIN_Y0 - 0.08, WIN_Z0), (20.72, WIN_Y1 + 0.08, WIN_Z1), 0)

# ================= what turns and what is heard
moving.turn(p, carousel, 'z', 8, hours=(17, 23))
music.add(p, 'radio', (TAB[0] - 0.1, TAB[1] - 0.05, F + 0.8), 'K-DST', hours=(17, 23), volume=0.35, reach=14)

# ================= the zone of Open San Andreas
ANGLE = math.degrees(math.atan2(p.building.rows[0, 1], p.building.rows[0, 0]))


def turned_box(x0, y0, x1, y1):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    z = p.building.position[2]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, z + F - 0.3,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, z + 0.8)


p.ini = '''[Indoor.CarouselBarn]
Box=%s
Rotation=%.2f
NameText=Carousel Barn
Sky=4
Windows=1
''' % (turned_box(WEST, SOUTH, EAST, NORTH), ANGLE % 180)

# ================= the showman and the neighbour
h = life.Home(p)
for name, x, y in (('street', 10.7, 11.2), ('door', 10.7, 7.7), ('entry', 11.2, 5.4), ('gate', 12.4, 4.5), ('east', 16.6, 4.6),
                   ('windows', 18.4, 0.0), ('corner', 17.9, -2.5), ('rocker', 16.7, -4.25), ('chair', 18.15, -2.9), ('southeast', 16.0, -4.5),
                   ('bench', 11.0, -4.6), ('west', 8.2, -3.6), ('organ', 8.0, 0.3)):
    h.point(name, x, y, F)
h.link('street', 'door', 'entry', 'gate', 'east', 'windows', 'corner', 'chair')
h.link('corner', 'southeast', 'rocker')
h.link('entry', 'organ', 'west', 'bench')
look = lambda x, y, tx, ty: (math.cos(math.radians(facing(x, y, tx, ty))), math.sin(math.radians(facing(x, y, tx, ty))))
h.spot('rocker', 'rocker', ROCKER, look(*ROCKER, *TAB), 'sit', F, up=0.08)
h.spot('chair', 'chair', CHAIR, look(*CHAIR, *TAB), 'at_table', F, up=0.09)
h.spot('paint', 'bench', (10.4, -5.05), (0, -1), 'look', F)
h.spot('organ', 'organ', (7.35, 0.3), (-1, 0), 'stand', F)
h.spot('watch', 'gate', (12.3, 4.35), (0.1, -1), 'talk', F)
h.away(-3.0, 11.4, -4.45)
h.away(-7.0, 11.4, -4.45)
h.person(159, 'man', {8: 'paint', 13: 'organ', 14: 'paint', 17: 'watch', 19: 'rocker', 23: 'out'})
h.person(197, 'woman', {18: 'chair', 22: 'out'})
h.away_during()

# ================= what must work
p.street = p.world((10.7, 11.4, F + 0.2))[0]
spot = lambda x, y: p.world((x, y, F + 0.1))[0]
p.goals = {'inside the big door': spot(10.7, 7.4), 'outside the side door': spot(21.9, SIDE_Y), 'at the gate': spot(12.2, 4.4),
           'at the organ': spot(7.6, 0.3), 'at the paint bench': spot(10.3, -4.8), 'at the horse heads': spot(15.8, -5.0),
           'at the windows': spot(18.6, 0.0), 'at the stove': spot(18.9, -5.6), 'at the ticket box': spot(13.0, 6.8),
           'in the pony corner': spot(7.6, 6.8), 'behind the carousel': spot(8.2, -3.8)}
eye = lambda x, y: p.world((x, y, F + 1.65))[0]
EYES = [eye(*q) for q in ((10.7, 7.6), (19.3, 7.0), (13.0, 4.8), (7.4, 3.0), (7.6, -3.6), (10.5, -4.6), (15.5, -4.8), (18.6, -3.0),
                          (18.8, 0.5), (17.6, 5.0), (7.4, 6.6))]

# name: (eye, target, field of view) in the frame of the building
VIEWS = {
    'outside': ((17.0, 25.0, F + 2.6), (10.7, 9.0, F + 2.5), 60),
    'windows_outside': ((31.0, 6.0, F + 2.0), (20.5, -0.5, F + 1.4), 65),
    'side_door': ((24.5, 9.0, F + 1.7), (20.5, 7.0, F + 1.1), 60),
    'entry': ((10.6, 8.3, F + 1.8), (13.2, -0.5, F + 1.5), 90),
    'carousel': ((18.9, 5.6, F + 2.3), (12.6, -0.6, F + 1.6), 75),
    'gate': ((12.4, 6.4, F + 1.6), (12.6, 3.0, F + 1.1), 65),
    'lottie': ((8.3, -0.9, F + 1.55), (10.3, -0.2, F + 1.05), 60),
    'animals': ((16.6, 1.9, F + 1.6), (14.0, -1.4, F + 1.1), 70),
    'organ': ((9.0, 2.6, F + 1.8), (6.2, -0.1, F + 1.4), 75),
    'from_windows': ((19.8, -1.0, F + 1.6), (13.0, 0.0, F + 1.7), 85),
    'paint': ((12.2, -3.9, F + 1.9), (10.6, -6.2, F + 1.0), 75),
    'half_horse': ((14.6, -3.9, F + 1.7), (13.0, -5.7, F + 1.0), 65),
    'heads': ((16.4, -3.6, F + 1.7), (15.9, -6.2, F + 1.4), 70),
    'corner': ((15.6, -2.9, F + 2.1), (19.0, -5.2, F + 0.7), 75),
    'posters': ((16.8, 5.2, F + 1.7), (17.2, 8.5, F + 1.6), 75),
    'tickets': ((11.3, 6.0, F + 1.7), (14.3, 6.9, F + 1.3), 70),
    'pony': ((10.4, 6.0, F + 1.8), (6.6, 7.4, F + 0.6), 75),
    'southwest': ((9.0, -2.4, F + 1.9), (6.2, -5.0, F + 0.5), 75),
    'north': ((13.0, 3.9, F + 1.8), (11.0, 8.5, F + 1.4), 90),
    'roof': ((18.5, 6.5, F + 1.3), (10.0, -1.0, F + 4.6), 90),
    'cart': ((15.9, 2.7, F + 1.7), (18.8, 4.7, F + 0.5), 70),
    'pig': ((11.3, -4.9, F + 1.75), (11.25, -2.0, F + 0.95), 50),
    'pig_back': ((11.6, -2.9, F + 2.3), (11.05, -2.05, F + 0.95), 55),
    'figures': ((7.9, 0.3, F + 1.45), (6.5, 0.3, F + 1.2), 60),
    'ticket_back': ((17.0, 5.3, F + 1.6), (14.6, 6.8, F + 1.1), 60),
    'chairs': ((16.0, -2.3, F + 2.1), (18.3, -4.4, F + 0.5), 65),
}


def shot(name, size=(1600, 1000), swings=None):
    e, t, fov = VIEWS[name]
    return scene.picture(p.things(), p.world(e)[0], p.world(t)[0], size, fov, swings=swings, textures={'ar_csheet': 1024, 'ar_cpapers': 1024, None: 512})


def progress():
    names = ('entry', 'from_windows', 'lottie', 'gate', 'half_horse', 'windows_outside')
    out = Image.new('RGB', (1600, 1500))
    for i, n in enumerate(names):
        out.paste(shot(n, (800, 500)), (800 * (i % 2), 500 * (i // 2)))
    return out


def plan(size=(1600, 1500)):
    z = p.building.position[2]
    top = p.world((13.2, 1.2, F + 26))[0]
    return scene.picture(p.things(), top, p.world((13.2, 1.21, F))[0], size, 40, cut=z + F + 2.3, swings=p)


if __name__ == '__main__':
    folder = p.save()
    if 'views' in sys.argv:
        for name in sys.argv[sys.argv.index('views') + 1:] or list(VIEWS):
            shot(name).save(os.path.join(OUT, 'view_%s.png' % name))
    elif 'plan' in sys.argv:
        plan().save(os.path.join(OUT, 'plan.png'))
    elif 'progress' in sys.argv:
        progress().save(os.path.join(OUT, 'progress.png'))
    elif 'sheets' in sys.argv:
        sheet.save(os.path.join(OUT, 'tmp', 'sheet.png'))
        papers.save(os.path.join(OUT, 'tmp', 'papers.png'))
    else:
        from collections import Counter
        print('animals:', ANIMALS)
        print('triangles:', {t.name: sum(len(q.t) for q in t.parts) for t in p.new})
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        p.save()
    print(folder)
