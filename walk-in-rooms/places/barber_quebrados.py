"""The barber shop of El Quebrados: a long, narrow Mexican-American shop in a desert town, with thick warm plaster walls.

The barber part of the building is 5 m wide and 12.5 m deep, with its door and window at the street (north). The chairs stand
before a tin framed mirror on the west wall. The bench for people who wait is by the window, the family photos hang across from
the mirror, and the back of the shop is a corner of the family: a small home altar and a table where two old friends sit at
dominoes. The haircut is the one of the game, with the room number BARBER2 that the teleport led to (kit/barber.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import barber
import cut
import dff
import life
import music
import people
import pictures
import scene
import sets
from place import Place

p = Place('BarberQuebrados', 'des_nwtshop07', (-1450, 2592), 18900, shared=True)
building = p.building

# Frame of the building (not turned). +y is the street, -x is the wall with the mirror.
WEST, EAST, SOUTH, NORTH = 6.25, 10.89, -3.49, 8.18
FLOOR, HIGH = -3.05, 3.10
CEILING = FLOOR + HIGH
OUTER = 8.84                                  # the stone front
WINDOW = (7.44, 9.20)                         # x of the window, in the painted window of the front
SILL, HEAD = -2.25 - FLOOR, -0.60 - FLOOR     # from the floor
RECESS = 8.68                                 # where the painted window was
WAY, DOOR_HEAD = (9.322, 10.803), -0.620 - FLOOR
CHAIR = (8.25, 3.90, FLOOR)
SECOND_CHAIR = (8.25, 1.90, FLOOR)
INSIDE_DOOR = (10.06, 7.55, FLOOR)
MIRROR = (1.10, 5.20, 1.08, 2.12)             # y from, y to, height from, to
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)


# ---- textures
def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/' + name, size)


def aged(image, seed, grain=5):
    rng = np.random.default_rng(seed)
    stain = np.asarray(Image.fromarray(rng.integers(0, 255, (8, 8), np.uint8)).resize(image.size, Image.BICUBIC), float)
    a = np.asarray(image.convert('RGB'), float) + ((stain - 128) * 0.07)[..., None] + rng.normal(0, grain, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def centred(d, middle, width, y, text, face, ink):
    w = d.textlength(text, font=face)
    assert w <= 0.9 * width, 'does not fit: ' + text
    d.text((middle - w / 2, y), text, font=face, fill=ink)


def talavera():
    """Two hand painted tiles side by side, for the band on the walls and the top of the counter."""
    image = Image.new('RGB', (256, 128), (228, 218, 190))
    d = ImageDraw.Draw(image)
    blue, ochre, green = (34, 62, 128), (206, 138, 36), (52, 112, 84)
    for x in (0, 128):
        d.rectangle((x, 0, x + 127, 127), outline=(150, 138, 112), width=3)
        for cx, cy in ((x, 0), (x + 128, 0), (x, 128), (x + 128, 128)):
            d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), outline=blue, width=10)
            d.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), fill=ochre)
        m = x + 64
        for k in range(4):
            a = k * math.pi / 2
            u, v = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
            c = np.array((m, 64.0))
            d.polygon([tuple(c + u * 9), tuple(c + u * 25 + v * 13), tuple(c + u * 45), tuple(c + u * 25 - v * 13)], fill=blue)
            w = (u + v) / math.sqrt(2)
            d.line([tuple(c + w * 14), tuple(c + w * 34)], fill=green, width=8)
        d.ellipse((m - 11, 53, m + 11, 75), fill=ochre, outline=blue, width=3)
    return aged(image, 2, 4)


def serape():
    """The stripes of a woven blanket."""
    image = Image.new('RGB', (128, 128))
    d = ImageDraw.Draw(image)
    stripes = ((150, 40, 30), 22), ((222, 196, 140), 6), ((40, 96, 92), 14), ((206, 128, 36), 10), ((90, 30, 40), 18), ((228, 216, 180), 4), \
        ((150, 40, 30), 16), ((52, 60, 110), 10), ((206, 128, 36), 6), ((40, 96, 92), 22)
    y = 0
    for colour, wide in stripes:
        d.rectangle((0, y, 127, y + wide - 1), fill=colour)
        y += wide
    a = np.asarray(image, float) + np.tile(np.array((12, -12))[np.arange(128) % 2][None, :, None], (128, 1, 1))
    return aged(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 6)


def plaster():
    """Lime plaster that was put on by hand: soft, large differences and a fine grain."""
    rng = np.random.default_rng(8)
    a = np.full((256, 256), 228.0)
    for cells, strength in ((5, 16), (17, 9), (64, 6)):
        noise = rng.integers(0, 255, (cells, cells), np.uint8)
        a += (np.asarray(Image.fromarray(np.tile(noise, (3, 3))).resize((768, 768), Image.BICUBIC), float)[256:512, 256:512] - 128) / 128 * strength
    return Image.fromarray(np.clip(a + rng.normal(0, 3, a.shape), 0, 255).astype(np.uint8)).convert('RGB')


def painted_wood():
    """Boards under a coat of paint that has seen years: the grain shows through."""
    rng = np.random.default_rng(12)
    lines = np.asarray(Image.fromarray(rng.integers(0, 255, (64, 3), np.uint8)).resize((128, 128), Image.BICUBIC), float)
    a = 224 + (lines - 128) * 0.16 + rng.normal(0, 4, (128, 128))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGB')


def bare_wood():
    """Mesquite with oil on it: warm brown, with its grain."""
    from PIL import ImageOps
    return ImageOps.colorize(ImageOps.grayscale(painted_wood()), (20, 8, 2), (128, 78, 40))


def price_sign():
    """A board that a sign painter made, in both languages of the town."""
    board = Image.new('RGB', (512, 512), (232, 214, 170))
    d = ImageDraw.Draw(board)
    red, blue, ink = (150, 36, 26), (30, 58, 104), (52, 34, 22)
    d.rectangle((10, 10, 501, 501), outline=(40, 96, 92), width=16)
    d.rectangle((32, 32, 479, 479), outline=red, width=4)
    centred(d, 256, 512, 44, 'PELUQUERÍA', font('georgiab.ttf', 54), red)
    centred(d, 256, 512, 112, 'El Quebrados Barbers', font('georgiai.ttf', 34), blue)
    d.line((60, 166, 452, 166), fill=red, width=4)
    rows = (('Corte - Haircut', '$6'), ('Plano - Flat top', '$7'), ('Niños - Kids', '$4'), ('Barba - Beard', '$3'),
            ('Bigote - Mustache', '$2'), ('Navaja - Hot shave', '$5'))
    face = font('georgiab.ttf', 30)
    for i, (what, price) in enumerate(rows):
        y = 186 + 46 * i
        d.text((52, y), what, font=face, fill=ink)
        d.text((460 - d.textlength(price, font=face), y), price, font=face, fill=ink)
    return aged(board, 3)


def card(lines, size, paper, seed):
    """A small card or note. lines: (text, font file, size, colour, y)."""
    image = Image.new('RGB', size, paper)
    d = ImageDraw.Draw(image)
    d.rectangle((3, 3, size[0] - 4, size[1] - 4), outline=tuple(int(c * 0.7) for c in paper), width=3)
    for text, face, big, ink, y in lines:
        centred(d, size[0] / 2, size[0], y, text, font(face, big), ink)
    return aged(image, seed)


def year_calendar():
    """A feed store calendar: an old photo of the place over the month of May 1992."""
    image = Image.new('RGB', (256, 340), (240, 230, 205))
    d = ImageDraw.Draw(image)
    picture = cached('calendar_photo', lambda: place_photo((-1420, 2560, 62), (-1452, 2590, 57), 11))
    image.paste(picture.resize((232, 130)), (12, 12))
    centred(d, 128, 232, 150, 'MAYO 1992', font('timesbd', 34), (150, 40, 32))
    for k, day in enumerate('DLMMJVS'):
        centred(d, 30 + 33 * k, 30, 194, day, font('arialbd', 18), (60, 50, 40))
    for n in range(31):  # 1 May 1992 was a Friday
        week, column = divmod(n + 5, 7)
        centred(d, 30 + 33 * column, 30, 220 + 19 * week, str(n + 1), font('arial', 17), (150, 40, 32) if column == 0 else (50, 40, 32))
    return aged(image, 12).resize((256, 256))


def ped_portrait(model, seed, old, wide=False):
    """A studio portrait of a person of the game: head and shoulders before a mottled cloth."""
    name = next(q[1].strip().lower() for q in (l.split(',') for l in open(assets.GAME + 'data/peds.ide', errors='replace'))
                if len(q) > 3 and q[0].strip() == str(model))
    person = scene.Thing(name, name, np.zeros(3), np.eye(3), number=model)
    top = max(q.v[:, 2].max() for q in person.parts)
    size = (384, 480)
    eye = np.array((1.55, 0.35, top - 0.14))
    im = scene.picture([person], eye, (0, 0, top - 0.23), size, 19, culling=False)
    a = np.asarray(im, float)
    sky = (abs(a - (150, 185, 215)) <= 3).all(2)
    rng = np.random.default_rng(seed)
    cloth = np.asarray(Image.fromarray(rng.integers(0, 255, (7, 6), np.uint8)).resize(size, Image.BICUBIC), float)
    base = np.array(((96, 112, 130), (132, 104, 84), (92, 108, 92))[seed % 3], float)
    a = np.where(sky[..., None], base + ((cloth - 128) * 0.28)[..., None], np.clip(a * 1.12, 0, 255))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if old:
        from PIL import ImageOps
        im = ImageOps.colorize(ImageOps.grayscale(im), (44, 28, 16), (240, 222, 184))
    return im


def place_photo(eye, target, seed):
    return pictures.photo(eye, target, (384, 288), radius=200, fov=55, old=True)


def cached(name, make):
    path = os.path.join(OUT, 'tmp', name + '.png')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        make().save(path)
    return Image.open(path).convert('RGB')


# All photos of the wall are in one texture, so that they are drawn at once. name -> its box in the texture, in pixels.
PHOTOS, SHEET = {}, Image.new('RGB', (1024, 1024), (236, 228, 208))


def add_photo(name, image, box):
    x, y, w, h = box
    from PIL import ImageOps
    SHEET.paste(ImageOps.fit(image, (w - 16, h - 16), Image.LANCZOS), (x + 8, y + 8))
    PHOTOS[name] = box


def family():
    from PIL import ImageOps
    for i, (name, model, old) in enumerate((('grandfather', 43, True), ('grandmother', 39, True), ('father', 47, False),
                                            ('mother', 131, False), ('son', 46, False), ('aunt', 54, True))):
        add_photo(name, cached('photo_' + name, lambda: ped_portrait(model, i, old)), (i % 4 * 256, i // 4 * 320, 256, 320))
    for name, model, x in (('nephew', 30, 512), ('niece', 41, 768)):
        add_photo(name, cached('photo_' + name, lambda: ped_portrait(model, x, False)), (x, 320, 256, 256))
    town = building.world(np.array(((8.6, 8.0, -1.0))[0:3])[None])[0]
    add_photo('street', cached('photo_street', lambda: place_photo(town + (16, 30, 8), town + (-6, -4, 1), 1)), (0, 640, 512, 384))
    add_photo('mountain', cached('photo_land', lambda: place_photo((-1420, 2620, 75), (-1300, 2500, 80), 2)), (512, 640, 512, 384))


family()
p.texture('ar_bqphotos', SHEET)

SMALL = Image.new('RGB', (512, 512), (238, 230, 206))
CARDS = {}


def add_card(name, image, at):
    SMALL.paste(image, at)
    CARDS[name] = (*at, *image.size)


add_card('open', card((('ABIERTO', 'georgiab.ttf', 44, (158, 34, 26), 16), ('open', 'georgiai.ttf', 34, (30, 58, 104), 70)),
                      (256, 128), (236, 224, 190), 7), (0, 0))
add_card('back', card((), (256, 128), (164, 134, 92), 8), (256, 0))
add_card('note', card((('Hoy no se fía,', 'segoepr.ttf', 28, (30, 40, 100), 30), ('mañana sí.', 'segoepr.ttf', 28, (30, 40, 100), 78),
                       ('Cash only, amigo', 'segoepr.ttf', 22, (140, 30, 24), 150), ('- Don Chuy', 'segoepr.ttf', 22, (30, 40, 100), 196)),
                      (256, 256), (240, 226, 150), 9), (0, 128))
p.texture('ar_bqcards', SMALL)
p.texture('ar_bqprices', price_sign())
p.texture('ar_bqcalendar', year_calendar())
p.texture('ar_bqtiles', talavera())
p.texture('ar_bqplaster', plaster(), plain=True)
p.texture('ar_bqpaint', painted_wood(), plain=True)
p.texture('ar_bqserape', serape(), plain=True)
p.texture('ar_bqwood', bare_wood(), plain=True)
p.texture('ar_bqdark', Image.new('RGB', (32, 32), (40, 30, 26)), plain=True)
for name, archive in (('ah_flroortile11', 'svvgmid'), ('cj_wood_dark', 'cj_barb')):
    p.texture(name, like=(archive, name))
FLOORTILE, PLASTER, DARKWOOD, BAND, SERAPE = 'ah_flroortile11', 'ar_bqplaster', 'cj_wood_dark', 'ar_bqtiles', 'ar_bqserape'
WALL_COLOUR, DADO_COLOUR, TEAL = (232, 170, 104), (150, 64, 40), (42, 128, 118)
PAINT, BROWN = 'ar_bqpaint', (128, 80, 50)  # painted wood, and the colour of the unpainted pieces
WHITE = sets.WHITE

# ---- the chair of the script
shop = barber.Barber(p, 'BARBER2', CHAIR, 180)
chair = shop.chair()
chair2 = shop.another_chair(SECOND_CHAIR)

# ---- walls, floor and ceiling. The mesh has x and y of the building and z from the floor.
shell = sets.Set(p, 'shell', (0, 0, FLOOR), -90, 1)
m = shell.mesh


def span(axis, at, side, a0, a1, z0, z1, d0, d1, **options):
    """A box on the wall across `axis` at `at`: from a0 to a1 along it, and from d0 to d1 in front of it, towards `side`."""
    low, high = [0, 0, z0], [0, 0, z1]
    low[1 - axis], high[1 - axis] = a0, a1
    low[axis], high[axis] = sorted((at + side * d0, at + side * d1))
    m.box(low, high, **options)


def panel(axis, at, side, a0, a1, z0, z1, out, texture, uv=None, colour=(255, 255, 255), light=1.05, fit=False, tile=1.0):
    """A flat picture `out` metres before the wall. uv: (left, top, right, bottom) in the texture."""
    normal = [0, 0, 0]
    normal[axis] = side
    normal = np.array(normal, float)
    across = np.cross((0, 0, 1), normal)
    ends = (a0, a1) if across[1 - axis] > 0 else (a1, a0)
    corners = []
    for a, z in ((ends[0], z0), (ends[1], z0), (ends[1], z1), (ends[0], z1)):
        q = [0, 0, z]
        q[axis], q[1 - axis] = at + side * out, a
        corners.append(q)
    points = None
    if uv:
        u0, v0, u1, v1 = uv
        points = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
    m.face(corners, normal, texture, colour, tile=tile, fit=fit, light=light, uv=points)


def wall(axis, at, side, start, end, holes=()):
    """A wall with a skirting, a painted dado, a band of tiles and plaster. holes: (from, to, low, high)."""
    stops = sorted({start, end} | {x for h in holes for x in h[:2]})
    layers = ((0.0, 0.09, DARKWOOD, (190, 150, 130), 0.8), (0.09, 0.98, PLASTER, DADO_COLOUR, 1.7), (0.98, 1.13, BAND, (255, 255, 255), 0.30),
              (1.13, HIGH, PLASTER, WALL_COLOUR, 2.4))

    def point(s, z):
        q = [0.0, 0.0, z]
        q[axis], q[1 - axis] = at, s
        return q

    normal = np.zeros(3)
    normal[axis] = side
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for low, high, texture, colour, tile in layers:
            for z0, z1 in ([(low, high)] if not hole else [(low, min(high, hole[2])), (max(low, hole[3]), high)]):
                if z1 - z0 < 0.002:
                    continue
                corners = [point(s, z0), point(e, z0), point(e, z1), point(s, z1)]
                light = 1.0 if axis else 0.94
                if texture == BAND:  # one row of tiles, exactly as high as the band
                    u0, u1 = s / 0.30, e / 0.30
                    uv = [(u0, 1 - (z0 - low) / 0.15), (u1, 1 - (z0 - low) / 0.15), (u1, 1 - (z1 - low) / 0.15), (u0, 1 - (z1 - low) / 0.15)]
                    if np.cross((0, 0, 1), normal)[1 - axis] < 0:
                        uv = [(-u, v) for u, v in uv]
                    m.face(corners, normal, texture, colour, light=light, uv=uv)
                else:
                    m.face(corners, normal, texture, colour, tile=tile, light=light)
        for z0, z1 in ([(0, HIGH)] if not hole else [(0, hole[2]), (hole[3], HIGH)]):
            if z1 - z0 > 0.002:
                low, high = point(s, z0), point(e, z1)
                low[axis], high[axis] = sorted((at, at - side * 0.06))
                m.solid(low, high)


wall(0, WEST, 1, SOUTH, NORTH)
wall(0, EAST, -1, SOUTH, NORTH)
wall(1, SOUTH, 1, WEST, EAST)
wall(1, NORTH, -1, WEST, EAST, [(*WINDOW, SILL, HEAD), (*WAY, 0.0, DOOR_HEAD)])
# floor, with the threshold of the door out to the front, and ceiling
for x0, x1, y0, y1 in ((WEST, EAST, SOUTH, NORTH), (WAY[0] - 0.012, 10.82, NORTH, OUTER)):
    m.face([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], (0, 0, 1), FLOORTILE, (240, 214, 188), tile=0.7)
    m.solid((x0, y0, -0.15), (x1, y1, 0))
m.face([(WEST, SOUTH, HIGH), (EAST, SOUTH, HIGH), (EAST, NORTH, HIGH), (WEST, NORTH, HIGH)], (0, 0, -1), PLASTER, (255, 238, 208), tile=2.0,
       light=1.05)
m.face([(WAY[0], OUTER, -0.05), (WAY[1], OUTER, -0.05), (WAY[1], OUTER, 0), (WAY[0], OUTER, 0)], (0, 1, 0),
       DARKWOOD)
# the round beams of the ceiling
for y in np.arange(-2.55, 7.8, 1.45):
    m.rod((WEST, y, HIGH - 0.075), (EAST, y, HIGH - 0.075), 0.085, DARKWOOD, (215, 165, 130), sides=8, caps=False)

# The door: a painted frame on the wall, the sides of the deep doorway, and the post between the door and the window.
FRAME = dict(texture=DARKWOOD, colour=(190, 140, 110))
# Both go out to the front, so that nothing is seen past them from the room.
# Below the sill of the old window the stone of the front has its own face there.
m.box((WINDOW[1], NORTH, 0), (WAY[0] - 0.012, 8.40, SILL), skip='yYzZ', **FRAME)
m.box((WINDOW[1], NORTH, SILL), (WAY[0] - 0.012, OUTER - 0.01, HEAD), skip='yzZ', **FRAME)
m.box((WAY[1], 8.40, 0), (10.815, OUTER - 0.01, HEAD), skip='yXZ', **FRAME)
m.box((WAY[0], 8.40, DOOR_HEAD), (WAY[1], OUTER - 0.01, HEAD), skip='yxXZ', **FRAME)
m.solid((WINDOW[1], NORTH, 0), (WAY[0], NORTH + 0.05, DOOR_HEAD))
m.box((WAY[1], NORTH, 0), (10.83, 8.40, DOOR_HEAD), skip='yX', **FRAME)
m.box((WAY[0], NORTH, DOOR_HEAD), (10.83, 8.40, DOOR_HEAD + 0.05), skip='yZ', **FRAME)
for x0, x1, z0, z1 in ((WAY[0] - 0.08, WAY[0], 0, DOOR_HEAD + 0.08), (WAY[1], EAST, 0, DOOR_HEAD + 0.08),
                       (WAY[0], WAY[1], DOOR_HEAD, DOOR_HEAD + 0.08)):
    m.box((x0, NORTH - 0.025, z0), (x1, NORTH, z1), skip='Y', **FRAME)

# ---- the mirror wall
y0, y1, z0, z1 = MIRROR
shop.mirror('BarberQuebrados', (CHAIR[1] - y1, FLOOR + z0), (CHAIR[1] - y0, FLOOR + z1), CHAIR[0] - WEST)
TIN = dict(texture=sets.STEEL, colour=(222, 200, 150))
span(0, WEST, 1, y0 - 0.11, y1 + 0.11, z1, z1 + 0.11, 0, 0.035, skip='x', **TIN)
span(0, WEST, 1, y0 - 0.11, y1 + 0.11, z0 - 0.06, z0, 0, 0.035, skip='x', **TIN)
for a in (y0 - 0.11, 3.09, y1):
    span(0, WEST, 1, a, a + 0.11, z0, z1, 0, 0.035, skip='x', **TIN)
# painted tiles at the corners of the tin frame, and a crest over the middle
for a in (y0 - 0.11, 3.09, y1):
    panel(0, WEST, 1, a, a + 0.11, z1, z1 + 0.11, 0.037, BAND, uv=(0, 0, 0.5, 1))
for k, (wide, high) in enumerate(((0.62, 0.09), (0.42, 0.07), (0.2, 0.06))):
    base = z1 + 0.11 + sum(h for _, h in ((0.62, 0.09), (0.42, 0.07), (0.2, 0.06))[:k])
    span(0, WEST, 1, 3.145 - wide / 2, 3.145 + wide / 2, base, base + high, 0, 0.025, skip='x', **TIN)

# the counter: cupboards painted turquoise, with tiles on top
CY0, CY1, DEEP = 0.95, 5.50, 0.42
m.box((WEST, CY0, 0.86), (WEST + DEEP + 0.03, CY1, 0.91), PAINT, BROWN, skip='x',
      faces={'Z': dict(texture=BAND, colour=(255, 255, 255), tile=0.45)})
step = (CY1 - CY0) / 6
for i in range(6):
    a = CY0 + i * step
    m.box((WEST, a, 0.09), (WEST + DEEP - 0.03, a + step, 0.86), PAINT, TEAL, skip='xZ')
    m.box((WEST + DEEP - 0.03, a + 0.05, 0.15), (WEST + DEEP - 0.012, a + step - 0.05, 0.80), PAINT, (84, 176, 160), skip='x')
    m.rod((WEST + DEEP - 0.012, a + (step - 0.11 if i % 2 == 0 else 0.11), 0.60),
          (WEST + DEEP + 0.025, a + (step - 0.11 if i % 2 == 0 else 0.11), 0.60), 0.018, sets.STEEL, (235, 205, 130), sides=6)
m.box((WEST, CY0 + 0.02, 0), (WEST + DEEP - 0.1, CY1 - 0.02, 0.09), 'ar_bqdark', skip='xzZ')
m.solid((WEST, CY0, 0), (WEST + DEEP + 0.03, CY1, 0.91))
TOP = 0.91
rng = np.random.default_rng(4)
# folded towels, a jar with combs, bottles of tonic and talc
for a, count in ((1.25, 4), (4.35, 3)):
    for k in range(count):
        m.box((WEST + 0.07, a, TOP + k * 0.045), (WEST + 0.35, a + 0.28, TOP + (k + 1) * 0.045 - 0.004), WHITE,
              (250, 246, 236) if k % 2 else (236, 150, 110))
for a in (2.62, 3.72):
    m.rod((WEST + 0.2, a, TOP), (WEST + 0.2, a, TOP + 0.19), 0.05, sets.STEEL, (90, 175, 215), sides=10)
    for dx, dy in ((0.015, 0.0), (-0.02, 0.012), (0.0, -0.022)):
        m.rod((WEST + 0.2 + dx, a + dy, TOP + 0.17), (WEST + 0.2 + dx * 2, a + dy * 2, TOP + 0.27), 0.007, 'ar_bqdark', sides=4)
for a, colour in ((1.75, (70, 150, 90)), (1.90, (200, 120, 40)), (2.04, (160, 40, 40)), (3.02, (235, 230, 215)), (3.16, (70, 120, 180)),
                  (4.02, (210, 170, 60)), (4.16, (120, 60, 110))):
    high = rng.uniform(0.14, 0.2)
    x = WEST + 0.17 + rng.uniform(-0.03, 0.05)
    m.rod((x, a, TOP), (x, a, TOP + high), 0.038, sets.STEEL, colour, sides=8)
    m.rod((x, a, TOP + high), (x, a, TOP + high + 0.05), 0.016, WHITE, (230, 225, 215), sides=6)
# the note of the barber, beside the mirror
panel(0, WEST, 1, 5.36, 5.64, 1.45, 1.73, 0.012, 'ar_bqcards', uv=(0, 0.25, 0.5, 0.75))
# painted tin sun over the note
for k in range(10):
    a = k * math.pi / 5
    m.rod((WEST + 0.02, 5.50, 2.20), (WEST + 0.02, 5.50 + 0.22 * math.cos(a), 2.20 + 0.22 * math.sin(a)), 0.028, sets.STEEL, (222, 180, 90),
          sides=4, end_radius=0.004)
m.rod((WEST, 5.50, 2.20), (WEST + 0.045, 5.50, 2.20), 0.10, sets.STEEL, (240, 196, 100), sides=12)

# ---- the bench by the window wall, with a woven blanket on it
B0, B1 = 5.95, 8.02
WOOD = dict(texture='ar_bqwood', colour=(255, 255, 255))
m.box((WEST + 0.06, B0, 0.38), (WEST + 0.55, B1, 0.43), **WOOD)
m.box((WEST + 0.08, B0 + 0.08, 0.43), (WEST + 0.55, B1 - 0.08, 0.465), SERAPE, tile=0.7, skip='z')
m.box((WEST + 0.55, B0 + 0.08, 0.26), (WEST + 0.565, B1 - 0.08, 0.465), SERAPE, tile=0.7, skip='x')
for a in (B0, B1 - 0.07):
    for x in (WEST + 0.06, WEST + 0.48):
        m.box((x, a, 0), (x + 0.07, a + 0.07, 0.38), **WOOD)
    m.box((WEST + 0.04, a, 0.43), (WEST + 0.10, a + 0.07, 0.98), **WOOD)
    m.box((WEST + 0.06, a, 0.62), (WEST + 0.55, a + 0.07, 0.66), **WOOD)
    m.box((WEST + 0.48, a, 0.43), (WEST + 0.53, a + 0.05, 0.62), **WOOD)
for z in (0.62, 0.82):
    m.box((WEST + 0.04, B0 + 0.07, z), (WEST + 0.075, B1 - 0.07, z + 0.12), **WOOD)
m.solid((WEST, B0, 0), (WEST + 0.56, B1, 0.46))
m.solid((WEST, B0, 0.46), (WEST + 0.12, B1, 0.98))


def low_table(x0, y0, x1, y1, high, colour=None):
    texture, colour = (PAINT, colour) if colour else ('ar_bqwood', (255, 255, 255))  # painted, or bare wood
    m.box((x0, y0, high - 0.04), (x1, y1, high), texture, colour, tile=2.0)
    for x in (x0 + 0.03, x1 - 0.08):
        for y in (y0 + 0.03, y1 - 0.08):
            m.box((x, y, 0), (x + 0.05, y + 0.05, high - 0.04), texture, colour, skip='Z', tile=2.5)
    m.solid((x0, y0, 0), (x1, y1, high))


low_table(7.45, 7.55, 8.15, 8.08, 0.48)

# ---- the wall with the family photos, across from the mirror


def photo(name, at, z, wide, axis=0, wall_at=EAST, side=-1, frame=(150, 100, 62)):
    x, y, w, h = PHOTOS[name]
    high = wide * h / w
    a0, a1, z0, z1 = at - wide / 2, at + wide / 2, z - high / 2, z + high / 2
    for b0, b1, c0, c1 in ((a0 - 0.04, a1 + 0.04, z0 - 0.04, z0), (a0 - 0.04, a1 + 0.04, z1, z1 + 0.04), (a0 - 0.04, a0, z0, z1),
                           (a1, a1 + 0.04, z0, z1)):
        span(axis, wall_at, side, b0, b1, c0, c1, 0, 0.03, texture=DARKWOOD, colour=frame, skip='xy'[axis] if side > 0 else 'XY'[axis])
    panel(axis, wall_at, side, a0, a1, z0, z1, 0.014, 'ar_bqphotos', uv=(x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024))


GOLD, BLACK = (235, 190, 100), (90, 70, 60)
photo('grandfather', 3.62, 2.02, 0.40, frame=GOLD)
photo('grandmother', 3.10, 2.02, 0.40, frame=GOLD)
photo('street', 2.28, 1.98, 0.76)
photo('father', 4.22, 1.66, 0.36, frame=BLACK)
photo('nephew', 3.36, 1.47, 0.42)
photo('mother', 2.72, 1.38, 0.30, frame=BLACK)
photo('niece', 2.22, 1.37, 0.34, frame=GOLD)
photo('son', 1.60, 1.60, 0.32)
photo('mountain', 1.04, 2.02, 0.56, frame=BLACK)
# a narrow table under them, with a vase
low_table(EAST - 0.34, 2.45, EAST - 0.02, 3.65, 0.80)
m.box((EAST - 0.31, 2.65, 0.80), (EAST - 0.05, 3.45, 0.805), SERAPE, tile=0.5, skip='z')
CLAY, ORANGE = (190, 104, 62), (250, 150, 30)


def flowers(x, y, z, seed, colours=(ORANGE, (250, 190, 40), (222, 50, 100)), count=9):
    """A clay jug with paper flowers."""
    r = np.random.default_rng(seed)
    m.rod((x, y, z), (x, y, z + 0.09), 0.055, PLASTER, CLAY, sides=8, end_radius=0.08)
    m.rod((x, y, z + 0.09), (x, y, z + 0.19), 0.08, PLASTER, CLAY, sides=8, end_radius=0.045)
    for i in range(count):
        a, out_ = i * 2.4, 0.03 + 0.07 * r.random()
        tip = (x + out_ * math.cos(a), y + out_ * math.sin(a), z + 0.27 + 0.12 * r.random())
        m.rod((x, y, z + 0.17), tip, 0.004, PAINT, (60, 120, 50), sides=3, caps=False)
        m.rod(tip, (tip[0], tip[1], tip[2] + 0.035), 0.012, PAINT, colours[i % len(colours)], sides=6, end_radius=0.045)


flowers(EAST - 0.18, 2.90, 0.805, 3)
m.solid((EAST - 0.30, 2.78, 0.805), (EAST - 0.06, 3.02, 1.15))
# the price board near the door, and a calendar
panel(0, EAST, -1, 6.22, 7.12, 1.28, 2.18, 0.028, 'ar_bqprices', fit=True)
span(0, EAST, -1, 6.18, 7.16, 1.24, 2.22, 0, 0.025, texture=DARKWOOD, colour=(215, 165, 125), skip='X')
panel(0, EAST, -1, 5.20, 5.66, 1.36, 1.97, 0.012, 'ar_bqcalendar', fit=True)
m.rod((EAST - 0.03, 5.43, 1.99), (EAST, 5.43, 1.99), 0.012, sets.STEEL, sides=6)
# pegs with the hat of somebody who is being served
span(0, EAST, -1, -0.05, 0.85, 1.66, 1.75, 0, 0.03, texture=DARKWOOD, colour=(200, 150, 115), skip='X')
for a in (0.08, 0.40, 0.72):
    m.rod((EAST - 0.03, a, 1.70), (EAST - 0.12, a, 1.74), 0.012, DARKWOOD, sides=6)
STRAW = (206, 156, 76)
m.rod((EAST - 0.135, 0.40, 1.66), (EAST - 0.11, 0.40, 1.66), 0.23, PLASTER, STRAW, sides=16)
m.rod((EAST - 0.135, 0.40, 1.66), (EAST - 0.25, 0.40, 1.66), 0.115, PLASTER, STRAW, sides=14, end_radius=0.08)
m.rod((EAST - 0.135, 0.40, 1.66), (EAST - 0.165, 0.40, 1.66), 0.118, SERAPE, (170, 150, 130), sides=14, caps=False)

# ---- the home altar on the back wall
AX = 7.75
BLUE = (46, 92, 148)
for half, z0, z1 in ((0.88, 0.0, 2.20), (0.66, 2.20, 2.38), (0.40, 2.38, 2.52)):
    m.box((AX - half, SOUTH, z0), (AX + half, SOUTH + 0.008, z1), PLASTER, BLUE, skip='y', tile=1.6)
low_table(AX - 0.65, SOUTH + 0.02, AX + 0.65, SOUTH + 0.50, 0.80)
m.box((AX - 0.66, SOUTH + 0.02, 0.80), (AX + 0.66, SOUTH + 0.52, 0.812), WHITE, (246, 240, 224))
m.box((AX - 0.66, SOUTH + 0.515, 0.56), (AX + 0.66, SOUTH + 0.525, 0.80), WHITE, (246, 240, 224), skip='y')
m.box((AX - 0.66, SOUTH + 0.525, 0.60), (AX + 0.66, SOUTH + 0.528, 0.68), SERAPE, tile=0.4, skip='yxXzZ')
m.box((AX - 0.30, SOUTH + 0.02, 0.812), (AX + 0.30, SOUTH + 0.24, 0.93), WHITE, (246, 240, 224))
CY = SOUTH + 0.34
for side_ in (-1, 1):  # painted tiles up the sides of the niche
    for k in range(13):
        panel(1, SOUTH, 1, AX + side_ * 0.82 - 0.06, AX + side_ * 0.82 + 0.06, 0.95 + k * 0.095, 1.04 + k * 0.095, 0.012, BAND,
              uv=(0.5 * (k % 2), 0, 0.5 + 0.5 * (k % 2), 1))
for dx, high, glass in ((-0.52, 0.17, (190, 60, 40)), (-0.40, 0.12, (235, 225, 200)), (-0.24, 0.15, (60, 130, 90)),
                        (0.24, 0.15, (60, 130, 90)), (0.41, 0.11, (235, 225, 200)), (0.53, 0.18, (190, 60, 40))):
    m.rod((AX + dx, CY, 0.812), (AX + dx, CY, 0.812 + high), 0.036, sets.STEEL, glass, sides=8)
    m.rod((AX + dx, CY, 0.812 + high), (AX + dx, CY, 0.812 + high + 0.055), 0.016, WHITE, (255, 205, 80), sides=6, end_radius=0.002)
# a small photo of the grandparents' wedding day between the candles, a painted tin cross and a niche frame above
photo('aunt', AX, 1.09, 0.22, axis=1, wall_at=SOUTH + 0.24, side=1, frame=GOLD)
for x0, x1, z0, z1 in ((AX - 0.035, AX + 0.035, 1.55, 2.25), (AX - 0.22, AX + 0.22, 1.96, 2.03)):
    m.box((x0, SOUTH, z0), (x1, SOUTH + 0.043, z1), sets.STEEL, (235, 200, 120), skip='y')
panel(1, SOUTH, 1, AX - 0.07, AX + 0.07, 1.93, 2.07, 0.045, BAND, uv=(0, 0, 0.5, 1))
photo('grandmother', AX - 0.55, 1.62, 0.32, axis=1, wall_at=SOUTH + 0.008, side=1, frame=GOLD)
for dx, seed in ((-0.55, 5), (0.55, 6)):
    flowers(AX + dx, SOUTH + 0.14, 0.812, seed, colours=(ORANGE, (252, 186, 36)), count=11)
photo('grandfather', AX + 0.55, 1.62, 0.32, axis=1, wall_at=SOUTH + 0.008, side=1, frame=GOLD)

# ---- the table of the dominoes, and its two chairs
TX, TY = 9.80, -1.55
low_table(TX - 0.37, TY - 0.37, TX + 0.37, TY + 0.37, 0.70, (96, 150, 110))
for x, y, turned in ((-0.02, 0.01, 0.1), (0.075, 0.01, 0.1), (0.17, 0.015, 0.1), (0.205, 0.09, 1.65), (-0.12, 0.0, 1.55), (-0.14, -0.11, 0.0),
                     (0.02, 0.25, 0.2), (0.11, 0.27, -0.1), (-0.07, -0.27, 0.05), (0.04, -0.28, 0.15), (-0.27, 0.18, 0.8)):
    u, v = np.array((math.cos(turned), math.sin(turned))) * 0.045, np.array((-math.sin(turned), math.cos(turned))) * 0.022
    c = np.array((TX + x, TY + y))
    m.face([(*(c + s), 0.712) for s in (-u - v, u - v, u + v, -u + v)], (0, 0, 1), WHITE, (248, 240, 220), light=1.1)
    for k in (-0.55, 0.55):
        q = c + u * k
        m.face([(q[0] + dx, q[1] + dy, 0.713) for dx, dy in ((-0.007, -0.007), (0.007, -0.007), (0.007, 0.007), (-0.007, 0.007))], (0, 0, 1),
               'ar_bqdark')


def chair_of_wood(x, y, towards):
    """A painted kitchen chair with a woven seat. towards: +1 when its person looks to +y, -1 to -y."""
    paint = dict(texture=PAINT, colour=(66, 146, 150))
    back = y - towards * 0.22
    m.box((x - 0.21, y - 0.21, 0.42), (x + 0.21, y + 0.21, 0.455), PLASTER, STRAW, tile=0.4)
    for dx in (-0.21, 0.17):
        m.box((x + dx, y + towards * 0.17 - 0.02, 0), (x + dx + 0.04, y + towards * 0.17 + 0.02, 0.42), **paint)
        m.box((x + dx, back - 0.02, 0), (x + dx + 0.04, back + 0.02, 0.96), **paint)
    for z in (0.62, 0.78, 0.90):
        m.box((x - 0.17, back - 0.012, z), (x + 0.17, back + 0.012, z + 0.06), **paint)
    m.solid((x - 0.22, y - 0.22, 0), (x + 0.22, y + 0.22, 0.45))
    m.solid((x - 0.22, back - 0.03, 0.45), (x + 0.22, back + 0.03, 0.96))


chair_of_wood(TX, TY + 0.68, -1)
chair_of_wood(TX, TY - 0.68, 1)

# ---- the coffee corner: a small table with the pot and cups
low_table(WEST + 0.03, -2.45, WEST + 0.55, -1.55, 0.78)
m.box((WEST + 0.06, -2.40, 0.78), (WEST + 0.52, -1.60, 0.785), SERAPE, tile=0.6, skip='z')
m.rod((WEST + 0.26, -2.18, 0.785), (WEST + 0.26, -2.18, 1.05), 0.09, sets.STEEL, (90, 110, 160), sides=12, end_radius=0.075)
m.rod((WEST + 0.26, -2.18, 1.05), (WEST + 0.26, -2.18, 1.09), 0.04, sets.STEEL, (40, 40, 45), sides=8)
for y in (-1.92, -1.78):
    m.rod((WEST + 0.3, y, 0.785), (WEST + 0.3, y, 0.875), 0.04, WHITE, (225, 215, 195), sides=8)
# towels on a shelf over the basin
for a in (-0.45, 0.22):
    m.box((WEST, a, 1.36), (WEST + 0.03, a + 0.04, 1.55), sets.STEEL, sets.DARK, skip='x')
    m.rod((WEST + 0.02, a + 0.02, 1.39), (WEST + 0.22, a + 0.02, 1.55), 0.012, sets.STEEL, sets.DARK, sides=4)
m.box((WEST, -0.55, 1.55), (WEST + 0.28, 0.35, 1.585), DARKWOOD, (210, 160, 125), skip='x')
for a, n in ((-0.47, 3), (-0.15, 2), (0.08, 3)):
    for k in range(n):
        m.box((WEST + 0.02, a, 1.585 + k * 0.06), (WEST + 0.25, a + 0.24, 1.64 + k * 0.06), WHITE,
              (240, 236, 224) if (k + n) % 2 else (130, 190, 180), skip='x')

# ---- paper flags on strings below the ceiling
FLAGS = ((205, 30, 90), (235, 140, 10), (20, 140, 135), (120, 50, 150), (225, 190, 20), (210, 60, 30))
paper = Image.new('RGBA', (128, 128), (255, 255, 255, 255))
d = ImageDraw.Draw(paper)
for x, y in ((64, 60),):
    for k in range(8):
        a = k * math.pi / 4
        cx, cy = x + 34 * math.cos(a), y + 34 * math.sin(a)
        d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(0, 0, 0, 0))
    d.polygon([(x, y - 16), (x + 16, y), (x, y + 16), (x - 16, y)], fill=(0, 0, 0, 0))
for k in range(7):
    d.polygon([(8 + k * 18, 8), (14 + k * 18, 16), (8 + k * 18, 24), (2 + k * 18, 16)], fill=(0, 0, 0, 0))
    d.pieslice((k * 18.3, 112, k * 18.3 + 18.3, 144), 180, 360, fill=(0, 0, 0, 0))
p.texture('ar_bqpicado', paper, plain=True)
flags = sets.Set(p, 'flags', (0, 0, FLOOR), -90, 9)
f = flags.mesh
for row, (y, first) in enumerate(((7.20, 0), (2.35, 3), (-2.25, 1))):
    xs = np.linspace(WEST, EAST, 17)
    sag = lambda x: 2.90 - 0.14 * (1 - ((x - (WEST + EAST) / 2) / ((EAST - WEST) / 2)) ** 2)
    for a, b in zip(xs, xs[1:]):
        f.rod((a, y, sag(a)), (b, y, sag(b)), 0.004, 'ar_bqdark', sides=3, caps=False)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        lo, hi = a + 0.025, b - 0.025
        za, zb = sag(lo), sag(hi)
        q = [(lo, y, za - 0.21), (hi, y, zb - 0.21), (hi, y, zb), (lo, y, za)]
        colour = FLAGS[(i + first) % len(FLAGS)]
        f.face(q, (0, -1, 0), 'ar_bqpicado', colour, light=1.0, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
        f.face(q, (0, 1, 0), 'ar_bqpicado', colour, light=1.0, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])

# ---- a card in the window: its front faces the street, the room sees the cardboard
cx, cz = 7.90, SILL + 0.36
y = 8.50
m.face([(cx - 0.21, y, cz - 0.105), (cx + 0.21, y, cz - 0.105), (cx + 0.21, y, cz + 0.105), (cx - 0.21, y, cz + 0.105)], (0, 1, 0), 'ar_bqcards',
       light=1.3, uv=[(0.5, 0.25), (0, 0.25), (0, 0), (0.5, 0)])
m.face([(cx - 0.21, y - 0.004, cz - 0.105), (cx + 0.21, y - 0.004, cz - 0.105), (cx + 0.21, y - 0.004, cz + 0.105), (cx - 0.21, y - 0.004, cz + 0.105)],
       (0, -1, 0), 'ar_bqcards', light=0.9, uv=[(0.5, 0.25), (1, 0.25), (1, 0), (0.5, 0)])
for dx in (-0.18, 0.18):
    m.rod((cx + dx, y - 0.002, cz + 0.105), (cx + dx * 0.2, y - 0.002, HEAD - 0.04), 0.003, 'ar_bqdark', sides=3, caps=False)
# a short curtain over the top of the window
for i in range(8):
    a = WINDOW[0] + i * (WINDOW[1] - WINDOW[0]) / 8
    b = a + (WINDOW[1] - WINDOW[0]) / 8
    out_ = NORTH - (0.055 if i % 2 else 0.035)
    out2 = NORTH - (0.035 if i % 2 else 0.055)
    q = [(a, out_, HEAD - 0.27), (b, out2, HEAD - 0.27), (b, out2, HEAD + 0.07), (a, out_, HEAD + 0.07)]
    m.face(q, (0, -1, 0), SERAPE, light=1.0, uv=[(i * 0.25, 1), ((i + 1) * 0.25, 1), ((i + 1) * 0.25, 0.5), (i * 0.25, 0.5)])
    # people in the street see the other side
    m.face(q, (0, 1, 0), SERAPE, light=0.7, uv=[(i * 0.25, 1), ((i + 1) * 0.25, 1), ((i + 1) * 0.25, 0.5), (i * 0.25, 0.5)])
m.rod((WINDOW[0] - 0.06, NORTH - 0.05, HEAD + 0.07), (WINDOW[1] + 0.06, NORTH - 0.05, HEAD + 0.07), 0.014, DARKWOOD, sides=6)

# cut hair around the chairs
for x, y, amount in ((8.35, 3.9, 45), (8.6, 3.3, 20), (8.3, 1.9, 18)):
    for _ in range(amount):  # small locks: a few short thin hairs that lie almost together
        tuft, turn = np.array((rng.normal(x, 0.25), rng.normal(y, 0.27), 0.003)), rng.uniform(0, math.pi)
        for k in range(4):
            at = tuft + (rng.normal(0, 0.008), rng.normal(0, 0.008), k * 0.0004)
            a, long, wide = turn + rng.normal(0, 0.35), rng.uniform(0.015, 0.035), rng.uniform(0.002, 0.004)
            u, v = np.array((math.cos(a), math.sin(a), 0)) * long / 2, np.array((-math.sin(a), math.cos(a), 0)) * wide / 2
            m.face([at - u - v, at + u - v, at + u + v, at - u + v], (0, 0, 1), 'ar_bqdark', (170, 140, 120), light=0.8)
# the lamps of the fans, and a glass lamp at the altar end and by the door
FANS = ((8.57, 5.05), (8.57, -0.55))
for x, y in FANS:
    m.rod((x, y, HIGH - 0.54), (x, y, HIGH - 0.47), 0.07, sets.STEEL, (215, 175, 110), sides=10, end_radius=0.11)
    m.face([(x + 0.11 * math.cos(a), y + 0.11 * math.sin(a), HIGH - 0.54) for a in np.arange(10) * math.pi / 5], (0, 0, -1), WHITE,
           (255, 236, 180), light=1.38)
    m.rod((x, y, HIGH - 0.68), (x, y, HIGH - 0.54), 0.05, WHITE, (255, 232, 165), sides=10, end_radius=0.07)
# the plants have no collision of their own
for x, y in ((10.56, -3.15), (6.58, -3.12), (10.55, 5.95)):
    m.solid((x - 0.27, y - 0.27, 0), (x + 0.27, y + 0.27, 0.6))
m.make()
flags.mesh.make()

# ---- things of the game
items = sets.Set(p, 'things', (0, 0, FLOOR), -90, 2)


def stand(number, x, y, z=0.0, spin=0, solid=False):
    thing = items.game(number, x, y, z, spin)
    if solid:
        items.solid_game(thing, x, y)
    return thing


stand(2226, WEST + 0.22, 5.12, TOP, 90)                       # the radio on the counter
stand(2855, 7.74, 7.815, 0.48)                                # old magazines before the bench
stand(2253, 6.58, -3.12)                                      # red flowers beside the altar
stand(2244, 10.56, -3.15)
stand(2245, 10.55, 5.95)
stand(2523, WEST + 0.27, -0.10, spin=90, solid=True)          # the basin where hair is washed
# The ceiling fans. A model of our own is seen from the street too: the one of the game appears only from 30 m.
fan, second = (stand(1657, x, y, HIGH - 0.49) for x, y in FANS)
p.model(fan)
second.name, second.number = fan.name, fan.number

# ---- the window in the thick wall
sets.window(p, (sum(WINDOW) / 2, NORTH, FLOOR), 270, width=WINDOW[1] - WINDOW[0], sill=SILL, height=HEAD - SILL, wall=RECESS - NORTH,
            panes=2, frame=(60, 130, 122), drapes=None, seed=5)

# ---- the building: the painted window and the dark box behind the old door go, and its collision leaves the room free
parts = []
for q in building.parts:
    def of(textures, q=q):
        return lambda i: q.texture(i) in textures

    q1 = cut.part(q, (6.37, -3.68, -3.2), (11.0, 8.40, -0.58), only=of(('sjmbigold1', 'des_adobewall2', 'des_creamshopwin')))
    q2 = cut.part(q1, (WINDOW[0] - 0.005, 8.39, -2.25), (9.325, 8.70, -0.605), only=lambda i, q1=q1: q1.texture(i) == 'des_creamshopwin')
    parts.append(q2)
solid = building.collision
for low, high in (((WEST, SOUTH, FLOOR + 0.02), (EAST, NORTH, CEILING + 0.05)),
                  ((WAY[0], NORTH - 0.01, FLOOR + 0.02), (10.82, OUTER + 0.05, FLOOR + DOOR_HEAD)),
                  ((WINDOW[0], NORTH - 0.01, FLOOR + SILL), (9.32, OUTER + 0.05, FLOOR + HEAD))):
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

# ---- the door, the radio and Open San Andreas
p.remove_door('BARBER2', -1449.87, 2591.85)
p.swap_door('gen_doorshop3', 'shop_tall')
p.opening((WAY[0], NORTH, FLOOR), (WAY[1], OUTER, FLOOR + DOOR_HEAD), 1)
p.street = p.world((10.06, 11.0, -3.0))[0]
RADIO = (WEST + 0.40, 5.12, FLOOR + TOP + 0.17)
music.add(p, 'radio', RADIO, 'Master Sounds 98.3', hours=(8, 19), volume=0.4, reach=12)
p.explain('des_dam_wins is still painted glass', 'it is the striped awning above the door, not a window')
p.explain('texture: man_clnfn_blde is see-through', 'the faces are the blades of the ceiling fan of the game, not a floor')
p.script('AR Barber', people.barber())  # one script for every barber shop that people walk into

lo, hi = p.box()
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(lo - (0, 0, 1)), *(hi + (0, 0, 1)))
p.ini = shop.zone(box, INSIDE_DOOR) + '''
[Indoor.BarberQuebrados]
Box=%s
Name=BARBER2
Street=1
Sky=4
Windows=1
''' % box


def at(x, y, up=1.0):
    return '%.2f,%.2f,%.2f' % tuple(p.world((x, y, FLOOR + up))[0])


# The people who are inside already: (model, point, direction of looking, animation).
sitter, looks_to = shop.customer(SECOND_CHAIR)
PEOPLE = [(58, (WEST + 0.36, 6.75), (1, 0), 'INT_OFFICE, OFF_Sit_Read'),               # waiting on the bench
          (43, (TX, TY + 0.66), (0, -1), 'INT_OFFICE, OFF_Sit_Idle_Loop'),             # at the dominoes
          (261, (TX, TY - 0.66), (0, 1), 'INT_OFFICE, OFF_Sit_Bored_Loop'),
          (44, tuple(sitter[:2]), tuple(looks_to[:2]), 'HAIRCUTS, BRB_SIT_LOOP')]      # in the second chair
p.ini += '\n[Crowd.BarberQuebrados]\nCenter=%s\nRadius=45\n' % at(8.57, 2.5) + ''.join(
    'Ped%d=%d, %s, %.0f\nPed%dAnim=%s\n' % (n, model, at(*xy), life.heading(p, d), n, anim)
    for n, (model, xy, d, anim) in enumerate(PEOPLE, 1))

# Customers who walk in from the street, wait by the door or look at the photos, and leave again.
NODES = [(10.06, 9.7), (10.06, 7.4), (9.75, 5.9), (9.75, 2.6)]
LINKS = [(1, 2), (2, 3), (3, 4)]
SPOTS = [(3, (-1, 0)), (4, (1, 0))]           # watching the haircut, looking at the photos
EXITS = [(-8.0, 10.6), (28.0, 10.6)]
lines = ['[Shop.BarberQuebrados]', 'Center=' + at(8.57, 4.0), 'Radius=50', 'PickRadius=30', 'Max=1', 'Interval=20,50', 'Outside=1']
lines += ['Exit%d=%s' % (i + 1, at(*q)) for i, q in enumerate(EXITS)]
lines += ['Node%d=%s' % (i + 1, at(*q)) for i, q in enumerate(NODES)]
lines += ['Links=' + ','.join('%d-%d' % q for q in LINKS)]
lines += ['Spot%d=%d, %.0f' % (i + 1, n, life.heading(p, d)) for i, (n, d) in enumerate(SPOTS)]
p.ini += '\n' + '\n'.join(lines) + '\n'

# ---- what must work
p.goals = {name: p.world((x, y, FLOOR + 1.0))[0] for name, (x, y) in {
    'inside the door': (10.06, 7.5), 'beside the chair of the script': (9.6, 4.5), 'before the bench': (7.5, 6.6),
    'before the photos': (10.0, 1.4), 'before the altar': (7.75, -2.3), 'the basin': (7.3, -0.1), 'the dominoes': (8.8, -1.55)}.items()}
EYES = [p.world((x, y, FLOOR + 1.65))[0] for x, y in ((10.06, 7.4), (8.6, 7.0), (7.4, 5.7), (9.8, 4.0), (9.6, 1.0), (8.0, 0.4), (8.4, -2.2),
                                                      (10.2, -0.5))]
# The road before the shop has its origin far away. The walk check needs it.
p.context += [t for t in scene.around(*p.street[:2], 110) if t.parts and t.name != 'gen_doorshop3' and t.name not in {c.name for c in p.context}
              and np.min(np.linalg.norm(np.vstack([t.world(q.v) for q in t.parts])[:, :2] - p.street[:2], axis=1)) < 10]


def W(x, y, z):
    return p.world((x, y, z))[0]


def I(x, y, height):
    return W(x, y, FLOOR + height)


def outside():
    near = {(t.name, tuple(t.position.round(1))) for t in p.context}
    return [t for t in scene.around(building.position[0] + 9, building.position[1] + 9, 120)
            if (t.name, tuple(t.position.round(1))) not in near and t.name not in (p.building.name, 'gen_doorshop3')]


def sheet(name, shots, size, columns, things, fov=75, night=False):
    image = Image.new('RGB', (size[0] * columns, size[1] * ((len(shots) + columns - 1) // columns)))
    for i, shot in enumerate(shots):
        eye, target, more = shot if len(shot) == 3 else (*shot, {})
        more = dict(more)
        image.paste(scene.picture(things, eye, target, size, more.pop('fov', fov), **more), (size[0] * (i % columns), size[1] * (i // columns)))
    os.makedirs(OUT, exist_ok=True)
    image.save(os.path.join(OUT, name))


def progress():
    sheet('progress.png', [(W(12.5, 17.5, -1.0), W(8.8, 8.6, -1.6), {'fov': 55}), (I(10.3, 7.7, 1.75), I(7.3, 1.0, 1.0)),
                           (I(10.5, 2.6, 1.75), I(6.9, 7.6, 0.9)), (I(9.5, 2.9, 1.8), I(7.9, -3.4, 1.0))], (800, 450), 2,
          p.things() + outside())


def views():
    things, height = p.things() + outside(), building.position[2]
    sheet('views.png', [(I(9.8, -2.8, 1.9), I(8.0, 6.0, 1.0)), (I(10.4, 2.5, 1.7), I(6.3, 5.0, 1.0)), (I(10.0, 4.6, 1.75), I(6.9, 8.2, 1.1)),
                        (I(7.6, 2.5, 1.7), I(10.3, 8.2, 1.3)), (I(8.3, -0.2, 1.7), I(10.2, -2.4, 0.6)), (I(9.7, 0.8, 1.7), I(6.4, -2.0, 0.8)),
                        (W(8.57, 2.4, 14.0), W(8.57, 2.41, -3.0), {'cut': height - 0.75, 'fov': 55}),
                        (W(8.57, 2.4, 14.0), W(8.57, 2.41, -3.0), {'cut': height - 1.9, 'collision': True, 'fov': 55}),
                        (W(1.0, 16.0, -0.5), W(9.0, 8.8, -1.6), {'fov': 55}), (W(8.3, 11.0, -1.3), W(8.3, 8.0, -1.9))],
          (800, 500), 2, things)
    close = []
    for x in WAY:
        close += [(W(x + 0.1, 10.2, -1.6), W(x, 8.6, -1.9)), (I(x - 0.1, 6.9, 1.5), I(x, 8.3, 1.1))]
    close += [(W(10.06, 10.4, -1.2), W(10.06, 8.4, -0.6)), (W(10.06, 10.0, -1.8), W(10.06, 8.5, -3.05)),
              (I(9.8, 6.8, 1.7), I(10.06, 8.2, 2.45)), (I(9.9, 7.0, 1.5), I(10.06, 8.3, 0.0))]
    for x in WINDOW:
        close += [(W(x + (x - 8.3) * 0.6, 10.2, -1.3), W(x, 8.6, -1.5)), (I(x - (x - 8.3) * 0.5, 6.9, 1.6), I(x, 8.3, 1.5))]
    close += [(W(8.3, 9.8, -0.6), W(8.3, 8.6, -0.8)), (W(8.3, 9.8, -2.2), W(8.3, 8.6, -2.3)), (I(8.3, 7.0, 1.9), I(8.3, 8.3, 2.4)),
              (I(8.3, 7.0, 1.0), I(8.3, 8.3, 0.7))]
    sheet('doors.png', close, (400, 400), 4, things, fov=70)


def haircut():
    """What the five cameras of BARB see."""
    sheet('haircut.png', shop.views(), (640, 480), 3, p.things(), fov=70)


def night():
    things = p.things() + outside()
    shots = [(W(12.5, 17.5, -1.0), W(8.8, 8.6, -1.6)), (I(10.3, 7.7, 1.75), I(7.3, 1.0, 1.0))]
    saved = []
    for t in things:
        for q in t.parts:
            if q.night is not None:
                saved.append((q, q.day))
                q.day = q.night
    sheet('night.png', shots, (800, 450), 2, things)
    for q, day in saved:
        q.day = day


if __name__ == '__main__':
    low, high = np.array((WEST, SOUTH, FLOOR)), np.array((EAST, NORTH, CEILING))
    for what in ('look', 'views', 'haircut', 'night'):
        if what in sys.argv:
            {'look': progress, 'views': views, 'haircut': haircut, 'night': night}[what]()
    if len(sys.argv) > 1:
        sys.exit()
    problems = sets.clashes(p) + shop.check(low, high, INSIDE_DOOR) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print(p.save(), 'zone:', p.zone_numbers.replace('\n', ' '))
    print('door', W(10.06, 8.31, FLOOR).round(3), 'box', box)
    progress()
