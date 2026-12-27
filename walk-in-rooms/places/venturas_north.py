"""Double Feature Video, a video rental in the strip of shops in the north of Las Venturas (model stripshopstat, the unit
between the hairdresser and the tattoo studio).

Bev Kowalczyk runs it. What she loves is the cheap monster movie, above all The 50 Foot Rancher, which plays on the set in her
corner. Today the shop's VCR ate the only copy of the Saturday's new release, and she is winding it back with a pencil.

All positions are in the frame of the building: x runs east, y north, into the building. The front looks south."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

import col
import cut
import film
import pictures
import scene
import sets
import txd
from place import Place

p = Place('DoubleFeatureLV', 'stripshopstat', (2094, 2123), 19460, shared=True)
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'tmp')
os.makedirs(CACHE, exist_ok=True)

F = -0.97                      # our floor, 8 cm above the pavement at -1.05
CEIL = F + 2.85                # just under the upper part of the building
WEST, EAST = -10.96, -4.20     # the inner faces of the side walls, behind the two pillars of the front
FRONT, BACK = 0.12, 6.50       # the inner face of the shop front, the back wall
GLASS_Y = 0.06
FACE = 0.01                    # the painted shop front of the building
HEAD = 1.84                    # top of the glass
DOOR = (-7.03, -6.14)          # the opening of the door, where the painted door is
HINGE = (-7.06, 0.06, F)
WHITE, STEEL, WOOD = sets.WHITE, sets.STEEL, sets.WOOD
INK, CREAM, PAPER = (34, 30, 44), (240, 232, 206), (248, 244, 232)
NAVY, YELLOW, RED = (24, 30, 62), (248, 204, 62), (186, 46, 40)


# ------------------------------------------------------------------------------------------------ pictures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(picture, seed, amount=1.0):
    rng = np.random.default_rng(seed)
    a = np.asarray(picture.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (9, 9), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a + (stains[..., None] - 128) * 0.08 * amount + rng.normal(0, 3 * amount, (h, w, 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def centred(d, x, y, text, f, fill, widest, **kw):
    while d.textlength(text, font=f) > widest:
        f = ImageFont.truetype(f.path, f.size - 1)
    d.text((x, y), text, font=f, fill=fill, anchor='mm', **kw)


def cached(name, make):
    """A picture that takes long to draw: keep it, so that a run of the checks stays short."""
    path = os.path.join(CACHE, name + '.png')
    if not os.path.exists(path):
        make().save(path)
    return Image.open(path).convert('RGB')


def texture(name, picture, **options):
    size = tuple(1 << math.ceil(math.log2(n)) for n in picture.size)
    p.texture(name, picture if size == picture.size else picture.resize(size, Image.LANCZOS), **options)


# The film on her set: a rancher of 50 feet over the desert. The stills are of the game, at night, like those of the cinema.
def rancher(at, looks_at, tall):
    thing = film.person('cwmofr', at, looks_at, arms_down=False)
    for part in thing.parts:
        # He reaches for the camera: the arms turn forward and up about the shoulders.
        arms = (abs(part.v[:, 1]) > 0.20) & (part.v[:, 2] > -0.55)
        swing = math.radians(105) * np.clip((abs(part.v[arms, 1]) - 0.20) / 0.10, 0, 1)  # less near the shoulder, so nothing tears
        dx, dz = part.v[arms, 0], part.v[arms, 2] - 0.42
        part.v[arms, 0] = dx * np.cos(swing) - dz * np.sin(swing)
        part.v[arms, 2] = 0.42 + dx * np.sin(swing) + dz * np.cos(swing)
        part.v = part.v * tall
    low = min(q.v[:, 2].min() for q in thing.parts)
    thing.position = np.array((at[0], at[1], at[2] - low), float)
    return thing


def stills():
    """Four pictures of the film."""
    names = ['film%d' % i for i in range(4)]
    paths = [os.path.join(CACHE, n + '.png') for n in names]
    if not all(os.path.exists(q) for q in paths):
        desert = film.Set((-300.0, 1530.0, 75.0))
        z = lambda x, y: desert.ground(x, y)
        road = (-300.0, 1530.0)
        spot = lambda x, y, up=0.0: (x, y, z(x, y) + up)
        giant, car = spot(-283.0, 1540.0), spot(-297.0, 1528.0)
        eye = spot(-310.0, 1519.0, 1.3)
        lit = [film.Lamp((giant[0] - 10, giant[1] - 7, giant[2] + 5), (255, 214, 150), 16, 0.0),
               film.Lamp((car[0] - 4, car[1] - 3, car[2] + 2), (170, 190, 255), 5, 0.0)]
        walton = lambda looks: film.car('walton', car, (*looks, car[2]))
        low = spot(-299.0, 1531.0, 0.6)
        shots = [
            desert.still(eye, (giant[0], giant[1], giant[2] + 9.0), lit, [rancher(giant, eye, 9.0), walton(giant[:2])],
                         size=(256, 256), fov=66, moon=1.5),
            desert.still(spot(-295.0, 1531.0, 0.8), (giant[0], giant[1], giant[2] + 12.0), lit, [rancher(giant, low, 9.0)],
                         size=(256, 256), fov=62, moon=1.5, seed=2),
            desert.still((car[0] + 8, car[1] + 3, car[2] + 1.4), (car[0] - 3, car[1] - 1, car[2] + 1.2),
                         [film.Lamp((car[0] + 2.5, car[1] + 1.0, car[2] + 0.7), film.HEADLIGHT, 6, 0.28)],
                         [walton((car[0] + 9, car[1] + 4))], size=(256, 256), fov=60, moon=1.5, seed=3),
            desert.still(eye, (giant[0] - 2, giant[1] + 2, giant[2] + 7.0), lit, [rancher(spot(-288.0, 1534.0), eye, 9.0), walton(eye[:2])],
                         size=(256, 256), fov=66, moon=1.5, seed=4),
        ]
        d = ImageDraw.Draw(shots[0])
        for y, words, size in ((206, 'THE 50 FOOT', 30), (238, 'RANCHER', 46)):
            centred(d, 128, y, words, font(size, 'impact'), (240, 220, 120), 240, stroke_width=3, stroke_fill=(90, 10, 10))
        for q, im in zip(paths, shots):
            im.save(q)
    return [Image.open(q).convert('RGB') for q in paths]


FILM = stills()


# The box of a tape. Its photograph is a place of the game, coloured like a printed cover.
SCENES = [  # title, eye, target, tint, letters
    ('GOLDEN SPAN', (-2830, 1330, 60), (-2680, 1600, 50), (255, 190, 140), YELLOW),
    ('DRY COUNTY', (-520, 1500, 40), (-300, 1560, 20), (255, 200, 120), PAPER),
    ('PEAK OF FEAR', (-2050, -1350, 60), (-2320, -1640, 450), (150, 180, 255), PAPER),
    ('NIGHT STRIP', (2035, 1180, 16), (2150, 1600, 50), (255, 140, 210), YELLOW),
    ('PIER PRESSURE', (260, -1980, 8), (390, -1890, 14), (140, 230, 230), PAPER),
    ('SAUCER 69', (60, 1800, 45), (220, 1900, 20), (150, 255, 160), (210, 255, 180)),
    ('BIG DAM HEAT', (-900, 2130, 90), (-640, 2000, 40), (255, 210, 150), YELLOW),
    ('LAST RANCH', (-1350, 2560, 75), (-1470, 2640, 58), (240, 180, 130), PAPER),
    ('CITY OF FOG', (-2150, 920, 90), (-1900, 850, 60), (200, 210, 225), PAPER),
    ('GRAIN MAN', (-80, -80, 14), (-10, 40, 8), (255, 230, 140), PAPER),
    ('BAYSIDE LOVE', (-2420, 2150, 12), (-2350, 2380, 8), (255, 170, 190), PAPER),
    ('THE MINE', (640, 830, 0), (590, 900, -25), (255, 150, 90), YELLOW),
]


def cover_art(k):
    title, eye, target, tint, letters = SCENES[k]
    photo = pictures.photo(eye, target, (192, 240), radius=300, fov=62)
    a = np.asarray(ImageOps.autocontrast(photo.convert('L'), 2), float)[..., None] / 255
    a = np.asarray(photo, float) * 0.45 + a * np.array(tint, float) * 0.75
    im = Image.new('RGB', (192, 288), (20, 18, 26))
    im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)), (0, 48))
    d = ImageDraw.Draw(im)
    centred(d, 96, 25, title, font(34, 'impact'), letters, 180)
    d.rectangle((0, 0, 191, 287), outline=(14, 12, 18), width=4)
    d.rectangle((8, 260, 62, 278), fill=PAPER)
    centred(d, 35, 269, ('PG', 'R', 'G', 'PG-13')[k % 4], font(15), INK, 50)
    return im


def covers():
    """4 x 4 boxes on one texture. The last four are of the films of the film on her set."""
    sheet = Image.new('RGB', (512, 1024))
    arts = [cached('cover%d' % k, lambda k=k: cover_art(k)) for k in range(len(SCENES))]
    for k, shot in enumerate(FILM):
        im = Image.new('RGB', (192, 288), (60, 8, 10))
        im.paste(ImageOps.fit(shot, (192, 220)), (0, 56))
        d = ImageDraw.Draw(im)
        title = ('50 FT RANCHER', 'RANCHER II', 'NIGHT TRUCK', 'HE GREW BACK')[k]
        centred(d, 96, 29, title, font(34, 'impact'), YELLOW, 180)
        arts.append(im)
    for k, im in enumerate(arts):
        sheet.paste(im.resize((128, 256), Image.LANCZOS), (128 * (k % 4), 256 * (k // 4)))
    return sheet


def cell(k):
    u, v = (k % 4) / 4, (k // 4) / 4
    return [(u + 0.005, v + 0.248), (u + 0.245, v + 0.248), (u + 0.245, v + 0.002), (u + 0.005, v + 0.002)]


def spines():
    """A row of tapes seen from their narrow side, 1.6 m in the picture."""
    rng = np.random.default_rng(5)
    im = Image.new('RGB', (512, 128), (16, 14, 20))
    d = ImageDraw.Draw(im)
    x = 0
    while x < 512:
        w = int(rng.integers(9, 13))
        colour = [(178, 40, 36), (36, 70, 140), (224, 188, 64), (232, 228, 214), (30, 30, 34), (48, 112, 88), (120, 52, 118)][rng.integers(7)]
        d.rectangle((x + 1, 6, x + w - 1, 127), fill=colour)
        dark = sum(colour) > 420
        for y in range(30, 96, 7):
            d.line((x + 3, y, x + w - 3, y + int(rng.integers(0, 3))), fill=(30, 30, 30) if dark else (230, 230, 220))
        d.rectangle((x + 2, 104, x + w - 2, 118), fill=PAPER)
        x += w
    return worn(im, 6, 0.8)


def carpet():
    """The dark blue carpet with loops and crumbs of colour that such shops had."""
    rng = np.random.default_rng(8)
    im = Image.new('RGB', (256, 256), (38, 40, 78))
    d = ImageDraw.Draw(im)
    for _ in range(70):
        x, y = rng.integers(10, 236, 2)
        colour = [(196, 62, 118), (48, 156, 160), (222, 176, 52), (120, 92, 170)][rng.integers(4)]
        kind = rng.integers(3)
        if kind == 0:
            d.arc((x, y, x + 16, y + 16), int(rng.integers(0, 360)), int(rng.integers(0, 360)) + 200, fill=colour, width=3)
        elif kind == 1:
            d.polygon([(x, y + 12), (x + 7, y), (x + 14, y + 12)], outline=colour)
        else:
            d.line((x, y, x + 5, y + 6, x + 10, y, x + 15, y + 6), fill=colour, width=2)
    return worn(im, 9, 1.4)


def wall_paint():
    im = Image.new('RGB', (256, 256), (222, 208, 178))
    return worn(im, 10, 0.7)


def corduroy():
    im = Image.new('RGB', (64, 64), (190, 138, 52))
    d = ImageDraw.Draw(im)
    for x in range(0, 64, 4):
        d.line((x, 0, x, 63), fill=(172, 122, 46), width=1)
        d.line((x + 2, 0, x + 2, 63), fill=(202, 150, 62), width=1)
    return worn(im, 38, 1.2)


def film_strip():
    """A painted band of film around the top of the walls."""
    im = Image.new('RGB', (256, 64), (28, 24, 32))
    d = ImageDraw.Draw(im)
    for x in range(8, 256, 32):
        d.rectangle((x, 5, x + 15, 14), fill=(222, 208, 178))
        d.rectangle((x, 49, x + 15, 58), fill=(222, 208, 178))
    for x in range(0, 256, 64):
        d.rectangle((x + 4, 20, x + 59, 43), fill=(150, 60, 56))
    return worn(im, 11, 0.8)


def sign_outside():
    im = Image.new('RGB', (1024, 168), NAVY)
    d = ImageDraw.Draw(im)
    for x in range(14, 1010, 44):
        d.rectangle((x, 8, x + 22, 22), fill=CREAM)
        d.rectangle((x, 146, x + 22, 160), fill=CREAM)
    centred(d, 512, 70, 'DOUBLE FEATURE VIDEO', font(82, 'impact'), YELLOW, 940, stroke_width=4, stroke_fill=RED)
    centred(d, 512, 122, 'MOVIE RENTAL  \u00b7  MONSTERS', font(40, 'impact'), CREAM, 940)
    return worn(im, 12, 0.7)


def card(name, size, lines, ground=PAPER, border=None, seed=1, amount=0.5):
    im = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((6, 6, size[0] - 7, size[1] - 7), outline=border, width=5)
    for y, text, points, face, colour in lines:
        centred(d, size[0] / 2, y, text, font(points, face), colour, size[0] * 0.86)
    texture(name, worn(im, seed, amount))


def poster(k, lines):
    im = Image.new('RGB', (256, 384), (18, 12, 24))
    still = FILM[k] if k else FILM[0].crop((0, 0, FILM[0].width, FILM[0].height * 2 // 3))  # the first one has a title below
    im.paste(ImageOps.fit(still, (236, 260)), (10, 66))
    d = ImageDraw.Draw(im)
    for y, text, points, colour in lines:
        centred(d, 128, y, text, font(points, 'impact'), colour, 232)
    d.rectangle((2, 2, 253, 381), outline=(200, 170, 90), width=3)
    return worn(im, 20 + k, 0.5)


texture('dfv_covers', covers())
texture('dfv_spines', spines())
texture('dfv_carpet', carpet(), plain=True)
texture('dfv_wall', wall_paint(), plain=True)
texture('dfv_film', film_strip(), plain=True)
texture('dfv_cord', corduroy(), plain=True)
texture('dfv_sign', sign_outside())
texture('dfv_poster1', poster(1, [(32, 'THE 50 FOOT RANCHER', 40, YELLOW), (346, 'HE WANTS HIS LAND BACK', 24, CREAM)]))
texture('dfv_poster2', poster(2, [(32, 'NIGHT TRUCK', 46, (255, 120, 80)), (346, 'NOBODY IS DRIVING', 26, CREAM)]))
texture('dfv_poster3', poster(3, [(32, 'RANCHER II', 46, (170, 240, 120)), (346, 'THIS TIME IT IS HIS FENCE', 24, CREAM)]))
texture('dfv_poster4', poster(0, [(32, 'HE GREW BACK', 44, (255, 200, 90)), (346, 'DO NOT WATER HIM', 26, CREAM)]))
card('dfv_prices', (512, 384), [(48, 'RENTALS', 62, 'impact', RED), (118, 'Movies, 2 nights ....... $2.00', 30, 'cour', INK),
                                (164, 'New releases ............ $3.00', 30, 'cour', INK), (210, 'Kids ............................ $1.00', 30, 'cour', INK),
                                (256, 'Late, per day ............ $1.00', 30, 'cour', INK), (306, 'Membership card free', 30, 'arial', NAVY),
                                (346, 'Bring a driver\u2019s license', 26, 'arial', NAVY)], PAPER, NAVY, 30, 0.4)
card('dfv_deal', (256, 256), [(58, '2 FOR $3', 66, 'impact', RED), (128, 'Tue & Wed', 40, 'segoeprb', INK), (186, 'old releases', 34, 'segoepr', INK)], YELLOW, RED, 36)
card('dfv_picks', (256, 256), [(60, 'HAVE YOU', 44, 'impact', NAVY), (112, 'SEEN THIS?', 44, 'impact', NAVY), (180, 'Ask Bev.', 36, 'segoepr', INK)], PAPER, NAVY, 37)
card('dfv_rewind', (512, 192), [(66, 'BE KIND, REWIND', 58, 'impact', NAVY), (140, '50\u00a2 if you don\u2019t', 40, 'arialbd', RED)], YELLOW, NAVY, 31)
card('dfv_note', (256, 192), [(36, 'VCR ATE IT!', 34, 'segoeprb', RED), (78, "Sat. night's only copy.", 20, 'segoepr', INK),
                              (112, 'Winding it back.', 22, 'segoepr', INK), (156, 'DO NOT HELP.  - Bev', 22, 'segoeprb', INK)],
     (250, 242, 160), None, 32, 0.4)
card('dfv_open', (256, 256), [(56, 'OPEN', 74, 'impact', RED), (118, 'Mon - Sat  11 to 11', 26, 'arial', INK),
                              (156, 'Sunday  1 to 9', 26, 'arial', INK), (214, 'Returns: slot in the door', 20, 'arialbd', NAVY)], PAPER, NAVY, 33)
for name, words, colour in (('dfv_new', 'NEW RELEASES', RED), ('dfv_comedy', 'COMEDY', (40, 120, 90)), ('dfv_action', 'ACTION', (190, 100, 30)),
                            ('dfv_drama', 'DRAMA', (96, 60, 130)), ('dfv_thrill', 'THRILLERS', (120, 36, 40)), ('dfv_western', 'WESTERNS', (130, 80, 46)), ('dfv_family', 'FAMILY', (46, 100, 170))):
    card(name, (256, 64), [(33, words, 40, 'impact', PAPER)], colour, PAPER, 34, 0.5)
card('dfv_monsters', (512, 96), [(31, 'MONSTER FEATURES', 42, 'impact', (170, 240, 120)), (67, "Bev has seen them all. Twice.", 24, 'segoeprb', PAPER)],
     (30, 24, 40), (170, 240, 120), 35)


# ------------------------------------------------------------------------------------------------ the building
def open_the_building():
    """Cut the painted shop front of our unit out of the wall, and the room out of the solid collision."""
    parts = []
    for q in p.building.parts:
        q = cut.part(q, (-10.97, -0.05, -1.2), (-4.16, 0.05, HEAD + 0.015))
        parts.append(q)
    solid = cut.collision(p.building.collision, (WEST - 0.02, -0.4, F - 0.3), (EAST + 0.02, BACK, CEIL))
    solid.name, solid.model = p.building.collision.name, p.building.collision.model
    p.change_building(parts=parts, collision=solid)


open_the_building()
base = sets.Set(p, 'room', (0, 0, 0), -90, 0)  # its frame is the frame of the building
m = base.mesh
glass = sets.Set(p, 'glass', (0, 0, 0), -90, 0).mesh
sets.glass(p, 'a51_glass')


def box(low, high, texture=WHITE, colour=(255, 255, 255), solid=False, **options):
    m.box(low, high, texture, colour, solid=solid, **options)


def card_at(name, at, facing, width, height, tilt=0, frame=None, out=0.014):
    """A sign or paper flat on a wall. at: its middle, on the face of the wall."""
    n = np.array((facing[0], facing[1], 0.0))
    across = np.cross((0, 0, 1), n)
    a = math.radians(tilt)
    right = across * math.cos(a) + np.array((0, 0, 1)) * math.sin(a)
    up = np.array((0, 0, 1)) * math.cos(a) - across * math.sin(a)
    at = np.array(at, float)
    corners = lambda w, h, o: [at + n * o + right * x * w / 2 + up * z * h / 2 for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if frame:
        m.face(corners(width + 0.08, height + 0.08, out - 0.006), n, WHITE, frame)
    m.face(corners(width, height, out), n, name, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)


def flat(name, x, y, z, width, depth, turned=0):
    """A paper that lies flat. It reads upright for someone who stands south of it; turned: degrees counter-clockwise from that."""
    a = math.radians(turned)
    right, far = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    at = np.array((x, y, z), float)
    corners = [at + right * i * width / 2 + far * j * depth / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(corners, (0, 0, 1), name, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)


def upright(axis, at, low, high, facing, texture, colour=(255, 255, 255), tile=1.6):
    other = 1 - axis
    q = np.zeros((4, 3))
    q[:, axis] = at
    q[:, other] = (low[0], high[0], high[0], low[0])
    q[:, 2] = (low[1], low[1], high[1], high[1])
    n = np.zeros(3)
    n[axis] = facing
    m.face(q, n, texture, colour, tile)


# ------------------------------------------------------------------------------------------------ the shell
ALU = (188, 192, 196)
BAND = (F + 2.42, F + 2.66)


def walls():
    for axis, at, span, facing in ((0, WEST, (FRONT, BACK), 1), (0, EAST, (FRONT, BACK), -1), (1, BACK, (WEST, EAST), -1)):
        cuts = np.linspace(*span, max(2, math.ceil((span[1] - span[0]) / 2.4) + 1))
        for a, b in zip(cuts, cuts[1:]):
            upright(axis, at, (a, F), (b, F + 0.12), facing, WHITE, (60, 52, 66))
            upright(axis, at, (a, F + 0.12), (b, BAND[0]), facing, 'dfv_wall')
            upright(axis, at, (a, BAND[1]), (b, CEIL), facing, 'dfv_wall')
            q = np.zeros((4, 3))
            q[:, axis] = at
            q[:, 1 - axis] = (a, b, b, a)
            q[:, 2] = (BAND[0], BAND[0], BAND[1], BAND[1])
            n = np.zeros(3)
            n[axis] = facing
            m.face(q, n, 'dfv_film', uv=_along(q, n, 0.96, BAND[1] - BAND[0]))
    # The front, above the glass: only a narrow strip is left below the ceiling.
    upright(1, FRONT, (WEST, HEAD + 0.015), (EAST, CEIL), 1, 'dfv_wall')
    m.solid((WEST, FACE, HEAD), (EAST, FRONT, CEIL))
    m.solid((WEST - 0.1, FRONT, F), (WEST, BACK, CEIL))
    m.solid((EAST, FRONT, F), (EAST + 0.1, BACK, CEIL))
    m.solid((WEST, BACK, F), (EAST, BACK + 0.1, CEIL))


def _along(q, n, wide, high):
    across = np.cross((0, 0, 1), n)
    u = q @ across / wide
    v = (BAND[1] - q[:, 2]) / high
    return np.stack([u, v], 1)


def shop_front():
    """The new front, with the frames where the painting had them: three panes, the door with a light above it, one wide pane."""
    a, b = DOOR
    # The strip beside each pillar and the lintel, so that no slit is left.
    for x0, x1 in ((-10.97, -10.93), (-4.20, -4.16)):
        box((x0, FACE, F - 0.09), (x1, FRONT, HEAD + 0.05), WHITE, ALU, solid=True)
    box((-10.93, FACE, HEAD), (-4.20, FRONT, HEAD + 0.05), WHITE, ALU, solid=True)
    panes = [(-10.93, -9.47), (-9.47, -8.30), (-8.30, -7.14), (-6.03, -4.20)]
    for x0, x1 in panes:
        box((x0, FACE, F - 0.09), (x1, 0.11, F + 0.10), WHITE, ALU, solid=True)  # the curb
        for low, high in (((x0, 0.02, F + 0.10), (x0 + 0.025, 0.10, HEAD)), ((x1 - 0.025, 0.02, F + 0.10), (x1, 0.10, HEAD)),
                          ((x0 + 0.025, 0.02, F + 0.10), (x1 - 0.025, 0.10, F + 0.14)), ((x0 + 0.025, 0.02, HEAD - 0.04), (x1 - 0.025, 0.10, HEAD))):
            box(low, high, WHITE, ALU)
        glass.face([(x0 + 0.025, GLASS_Y, F + 0.14), (x1 - 0.025, GLASS_Y, F + 0.14), (x1 - 0.025, GLASS_Y, HEAD - 0.04),
                    (x0 + 0.025, GLASS_Y, HEAD - 0.04)], (0, -1, 0), 'a51_glass', (215, 232, 235), 2.0)
        m.solid((x0, 0.03, F), (x1, 0.09, HEAD))
    # The jambs of the door, its sill and the light above it.
    for x0, x1 in ((-7.14, a), (b, -6.03)):
        box((x0, FACE, F - 0.09), (x1, FRONT, HEAD), WHITE, ALU, solid=True)
    box((a, FACE, F + 2.07), (b, FRONT, F + 2.15), WHITE, ALU, solid=True)
    glass.face([(a, GLASS_Y, F + 2.15), (b, GLASS_Y, F + 2.15), (b, GLASS_Y, HEAD), (a, GLASS_Y, HEAD)], (0, -1, 0), 'a51_glass',
               (215, 232, 235), 2.0)
    m.solid((a, 0.03, F + 2.15), (b, 0.09, HEAD))
    m.face([(a, FACE, F), (b, FACE, F), (b, FRONT, F), (a, FRONT, F)], (0, 0, 1), STEEL, (170, 172, 176))
    m.face([(a, FACE, F - 0.09), (b, FACE, F - 0.09), (b, FACE, F), (a, FACE, F)], (0, -1, 0), STEEL, (150, 152, 156))
    # The hours, low on the glass by the pillar so that the counter stays in sight, with their paper back.
    cx, z, w = -4.52, F + 1.05, 0.34
    card_at('dfv_open', (cx, GLASS_Y - 0.004, z), (0, -1), w, w, out=0.004)
    m.face([(cx - w / 2, GLASS_Y - 0.007, z - w / 2), (cx + w / 2, GLASS_Y - 0.007, z - w / 2), (cx + w / 2, GLASS_Y - 0.007, z + w / 2),
            (cx - w / 2, GLASS_Y - 0.007, z + w / 2)], (0, 1, 0), WHITE, (226, 220, 204))


def floor_and_ceiling():
    xs, ys = np.linspace(WEST, EAST, 4), np.linspace(FRONT, BACK, 4)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            m.face([(a, c, F), (b, c, F), (b, d, F), (a, d, F)], (0, 0, 1), 'dfv_carpet', tile=1.3)
            m.face([(a, c, CEIL), (b, c, CEIL), (b, d, CEIL), (a, d, CEIL)], (0, 0, -1), WHITE, (186, 182, 176), 2.0)
    for x0, x1 in ((WEST, DOOR[0]), (DOOR[1], EAST)):
        m.face([(x0, FACE, F), (x1, FACE, F), (x1, FRONT, F), (x0, FRONT, F)], (0, 0, 1), STEEL, (150, 152, 156))
    m.solid((WEST, FACE, F - 0.1), (EAST, BACK, F))
    m.solid((WEST, FRONT, CEIL), (EAST, BACK, CEIL + 0.005))
    for x in (-9.2, -6.6):  # rows of fluorescent lamps
        for y in (1.6, 4.4):
            box((x - 0.19, y - 0.66, CEIL - 0.07), (x + 0.19, y + 0.66, CEIL), STEEL, (176, 180, 184), skip='zZ')
            m.face([(x - 0.19, y - 0.66, CEIL - 0.07), (x + 0.19, y - 0.66, CEIL - 0.07), (x + 0.19, y + 0.66, CEIL - 0.07),
                    (x - 0.19, y + 0.66, CEIL - 0.07)], (0, 0, -1), WHITE, (255, 252, 238), light=1.4)


# ------------------------------------------------------------------------------------------------ shelves and tapes
BLACKWOOD = (20, 17, 26)
RNG = np.random.default_rng(17)


def tape(at, along, out, k, high=0.265, wide=0.148, closed=False):
    """A box with its cover to the front. at: the middle of its lower edge, on its face. along: to the right for who looks."""
    at, along, out = (np.array(v, float) for v in (at, along, out))
    up = np.array((0, 0, 1.0))
    a, b = at - along * wide / 2, at + along * wide / 2
    m.face([a, b, b + up * high, a + up * high], out, 'dfv_covers', uv=cell(k), light=1.08)
    back = -out * 0.028
    for edge, side in ((a, -along), (b, along)):
        m.face([edge, edge + back, edge + back + up * high, edge + up * high], side, WHITE, (30, 28, 34))
    m.face([a + up * high, b + up * high, b + up * high + back, a + up * high + back], up, WHITE, (44, 40, 48))
    if closed:  # seen from behind as well
        m.face([b + back, a + back, a + back + up * high, b + back + up * high], -out, 'dfv_covers', uv=cell(k), light=1.0)


def shelf_run(start, along, out, length, kinds, rows=(0.19, 0.53, 0.87), seed=0):
    """Boards with boxes that show their covers. start: the left end at the floor on the front edge, seen from the front."""
    start, along, out = np.array(start, float), np.array(along, float), np.array(out, float)
    count = int((length - 0.06) / 0.172)
    step = (length - 0.06) / count
    for row, z in enumerate(rows):
        lo = start + (0, 0, z - 0.03) - out * 0.14
        hi = start + along * length + (0, 0, z)
        box(np.minimum(lo, hi), np.maximum(lo, hi), WHITE, BLACKWOOD)
        for i in range(count):
            if RNG.random() < 0.07:
                continue  # rented out
            k = kinds[(i // 2 + row) % len(kinds)]
            at = start + along * (0.03 + step * (i + 0.5)) - out * 0.035 + (0, 0, z)
            tape(at, along, out, k)


def gondola(x, y0, y1, name_west, name_east, kinds_west, kinds_east):
    """A free-standing rack with tapes on both sides."""
    box((x - 0.04, y0, F), (x + 0.04, y1, F + 1.30), WHITE, BLACKWOOD)
    for y in (y0, y1 - 0.04):
        box((x - 0.24, y, F), (x + 0.24, y + 0.04, F + 1.32), WHITE, (104, 26, 34))
    box((x - 0.19, y0 + 0.04, F), (x + 0.19, y1 - 0.04, F + 0.14), WHITE, BLACKWOOD)
    shelf_run((x - 0.21, y1 - 0.04, F), (0, -1, 0), (-1, 0, 0), y1 - y0 - 0.08, kinds_west)
    shelf_run((x + 0.21, y0 + 0.04, F), (0, 1, 0), (1, 0, 0), y1 - y0 - 0.08, kinds_east)
    # The name of the rack, on a board above it that reads from both sides.
    mid = (y0 + y1) / 2
    for dy in (-0.3, 0.3):
        box((x - 0.012, mid + dy - 0.012, F + 1.30), (x + 0.012, mid + dy + 0.012, F + 1.45), STEEL)
    box((x - 0.01, mid - 0.4, F + 1.45), (x + 0.01, mid + 0.4, F + 1.66), WHITE, BLACKWOOD, skip='xX')
    card_at(name_west, (x - 0.01, mid, F + 1.555), (-1, 0), 0.8, 0.2, out=0.002)
    card_at(name_east, (x + 0.01, mid, F + 1.555), (1, 0), 0.8, 0.2, out=0.002)
    card_at('dfv_deal', (x, y0, F + 0.93), (0, -1), 0.40, 0.40, tilt=2, out=0.004)
    card_at('dfv_picks', (x, y1, F + 0.93), (0, 1), 0.40, 0.40, tilt=-2, out=0.004)
    m.solid((x - 0.24, y0, F), (x + 0.24, y1, F + 1.32))


def wall_shelves():
    # West wall, from the window to the corner: faces to the east.
    x = WEST
    for y0, y1, sign, kinds in ((0.75, 2.55, 'dfv_western', (1, 7, 9, 11)), (2.65, 4.45, 'dfv_family', (10, 6, 0, 4))):
        shelf_run((x + 0.2, y0, F), (0, 1, 0), (1, 0, 0), y1 - y0, kinds, rows=(0.19, 0.51, 0.83, 1.15))
        for y in (y0 - 0.03, y1):
            box((x, y, F), (x + 0.2, y + 0.03, F + 1.50), WHITE, BLACKWOOD)
        box((x, y0, F + 1.46), (x + 0.2, y1, F + 1.50), WHITE, BLACKWOOD)
        box((x, y0, F), (x + 0.2, y1, F + 0.16), WHITE, BLACKWOOD)
        box((x, y0, F + 0.16), (x + 0.015, y1, F + 1.46), WHITE, (72, 42, 46), skip='x')
        card_at(sign, (x, (y0 + y1) / 2, F + 1.72), (1, 0), 1.2, 0.3)
        m.solid((x, y0 - 0.03, F), (x + 0.2, y1 + 0.03, F + 1.50))
    # The north wall on the left: her monsters, faces to the south.
    y = BACK
    x0, x1 = -10.62, -7.55
    shelf_run((x0, y - 0.2, F), (1, 0, 0), (0, -1, 0), x1 - x0, (12, 13, 14, 15, 5, 2), rows=(0.19, 0.51, 0.83, 1.15))
    for x in (x0 - 0.03, x1):
        box((x, y - 0.2, F), (x + 0.03, y, F + 1.50), WHITE, BLACKWOOD)
    box((x0, y - 0.2, F + 1.46), (x1, y, F + 1.50), WHITE, BLACKWOOD)
    box((x0, y - 0.015, F + 0.16), (x1, y, F + 1.46), WHITE, (72, 42, 46), skip='Y')
    box((x0, y - 0.2, F), (x1, y, F + 0.16), WHITE, BLACKWOOD)
    card_at('dfv_monsters', ((x0 + x1) / 2, y, F + 1.90), (0, -1), 2.2, 0.42)
    m.solid((x0 - 0.03, y - 0.2, F), (x1 + 0.03, y, F + 1.50))
    # Rows of old stock above, seen from their narrow side.
    for x0_, y0_, x1_, y1_, facing in ((WEST, 4.75, WEST + 0.17, 5.95, (1, 0)),):
        box((x0_, y0_, F + 1.02), (x1_, y1_, F + 1.05), WHITE, BLACKWOOD)
        for z in (F + 1.05, F + 1.40):
            box((x0_, y0_, z - 0.03), (x1_, y1_, z), WHITE, BLACKWOOD)
            m.face([(x1_ - 0.02, y0_ + 0.03, z), (x1_ - 0.02, y1_ - 0.03, z), (x1_ - 0.02, y1_ - 0.03, z + 0.2), (x1_ - 0.02, y0_ + 0.03, z + 0.2)],
                   (1, 0, 0), 'dfv_spines', uv=[(0, 1), (0.72, 1), (0.72, 0), (0, 0)])
        m.solid((x0_, y0_, F + 1.0), (x1_, y1_, F + 1.65))


def window_displays():
    """A low stand in the wide window with the new releases, faces to the street."""
    x0, x1 = -5.55, -4.30
    box((x0, 0.22, F), (x1, 0.55, F + 0.40), WHITE, (104, 26, 34), solid=True)
    for i, k in enumerate((3, 0, 6, 8, 5, 2)):
        tape((x0 + 0.12 + i * 0.2, 0.30, F + 0.40), (1, 0, 0), (0, -1, 0), k, 0.24, 0.14, closed=True)
    card_at('dfv_new', ((x0 + x1) / 2, 0.22, F + 0.26), (0, -1), 0.9, 0.22, out=0.003)


# ------------------------------------------------------------------------------------------------ the counter
COUNTER_AT = (-5.15, 2.55)     # the middle of the edge where Bev stands
TOP = F + 1.04


def desk():
    sets.counter(p, (*COUNTER_AT, F), 180, width=2.0, style='slats', front_colour=(196, 92, 80), top=WOOD, top_colour=(116, 104, 120),
                 items=(), seed=3)


def mess(till_y):
    """What went wrong today, at the end of the counter without the till: the tape, the pencil in its wheel, the note."""
    y = 1.95 if till_y > COUNTER_AT[1] else 3.15
    x = -5.45
    # The cassette, open side up, with its two wheels.
    box((x - 0.06, y - 0.1, TOP), (x + 0.06, y + 0.1, TOP + 0.028), WHITE, (36, 34, 40))
    for dy in (-0.048, 0.048):
        m.rod((x, y + dy, TOP + 0.028), (x, y + dy, TOP + 0.034), 0.030, WHITE, (210, 208, 200), sides=10)
    m.rod((x, y - 0.048, TOP + 0.02), (x + 0.02, y - 0.06, TOP + 0.17), 0.006, WHITE, (240, 190, 40), sides=6)
    # Brown tape in loops over the counter and down its front.
    points = [(x - 0.02, y + 0.1), (x - 0.13, y + 0.2), (x + 0.02, y + 0.3), (x - 0.19, y + 0.33), (x - 0.1, y + 0.12),
              (x - 0.24, y + 0.02), (x - 0.08, y - 0.1), (x - 0.29, y - 0.18), (x - 0.37, y - 0.05), (-5.845, y + 0.03)]
    for i, (a, b) in enumerate(zip(points, points[1:])):
        d = np.array((b[0] - a[0], b[1] - a[1], 0.0))
        side = np.cross((0, 0, 1), d / np.linalg.norm(d)) * 0.005
        z = TOP + 0.003 + 0.0004 * i
        a3, b3 = np.array((*a, z)), np.array((*b, z))
        m.face([a3 - side, b3 - side, b3 + side, a3 + side], (0, 0, 1), WHITE, (84, 36, 10))
    box((-5.852, y + 0.019, TOP - 0.42), (-5.845, y + 0.041, TOP), WHITE, (84, 36, 10))
    box((-5.852, y + 0.10, TOP - 0.30), (-5.845, y + 0.122, TOP), WHITE, (84, 36, 10))
    box((-5.852, y + 0.041, TOP - 0.42), (-5.845, y + 0.10, TOP - 0.40), WHITE, (84, 36, 10))
    # The note stands on the front of the counter.
    card_at('dfv_note', (-5.790, y - 0.22, F + 0.74), (-1, 0), 0.32, 0.24, tilt=-5, out=0.004)
    # The VCR with its lid off.
    vx, vy = -5.42, y + (0.42 if y < 2.5 else -0.42)
    box((vx - 0.17, vy - 0.19, TOP), (vx + 0.17, vy + 0.19, TOP + 0.085), STEEL, (84, 84, 92), skip='Z')
    m.face([(vx - 0.16, vy - 0.18, TOP + 0.02), (vx + 0.16, vy - 0.18, TOP + 0.02), (vx + 0.16, vy + 0.18, TOP + 0.02), (vx - 0.16, vy + 0.18, TOP + 0.02)],
           (0, 0, 1), WHITE, (50, 92, 66))
    # The inner side of the open case.
    for (x0, y0, x1, y1), normal in (((-0.17, -0.19, -0.17, 0.19), (1, 0, 0)), ((0.17, -0.19, 0.17, 0.19), (-1, 0, 0)),
                                     ((-0.17, -0.19, 0.17, -0.19), (0, 1, 0)), ((-0.17, 0.19, 0.17, 0.19), (0, -1, 0))):
        m.face([(vx + x0, vy + y0, TOP + 0.02), (vx + x1, vy + y1, TOP + 0.02), (vx + x1, vy + y1, TOP + 0.085), (vx + x0, vy + y0, TOP + 0.085)],
               normal, STEEL, (64, 64, 72))
    for dx, dy in ((-0.06, -0.06), (0.07, 0.05)):
        m.rod((vx + dx, vy + dy, TOP + 0.02), (vx + dx, vy + dy, TOP + 0.06), 0.035, STEEL, (200, 200, 205), sides=10)


def behind_counter():
    x = EAST
    card_at('dfv_prices', (x, 2.55, F + 1.83), (-1, 0), 1.05, 0.79, frame=(104, 26, 34))
    card_at('dfv_poster3', (x, 1.05, F + 1.62), (-1, 0), 0.62, 0.93, frame=(40, 34, 46))
    card_at('dfv_rewind', (x, 3.72, F + 1.62), (-1, 0), 0.78, 0.29, tilt=-2)
    # Returned tapes wait in a row on a board behind her.
    box((x - 0.14, 1.75, F + 1.17), (x, 3.35, F + 1.20), WHITE, BLACKWOOD, solid=True)
    m.face([(x - 0.1, 3.3, F + 1.20), (x - 0.1, 2.1, F + 1.20), (x - 0.1, 2.1, F + 1.38), (x - 0.1, 3.3, F + 1.38)], (-1, 0, 0), 'dfv_spines',
           uv=[(0, 1), (0.75, 1), (0.75, 0), (0, 0)])
    m.face([(x - 0.1, 3.3, F + 1.38), (x - 0.1, 2.1, F + 1.38), (x, 2.1, F + 1.38), (x, 3.3, F + 1.38)], (0, 0, 1), WHITE, (40, 36, 44))
    # A round clock.
    for r, colour, out in ((0.19, (40, 34, 46), 0.01), (0.16, (240, 236, 224), 0.016)):
        ring = [(x - out, 4.35 + r * math.cos(t), F + 2.12 + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]]
        m.face(ring, (-1, 0, 0), WHITE, colour)
    for dy, dz, w in ((0.0, 0.11, 0.008), (0.075, -0.03, 0.012)):  # twenty to four
        a, b = np.array((x - 0.02, 4.35, F + 2.12)), np.array((x - 0.02, 4.35 - dy, F + 2.12 + dz))
        side = np.cross((1, 0, 0), b - a) / np.linalg.norm(b - a) * w
        m.face([a - side, b - side, b + side, a + side], (-1, 0, 0), WHITE, (30, 28, 34))


# ------------------------------------------------------------------------------------------------ the monster corner
SOFA = (-7.05, -6.40, 4.55, 5.85)     # back, front, south, north
SOFA_MID = (SOFA[2] + SOFA[3]) / 2
TVX = -4.66
SEAT = 0.42


def sofa():
    x0, x1, y0, y1 = SOFA
    fabric, tone = 'dfv_cord', (255, 255, 255)
    name = fabric
    box((x0, y0, F + 0.08), (x1, y1, F + 0.30), name, tone, tile=0.7)
    for y in (y0 + 0.14, SOFA_MID):
        box((x0 + 0.2, y + 0.004, F + 0.30), (x1 + 0.03, y + 0.506, F + SEAT), name, (255, 255, 255), tile=0.7)
    box((x0, y0 + 0.14, F + 0.30), (x0 + 0.2, y1 - 0.14, F + 0.90), name, tone, tile=0.7)
    for y in (y0, y1 - 0.14):
        box((x0, y, F + 0.30), (x1 - 0.02, y + 0.14, F + 0.62), name, (204, 196, 190), tile=0.7)
    for y in (y0 + 0.16, SOFA_MID + 0.02):  # back cushions, and a throw over one arm
        box((x0 + 0.2, y, F + SEAT), (x0 + 0.32, y + 0.47, F + 0.80), name, (255, 255, 255), tile=0.7)
    box((x0 + 0.2, y0 - 0.008, F + 0.34), (x0 + 0.48, y0 + 0.148, F + 0.628), name, (90, 170, 176), tile=0.3)
    for x in (x0 + 0.03, x1 - 0.09):
        for y in (y0 + 0.03, y1 - 0.09):
            box((x, y, F), (x + 0.06, y + 0.06, F + 0.08), WHITE, (40, 32, 30))
    m.solid((x0, y0, F), (x1, y1, F + SEAT))
    m.solid((x0, y0, F), (x0 + 0.2, y1, F + 0.9))
    # A small table with the popcorn.
    tx0, tx1, ty0, ty1 = -5.95, -5.55, SOFA_MID - 0.32, SOFA_MID + 0.32
    box((tx0, ty0, F + 0.38), (tx1, ty1, F + 0.42), WOOD, (150, 112, 86))
    for x in (tx0 + 0.02, tx1 - 0.06):
        for y in (ty0 + 0.02, ty1 - 0.06):
            box((x, y, F), (x + 0.04, y + 0.04, F + 0.38), WOOD, (120, 88, 66), skip='zZ')
    m.solid((tx0, ty0, F), (tx1, ty1, F + 0.42))
    cx, cy = -5.75, SOFA_MID + 0.12
    m.rod((cx, cy, F + 0.42), (cx, cy, F + 0.53), 0.075, WHITE, (190, 52, 46), sides=10, end_radius=0.12, caps=False, inside=True)
    for dx, dy, dz in ((0, 0, 0), (0.05, 0.03, -0.01), (-0.05, 0.02, -0.012), (0.01, -0.05, -0.008), (-0.03, -0.03, 0.012), (0.03, 0.0, 0.015)):
        m.box((cx + dx - 0.025, cy + dy - 0.025, F + 0.5 + dz), (cx + dx + 0.025, cy + dy + 0.025, F + 0.545 + dz), WHITE, (252, 232, 170))
    tape((-5.75, SOFA_MID - 0.18, F + 0.42), (0, -1, 0), (-1, 0, 0), 12, 0.2, 0.115, closed=True)


def television():
    y = SOFA_MID
    # The stand with the VCR of the corner.
    box((TVX - 0.03, y - 0.45, F + 0.46), (EAST, y + 0.45, F + 0.50), WOOD, (120, 90, 70))
    for yy in (y - 0.45, y + 0.41):
        box((TVX - 0.03, yy, F), (EAST, yy + 0.04, F + 0.46), WOOD, (120, 90, 70))
    box((TVX, y - 0.41, F + 0.14), (EAST - 0.02, y + 0.41, F + 0.17), WOOD, (120, 90, 70))
    box((TVX + 0.04, y - 0.22, F + 0.17), (EAST - 0.06, y + 0.22, F + 0.26), STEEL, (50, 50, 58))
    box((TVX + 0.035, y - 0.1, F + 0.21), (TVX + 0.04, y - 0.02, F + 0.23), WHITE, (90, 255, 120), light=1.4)
    # The set: a deep box with a wood front and two knobs beside the screen.
    box((TVX, y - 0.40, F + 0.50), (EAST - 0.02, y + 0.40, F + 1.10), WOOD, (96, 66, 50))
    box((TVX - 0.006, y - 0.28, F + 0.56), (TVX, y + 0.36, F + 1.04), WHITE, (20, 18, 24), skip='X')
    for z in (0.95, 0.84):
        m.rod((TVX, y - 0.34, F + z), (TVX - 0.03, y - 0.34, F + z), 0.028, STEEL, (190, 186, 170), sides=8)
    for k in range(5):
        box((TVX - 0.004, y - 0.375, F + 0.58 + k * 0.035), (TVX, y - 0.305, F + 0.595 + k * 0.035), WHITE, (40, 30, 26), skip='X')
    m.solid((TVX - 0.03, y - 0.45, F), (EAST, y + 0.45, F + 1.10))
    card_at('dfv_poster1', (EAST, y, F + 1.78), (-1, 0), 0.66, 0.99, frame=(40, 34, 46))
    card_at('dfv_poster2', (-6.55, BACK, F + 1.62), (0, -1), 0.62, 0.93, frame=(40, 34, 46))
    card_at('dfv_poster4', (-5.25, BACK, F + 1.62), (0, -1), 0.62, 0.93, frame=(40, 34, 46))


def screen():
    """The glass of the set is a model of its own, so that the film can play on it."""
    s = sets.Set(p, 'screen', (0, 0, 0), -90, 0)
    y = SOFA_MID
    x = TVX - 0.012
    s.mesh.face([(x, y + 0.33, F + 0.59), (x, y - 0.21, F + 0.59), (x, y - 0.21, F + 1.01), (x, y + 0.33, F + 1.01)], (-1, 0, 0), 'dfv_screen',
                uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.45)
    return p.make([s.mesh.part()], (0, 0, 0))


texture('dfv_screen', FILM[0], plain=True)

walls()
floor_and_ceiling()
shop_front()
gondola(-9.17, 1.45, 3.85, 'dfv_comedy', 'dfv_drama', (4, 9, 10), (8, 0, 10))
gondola(-7.77, 1.45, 3.85, 'dfv_thrill', 'dfv_action', (8, 2, 10), (0, 6, 11))
wall_shelves()
window_displays()
behind_counter()
sofa()
television()
desk()
till = next(t for t in p.room if t.number == 2369)
mess(float(p.building.local(till.position)[1]))
m.make()
glass.make(glass=True)
TV = screen()
film.show(p, TV, list(zip(FILM, (5, 4, 4, 4))), light=(TVX - 0.6, SOFA_MID, F + 0.9), reach=4)

# The name on the sign band of the strip, where the hairdresser and the tattoo studio have theirs.
name = sets.Set(p, 'sign', (0, 0, 0), -90, 0)
name.mesh.box((-10.0, -0.44, 2.00), (-5.1, -0.375, 2.80), WHITE, (40, 40, 52), skip='Y')
name.mesh.face([(-9.96, -0.446, 2.02), (-5.14, -0.446, 2.02), (-5.14, -0.446, 2.78), (-9.96, -0.446, 2.78)], (0, -1, 0), 'dfv_sign',
               uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.1)
p.wall_sign([name.mesh.part()], (0, 0, 0))

front_door = p.door('shop_narrow', HINGE, 0)
for x0, x1 in ((-10.93, -7.14), (-6.03, -4.20)):
    p.opening((x0, FACE, F + 0.10), (x1, FRONT, HEAD))
p.opening((DOOR[0], FACE, F - 0.05), (DOOR[1], FRONT, F + 2.07))
p.opening((DOOR[0], FACE, F + 2.15), (DOOR[1], FRONT, HEAD))


# ------------------------------------------------------------------------------------------------ people
def at(x, y, z=F + 1.0):
    return '%.2f,%.2f,%.2f' % tuple(p.world((x, y, z))[0])


def heading(x, y):
    d = p.world((x, y, 0))[0] - p.world((0, 0, 0))[0]
    return round(math.degrees(math.atan2(-d[0], d[1])) % 360)


till_y = float(p.building.local(till.position)[1])
BEV_Y = 1.95 if till_y > COUNTER_AT[1] else 3.15
# (model, x, y, height over a standing person, way they look, animation, what they do)
CROWD = [(56, -4.72, BEV_Y, 0.0, (-1, 0), 'INT_SHOP, shop_loop', 'Bev, behind the counter, winding the tape back'),
         (217, SOFA[0] + 0.34, SOFA_MID + 0.3, -0.08, (1, 0), 'INT_HOUSE, LOU_Loop', 'a regular on the sofa who watches the rancher'),
         (23, -10.2, 3.55, 0.0, (-1, 0), 'COP_AMBIENT, Coplook_think', 'a young man who cannot choose a western')]
# An occluder of the game stands in the strip and would hide the room.
p.map_lines.append('NoOccluder=2072.22, 2130.84, 3.76779')
p.explain('pierwin08b_law is still painted glass', 'it is the painted boards of the sign band over the whole strip, and not a window')
p.ini = '''[Indoor.DoubleFeatureLV]
Box=%s, %s
Sky=4
Windows=1
''' % (at(WEST, FACE, F - 0.5), at(EAST, BACK, CEIL + 0.1))
p.ini += '\n[Crowd.DoubleFeatureLV]\nCenter=%s\n' % at(-7.6, 3.0) + ''.join(
    'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, c[0], at(c[1], c[2], F + 1 + c[3]), heading(*c[4]), i + 1, c[5]) for i, c in enumerate(CROWD))

# Visitors from the street. They come along the front of the strip, from where the room cannot see them.
NODES = [(-6.6, -1.6), (-6.6, 1.15), (-6.6, 2.3), (-6.65, 4.3), (-8.5, 4.6), (-8.48, 2.7), (-8.5, 1.05), (-10.15, 1.05), (-9.9, 4.9)]
LINKS = '1-2,2-3,3-4,4-5,5-6,6-7,2-7,7-8,5-9'
SPOTS = [(9, (0, 1)), (6, (-1, 0)), (8, (-1, 0)), (3, (1, 0))]  # the monsters, the comedies, the westerns, the counter
EXITS = [(-24.0, -1.6), (9.5, -1.6)]
p.ini += '''
[Shop.DoubleFeatureLV]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,55
Outside=1
%s
%s
Links=%s
%s
''' % (at(-7.6, 3.0), '\n'.join('Exit%d=%s' % (i + 1, at(*q)) for i, q in enumerate(EXITS)),
       '\n'.join('Node%d=%s' % (i + 1, at(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)))


# ------------------------------------------------------------------------------------------------ what must work
floor = F + 0.6
p.street = p.world((-6.6, -3.5, floor))[0]
p.goals = {name: p.world((*q, floor))[0] for name, q in {
    'inside the door': (-6.6, 1.15), 'at the counter': (-6.3, 2.5), 'behind the counter': (-4.7, 2.5), 'the westerns': (-10.15, 1.6),
    'the family films': (-10.15, 3.6), 'the monster shelf': (-9.0, 5.5), 'between the racks': (-8.48, 2.6), 'the sofa': (-6.0, 4.3),
    'the television': (-5.2, 4.3)}.items()}
EYES = [p.world((x, y, F + 1.65))[0] for x, y in ((-6.6, 0.8), (-8.0, 0.7), (-5.0, 0.8), (-10.3, 1.0), (-8.48, 2.6), (-10.2, 4.2),
                                                  (-9.0, 5.4), (-6.8, 4.2), (-4.7, 4.2), (-4.7, 2.5), (-6.3, 3.0), (-10.5, 6.0))]


def look(eye, target, size=(1600, 1000), fov=75, **kw):
    return scene.picture(kw.pop('things', p.things()), p.world(eye)[0], p.world(target)[0], size, fov, **kw)


def at_night(thing):
    other = copy.copy(thing)
    other.parts = [copy.copy(part) for part in thing.parts]
    for part in other.parts:
        if part.night is not None:
            part.day = part.night
    return other


VIEWS = {'street': ((-6.0, -9.0, F + 2.0), (-7.6, 0.0, F + 1.9), 70),
         'street_close': ((-4.6, -2.8, F + 1.7), (-8.6, 2.0, F + 1.0), 80),
         'entry': ((-6.3, 0.45, F + 1.9), (-8.6, 4.6, F + 0.7), 90),
         'counter': ((-8.6, 0.6, F + 1.9), (-4.6, 3.2, F + 1.0), 80),
         'counter_front': ((-7.2, 2.5, F + 1.7), (-4.4, 2.5, F + 1.2), 75),
         'bev_side': ((-4.45, 4.4, F + 2.1), (-5.6, 1.9, F + 0.9), 80),
         'corner': ((-8.0, 3.7, F + 1.9), (-4.6, 5.9, F + 0.8), 85),
         'sofa_from_set': ((-4.4, 4.3, F + 1.9), (-7.2, 5.5, F + 0.6), 80),
         'monsters': ((-7.3, 4.0, F + 1.7), (-9.8, 6.4, F + 1.1), 85),
         'westerns': ((-9.6, 0.5, F + 1.8), (-10.9, 3.6, F + 0.8), 80),
         'racks': ((-8.45, 0.5, F + 2.2), (-8.55, 4.0, F + 0.6), 80),
         'from_back': ((-10.5, 6.0, F + 2.4), (-5.8, 0.8, F + 0.8), 85)}


def views():
    folder = p.save()
    for name, (eye, target, fov) in VIEWS.items():
        look(eye, target, fov=fov).save(os.path.join(folder, 'view_%s.png' % name))
    sheet = Image.new('RGB', (1600, 900))
    sheet.paste(look(*VIEWS['entry'][:2], (1066, 600), 90), (0, 0))
    sheet.paste(look(*VIEWS['street'][:2], (534, 300), 70), (1066, 0))
    sheet.paste(look(*VIEWS['counter'][:2], (534, 300), 80), (1066, 300))
    sheet.paste(look(*VIEWS['corner'][:2], (534, 300), 85), (0, 600))
    sheet.paste(look(*VIEWS['monsters'][:2], (532, 300), 85), (534, 600))
    sheet.paste(look((-7.6, 3.29, F + 8.5), (-7.6, 3.3, F), (534, 300), 68, cut=p.world((0, 0, F + 2.4))[0][2]), (1066, 600))
    sheet.save(os.path.join(folder, 'progress.png'))
    look((-7.6, 3.29, F + 8.5), (-7.6, 3.3, F), (1600, 1000), 52, cut=p.world((0, 0, F + 2.4))[0][2]).save(os.path.join(folder, 'view_above.png'))
    look((-7.6, 3.29, F + 8.5), (-7.6, 3.3, F), (1600, 1000), 52, cut=p.world((0, 0, F + 1.3))[0][2], collision=True).save(
        os.path.join(folder, 'view_collision.png'))
    look((-6.6, -0.6, F + 6.0), (-6.6, 0.4, F), (1000, 800), 45, cut=p.world((0, 0, F + 1.9))[0][2], swings=p).save(
        os.path.join(folder, 'view_door.png'))
    dark = [at_night(t) for t in p.things()]
    night = Image.new('RGB', (1600, 500))
    night.paste(look(*VIEWS['street'][:2], (800, 500), 70, things=dark), (0, 0))
    night.paste(look(*VIEWS['entry'][:2], (800, 500), 90, things=dark), (800, 0))
    night.save(os.path.join(folder, 'night.png'))


if __name__ == '__main__':
    for t in p.things():
        for part in t.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(t.archive, material['texture'])
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    for model, x, y, up, towards, anim, what in CROWD:
        print('ped %d at %s heading %d, %s: %s' % (model, at(x, y, F + 1 + up), heading(*towards), anim, what))
    print('zone:', p.zone_text())
    if '--noviews' not in sys.argv:
        views()
        print(p.save())
