"""A retired airliner in the aircraft graveyard of Verdant Meadows. Its former stewardess bought it for one dollar and lives in it.

The plane is the middle section of one of the wrecks in the model bonyrd_block3_. We change only this one instance with a [Map] Swap.
Everything inside is described in the frame of the fuselage: u across (+ is east), v along (+ is north, the cockpit) and h above the
cabin floor. The fuselage lies 5 degrees off the axes of the building."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import checks
import dff
import flat
import life
import music
import pictures
import scene
import stairs
import txd
import visible
from place import Place

p = Place('PlaneHome', 'bonyrd_block3_', (176.8, 2641.5), 100300)
building = p.building

GROUND = -0.02                  # the desert, in the frame of the building
F = GROUND + 1.2                # the cabin floor
ANG = -5.0                      # the direction of the fuselage
CENTRE = np.array((-5.89, 0.68))  # the middle of the fuselage, in the frame of the building
SOUTH, NORTH = -8.0, 7.9        # the ends of the skin of the fuselage
AFT, FRONT = -7.85, 7.75        # the inner walls at both ends

_a = math.radians(ANG)
ROWS = np.array(((math.cos(_a), math.sin(_a), 0), (-math.sin(_a), math.cos(_a), 0), (0, 0, 1.0)))


def B(u, v, h=0.0):
    """A point of the fuselage in the frame of the building."""
    q = np.array((u, v, 0.0)) @ ROWS
    return np.array((q[0] + CENTRE[0], q[1] + CENTRE[1], F + h))


def W(u, v, h=0.0):
    return p.world(B(u, v, h))[0]


# ------------------------------------------------------------------------------------------------------------- the shape

# The cabin lining: (height above the floor, half width).
LINING = ((0.0, 1.46), (0.35, 1.56), (0.9, 1.62), (1.4, 1.60), (1.95, 1.44), (2.35, 1.05), (2.52, 0.45), (2.55, 0.0))
# The skin outside: (height above the ground, half width), measured on the model of the game.
SKIN = ((-0.07, 0.0), (0.11, 0.72), (0.58, 1.29), (1.29, 1.68), (2.16, 1.82), (3.02, 1.68), (3.73, 1.29), (4.22, 0.71), (4.39, 0.0))


def inner(h):
    return float(np.interp(h, [q[0] for q in LINING], [q[1] for q in LINING]))


def outer(h):
    return float(np.interp(h + F - GROUND, [q[0] for q in SKIN], [q[1] for q in SKIN]))


DOOR_V, DOOR_HIGH = 0.9, 2.07
DOOR_HOLE = (DOOR_V - 0.445, DOOR_V + 0.445)
# The round windows: (side, place along the fuselage). -1 is west.
WINDOWS = [(-1, v) for v in (-6.65, -3.2, -1.5, 0.95, 3.6, 5.0)] + [(1, v) for v in (-6.65, -4.7, -0.75, 3.6, 5.0)]
WINDOW_H, WIDE, TALL = 1.2, 0.27, 0.33
# The windshield: (u from, u to, h from, h to).
SHIELD = ((-0.40, 0.40, 1.13, 1.85), (-1.12, -0.52, 1.13, 1.72), (0.52, 1.12, 1.13, 1.72))


def octagon(v, h, shrink=1.0):
    a, b = WIDE * shrink, TALL * shrink
    return [(v + x * a, h + y * b) for x, y in ((1, .45), (.55, 1), (-.55, 1), (-1, .45), (-1, -.45), (-.55, -1), (.55, -1), (1, -.45))]


def halfplanes(ring, axes):
    """A convex hole, as planes (normal, offset) with normal @ q <= offset inside. ring: counter-clockwise points in the two `axes`."""
    out = []
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        n = np.zeros(3)
        n[axes[0]], n[axes[1]] = y1 - y0, x0 - x1
        out.append((n, n[axes[0]] * x0 + n[axes[1]] * y0))
    return out


def clip(points, rows, n, offset):
    """The part of a polygon with n @ q <= offset. points: (k, anything), rows[:, :3] are positions."""
    out = []
    d = points[:, :3] @ n - offset
    for i in range(len(points)):
        j = (i + 1) % len(points)
        if d[i] <= 0:
            out.append(points[i])
        if (d[i] <= 0) != (d[j] <= 0):
            out.append(points[i] + (points[j] - points[i]) * d[i] / (d[i] - d[j]))
    return np.array(out) if len(out) >= 3 else None


def subtract(polygon, hole):
    """The pieces of a convex polygon around a convex hole."""
    out, rest = [], polygon
    for n, offset in hole:
        piece = clip(rest, None, -n, -offset)
        if piece is not None:
            out.append(piece)
        rest = clip(rest, None, n, offset)
        if rest is None:
            break
    return out


def rectangle(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------------------------------------------------- textures

# One texture with plain colours for everything that has no pattern, so that it costs one draw call.
COLOURS = {
    'white': (226, 224, 214), 'cream': (214, 201, 170), 'silver': (168, 170, 172), 'chrome': (205, 208, 212), 'dark': (46, 46, 50),
    'black': (20, 20, 22), 'navy': (34, 48, 92), 'blue': (62, 104, 150), 'teal': (58, 128, 122), 'red': (158, 48, 40),
    'orange': (198, 112, 40), 'gold': (188, 150, 62), 'green': (70, 116, 62), 'leaf': (86, 132, 52), 'wood': (122, 82, 48),
    'darkwood': (84, 54, 34), 'rose': (176, 96, 104), 'mustard': (176, 138, 46), 'brown': (104, 70, 50), 'glassjar': (170, 196, 186),
    'pink': (206, 154, 146), 'sand': (190, 164, 118), 'olive': (110, 108, 58), 'sky': (150, 180, 204), 'coffee': (68, 40, 24),
    'light': (255, 242, 200), 'amber': (255, 190, 80), 'lamp': (255, 250, 228), 'rubber': (32, 32, 34), 'linen': (232, 228, 216),
    'plum': (112, 62, 98), 'grey': (122, 122, 126),
}


def _swatches():
    rng = np.random.default_rng(7)
    a = np.zeros((256, 256, 3))
    for i, name in enumerate(COLOURS):
        x, y = i % 8 * 32, i // 8 * 32
        a[y:y + 32, x:x + 32] = np.array(COLOURS[name]) + rng.normal(0, 3.5, (32, 32, 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


p.texture('ar_ph_sw', _swatches(), plain=True)


def swatch(name):
    i = list(COLOURS).index(name)
    u, v = (i % 8 * 32 + 16) / 256, (i // 8 * 32 + 16) / 256
    return lambda pts: np.stack([u + (pts[:, 0] % 0.11) * 0.2, v + (pts[:, 2] % 0.11) * 0.2], 1)


for name, source in (('ar_ph_roof', ('jet_interior', 'mp_jet_roof')), ('ar_ph_wall', ('jet_interior', 'mp_bobbie_carpwhite')),
                     ('ar_ph_wood', ('jet_interior', 'mp_cj_wood5')), ('ar_ph_skin', ('boneyard', 'bonyrd_skin1')),
                     ('ar_ph_carpet', ('gb_bedrmrugs01', 'gb_rugbedroom03')), ('ar_ph_rug', ('gb_bedrmrugs01', 'gb_rugbedroom02')),
                     ('ar_ph_cockpit', ('jet_interior', 'mp_jet_cockpit')), ('ar_ph_cloth', ('gb_bedroomclths01', 'gb_clothesbed04')),
                     ('ar_ph_cloth2', ('gb_bedroomclths01', 'gb_clothesbed05'))):
    p.texture(name, like=source)


def font(size, name='arial'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def write(d, box, text, size, fill, name='arial', spacing=4):
    """Text in the middle of a box, made smaller until it fits."""
    while True:
        f = font(size, name)
        l, t, r, b = d.multiline_textbbox((0, 0), text, f, spacing=spacing, align='center')
        if (r - l <= (box[2] - box[0]) * 0.92 and b - t <= (box[3] - box[1]) * 0.92) or size < 9:
            break
        size -= 1
    d.multiline_text(((box[0] + box[2] - r - l) / 2, (box[1] + box[3] - b - t) / 2), text, fill, f, spacing=spacing, align='center')


# The papers and signs on one sheet: name -> (left, top, right, bottom) in pixels.
AREA = {'ticket': (0, 0, 512, 256), 'sale': (512, 0, 896, 512), 'mat': (0, 256, 512, 448), 'upright': (0, 448, 512, 576),
        'first': (0, 576, 384, 672), '3A': (896, 0, 1024, 96), '3B': (896, 96, 1024, 192), '4A': (896, 192, 1024, 288),
        '4B': (896, 288, 1024, 384), 'lavatory': (512, 512, 896, 608), 'note': (0, 672, 256, 928), 'belt': (256, 672, 768, 768),
        'photo': (512, 768, 896, 1024), 'exit': (896, 384, 1024, 448)}


def _papers():
    im = Image.new('RGB', (1024, 1024), (200, 196, 180))
    d = ImageDraw.Draw(im)
    ink, navy, red = (40, 36, 34), (30, 44, 88), (150, 40, 30)
    # The ticket that was never used.
    x0, y0, x1, y1 = AREA['ticket']
    d.rectangle((x0, y0, x1, y1), (236, 228, 200))
    d.rectangle((x0, y0, x1, y0 + 56), (196, 112, 40))
    write(d, (x0, y0, x1, y0 + 56), 'GOLDEN POPPY AIRWAYS', 40, (250, 244, 220), 'arialbd')
    write(d, (x0, y0 + 58, x1, y0 + 100), 'PASSENGER TICKET  -  2 PERSONS', 28, ink, 'arialbd')
    write(d, (x0, y0 + 102, x1, y0 + 146), 'LOS SANTOS  to  VICE CITY', 36, navy, 'arialbd')
    write(d, (x0, y0 + 148, x1, y0 + 184), 'SEATS 4A + 4B    14 JUNE 1979', 27, ink, 'cour')
    d.line((x0 + 20, y0 + 190, x1 - 20, y0 + 190), ink, 2)
    write(d, (x0, y0 + 194, x1, y1 - 4), 'we go next summer. promise.  - R.', 34, navy, 'segoepr')
    # The bill of sale.
    x0, y0, x1, y1 = AREA['sale']
    d.rectangle((x0, y0, x1, y1), (232, 224, 196))
    d.rectangle((x0 + 14, y0 + 14, x1 - 14, y1 - 14), outline=ink, width=3)
    write(d, (x0, y0 + 30, x1, y0 + 90), 'BILL OF SALE', 44, ink, 'timesbd')
    write(d, (x0 + 20, y0 + 100, x1 - 20, y0 + 250), 'One airliner, section of,\nas it lies.\nNo engines. No wheels.\nNo warranty.', 30, ink, 'times', 10)
    write(d, (x0, y0 + 270, x1, y0 + 330), 'PRICE:  $1.00', 44, red, 'courbd')
    write(d, (x0 + 30, y0 + 340, x1 - 30, y0 + 400), 'Received with thanks', 28, ink, 'times')
    write(d, (x0 + 30, y0 + 400, x1 - 30, y0 + 470), 'M. Hale', 46, navy, 'segoesc')
    d.line((x0 + 70, y0 + 470, x1 - 70, y0 + 470), ink, 2)
    # The doormat.
    x0, y0, x1, y1 = AREA['mat']
    d.rectangle((x0, y0, x1, y1), (112, 82, 46))
    rng = np.random.default_rng(3)
    for _ in range(2600):
        x, y = rng.integers(x0, x1 - 3), rng.integers(y0, y1 - 3)
        d.line((x, y, x + 2, y + 2), tuple(int(c + rng.integers(-18, 18)) for c in (122, 90, 52)))
    d.rectangle((x0 + 12, y0 + 12, x1 - 12, y1 - 12), outline=(40, 30, 20), width=6)
    write(d, (x0, y0 + 16, x1, y0 + 100), 'GOLDEN POPPY', 66, (34, 24, 14), 'arialbd')
    write(d, (x0, y0 + 100, x1, y1 - 16), 'A I R W A Y S', 48, (34, 24, 14), 'arialbd')
    for name, text, ground, colour, size in (('upright', 'PLEASE RETURN YOUR SEAT\nTO THE UPRIGHT POSITION', navy, (244, 240, 224), 40),
                                             ('first', 'FIRST CLASS', (90, 28, 36), (228, 196, 120), 50),
                                             ('lavatory', 'LAVATORY', (214, 214, 208), ink, 50),
                                             ('belt', 'FASTEN SEAT BELT WHILE SEATED', (36, 36, 40), (255, 190, 80), 34),
                                             ('exit', 'EXIT', red, (250, 244, 230), 44)):
        d.rectangle(AREA[name], ground)
        write(d, AREA[name], text, size, colour, 'arialbd', 8)
    for name in ('3A', '3B', '4A', '4B'):
        d.rectangle(AREA[name], (220, 220, 214))
        write(d, AREA[name], name, 70, ink, 'arialbd')
    x0, y0, x1, y1 = AREA['note']
    d.rectangle(AREA['note'], (240, 232, 150))
    write(d, AREA['note'], 'Tue + Fri\nwater truck\n\nwind from west:\ntake washing in!', 34, navy, 'segoepr', 6)
    # A photo of the desert airstrip as it was, from the game. She flew from here.
    x0, y0, x1, y1 = AREA['photo']
    im.paste((236, 232, 220), AREA['photo'])
    im.paste(pictures.photo((300, 2440, 45), (400, 2520, 20), (x1 - x0 - 24, y1 - y0 - 56), lod=True, old=True), (x0 + 12, y0 + 12))
    write(d, (x0, y1 - 44, x1, y1), 'the old strip, summer of 68', 26, ink, 'segoepr')
    return im


p.texture('ar_ph_paper', _papers())


# Postcards from her flights: a caption, then where the camera stands and where it looks, and how far around it sees.
CARDS = (('LAS VENTURAS', (2150, 800, 120), (2110, 1500, 30), 700), ('LOS SANTOS', (1150, -1750, 160), (1560, -1320, 90), 600),
         ('SAN FIERRO', (-1450, 500, 140), (-1900, 750, 60), 650), ('MOUNT CHILIAD', (-1850, -1250, 520), (-2300, -1650, 440), 900),
         ('SHERMAN DAM', (-600, 2250, 75), (-720, 2050, 45), 500))
CARD_W, CARD_H = 240, 168                                   # one postcard on the sheet of 512 x 512


def _cards():
    im = Image.new('RGB', (512, 512), (232, 228, 214))
    for i, (caption, eye, target, radius) in enumerate(CARDS):
        card = pictures.photo(eye, target, (CARD_W, CARD_H), radius=radius, lod=True)
        ImageDraw.Draw(card).text((10, CARD_H - 8), caption, (255, 250, 232), font(22, 'arialbd'), anchor='ls', stroke_width=2,
                                  stroke_fill=(40, 30, 24))
        im.paste(card, ((i % 2) * CARD_W, (i // 2) * CARD_H))
    return im


p.texture('ar_ph_cards', _cards())


def _map():
    """The state, with a thread for each journey of a whole life."""
    low, high, size = (-3000, -3000), (3000, 3000), (940, 940)
    im = Image.new('RGB', (1024, 1024), (216, 204, 168))
    im.paste(pictures.state_map(low, high, size), (42, 42))
    d = ImageDraw.Draw(im)
    at = lambda x, y: tuple(np.add(pictures.on_map(x, y, low, high, size), 42))
    home = at(176, 2641)
    ends = [at(1680, -2300), at(-1350, -200), at(1600, 1450), at(-2300, 2300), at(2400, 300), (1010, 130), (1010, 620), (14, 300), (14, 880),
            (600, 1010)]
    colours = ((190, 30, 30), (240, 200, 40), (30, 60, 150), (240, 240, 240))
    for i, end in enumerate(ends):
        d.line((*home, *end), colours[i % 4], 4)
        d.ellipse((end[0] - 9, end[1] - 9, end[0] + 9, end[1] + 9), colours[i % 4], (20, 20, 20), 2)
    d.ellipse((home[0] - 15, home[1] - 15, home[0] + 15, home[1] + 15), (200, 30, 30), (255, 255, 255), 4)
    for text, spot in (('LIBERTY CITY', (880, 100)), ('VICE CITY', (900, 650)), ('HOME', (home[0] + 62, home[1] - 26))):
        f = font(36, 'segoepr')
        box = d.textbbox(spot, text, f, anchor='mm')
        d.rectangle((box[0] - 6, box[1] - 4, box[2] + 6, box[3] + 4), (236, 228, 200))
        d.text(spot, text, (40, 36, 34), f, anchor='mm')
    return im


p.texture('ar_ph_map', _map())


# ------------------------------------------------------------------------------------------------------------- modelling

class M(flat.Model):
    """A model in the frame of the fuselage."""

    def poly(self, points, facing, texture, uv=None, light=(178, 126), solid=False):
        points = np.asarray(points, float)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if np.linalg.norm(n) < 1e-7:
            return
        facing = n if facing is None else facing
        facing = n / np.linalg.norm(n) * (1 if np.dot(n, facing) >= 0 else -1)
        if texture in COLOURS:
            uv, texture = swatch(texture), 'ar_ph_sw'
        elif uv is None:
            k = 0.6
            uv = lambda pts: np.stack([(pts[:, 0] + pts[:, 1]) * k, -pts[:, 2] * k], 1)
        self.face(points, facing, texture, uv, light, solid)

    def cube(self, u, v, h, texture, skip='', solid=False, light=(178, 126), uv=None):
        """A box between two values of u, v and h. skip: 'b' bottom, 't' top, 'u' 'U' 'v' 'V' the low and high sides."""
        u0, u1, v0, v1, z0, z1 = *u, *v, *h
        for key, n, q in (('u', (-1, 0, 0), ((u0, v0, z0), (u0, v1, z0), (u0, v1, z1), (u0, v0, z1))),
                          ('U', (1, 0, 0), ((u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1))),
                          ('v', (0, -1, 0), ((u0, v0, z0), (u1, v0, z0), (u1, v0, z1), (u0, v0, z1))),
                          ('V', (0, 1, 0), ((u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1))),
                          ('b', (0, 0, -1), ((u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0))),
                          ('t', (0, 0, 1), ((u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)))):
            if key not in skip:
                self.poly(q, n, texture, uv, light)
        if solid:
            self.block(u, v, h)

    def block(self, u, v, h):
        """Collision only: a box."""
        u0, u1, v0, v1, z0, z1 = *u, *v, *h
        for q in (((u0, v0, z0), (u0, v1, z0), (u0, v1, z1), (u0, v0, z1)), ((u1, v0, z0), (u1, v0, z1), (u1, v1, z1), (u1, v1, z0)),
                  ((u0, v0, z0), (u0, v0, z1), (u1, v0, z1), (u1, v0, z0)), ((u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)),
                  ((u0, v0, z1), (u0, v1, z1), (u1, v1, z1), (u1, v0, z1))):
            self.collide(np.array(q, float), both=True)

    def rod(self, path, radius, texture, sides=6, caps=False, light=(178, 126)):
        path = np.asarray(path, float)
        rings = []
        for i, q in enumerate(path):
            d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
            d /= np.linalg.norm(d)
            a = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
            a /= np.linalg.norm(a)
            b = np.cross(d, a)
            rings.append([q + radius * (a * math.cos(t) + b * math.sin(t)) for t in np.arange(sides) * 2 * math.pi / sides])
        for i in range(len(path) - 1):
            for k in range(sides):
                j = (k + 1) % sides
                quad = [rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]]
                self.poly(quad, np.mean(quad, 0) - (path[i] + path[i + 1]) / 2, texture, light=light)
        if caps:
            self.poly(rings[0], path[0] - path[1], texture, light=light)
            self.poly(rings[-1], path[-1] - path[-2], texture, light=light)

    def sheet(self, centre, right, up, name, light=(190, 140), texture='ar_ph_paper'):
        """A paper or sign, seen by someone for whom `right` goes to the right."""
        c, r, t = np.array(centre, float), np.array(right, float), np.array(up, float)
        q = [c - r - t, c + r - t, c + r + t, c - r + t]
        if name is None:
            uvs = ((0, 1), (1, 1), (1, 0), (0, 0))
        else:
            x0, y0, x1, y1 = AREA[name]
            uvs = [((x0 + 1) / 1024 if i in (0, 3) else (x1 - 1) / 1024, (y1 - 1) / 1024 if i < 2 else (y0 + 1) / 1024) for i in range(4)]
        table = {tuple(k.round(4)): uv for k, uv in zip(q, uvs)}
        self.face(np.array(q), np.cross(r, t), texture, lambda pts, table=table: np.array([table[tuple(k.round(4))] for k in pts]), light)

    def put(self, name, collision=True):
        solid = self.solid if collision else None
        return p.make([dff.merge(self.parts())], (CENTRE[0], CENTRE[1], 0), solid, rows=ROWS, name=name) if self.faces else None

    def face(self, points, facing, texture, uv, light=(178, 126), solid=False):
        """Points are (u, v, h). The model has its origin on the ground below the middle of the fuselage."""
        shift = np.array((0, 0, F))
        points = np.asarray(points, float)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if np.dot(n, facing) < 0:
            points = points[::-1]
        self.faces.setdefault(texture, []).append((points + shift, np.asarray(facing, float) / np.linalg.norm(facing),
                                                   lambda pts, uv=uv, shift=shift: uv(pts - shift), light))
        if solid:
            self.collide(points)

    def collide(self, points, both=False):
        points = np.asarray(points, float) + (0, 0, F)
        flat.Model.collide(self, points, both)


RIGHT_OF = {'north': (1, 0, 0), 'south': (-1, 0, 0), 'east': (0, -1, 0), 'west': (0, 1, 0)}  # for who looks that way
UP = (0, 0, 1)


def scaled(a, k):
    return tuple(np.array(a, float) * k)


def sheet(m, name, centre, looking, wide, high=None):
    """looking: the direction in which the reader looks."""
    x0, y0, x1, y1 = AREA[name]
    high = high or wide * (y1 - y0) / (x1 - x0)
    m.sheet(centre, scaled(RIGHT_OF[looking], wide / 2), (0, 0, high / 2), name)


# ------------------------------------------------------------------------------------------------------------- the fuselage

def open_skin(part):
    """The skin of the fuselage in the model of the game, with the holes for the door and the windows."""
    local = part.v - (CENTRE[0], CENTRE[1], 0)
    turned = local @ ROWS.T  # (u, v, z of the building)
    columns = [turned, part.uv, part.normal if part.normal is not None else np.zeros((len(part.v), 3))]
    columns += [np.asarray(c, float) for c in (part.day, part.night) if c is not None]
    table = np.hstack(columns)
    holes = [(1, halfplanes(rectangle(*DOOR_HOLE, F - 0.02, F + DOOR_HIGH), (1, 2)))]
    holes += [(side, halfplanes(octagon(v, F + WINDOW_H), (1, 2))) for side, v in WINDOWS]
    out_v, out_t, out_mat = [], [], []
    for i, f in enumerate(part.t):
        polygons = [table[f]]
        middle = turned[f].mean(0)
        if part.materials[part.mat[i]]['texture'].startswith('bonyrd_skin') and abs(middle[0]) < 2.0 and abs(middle[1]) < 9.5:
            for side, hole in holes:
                polygons = [piece for q in polygons for piece in (subtract(q, hole) if (q[:, 0].mean() * side > 0) else [q])]
        for q in polygons:
            base = len(out_v)
            out_v.extend(q)
            for k in range(1, len(q) - 1):
                out_t.append((base, base + k, base + k + 1))
                out_mat.append(part.mat[i])
    v = np.array(out_v)
    position = v[:, :3] @ ROWS + (CENTRE[0], CENTRE[1], 0)
    o, extra = 8, []
    for c in (part.day, part.night):
        extra.append(None if c is None else np.clip(np.round(v[:, o:o + 4]), 0, 255).astype(np.uint8))
        o += 4 * (c is not None)
    new = dff.Part(position, out_t, out_mat, part.materials, v[:, 3:5], None if part.normal is None else v[:, 5:8], extra[0], extra[1],
                   part.name, b'', part.flags)
    new.render = part.render
    return new


def fuselage_collision(c):
    """Without the old collision of this fuselage. Our models bring the floor, the walls and the skin."""
    import col
    out = col.Collision(c.name, c.model)
    q = (c.v - (CENTRE[0], CENTRE[1], 0)) @ ROWS.T
    keep = []
    for i, f in enumerate(c.t):
        t = q[f]
        keep.append(not ((abs(t[:, 0]) < 1.9).all() and (abs(t[:, 1]) < 10).all() and t[:, 2].max() > 0.5))
    keep = np.array(keep)
    out.add(c.v, c.t[keep], c.mat[keep], c.light[keep])
    return out


copy = scene.Thing(building.name, building.archive, building.position, building.rows, [open_skin(q) for q in building.parts],
                   fuselage_collision(building.collision), building.number, building.quaternion)
p.model(copy, 'ar_planehome_hull')
p.context[p.context.index(building)] = p.building = copy
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, copy.number, *building.position))
# The kit looks up the draw distance of the building by its number. The copy has the map data of the original.
assets.models()[copy.number] = (copy.name, copy.archive) + tuple(assets.models()[building.number][2:])

# ------------------------------------------------------------------------------------------------------------- the shell

shell, panes, soft, ends = M(p), M(p), M(p), M(p)      # ends: what is seen only from outside
heights = [q[0] for q in LINING]

# The lining of both sides, with the door and the windows.
holes = {1: [halfplanes(rectangle(*DOOR_HOLE, -0.02, DOOR_HIGH), (1, 2))], -1: []}
for side, v in WINDOWS:
    holes[side].append(halfplanes(octagon(v, WINDOW_H), (1, 2)))
for side in (-1, 1):
    for (h0, w0), (h1, w1) in zip(LINING, LINING[1:]):
        cuts = np.linspace(AFT, FRONT, 14)
        for v0, v1 in zip(cuts, cuts[1:]):
            polygons = [np.array(((side * w0, v0, h0), (side * w0, v1, h0), (side * w1, v1, h1), (side * w1, v0, h1)))]
            for hole in holes[side]:
                polygons = [piece for q in polygons for piece in subtract(q, hole)]
            facing = (-side * (h1 - h0), 0, -(w0 - w1) - 0.001)
            texture = 'ar_ph_wood' if h1 <= 0.36 else ('ar_ph_wall' if h1 <= 1.95 else 'ar_ph_roof')
            for q in polygons:
                shell.poly(q, facing, texture, light=(184, 132))
    # The thin frames of the lining, every 1.3 m, as in a real cabin.
    for v in np.arange(AFT + 0.55, FRONT, 1.3):
        if any(s == side and abs(v - at) < WIDE + 0.06 for s, at in WINDOWS) or (side == 1 and DOOR_HOLE[0] - 0.08 < v < DOOR_HOLE[1] + 0.08):
            continue
        for (h0, w0), (h1, w1) in zip(LINING, LINING[1:]):
            soft.poly(((side * (w0 - 0.006), v - 0.025, h0), (side * (w0 - 0.006), v + 0.025, h0), (side * (w1 - 0.006), v + 0.025, h1),
                       (side * (w1 - 0.006), v - 0.025, h1)), (-side, 0, 0), 'cream')

# The walls as collision: long faces without the windows, only with the door.
for side in (-1, 1):
    for (h0, w0), (h1, w1) in zip(LINING, LINING[1:]):
        polygons = [np.array(((side * w0, AFT, h0), (side * w0, FRONT, h0), (side * w1, FRONT, h1), (side * w1, AFT, h1)))]
        for hole in holes[side][:1 if side > 0 else 0]:
            polygons = [piece for q in polygons for piece in subtract(q, hole)]
        for q in polygons:
            shell.collide(q, both=True)

# The floor and the runner in the aisle.
shell.poly(((-1.47, AFT, 0), (1.47, AFT, 0), (1.47, FRONT, 0), (-1.47, FRONT, 0)), UP, 'ar_ph_carpet',
           lambda q: np.stack([q[:, 0] * 0.55 + 0.1, q[:, 1] * 0.55], 1), (170, 120))
shell.collide(np.array(((-1.5, AFT, 0), (1.5, AFT, 0), (1.5, FRONT, 0), (-1.5, FRONT, 0))), both=True)
soft.poly(((0.28, AFT + 0.02, 0.006), (0.98, AFT + 0.02, 0.006), (0.98, 2.18, 0.006), (0.28, 2.18, 0.006)), UP, 'ar_ph_rug',
          lambda q: np.stack([0.54 + (q[:, 0] - 0.28) * 0.6, q[:, 1] * 0.5], 1), (170, 120))

# The windows: the frame through both walls, the pane, and a curtain.
for side, v in WINDOWS:
    ring = octagon(v, WINDOW_H)
    ins = [np.array((side * inner(h), a, h)) for a, h in ring]
    outs = [np.array((side * (outer(h) + 0.004), a, h)) for a, h in ring]
    for i in range(8):
        j = (i + 1) % 8
        mid = np.array((0, v - (ring[i][0] + ring[j][0]) / 2, WINDOW_H - (ring[i][1] + ring[j][1]) / 2))
        shell.poly((ins[i], ins[j], outs[j], outs[i]), mid, 'silver')
        # The rim around the window, inside and outside.
        for points, w, out, texture in ((ins, inner, -side, 'white'), (outs, lambda h: outer(h) + 0.004, side, 'chrome')):
            big = octagon(v, WINDOW_H, 1.2)
            shift = -side * 0.008 if out == -side else side * 0.008
            q = [points[i] + (shift, 0, 0), points[j] + (shift, 0, 0), np.array((side * w(big[j][1]) + shift, big[j][0], big[j][1])),
                 np.array((side * w(big[i][1]) + shift, big[i][0], big[i][1]))]
            (soft if out == -side else ends).poly(q, (out, 0, 0), texture)
    glass = [(a + b) / 2 for a, b in zip(ins, outs)]
    panes.poly(glass, (side, 0, 0), flat.GLASS, lambda q: np.zeros((len(q), 2)))
    panes.poly(glass, (-side, 0, 0), flat.GLASS, lambda q: np.zeros((len(q), 2)))
    panes.collide(np.array(glass), both=True)
    # A curtain drawn to each side, on a brass rod.
    cloth = 'mustard' if v > 2.2 else ('teal' if v > -5.5 else 'rose')
    soft.rod([(side * (inner(1.6) - 0.04), v - 0.42, 1.6), (side * (inner(1.6) - 0.04), v + 0.42, 1.6)], 0.008, 'gold', 4)
    for end in (-1, 1):
        for k in range(4):
            a0, a1 = v + end * (0.24 + 0.045 * k), v + end * (0.24 + 0.045 * (k + 1))
            d0, d1 = (0.045 if k % 2 else 0.02), (0.02 if k % 2 else 0.045)
            for h0, h1 in ((0.82, 1.2), (1.2, 1.6)):
                for face in (-side, side):
                    soft.poly(((side * (inner(h0) - d0), a0, h0), (side * (inner(h0) - d1), a1, h0), (side * (inner(h1) - d1), a1, h1),
                               (side * (inner(h1) - d0), a0, h1)), (face, 0, 0), cloth, light=(186, 134) if k % 2 else (160, 112))


# The walls across the cabin.
def across(m, v, facing, texture, holes=(), solid=False):
    for (h0, w0), (h1, w1) in zip(LINING, LINING[1:]):
        polygons = [np.array(((-w0, v, h0), (w0, v, h0), (w1, v, h1), (-w1, v, h1)))]
        for hole in holes:
            polygons = [piece for q in polygons for piece in subtract(q, halfplanes(rectangle(*hole), (0, 2)))]
        for q in polygons:
            m.poly(q, (0, facing, 0), texture, light=(180, 128))
            if solid:
                m.collide(q, both=True)


def partition(v, hole, south, north):
    across(shell, v, -1, south, [hole])
    across(shell, v + 0.08, 1, north, [hole])
    u0, u1, h0, h1 = hole
    shell.block((-1.6, u0), (v, v + 0.08), (0.0, 2.5))
    shell.block((u1, 1.6), (v, v + 0.08), (0.0, 2.5))
    shell.block((u0, u1), (v, v + 0.08), (h1, 2.5))
    for u, f in ((u0, 1), (u1, -1)):
        shell.poly(((u, v, 0), (u, v + 0.08, 0), (u, v + 0.08, h1), (u, v, h1)), (f, 0, 0), 'ar_ph_wood')
    shell.poly(((u0, v, h1), (u1, v, h1), (u1, v + 0.08, h1), (u0, v + 0.08, h1)), (0, 0, -1), 'ar_ph_wood')


LAV_V, CURTAIN_V, COCKPIT_V = -5.5, 2.2, 5.7
partition(LAV_V, (-0.445, 0.445, -0.01, 2.07), 'ar_ph_wall', 'ar_ph_wall')
partition(CURTAIN_V, (0.12, 1.12, -0.01, 2.07), 'ar_ph_wall', 'ar_ph_wall')
partition(COCKPIT_V, (-0.47, 0.47, -0.01, 2.07), 'ar_ph_wall', 'silver')

# The ends: the lining, the skin outside, and the windshield at the north end.
across(shell, AFT, 1, 'ar_ph_wall')
across(shell, FRONT, -1, 'silver', SHIELD)
shell.block((-1.6, 1.6), (AFT - 0.1, AFT), (0.0, 2.5))
shell.block((-1.6, 1.6), (FRONT, NORTH), (0.0, 1.2))


def skin_ring(v):
    right = [(w, v, z - (F - GROUND)) for z, w in SKIN]
    left = [(-w, v, z - (F - GROUND)) for z, w in SKIN]
    return np.array(right + left[::-1][1:-1])


for v, facing, holes_ in ((SOUTH, -1, ()), (NORTH, 1, SHIELD)):
    polygons = [skin_ring(v)]
    for hole in holes_:
        polygons = [piece for q in polygons for piece in subtract(q, halfplanes(rectangle(*hole), (0, 2)))]
    for q in polygons:
        ends.poly(q, (0, facing, 0), 'ar_ph_skin', lambda pts: np.stack([pts[:, 0] * 0.25, -pts[:, 2] * 0.25], 1), (150, 70))
        ends.collide(q, both=True)
for u0, u1, h0, h1 in SHIELD:
    for q, n in ((((u0, FRONT, h0), (u1, FRONT, h0), (u1, NORTH, h0), (u0, NORTH, h0)), UP),
                 (((u0, FRONT, h1), (u1, FRONT, h1), (u1, NORTH, h1), (u0, NORTH, h1)), (0, 0, -1)),
                 (((u0, FRONT, h0), (u0, NORTH, h0), (u0, NORTH, h1), (u0, FRONT, h1)), (1, 0, 0)),
                 (((u1, FRONT, h0), (u1, NORTH, h0), (u1, NORTH, h1), (u1, FRONT, h1)), (-1, 0, 0))):
        shell.poly(q, n, 'dark')
    g = ((u0, NORTH - 0.05, h0), (u1, NORTH - 0.05, h0), (u1, NORTH - 0.05, h1), (u0, NORTH - 0.05, h1))
    for f in (-1, 1):
        panes.poly(g, (0, f, 0), flat.GLASS, lambda q: np.zeros((len(q), 2)))
    panes.collide(np.array(g), both=True)

# The skin as collision, so that nobody walks into the fuselage and people can climb onto it.
for (z0, w0), (z1, w1) in zip(SKIN, SKIN[1:]):
    for side in (-1, 1):
        q = np.array(((side * w0, SOUTH, z0 - (F - GROUND)), (side * w0, NORTH, z0 - (F - GROUND)),
                      (side * w1, NORTH, z1 - (F - GROUND)), (side * w1, SOUTH, z1 - (F - GROUND))))
        polygons = [q]
        if side > 0:
            polygons = subtract(q, halfplanes(rectangle(*DOOR_HOLE, -0.02, DOOR_HIGH), (1, 2)))
        for piece in polygons:
            ends.collide(piece, both=True)

# The skin of the wreck ends in a ragged edge. A band closes what it leaves open before both end walls.
for v0, v1 in ((SOUTH, -7.45), (7.35, NORTH)):
    for (z0, w0), (z1, w1) in zip(SKIN, SKIN[1:]):
        for side in (-1, 1):
            q = [(side * 0.985 * w, v, 2.16 + 0.985 * (z - 2.16) - (F - GROUND)) for w, v, z in ((w0, v0, z0), (w0, v1, z0), (w1, v1, z1), (w1, v0, z1))]
            ends.poly(q, (side, 0, 0), 'ar_ph_skin', lambda pts: np.stack([pts[:, 1] * 0.25, -pts[:, 2] * 0.25], 1), (150, 70))

# The frame around the cabin door, from the lining to the plane of the door.
v0, v1 = DOOR_HOLE
U_IN, U_OUT = 1.40, 1.85
for v, f in ((v0, 1), (v1, -1)):
    shell.poly(((inner(1.0), v, 0), (U_OUT, v, 0), (U_OUT, v, DOOR_HIGH), (inner(1.0), v, DOOR_HIGH)), (0, f, 0), 'silver', solid=False)
    shell.block((U_IN, U_OUT), (v - 0.02 - f * 0.02, v + 0.02 - f * 0.02), (0.0, DOOR_HIGH))
    # The part of the frame that stands inside the cabin, seen from all sides.
    shell.cube((U_IN, inner(1.0)), sorted((v - f * 0.03, v)), (0.0, DOOR_HIGH), 'silver', skip='b')
shell.poly(((U_IN, v0, DOOR_HIGH), (U_OUT, v0, DOOR_HIGH), (U_OUT, v1, DOOR_HIGH), (U_IN, v1, DOOR_HIGH)), (0, 0, -1), 'silver')
shell.poly(((1.45, v0, 0.0), (U_OUT, v0, 0.0), (U_OUT, v1, 0.0), (1.45, v1, 0.0)), UP, 'chrome')
shell.collide(np.array(((1.4, v0, 0), (U_OUT, v0, 0), (U_OUT, v1, 0), (1.4, v1, 0))), both=True)
# Above the lintel, up to the lining, and the collar outside.
shell.poly(((U_IN, v0, DOOR_HIGH), (U_IN, v1, DOOR_HIGH), (inner(2.3), v1, 2.3), (inner(2.3), v0, 2.3)), (-1, 0, 0), 'silver')
for a, b, h0, h1 in ((v0 - 0.13, v0, -0.1, DOOR_HIGH + 0.13), (v1, v1 + 0.13, -0.1, DOOR_HIGH + 0.13), (v0, v1, DOOR_HIGH, DOOR_HIGH + 0.13)):
    ends.cube((1.625, U_OUT), (a, b), (h0, h1), 'chrome', skip='u')
sheet(soft, 'exit', (U_IN - 0.02, DOOR_V, 2.17), 'east', 0.36)

# The bulkhead signs and the things on the walls.
sheet(soft, 'first', (-0.55, CURTAIN_V - 0.006, 1.9), 'north', 0.7)
soft.cube((-1.02, -0.50), (CURTAIN_V - 0.015, CURTAIN_V), (0.95, 1.65), 'darkwood', skip='V')
sheet(soft, 'sale', (-0.76, CURTAIN_V - 0.02, 1.30), 'north', 0.46)
sheet(soft, 'lavatory', (0.0, LAV_V + 0.086, 2.19), 'south', 0.55)
sheet(soft, 'belt', (0.0, COCKPIT_V - 0.006, 2.22), 'north', 0.8)
# The postcards hang on the back of this wall.
for k, (u, h) in enumerate(((-1.12, 1.55), (-0.70, 1.62), (-0.28, 1.52), (-0.98, 1.18), (-0.52, 1.22))):
    soft.cube((u - 0.18, u + 0.18), (CURTAIN_V + 0.08, CURTAIN_V + 0.092), (h - 0.135, h + 0.135), 'white', skip='v')
    card = ((u - 0.15, CURTAIN_V + 0.095, h - 0.105), (u + 0.15, CURTAIN_V + 0.095, h - 0.105), (u + 0.15, CURTAIN_V + 0.095, h + 0.105),
            (u - 0.15, CURTAIN_V + 0.095, h + 0.105))
    x0, y0 = (k % 2) * CARD_W / 512, (k // 2) * CARD_H / 512
    soft.poly(card, (0, 1, 0), 'ar_ph_cards', lambda q, u=u, h=h, x0=x0, y0=y0: np.stack(
        [x0 + (u + 0.15 - q[:, 0]) / 0.3 * CARD_W / 512, y0 + (h + 0.105 - q[:, 2]) / 0.21 * CARD_H / 512], 1), (215, 175))

# The curtain before first class, drawn to the side.
soft.rod([(0.05, CURTAIN_V + 0.14, 2.05), (1.2, CURTAIN_V + 0.14, 2.05)], 0.012, 'gold', 5)
for k in range(6):
    a0, a1 = 0.08 + k * 0.05, 0.13 + k * 0.05
    d0, d1 = (0.17, 0.11) if k % 2 else (0.11, 0.17)
    for n in (-1, 1):
        soft.poly(((a0, CURTAIN_V + d0, 0.06), (a1, CURTAIN_V + d1, 0.06), (a1, CURTAIN_V + d1, 2.05), (a0, CURTAIN_V + d0, 2.05)), (0, n, 0),
                  'plum', light=(180, 128) if k % 2 else (150, 104))

# ------------------------------------------------------------------------------------------------------------- the overhead lockers

lockers = M(p)
BOOKS = ('red', 'navy', 'green', 'mustard', 'teal', 'plum', 'brown', 'orange', 'cream', 'blue')
rng = np.random.default_rng(11)


def books(m, side, v_from, v_to, h):
    v = v_from
    while v < v_to - 0.04:
        w, t = rng.uniform(0.028, 0.055), rng.uniform(0.17, 0.27)
        m.cube(sorted((side * 1.12, side * 1.3)), (v, v + w - 0.004), (h, h + t), BOOKS[rng.integers(len(BOOKS))], skip='b')
        v += w


def jar(m, u, v, h, r=0.055, tall=0.15, filling='orange'):
    m.rod([(u, v, h), (u, v, h + tall)], r, filling, 6, caps=True)
    m.rod([(u, v, h + tall), (u, v, h + tall + 0.035)], r * 0.75, 'gold', 5, caps=True)


def shoe(m, u, v, h, colour, side):
    """A shoe with its toe towards the aisle."""
    toe, heel = u - side * 0.09, u + side * 0.13
    m.cube(sorted((toe, heel)), (v, v + 0.09), (h, h + 0.045), colour, skip='b')
    m.cube(sorted((heel - side * 0.09, heel)), (v + 0.005, v + 0.085), (h + 0.045, h + 0.12), colour, skip='b')


BIN_LOW, BIN_HIGH = 1.74, 2.12


def bins(side, v_from, v_to, contents):
    """A run of overhead lockers. contents: one entry for each locker: None is shut, else 'books', 'jars', 'shoes' or 'linen' and open."""
    wide = (v_to - v_from) / len(contents)
    for i, what in enumerate(contents):
        a, b = v_from + i * wide, v_from + (i + 1) * wide
        u_low, u_top = side * 1.08, side * 1.0
        back_low, back_top = side * inner(BIN_LOW), side * inner(BIN_HIGH)
        lockers.poly(((u_low, a, BIN_LOW), (u_low, b, BIN_LOW), (back_low, b, BIN_LOW), (back_low, a, BIN_LOW)), (0, 0, -1), 'cream')
        lockers.poly(((u_low, a, BIN_LOW), (u_low, b, BIN_LOW), (back_low, b, BIN_LOW), (back_low, a, BIN_LOW)), UP, 'cream')
        lockers.poly(((u_top, a, BIN_HIGH), (u_top, b, BIN_HIGH), (back_top, b, BIN_HIGH), (back_top, a, BIN_HIGH)), UP, 'white')
        for end, v in ((-1, a), (1, b)):
            lockers.poly(((back_low, v, BIN_LOW), (u_low, v, BIN_LOW), (u_top, v, BIN_HIGH), (back_top, v, BIN_HIGH)), (0, end, 0), 'white')
            lockers.poly(((back_low, v - end * 0.004, BIN_LOW), (u_low, v - end * 0.004, BIN_LOW), (u_top, v - end * 0.004, BIN_HIGH),
                          (back_top, v - end * 0.004, BIN_HIGH)), (0, -end, 0), 'cream')
        if what is not None:        # the lid as it is seen from inside an open locker
            lockers.poly(((u_top, a, BIN_HIGH - 0.004), (u_top, b, BIN_HIGH - 0.004), (back_top, b, BIN_HIGH - 0.004),
                          (back_top, a, BIN_HIGH - 0.004)), (0, 0, -1), 'cream')
        if what is None:
            lockers.poly(((u_low, a, BIN_LOW), (u_low, b, BIN_LOW), (u_top, b, BIN_HIGH), (u_top, a, BIN_HIGH)), (-side, 0, -0.2), 'white')
            lockers.cube(sorted((side * 1.015, side * 1.045)), ((a + b) / 2 - 0.08, (a + b) / 2 + 0.08), (1.81, 1.84), 'chrome')
        else:
            lockers.cube(sorted((side * 1.075, side * 1.095)), (a, b), (BIN_LOW, BIN_LOW + 0.035), 'chrome')
            h = BIN_LOW + 0.005
            if what == 'books':
                books(lockers, side, a + 0.05, b - 0.18, h)
                jar(lockers, side * 1.2, b - 0.1, h, 0.05, 0.1, 'teal')
            elif what == 'jars':
                for k, v in enumerate(np.arange(a + 0.11, b - 0.08, 0.15)):
                    jar(lockers, side * (1.17 + 0.05 * (k % 2)), v, h, 0.055, 0.12 + 0.05 * (k % 3 == 0), ('orange', 'red', 'olive', 'glassjar', 'mustard')[k % 5])
            elif what == 'shoes':
                for k, v in enumerate(np.arange(a + 0.07, b - 0.2, 0.3)):
                    colour = ('navy', 'red', 'black', 'cream')[k % 4]
                    shoe(lockers, side * 1.19, v, h, colour, side)
                    shoe(lockers, side * 1.19, v + 0.11, h, colour, side)
            else:
                for k in range(3):
                    lockers.cube(sorted((side * 1.12, side * 1.34)), (a + 0.1, b - 0.1), (h + k * 0.07, h + 0.065 + k * 0.07),
                                 ('linen', 'sky', 'pink')[k], skip='b')
        # The call light of this locker, lit, as her reading lamp.
        for radius, drop, colour in ((0.065, 0.004, 'chrome'), (0.042, 0.007, 'lamp' if i % 3 != 1 else 'amber')):
            lockers.poly([(side * 1.2 + radius * math.cos(k * math.pi / 4), (a + b) / 2 + radius * math.sin(k * math.pi / 4), BIN_LOW - drop)
                          for k in range(8)], (0, 0, -1), colour, light=(255, 245) if radius < 0.05 else (178, 126))


bins(-1, -5.35, -0.55, [None, 'books', None, 'jars', 'books', None])
bins(1, -4.3, -0.25, ['shoes', None, 'books', None, 'linen'])
bins(-1, -0.45, 2.1, ['jars', None, 'jars'])
bins(-1, 2.45, 5.55, [None, 'linen', None, 'books'])
bins(1, 2.45, 5.55, ['shoes', None, 'books', None])
bins(-1, -7.75, -5.65, [None, 'linen'])

# ------------------------------------------------------------------------------------------------------------- the galley

galley = M(p)
# Four catering trolleys as cupboards, under one worktop.
for i, v in enumerate(np.arange(-0.25, 1.95, 0.55)):
    u0, u1 = -1.46, -0.93
    galley.cube((u0, u1), (v + 0.01, v + 0.53), (0.1, 0.88), 'silver', skip='b')
    galley.cube((u1 - 0.004, u1 + 0.006), (v + 0.05, v + 0.49), (0.16, 0.82), 'chrome')
    galley.cube((u1 + 0.006, u1 + 0.02), (v + 0.16, v + 0.38), (0.72, 0.75), 'dark')
    galley.cube((u1 + 0.006, u1 + 0.012), (v + 0.19, v + 0.35), (0.62, 0.68), ('red', 'cream', 'blue', 'mustard')[i])
    for a in (v + 0.05, v + 0.43):
        for u in (u0 + 0.05, u1 - 0.11):
            galley.cube((u, u + 0.06), (a, a + 0.05), (0.0, 0.1), 'rubber', skip='b')
galley.cube((-1.6, -0.9), (-0.27, 1.95), (0.88, 0.93), 'ar_ph_wood', skip='u', uv=lambda q: np.stack([q[:, 1] * 0.7, q[:, 0] * 0.7], 1))
galley.block((-1.6, -0.9), (-0.27, 1.95), (0.0, 0.93))
# The sink: a steel bowl with its tap.
galley.cube((-1.38, -1.02), (0.0, 0.46), (0.93, 0.945), 'chrome', skip='b')
galley.cube((-1.34, -1.06), (0.04, 0.42), (0.945, 0.947), 'grey', skip='b')
galley.rod([(-1.42, 0.23, 0.93), (-1.42, 0.23, 1.17), (-1.3, 0.23, 1.2), (-1.22, 0.23, 1.15)], 0.014, 'chrome', 6, caps=True)
for v, colour in ((0.12, 'red'), (0.34, 'blue')):
    galley.rod([(-1.42, v, 0.93), (-1.42, v, 0.98)], 0.022, colour, 6, caps=True)
# Two rings with their knobs, a kettle and a coffee pot.
galley.cube((-1.42, -1.0), (0.82, 1.52), (0.93, 0.955), 'dark', skip='b')
for v in (0.99, 1.35):
    galley.rod([(-1.22, v, 0.955), (-1.22, v, 0.965)], 0.13, 'black', 10, caps=True)
    galley.rod([(-1.22, v, 0.965), (-1.22, v, 0.969)], 0.07, 'grey', 10, caps=True)
    galley.rod([(-1.0, v, 0.94), (-0.975, v, 0.94)], 0.022, 'chrome', 6, caps=True)
galley.rod([(-1.22, 0.99, 0.969), (-1.22, 0.99, 1.13)], 0.095, 'red', 10, caps=True)
galley.rod([(-1.22, 0.99, 1.13), (-1.22, 0.99, 1.16)], 0.03, 'black', 6, caps=True)
galley.rod([(-1.22, 1.08, 1.06), (-1.2, 1.17, 1.14)], 0.016, 'red', 5, caps=True)
galley.rod([(-1.22, 0.91, 1.12), (-1.22, 0.99, 1.23), (-1.22, 1.07, 1.12)], 0.009, 'black', 5)
galley.rod([(-1.22, 1.72, 0.93), (-1.22, 1.72, 1.17)], 0.075, 'chrome', 10, caps=True)
galley.rod([(-1.22, 1.72, 1.17), (-1.22, 1.72, 1.2)], 0.035, 'black', 8, caps=True)
galley.rod([(-1.22, 1.81, 0.98), (-1.22, 1.86, 1.07), (-1.22, 1.8, 1.14)], 0.01, 'black', 5)
# Plates in a rack, cups on hooks and a tin of tea.
for k in range(4):
    galley.rod([(-1.34, 0.56 + k * 0.035, 1.06), (-1.34, 0.572 + k * 0.035, 1.06)], 0.115, 'linen' if k % 2 else 'white', 8, caps=True)
galley.cube((-1.46, -1.22), (0.53, 0.72), (0.93, 0.955), 'darkwood', skip='b')
for v, colour in ((-0.14, 'white'), (0.56, 'red'), (0.72, 'sky')):
    galley.rod([(-1.02, v, 0.93), (-1.02, v, 1.02)], 0.042, colour, 8, caps=True)
galley.cube((-1.5, -1.3), (1.62, 1.86), (0.93, 1.14), 'teal', skip='b')
jar(galley, -1.45, -0.14, 0.93, 0.07, 0.17, 'sand')
# The shelf above, on the wall, with jars.
galley.cube((-1.6, -1.36), (-0.2, 0.5), (1.55, 1.58), 'wood')
for k, v in enumerate((-0.08, 0.1, 0.27, 0.42)):
    jar(galley, -1.45, v, 1.58, 0.05, 0.09 + 0.03 * (k % 2), ('mustard', 'red', 'olive', 'linen')[k])

# ------------------------------------------------------------------------------------------------------------- the table with the old seats

SEAT_4, SEAT_3, SEAT_A, SEAT_B = -3.44, -1.36, -1.05, -0.22
table = M(p)
table.cube((-1.5, -0.08), (-2.66, -2.14), (0.70, 0.74), 'ar_ph_wood', uv=lambda q: np.stack([q[:, 0] * 0.8, q[:, 1] * 0.8], 1))
table.cube((-1.5, -0.08), (-2.66, -2.14), (0.685, 0.70), 'chrome', skip='tb')
table.rod([(-0.85, -2.4, 0), (-0.85, -2.4, 0.7)], 0.05, 'silver', 8)
table.rod([(-0.85, -2.4, 0), (-0.85, -2.4, 0.04)], 0.22, 'dark', 10, caps=True)
table.block((-1.5, -0.08), (-2.66, -2.14), (0.0, 0.74))
# A pot of tea, two cups, a plate with biscuits and a pack of cards.
table.rod([(-0.75, -2.38, 0.74), (-0.75, -2.38, 0.87)], 0.085, 'blue', 10, caps=True)
table.rod([(-0.75, -2.38, 0.87), (-0.75, -2.38, 0.9)], 0.025, 'blue', 6, caps=True)
table.rod([(-0.67, -2.38, 0.79), (-0.6, -2.38, 0.86)], 0.014, 'blue', 5, caps=True)
table.rod([(-0.83, -2.38, 0.85), (-0.9, -2.38, 0.82), (-0.83, -2.38, 0.77)], 0.008, 'blue', 4)
for u, v in ((-1.12, -2.2), (-0.55, -2.56)):
    table.rod([(u, v, 0.74), (u, v, 0.746)], 0.07, 'white', 10, caps=True)
    table.rod([(u, v, 0.746), (u, v, 0.82)], 0.04, 'white', 8, caps=True)
    table.rod([(u, v, 0.821), (u, v, 0.822)], 0.033, 'coffee', 8, caps=True)
table.rod([(-0.55, -2.24, 0.74), (-0.55, -2.24, 0.752)], 0.12, 'linen', 12, caps=True)
for du, dv in ((0, 0), (0.05, 0.04), (-0.05, 0.02), (0.01, -0.05)):
    table.rod([(-0.55 + du, -2.24 + dv, 0.752), (-0.55 + du, -2.24 + dv, 0.765)], 0.03, 'sand', 7, caps=True)
table.cube((-1.3, -1.24), (-2.62, -2.53), (0.74, 0.765), 'red', skip='b')
# The row numbers on the backs of the seats, and the pocket of seat 4A with the ticket.
for name, u, v, looking, back in (('4A', SEAT_A, SEAT_4 - 0.43, 'north', -1), ('4B', SEAT_B, SEAT_4 - 0.43, 'north', -1),
                                  ('3A', SEAT_A, SEAT_3 + 0.43, 'south', 1), ('3B', SEAT_B, SEAT_3 + 0.43, 'south', 1)):
    sheet(table, name, (u, v + back * 0.004, 1.06), looking, 0.11)
pocket_v = SEAT_4 - 0.432
table.cube((SEAT_A - 0.22, SEAT_A + 0.22), (pocket_v - 0.012, pocket_v + 0.01), (0.38, 0.62), 'navy', skip='V')
table.cube((SEAT_A - 0.22, SEAT_A + 0.22), (pocket_v - 0.018, pocket_v - 0.012), (0.595, 0.62), 'silver')
table.sheet((SEAT_A + 0.01, pocket_v - 0.02, 0.69), (0.17, 0, 0.01), (-0.005, 0, 0.085), 'ticket')

# ------------------------------------------------------------------------------------------------------------- the map and the radio

nook = M(p)
MAP_V, MAP_H = -3.3, 1.37
# The wall curves in above the windows, so the map stands clear of it on two posts, below the overhead lockers.
nook.cube((1.45, 1.465), (MAP_V - 0.37, MAP_V + 0.37), (MAP_H - 0.35, MAP_H + 0.35), 'darkwood')
nook.sheet((1.445, MAP_V, MAP_H), (0, -0.33, 0), (0, 0, 0.33), None, texture='ar_ph_map')
for v in (MAP_V - 0.32, MAP_V + 0.32):
    nook.cube((1.43, 1.46), (v - 0.015, v + 0.015), (0.70, MAP_H - 0.35), 'darkwood', skip='b')
# A low cupboard under the map.
nook.cube((1.13, 1.46), (-4.05, -2.55), (0.06, 0.66), 'ar_ph_wood', skip='b')
nook.cube((1.11, 1.47), (-4.08, -2.52), (0.66, 0.70), 'darkwood')
for v in (-3.66, -2.94):
    nook.cube((1.112, 1.13), (v - 0.3, v + 0.3), (0.12, 0.6), 'wood')
    nook.cube((1.095, 1.112), (v - 0.02, v + 0.02), (0.36, 0.44), 'chrome')
nook.block((1.11, 1.5), (-4.08, -2.52), (0.0, 0.70))
nook.block((1.2, 1.5), (-4.0, -2.8), (0.70, 1.2))
# The radio: a case with a handle, two loudspeakers and a lit dial, towards the aisle.
nook.cube((1.22, 1.38), (-3.62, -3.02), (0.70, 1.00), 'dark', skip='b')
for v in (-3.5, -3.14):
    nook.rod([(1.205, v, 0.83), (1.222, v, 0.83)], 0.095, 'black', 12, caps=True)
    nook.rod([(1.2, v, 0.83), (1.206, v, 0.83)], 0.03, 'silver', 8, caps=True)
nook.cube((1.212, 1.22), (-3.46, -3.18), (0.935, 0.975), 'amber', light=(255, 230))
for v in (-3.38, -3.32, -3.26):
    nook.cube((1.205, 1.22), (v - 0.012, v + 0.012), (0.74, 0.77), 'chrome')
nook.rod([(1.3, -3.55, 1.0), (1.3, -3.55, 1.07), (1.3, -3.09, 1.07), (1.3, -3.09, 1.0)], 0.014, 'chrome', 5)
jar(nook, 1.3, -3.88, 0.70, 0.07, 0.19, 'glassjar')
for k in range(5):
    nook.rod([(1.3, -3.88, 0.92), (1.3 + 0.07 * math.cos(k * 1.3), -3.88 + 0.07 * math.sin(k * 1.3), 1.09 + 0.02 * (k % 2))], 0.005, 'leaf', 3)
    nook.rod([(1.3 + 0.07 * math.cos(k * 1.3), -3.88 + 0.07 * math.sin(k * 1.3), 1.09 + 0.02 * (k % 2)),
              (1.3 + 0.075 * math.cos(k * 1.3), -3.88 + 0.075 * math.sin(k * 1.3), 1.12 + 0.02 * (k % 2))], 0.025,
             ('mustard', 'rose', 'linen', 'orange', 'plum')[k], 6, caps=True)

# ------------------------------------------------------------------------------------------------------------- the room of first class

bed = M(p)
BED_U, BED_V = (-1.5, -0.42), (3.05, 5.15)
bed.cube(BED_U, BED_V, (0.12, 0.34), 'darkwood', skip='b')
for u in (BED_U[0] + 0.04, BED_U[1] - 0.1):
    for v in (BED_V[0] + 0.04, BED_V[1] - 0.1):
        bed.cube((u, u + 0.06), (v, v + 0.06), (0.0, 0.12), 'darkwood', skip='b')
bed.cube((-1.49, -0.43), (3.06, 5.14), (0.34, 0.52), 'linen', skip='b')
bed.cube((-1.5, -0.40), (3.02, 4.42), (0.36, 0.56), 'ar_ph_rug', skip='bV', uv=lambda q: np.stack([0.04 + (q[:, 0] + 1.5) * 0.38, q[:, 1] * 0.45 - q[:, 2] * 0.4], 1))
bed.cube((-1.5, -0.40), (4.42, 4.56), (0.52, 0.575), 'linen', skip='b')
bed.cube((-1.36, -0.56), (4.66, 5.05), (0.52, 0.66), 'white', skip='b')
bed.cube((-1.5, -0.42), (5.15, 5.22), (0.12, 0.92), 'darkwood', skip='b')
bed.block(BED_U, (BED_V[0], 5.22), (0.0, 0.52))
bed.block(BED_U, (4.66, 5.22), (0.52, 0.9))
sheet(bed, 'upright', (-0.98, COCKPIT_V - 0.006, 1.32), 'north', 0.8)
# Her slippers beside the bed.
for v in (3.9, 4.05):
    bed.cube((-0.38, -0.14), (v, v + 0.09), (0.0, 0.035), 'pink', skip='b')
    bed.cube((-0.24, -0.14), (v + 0.005, v + 0.085), (0.035, 0.07), 'pink', skip='b')
# A chest of drawers on the other side, with the photo of her crew.
bed.cube((1.12, 1.46), (2.75, 3.95), (0.05, 0.82), 'ar_ph_wood', skip='b')
bed.cube((1.09, 1.50), (2.72, 3.98), (0.82, 0.86), 'darkwood')
for h in (0.1, 0.34, 0.58):
    bed.cube((1.105, 1.12), (2.82, 3.88), (h, h + 0.2), 'wood')
    for v in (3.1, 3.6):
        bed.cube((1.085, 1.105), (v - 0.04, v + 0.04), (h + 0.09, h + 0.12), 'gold')
bed.block((1.09, 1.5), (2.72, 3.98), (0.0, 0.86))
bed.cube((1.36, 1.40), (3.1, 3.55), (0.86, 1.17), 'gold', skip='b')
bed.sheet((1.355, 3.325, 1.015), (0, -0.2, 0), (0, 0, 0.135), 'photo')
jar(bed, 1.28, 2.9, 0.86, 0.05, 0.12, 'rose')
bed.cube((1.2, 1.42), (3.68, 3.9), (0.86, 0.95), 'plum', skip='b')
# Her uniform on a hanger: jacket, skirt and cap, navy.
U = 1.40
bed.rod([(1.5, 4.55, 1.62), (1.4, 4.55, 1.62)], 0.012, 'chrome', 5, caps=True)
bed.rod([(U, 4.55, 1.62), (U, 4.55, 1.56), (U, 4.33, 1.48)], 0.008, 'wood', 4)
bed.rod([(U, 4.55, 1.56), (U, 4.77, 1.48)], 0.008, 'wood', 4)
for f in (-1, 1):
    bed.poly(((U + f * 0.03, 4.32, 1.47), (U + f * 0.03, 4.47, 1.57), (U + f * 0.03, 4.63, 1.57), (U + f * 0.03, 4.78, 1.47),
              (U + f * 0.03, 4.72, 0.98), (U + f * 0.03, 4.38, 0.98)), (f, 0, 0), 'navy')
    bed.poly(((U + f * 0.02, 4.42, 0.98), (U + f * 0.02, 4.68, 0.98), (U + f * 0.02, 4.73, 0.52), (U + f * 0.02, 4.37, 0.52)), (f, 0, 0), 'navy',
             light=(160, 110))
# The sides of the jacket and the skirt, so that they are not open from the side.
for outline, d in ((((4.32, 1.47), (4.47, 1.57), (4.63, 1.57), (4.78, 1.47), (4.72, 0.98), (4.38, 0.98)), 0.03),
                   (((4.42, 0.98), (4.68, 0.98), (4.73, 0.52), (4.37, 0.52)), 0.02)):
    middle = np.mean(outline, 0)
    for (v0, h0), (v1, h1) in zip(outline, outline[1:] + outline[:1]):
        out = np.array(((v0 + v1) / 2, (h0 + h1) / 2)) - middle
        bed.poly(((U - d, v0, h0), (U + d, v0, h0), (U + d, v1, h1), (U - d, v1, h1)), (0, out[0], out[1]), 'navy')
bed.poly(((U - 0.032, 4.50, 1.55), (U - 0.032, 4.60, 1.55), (U - 0.032, 4.55, 1.34)), (-1, 0, 0), 'white')
bed.cube((U - 0.04, U - 0.032), (4.40, 4.47), (1.36, 1.39), 'gold')
for h in (1.26, 1.16, 1.06):
    bed.cube((U - 0.042, U - 0.032), (4.535, 4.565), (h, h + 0.03), 'gold')
bed.block((1.3, 1.5), (4.32, 4.78), (0.5, 1.6))
bed.cube((1.2, 1.46), (5.0, 5.5), (1.3, 1.34), 'wood')
bed.rod([(1.33, 5.25, 1.34), (1.33, 5.25, 1.41)], 0.11, 'navy', 10, caps=True)
bed.cube((1.2, 1.3), (5.17, 5.33), (1.34, 1.352), 'black')
bed.cube((1.212, 1.222), (5.22, 5.28), (1.365, 1.395), 'gold')

# ------------------------------------------------------------------------------------------------------------- the cockpit

cockpit = M(p)
# The instrument panel with the dials of the game, below the windshield.
panel_uv = lambda q: np.stack([(q[:, 0] + 1.3) / 2.6, 0.02 + (1.18 - q[:, 2]) / 0.66 * 0.32], 1)
cockpit.poly(((-1.3, 7.46, 0.52), (1.3, 7.46, 0.52), (1.3, 7.54, 1.08), (-1.3, 7.54, 1.08)), (0, -1, 0.12), 'ar_ph_cockpit', panel_uv, (215, 175))
cockpit.cube((-1.45, 1.45), (7.40, FRONT), (1.08, 1.12), 'dark')
cockpit.cube((-1.45, 1.45), (7.50, FRONT), (0.45, 0.52), 'dark', skip='t')
for side in (-1, 1):
    cockpit.cube(sorted((side * 1.3, side * 1.5)), (7.48, FRONT), (0.0, 1.08), 'grey')
# The pedestal between the seats, with the throttles.
cockpit.cube((-0.14, 0.14), (7.36, 7.46), (0.0, 0.55), 'dark', skip='b')
for u in (-0.08, 0.0, 0.08):
    cockpit.rod([(u, 7.4, 0.55), (u, 7.34, 0.76)], 0.012, 'chrome', 5)
    cockpit.rod([(u - 0.03, 7.34, 0.76), (u + 0.03, 7.34, 0.76)], 0.022, 'black' if u else 'red', 6, caps=True)
# The two yokes.
for u in (-0.78, 0.78):
    cockpit.rod([(u, 7.48, 0.66), (u, 7.2, 0.72)], 0.028, 'black', 6)
    cockpit.rod([(u - 0.16, 7.2, 0.86), (u - 0.17, 7.2, 0.72), (u, 7.2, 0.69), (u + 0.17, 7.2, 0.72), (u + 0.16, 7.2, 0.86)], 0.022, 'black', 6, caps=True)
cockpit.block((-1.5, 1.5), (7.40, FRONT), (0.0, 1.12))
cockpit.block((-0.14, 0.14), (7.36, 7.46), (0.0, 0.55))
# Her coffee on the glare shield and a pair of glasses.
cockpit.rod([(0.62, 7.48, 1.12), (0.62, 7.48, 1.21)], 0.042, 'red', 8, caps=True)
for u in (-0.55, -0.45):
    cockpit.rod([(u, 7.5, 1.124), (u, 7.5, 1.13)], 0.035, 'black', 8, caps=True)
# The panel of switches over the windshield.
cockpit.cube((-0.6, 0.6), (7.05, 7.7), (2.06, 2.12), 'dark')
for u in np.arange(-0.48, 0.5, 0.16):
    for v in (7.16, 7.32, 7.48, 7.6):
        cockpit.cube((u - 0.02, u + 0.02), (v - 0.025, v + 0.025), (2.035, 2.06), ('chrome', 'chrome', 'amber', 'red')[int((u * 31 + v * 17) % 4)])

# ------------------------------------------------------------------------------------------------------------- aft, and the lavatory

aft = M(p)
# A steamer trunk with blankets, and a shelf of her things, between the seats and the lavatory.
aft.cube((-1.46, -0.92), (-5.3, -4.3), (0.0, 0.48), 'olive', skip='b')
for v in (-5.12, -4.54):
    aft.cube((-1.465, -0.912), (v, v + 0.07), (0.0, 0.488), 'darkwood', skip='b')
aft.cube((-0.918, -0.905), (-4.87, -4.74), (0.36, 0.44), 'gold')
aft.cube((-1.42, -0.96), (-4.76, -4.38), (0.48, 0.53), 'sky', skip='b')
aft.cube((-1.42, -0.96), (-4.76, -4.38), (0.53, 0.57), 'linen', skip='b')
aft.block((-1.46, -0.9), (-5.3, -4.3), (0.0, 0.55))
# Her suitcases, one on the other.
for h0, h1, colour, a, b in ((0.0, 0.26, 'brown', -5.35, -4.65), (0.26, 0.47, 'teal', -5.3, -4.72), (0.47, 0.62, 'red', -5.22, -4.8)):
    aft.cube((1.05, 1.46), (a, b), (h0, h1), colour, skip='b')
    aft.cube((1.03, 1.05), ((a + b) / 2 - 0.07, (a + b) / 2 + 0.07), (h0 + 0.06, h0 + 0.09), 'dark')
    for v in (a + 0.08, b - 0.11):
        aft.cube((1.042, 1.05), (v, v + 0.03), (h0, h1), 'cream')
aft.block((1.04, 1.5), (-5.35, -4.65), (0.0, 0.62))
# A small table with a plant under the aft window, behind the pocket of 4A.
# The lavatory: the basin is full of plants in pots, on a board across it. A shelf, a towel on its rail and a note.
aft.cube((-1.29, -0.75), (-7.57, -7.41), (0.925, 0.945), 'wood')
for u, v, r, tall in ((-1.02, -7.49, 0.085, 0.20), (-0.89, -7.49, 0.045, 0.11), (-1.15, -7.49, 0.050, 0.14)):
    top = 0.945 + 1.5 * r
    aft.rod([(u, v, 0.945), (u, v, top)], r, 'orange', 7)
    aft.rod([(u, v, top - 0.01), (u, v, top + 0.004)], r * 0.88, 'wood', 7, caps=True)
    for k in range(11):
        a = k * 2.4
        reach = r * (1.0 + 0.5 * ((k * 3) % 5) / 5)
        tip = (u + reach * math.cos(a), v + reach * math.sin(a), top + tall * (0.45 + 0.55 * ((k * 7) % 11) / 11))
        mid = ((u + tip[0]) / 2, (v + tip[1]) / 2, (top + tip[2]) / 2 + 0.05)
        side = np.array((-math.sin(a), math.cos(a), 0)) * r * 0.35
        for f in (-1, 1):
            aft.poly(((u, v, top), np.array(mid) - side, tip), (0, 0, f), 'leaf' if k % 3 else 'green')
            aft.poly(((u, v, top), tip, np.array(mid) + side), (0, 0, f), 'green' if k % 3 else 'leaf')
# A mirror over the basin, a shelf of bottles and her bath robe on a hook.
aft.cube((-1.20, -0.70), (AFT, AFT + 0.025), (1.22, 1.92), 'gold', skip='v')
aft.cube((-1.16, -0.74), (AFT + 0.025, AFT + 0.03), (1.26, 1.88), 'silver', skip='vuUbt')
aft.cube((0.05, 0.75), (AFT, AFT + 0.16), (1.30, 1.33), 'wood', skip='v')
for k, colour in enumerate(('teal', 'glassjar', 'orange', 'pink')):
    jar(aft, 0.15 + 0.16 * k, AFT + 0.08, 1.33, 0.04, 0.1 + 0.04 * (k % 2), colour)
aft.cube((1.42, 1.47), (-6.6, -5.9), (1.02, 1.05), 'chrome')
aft.cube((1.36, 1.40), (-6.5, -6.0), (0.55, 1.04), 'sky')
aft.cube((-0.95, -0.5), (LAV_V - 0.02, LAV_V - 0.004), (1.3, 1.34), 'wood')
sheet(aft, 'note', (-0.72, LAV_V - 0.006, 1.55), 'north', 0.3)

# ------------------------------------------------------------------------------------------------------------- outside: the stair

outside = M(p)
G = GROUND - F                       # the ground, seen from the cabin floor
LAND_U, LAND_V = (1.82, 3.1), (0.13, 1.72)
STEPS, TREAD = 7, 0.30
RISE = -G / STEPS
FOOT_V = LAND_V[0] - STEPS * TREAD
outside.cube(LAND_U, LAND_V, (-0.07, 0.0), 'grey', uv=None)
outside.collide(np.array(((U_OUT - 0.04, LAND_V[0], 0), (LAND_U[1], LAND_V[0], 0), (LAND_U[1], LAND_V[1], 0), (U_OUT - 0.04, LAND_V[1], 0))), both=True)
ST_U = (1.93, 3.01)
for k in range(STEPS - 1):
    top = -(k + 1) * RISE
    a = LAND_V[0] - (k + 1) * TREAD
    outside.cube(ST_U, (a, a + TREAD), (top - 0.05, top), 'grey')
    outside.cube(ST_U, (a, a + 0.04), (top - 0.004, top + 0.004), 'mustard')
# People walk on a smooth slope under the steps.
outside.collide(np.array(((ST_U[0], FOOT_V, G), (ST_U[1], FOOT_V, G), (ST_U[1], LAND_V[0], 0), (ST_U[0], LAND_V[0], 0))), both=True)
# The white sides of the stair truck, with a stripe, and their wheels.
for u in (ST_U[0] - 0.04, ST_U[1] + 0.04):
    for f in (-1, 1):
        outside.poly(((u + f * 0.02, FOOT_V, G), (u + f * 0.02, LAND_V[0], -0.05), (u + f * 0.02, LAND_V[0], -0.45), (u + f * 0.02, FOOT_V + 0.75, G)),
                     (f, 0, 0), 'white')
        outside.poly(((u + f * 0.024, FOOT_V + 0.2, G + 0.04), (u + f * 0.024, LAND_V[0], -0.14), (u + f * 0.024, LAND_V[0], -0.22),
                      (u + f * 0.024, FOOT_V + 0.34, G + 0.04)), (f, 0, 0), 'orange')
for v, u in ((0.2, ST_U[1] + 0.02), (1.58, ST_U[1] + 0.02), (1.58, ST_U[0] + 0.06), (0.2, ST_U[0] + 0.06)):
    outside.cube((u - 0.05, u + 0.05), (v, v + 0.1), (G + 0.25, -0.05), 'white', skip='t')
    outside.rod([(u - 0.07, v + 0.05, G + 0.17), (u + 0.07, v + 0.05, G + 0.17)], 0.17, 'rubber', 10, caps=True)
    outside.rod([(u - 0.08, v + 0.05, G + 0.17), (u + 0.08, v + 0.05, G + 0.17)], 0.06, 'silver', 8, caps=True)


# Hand rails, with posts and a wall of collision, so that nobody falls off.
def rail(a, b, posts):
    a, b = np.array(a, float), np.array(b, float)
    outside.rod([a + (0, 0, 0.95), b + (0, 0, 0.95)], 0.028, 'chrome', 6, caps=True)
    outside.rod([a + (0, 0, 0.5), b + (0, 0, 0.5)], 0.016, 'chrome', 4)
    for t in np.linspace(0, 1, posts):
        q = a + (b - a) * t
        outside.rod([q, q + (0, 0, 0.95)], 0.02, 'chrome', 5)
    outside.collide(np.array((a, b, b + (0, 0, 0.95), a + (0, 0, 0.95))), both=True)


rail((ST_U[0], FOOT_V + 0.15, G + 0.09), (ST_U[0], LAND_V[0], 0), 3)
rail((ST_U[1], FOOT_V + 0.15, G + 0.09), (ST_U[1], LAND_V[0], 0), 3)
rail((ST_U[1], LAND_V[0], 0), (LAND_U[1], LAND_V[0], 0), 2)
rail((LAND_U[1], LAND_V[0], 0), (LAND_U[1], LAND_V[1], 0), 3)
rail((LAND_U[1], LAND_V[1], 0), (U_OUT, LAND_V[1], 0), 3)
rail((ST_U[0], LAND_V[0], 0), (U_OUT, LAND_V[0], 0), 2)
# Under the stair and the landing is solid, so that nobody walks or gets stuck there.
for k in range(1, STEPS):
    a = FOOT_V + k * TREAD
    outside.block(ST_U, (a, a + TREAD), (G, G + k * RISE - 0.02))
outside.block((U_OUT, LAND_U[1]), LAND_V, (G, -0.07))
# The doormat, to be read by someone who walks in.
outside.sheet((2.18, DOOR_V, 0.006), (0, 0.42, 0), (-0.26, 0, 0), 'mat')

# Washing between two engines, west of the fuselage, where nobody has to walk.
LINE_U = -5.3


def engine(v):
    z = G + 1.02
    ring = lambda u, r: [(u, v + r * math.cos(t), z + r * math.sin(t)) for t in np.arange(10) * math.pi / 5]
    shape = ((LINE_U - 1.1, 0.42), (LINE_U - 0.8, 0.6), (LINE_U + 0.55, 0.6), (LINE_U + 0.95, 0.46))
    for (u0, r0), (u1, r1) in zip(shape, shape[1:]):
        a, b = ring(u0, r0), ring(u1, r1)
        for i in range(10):
            j = (i + 1) % 10
            quad = (a[i], a[j], b[j], b[i])
            n = np.mean(quad, 0) - ((u0 + u1) / 2, v, z)
            outside.poly(quad, (0, n[1], n[2]), 'ar_ph_skin', lambda q: np.stack([q[:, 0] * 0.4, (q[:, 1] + q[:, 2]) * 0.4], 1), (160, 80))
    # The intake with its fan, and the nozzle.
    lip, hub = ring(LINE_U + 0.95, 0.46), ring(LINE_U + 0.78, 0.4)
    for i in range(10):
        j = (i + 1) % 10
        outside.poly((lip[i], lip[j], hub[j], hub[i]), (1, 0, 0), 'chrome')
        outside.poly((hub[i], hub[j], (LINE_U + 0.8, v, z)), (1, 0, 0), 'black' if i % 2 else 'dark')
    outside.rod([(LINE_U + 0.78, v, z), (LINE_U + 0.92, v, z)], 0.09, 'silver', 8, caps=True)
    outside.poly(ring(LINE_U - 1.1, 0.42), (-1, 0, 0), 'black')
    for u in (LINE_U - 0.6, LINE_U + 0.4):
        outside.cube((u - 0.08, u + 0.08), (v - 0.55, v + 0.55), (G + 0.2, G + 0.55), 'wood')
    outside.block((LINE_U - 1.1, LINE_U + 0.95), (v - 0.55, v + 0.55), (G, z + 0.55))


engine(-4.9)
engine(-0.9)
outside.rod([(LINE_U, -4.9, G + 1.6), (LINE_U, -4.9, G + 2.05)], 0.025, 'wood', 5, caps=True)
outside.rod([(LINE_U, -0.9, G + 1.6), (LINE_U, -0.9, G + 2.05)], 0.025, 'wood', 5, caps=True)
line = [(LINE_U, -4.9 + 4.0 * t, G + 2.02 - 0.16 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 9)]
outside.rod(line, 0.008, 'dark', 3)
sag = lambda v: G + 2.02 - 0.16 * 4 * ((v + 4.9) / 4) * (1 - (v + 4.9) / 4)
for v, wide, tall, colour in ((-4.05, 0.7, 0.95, 'linen'), (-3.2, 0.55, 0.7, 'pink'), (-2.55, 0.5, 0.65, 'sky'), (-1.85, 0.6, 0.75, 'olive')):
    top0, top1 = sag(v - wide / 2), sag(v + wide / 2)
    q = ((LINE_U + 0.02, v - wide / 2, top0 - tall), (LINE_U - 0.03, v + wide / 2, top1 - tall), (LINE_U, v + wide / 2, top1), (LINE_U, v - wide / 2, top0))
    for f in (-1, 1):
        outside.poly(q, (f, 0, 0), colour, light=(200, 110))

# ------------------------------------------------------------------------------------------------------------- make the models

shell.put('ar_planehome_shell')
lockers.put('ar_planehome_bins', collision=False)
soft.put('ar_planehome_soft', collision=False)
furniture = M(p)
for m in (galley, table, nook, bed, cockpit, aft):
    for texture, group in m.faces.items():
        furniture.faces.setdefault(texture, []).extend(group)
    furniture.solid.add(m.solid.v, m.solid.t, m.solid.mat)
furniture.put('ar_planehome_things')
for thing in (outside.put('ar_planehome_stair'), ends.put('ar_planehome_ends')):
    thing.outside, thing.group = True, visible.Group.ALWAYS
panes.put('ar_planehome_glass')

# ------------------------------------------------------------------------------------------------------------- things of the game


def game(number, u, v, h, turn=0.0):
    """A model of the game at a point of the cabin. turn: degrees from the directions of the fuselage."""
    name, archive = assets.models()[number][:2]
    a = math.radians(ANG + turn)
    rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    t = scene.Thing(name, archive, W(u, v, h), rows, number=number)
    p.room.append(t)
    return t


# The seats of the airline. Their front is at -y of the model.
for u in (SEAT_A, SEAT_B):
    game(1562, u, SEAT_4, 0.64, 180)
    game(1562, u, SEAT_3, 0.64, 0)
for u in (-0.82, 0.82):
    game(1562, u, 6.22, 0.64, 180)
game(2514, 0.98, -7.3, 0.0, 180)     # the toilet, with its tank at the aft wall
game(2523, -0.51, -7.28, 0.0, 180)   # the basin of the plants
game(2244, -1.19, -5.02, 0.49, 0)         # on the trunk, out of the way of the door
game(2194, 1.3, 2.52, 0.0, 0)

# ------------------------------------------------------------------------------------------------------------- doors

cabin_door = p.door('kitchen', B(1.76, DOOR_V + 0.475, 0), ANG - 90, (-90, 90))
lav_door = p.door('panel', B(-0.475, LAV_V + 0.04, 0), ANG, (-90, 90))

# ------------------------------------------------------------------------------------------------------------- the people and the radio

h = life.Home(p)


def point(name, u, v, z=0.0):
    q = B(u, v, z)
    h.point(name, q[0], q[1], q[2])


point('street', 2.4, FOOT_V - 0.5, G)
point('foot', 2.4, FOOT_V + 0.1, G)
point('landing', 2.4, 0.5)
point('outside door', 2.35, DOOR_V)
point('inside', 1.0, DOOR_V)
point('galley', -0.4, 0.75)
point('aisle', 0.65, -0.3)
point('living', 0.65, -1.7)
point('at table', 0.55, -2.4)
point('map', 0.62, -3.2)
point('curtain', 0.64, 1.75)
point('first', 0.45, 2.9)
point('bedside', 0.1, 4.2)
point('cockpit door', 0.0, 5.35)
point('cockpit', 0.0, 6.0)
point('between seats', 0.0, 6.92)
h.link('street', 'foot', 'landing', 'outside door', 'inside', 'aisle', 'living', 'at table', 'map')
h.link('inside', 'galley')
h.link('inside', 'curtain', 'first', 'cockpit door', 'cockpit', 'between seats')
h.link('first', 'bedside')


def spot(name, at_point, u, v, look, action, up=0.0):
    q = B(u, v, 0)
    d = np.array((*look, 0)) @ ROWS
    h.spot(name, at_point, (q[0], q[1]), (d[0], d[1]), action, q[2], up=up)


spot('captain', 'between seats', -0.82, 6.24, (0, 1), 'sit', up=0.12)
spot('cooker', 'galley', -0.55, 1.15, (-1, 0), 'stand')
spot('sink', 'galley', -0.55, 0.23, (-1, 0), 'wash')
spot('seat 4b', 'at table', SEAT_B, SEAT_4 + 0.02, (0, 1), 'at_table', up=0.12)
spot('seat 3b', 'at table', SEAT_B, SEAT_3 - 0.02, (0, -1), 'at_table', up=0.12)
spot('at the map', 'map', 0.65, -3.3, (1, 0), 'look')
spot('porch', 'landing', 2.65, 0.45, (1, 0), 'stand')
spot('bed', 'bedside', -0.9, 4.1, (1, 0), 'sleep_left', up=-0.15)
# Away: behind the wreck south of the plane, out of sight of the windows.
for u, v in ((1.5, -14.0), (1.5, -16.0)):
    q = B(u, v, G)
    h.away(q[0], q[1], q[2])
# The former stewardess, and the old captain who comes by in the afternoon.
h.person(88, 'woman', {6: 'captain', 8: ('cooker', 'sink'), 10: 'porch', 11: 'at the map', 12: ('cooker', 'sink'), 13: 'seat 4b', 18: 'porch',
                       19: ('cooker', 'sink'), 20: 'captain', 22: 'bed'})
h.person(61, 'man', {15: 'seat 3b', 19: 'out'})

radio = B(1.19, -3.32, 0.85)
music.add(p, 'radio', (radio[0], radio[1], radio[2]), 'CSR 103.9', hours=(8, 22), volume=0.3, reach=11)

# ------------------------------------------------------------------------------------------------------------- what must work

p.street = W(2.4, FOOT_V - 0.8, G + 0.05)
p.opening((CENTRE[0] * 0 + 1.40, DOOR_HOLE[0], F), (U_OUT, DOOR_HOLE[1], F + DOOR_HIGH), axis=0, degrees=ANG, around=(CENTRE[0], CENTRE[1], 0))
for side, v in WINDOWS:
    a, b = sorted((side * 1.55, side * 1.77))
    p.opening((a, v - WIDE - 0.14, F + WINDOW_H - TALL - 0.12), (b, v + WIDE + 0.14, F + WINDOW_H + TALL + 0.12), axis=0, degrees=ANG,
              around=(CENTRE[0], CENTRE[1], 0))
# The kit measures a gap against the far end of an opening, seen from the middle of the place. For the west windows that middle
# lies almost in the wall, so it takes the inner end, and calls a slanted look through a window a slit.
p.explain('bonyrd_frame1 is see-through', 'the bare ribs and wing frames of the wreck, as the original model of the map draws them; '
          'nobody walks on them as a floor of the room')
p.explain('open near (169.5', 'a slanted look through the west window at v 5.0: a picture with the pixels marked shows them all inside the window')
for u0, u1, h0, h1 in SHIELD:
    p.opening((u0, FRONT - 0.02, F + h0), (u1, NORTH + 0.02, F + h1), axis=1, degrees=ANG, around=(CENTRE[0], CENTRE[1], 0))
for what, foot, top, width, n in (('stair', B(2.4, FOOT_V, G), B(2.4, LAND_V[0], 0), ST_U[1] - ST_U[0], STEPS),):
    stairs.add(p, foot, top, width, n)

p.goals = {'foot of the stair': W(2.4, FOOT_V - 0.3, G + 0.2), 'on the landing': W(2.3, 0.6, 0.2), 'inside the cabin door': W(0.9, DOOR_V, 0.2),
           'at the galley': W(-0.45, 0.8, 0.2), 'at the table': W(0.6, -2.4, 0.2), 'at the map': W(0.6, -3.3, 0.2),
           'behind row 4': W(-0.7, -4.0, 0.2), 'at the lavatory door': W(0.0, -5.0, 0.2), 'in the lavatory': W(0.0, -6.4, 0.2),
           'first class': W(0.5, 2.9, 0.2), 'beside the bed': W(0.1, 4.2, 0.2), 'in the cockpit': W(0.0, 6.1, 0.2)}
EYE_POINTS = ((0.9, 0.9), (0.6, -1.0), (0.6, -3.0), (0.3, -4.7), (0.0, -6.3), (-0.3, 1.4), (0.5, 3.2), (0.0, 4.8), (0.0, 6.1))
EYES = [W(u, v, 1.62) for u, v in EYE_POINTS]


def turned_box(u0, v0, u1, v1):
    """A box for [Indoor.]: straight sides around its middle, then turned by Rotation."""
    c = W((u0 + u1) / 2, (v0 + v1) / 2, 0)
    z = building.position[2] + F
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (u1 - u0) / 2, c[1] - (v1 - v0) / 2, z - 0.2, c[0] + (u1 - u0) / 2, c[1] + (v1 - v0) / 2, z + 2.7)


p.ini = '''[Indoor.PlaneHome]
Box=%s
Rotation=%.2f
Name=SVCUNT
Sky=12
Windows=1
''' % (turned_box(-1.66, AFT, 1.66, FRONT), ANG % 180)

# ------------------------------------------------------------------------------------------------------------- pictures


def shot(eye, target, fov=85, size=(1600, 1000), cut=None, things=None):
    z = None if cut is None else building.position[2] + F + cut
    return scene.picture(things or p.things(), W(*eye), W(*target), size, fov, cut=z, swings=None)


G_ = G
VIEWS = {
    'outside_east': ((9.5, -6.0, 2.2), (0.0, 0.5, 0.4), 65),
    'outside_west': ((-12.0, -8.0, 2.8), (-2.0, -0.5, 0.2), 65),
    'outside_north': ((-5.0, 16.0, 2.0), (0.0, 6.0, 0.8), 65),
    'at_the_door': ((3.9, -3.4, 0.9), (1.7, 0.9, 0.4), 70),
    'door_from_landing': ((2.9, 1.5, 1.6), (0.9, 0.3, 0.9), 85),
    'from_the_door': ((1.2, 1.3, 1.62), (-1.0, -0.6, 0.7), 95),
    'galley': ((0.9, -0.5, 1.65), (-1.3, 1.0, 0.8), 85),
    'living_south': ((0.75, 0.5, 1.7), (-0.4, -3.0, 0.6), 80),
    'table': ((0.9, -1.0, 1.65), (-0.9, -2.7, 0.6), 80),
    'postcards': ((-0.6, 3.9, 1.65), (-0.7, 2.28, 1.3), 65),
    'map_and_radio': ((-0.3, -2.0, 1.55), (1.5, -3.4, 0.95), 75),
    'ticket': ((-0.75, -4.45, 1.25), (-1.05, -3.75, 0.65), 55),
    'aft': ((0.6, -2.6, 1.75), (0.0, -5.5, 0.7), 85),
    'lavatory': ((0.35, -5.75, 1.75), (-0.4, -7.5, 0.6), 95),
    'entry_north': ((0.8, -0.2, 1.65), (-0.2, 2.6, 1.0), 85),
    'first_class': ((0.75, 2.45, 1.75), (-0.6, 5.0, 0.4), 90),
    'uniform': ((-0.6, 3.2, 1.6), (1.4, 4.4, 1.0), 85),
    'cockpit': ((0.0, 5.3, 1.75), (0.0, 7.6, 0.75), 85),
    'cockpit_seats': ((1.2, 7.2, 1.9), (-0.6, 6.0, 0.5), 95),
    'back_from_cockpit': ((0.0, 5.5, 1.65), (0.2, 0.0, 0.9), 75),
}


def people_things():
    import film
    out = []
    for model, u, v, look in (('wfori', -0.55, 1.15, (-1, 0)), ('wmyplt', 0.6, -2.4, (-1, 0))):
        q = W(u, v, 0)
        out.append(film.person(model, q, W(u + look[0], v + look[1], 0)))
    return out


def plan(low, high, size=(1600, 1000)):
    """The cabin from straight above, cut at 1.6 m, with north to the right, and the way of each door."""
    import swings as door_swings
    things = p.things() + door_swings.marks(p)
    c = W((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, 0)
    a = math.radians(ANG + 90)
    scale = max((high[1] - low[1]) / size[0], (high[0] - low[0]) / size[1])
    fov = 30
    up = scale * size[0] / 2 / math.tan(math.radians(fov / 2))
    return scene.picture(things, c + (0, 0, up), c, size, fov, up=(math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0),
                         cut=building.position[2] + F + 1.6)


if __name__ == '__main__':
    import time
    start = time.time()
    if 'views' in sys.argv:
        folder = os.path.join(p.save(), 'tmp')
        for name in sys.argv[2:] or VIEWS:
            eye, target, fov = VIEWS[name]
            shot(eye, target, fov).save(os.path.join(folder, name + '.png'))
    elif 'plan' in sys.argv:
        folder = p.save()
        image = Image.new('RGB', (1600, 1500), 'white')
        image.paste(plan((-2.5, -8.6), (3.6, 8.6), (1600, 640)), (0, 0))
        image.paste(plan((-2.0, -8.0), (2.0, 0.2), (1600, 860)), (0, 640))
        image.save(os.path.join(folder, 'plan.png'))
        plan((-2.0, -0.2), (3.4, 8.0), (1600, 1000)).save(os.path.join(folder, 'tmp', 'plan_front.png'))
    elif 'progress' in sys.argv:
        folder = p.save()
        image = Image.new('RGB', (1600, 900))
        for i, name in enumerate(('at_the_door', 'living_south', 'galley', 'first_class', 'cockpit', 'map_and_radio')):
            eye, target, fov = VIEWS[name]
            things = p.things() + (people_things() if name in ('living_south',) else [])
            image.paste(shot(eye, target, fov, (534, 450), things=things), (i % 3 * 533, i // 3 * 450))
        image.save(os.path.join(folder, 'progress.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
        print('seconds %.0f' % (time.time() - start))
