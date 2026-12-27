"""The cinema of Angel Pine, which nobody could enter. It has no room in the game, so the room is our own.

A foyer at the front with the ticket and snack counter, a passage, a hall with 48 seats and a screen, and a projection room with
a 35 mm projector behind the back wall of the hall. The
front doors are where the painted doors were, the emergency exit is the painted double door in the parking lot."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import film
import pictures
import scene
from place import Place
import sets

p = Place('CinemaAngelPine', 'cw2_cinemablock', (-2140, -2438), 12460)
B = p.building
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))


def local(*q):
    return p.world(q)[0]


# Frame of the building: x along the front, y from the back (-) to the front (+). The floor of all rooms is at F.
F = 0.08
HALL = (-3.58, -6.38, 13.22, 2.40)   # x0, y0, x1, y1, with the projection room
WALL_X, WALL_T = 11.22, 0.12         # the back wall of the seats. The projection room is behind it.
BOOTH_H, BOOTH_Y0 = 3.0, -3.3        # its ceiling, and its south wall: behind that is a space that nobody needs
STAFF_DOOR = (0.55, 1.44, 0.0, 2.13)  # y, y, z, z of the door into the projection room
PORTS = ((-2.25, -1.75, 1.90, 2.35), (-1.20, -0.70, 1.90, 2.35))  # its windows: for the beam, and for the man who watches
FOYER = (-0.20, 2.60, 9.40, 6.25)
PASSAGE = (9.60, 2.60, 11.30, 6.25)
HALL_H, FOYER_H, PASSAGE_H = 4.2, 3.1, 2.7
FOYER_WAY = (3.40, 4.90, 0.0, 2.35)     # y, y, z, z of the doorway from the foyer into the passage
HALL_WAY = (9.75, 11.15, 0.0, 2.35)     # x, x, z, z of the doorway from the passage into the hall
# The front: two painted double doors in a recess (y 6.41), with the glass ticket booth between them (out to y 7).
RECESS_Y = 6.41
FRONTS = ((0.53, 2.80), (4.36, 6.67))   # the painted door frames
DOOR_WIDE, DOOR_HIGH = 1.84, F + 2.05   # the openings of two leaves of 0.95 m
BOOTH = (2.88, 4.28)
BOOTH_FACE = ((2.88, 6.41), (3.17, 6.98), (3.99, 6.98), (4.28, 6.41))
SILL_BOOTH, TOP_BOOTH = 0.82, 2.69
BACK = (6.20, 8.04)                     # the emergency exit, in the painted double door of 6.12..8.12
BACK_Y = -6.61

# ---------------------------------------------------------------------------------------------------- textures
for name, archive in (('mp_motel_carpet1', 'carter_block_2'), ('mp_apt1_woodpanel', 'contachou1_lae2'), ('ah_wpaper3', 'sfhsmedium1'),
                      ('mp_gs_woodpanel1', 'carter_block_2'), ('mp_apt1_ceiling', 'rybath'),
                      ('strip_curtain', 'lee_strip2'), ('cj_sheetmetal', 'genintint711_1'),
                      ('gun_ceiling3', 'genintint711_1'), ('cj_sweets', 'cj_commercial'), ('a51_glass', 'a51_alpha'),
                      ('gb_good men', 'cw2_cinemablockcs_t'), ('gb_last of mullets', 'cw2_cinemablockcs_t'),
                      ('cj_black_metal', 'cj_till_break'), ('filmstrip01_64', 'lwbldstuff03'),
                      ('sign_notice', 'mafcas_signs')):
    p.texture(name, like=(archive, name))
sets.glass(p)  # clear glass, not the wavy one of the game
CARPET, WOODWALL, DAMASK, PANEL, CEIL = 'mp_motel_carpet1', 'mp_apt1_woodpanel', 'ah_wpaper3', 'mp_gs_woodpanel1', 'mp_apt1_ceiling'
VELVET, STEEL, BLACK = 'strip_curtain', 'cj_sheetmetal', 'cj_black_metal'


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


CREAM, RED, INK, GOLD = (232, 222, 194), (138, 30, 26), (38, 32, 28), (214, 172, 84)


def sign(name, size, background, texts, border=None, face='arialbd', worn=True):
    """texts: (y as a share of the height, text, letter height as a share, colour)."""
    w, h = size
    rng = np.random.default_rng(len(name) + w)
    a = np.tile(np.array(background, float), (h, w, 1))
    if worn:
        stain = np.asarray(Image.fromarray(rng.integers(90, 165, (7, 9), np.uint8)).resize((w, h), Image.BICUBIC), float)
        a += ((stain - 128) * 0.18)[..., None] + rng.normal(0, 3, (h, w, 1))
    picture = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(picture)
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=max(3, h // 40))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while d.textlength(text, font=font(s, face)) > w * 0.86:
            s -= 1
        left, top, right, bottom = d.textbbox((w / 2, y * h), text, font=font(s, face), anchor='mm')
        assert left >= w * 0.05 and right <= w * 0.95 and top >= h * 0.04 and bottom <= h * 0.96, (name, text, 'runs over the border')
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, picture)


sign('cn_menu', (512, 256), (34, 30, 28), [(0.15, 'TICKETS & SNACKS', .15, GOLD), (0.36, 'ADMISSION ............ $4', .11, CREAM),
     (0.50, 'CHILDREN ............. $2', .11, CREAM), (0.64, 'CANDY or POPCORN .... 75c', .11, CREAM),
     (0.78, 'SPRUNK or eCOLA .. 50c', .11, CREAM)], border=GOLD)
sign('cn_tonight', (512, 128), CREAM, [(0.32, 'TONITE: CHUFFED TO BITS', .34, RED), (0.72, 'Horror special. Over 17 only.', .24, INK)], border=RED)
sign('cn_hen', (256, 128), (236, 228, 170), [(0.3, 'To the man who', .22, INK), (0.53, 'brought his hen:', .22, INK), (0.78, 'NO.', .26, INK)],
     face='Inkfree')
sign('cn_booth', (256, 128), (238, 234, 220), [(0.3, 'Box office closed.', .24, INK), (0.55, 'Pay inside at the', .2, INK),
     (0.76, 'snack counter.', .2, INK)], face='Inkfree')
sign('cn_price', (256, 128), RED, [(0.33, 'ADMISSION $4', .32, CREAM), (0.72, 'CHILDREN $2', .24, CREAM)], border=CREAM)
sign('cn_screen1', (256, 64), (40, 24, 20), [(0.52, 'THEATER', .6, GOLD)], border=GOLD, worn=False)
sign('cn_exit', (128, 64), (170, 22, 18), [(0.52, 'EXIT', .66, (255, 244, 230))], worn=False)


def framed(name, texture_name, archive):
    """A poster of the game behind glass, in a frame of old gold."""
    art = pictures.crop(archive, texture_name).convert('RGB').resize((236, 492), Image.LANCZOS)
    image = Image.new('RGB', (256, 512), (96, 72, 34))
    d = ImageDraw.Draw(image)
    d.rectangle((3, 3, 252, 508), outline=GOLD, width=3)
    d.rectangle((8, 8, 247, 503), fill=(18, 14, 12))
    image.paste(art, (10, 10))
    return p.texture(name, image)


framed('cn_hens', 'gb_good men', 'cw2_cinemablockcs_t')
framed('cn_mullets', 'gb_last of mullets', 'cw2_cinemablockcs_t')


def drawn(name, sky, shapes, title):
    """A poster of our own, so that the two posters of the game do not hang everywhere. shapes(d) draws the picture, title: lines."""
    top, bottom = np.array(sky, float)
    image = Image.fromarray(np.repeat((top + (bottom - top) * np.linspace(0, 1, 512)[:, None])[:, None, :], 256, 1).astype(np.uint8))
    d = ImageDraw.Draw(image)
    shapes(d)
    for i, line in enumerate(title):
        d.text((128, 388 + 46 * i), line, font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 40), fill=(244, 228, 190), anchor='mm')
    d.rectangle((3, 3, 252, 508), outline=GOLD, width=5)
    p.texture(name, image)


def western(d):
    d.ellipse((76, 90, 180, 194), fill=(250, 196, 80))
    d.polygon([(0, 300), (0, 230), (54, 222), (66, 180), (120, 178), (134, 236), (190, 232), (198, 204), (238, 202), (256, 250), (256, 300)], fill=(92, 40, 30))
    d.rectangle((0, 298, 256, 512), fill=(38, 20, 18))
    for box in ((176, 230, 196, 340), (150, 256, 162, 298), (150, 288, 180, 300), (210, 244, 222, 282), (192, 272, 222, 284)):
        d.rectangle(box, fill=(12, 8, 8))     # a cactus against the hills


def saucer(d):
    for x, y in ((30, 40), (70, 110), (212, 60), (188, 140), (120, 28), (232, 190), (24, 176)):
        d.ellipse((x, y, x + 4, y + 4), fill=(230, 230, 220))
    d.polygon([(96, 168), (160, 168), (214, 330), (42, 330)], fill=(72, 120, 96))
    d.ellipse((96, 100, 160, 160), fill=(150, 190, 200))
    d.ellipse((38, 134, 218, 180), fill=(170, 172, 180))
    for x in (64, 100, 136, 172):
        d.ellipse((x, 154, x + 16, 166), fill=(250, 210, 90))
    d.polygon([(0, 340), (60, 296), (130, 336), (200, 300), (256, 334), (256, 512), (0, 512)], fill=(12, 16, 26))


drawn('cn_gulch', ((120, 44, 40), (232, 140, 60)), western, ('BONE COUNTY', 'SUNDOWN'))
drawn('cn_saucer', ((8, 10, 34), (30, 56, 80)), saucer, ('IT CAME', 'OVER CHILIAD'))

# The horror film of tonight, at the lonely cabin in the woods west of Angel Pine: a farmer is alone, a car comes,
# he goes out to look, and then a stranger is in the door and at the window.
CABIN = film.Set((-2815, -1525, 141))
CABIN_FLOOR, CABIN_INSIDE = 139.86, ((-2821.2, -1536, 139.5), (-2810.6, -1512, 144.0))
NIGHT, DARK_ROOM = 1.7, 1.0  # how much one sees without a lamp


def on_ground(x, y):
    return x, y, CABIN.ground(x, y, 150)


def inside_lamp(at, reach, glow=0.0):
    return film.Lamp(at, film.WARM, reach, glow, CABIN_INSIDE)


def car_lamps(at, to, colour=film.HEADLIGHT, reach=14.0, glow=0.35):
    """The two lamps of a car that stands at one point and looks to another."""
    d = np.subtract(to, at) / math.dist(to, at)
    z = CABIN.ground(*at, 150)
    return [film.Lamp((*(np.add(at, d * 2.4) + np.array((-d[1], d[0])) * side), z + 0.75), colour, reach, glow, towards=(*to, z + 0.6)) for side in (-0.65, 0.65)]


def lettering(picture, text, tall, y=0.42):
    """Red letters like on the title of a cheap film."""
    d = ImageDraw.Draw(picture)
    f = font(tall, 'CHILLER')
    assert d.textlength(text, font=f) < 0.9 * picture.size[0], text
    for dx, colour in ((3, (12, 6, 8)), (0, (206, 34, 26))):
        d.text((picture.size[0] / 2 + dx, picture.size[1] * y + dx), text, font=f, fill=colour, anchor='mm')
    return picture


def farmer(x, y, looks_at, z=CABIN_FLOOR):
    return film.person('cwmofr', (x, y, z), looks_at, arms_down=False)


def stranger(x, y, looks_at, z=CABIN_FLOOR):
    return film.person('cwmyhb2', (x, y, z), looks_at, arms_down=False)


FAR, FRONT_VIEW, ROAD_VIEW = ((-2770, -1470, 150), (-2815, -1530, 141)), ((-2790, -1500, 142), (-2815, -1528, 141)), ((-2800, -1528, 143), (-2775, -1503, 143))
beams = [film.Lamp((-2803, -1524.2 + side, 140.7), film.HEADLIGHT, 10, 0.33, towards=(-2816, -1524.2 + 2 * side, 141.2)) for side in (-0.7, 0.7)]
STILLS = [  # (picture, seconds)
    (lettering(CABIN.still(*FAR, moon=NIGHT), 'CHUFFED TO BITS', 74), 7),
    (CABIN.still(*FRONT_VIEW, [inside_lamp((-2816, -1526, 142.6), 7.0, 0.12)], moon=NIGHT), 7),
    (CABIN.still((-2816.6, -1524.0, 141.65), (-2811, -1528.2, 141.55), [inside_lamp((-2816, -1526.5, 142.8), 4.0)],
                 [farmer(-2813.6, -1526.0, (-2811, -1529))], fov=58, moon=DARK_ROOM), 6),
    (CABIN.still(*ROAD_VIEW, car_lamps((-2776, -1504), (-2800, -1524)), [film.car('walton', on_ground(-2776, -1504), (-2800, -1524))], moon=NIGHT), 6),
    (CABIN.still((-2815.6, -1525.6, 141.6), (-2811, -1526.9, 141.55), [inside_lamp((-2816, -1522, 142.6), 2.4)],
                 [farmer(-2812.9, -1525.7, (-2812.0, -1530))], fov=62, moon=DARK_ROOM), 5),
    (CABIN.still((-2806, -1523.0, 141.2), (-2790, -1515.2, 140.2), car_lamps((-2788, -1513.5), (-2808, -1523.6), reach=8, glow=0.45),
                 [farmer(-2797, -1517.9, (-2808, -1524), CABIN.ground(-2797, -1517.9, 150)),
                  film.car('walton', on_ground(-2788, -1513.5), (-2808, -1523.6))], fov=42, moon=NIGHT), 6),
    (CABIN.still((-2816.6, -1524.2, 141.3), (-2810.8, -1524.2, 141.2), beams, [stranger(-2811.6, -1524.2, (-2818, -1524.2))], fov=52, moon=0.8), 5),
    (CABIN.still((-2806.6, -1529.6, 141.75), (-2810.8, -1528.95, 141.8), [inside_lamp((-2811.9, -1530.1, 142.5), 2.6), inside_lamp((-2814, -1527, 142.4), 4.5)],
                 [stranger(-2812.1, -1528.75, (-2806, -1529.6), CABIN_FLOOR + 0.3)], fov=52, moon=NIGHT), 6),
    (CABIN.still(*FRONT_VIEW, moon=NIGHT, seed=4), 6),
    (CABIN.still(*ROAD_VIEW, car_lamps((-2772, -1501), (-2800, -1524), film.TAIL_LIGHT, 3, 0.16),
                 [film.car('walton', on_ground(-2772, -1501), (-2750, -1485))], moon=NIGHT, seed=5), 6),
    (lettering(CABIN.still((-2700, -1500, 166), (-2815, -1530, 150), fov=48, moon=NIGHT), 'THE END', 96), 7)]
p.texture('cn_screen', STILLS[0][0], plain=True)

# Photos of earlier days on the walls: the cinema itself, and the cabin of the film.
for name, eye, target, fov in (('cn_oldfront', p.world((11.0, 24.0, 4.0))[0], p.world((3.5, 6.0, 3.0))[0], 55),
                               ('cn_oldhill', (-2355, -2320, 75), (-2320, -2200, 60), 70)):
    image = Image.new('RGB', (512, 384), (232, 224, 204))
    image.paste(pictures.photo(eye, target, (464, 336), radius=200, fov=fov, old=True), (24, 24))
    d = ImageDraw.Draw(image)
    d.rectangle((2, 2, 509, 381), outline=(70, 50, 28), width=14)
    p.texture(name, image.resize((512, 512), Image.LANCZOS))
p.texture('cn_sprunk', pictures.crop('billbox', 'sprunk_postersign1', size=(256, 256)).convert('RGB'))
glow = np.zeros((64, 64, 3))
r = np.hypot(*(np.mgrid[0:64, 0:64] - 31.5)) / 45
glow[:] = (255, 205, 128)
glow *= np.clip(1.1 - 0.55 * r, 0, 1)[..., None]
p.texture('cn_lamp', Image.fromarray(glow.astype(np.uint8)), plain=True)

rng_corn = np.random.default_rng(3)
# The velvet of the seats and the ceiling of the hall: textures of the game, darker.
for name, archive, texture, shade in (('cn_plush', 'lee_strip2', 'strip_curtain', (0.55, 0.5, 0.5)), ('cn_darkceil', 'rybath', 'mp_apt1_ceiling', (0.3, 0.25, 0.24))):
    a = np.asarray(pictures.crop(archive, texture).convert('RGB'), float) * shade
    p.texture(name, Image.fromarray(a.astype(np.uint8)), plain=True)
yellow = np.array((226, 190, 100), float) + rng_corn.normal(0, 34, (64, 64, 1))
p.texture('cn_corn', Image.fromarray(np.clip(yellow, 0, 255).astype(np.uint8)), plain=True)
p.texture('cn_red', Image.new('RGB', (64, 64), (150, 28, 24)), plain=True)
sign('cn_popsign', (256, 64), (150, 28, 24), [(0.52, 'POPCORN', .66, CREAM)])
p.texture('cn_paper', Image.new('RGB', (64, 64), (222, 214, 190)), plain=True)
# Grey-green enamel of old machines, with a little dirt.
rng = np.random.default_rng(7)
enamel = np.array((106, 122, 112), float) + rng.normal(0, 4, (64, 64, 1))
p.texture('cn_enamel', Image.fromarray(np.clip(enamel, 0, 255).astype(np.uint8)), plain=True)
p.texture('cn_staff', pictures.crop('mafcas_signs', 'sign_notice', (0.0, 0.5, 0.5, 1.0), (128, 128)).convert('RGB'))


# ---------------------------------------------------------------------------------------------------- building blocks
FOYER_LIGHT, HALL_LIGHT, PASSAGE_LIGHT, BRIGHT = (176, 140), (92, 72), (130, 104), (255, 240)


class Model:
    """Flat faces in the frame of the building, gathered for one model, with their collision."""

    def __init__(self):
        self.faces, self.solid = {}, col.Collision('new', 0)

    def face(self, points, facing, texture, uv, light=FOYER_LIGHT, solid=False):
        points = np.asarray(points, float)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if np.dot(n, facing) < 0:
            points = points[::-1]
        self.faces.setdefault(texture, []).append((points, np.asarray(facing, float) / np.linalg.norm(facing), uv, light))
        if solid:
            self.collide(points)

    def collide(self, points, both=False):
        t = np.array([(0, k, k + 1) for k in range(1, len(points) - 1)])
        self.solid.add_faces(np.asarray(points, float), t, 4)
        if both:
            self.solid.add_faces(np.asarray(points, float), t[:, ::-1], 4)

    def rect(self, axis, at, low, high, facing, texture, uv=None, light=FOYER_LIGHT, solid=False, fit=False):
        """An upright or flat rectangle at the coordinate `at` of `axis`. uv: repeats per metre. fit: the texture fills it once, so
        that it reads correctly from the side that it faces."""
        a, b = [i for i in range(3) if i != axis]
        c = np.full((4, 3), at, float)
        c[:, a] = [low[0], high[0], high[0], low[0]]
        c[:, b] = [low[1], low[1], high[1], high[1]]
        f = np.zeros(3)
        f[axis] = facing
        if fit:
            u = (c[:, a] - low[0]) / (high[0] - low[0])
            v = (c[:, b] - low[1]) / (high[1] - low[1])
            if axis != 2 and ((axis == 1 and facing > 0) or (axis == 0 and facing < 0)):
                u = 1 - u
            v = 1 - v
            table = {tuple(q.round(4)): (s, t) for q, s, t in zip(c, u, v)}
            mapping = lambda pts, table=table: np.array([table[tuple(q.round(4))] for q in pts])
        else:
            k = uv or 0.5
            mapping = lambda pts, a=a, b=b, k=k: np.stack([pts[:, a] * k, -pts[:, b] * k], 1)
        self.face(c, f, texture, mapping, light, solid)

    def box(self, low, high, texture, uv=None, light=FOYER_LIGHT, solid=True, bottom=False):
        for axis in range(3):
            a, b = [i for i in range(3) if i != axis]
            for value, side in ((low[axis], -1), (high[axis], 1)):
                if axis == 2 and side < 0 and value < 1.1 and not bottom:
                    continue        # nobody can see under what is lower than the waist
                self.rect(axis, value, (low[a], low[b]), (high[a], high[b]), side, texture, uv, light, solid)

    def wall(self, axis, at, span, z, facing, texture, holes=(), uv=0.5, v=None, light=FOYER_LIGHT, solid=True):
        """A wall along the other horizontal axis at `at`, from z[0] to z[1], with holes (from, to, z from, z to). v: (bottom, top)
        height of one repeat of the texture."""
        along = sorted({span[0], span[1]} | {min(max(h[i], span[0]), span[1]) for h in holes for i in (0, 1)})
        up = sorted({z[0], z[1]} | {min(max(h[i], z[0]), z[1]) for h in holes for i in (2, 3)})
        for s0, s1 in zip(along, along[1:]):
            for z0, z1 in zip(up, up[1:]):
                if any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                    continue
                side = 1 - axis
                c = np.full((4, 3), at, float)
                c[:, side] = [s0, s1, s1, s0]
                c[:, 2] = [z0, z0, z1, z1]
                f = np.zeros(3)
                f[axis] = facing
                if v:
                    mapping = lambda pts, s=side, k=uv, v=v: np.stack([pts[:, s] * k, (v[1] - pts[:, 2]) / (v[1] - v[0])], 1)
                else:
                    mapping = lambda pts, s=side, k=uv: np.stack([pts[:, s] * k, -pts[:, 2] * k], 1)
                self.face(c, f, texture, mapping, light)
                if solid:
                    self.collide(c, both=True)

    def make(self, name, position=(0, 0, 0)):
        parts = []
        for texture, group in self.faces.items():
            v, t, uvs, normals, day, night = [], [], [], [], [], []
            for points, facing, uv, light in group:
                base = len(v)
                v += list(points - np.asarray(position, float))
                uvs += list(uv(points))
                normals += [facing] * len(points)
                day += [(light[0], light[0], max(light[0] - 6, 0), 255)] * len(points)
                night += [(light[1], max(light[1] - 8, 0), max(light[1] - 18, 0), 255)] * len(points)
                t += [(base, base + k, base + k + 1) for k in range(1, len(points) - 1)]
            parts.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [dff.material(texture)], uvs, np.array(normals),
                                  np.array(day, np.uint8), np.array(night, np.uint8)))
        solid = self.solid
        if np.any(position):
            solid = col.Collision('new', 0)
            solid.add_faces(self.solid.v - np.asarray(position, float), self.solid.t, 4)
        return p.make([dff.merge(parts)], position, solid, name=name)


def add(number, at, turn=0):
    """A model of the game at a local point, turned against the building."""
    thing = p.add(number, at)
    a = math.radians(turn)
    thing.rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ B.rows
    return thing


# ---------------------------------------------------------------------------------------------------- the rooms
shell = Model()
x0, y0, x1, y1 = FOYER
px0, py0, px1, py1 = PASSAGE
hx0, hy0, hx1, hy1 = HALL
front_holes = [(a, b, 0.0, 2.50) for a, b in FRONTS] + [(*BOOTH, SILL_BOOTH, TOP_BOOTH)]

# Foyer: wood panels below old paper.
wood = dict(uv=0.55, v=(-0.45, FOYER_H), light=FOYER_LIGHT)
shell.wall(1, y1, (x0, x1), (F, FOYER_H), -1, WOODWALL, front_holes, **wood)
shell.wall(1, y0, (x0, x1), (F, FOYER_H), 1, WOODWALL, **wood)
shell.wall(0, x0, (y0, y1), (F, FOYER_H), 1, WOODWALL, **wood)
shell.wall(0, x1, (y0, y1), (F, FOYER_H), -1, WOODWALL, [FOYER_WAY], **wood)
# Passage: the red paper of the hall.
red = dict(uv=0.6, light=PASSAGE_LIGHT)
shell.wall(0, px0, (py0, py1), (F, PASSAGE_H), 1, DAMASK, [FOYER_WAY], **red)
shell.wall(0, px1, (py0, py1), (F, PASSAGE_H), -1, DAMASK, **red)
shell.wall(1, py1, (px0, px1), (F, PASSAGE_H), -1, DAMASK, **red)
shell.wall(1, py0, (px0, px1), (F, PASSAGE_H), 1, DAMASK, [HALL_WAY], **red)
# Hall: wood up to the shoulder, red damask above.
back_hole = (*BACK, 0.0, DOOR_HIGH)
for axis, at, span, facing, holes in ((1, hy1, (hx0, WALL_X), -1, [HALL_WAY]), (1, hy0, (hx0, WALL_X), 1, [back_hole]),
                                      (0, hx0, (hy0, hy1), 1, []), (0, WALL_X, (hy0, hy1), -1, [STAFF_DOOR, *PORTS])):
    shell.wall(axis, at, span, (F, 1.15), facing, PANEL, holes, uv=0.85, light=(100, 80))
    shell.wall(axis, at, span, (1.15, HALL_H), facing, DAMASK, holes, uv=0.6, light=HALL_LIGHT)
    # A rail where the wood ends.
    side = 1 - axis
    stops = [span[0]] + [s for h in sorted(holes) if h[2] < 1.2 for s in h[:2]] + [span[1]]
    for a, b in zip(stops[::2], stops[1::2]):
        low, high = [0, 0, 1.12], [0, 0, 1.20]
        low[side], high[side] = a, b
        low[axis], high[axis] = sorted((at, at + 0.04 * facing))
        shell.box(low, high, PANEL, 1.0, light=(140, 112), solid=False, bottom=True)


# Doorways inside: the sides and the top of the walls between the rooms.
def doorway(axis, at, thick, hole, light):
    side = 1 - axis
    s0, s1, z0, z1 = hole
    for s, f in ((s0, 1), (s1, -1)):
        low, high = [0, F], [0, z1]
        low[0], high[0] = at, at + thick
        shell.rect(side, s, low, high, f, PANEL, 1.0, light=light, solid=True)
    low, high = [0, 0], [0, 0]
    low[axis], high[axis] = at, at + thick
    low[side], high[side] = s0, s1
    shell.rect(2, z1, low, high, -1, PANEL, 1.0, light=light)


doorway(0, x1, px0 - x1, FOYER_WAY, PASSAGE_LIGHT)
doorway(1, hy1, py0 - hy1, HALL_WAY, PASSAGE_LIGHT)
# A wooden frame around them, on the side from which people come.
for axis, at, facing, (s0, s1, _, z1) in ((0, x1, -1, FOYER_WAY), (1, py0, 1, HALL_WAY), (1, hy1, -1, HALL_WAY)):
    for low_s, high_s, low_z, high_z in ((s0 - 0.09, s0, F, z1), (s1, s1 + 0.09, F, z1), (s0 - 0.09, s1 + 0.09, z1, z1 + 0.1)):
        low, high = [0, 0, low_z], [0, 0, high_z]
        low[1 - axis], high[1 - axis] = low_s, high_s
        low[axis], high[axis] = sorted((at, at + 0.035 * facing))
        shell.box(low, high, PANEL, 1.0, light=(190, 150), solid=False)

# Floors and ceilings.
for (a, b, c, d), h, light, ceiling in (((hx0, hy0, WALL_X, hy1), HALL_H, (112, 90), (60, 48)), (FOYER, FOYER_H, (168, 136), (150, 120)),
                                        (PASSAGE, PASSAGE_H, (128, 104), (100, 80))):
    shell.rect(2, F, (a, b), (c, d), 1, CARPET, 0.6, light=light, solid=True)
    shell.rect(2, h, (a, b), (c, d), -1, 'cn_darkceil' if h == HALL_H else CEIL, 0.5, light=ceiling)
# The projection room: bare plaster, a metal floor, and the wall to the hall with its two windows and the door.
back = WALL_X + WALL_T
dim_room = dict(uv=0.5, light=(92, 74))
shell.wall(0, back, (BOOTH_Y0, hy1), (F, BOOTH_H), 1, CEIL, [STAFF_DOOR, *PORTS], **dim_room)
shell.wall(0, hx1, (BOOTH_Y0, hy1), (F, BOOTH_H), -1, CEIL, **dim_room)
shell.wall(1, BOOTH_Y0, (back, hx1), (F, BOOTH_H), 1, CEIL, **dim_room)
shell.wall(1, hy1, (back, hx1), (F, BOOTH_H), -1, CEIL, **dim_room)
shell.rect(2, F, (WALL_X, BOOTH_Y0), (hx1, hy1), 1, STEEL, 0.7, light=(96, 78), solid=True)
shell.rect(2, BOOTH_H, (back, BOOTH_Y0), (hx1, hy1), -1, 'cn_darkceil', 0.5, light=(90, 72))
for y0_, y1_, z0_, z1_ in (STAFF_DOOR, *PORTS):
    for y, f in ((y0_, 1), (y1_, -1)):
        shell.rect(1, y, (WALL_X, max(z0_, F)), (back, z1_), f, BLACK, 1.0, light=(110, 88), solid=True)
    for z, f in ((z0_, 1), (z1_, -1)):
        if z > F:
            shell.rect(2, z, (WALL_X, y0_), (back, y1_), f, BLACK, 1.0, light=(110, 88))
# A lamp with a weak bulb on the wall of the projection room.
shell.box((hx1 - 0.05, -0.56, 2.14), (hx1, -0.46, 2.24), 'cn_lamp', 2.0, light=(225, 200), solid=False, bottom=True)

# The floor of the doorways inside and through the outer walls.
for low, high in (((x1, FOYER_WAY[0]), (px0, FOYER_WAY[1])), ((HALL_WAY[0], hy1), (HALL_WAY[1], py0))):
    shell.rect(2, F, low, high, 1, CARPET, 0.6, light=(128, 104), solid=True)
for low, high in [((a, y1), (b, RECESS_Y + 0.02)) for a, b in FRONTS] + [((BACK[0], BACK_Y), (BACK[1], hy0))]:
    shell.rect(2, F, low, high, 1, STEEL, 1.0, light=(150, 120), solid=True)

# The front doors: a frame of aluminium with glass beside and above the two leaves, in place of the painted doors.
for a, b in FRONTS:
    mid = (a + b) / 2
    da, db = mid - DOOR_WIDE / 2, mid + DOOR_WIDE / 2
    # From the wall of the foyer to the frame: the sides and the top of the hole.
    for s, f in ((a, 1), (b, -1)):
        shell.rect(0, s, (y1, F), (RECESS_Y, 2.50), f, STEEL, 1.0, solid=True)
    shell.rect(2, 2.50, (a, y1), (b, RECESS_Y), -1, STEEL, 1.0)
    # The frame itself: two posts, a bar above the doors, a top rail, and a metal panel under each side window.
    for sa, sb, za, zb in ((da - 0.045, da, F, 2.50), (db, db + 0.045, F, 2.50), (a, b, DOOR_HIGH, DOOR_HIGH + 0.07), (a, b, 2.45, 2.50),
                           (a, da - 0.045, F, 0.45), (db + 0.045, b, F, 0.45), (a, a + 0.04, 0.45, DOOR_HIGH), (b - 0.04, b, 0.45, DOOR_HIGH)):
        shell.box((sa, 6.31, za), (sb, RECESS_Y + 0.005, zb), STEEL, 1.0, light=(170, 130), bottom=True)
    # What was painted beside and above the frame, on the side of the street.
    shell.rect(1, RECESS_Y, (a - 0.09, F), (a, 2.75), 1, STEEL, 1.0, light=(150, 120), solid=True)
    shell.rect(1, RECESS_Y, (b, F), (b + 0.09, 2.75), 1, STEEL, 1.0, light=(150, 120), solid=True)
    shell.rect(1, RECESS_Y, (a, 2.50), (b, 2.75), 1, STEEL, 1.0, light=(150, 120), solid=True)

# The emergency exit: the jambs through the back wall, and a steel frame where the painted door was wider and higher.
for s, f in ((BACK[0], 1), (BACK[1], -1)):
    shell.rect(0, s, (BACK_Y, F), (hy0, DOOR_HIGH), f, STEEL, 1.0, light=(120, 96), solid=True)
shell.rect(2, DOOR_HIGH, (BACK[0], BACK_Y), (BACK[1], hy0), -1, STEEL, 1.0, light=(120, 96))
for low, high in (((6.09, 0.0), (BACK[0], 2.16)), ((BACK[1], 0.0), (8.15, 2.16)), ((BACK[0], DOOR_HIGH), (BACK[1], 2.16))):
    shell.rect(1, BACK_Y + 0.02, low, high, -1, STEEL, 1.0, light=(140, 110), solid=True)

for x, f in ((6.11, 1), (8.135, -1)):
    for side in (f, -f):
        shell.rect(0, x, (BACK_Y, 0.0), (BACK_Y + 0.02, 2.12), side, STEEL, 1.0, light=(140, 110))
shell.rect(2, 2.12, (6.11, BACK_Y), (8.135, BACK_Y + 0.02), -1, STEEL, 1.0, light=(140, 110))

# The ticket booth: its glass is real now. Below it the green panel of the building stays.
booth_uv = lambda pts: np.stack([pts[:, 0], -pts[:, 1]], 1)
floor_ring = [(BOOTH[0], y1), (BOOTH[1], y1), *BOOTH_FACE[::-1]]
shell.face([(x, y, SILL_BOOTH) for x, y in floor_ring], (0, 0, 1), PANEL, booth_uv, (175, 140), solid=True)
shell.face([(x, y, TOP_BOOTH) for x, y in floor_ring], (0, 0, -1), CEIL, booth_uv, (170, 136))
for s, f in ((BOOTH[0], 1), (BOOTH[1], -1)):
    shell.rect(0, s, (y1, SILL_BOOTH), (RECESS_Y, TOP_BOOTH), f, PANEL, 1.0, solid=True)
# A band of steel above the glass of the booth, up to the edge of the wall above it.
for a, b in zip(BOOTH_FACE, BOOTH_FACE[1:]):
    shell.face([(*a, TOP_BOOTH), (*b, TOP_BOOTH), (*b, 2.75), (*a, 2.75)], (a[1] - b[1], b[0] - a[0], 0), STEEL,
               lambda pts: np.stack([pts[:, 0], -pts[:, 2]], 1), (150, 120))
# The ledge of the booth sticks into the foyer.
shell.box((BOOTH[0] - 0.06, y1 - 0.16, SILL_BOOTH - 0.05), (BOOTH[1] + 0.06, y1 + 0.01, SILL_BOOTH), PANEL, 1.0, solid=True, bottom=True)

# Lamps: flat lamps in the foyer and passage, small ones in the hall.
for x, y in ((1.3, 4.6), (4.6, 4.6), (7.9, 4.6)):
    shell.rect(2, FOYER_H - 0.012, (x - 0.45, y - 0.25), (x + 0.45, y + 0.25), -1, 'gun_ceiling3', fit=True, light=BRIGHT)
shell.rect(2, PASSAGE_H - 0.012, (10.15, 4.1), (10.75, 4.7), -1, 'gun_ceiling3', fit=True, light=(215, 190))
# Wall lamps in the hall: a small dark holder and a warm light above it.
for x in (-1.4, 2.2, 5.0, 10.4):
    for wall, f in ((hy0, 1), (hy1, -1)):
        if (f == 1 and BACK[0] - 0.4 < x < BACK[1] + 0.4) or (f == -1 and HALL_WAY[0] - 0.4 < x < HALL_WAY[1] + 0.4):
            continue
        low, high = sorted((wall, wall + 0.09 * f))
        shell.box((x - 0.11, low, 2.28), (x + 0.11, high, 2.33), BLACK, 1.0, light=(120, 100), solid=False, bottom=True)
        low, high = sorted((wall, wall + 0.07 * f))
        shell.box((x - 0.08, low, 2.33), (x + 0.08, high, 2.55), 'cn_lamp', 2.0, light=(255, 235), solid=False)
for y in (-4.6, 2.0):
    shell.box((WALL_X - 0.07, y - 0.08, 2.33), (WALL_X, y + 0.08, 2.55), 'cn_lamp', 2.0, light=(255, 235), solid=False)
shell_thing = shell.make('ar_cnshell')

# ---------------------------------------------------------------------------------------------------- furniture of our own
own = Model()


def poster(axis, at, centre, z, width, height, facing, texture, light=(210, 165)):
    own.rect(axis, at, (centre - width / 2, z - height / 2), (centre + width / 2, z + height / 2), facing, texture, fit=True, light=light)


# The counter for tickets and snacks, along the back of the foyer. The seller stands behind it and looks at the front doors.
CX0, CX1, CY0, CY1 = 1.70, 5.40, 3.55, 4.05
own.box((CX0, CY0, F), (CX1, CY1, 1.02), PANEL, 0.9, light=(190, 150))
own.box((CX0 - 0.06, CY0 - 0.02, 1.02), (CX1 + 0.06, CY1 + 0.07, 1.07), BLACK, 1.0, light=(150, 120), bottom=True)
own.box((CX0, CY1, 0.14), (CX1, CY1 + 0.05, 0.19), STEEL, 1.0, solid=False)            # a foot rail
# Raised panels of darker wood on the front of the counter.
for a, b in ((1.90, 2.80), (4.30, 5.20)):
    own.box((a, CY1, 0.32), (b, CY1 + 0.02, 0.90), PANEL, 1.8, light=(140, 110), solid=False, bottom=True)
# Behind the seller: the prices, a shelf with sweets, an advertisement, and what is on tonight.
poster(1, y0 + 0.02, 3.55, 2.25, 1.9, 0.95, 1, 'cn_menu')
own.box((1.51, y0, 0.95), (2.49, y0 + 0.16, 0.99), PANEL, 1.0, solid=False, bottom=True)
sweets = sets.Set(p, 'sweets', (2.0, y0, 0), 90, 3)
for z in (0.99, 1.24, 1.49):
    if z > 1.0:
        sweets.mesh.box((-0.49, -0.16, z - 0.03), (0.49, 0, z), sets.WOOD)
    sets._own_row(sweets, 'sweets', -0.47, 0.47, -0.14, z, 0.2, 1, 0.0)
sweets.mesh.make()
poster(1, y0 + 0.02, 5.10, 1.55, 0.85, 0.85, 1, 'cn_sprunk')
poster(1, CY1 + 0.014, 3.55, 0.52, 1.16, 0.29, 1, 'cn_tonight')
own.rect(1, CY1 + 0.016, (3.28, 0.71), (3.82, 0.98), 1, 'cn_hen', fit=True, light=(225, 180))
# Posters of the films, in frames, and old photos.
for centre, texture in ((6.75, 'cn_gulch'), (8.25, 'cn_saucer')):
    poster(1, y0 + 0.02, centre, 1.62, 0.92, 1.84 * 0.75, 1, texture)
poster(0, x0 + 0.02, 3.60, 1.60, 0.92, 1.38, 1, 'cn_mullets')
poster(0, x0 + 0.02, 5.10, 1.65, 1.10, 0.82, 1, 'cn_oldfront')
poster(0, px1 - 0.02, 3.55, 1.55, 0.72, 1.08, -1, 'cn_hens', light=(165, 135))
poster(0, px1 - 0.02, 5.20, 1.60, 0.90, 0.68, -1, 'cn_oldhill', light=(165, 135))
# The sign above the way into the hall, seen from the passage, and the lit signs of the exits.
poster(1, py0 + 0.05, sum(HALL_WAY[:2]) / 2, 2.56, 0.9, 0.22, 1, 'cn_screen1', light=(215, 185))
poster(1, hy0 + 0.05, sum(BACK) / 2, 2.40, 0.5, 0.25, 1, 'cn_exit', light=BRIGHT)
# A bench to wait on, by the west wall.
own.box((x0 + 0.02, 3.55, 0.42), (x0 + 0.46, 5.25, 0.50), 'cn_plush', 1.2, light=(170, 136), bottom=True)
own.box((x0, 3.55, 0.56), (x0 + 0.08, 5.25, 0.86), 'cn_plush', 1.2, light=(150, 120), bottom=True)
for y in (3.65, 5.09):
    own.box((x0 + 0.06, y, F), (x0 + 0.40, y + 0.06, 0.42), BLACK, 1.0)
# The booth: the cards that people in the street read, behind the glass.
own.rect(1, 6.94, (3.30, 1.55), (3.86, 1.83), 1, 'cn_price', fit=True, light=(225, 180))
own.rect(1, 6.94, (3.36, 1.16), (3.80, 1.38), 1, 'cn_booth', fit=True, light=(225, 180))
for low, high in (((3.30, 1.55), (3.86, 1.83)), ((3.36, 1.16), (3.80, 1.38))):
    own.rect(1, 6.935, low, high, -1, 'cn_paper', fit=True)      # the backs of the cards
# The sign beside the door of the projection room, one of the game.
own.rect(0, WALL_X - 0.02, (STAFF_DOOR[0] - 0.42, 1.45), (STAFF_DOOR[0] - 0.08, 1.79), -1, 'cn_staff', fit=True, light=(190, 150))
# The popcorn machine on the counter: a red base, a glass case with its heap of popcorn, and a red top.
POP = (4.62, 3.60, 5.22, 4.00)     # x0, y0, x1, y1
CASE = (1.25, 1.68)                # the glass, from and to
pop_low, pop_high = POP[:2], POP[2:]
own.box((*pop_low, 1.07), (*pop_high, CASE[0]), 'cn_red', 1.0, light=(190, 150), solid=False)
own.box((*pop_low, CASE[1]), (*pop_high, CASE[1] + 0.12), 'cn_red', 1.0, light=(190, 150), solid=False, bottom=True)
own.rect(1, POP[3] + 0.004, (POP[0] + 0.03, CASE[1] + 0.01), (POP[2] - 0.03, CASE[1] + 0.11), 1, 'cn_popsign', fit=True, light=(225, 185))
for x in (POP[0], POP[2] - 0.025):
    for y in (POP[1], POP[3] - 0.025):
        own.box((x, y, CASE[0]), (x + 0.025, y + 0.025, CASE[1]), STEEL, 2.0, light=(185, 145), solid=False)
own.box((POP[0] + 0.05, POP[1] + 0.04, CASE[0]), (POP[2] - 0.05, POP[3] - 0.04, CASE[0] + 0.045), 'cn_corn', 4.0, light=(215, 180), solid=False)
corn = sets.Set(p, 'popcorn', (0, 0, 0), 270, 4)  # turned like this, a set has the coordinates of the building
for k in range(260):
    # One small flake each: nearer to the middle of the case they lie higher.
    dx, dy = corn.random.uniform(-0.26, 0.26), corn.random.uniform(-0.16, 0.16)
    top = 0.17 * max(0.0, 1 - (dx / 0.28) ** 2 - (dy / 0.2) ** 2)
    c = np.array(((POP[0] + POP[2]) / 2 + dx, (POP[1] + POP[3]) / 2 + dy, CASE[0] + top * corn.random.uniform(0.6, 1.0)))
    ring = [c + 0.032 * np.array((math.cos(a), math.sin(a), corn.random.uniform(-0.5, 0.7)))
            for a in corn.random.uniform(0, 6.3) + np.array((0, 2.1, 4.2))]
    shade = corn.random.choice(((250, 228, 150), (255, 244, 200), (236, 205, 120)))
    corn.mesh.face(ring, (0, 0, 1), sets.WHITE, shade, light=1.0)
corn.mesh.make()
own.box((4.84, 3.72, 1.48), (5.00, 3.88, 1.58), STEEL, 2.0, light=(170, 136), solid=False, bottom=True)   # the kettle
own_thing = own.make('ar_cnfurn')

# ---------------------------------------------------------------------------------------------------- the seats
ROWS = (0.55, 2.00, 3.45, 4.90, 6.35, 7.80)     # x of each row: where the hips of the people are
AISLE_Y = -2.0
BLOCKS = (AISLE_Y - 2.0, AISLE_Y + 2.0)         # centres of the two blocks of 4 seats, with 1.6 m between them
SEAT = 0.60
block = Model()
for i in range(4):
    y = (i - 1.5) * SEAT
    block.box((-0.24, y - 0.24, 0.36), (0.20, y + 0.24, 0.46), 'cn_plush', 1.3, light=(125, 100), solid=False, bottom=True)
    block.box((0.20, y - 0.24, 0.40), (0.30, y + 0.24, 0.98), 'cn_plush', 1.3, light=(125, 100), solid=False, bottom=True)
    block.box((0.21, y - 0.19, 0.98), (0.29, y + 0.19, 1.04), 'cn_plush', 1.3, light=(125, 100), solid=False, bottom=True)
    block.box((-0.02, y - 0.05, 0.0), (0.16, y + 0.05, 0.36), 'cn_darkceil', 1.0, light=(100, 80), solid=False)
for i in range(5):
    y = (i - 2) * SEAT
    block.box((-0.20, y - 0.035, 0.60), (0.24, y + 0.035, 0.65), PANEL, 1.5, light=(130, 104), solid=False, bottom=True)
    block.box((0.10, y - 0.022, 0.0), (0.20, y + 0.022, 0.60), 'cn_darkceil', 1.0, light=(100, 80), solid=False)
# The ends of the block, with a small light at the floor so that people see the aisle.
for y, f in ((-2 * SEAT, -1), (2 * SEAT, 1)):
    low, high = sorted((y + 0.022 * f, y + 0.036 * f))
    block.box((-0.20, low, 0.0), (0.28, high, 0.60), 'cn_darkceil', 1.0, light=(100, 80), solid=False)
    low, high = sorted((y + 0.036 * f, y + 0.042 * f))
    block.box((-0.04, low, 0.10), (0.04, high, 0.118), 'cn_lamp', 1.0, light=(200, 165), solid=False)     # a small dim floor light
# Collision: the backs and the two ends. People sit between them, and nobody walks through a row.
block.collide([(0.26, -1.22, 0), (0.26, 1.22, 0), (0.26, 1.22, 1.02), (0.26, -1.22, 1.02)], both=True)
for y in (-1.22, 1.22):
    block.collide([(-0.24, y, 0), (0.26, y, 0), (0.26, y, 0.65), (-0.24, y, 0.65)], both=True)
block.collide([(-0.24, -1.22, 0.45), (0.26, -1.22, 0.45), (0.26, 1.22, 0.45), (-0.24, 1.22, 0.45)])
seats = block.make('ar_cnseats')
seats.position = local(ROWS[0], BLOCKS[0], F)
for row in ROWS:
    for y in BLOCKS:
        if (row, y) != (ROWS[0], BLOCKS[0]):
            copy = scene.Thing(seats.name, seats.archive, local(row, y, F), seats.rows, seats.parts, seats.collision, seats.number)
            copy.flags = seats.flags
            p.room.append(copy)

# ---------------------------------------------------------------------------------------------------- the screen
screen = Model()
SCREEN = (AISLE_Y - 2.9, AISLE_Y + 2.9, 1.05, 3.85)
screen.rect(0, hx0 + 0.06, (SCREEN[0], SCREEN[2]), (SCREEN[1], SCREEN[3]), 1, 'cn_screen', fit=True, light=(255, 250))
screen_thing = screen.make('ar_cnscreen')
film.show(p, screen_thing, STILLS, light=(hx0 + 1.2, AISLE_Y, 2.4), reach=11)
stage = Model()
# A black border, velvet curtains from the floor to the ceiling on both sides, a velvet strip above, and a low platform.
stage.rect(0, hx0 + 0.03, (SCREEN[0] - 0.12, SCREEN[2] - 0.12), (SCREEN[1] + 0.12, SCREEN[3] + 0.12), 1, BLACK, 1.0, light=(30, 24))


def curtain(a, b, z0, z1, deep):
    """Folds of velvet: a zigzag of narrow faces."""
    n = max(int(round((b - a) / 0.22)), 2)
    ys = np.linspace(a, b, n + 1)
    xs = [hx0 + 0.07 + (deep if i % 2 else 0.04) for i in range(n + 1)]
    for i in range(n):
        q = [(xs[i], ys[i], z0), (xs[i + 1], ys[i + 1], z0), (xs[i + 1], ys[i + 1], z1), (xs[i], ys[i], z1)]
        normal = (ys[i + 1] - ys[i], -(xs[i + 1] - xs[i]), 0)
        stage.face(q, normal, VELVET, lambda pts, z0=z0, z1=z1: np.stack([pts[:, 1] * 0.8, (z1 - pts[:, 2]) / (z1 - z0)], 1),
                   (72, 58) if i % 2 else (92, 74))


curtain(hy0 + 0.02, SCREEN[0] - 0.08, F, 3.90, 0.20)
curtain(SCREEN[1] + 0.08, hy1 - 0.02, F, 3.90, 0.20)
curtain(hy0 + 0.02, hy1 - 0.02, 3.86, HALL_H - 0.01, 0.30)
stage.box((hx0, SCREEN[0] - 0.2, F), (hx0 + 0.75, SCREEN[1] + 0.2, 0.28), PANEL, 0.8, light=(110, 88))
stage_thing = stage.make('ar_cnstage')

# ---------------------------------------------------------------------------------------------------- the projection room
pj = Model()
PX, PY = 12.20, (PORTS[0][0] + PORTS[0][1]) / 2    # the middle of the projector
dim = (135, 108)


def part(low, high, texture, light=dim, uv=1.5):
    pj.box(low, high, texture, uv, light=light, solid=False, bottom=True)


def drum(centre, radius, deep, axis, texture, light=dim, sides=20):
    """A round closed tin: a film magazine, a film can, a lens. axis: 0, 1 or 2, the direction of its middle line."""
    a, b = [k for k in range(3) if k != axis]
    rings = []
    for s in (-deep / 2, deep / 2):
        ring = []
        for t in np.linspace(0, 2 * math.pi, sides, endpoint=False):
            q = np.array(centre, float)
            q[axis] += s
            q[a] += radius * math.cos(t)
            q[b] += radius * math.sin(t)
            ring.append(q)
        rings.append(ring)
    flat = lambda pts, a=a, b=b: np.stack([pts[:, a] * 2, -pts[:, b] * 2], 1)
    for ring, f in zip(rings, (-1, 1)):
        normal = np.zeros(3)
        normal[axis] = f
        pj.face(ring, normal, texture, flat, light)
    for k in range(sides):
        q = [rings[0][k], rings[0][(k + 1) % sides], rings[1][(k + 1) % sides], rings[1][k]]
        normal = (q[0] + q[1]) / 2 - centre
        normal[axis] = 0
        pj.face(q, normal, texture, lambda pts: np.stack([pts[:, axis] * 2, (pts[:, a] + pts[:, b]) * 2], 1),
                (int(light[0] * (0.75 + 0.25 * (k % 2))), int(light[1] * (0.75 + 0.25 * (k % 2)))))


# The heavy foot and the column.
part((PX - 0.45, PY - 0.30, F), (PX + 0.60, PY + 0.30, F + 0.09), BLACK)
part((PX - 0.18, PY - 0.17, F + 0.09), (PX + 0.34, PY + 0.17, 1.42), 'cn_enamel')
part((PX - 0.195, PY - 0.11, 0.55), (PX - 0.18, PY + 0.11, 1.05), STEEL, (150, 120))          # a door with its handle
part((PX - 0.215, PY + 0.05, 0.78), (PX - 0.195, PY + 0.08, 0.86), BLACK)
# The bed, the head with the film gate, and the lens turret before the window.
part((PX - 0.55, PY - 0.20, 1.42), (PX + 0.52, PY + 0.20, 1.52), BLACK)
part((PX - 0.52, PY - 0.14, 1.52), (PX - 0.05, PY + 0.14, 2.28), 'cn_enamel', (160, 128))
part((PX - 0.46, PY + 0.14, 1.68), (PX - 0.12, PY + 0.155, 2.18), BLACK)                       # the open gate side
part((PX - 0.34, PY + 0.155, 1.70), (PX - 0.31, PY + 0.165, 2.16), 'filmstrip01_64', (200, 160), 6.0)
for z in (1.80, 2.06):
    drum((PX - 0.325, PY + 0.17, z), 0.055, 0.03, 1, STEEL, (180, 145), 10)
drum((PX - 0.62, PY, 2.11), 0.075, 0.20, 0, BLACK, (150, 120), 12)
drum((PX - 0.73, PY, 2.11), 0.055, 0.03, 0, STEEL, (200, 160), 12)
drum((PX - 0.57, PY, 1.82), 0.045, 0.10, 0, BLACK, (150, 120), 12)                             # the second lens
# The lamp house, a long closed case with vents, and its pipe to the roof.
part((PX - 0.05, PY - 0.21, 1.52), (PX + 0.68, PY + 0.21, 2.20), 'cn_enamel', (145, 116))
for k in range(4):
    part((PX + 0.14 + 0.1 * k, PY + 0.21, 1.66), (PX + 0.19 + 0.1 * k, PY + 0.218, 2.04), BLACK)
drum((PX + 0.40, PY, (2.20 + BOOTH_H) / 2), 0.09, BOOTH_H - 2.20, 2, STEEL, (150, 120), 12)
# The two closed film magazines, above and below, with their arms.
for x, z in ((PX - 0.20, 2.62), (PX - 0.56, 1.00)):
    drum((x, PY, z), 0.34, 0.14, 1, 'cn_enamel', (170, 136))
    drum((x, PY, z), 0.07, 0.17, 1, BLACK, dim, 12)
part((PX - 0.24, PY - 0.05, 2.26), (PX - 0.16, PY + 0.05, 2.30), BLACK)
part((PX - 0.53, PY - 0.05, 1.30), (PX - 0.45, PY + 0.05, 1.44), BLACK)

# The rewind table along the back wall, with its two spindles and a half-wound reel.
TABLE_Y = 0.70
for x in (12.70, 13.14):
    for y in (TABLE_Y - 0.61, TABLE_Y + 0.61):
        part((x - 0.025, y - 0.025, F), (x + 0.025, y + 0.025, 0.86), STEEL, dim)
part((12.62, TABLE_Y - 0.68, 0.86), (13.20, TABLE_Y + 0.68, 0.91), PANEL, (150, 120))
for y in (TABLE_Y - 0.42, TABLE_Y + 0.42):
    part((12.93, y - 0.03, 0.91), (12.99, y + 0.03, 1.14), BLACK)
    drum((12.90, y, 1.14), 0.17, 0.035, 0, STEEL, (175, 140))
    drum((12.87, y, 1.14), 0.11 if y < TABLE_Y else 0.06, 0.02, 0, BLACK, (120, 96))
part((12.875, TABLE_Y - 0.42, 1.025), (12.885, TABLE_Y + 0.42, 1.035), BLACK)
# Film cans on two shelves and on the floor, by the north wall.
for z in (1.00, 1.55):
    part((11.95, 1.98, z), (13.22, 2.40, z + 0.04), PANEL, (140, 112))
    for x in (12.00, 13.14):
        part((x, 2.34, z - 0.18), (x + 0.04, 2.40, z), STEEL, dim)
for n, (x, z, count) in enumerate(((12.18, 1.04, 3), (12.60, 1.04, 2), (13.00, 1.04, 1), (12.30, 1.59, 2), (12.85, 1.59, 1), (12.95, F, 4))):
    for k in range(count):
        drum((x + 0.012 * ((n + k) % 3), 2.18 + 0.01 * (k % 2), z + 0.03 + 0.062 * k), 0.19, 0.055, 2, STEEL if (n + k) % 3 else 'cn_enamel', (160, 128))
# Nobody walks through the projector, the table or the cans.
for x0_, y0_, x1_, y1_, top in ((PX - 0.75, PY - 0.30, PX + 0.68, PY + 0.30, 2.3), (12.62, TABLE_Y - 0.68, 13.20, TABLE_Y + 0.68, 1.3), (12.72, 1.98, 13.20, 2.38, 1.65)):
    for a, b in (((x0_, y0_), (x1_, y0_)), ((x1_, y0_), (x1_, y1_)), ((x1_, y1_), (x0_, y1_)), ((x0_, y1_), (x0_, y0_))):
        pj.collide([(*a, 0), (*b, 0), (*b, top), (*a, top)], both=True)
pj_thing = pj.make('ar_cnprojector')

# ---------------------------------------------------------------------------------------------------- windows
glass = Model()


def pane(a, b, z0, z1):
    """A pane between two points of the plan."""
    along = np.array(b) - a
    normal = np.array((-along[1], along[0], 0.0))
    for f in (1, -1):
        glass.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], normal * f, 'a51_glass',
                   lambda pts, a=a, along=along: np.stack([(pts[:, :2] - a) @ along / (along @ along), (z1 - pts[:, 2]) / (z1 - z0)], 1), (200, 120))
    glass.collide([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], both=True)


for a, b in FRONTS:
    mid = (a + b) / 2
    pane((a + 0.04, 6.36), (mid - DOOR_WIDE / 2 - 0.045, 6.36), 0.45, DOOR_HIGH)
    pane((mid + DOOR_WIDE / 2 + 0.045, 6.36), (b - 0.04, 6.36), 0.45, DOOR_HIGH)
    pane((a, 6.36), (b, 6.36), DOOR_HIGH + 0.07, 2.45)
def booth_side(a, b):
    """A side of the booth: its direction along the glass and the direction to the street."""
    along = (np.array(b, float) - a) / np.linalg.norm(np.array(b, float) - a)
    return along, np.array((-along[1], along[0]))


for a, b in zip(BOOTH_FACE, BOOTH_FACE[1:]):
    along, out = booth_side(a, b)
    pane(tuple(a - out * 0.02), tuple(b - out * 0.02), SILL_BOOTH, TOP_BOOTH)
for y0_, y1_, z0_, z1_ in PORTS:
    for f in (1, -1):
        glass.face([(WALL_X + 0.06, y0_, z0_), (WALL_X + 0.06, y1_, z0_), (WALL_X + 0.06, y1_, z1_), (WALL_X + 0.06, y0_, z1_)], (f, 0, 0),
                   'a51_glass', lambda pts, y0_=y0_, y1_=y1_, z0_=z0_, z1_=z1_: np.stack([(pts[:, 1] - y0_) / (y1_ - y0_), (z1_ - pts[:, 2]) / (z1_ - z0_)], 1), (90, 60))
    glass.collide([(WALL_X + 0.06, y0_, z0_), (WALL_X + 0.06, y1_, z0_), (WALL_X + 0.06, y1_, z1_), (WALL_X + 0.06, y0_, z1_)], both=True)
for a, b in (((POP[0] + 0.012, POP[1] + 0.012), (POP[2] - 0.012, POP[1] + 0.012)), ((POP[2] - 0.012, POP[1] + 0.012), (POP[2] - 0.012, POP[3] - 0.012)),
             ((POP[2] - 0.012, POP[3] - 0.012), (POP[0] + 0.012, POP[3] - 0.012)), ((POP[0] + 0.012, POP[3] - 0.012), (POP[0] + 0.012, POP[1] + 0.012))):
    pane(a, b, CASE[0], CASE[1])
glass_thing = glass.make('ar_cnglass')
glass_thing.flags = 0x200004                     # seen from both sides, and drawn last
# The bars of the booth.
bars = Model()
for x, y in BOOTH_FACE[1:3] + ((BOOTH[0] + 0.02, 6.43), (BOOTH[1] - 0.02, 6.43)):
    bars.box((x - 0.025, y - 0.035, SILL_BOOTH), (x + 0.025, y + 0.005, TOP_BOOTH), STEEL, 2.0, light=(185, 145), solid=False)
for z in (SILL_BOOTH, TOP_BOOTH - 0.06):
    for a, b in zip(BOOTH_FACE, BOOTH_FACE[1:]):
        along = np.array(b) - a
        out = np.array((-along[1], along[0])) / np.linalg.norm(along) * 0.018
        for f in (1, -1):
            bars.face([(*(a + out * f), z), (*(b + out * f), z), (*(b + out * f), z + 0.06), (*(a + out * f), z + 0.06)],
                      (*(out * f), 0), STEEL, lambda pts: np.stack([pts[:, 0] + pts[:, 1], -pts[:, 2]], 1), (185, 145))
        bars.face([(*(a + out), z + 0.06), (*(b + out), z + 0.06), (*(b - out), z + 0.06), (*(a - out), z + 0.06)], (0, 0, 1), STEEL,
                  lambda pts: np.stack([pts[:, 0], pts[:, 1]], 1), (185, 145))
        bars.face([(*(a + out), z), (*(b + out), z), (*(b - out), z), (*(a - out), z)], (0, 0, -1), STEEL,      # seen from below
                  lambda pts: np.stack([pts[:, 0], pts[:, 1]], 1), (150, 118))
bars_thing = bars.make('ar_cnbars')

# ---------------------------------------------------------------------------------------------------- furniture of the game
till = add(1514, (2.45, 3.80, 1.07), 180)        # the seller sees its keys, which are at the +y of the model
till.position = till.position + (0, 0, -min(q.v[:, 2].min() for q in till.parts))


def machine(number, at, turn=0):
    """A vending machine of the game. Its file also has the broken machine, which the game shows only after damage."""
    thing = add(number, at, turn)
    thing.parts = thing.parts[:1] if number == 955 else thing.parts[1:]
    thing.position = thing.position + (0, 0, F - min(thing.world(q.v)[:, 2].min() for q in thing.parts) + B.position[2])


machine(1775, (7.55, 5.72, 1.1))
machine(1776, (8.72, 5.76, 1.1))

stool = add(1805, (12.35, -0.75, F))              # the stool of the projectionist
stool.position = stool.position + (0, 0, B.position[2] + F - min(stool.world(q.v)[:, 2].min() for q in stool.parts))

# The staff door of the projection room.
p.door('steel', (WALL_X + 0.06, STAFF_DOOR[1] + 0.03, F - 0.02), 270)

# Doors: see-through ones at the front, metal ones with a bar at the back.
for a, b in FRONTS:
    mid = (a + b) / 2
    p.door('shop_narrow', (mid - DOOR_WIDE / 2 - 0.03, 6.36, F - 0.02), 0)
    p.door('shop_narrow', (mid + DOOR_WIDE / 2 + 0.03, 6.36, F - 0.02), 180)
p.door('steel', (BACK[0] - 0.03, -6.52, F - 0.02), 0)
p.door('steel', (BACK[1] + 0.03, -6.52, F - 0.02), 180)

# ---------------------------------------------------------------------------------------------------- the building
done = []
for q in B.parts:
    # The painted front doors and the painted back door go.
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('corporate2', 'ws_doubledoor1')])
    # The painted glass of the booth goes. Its green panel stays.
    booth = q.keep([i for i in range(len(q.t)) if q.texture(i) == 'sw_wind05'])
    rest = q.keep([i for i in range(len(q.t)) if q.texture(i) != 'sw_wind05'])
    booth = cut.part(booth, (2.8, 6.3, SILL_BOOTH), (4.4, 7.1, TOP_BOOTH + 0.05))
    booth.extension = b''
    done += [rest, booth]
solid = B.collision
for low, high in (((hx0, hy0, 0.0), (hx1, hy1 + 0.05, HALL_H)), ((x0 - 0.01, hy1, 0.0), (px1 + 0.01, y1, FOYER_H)),
                  ((0.45, y1 - 0.05, 0.0), (6.75, 7.06, 2.72)),                    # the recess in front of the doors, and the booth
                  ((BACK[0], -6.66, 0.0), (BACK[1], hy0 + 0.05, DOOR_HIGH))):
    solid = cut.collision(solid, low, high)
# The green panel of the booth is solid.
for a, b in zip(BOOTH_FACE, BOOTH_FACE[1:]):
    q = np.array([(*a, 0), (*b, 0), (*b, SILL_BOOTH), (*a, SILL_BOOTH)], float)
    solid.add_faces(q, np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), int(solid.mat[0]) if len(solid.mat) else 4)
p.change_building(done, solid)

# ---------------------------------------------------------------------------------------------------- the zone
low = local((hx0 + hx1) / 2, 0.0, 0.0)
HALF_X, HALF_Y = (hx1 - hx0) / 2 + 0.3, 6.75
centre = local((hx0 + hx1) / 2, 0.1, 0.0)
box = '%.2f,%.2f,%.1f, %.2f,%.2f,%.1f' % (centre[0] - HALF_X, centre[1] - HALF_Y, B.position[2] - 0.9,
                                          centre[0] + HALF_X, centre[1] + HALF_Y, B.position[2] + 4.6)


def node(x, y, z=F):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z))


def turn(heading):
    """A heading in the building (0 looks to the front, +y; 90 to -x, the screen) as a heading of the game."""
    return (heading + ANGLE) % 360


NODES = [(-6.0, 9.0), (1.66, 8.2), (1.66, 6.9), (1.66, 5.4), (3.5, 4.65), (6.0, 4.4), (8.3, 4.6), (0.9, 4.6), (5.5, 8.6)]
LINKS = '1-2,2-3,3-4,4-5,5-6,6-7,4-8,2-9'
SPOTS = [(8, 90), (7, 0), (6, 180)]      # reads the posters, at the drinks machines, at the posters beside the counter
CLERK = (3.05, 3.08)
p.ini = '''[Indoor.CinemaAngelPine]
Box=%s
Rotation=%.4f
NameText=Angel Pine Cinema
Sky=4
Windows=1

[Shop.CinemaAngelPine]
Center=%s
PickRadius=30
Max=2
Interval=25,60
Clerk=56, %s, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(3.5, 4.6), node(*CLERK, F + 1.0), turn(0), node(-25.7, 5.8), node(-24.7, 1.8),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(180))
# People who are there already when CJ arrives. (model, (x, y), height of the feet above the floor, heading, animation).
# The loops of FOOD have the body 0.3 m lower than the others, so those people are placed higher.
seat_y = lambda block, i: BLOCKS[block] + (i - 1.5) * SEAT
CROWD = [(161, (ROWS[1], seat_y(0, 2)), 0.0, 90, 'INT_OFFICE, OFF_Sit_Watch'),
         (157, (ROWS[2], seat_y(1, 1)), 0.32, 90, 'FOOD, FF_Sit_Eat1'),
         (31, (ROWS[3], seat_y(1, 2)), 0.0, 90, 'INT_HOUSE, LOU_Loop'),
         (44, (ROWS[4], seat_y(0, 1)), 0.0, 90, 'INT_OFFICE, OFF_Sit_Bored_Loop'),
         (133, (ROWS[5], seat_y(1, 0)), 0.0, 90, 'INT_OFFICE, OFF_Sit_Idle_Loop'),
         (93, (0.95, 3.45), 0.0, 90, 'COP_AMBIENT, Coplook_think')]        # looks at the poster by the bench
p.ini += '\n[Crowd.CinemaAngelPine]\nCenter=%s\n' % node(3.0, 0.0, F + 1.0) + ''.join(
    'Ped%d=%d, %s, %.0f\nPed%dAnim=%s\n' % (i + 1, model, node(*at, F + up), turn(h), i + 1, anim)
    for i, (model, at, up, h, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- what must work
p.street = local(1.66, 9.5, 0.5)
for a, b in FRONTS:
    mid = (a + b) / 2
    p.opening((mid - DOOR_WIDE / 2, y1, F), (mid + DOOR_WIDE / 2, RECESS_Y + 0.02, DOOR_HIGH))
    p.opening((a, y1, DOOR_HIGH + 0.07), (b, RECESS_Y + 0.02, 2.45))
    p.opening((a, y1, 0.45), (mid - DOOR_WIDE / 2 - 0.045, RECESS_Y + 0.02, DOOR_HIGH))
    p.opening((mid + DOOR_WIDE / 2 + 0.045, y1, 0.45), (b, RECESS_Y + 0.02, DOOR_HIGH))
p.opening((BOOTH[0], y1, SILL_BOOTH), (BOOTH[1], 7.0, TOP_BOOTH))
# Each side of the booth is its own window, two of them at an angle.
for a, b in zip(BOOTH_FACE, BOOTH_FACE[1:]):
    along, out = booth_side(a, b)
    p.opening((0.0, -0.30, SILL_BOOTH), (float(np.linalg.norm(np.array(b) - a)), 0.02, TOP_BOOTH))
    origin = local(*a, 0.0)
    rows = np.array([local(*(np.array(a) + along), 0.0) - origin, local(*(np.array(a) + out), 0.0) - origin, (0.0, 0.0, 1.0)])
    p.openings[-1].update(rows=rows, origin=origin)
p.opening((BACK[0], BACK_Y, F), (BACK[1], hy0, DOOR_HIGH))
p.opening((WALL_X, STAFF_DOOR[0], F), (WALL_X + WALL_T, STAFF_DOOR[1], STAFF_DOOR[3]), 0)
p.goals = {name: local(*q) for name, q in {
    'left front door': (1.66, 5.6, 0.3), 'right front door': (5.5, 5.6, 0.3), 'in front of the counter': (3.5, 4.65, 0.3),
    'behind the counter': (CLERK[0], CLERK[1], 0.3), 'at the drinks': (8.2, 4.7, 0.3), 'passage': (10.45, 4.2, 0.3),
    'back of the hall': (10.45, 0.6, 0.3), 'middle aisle at the screen': (-1.6, AISLE_Y, 0.3), 'between two rows': (4.25, BLOCKS[0], 0.3),
    'between two rows on the other side': (2.8, BLOCKS[1], 0.3), 'by the exit': (7.1, -5.6, 0.3),
    'projection room': (12.3, 0.0, 0.3), 'at the rewind table': (12.15, 0.75, 0.3),
    'outside the exit': (7.1, -8.0, 0.3)}.items()}
EYES = [local(*q) for q in ((1.66, 5.2, 1.7), (5.5, 5.2, 1.7), (3.5, 4.6, 1.6), (8.4, 4.0, 1.7), (0.4, 4.4, 1.6), (10.45, 4.0, 1.7),
                            (10.45, 0.6, 1.7), (7.1, -5.6, 1.7), (-1.6, -2.0, 1.7), (4.2, -5.6, 1.7), (4.2, 1.8, 1.7), (10.6, -2.0, 1.7), (12.2, 0.4, 1.7), (12.0, -2.9, 1.7), (10.6, 1.0, 1.7),
                            (3.55, 5.75, 1.7), (2.9, 3.05, 1.7))]
p.explain('sw_wind05 is still painted glass', 'All glass of the ticket booth is cut out and replaced by real panes. What is left of the '
          'texture is the green metal panel below the window.')


def look(eye, target, size=(800, 500), fov=75, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def progress():
    """The building without its roof."""
    path = os.path.join(p.save(), 'progress.png')
    picture = look((4.6, 14.0, 14.5), (4.6, -0.6, 0.0), (1600, 900), 68, cut=B.position[2] + 2.65)
    picture.save(path + '.new.png')
    os.replace(path + '.new.png', path)


if __name__ == '__main__':
    print(p.save(), 'zone box:', box)
    progress()
    if '--quick' not in sys.argv:
        problems = p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
