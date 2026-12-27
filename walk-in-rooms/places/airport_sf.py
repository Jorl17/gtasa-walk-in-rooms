"""Easter Bay Airport: a part of the terminal behind the entrance of Enterable Hidden Interiors, with the desk of the invented airline
Pelican Swift, a departure board, rows of seats, a luggage belt that turns, a kiosk, telephones, a restroom and the lost luggage office.

The terminal is one model of the game, on the map once. Its front behind the entrance is a straight painted wall with three double doors,
17.8 m long. We cut that wall out and put a glazed front in its place with the same picture, see-through, and three double doors that
swing. Behind it the model is empty, so the room has walls of its own on every side. Nothing leads to the airfield.

All numbers of the room are in "room coordinates": x along the front to the right for someone who comes in, y into the building, z
above the floor. The front is at a slant to the map, so Q() turns them into the frame of the building."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import flat
import life
import moving
import pictures
import scene
import sets
import txd
from place import Place

p = Place('AirportSF', 'airport_02_sfse', (-1385, -272), 100020)
B = p.building

# The two ends of the painted wall with the doors, on the map. C is where the front bends.
C = np.array([-1410.734375, -295.5234375, 13.1484375])
E = np.array([-1399.125, -308.96875, 13.1484375])
U = (E - C)[:2] / np.linalg.norm((E - C)[:2])
V = np.array([-U[1], U[0]])                      # into the building
ANG = math.degrees(math.atan2(U[1], U[0]))       # the direction of +x of the room, in the frame of the building
FZ = 13.17                                       # the floor, 2 cm above the pavement
ORIGIN = np.array([C[0], C[1], FZ])
R = np.array([[U[0], U[1], 0], [V[0], V[1], 0], [0, 0, 1.0]])


def W(x, y, z=0.0):
    """A point of the room in the world."""
    return ORIGIN + np.array([x, y, z], float) @ R


def Q(x, y, z=0.0):
    """A point of the room in the frame of the building."""
    return B.local(W(x, y, z))


X0, X1 = 0.35, 16.75                 # inner faces of the side walls of the hall
FRONT = 0.02                         # inner face of the glazed front
BACK = 11.60                         # inner face of the back wall of the hall
T = 0.15                             # thickness of the back wall
H = 3.20                             # ceiling
OX1, OY1 = 6.80, 15.20               # the lost luggage office: x X0..OX1, y BACK+T..OY1
RX0, RY1 = 13.60, 14.30              # the restroom: x RX0..X1, y BACK+T..RY1
DOORS_X = (2.96, 8.88, 14.80)        # the middle of each painted double door
HALF = 0.92                          # half of the opening of a double door
DOOR_TOP = 2.07
HATCH = (1.35, 3.85, 1.02, 2.20)     # x from, x to, z from, z to
STAFF = (5.10, 5.99)
WC = (14.55, 15.44)

# ------------------------------------------------------------------------------------------------------------- textures

FONTS = 'C:/Windows/Fonts/'


def font(size, name='arialbd.ttf'):
    return ImageFont.truetype(FONTS + name, size)


def grain(im, amount, seed=1):
    a = np.asarray(im.convert('RGB')).astype(float)
    rng = np.random.default_rng(seed)
    small = Image.fromarray(rng.integers(0, 255, (12, 12)).astype(np.uint8)).resize(im.size, Image.BICUBIC)
    a += (rng.normal(0, amount / 2, a.shape[:2]) + (np.asarray(small).astype(float) - 128) / 128 * amount)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def terrazzo():
    im = grain(Image.new('RGB', (256, 256), (168, 163, 150)), 12, 3)
    d, rng = ImageDraw.Draw(im), np.random.default_rng(4)
    for _ in range(1500):
        x, y, r = rng.integers(0, 256), rng.integers(0, 256), rng.integers(1, 3)
        d.ellipse((x, y, x + r, y + r), fill=[(120, 112, 100), (205, 200, 188), (135, 95, 75), (90, 100, 96)][rng.integers(0, 4)])
    for k in (0, 128):
        d.line((k, 0, k, 255), fill=(128, 118, 100), width=2)
        d.line((0, k, 255, k), fill=(128, 118, 100), width=2)
    return im


def wall_paint():
    """One repeat is one storey: a dado of teal tiles, a dark rail, and cream paint."""
    im = Image.new('RGB', (256, 256), (214, 204, 182))
    d = ImageDraw.Draw(im)
    dado = 256 - int(256 * 1.1 / H)
    d.rectangle((0, dado, 255, 255), fill=(66, 116, 118))
    for x in range(0, 256, 32):
        d.line((x, dado, x, 255), fill=(48, 92, 96), width=2)
    d.line((0, (dado + 255) // 2, 255, (dado + 255) // 2), fill=(48, 92, 96), width=2)
    d.rectangle((0, dado - 7, 255, dado), fill=(96, 70, 48))
    d.rectangle((0, 248, 255, 255), fill=(56, 50, 44))
    return grain(im, 8, 5)


def ceiling_tiles():
    im = Image.new('RGB', (128, 128), (208, 206, 198))
    d, rng = ImageDraw.Draw(im), np.random.default_rng(6)
    for _ in range(500):
        d.point((int(rng.integers(0, 128)), int(rng.integers(0, 128))), fill=(170, 168, 160))
    for k in (0, 64):
        d.line((k, 0, k, 127), fill=(150, 150, 146), width=2)
        d.line((0, k, 127, k), fill=(150, 150, 146), width=2)
    return grain(im, 5, 7)


# Plain materials, all on one texture: one draw call for the seats, the things in the office and the rest.
SWATCH = {'orange': (204, 104, 38), 'steel': (156, 162, 168), 'dark': (50, 50, 54), 'rubber': (34, 34, 36), 'brass': (196, 158, 70),
          'white': (232, 230, 222), 'red': (164, 44, 38), 'blue': (44, 74, 140), 'green': (50, 108, 68), 'yellow': (218, 180, 48),
          'wood': (128, 88, 52), 'black': (20, 20, 22), 'tan': (172, 138, 96), 'pink': (196, 112, 128), 'purple': (106, 70, 124),
          'teal': (48, 118, 122)}
NAMES = list(SWATCH)


def swatches():
    im = Image.new('RGB', (256, 256))
    rng = np.random.default_rng(8)
    for i, name in enumerate(NAMES):
        cell = np.array(SWATCH[name], float) + rng.normal(0, 3.5, (64, 64))[..., None]
        cell += np.linspace(8, -8, 64)[:, None, None]
        im.paste(Image.fromarray(np.clip(cell, 0, 255).astype(np.uint8)), ((i % 4) * 64, (i // 4) * 64))
    return im


def lace():
    im = Image.new('RGB', (128, 128), (236, 232, 224))
    d = ImageDraw.Draw(im)
    for y in range(0, 128, 12):
        for x in range((y // 12 % 2) * 6, 128, 12):
            d.ellipse((x - 3, y - 3, x + 3, y + 3), outline=(206, 200, 190))
    for y in (104, 120):
        for x in range(0, 128, 16):
            d.arc((x, y - 8, x + 16, y + 8), 0, 180, fill=(190, 182, 170), width=2)
    return grain(im, 4, 9)


p.texture('ar_air_floor', terrazzo(), plain=True)
p.texture('ar_air_wall', wall_paint(), plain=True)
p.texture('ar_air_ceil', ceiling_tiles(), plain=True)
p.texture('ar_air_sw', swatches(), plain=True)
p.texture('ar_air_lace', lace(), plain=True)
p.texture('ar_air_conc', like=('airportrminl_sfse', 'ws_airportwall1'))

# ---------------------------------------------------------------- signs, the board and the tags, all on one sheet

SHEETS = [Image.new('RGB', (1024, 1024), (90, 90, 90))]
AREA = {}
_next = [0, 0, 0]  # x, y, height of the row


def area(name, w, h):
    """A free place of this size on the sheet, to draw on."""
    x, y, row = _next
    if x + w > 1024:
        x, y, row = 0, y + row + 4, 0
    if y + h > 1024:
        SHEETS.append(Image.new('RGB', (1024, 1024), (90, 90, 90)))
        x, y, row = 0, 0, 0
    AREA[name] = (x, y, x + w, y + h, len(SHEETS) - 1)
    _next[:] = [x + w + 4, y, max(row, h)]


def paste(name, im):
    SHEETS[AREA[name][4]].paste(im, AREA[name][:2])


def lines(name, w, h, paper, rows, frame=None, wear=5, scale=1.0):
    """rows: (y, text, size, colour, font file). Every line is centred and fits. It takes `scale` of this size on the sheet."""
    area(name, int(w * scale), int(h * scale))
    im = Image.new('RGB', (w, h), paper)
    d = ImageDraw.Draw(im)
    for y, text, size, colour, *face in rows:
        f = font(size, *face)
        while d.textlength(text, font=f) > w * 0.9:
            size -= 1
            f = font(size, *face)
        d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=colour)
    if frame:
        d.rectangle((3, 3, w - 4, h - 4), outline=frame, width=3)
    paste(name, grain(im, wear, len(AREA)).resize((int(w * scale), int(h * scale)), Image.LANCZOS))


FLIGHTS = (('08:10', 'LOS SANTOS', 'PS 101', 'DEPARTED'), ('09:45', 'LAS VENTURAS', 'PS 212', 'DELAYED - FOG'),
           ('10:30', 'LIBERTY CITY', 'PS 640', 'DELAYED - FOG'), ('11:15', 'LOS SANTOS', 'PS 103', 'BOARDING'),
           ('12:00', 'VICE CITY', 'PS 777', 'DELAYED - FOG'), ('13:20', 'LAS VENTURAS', 'PS 214', 'ON TIME'),
           ('14:05', 'LOS SANTOS', 'PS 105', 'DELAYED - FOG'), ('15:40', 'BONE COUNTY', 'PS 009', 'ON TIME'))


def board():
    im = Image.new('RGB', (1020, 360), (14, 18, 24))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1019, 62), fill=(232, 186, 40))
    d.text((22, 6), 'DEPARTURES', font=font(46, 'impact.ttf'), fill=(20, 20, 20))
    for x, word in ((520, 'TIME'), (640, 'FLIGHT')):
        pass
    for x, word in ((22, 'TIME'), (160, 'TO'), (520, 'FLIGHT'), (690, 'REMARKS')):
        d.text((x, 68), word, font=font(22), fill=(150, 160, 170))
    for i, (when, to, number, state) in enumerate(FLIGHTS):
        y = 98 + i * 32
        ink = (255, 170, 40) if 'FOG' in state else (120, 220, 120) if state == 'BOARDING' else (225, 230, 225)
        for x, word, c in ((22, when, (225, 230, 225)), (160, to, (225, 230, 225)), (520, number, (225, 230, 225)), (690, state, ink)):
            d.text((x, y), word, font=font(27, 'consolab.ttf'), fill=c)
        d.line((14, y + 30, 1005, y + 30), fill=(40, 48, 58))
    area('board', 1020, 360)
    paste('board', im)


board()
area('airline', 640, 250)
_a = Image.new('RGB', (640, 250), (22, 62, 92))
_d = ImageDraw.Draw(_a)
for k, c in enumerate(((232, 186, 40), (214, 108, 40), (170, 52, 40))):
    _d.polygon([(0, 200 + k * 16), (640, 172 + k * 16), (640, 188 + k * 16), (0, 216 + k * 16)], fill=c)
for y, text, size, colour, face in ((14, 'PELICAN SWIFT', 92, (245, 240, 225), 'impact.ttf'),
                                    (124, 'WE LAND BEFORE YOU LEAVE', 42, (246, 204, 70), 'ariali.ttf')):
    f = font(size, face)
    while _d.textlength(text, font=f) > 590:
        size -= 1
        f = font(size, face)
    _d.text(((640 - _d.textlength(text, font=f)) / 2, y), text, font=f, fill=colour)
paste('airline', grain(_a, 4, 11))
YB, DK, CR = (232, 186, 40), (24, 24, 28), (236, 230, 212)
lines('checkin', 512, 96, YB, ((14, 'CHECK-IN', 58, DK, 'impact.ttf'),))
lines('counter_front', 512, 128, (22, 62, 92), ((8, 'PELICAN SWIFT', 66, (245, 240, 225), 'impact.ttf'),
                                              (88, 'TICKETS  *  BAGGAGE  *  CHECK-IN', 24, (246, 204, 70))))
lines('lost', 512, 96, YB, ((14, 'LOST LUGGAGE', 56, DK, 'impact.ttf'),))
lines('claim', 512, 96, YB, ((14, 'BAGGAGE CLAIM', 56, DK, 'impact.ttf'),))
lines('phones', 384, 96, YB, ((14, 'TELEPHONES', 56, DK, 'impact.ttf'),))
lines('kiosk', 512, 96, (150, 40, 34), ((12, 'NEWS  *  GUM  *  MAPS', 52, CR, 'impact.ttf'),), CR)
lines('wc', 256, 96, YB, ((16, 'RESTROOM', 50, DK, 'impact.ttf'),))
lines('staff', 256, 64, (150, 40, 34), ((10, 'STAFF ONLY', 36, CR),))
lines('ring', 256, 128, CR, ((10, 'Ring the bell.', 34, (30, 40, 90), 'Inkfree.ttf'), (50, 'Then ring it', 34, (30, 40, 90), 'Inkfree.ttf'),
                             (88, 'again. - Walt', 34, (30, 40, 90), 'Inkfree.ttf')))
lines('notice', 384, 256, (238, 236, 228), ((16, 'UNCLAIMED PROPERTY', 32, DK), (70, 'Items are kept for 90 days.', 26, DK),
                                            (108, 'Claims need a ticket stub', 26, DK), (140, 'and a description.', 26, DK),
                                            (196, 'EASTER BAY AIRPORT', 24, DK)), DK)
lines('carryon', 384, 256, (238, 236, 228), ((16, 'CARRY-ON BAGGAGE', 34, DK), (80, 'One bag per passenger.', 28, DK),
                                             (122, 'No fuel. No fireworks.', 28, DK), (164, 'No livestock.', 28, DK),
                                             (212, 'PELICAN SWIFT', 24, (22, 62, 92))), (22, 62, 92))
# The faces of two clocks: one for the hall.
area('clock', 192, 192)
_c = Image.new('RGB', (192, 192), (214, 204, 182))
_d = ImageDraw.Draw(_c)
_d.ellipse((4, 4, 187, 187), fill=(238, 236, 228), outline=DK, width=9)
for k in range(12):
    a = math.radians(k * 30)
    _d.line((96 + 66 * math.sin(a), 96 - 66 * math.cos(a), 96 + 80 * math.sin(a), 96 - 80 * math.cos(a)), fill=DK, width=5 if k % 3 == 0 else 3)
_d.line((96, 96, 96 - 42, 96 - 24), fill=DK, width=9)
_d.line((96, 96, 96 + 10, 96 - 70), fill=DK, width=5)
_d.ellipse((88, 88, 104, 104), fill=(160, 40, 34))
paste('clock', _c)

# The tags of the lost property, on brown card with a hole for the string.


def tag(name, w, h, rows, scale=1.0):
    area(name, int(w * scale), int(h * scale))
    im = Image.new('RGB', (w, h), (222, 198, 146))
    d = ImageDraw.Draw(im)
    d.ellipse((9, h // 2 - 9, 27, h // 2 + 9), fill=(70, 60, 48), outline=(150, 120, 80), width=3)
    for y, text, size in rows:
        f = font(size, 'Inkfree.ttf')
        while d.textlength(text, font=f) > w - 48:
            size -= 1
            f = font(size, 'Inkfree.ttf')
        d.text((36 + (w - 40 - d.textlength(text, font=f)) / 2, y), text, font=f, fill=(24, 30, 80))
    d.rectangle((1, 1, w - 2, h - 2), outline=(150, 120, 80), width=2)
    paste(name, grain(im, 5, len(AREA)).resize((int(w * scale), int(h * scale)), Image.LANCZOS))


tag('t_dress', 448, 300, ((10, 'DRESS, white, 1 (one)', 36), (62, 'Flight PS 212. Rang her', 38), (110, 'in June. She said:', 38),
                          (170, '"Keep it.', 52), (232, 'I kept the cake."', 48)))
tag('t_skis', 256, 112, ((4, 'SKIS  1/91', 34), (48, 'from Las Venturas', 28)))
tag('t_tuba', 256, 112, ((4, 'TUBA  3/89', 34), (48, 'belt no. 2. LOUD', 28)))
tag('t_fish', 256, 112, ((4, 'FISH  8/87', 34), (48, 'no smell. yet', 28)))
tag('t_stag', 256, 112, ((4, 'HEAD  11/90', 34), (48, 'had its own seat', 28)))
tag('t_surf', 256, 112, ((4, 'BOARD  7/88', 34), (48, 'came from the desert', 28)))
tag('t_bag', 192, 96, ((2, 'BAG  5/92', 28), (40, 'no name', 24)))
tag('t_case', 192, 96, ((2, 'CASE  2/90', 28), (40, 'ticks? no.', 24)))
for i in range(14):
    area('u%d' % i, 64, 48)
    im = Image.new('RGB', (64, 48), (222, 198, 146))
    d = ImageDraw.Draw(im)
    s = str(i + 1)
    d.text(((64 - d.textlength(s, font=font(34, 'Inkfree.ttf'))) / 2, 2), s, font=font(34, 'Inkfree.ttf'), fill=(24, 30, 80))
    paste('u%d' % i, im)
for _i, _sheet in enumerate(SHEETS):
    p.texture('ar_air_sign%d' % _i, _sheet)

# Two posters with real places of the game.
for name, eye, target, words in (
        ('ar_air_post1', (2250, 1120, 75), (2090, 1350, 25), 'LAS VENTURAS'),
        ('ar_air_post2', (1650, -1750, 110), (1530, -1350, 80), 'LOS SANTOS')):
    photo = pictures.photo(eye, target, (512, 640), 300, 55).convert('RGB')
    d = ImageDraw.Draw(photo)
    d.rectangle((0, 520, 512, 640), fill=(22, 62, 92))
    for y, text, size, c in ((526, words, 62, (245, 240, 225)), (598, 'PELICAN SWIFT, DAILY*', 30, (246, 204, 70))):
        f = font(size, 'impact.ttf')
        d.text(((512 - d.textlength(text, font=f)) / 2, y), text, font=f, fill=c)
    p.texture(name, photo.resize((256, 512), Image.LANCZOS))

# ------------------------------------------------------------------------------------------------------------- shapes


def lit(n):
    """The day and night light of a face with this normal, so that boxes and tubes have form."""
    k = 0.82 + 0.16 * n[2] + 0.07 * n[0] - 0.05 * n[1]
    return 178 * k, 126 * k


def swatch_uv(name):
    i = NAMES.index(name)
    cx, cy = (i % 4) / 4, (i // 4) / 4

    def uv(points):
        k = len(points)
        a = np.linspace(0, 2 * math.pi, k, endpoint=False)
        return np.stack([cx + 0.125 + 0.08 * np.cos(a), cy + 0.125 + 0.08 * np.sin(a)], 1)
    return uv


def poly(m, points, mat, facing=None, light=None, uv=None, solid=False):
    """A flat face. mat: a swatch, or a texture with uv. facing: any vector to its front side."""
    points = np.asarray(points, float)
    n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
    if facing is None:
        facing = n
    n = n / (np.linalg.norm(n) or 1) * (1 if np.dot(n, facing) >= 0 else -1)
    if mat in SWATCH:
        mat, uv = 'ar_air_sw', swatch_uv(mat)
    elif uv is None:
        uv = lambda pts: np.stack([(pts[:, 0] + pts[:, 1]) * 1.5, -pts[:, 2] * 1.5], 1)
    m.face(points, n, mat, uv, light or lit(n), solid)


def box(m, low, high, mat, solid=False, skip='', light=None):
    """skip: faces to leave out, as 'b' bottom, 't' top, 'x' 'X' 'y' 'Y' for the low and high sides."""
    x0, y0, z0 = low
    x1, y1, z1 = high
    for key, n, q in (('x', (-1, 0, 0), ((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1))),
                      ('X', (1, 0, 0), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))),
                      ('y', (0, -1, 0), ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))),
                      ('Y', (0, 1, 0), ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1))),
                      ('b', (0, 0, -1), ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0))),
                      ('t', (0, 0, 1), ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)))):
        if key not in skip:
            poly(m, q, mat, n, light)
    if solid:
        hull(m, low, high)


def hull(m, low, high):
    """Collision only: a box."""
    x0, y0, z0 = low
    x1, y1, z1 = high
    for q in (((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)), ((x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)),
              ((x0, y0, z0), (x0, y0, z1), (x1, y0, z1), (x1, y0, z0)), ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)),
              ((x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1))):
        m.collide(np.array(q, float), both=True)


def tube(m, path, radius, mat, sides=6, caps=False, inner=False):
    """A round bar along a path. radius: one number, or one for each point of the path."""
    path = np.asarray(path, float)
    radii = np.broadcast_to(radius, len(path))
    rings, a = [], None
    for i, q in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        # each ring keeps the turn of the one before it, so that the bar does not twist and open in a bend
        a = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)) if a is None else a - d * (a @ d)
        a /= np.linalg.norm(a)
        b = np.cross(d, a)
        rings.append([q + radii[i] * (a * math.cos(t) + b * math.sin(t)) for t in np.arange(sides) * 2 * math.pi / sides])
    for i in range(len(path) - 1):
        for k in range(sides):
            j = (k + 1) % sides
            quad = [rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]]
            out = np.mean(quad, 0) - (path[i] + path[i + 1]) / 2
            poly(m, quad, mat, out)
            if inner:
                poly(m, quad, mat, -out, light=(110, 80))
    if caps:
        poly(m, rings[0], mat, path[0] - path[1])
        poly(m, rings[-1], mat, path[-1] - path[-2])


def picture(m, at, facing, w, h, name, turned=0.0, both=False):
    """A sign or a paper of the sheet, upright, centred at `at`. facing: the horizontal direction that it faces."""
    facing = np.array(facing, float)
    right = np.cross(-facing, (0, 0, 1.0))
    a = math.radians(turned)
    r, up = right * math.cos(a) + np.array((0, 0, 1.0)) * math.sin(a), np.array((0, 0, 1.0)) * math.cos(a) - right * math.sin(a)
    at = np.array(at, float)
    corners = np.array([at - r * w / 2 - up * h / 2, at + r * w / 2 - up * h / 2, at + r * w / 2 + up * h / 2, at - r * w / 2 + up * h / 2])
    if name in AREA:
        x0, y0, x1, y1, sheet = AREA[name]
        u0, u1, v0, v1, tex = (x0 + 1) / 1024, (x1 - 1) / 1024, (y0 + 1) / 1024, (y1 - 1) / 1024, 'ar_air_sign%d' % sheet
    else:
        u0, u1, v0, v1, tex = 0.005, 0.995, 0.003, 0.997, name
    table = {tuple(q.round(4)): uv for q, uv in zip(corners, ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))}
    m.face(corners, facing, tex, lambda pts, t=table: np.array([t[tuple(q.round(4))] for q in pts]), (200, 150))


def dial(m, at, facing, size):
    """The clock of the sheet, cut round, so that no square of paper shows around it."""
    facing = np.array(facing, float)
    right, up = np.cross(-facing, (0, 0, 1.0)), np.array((0, 0, 1.0))
    x0, y0, x1, y1, sheet = AREA['clock']
    turns = np.linspace(0, 2 * math.pi, 24, endpoint=False)
    rim = np.array([at + (right * math.cos(a) + up * math.sin(a)) * size / 2 * 0.97 for a in turns])
    centre, radius = np.array((x0 + x1, y0 + y1)) / 2 / 1024, (x1 - x0) / 2 / 1024 * 0.97
    table = {tuple(q.round(4)): centre + radius * np.array((math.cos(a), -math.sin(a))) for q, a in zip(rim, turns)}
    m.face(rim, facing, 'ar_air_sign%d' % sheet, lambda pts, t=table: np.array([t[tuple(q.round(4))] for q in pts]), (200, 150))


def make(m, name, origin=(0, 0, 0)):
    """A model of ours in room coordinates. origin: the point of the room where the model has its origin."""
    return p.make([dff.merge(m.parts())], Q(*origin), m.solid, rows=R, name=name)


def game(number, x, y, z, turn=0.0):
    """A model of the game at a point of the room, turned by `turn` degrees from the directions of the room."""
    name, archive = assets.models()[number][:2]
    a = math.radians(ANG + turn)
    rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    t = scene.Thing(name, archive, W(x, y, z), rows, number=number)
    p.room.append(t)
    return t


PX, NX, PY, NY, UP, DOWN = (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)

# ------------------------------------------------------------------------------------------------------------- the walls

shell = flat.Model(p)


def plane(axis, at, a, b, z0, z1, facing, tex, solid=True):
    """An upright wall at `axis` = at, from a to b along the other axis."""
    q = np.full((4, 3), at, float)
    q[:, 1 - axis] = [a, b, b, a]
    q[:, 2] = [z0, z0, z1, z1]
    side = 1 - axis
    if tex == 'ar_air_wall':
        uv = lambda pts, s=side: np.stack([pts[:, s] * 0.45, (H - pts[:, 2]) / H], 1)
        light = (178, 126) if axis == 1 else (168, 118)
    else:
        uv = lambda pts, s=side: np.stack([pts[:, s] * 0.25, -pts[:, 2] * 0.25], 1)
        light = (60, 45)
    n = [0, 0, 0]
    n[axis] = facing
    shell.face(q, n, tex, uv, light)
    if solid:
        shell.collide(q, both=True)


def wall_with_holes(axis, at, a, b, facing, holes, tex='ar_air_wall'):
    """holes: (from, to, z from, z to)."""
    along = sorted({a, b} | {min(max(h[i], a), b) for h in holes for i in (0, 1)})
    up = sorted({0.0, H} | {min(max(h[i], 0), H) for h in holes for i in (2, 3)})
    for s0, s1 in zip(along, along[1:]):
        for z0, z1 in zip(up, up[1:]):
            if not any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                plane(axis, at, s0, s1, z0, z1, facing, tex)


# side walls of the whole building part
plane(0, X0, FRONT, BACK, 0, H, 1, 'ar_air_wall')
plane(0, X1, FRONT, BACK, 0, H, -1, 'ar_air_wall')
back_holes = [HATCH, (*STAFF, -0.01, DOOR_TOP), (*WC, -0.01, DOOR_TOP)]
wall_with_holes(1, BACK, X0, X1, -1, back_holes)
# the other face of that wall, only where a room is behind it
wall_with_holes(1, BACK + T, X0, OX1, 1, [HATCH, (*STAFF, -0.01, DOOR_TOP)])
wall_with_holes(1, BACK + T, RX0, X1, 1, [(*WC, -0.01, DOOR_TOP)])
# the lost luggage office and the restroom
plane(0, X0, BACK + T, OY1, 0, H, 1, 'ar_air_wall')
plane(0, OX1, BACK + T, OY1, 0, H, -1, 'ar_air_wall')
plane(1, OY1, X0, OX1, 0, H, -1, 'ar_air_wall')
plane(0, RX0, BACK + T, RY1, 0, H, 1, 'ar_air_wall')
plane(0, X1, BACK + T, RY1, 0, H, -1, 'ar_air_wall')
plane(1, RY1, RX0, X1, 0, H, -1, 'ar_air_wall')
# the sides of the openings in the back wall
for x0, x1, z0, z1 in back_holes:
    for x, n in ((x0, PX), (x1, NX)):
        q = [(x, BACK, max(z0, 0)), (x, BACK + T, max(z0, 0)), (x, BACK + T, z1), (x, BACK, z1)]
        poly(shell, q, 'wood', n)
        shell.collide(np.array(q, float), both=True)
    q = [(x0, BACK, z1), (x1, BACK, z1), (x1, BACK + T, z1), (x0, BACK + T, z1)]
    poly(shell, q, 'wood', DOWN)
    shell.collide(np.array(q, float))

# The outer faces, which one can only see from the airfield and the car park. 0.2 m outside the walls.
for axis, at, a, b, facing in ((0, X0 - 0.2, FRONT, OY1 + 0.2, -1), (1, OY1 + 0.2, X0 - 0.2, OX1 + 0.2, 1), (0, OX1 + 0.2, BACK + 0.2, OY1 + 0.2, 1),
                               (1, BACK + 0.2, OX1 + 0.2, RX0 - 0.2, 1), (0, RX0 - 0.2, BACK + 0.2, RY1 + 0.2, -1),
                               (1, RY1 + 0.2, RX0 - 0.2, X1 + 0.2, 1), (0, X1 + 0.2, FRONT, RY1 + 0.2, 1)):
    plane(axis, at, a, b, -0.018, H + 0.2, facing, 'ar_air_conc')

# floor, ceiling and the underside
for x0, x1, y0, y1 in ((X0, X1, FRONT - 0.02, BACK + T), (X0, OX1, BACK + T, OY1), (RX0, X1, BACK + T, RY1)):
    q = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
    poly(shell, q, 'ar_air_floor', UP, (165, 112), lambda pts: pts[:, :2] / 1.6, solid=False)
    shell.collide(np.array(q, float))
    q = [(x0, y0, H), (x1, y0, H), (x1, y1, H), (x0, y1, H)]
    poly(shell, q, 'ar_air_ceil', DOWN, (185, 140), lambda pts: pts[:, :2] / 1.2)
    shell.collide(np.array(q, float)[::-1])
    q = [(x0 - 0.2, y0, -0.018), (x1 + 0.2, y0, -0.018), (x1 + 0.2, y1 + 0.2, -0.018), (x0 - 0.2, y1 + 0.2, -0.018)]
    poly(shell, q, 'ar_air_conc', DOWN, (50, 40))
# lamps: flat panels of light under the ceiling
for x in (2.6, 6.4, 10.6, 14.4):
    for y in (2.4, 5.8, 9.2):
        box(shell, (x - 0.6, y - 0.18, H - 0.05), (x + 0.6, y + 0.18, H - 0.001), 'white', skip='t', light=(255, 250))
for x, y in ((3.4, 13.4), (15.2, 13.0)):
    box(shell, (x - 0.5, y - 0.18, H - 0.05), (x + 0.5, y + 0.18, H - 0.001), 'white', skip='t', light=(255, 250))
make(shell, 'ar_air_shell')

# ------------------------------------------------------------------------------------------------------------- the glazed front


def see_through(name, panes, size=128):
    """A texture of the terminal with glass in these rectangles (left, top, right, bottom of its 128 pixels)."""
    a = np.asarray(txd.image('airportrminl_sfse', name))[..., :3].astype(np.uint8)
    a = np.asarray(Image.fromarray(a).resize((size, size), Image.LANCZOS))
    alpha = np.full((size, size), 255, np.uint8)
    for x0, y0, x1, y1 in panes:
        alpha[y0:y1, x0:x1] = 46
    return Image.fromarray(np.dstack([a, alpha]))


p.texture('ar_air_gdoors', see_through('ws_airportdoors1', [(x0, y0, x1, y1) for x0, x1 in ((8, 35), (38, 62), (66, 91), (95, 121))
                                                           for y0, y1 in ((31, 74), (85, 105))]), plain=True)
p.texture('ar_air_gtop', see_through('ws_airportwin3', [(3, 79, 125, 121)]), plain=True)

glass = flat.Model(p)
SPLIT = 15.8359375 - FZ          # the painted doors end here, and the band of windows begins
TOP_Z = 17.1484375 - FZ          # the soffit
OUT_LIGHT, IN_LIGHT = (20, 190), (120, 90)


def pane(x0, x1, z0, z1):
    """A piece of the front with the picture of the building in the same place: seen from outside it looks as before."""
    for y, facing, light in ((0.0, NY, OUT_LIGHT), (FRONT, PY, IN_LIGHT)):
        q = np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], float)
        if z0 >= SPLIT - 0.001:
            uv = lambda pts: np.stack([-2 + pts[:, 0] / (17.76 / 6), (TOP_Z - pts[:, 2]) / (TOP_Z - SPLIT)], 1)
            tex = 'ar_air_gtop'
        else:
            uv = lambda pts: np.stack([pts[:, 0] / (17.76 / 3), (SPLIT - pts[:, 2]) / (SPLIT + FZ - C[2])], 1)
            tex = 'ar_air_gdoors'
        glass.face(q, facing, tex, uv, light)
    glass.collide(np.array([(x0, 0.01, z0), (x1, 0.01, z0), (x1, 0.01, z1), (x0, 0.01, z1)], float), both=True)


edges = [X0 - 0.2] + [c + s for c in DOORS_X for s in (-HALF, HALF)] + [X1 + 0.2]
for i, (a, b) in enumerate(zip(edges, edges[1:])):
    pane(a, b, DOOR_TOP if i % 2 else -0.02, SPLIT)
pane(edges[0], edges[-1], SPLIT, TOP_Z)
make(glass, 'ar_air_glass').flags = 4
# A sill below the front, which hides the 2 cm between the pavement and our floor, and a post at each end that closes the side walls.
m = flat.Model(p)
poly(m, [(X0 - 0.2, 0.002, -0.018), (X1 + 0.2, 0.002, -0.018), (X1 + 0.2, 0.002, 0.002), (X0 - 0.2, 0.002, 0.002)], 'black', (0, -1, 0), (40, 30))
for a, b in ((X0 - 0.2, X0 + 0.012), (X1 - 0.012, X1 + 0.2)):
    box(m, (a, FRONT + 0.002, 0), (b, FRONT + 0.05, TOP_Z - 0.01), 'dark', skip='bt', light=(60, 45))
make(m, 'ar_air_posts')

# the doors: two leaves in each opening, with the hinges at the outer sides
for c in DOORS_X:
    p.door('shop_narrow', Q(c - 0.95, 0.055, 0), ANG)
    p.door('shop_narrow', Q(c + 0.95, 0.055, 0), ANG + 180)

# ------------------------------------------------------------------------------------------------------------- the building

local = dict(rows=R, origin=B.local(ORIGIN))
low, high = np.array((X0 - 0.2, -0.05, -0.018)), np.array((X1 + 0.2, 0.05, TOP_Z - 0.003))
parts = [cut.part(q, low, high, **local) for q in B.parts]
solid = cut.collision(B.collision, low, high, **local)
p.change_building(parts, solid)

# ------------------------------------------------------------------------------------------------------------- the desk of the airline

m = flat.Model(p)
CX0, CX1, CY0, CY1 = 7.35, 11.35, 8.95, 9.55
box(m, (CX0, CY0 + 0.04, 0), (CX1, CY1, 0.91), 'teal', solid=True, skip='bt')
box(m, (CX0 - 0.06, CY0 - 0.03, 0.91), (CX1 + 0.06, CY1 + 0.03, 0.96), 'wood', solid=True)
box(m, (CX0, CY0 - 0.005, 0), (CX1, CY0 + 0.04, 0.09), 'dark', skip='bY')
picture(m, ((CX0 + CX1) / 2, CY0 + 0.032, 0.52), NY, 2.2, 0.55, 'counter_front')
# The screen looks at the clerk, at +y. Visitors see its closed back.
box(m, (10.25, 9.05, 0.965), (10.47, 9.27, 0.99), 'dark', skip='b')
box(m, (10.17, 9.00, 0.99), (10.55, 9.33, 1.28), 'tan')
box(m, (10.21, 9.33, 1.03), (10.51, 9.335, 1.24), 'black', skip='y')
box(m, (10.15, 9.40, 0.965), (10.57, 9.53, 0.985), 'dark', skip='b')
box(m, (9.55, 9.18, 0.965), (9.85, 9.48, 1.11), 'dark', skip='b')       # printer of boarding passes
box(m, (9.60, 9.19, 1.11), (9.80, 9.40, 1.115), 'white', skip='b')
tube(m, [(8.0, 9.15, 0.965), (8.0, 9.15, 0.99), (8.0, 9.15, 1.02)], [0.06, 0.055, 0.012], 'brass', sides=8, caps=True)
for k in range(5):
    box(m, (8.35 + k * 0.004, 9.1 + k * 0.006, 0.965 + k * 0.006), (8.65, 9.32, 0.971 + k * 0.006), 'white' if k % 2 else 'blue', skip='b')
# the scale for luggage at the end of the desk, with its dial
box(m, (11.55, 8.98, 0), (12.35, 9.55, 0.14), 'steel', solid=True, skip='b')
box(m, (11.60, 9.03, 0.14), (12.30, 9.50, 0.155), 'rubber', skip='b')
tube(m, [(11.48, 9.40, 0), (11.48, 9.40, 1.2)], 0.025, 'steel')
box(m, (11.37, 9.36, 1.2), (11.59, 9.44, 1.42), 'red', skip='')
dial(m, (11.48, 9.355, 1.31), NY, 0.18)
# the belt behind the clerk, which takes the luggage into the wall
box(m, (11.55, 9.75, 0.22), (12.35, BACK - 0.01, 0.34), 'steel', solid=True, skip='b')
box(m, (11.62, 9.78, 0.34), (12.28, BACK - 0.02, 0.355), 'rubber', skip='b')
for y in (9.85, 11.3):
    box(m, (11.6, y, 0), (12.3, y + 0.08, 0.22), 'dark', skip='bt')
box(m, (11.55, BACK - 0.015, 0.35), (12.35, BACK - 0.005, 0.95), 'black', skip='Y')
for k in range(7):
    box(m, (11.57 + k * 0.112, BACK - 0.03, 0.4), (11.665 + k * 0.112, BACK - 0.018, 0.93), 'rubber', skip='Yb')
# the signs behind the desk
picture(m, (8.0, BACK - 0.012, 2.28), NY, 2.5, 0.98, 'airline')
picture(m, (8.0, BACK - 0.014, 2.97), NY, 1.9, 0.33, 'checkin')
box(m, (9.35 + 0.04, BACK - 0.05, 1.79), (13.1, BACK - 0.004, 3.09), 'dark', skip='Y')
picture(m, (11.245, BACK - 0.056, 2.44), NY, 3.55, 1.253, 'board')
# a queue: posts with a red rope, at both sides of the way to the desk
for xs in ((6.9, 7.9), (10.9, 11.9)):
    for x in xs:
        tube(m, [(x, 7.95, 0), (x, 7.95, 0.04)], 0.16, 'brass', sides=8, caps=True)
        tube(m, [(x, 7.95, 0.04), (x, 7.95, 0.95)], 0.025, 'brass', caps=True)
        hull(m, (x - 0.06, 7.89, 0), (x + 0.06, 8.01, 1.0))
    tube(m, [(xs[0], 7.95, 0.92), ((xs[0] + xs[1]) / 2, 7.95, 0.76), (xs[1], 7.95, 0.92)], 0.022, 'red', sides=5)

# ------------------------------------------------------------------------------------------------------------- rows of seats
# Every seat looks into the building, at the board and the desk.

ROWS = (3.30, 4.95, 6.60)
BLOCKS = (5.45, 9.85)
SEAT_W = 0.58
for y in ROWS:
    for x0 in BLOCKS:
        x1 = x0 + 4 * SEAT_W
        box(m, (x0, y - 0.09, 0.30), (x1, y + 0.03, 0.37), 'steel')
        for x in (x0 + 0.25, x1 - 0.31):
            box(m, (x, y - 0.08, 0), (x + 0.06, y + 0.02, 0.30), 'steel', skip='bt')
            box(m, (x - 0.05, y - 0.25, 0), (x + 0.11, y + 0.2, 0.03), 'steel', skip='b')
        for k in range(4):
            a = x0 + k * SEAT_W
            box(m, (a + 0.04, y - 0.22, 0.38), (a + 0.54, y + 0.24, 0.45), 'orange')
            box(m, (a + 0.04, y - 0.30, 0.45), (a + 0.54, y - 0.23, 0.93), 'orange')
            box(m, (a + 0.08, y - 0.26, 0.37), (a + 0.50, y - 0.21, 0.45), 'dark')
        for k in range(5):
            a = x0 + k * SEAT_W
            box(m, (a - 0.025, y - 0.24, 0.60), (a + 0.025, y + 0.18, 0.64), 'dark')
            box(m, (a - 0.015, y - 0.05, 0.37), (a + 0.015, y + 0.03, 0.60), 'steel', skip='bt')
        hull(m, (x0, y - 0.3, 0), (x1, y + 0.24, 0.45))
        hull(m, (x0, y - 0.3, 0.45), (x1, y - 0.23, 0.93))

# ------------------------------------------------------------------------------------------------------------- the belt for luggage
BX, BY = 3.05, 6.35
R_IN, R_BELT, R_OUT = 0.55, 1.18, 1.34
N = 24


def ring(model, r0, r1, z0, z1, mat, centre, steps=N):
    for k in range(steps):
        a, b = (2 * math.pi * (k + d) / steps for d in (0, 1))
        pa, pb = np.array((math.cos(a), math.sin(a), 0)), np.array((math.cos(b), math.sin(b), 0))
        c = np.array((centre[0], centre[1], 0.0))
        h0, h1 = np.array((0, 0, z0)), np.array((0, 0, z1))
        material = mat(k) if callable(mat) else mat
        poly(model, [c + pa * r0 + h1, c + pa * r1 + h1, c + pb * r1 + h1, c + pb * r0 + h1], material, UP)
        if z1 - z0 > 0.02:
            poly(model, [c + pa * r1 + h0, c + pb * r1 + h0, c + pb * r1 + h1, c + pa * r1 + h1], material, pa + pb)
            if r0 > 0:
                poly(model, [c + pa * r0 + h0, c + pb * r0 + h0, c + pb * r0 + h1, c + pa * r0 + h1], material, -(pa + pb))


ring(m, R_BELT, R_OUT, 0.0, 0.46, 'steel', (BX, BY))
ring(m, R_BELT + 0.02, R_OUT - 0.02, 0.46, 0.49, 'rubber', (BX, BY))
# the island in the middle
for k in range(12):
    a, b = (2 * math.pi * (k + d) / 12 for d in (0, 1))
    pa, pb = np.array((math.cos(a), math.sin(a), 0)) * R_IN, np.array((math.cos(b), math.sin(b), 0)) * R_IN
    c = np.array((BX, BY, 0.0))
    poly(m, [c + pa, c + pb, c + pb + (0, 0, 0.42), c + pa + (0, 0, 0.42)], 'steel', pa + pb)
    poly(m, [c + pa + (0, 0, 0.42), c + pb + (0, 0, 0.42), c + (0, 0, 0.92)], 'steel' if k % 2 else 'dark', pa + pb + (0, 0, 1))
for k in range(8):
    a, b = (2 * math.pi * (k + d) / 8 for d in (0, 1))
    q = [(BX + R_OUT * math.cos(a), BY + R_OUT * math.sin(a), 0), (BX + R_OUT * math.cos(b), BY + R_OUT * math.sin(b), 0),
         (BX + R_OUT * math.cos(b), BY + R_OUT * math.sin(b), 0.9), (BX + R_OUT * math.cos(a), BY + R_OUT * math.sin(a), 0.9)]
    m.collide(np.array(q, float), both=True)
# the sign above the belt
for x in (BX - 0.85, BX + 0.85):
    tube(m, [(x, BY, H), (x, BY, 2.72)], 0.012, 'steel', sides=4)
box(m, (BX - 1.05, BY - 0.02, 2.36), (BX + 1.05, BY + 0.02, 2.74), 'dark')
for y, n in ((BY - 0.025, NY), (BY + 0.025, PY)):
    picture(m, (BX, y, 2.55), n, 2.02, 0.37, 'claim')
make(m, 'ar_air_desk')

# The part that turns: the slats of the belt and the one suitcase that nobody takes.
turning = flat.Model(p)
ring(turning, R_IN + 0.02, R_BELT - 0.01, 0.36, 0.40, lambda k: 'rubber' if k % 2 else 'dark', (0, 0))


def copied(number, at, turn=0.0, size=None):
    """The shape of a model of the game as part of a model of ours, in room coordinates. at: where the middle of its underside
    stands. size: stretch it to this width, depth and height."""
    name, archive = assets.models()[number][:2]
    parts = dff.read(assets.files().get(name + '.dff'))
    allv = np.vstack([q.v for q in parts])
    low, high = allv.min(0), allv.max(0)
    k = np.ones(3) if size is None else np.array(size) / (high - low)
    mid = np.array(((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]))
    a = math.radians(turn)
    spin = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    out = []
    for q in parts:
        q = dff.merge([q])
        q.v = (q.v - mid) * k @ spin + at
        if q.normal is not None:
            q.normal = q.normal @ spin
        q.day = np.tile(np.array([[170, 170, 166, 255]], np.uint8), (len(q.v), 1))
        q.night = np.tile(np.array([[122, 116, 106, 255]], np.uint8), (len(q.v), 1))
        q.extension = b''
        for material in q.materials:
            if material['texture']:
                p.texture(material['texture'], like=(archive, material['texture']))
        out.append(q)
    return out


# 68 x 20 x 50 cm, standing on the belt, along the ring
case = copied(1210, (0.87, 0, 0.40), 90, (0.68, 0.2, 0.5))
belt = p.make([dff.merge(turning.parts())] + case, Q(BX, BY, 0), None, rows=R, name='ar_air_belt')
belt.parts = [dff.merge(belt.parts)]
moving.turn(p, belt, 'z', 16, hours=(5, 23))

# ------------------------------------------------------------------------------------------------------------- walls of the hall: papers
m = flat.Model(p)
for name, y in (('ar_air_post1', 2.2), ('ar_air_post2', 9.9)):
    box(m, (X0 + 0.002, y - 0.5, 0.96), (X0 + 0.02, y + 0.5, 2.74), 'wood', skip='x')
    picture(m, (X0 + 0.022, y, 1.85), PX, 0.9, 1.7, name)
dial(m, (X0 + 0.012, 6.35, 2.55), PX, 0.55)
picture(m, (X0 + 0.012, 4.2, 1.6), PX, 0.6, 0.4, 'carryon')
# the sign of the lost luggage and the hatch with its ledge
picture(m, (2.6, BACK - 0.012, 2.52), NY, 2.3, 0.43, 'lost')
box(m, (HATCH[0] - 0.08, BACK - 0.2, 0.96), (HATCH[1] + 0.08, BACK + T + 0.2, 1.02), 'wood', solid=True)
for x in (HATCH[0] - 0.07, HATCH[1] + 0.01):
    box(m, (x, BACK - 0.02, 1.02), (x + 0.06, BACK, 2.26), 'wood', skip='Yb')
box(m, (HATCH[0] - 0.07, BACK - 0.02, 2.2), (HATCH[1] + 0.07, BACK, 2.26), 'wood', skip='Y')
box(m, (HATCH[0], BACK - 0.03, 2.06), (HATCH[1], BACK - 0.02, 2.2), 'steel')  # the rolled shutter
tube(m, [(1.75, BACK - 0.08, 1.02), (1.75, BACK - 0.08, 1.05), (1.75, BACK - 0.08, 1.085)], [0.06, 0.055, 0.012], 'brass', sides=8, caps=True)
picture(m, (4.48, BACK - 0.01, 1.55), NY, 0.5, 0.25, 'ring', turned=-4)
picture(m, (0.82, BACK - 0.01, 1.55), NY, 0.48, 0.32, 'notice')
picture(m, (5.545, BACK - 0.012, 2.28), NY, 0.62, 0.155, 'staff')
picture(m, (14.995, BACK - 0.012, 2.32), NY, 0.7, 0.26, 'wc')

# ------------------------------------------------------------------------------------------------------------- the telephones
for i, y in enumerate((7.55, 8.55, 9.55)):
    game(1216, X1 - 0.27, y, 0.7, turn=-90)
picture(m, (X1 - 0.012, 8.55, 2.3), NX, 1.3, 0.33, 'phones')

# ------------------------------------------------------------------------------------------------------------- the kiosk
KX = 14.55
box(m, (KX, 2.85, 0), (KX + 0.45, 5.25, 0.91), 'red', solid=True, skip='bt')
box(m, (KX - 0.05, 2.80, 0.91), (KX + 0.50, 5.30, 0.96), 'wood', solid=True)
box(m, (KX + 0.45, 2.85, 0), (X1, 3.30, 0.91), 'red', solid=True, skip='bt')
box(m, (KX + 0.50, 2.80, 0.91), (X1, 3.35, 0.96), 'wood', solid=True)
# jars of sweets and a rack of gum on the counter
for i, c in enumerate(('red', 'yellow', 'green')):
    y = 3.0 + i * 0.22
    tube(m, [(KX + 0.3, y, 0.96), (KX + 0.3, y, 1.14)], 0.075, c, sides=8, caps=True)
    tube(m, [(KX + 0.3, y, 1.14), (KX + 0.3, y, 1.17)], 0.05, 'steel', sides=8, caps=True)
for k in range(3):
    box(m, (KX + 0.02 + k * 0.11, 4.75, 0.96 + k * 0.04), (KX + 0.12 + k * 0.11, 5.15, 1.0 + k * 0.04), ('pink', 'blue', 'white')[k], skip='b')
box(m, (KX + 0.08, 4.0, 0.96), (KX + 0.36, 4.3, 1.1), 'dark', skip='b')   # the money box; its open side is at the seller
box(m, (KX + 0.36, 4.03, 0.98), (KX + 0.40, 4.27, 1.02), 'steel')
# the sign hangs from the ceiling over the counter
for y in (3.0, 5.1):
    tube(m, [(KX + 0.1, y, H), (KX + 0.1, y, 2.75)], 0.012, 'steel', sides=4)
box(m, (KX + 0.08, 2.8, 2.35), (KX + 0.12, 5.3, 2.77), 'dark')
picture(m, (KX + 0.075, 4.05, 2.56), NX, 2.4, 0.4, 'kiosk')
make(m, 'ar_air_paper')
for y, z in ((3.65, 0.96), (4.55, 0.96)):
    game(2855, KX + 0.2, y, z, turn=90)
sets.shelves(p, Q(X1, 4.55, 0), ANG + 180, units=3, levels=4, goods=('sweets', 'paper'), height=1.9, seed=5)

# ------------------------------------------------------------------------------------------------------------- small things of the hall
# The trolleys are copies of the game's one. A placed 1572 stops the check of the kit, see the report.
m = flat.Model(p)
hull(m, (0.38, 1.3, 0), (1.8, 3.05, 1.1))
p.make([dff.merge(copied(1572, (1.12, 1.75, 0), 90) + copied(1572, (1.12, 2.6, 0), 90))], Q(0, 0, 0), m.solid, rows=R,
       name='ar_air_trolleys').flags = 0x200000      # the basket is seen from both sides
for x, y in ((5.3, 0.55), (11.5, 0.55)):
    bin_ = flat.Model(p)
    tube(bin_, [(x, y, 0), (x, y, 0.75)], 0.2, 'green', sides=10)
    tube(bin_, [(x, y, 0.75), (x, y, 0.82)], [0.22, 0.17], 'steel', sides=10, caps=True)
    hull(bin_, (x - 0.19, y - 0.19, 0), (x + 0.19, y + 0.19, 0.8))
    make(bin_, 'ar_air_bin%d' % int(x), ) if False else None
    if x < 6:
        bins = bin_
    else:
        for t, faces in bin_.faces.items():
            bins.faces.setdefault(t, []).extend(faces)
        bins.solid.add(bin_.solid.v, bin_.solid.t, bin_.solid.mat, bin_.solid.light)
# two mats before the doors, where the game shows where to walk
for c in DOORS_X:
    poly(bins, [(c - 0.9, 0.2, 0.006), (c + 0.9, 0.2, 0.006), (c + 0.9, 1.2, 0.006), (c - 0.9, 1.2, 0.006)], 'dark', UP, (120, 90))

# ------------------------------------------------------------------------------------------------------------- the lost luggage office
m = bins


def card(at, facing, name, w=0.2, h=0.09, turned=0.0):
    """A tag on a string."""
    at = np.array(at, float)
    tube(m, [at + (0, 0, h / 2 + 0.07), at + (0, 0, h / 2 - 0.02)], 0.004, 'tan', sides=3)
    picture(m, at, facing, w, h, name, turned)
    # the back of the card
    front = np.array(facing, float)
    right, a = np.cross(-front, (0, 0, 1.0)), math.radians(turned)
    r, up = right * math.cos(a) + np.array((0, 0, math.sin(a))), np.array((0, 0, math.cos(a))) - right * math.sin(a)
    back = at - front * 0.002
    poly(m, [back - r * w / 2 - up * h / 2, back + r * w / 2 - up * h / 2, back + r * w / 2 + up * h / 2, back - r * w / 2 + up * h / 2], 'tan', -front)


# shelves along the back wall
SY = OY1 - 0.45
for z in (0.35, 1.05, 1.75):
    box(m, (0.45, SY, z), (4.55, OY1 - 0.005, z + 0.04), 'wood', skip='Y')
for x in (0.45, 1.8, 3.15, 4.51):
    box(m, (x, SY, 0), (x + 0.04, SY + 0.04, 2.25), 'dark', skip='b')
hull(m, (0.45, SY, 0), (4.55, OY1, 2.25))


def suitcase(x, z, w, h, colour, name=None, deep=0.3):
    y = SY + 0.08
    box(m, (x, y, z), (x + w, y + deep, z + h), colour, skip='b')
    for dx in (0.16, w - 0.20):
        box(m, (x + dx, y - 0.006, z), (x + dx + 0.04, y, z + h), 'tan', skip='Yb')
    box(m, (x + w / 2 - 0.07, y + 0.1, z + h), (x + w / 2 + 0.07, y + 0.14, z + h + 0.035), 'black', skip='b')
    if name:
        card((x + w * 0.62, y - 0.02, z + h * 0.45), NY, name, turned=-8)


suitcase(0.55, 0.39, 0.62, 0.42, 'blue', 't_case')
suitcase(1.22, 0.39, 0.5, 0.36, 'green')
suitcase(2.0, 0.39, 0.7, 0.5, 'tan', 't_bag')
suitcase(2.75, 0.39, 0.34, 0.55, 'red')
suitcase(0.6, 1.09, 0.5, 0.34, 'purple', 't_bag')
suitcase(0.62, 1.43, 0.44, 0.24, 'yellow')
suitcase(1.95, 1.09, 0.72, 0.46, 'black', 't_case')
suitcase(3.3, 1.09, 0.55, 0.4, 'red', 't_bag')
suitcase(2.35, 1.79, 0.6, 0.38, 'blue')
suitcase(3.3, 1.79, 0.42, 0.3, 'pink', 't_case')
suitcase(3.9, 0.39, 0.5, 0.6, 'dark')
# duffel bags: round, with two straps
for x, z, colour in ((1.25, 1.09, 'teal'), (0.6, 1.79, 'tan'), (3.9, 1.09, 'green')):
    y = SY + 0.22
    tube(m, [(x, y, z + 0.14), (x + 0.55, y, z + 0.14)], 0.14, colour, sides=8, caps=True)
    for dx in (0.12, 0.4):
        tube(m, [(x + dx, y, z + 0.14), (x + dx + 0.04, y, z + 0.14)], 0.146, 'black', sides=8)


def tuba(x, y):
    """A tuba that stands on its curve, with the bell up and a little to the front."""
    bell = [(x + 0.08, y, 0.55), (x + 0.1, y - 0.02, 0.85), (x + 0.12, y - 0.07, 1.02), (x + 0.13, y - 0.14, 1.14), (x + 0.135, y - 0.19, 1.19)]
    tube(m, bell, [0.075, 0.095, 0.13, 0.2, 0.27], 'brass', sides=10, inner=True)
    loop = [(x + 0.08, y, 0.55), (x + 0.06, y, 0.2), (x - 0.03, y, 0.07), (x - 0.17, y, 0.07), (x - 0.26, y, 0.2), (x - 0.27, y, 0.7),
            (x - 0.21, y, 0.84), (x - 0.09, y, 0.84), (x - 0.04, y, 0.7), (x - 0.04, y, 0.36)]
    tube(m, loop, [0.075, 0.07, 0.062, 0.055, 0.048, 0.042, 0.038, 0.034, 0.03, 0.028], 'brass', sides=7, caps=True)
    for k in range(3):
        vx = x - 0.19 + k * 0.065
        tube(m, [(vx, y - 0.09, 0.32), (vx, y - 0.09, 0.62)], 0.022, 'brass', sides=6, caps=True)
        tube(m, [(vx, y - 0.09, 0.62), (vx, y - 0.09, 0.67)], 0.012, 'white', sides=6, caps=True)
    tube(m, [(x - 0.27, y, 0.68), (x - 0.36, y - 0.06, 0.74), (x - 0.40, y - 0.11, 0.74)], [0.016, 0.012, 0.022], 'steel', sides=6, caps=True)
    hull(m, (x - 0.4, y - 0.3, 0), (x + 0.4, y + 0.15, 1.2))
    card((x + 0.12, y - 0.2, 0.62), NY, 't_tuba', 0.24, 0.105, turned=6)


tuba(5.9, OY1 - 0.38)


def ski(x, y, lean, colour):
    """Leans against the left wall."""
    foot, top = np.array((x + lean, y, 0.0)), np.array((x, y, 1.75))
    d = (top - foot) / np.linalg.norm(top - foot)
    side = np.array((0, 0.045, 0))
    front = np.cross((0, 1, 0), d)
    front = front if front[0] > 0 else -front
    for a, b, off in ((foot, top, 0.0), (top, top + d * 0.14 + front * 0.09, 0.0)):
        poly(m, [a - side, a + side, b + side, b - side], colour, front)
        poly(m, [a - side, a + side, b + side, b - side], 'black', -front)
    mid_ = foot + (top - foot) * 0.48 + front * 0.015
    box(m, tuple(mid_ - (0.03, 0.035, 0.09)), tuple(mid_ + (0.02, 0.035, 0.09)), 'dark')


for y, colour in ((12.1, 'red'), (12.24, 'red'), (12.45, 'blue'), (12.59, 'blue')):
    ski(X0 + 0.04, y, 0.3, colour)
for y in (12.12, 12.5):
    tube(m, [(X0 + 0.45, y + 0.18, 0), (X0 + 0.05, y + 0.18, 1.3)], 0.009, 'steel', sides=4)
hull(m, (X0, 12.0, 0), (X0 + 0.38, 12.7, 1.7))
card((X0 + 0.3, 12.35, 1.0), PX, 't_skis', 0.24, 0.105, turned=5)


def lathe(cx, cy, profile, mat, sides=12, squash=1.0, uv_scale=1.0):
    """A turned shape: profile is (z, radius) from bottom to top."""
    for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
        for k in range(sides):
            a, b = (2 * math.pi * (k + d) / sides for d in (0, 1))
            q = [(cx + r0 * math.cos(a), cy + r0 * squash * math.sin(a), z0), (cx + r0 * math.cos(b), cy + r0 * squash * math.sin(b), z0),
                 (cx + r1 * math.cos(b), cy + r1 * squash * math.sin(b), z1), (cx + r1 * math.cos(a), cy + r1 * squash * math.sin(a), z1)]
            out = (math.cos((a + b) / 2), math.sin((a + b) / 2), 0.2)
            if mat == 'ar_air_lace':
                n = np.array(out) / np.linalg.norm(out)
                uv = lambda pts, k=k, z0=z0, z1=z1: np.array([((k + (1 if i in (1, 2) else 0)) / sides * 3, (1.45 - q[2]) / 1.4)
                                                            for i, q in enumerate(pts)])
                uv = lambda pts, cx=cx, cy=cy, mid_=(a + b) / 2: np.stack([
                    ((np.arctan2(pts[:, 1] - cy, pts[:, 0] - cx) - mid_ + math.pi) % (2 * math.pi) - math.pi + mid_) / (2 * math.pi) * 3,
                    (1.45 - pts[:, 2]) / 1.4], 1)
                m.face(np.array(q, float), n, mat, uv, lit(n * (0.7, 0.7, 1) + (0, 0, 0.4)))
            else:
                poly(m, q, mat, out)


# the wedding dress on a dressmaker's form, turned to the hatch
DX, DY_ = 0.92, 13.62
lathe(DX, DY_, [(0.04, 0.46), (0.3, 0.37), (0.75, 0.22), (1.0, 0.12)], 'ar_air_lace', sides=14, squash=0.85)
lathe(DX, DY_, [(1.0, 0.12), (1.18, 0.15), (1.34, 0.17), (1.42, 0.12), (1.42, 0.0)], 'ar_air_lace', sides=10, squash=0.6)
lathe(DX, DY_, [(1.0, 0.128), (1.06, 0.128)], 'pink', sides=10, squash=0.65)
lathe(DX, DY_, [(1.42, 0.05), (1.52, 0.045), (1.55, 0.065), (1.55, 0.0)], 'wood', sides=8)
for s in (-1, 1):
    lathe(DX + s * 0.17, DY_, [(1.26, 0.0), (1.26, 0.035), (1.34, 0.08), (1.42, 0.035), (1.42, 0.0)], 'ar_air_lace', sides=8, squash=0.9)
hull(m, (DX - 0.42, DY_ - 0.36, 0), (DX + 0.42, DY_ + 0.36, 1.55))
card((DX + 0.3, DY_ - 0.47, 1.02), NY, 't_dress', 0.46, 0.31, turned=-5)

# the mounted fish on a board, on the right wall
box(m, (OX1 - 0.035, 12.6, 1.62), (OX1 - 0.002, 13.6, 2.18), 'wood', skip='X')
box(m, (OX1 - 0.05, 12.66, 1.67), (OX1 - 0.035, 13.54, 2.13), 'green', skip='X')
card((OX1 - 0.07, 13.45, 1.55), NX, 't_fish', 0.24, 0.105, turned=-7)
# the fourteen umbrellas, on a rail below the fish
tube(m, [(OX1 - 0.09, 12.25, 1.18), (OX1 - 0.09, 14.55, 1.18)], 0.016, 'steel', caps=True)
for y in (12.3, 13.4, 14.5):
    tube(m, [(OX1 - 0.09, y, 1.18), (OX1 - 0.001, y, 1.18)], 0.012, 'steel', sides=4)
COLOURS = ('black', 'red', 'blue', 'black', 'yellow', 'green', 'black', 'purple', 'teal', 'black', 'pink', 'blue', 'red', 'black')
for i, colour in enumerate(COLOURS):
    x, y = OX1 - 0.09, 12.36 + i * 0.16
    tube(m, [(x, y, 1.14), (x, y, 1.20), (x - 0.04, y, 1.22), (x - 0.08, y, 1.19), (x - 0.08, y, 1.14)], 0.011, 'wood', sides=4)
    tube(m, [(x, y, 1.14), (x, y, 1.02), (x, y, 0.62), (x, y, 0.36), (x, y, 0.3)], [0.012, 0.02, 0.055, 0.012, 0.004], colour, sides=6, caps=True)
    card((x - 0.075, y, 0.86), NX, 'u%d' % i, 0.075, 0.056)
hull(m, (OX1 - 0.18, 12.25, 0), (OX1, 14.55, 1.2))

# the stag and the surfboard
card((5.45, OY1 - 0.34, 1.72), NY, 't_stag', 0.24, 0.105, turned=4)
card((4.86, OY1 - 0.17, 1.15), NY, 't_surf', 0.24, 0.105, turned=-6)
# the notice of the office and a stool for the man
box(m, (3.95, 13.0, 0.56), (4.33, 13.38, 0.62), 'wood', solid=True)
for x, y in ((3.98, 13.03), (4.26, 13.03), (3.98, 13.31), (4.26, 13.31)):
    box(m, (x, y, 0), (x + 0.04, y + 0.04, 0.56), 'dark', skip='bt')
make(m, 'ar_air_lost')

game(1736, 5.45, OY1 - 0.33, 2.25, turn=0)
game(2404, 4.86, OY1 - 0.11, 1.26, turn=0)
for y, z, turn_ in ((13.1, 1.9, 180),):
    fish = game(1599, OX1 - 0.11, y, z, turn=180)
game(1210, 1.45, SY + 0.2, 1.94, turn=0)
game(1210, 4.15, SY + 0.2, 1.24 + 0.8, turn=0) if False else None

# The walls of the room are tiled already. 2 cm into the wall, where the set expects its tiles.
sets.bathroom(p, Q((RX0 + X1) / 2, RY1 + 0.02, 0), ANG - 90, width=2.6, mirror='cabinet', tiles=None, seed=3)

# the doors inside: the office and the restroom
p.door('steel', Q(STAFF[0] - 0.03, BACK + 0.07, 0), ANG)
p.door('panel', Q(WC[0] - 0.03, BACK + 0.07, 0), ANG)

# ------------------------------------------------------------------------------------------------------------- openings


def opening(x0, x1, z0, z1, y0=0.0, y1=0.1):
    p.opening((x0, y0, z0), (x1, y1, z1), axis=1, degrees=ANG, around=tuple(Q(0, 0, 0)))


for c in DOORS_X:
    opening(c - HALF, c + HALF, 0.0, DOOR_TOP)
# the corner of the front is on the line of the old wall, a few millimetres inside or outside of it
opening(X1 + 0.1, X1 + 0.25, 0.0, TOP_Z)
for i, (a, b) in enumerate(zip(edges, edges[1:])):
    opening(a, b, DOOR_TOP if i % 2 else 0.43, H)

# ------------------------------------------------------------------------------------------------------------- people


def heading(dx, dy):
    """The heading in the game of someone who looks in this direction of the room."""
    w = np.array((dx, dy, 0.0)) @ R
    return math.degrees(math.atan2(-w[0], w[1])) % 360


def spot_at(x, y, z=0.0):
    return tuple(Q(x, y, z))


FL = float(Q(0, 0, 0)[2])
h = life.Home(p)
for name, x, y in (('street', 8.88, -1.3), ('door', 8.88, 1.0), ('mid', 8.88, 2.3), ('aisle', 8.88, 5.8), ('front', 8.88, 8.4),
                   ('left', 5.0, 2.3), ('belt', 4.95, 5.2), ('wall', 4.95, 9.4), ('hatch', 2.6, 10.7), ('staff', 5.55, 10.9),
                   ('office', 5.55, 12.6), ('inside', 3.0, 12.55), ('gap', 6.6, 8.6), ('behind', 6.6, 10.3), ('clerk', 9.6, 10.2),
                   ('right', 12.9, 2.3), ('rright', 12.9, 8.3), ('phone', 15.6, 8.55), ('kiosk', 13.9, 4.1),
                   ('row1', 8.88, 3.95), ('row2', 8.88, 7.25)):
    h.point(name, *spot_at(x, y)[:2], FL)
h.link('street', 'door', 'mid', 'row1', 'aisle', 'row2', 'front')
h.link('mid', 'left', 'belt', 'wall', 'hatch')
h.link('wall', 'staff', 'office', 'inside')
h.link('front', 'gap', 'behind', 'clerk')
h.link('wall', 'gap')
h.link('mid', 'right', 'kiosk', 'rright', 'phone')
for name, x, y in (('left1', -2.4, -1.5), ('away1', -12.0, -3.4), ('right1', 20.0, -2.0), ('away2', 27.0, -3.2)):
    pass
h.point('east', *spot_at(20.0, -1.9)[:2], FL)
h.link('street', 'east')
h.away(*spot_at(28.0, -3.0)[:2], FL)
h.away_during('FARLIE4', 'TAXIODD')
SEAT_UP = 0.45 - 0.37


def spot(name, point, x, y, look, action, up=0.0):
    w = np.array((*look, 0.0)) @ R
    h.spot(name, point, spot_at(x, y)[:2], (w[0], w[1]), action, FL, up=up)


seat_x = lambda block, k: BLOCKS[block] + k * SEAT_W + 0.29
spot('desk', 'clerk', 9.6, 10.05, (0, -1), 'stand')
spot('files', 'behind', 7.0, 10.9, (0, 1), 'look')
spot('lunch', 'row2', seat_x(1, 0), ROWS[2], (0, 1), 'sit', SEAT_UP)
spot('hatch_man', 'inside', 2.6, 12.45, (0, -1), 'stand')
spot('shelves', 'inside', 3.0, 14.25, (0, 1), 'look')
spot('stool', 'inside', 4.14, 13.19, (-1, -0.3), 'sit', 0.25)
spot('phone', 'phone', 15.95, 8.55, (1, 0), 'talk')
spot('buy', 'kiosk', 14.0, 4.1, (1, 0), 'talk')
spot('claim', 'belt', 4.8, 6.4, (-1, 0), 'look')
spot('wait', 'row1', seat_x(0, 3), ROWS[0], (0, 1), 'sit', SEAT_UP)
spot('report', 'hatch', 2.6, 10.95, (0, 1), 'talk')
spot('ticket', 'front', 9.3, 8.55, (0, 1), 'talk')
h.person(141, 'woman', {6: 'desk', 11: 'files', 12: 'desk', 13: 'lunch', 14: 'desk', 19: 'out'})
h.person(57, 'man', {8: 'hatch_man', 11: 'shelves', 12: 'hatch_man', 14: 'stool', 15: 'hatch_man', 17: 'shelves', 18: 'out'})
h.person(17, 'man', {7: 'phone', 8: 'ticket', 9: 'wait', 10: 'out', 12: 'buy', 13: 'claim', 14: 'out', 16: 'claim', 17: 'report', 18: 'out'})
h.person(56, 'woman', {9: 'claim', 10: 'report', 11: 'out', 14: 'ticket', 15: 'buy', 16: 'phone', 17: 'out', 19: 'claim', 20: 'wait', 21: 'out'})
p.explain('window: ws_airportwin3 is still painted glass', 'it is the last 0.9 m of the painted band, at both ends of the wall that we '
          'replaced, beyond our side walls. Nothing is behind it, as before')
# All these are on the glazed front (y = 0): two faces back to back, so that it has the light of the facade outside and of the room inside.
# Through the glass of one of them the check sees the back of the other, which the game does not draw.
p.explain('is only there from its other side', 'the glazed front has one face to the street and one to the room, and one sees the other '
          'through its glass')
p.explain('the place still has a [Crowd.]', 'the [Crowd] holds other people: three who wait and the seller of the kiosk')

# Those who wait, and the seller of the kiosk. (model, x, y, look, animation)
PEOPLE = [(168, 15.7, 4.2, (-1, 0), 'INT_SHOP, shop_cashier'),
          (61, seat_x(1, 2), ROWS[1], (0, 1), 'INT_OFFICE, OFF_Sit_Bored_Loop'),
          (15, seat_x(0, 1), ROWS[2], (0, 1), 'INT_OFFICE, OFF_Sit_Read'),
          (228, 12.75, 7.3, (-0.25, 1), 'COP_AMBIENT, Coplook_think')]
p.ini = '''[Indoor.AirportSF]
Box=%.1f,%.1f,%.1f, %.1f,%.1f,%.1f
NameText=Easter Bay Airport
Sky=4
Windows=1
Street=1
''' % (*(p.box()[0] - (0, 0, 0.5)), *(p.box()[1] + (0, 0, 0.5)))
p.ini += '\n[Crowd.AirportSF]\nCenter=%.2f,%.2f,%.2f\nRadius=45\n' % tuple(W(8.5, 5, 1)) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *W(x, y, 1.0), heading(*look), i + 1, anim)
    for i, (model, x, y, look, anim) in enumerate(PEOPLE))
p.zone_numbers = 'Rotation=0.000'

# ------------------------------------------------------------------------------------------------------------- what must work
p.remove_door('E_AIRP2', -1409.2, -298.1)
p.street = W(8.88, -1.3, 0.3)
p.goals = {name: W(x, y, 0.3) for name, x, y in (
    ('inside the first door', 2.96, 1.3), ('inside the second door', 8.88, 1.3), ('inside the third door', 14.8, 1.3),
    ('before the desk', 8.9, 8.45), ('behind the desk', 9.6, 10.3), ('at the hatch', 2.6, 10.8), ('behind the hatch', 2.6, 12.6),
    ('at the shelves of the office', 2.8, 14.2), ('in the restroom', 15.0, 12.4), ('at the kiosk', 14.0, 4.1), ('behind the kiosk', 15.7, 4.4),
    ('the telephones', 15.7, 8.55), ('at the belt', 4.95, 6.4), ('behind the belt', 1.0, 6.4), ('between the seats', 8.88, 5.8),
    ('the back right corner', 15.0, 10.6))}
EYES = [W(x, y, 1.65) for x, y in ((2.96, 1.2), (8.88, 1.2), (14.8, 1.2), (1.0, 5.0), (5.0, 4.2), (8.88, 5.8), (12.8, 3.0), (15.6, 6.6),
                                   (15.4, 10.8), (12.0, 8.4), (8.9, 8.4), (10.0, 10.4), (4.9, 9.8), (2.6, 10.8), (2.6, 12.6),
                                   (5.5, 13.6), (15.0, 12.4))]

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)


def view(eye, target, size=(1600, 1000), fov=80, **kw):
    return scene.picture(p.things(), W(*eye), W(*target), size, fov, **kw)


def overhead(x=8.55, y=7.3, up=15.0, size=(1600, 1000), fov=65, cut_at=2.0, **kw):
    a = math.radians(ANG)
    return scene.picture(p.things(), W(x, y - 0.01, up), W(x, y, 0), size, fov, cut=FZ + cut_at, up=(V[0], V[1], 0), **kw)


VIEWS = {
    'hall': lambda: view((10.3, 0.5, 2.5), (6.8, 8.5, 1.0), fov=88),
    'desk': lambda: view((8.6, 5.9, 2.0), (9.6, 11.6, 1.5)),
    'belt': lambda: view((6.9, 2.4, 2.3), (2.0, 7.6, 0.6)),
    'kiosk': lambda: view((10.9, 1.6, 2.1), (16.2, 6.0, 0.9)),
    'phones': lambda: view((12.0, 6.6, 1.8), (16.6, 8.8, 1.1)),
    'hatch': lambda: view((3.6, 9.0, 1.75), (2.2, 13.0, 1.25), fov=70),
    'office': lambda: view((3.6, 12.0, 2.3), (2.6, 14.8, 0.8), fov=95),
    'office2': lambda: view((2.3, 12.2, 1.9), (6.7, 13.9, 1.1), fov=85),
    'seats_back': lambda: view((8.9, 9.8, 2.4), (8.0, 3.0, 0.6), fov=90),
    'wc': lambda: view((15.0, 11.95, 2.0), (15.1, 14.3, 0.7), fov=90),
    'street': lambda: view((15.0, -8.0, 2.4), (8.0, 1.0, 1.3), fov=75),
    'door': lambda: view((5.0, -3.2, 1.7), (2.6, 2.0, 1.2), fov=75),
    'top': lambda: overhead(),
}


def save(image, name):
    os.makedirs(os.path.join(OUT, 'tmp'), exist_ok=True)
    path = os.path.join(OUT, name + '.png')
    image.save(path + '.tmp.png')
    os.replace(path + '.tmp.png', path)


def sharp():
    """The previews of the kit unpack textures at 128 pixels, too few to read our signs. In the game they are 1024."""
    txd.image.__class__.__call__.__defaults__ = (512,)
    txd.image.cache_clear()


def progress():
    sharp()
    sheet = Image.new('RGB', (1600, 900))
    sheet.paste(VIEWS['hall']().resize((1000, 625), Image.LANCZOS), (0, 0))
    for i, name in enumerate(('desk', 'belt', 'office2')):
        sheet.paste(VIEWS[name]().resize((600, 375), Image.LANCZOS).crop((0, 83, 600, 292)), (1000, i * 209))
    for i, name in enumerate(('kiosk', 'hatch', 'street')):
        sheet.paste(VIEWS[name]().resize((440, 275), Image.LANCZOS), (i * 440, 625))
    sheet.paste(overhead(size=(320, 275)), (1320, 625))
    save(sheet, 'progress')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        for name in sys.argv[1:]:
            if name == 'progress':
                progress()
            else:
                sharp()
                save(VIEWS[name](), 'tmp/' + name)
        sys.exit()
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
    progress()
