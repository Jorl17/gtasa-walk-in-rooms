"""The flight kitchen at the cargo apron of Los Santos airport: the south-east corner of the hangar by the gate. It cooks the meals
for the planes. A belt carries trays from empty to complete, two pots as big as bathtubs hold "chicken" and "fish" from one recipe,
rolling trolleys wait with their flight numbers, a cold room has a heavy door, and two windows look over the apron to the runway.

One tray for seat 14C is made every Thursday. Its note says why.

The hangar is on the map 10 times. Only this one changes (`Swap`). The rest of it stays closed behind our walls.

Positions of the room are (u, v, z): u east from the west wall, v north from the south wall with the windows, z over our floor. The
hangar is turned by 180 degrees, so its model has local x = X0 - u and y = Y0 - v."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import flat
import life
import music
import scene
import sets
from place import Place

p = Place('SkyKitchenLS', 'arhang_las', (1921.6, -2206.4), 100800)
building = p.building

G = -6.62                        # the apron
F = -6.52                        # our floor
H = F + 3.30                     # ceiling
X0, Y0 = -9.80, 24.50            # the south-west corner of the room. The next panel of the hangar door is at y 24.56.
W, D = 12.0, 10.2                # the room, to the east and to the north
EAST_OUT = -22.06                # outer face of the hangar towards the gate
SOUTH_OUT = 24.86                # outer face of its corrugated door
DOOR = (6.48, 8.32)              # v of the double door in the east wall
WINDOWS = ((2.5, 4.9), (6.3, 8.7))      # u
SILL, HEIGHT = 1.00, 1.30
COLD_U, COLD_V = 3.00, 7.00      # the cold room is west of COLD_U and north of COLD_V
COLD_DOOR = (7.45, 8.34)         # v


def L(u, v, z=0.0):
    """A point of the room in the frame of the hangar."""
    return (X0 - u, Y0 - v, F + z)


def world(u, v, z=0.0):
    return p.world(L(u, v, z))[0]


# ---------------------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(image, seed, amount=4, stains=1):
    rng = np.random.default_rng(seed)
    w, h = image.size
    a = np.asarray(image.convert('RGB'), float) + rng.normal(0, amount, (h, w, 1))
    for _ in range(stains):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(w / 30, w / 8)
        yy, xx = np.mgrid[0:h, 0:w]
        a *= 1 - 0.07 * np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def surfaces():
    rng = np.random.default_rng(14)
    for name, ground, joint, cells, spread, seed in (('sk_tile', (226, 230, 226), (168, 172, 170), 5, 0.035, 1),
                                                     ('sk_floor', (146, 150, 146), (112, 114, 110), 4, 0.09, 2),
                                                     ('sk_ceil', (214, 212, 204), (160, 158, 150), 2, 0.02, 3)):
        a = np.full((128, 128, 3), joint, float)
        step = 128 // cells
        for i in range(cells):
            for j in range(cells):
                a[i * step + 1:(i + 1) * step - 1, j * step + 1:(j + 1) * step - 1] = np.array(ground) * rng.uniform(1 - spread, 1 + spread)
        p.texture(name, worn(Image.fromarray(a.clip(0, 255).astype(np.uint8)), seed, 4, 2), plain=True)
    p.texture('sk_paint', worn(Image.new('RGB', (64, 64), (236, 236, 232)), 5, 3, 1), plain=True)
    brushed = 196 + np.random.default_rng(6).normal(0, 9, (64, 1, 1)) + np.random.default_rng(7).normal(0, 3, (64, 64, 1))
    p.texture('sk_steel', Image.fromarray(np.broadcast_to(brushed, (64, 64, 3)).clip(0, 255).astype(np.uint8)), plain=True)
    # What is in the pots and the dishes: a sauce with pieces in it.
    stew = Image.new('RGB', (128, 128), (214, 172, 92))
    d = ImageDraw.Draw(stew)
    for _ in range(110):
        x, y, r = rng.uniform(0, 128), rng.uniform(0, 128), rng.uniform(3, 8)
        d.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=[(236, 208, 142), (190, 134, 66), (224, 190, 120), (120, 140, 60)][int(rng.integers(4))])
    p.texture('sk_stew', worn(stew, 8, 5, 0), plain=True)


surfaces()
sets.glass(p)

INK, RED, BLUE, CREAM, WHITE = (34, 34, 36), (164, 40, 32), (30, 54, 118), (240, 232, 206), (242, 242, 238)
NAVY, CHALK = (28, 44, 82), (232, 236, 228)
ATLASES, CELLS, _shelf = [], {}, [0, 0, 0]


def cell(name, image):
    """Put a paper or a sign on the texture that they share."""
    w, h = image.size
    x, y, row = _shelf
    if x + w > 1024:
        x, y, row = 0, y + row + 4, 0
    if not ATLASES or y + h > 1024:
        ATLASES.append(Image.new('RGB', (1024, 1024), CREAM))
        x, y, row = 0, 0, 0
    ATLASES[-1].paste(image, (x, y))
    CELLS[name] = ('sk_papers%d' % len(ATLASES), (x + 1) / 1024, (y + 1) / 1024, (x + w - 1) / 1024, (y + h - 1) / 1024)
    _shelf[:] = [x + w + 4, y, max(row, h)]


def paper(name, size, ground, lines, border=None, stains=1):
    """lines: (text, y as a share of the height, letter size, colour, font[, x share of a left edge])."""
    w, h = size
    image = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=max(2, w // 100))
    for text, y, letters, colour, face, *left in lines:
        f = font(letters, face)
        room = w * (0.93 - left[0]) if left else w * 0.9
        while d.textlength(text, font=f) > room and f.size > 6:
            f = font(f.size - 1, face)
        d.text((left[0] * w if left else w / 2, y * h), text, font=f, fill=colour, anchor='lm' if left else 'mm')
    cell(name, worn(image, len(name), 4, stains))


paper('outside', (1024, 192), NAVY, [('PELICAN SWIFT', .34, 90, WHITE, 'impact'), ('FLIGHT KITCHEN  -  STAFF AND DELIVERIES', .76, 40, (250, 190, 60), 'arialbd')], WHITE)


def board():
    """The flights of the day, on a board with a green ground and chalk letters."""
    image = Image.new('RGB', (768, 448), (32, 60, 50))
    d = ImageDraw.Draw(image)
    d.text((384, 38), "TODAY'S FLIGHTS", font=font(50, 'segoeprb'), fill=(250, 226, 120), anchor='mm')
    columns = (30, 175, 450, 600)
    rows = [('FLIGHT', 'TO', 'MEALS', 'VEGET.'), ('PS 104', 'San Fierro', '86', '7'), ('PS 221', 'Las Venturas', '112', '9'),
            ('MS 18', 'Liberty City', '140', '22'), ('GC 7', 'Vice City', '98', '4'), ('PS 310', 'San Fierro', '64', '11')]
    for i, row in enumerate(rows):
        for x, text in zip(columns, row):
            d.text((x, 100 + i * 46), text, font=font(30, 'segoepr'), fill=CHALK if i else (170, 220, 200), anchor='lm')
    d.line((30, 372, 738, 372), fill=CHALK, width=3)
    for x, text in zip(columns, ('TOTAL', '', '500', '53')):
        d.text((x, 408), text, font=font(34, 'segoeprb'), fill=(250, 226, 120), anchor='lm')
    cell('board', worn(image, 31, 4, 2))


board()
paper('recipe', (448, 576), CREAM, [
    ('MAIN DISH', .07, 58, NAVY, 'impact'), ('for 400 covers', .14, 28, INK, 'times'),
    ('onions ........ 12 kg', .25, 30, INK, 'courbd', .08), ('rice .......... 40 kg', .32, 30, INK, 'courbd', .08),
    ('stock ......... 60 l', .39, 30, INK, 'courbd', .08), ('cream ......... 15 l', .46, 30, INK, 'courbd', .08),
    ('salt .......... little', .53, 30, INK, 'courbd', .08), ('meat or fish .. 30 kg', .60, 30, INK, 'courbd', .08),
    ('Onions first. Then the rest.', .72, 28, INK, 'times'), ('Stir for 40 minutes.', .79, 28, INK, 'times'),
    ('THIS IS THE ONLY RECIPE.', .91, 34, RED, 'impact')], NAVY)
paper('joke', (384, 224), (250, 240, 150), [('If the captain asks', .20, 34, BLUE, 'segoepr'), ('which is which:', .42, 34, BLUE, 'segoepr'),
                                            ('READ THE POT.', .72, 46, RED, 'segoeprb')])
paper('chicken', (384, 128), WHITE, [('CHICKEN', .52, 76, RED, 'impact')], RED)
paper('fish', (384, 128), WHITE, [('FISH', .52, 76, BLUE, 'impact')], BLUE)
paper('c14', (256, 128), (250, 244, 190), [('14 C', .36, 56, INK, 'segoeprb'), ('THURSDAY', .76, 36, RED, 'segoeprb')])
paper('why', (640, 544), CREAM, [(t, .08 + .089 * i, 32, BLUE if i else RED, 'segoeprb' if not i else 'segoepr', .06) for i, t in enumerate((
    'PS 104, SEAT 14C, THURSDAYS', 'Nobody has ordered it since 1987.', 'It was Mrs. Abernathy. She flew up',
    'every week to see her husband in the', 'hospital, and this was the one hot', 'meal she sat down to.',
    'He came home. She still sends us', 'a card at New Year.', 'So make the tray. The crew give it',
    'to whoever has the seat.   - Rosa'))], stains=2)
paper('card', (320, 224), WHITE, [('Happy New Year', .22, 36, RED, 'segoeprb'), ('to my kitchen.', .42, 30, INK, 'segoepr'),
                                  ('Harold says the', .64, 26, INK, 'segoepr'), ('carrots were good.', .80, 26, INK, 'segoepr')], (200, 60, 50))
paper('taste', (512, 224), WHITE, [('CREW TASTING', .2, 52, NAVY, 'impact'), ('Captain and First Officer', .50, 32, INK, 'timesbd'),
                                   ('never eat the same dish.', .70, 32, INK, 'timesbd')], NAVY)
paper('capt', (256, 80), WHITE, [('CAPTAIN', .52, 44, INK, 'timesbd')], INK)
paper('fo', (256, 80), WHITE, [('FIRST OFFICER', .52, 30, INK, 'timesbd')], INK)
paper('hands', (384, 160), WHITE, [('WASH YOUR HANDS', .34, 40, BLUE, 'impact'), ('before you touch a tray', .70, 30, INK, 'arialbd')], BLUE)
paper('cold', (384, 160), WHITE, [('COLD ROOM', .34, 54, BLUE, 'impact'), ('SHUT THE DOOR  -  KEEP AT 4 C', .72, 24, INK, 'arialbd')], BLUE)
paper('temp', (320, 384), WHITE, [('COLD ROOM LOG', .09, 32, INK, 'courbd')] + [
    ('%s   %s   %s' % row, .21 + .095 * i, 28, BLUE, 'segoepr', .08) for i, row in enumerate(
        (('Mon', '4 C', 'RM'), ('Tue', '4 C', 'RM'), ('Wed', '5 C', 'DK'), ('Thu', '4 C', 'RM'), ('Fri', '3 C', 'DK'), ('Sat', '4 C', 'PS'), ('Sun', '', '')))])
for name, words, colour in (('salt', 'SALT', INK), ('bread', 'ROLLS', INK), ('dairy', 'DAIRY', BLUE), ('dessert', 'DESSERTS', RED), ('veg', 'VEGETARIAN', (30, 110, 50))):
    paper(name, (256, 96), CREAM, [(words, .52, 52, colour, 'impact')], colour)
FLIGHTS = ('PS 104', 'PS 221', 'MS 18', 'GC 7', 'PS 310')
for i, flight in enumerate(FLIGHTS):
    paper('flight%d' % i, (224, 128), WHITE, [(flight, .42, 58, INK, 'impact'), ('galley trolley', .80, 22, INK, 'arialbd')], INK, stains=0)
for name, words, colour in (('tomato', 'TOMATO', (180, 40, 30)), ('beans', 'BEANS', (30, 110, 50)), ('pears', 'PEARS', (170, 120, 20))):
    paper('tin_' + name, (120, 264), WHITE, [(words, .28, 40, colour, 'impact'), ('PELICAN', .62, 26, INK, 'arialbd'),
                                             ('2.5 kg', .80, 24, INK, 'arial')], colour, stains=0)
for name, words, colour in (('butter', 'BUTTER', BLUE), ('cream', 'CREAM', BLUE), ('milk', 'MILK', BLUE), ('rice', 'RICE', INK),
                            ('onions', 'ONIONS', INK), ('napkins', 'NAPKINS', INK), ('lids', 'FOIL LIDS', INK),
                            ('peas', 'PEAS', (30, 110, 50)), ('tofu', 'TOFU', (30, 110, 50)), ('custard', 'CUSTARD', RED)):
    paper('box_' + name, (192, 96), WHITE, [(words, .42, 44, colour, 'impact'), ('use first  -  4 C', .80, 20, INK, 'arial')], colour, stains=0)
for n, atlas in enumerate(ATLASES):
    p.texture('sk_papers%d' % (n + 1), atlas)

# ---------------------------------------------------------------------------------------------------------------- the shell
m = flat.Model(p)
x_west, x_east = X0, X0 - W
y_south, y_north = Y0, Y0 - D
door_hole = (Y0 - DOOR[1], Y0 - DOOR[0], F - 0.005, F + 2.07)
window_holes = [(X0 - b, X0 - a, F + SILL, F + SILL + HEIGHT) for a, b in WINDOWS]


def wall(axis, at, span, facing, holes=(), top=H, texture='sk_tile'):
    m.wall(axis, at, span, top, facing, texture, holes, uv=1.0, base=F)


wall(1, y_south, (x_east, x_west), -1, window_holes)
wall(1, y_north, (x_east, X0 - COLD_U), 1)
wall(1, y_north, (X0 - COLD_U, x_west), 1, texture='sk_paint')
wall(0, x_west, (Y0 - COLD_V, y_south), -1)
wall(0, x_west, (y_north, Y0 - COLD_V), -1, texture='sk_paint')
wall(0, x_east, (y_north, y_south), 1, [door_hole])
m.reveal(0, door_hole, EAST_OUT, x_east, 'sk_paint', floor='sk_steel')
m.rect(2, F, (x_east, y_north), (x_west, y_south), 1, 'sk_floor', 0.8, (168, 120), solid=True)
m.rect(2, H, (x_east, y_north), (x_west, y_south), -1, 'sk_ceil', 0.8, (176, 130), solid=True)
# the cold room: white panels, 12 cm thick
cx, cy = X0 - COLD_U, Y0 - COLD_V
T = 0.12
cold_hole = (Y0 - COLD_DOOR[1], Y0 - COLD_DOOR[0], F - 0.005, F + 2.07)
wall(0, cx, (y_north, cy), -1, [cold_hole], texture='sk_paint')
wall(0, cx + T, (y_north, cy - T), 1, [cold_hole], texture='sk_paint')
wall(1, cy, (cx, x_west), 1, texture='sk_paint')
wall(1, cy - T, (cx + T, x_west), -1, texture='sk_paint')
m.reveal(0, cold_hole, cx, cx + T, 'sk_steel', floor='sk_steel')
m.make('ar_skykit_room')

# ---------------------------------------------------------------------------------------------------------------- our things
s = sets.Set(p, 'kitchen', (X0, Y0, F), 90, 14)      # turned like this, (u, v, z) of the set are those of the room
q = s.mesh
PAINT, STEEL, STEW = 'sk_paint', 'sk_steel', 'sk_stew'
DARK, BLACK, CHROME, RUBBER, TRAY = (70, 72, 76), (34, 34, 38), (224, 228, 232), (56, 60, 62), (112, 132, 152)


def box(u0, v0, z0, u1, v1, z1, colour=(255, 255, 255), texture=PAINT, skip='', solid=False, tile=1.0):
    q.box((u0, v0, z0), (u1, v1, z1), texture, colour, tile, False, skip + ('z' if z1 < 1.0 and 'z' not in skip else ''))
    if solid:
        q.solid((u0, v0, z0), (u1, v1, z1))
        s.occupies((u0, v0, z0), (u1, v1, z1))


def solid(u0, v0, z0, u1, v1, z1):
    q.solid((u0, v0, z0), (u1, v1, z1))
    s.occupies((u0, v0, z0), (u1, v1, z1))


def rod(a, b, radius, colour=CHROME, sides=6, caps=True, end=None, texture=STEEL, inside=False):
    q.rod(a, b, radius, texture, colour, sides, caps, end, inside)


def top(u, v, z, radius, colour, texture=PAINT, sides=8):
    """A round face seen from above."""
    q.face([(u + radius * math.cos(k), v + radius * math.sin(k), z) for k in np.arange(sides) * 2 * math.pi / sides], (0, 0, 1),
           texture, colour, 0.5)


def sheet(name, facing, u, v, z, width, height, tilt=0.0):
    """A paper or a sign with its middle at (u, v, z). facing: the direction that it looks, (du, dv)."""
    n = np.array((*facing, 0.0))
    n /= np.linalg.norm(n)
    right, up = np.cross((0, 0, 1), n), np.array((0.0, 0, 1))
    c, sn = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    right, up = right * c + up * sn, up * c - right * sn
    middle = np.array((u, v, z), float) + n * 0.008
    corners = [middle + right * i * width / 2 + up * j * height / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    texture, u0, v0, u1, v1 = CELLS[name]
    q.face(corners, n, texture, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)


def flat_top(u0, v0, u1, v1, z, colour):
    """A thin thing that lies on something: only its upper face."""
    q.face([(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)], (0, 0, 1), PAINT, colour, 0.5)


def roll(u, v, z, r=0.055):
    """A bread roll."""
    rod((u, v, z), (u, v, z + 0.6 * r), r, (206, 146, 76), 5, False, r * 0.95, PAINT)
    rod((u, v, z + 0.6 * r), (u, v, z + 1.25 * r), r * 0.95, (188, 120, 54), 5, False, r * 0.45, PAINT)
    top(u, v, z + 1.25 * r, r * 0.45, (226, 172, 98), sides=5)


def cup(u, v, z, filling=None, colour=(244, 244, 240), height=0.075):
    """A small cup, empty or with a dessert in it."""
    q.vessel((u, v, z), height, 0.027, 0.036, height - 0.012 if filling else 0.006, colour, filling or (206, 208, 210), PAINT, sides=5)


def can(u, v, z, radius, bands, label=None, towards=()):
    """A round tin or tub of eight sides, with a flat side to each of the four directions. bands: (height, colour) from the
    bottom up. label: a printed paper on the highest band but one, on the sides `towards` (du, dv). Returns the top."""
    ring = [(math.cos(k), math.sin(k)) for k in (np.arange(9) - 0.5) * math.pi / 4]
    for n, (high, colour) in enumerate(bands):
        for i in range(8):
            (x0, y0), (x1, y1) = ring[i], ring[i + 1]
            out = np.array((x0 + x1, y0 + y1, 0.0)) / np.linalg.norm((x0 + x1, y0 + y1))
            corners = [(u + radius * x0, v + radius * y0, z), (u + radius * x1, v + radius * y1, z),
                       (u + radius * x1, v + radius * y1, z + high), (u + radius * x0, v + radius * y0, z + high)]
            if label and n == len(bands) - 2 and any(out @ (du, dv, 0) > 0.99 for du, dv in towards):
                texture, u0, v0, u1, v1 = CELLS[label]
                left = corners[0] if np.cross((0, 0, 1), out) @ np.subtract(corners[1], corners[0]) > 0 else corners[1]
                uv = [(u0 if (c[0], c[1]) == (left[0], left[1]) else u1, v1 if c[2] == z else v0) for c in corners]
                q.face(corners, out, texture, uv=uv, light=1.0)
            else:
                q.face(corners, out, PAINT, colour, 0.5)
        z += high
    q.face([(u + radius * x, v + radius * y, z) for x, y in ring[:-1]], (0, 0, 1), PAINT, bands[-1][1], 0.5)
    return z


def carton(u0, v0, z, u1, v1, high, colour, label, facing):
    """A box of the store with its label to `facing` (du, dv). A brown one is cardboard, closed with tape. The others are tubs
    with a lid."""
    du, dv = facing
    cardboard = colour == (214, 170, 110)
    if cardboard:
        box(u0, v0, z, u1, v1, z + high, colour, skip='z')
        tape = (188, 138, 76)
        if du:
            v = (v0 + v1) / 2
            flat_top(u0, v - 0.025, u1, v + 0.025, z + high + 0.001, tape)
        else:
            u = (u0 + u1) / 2
            flat_top(u - 0.025, v0, u + 0.025, v1, z + high + 0.001, tape)
    else:
        box(u0, v0, z, u1, v1, z + high - 0.04, colour, skip='zZ')
        box(u0, v0, z + high - 0.04, u1, v1, z + high, tuple(int(c * 0.78) for c in colour), skip='')
    edge = np.array(((u0 + u1) / 2 + du * ((u1 - u0) / 2 - 0.007), (v0 + v1) / 2 + dv * ((v1 - v0) / 2 - 0.007)))
    sheet(label, facing, edge[0], edge[1], z + (high - 0.04) / 2, min(0.2, (u1 - u0 if dv else v1 - v0) - 0.06), 0.09)


def apron(v):
    """A white apron on the hook at `v` on the east wall: the loop for the neck, the bib, the wide skirt and its pocket."""
    def cloth(u, corners, colour):
        q.face([(W - u, v + dv, z) for dv, z in corners], (-1, 0, 0), PAINT, colour, 0.5)

    white, shade, seam = (240, 240, 236), (222, 222, 218), (170, 176, 186)
    rod((W - 0.03, v, 1.73), (W - 0.075, v, 1.73), 0.008, DARK, 4)
    for side in (-1, 1):
        cloth(0.066, [(side * 0.004, 1.745), (side * 0.018, 1.73), (side * 0.085, 1.47), (side * 0.065, 1.47)], seam)
    cloth(0.062, [(-0.085, 1.47), (0.085, 1.47), (0.10, 1.22), (-0.10, 1.22)], white)
    for side in (-1, 1):     # the skirt, with a fold down its middle
        q.face([(W - 0.085, v, 1.22), (W - 0.06, v + side * 0.135, 1.22), (W - 0.055, v + side * 0.14, 0.72), (W - 0.09, v, 0.70)],
               (-1, side * 0.2, 0), PAINT, white if side < 0 else shade, 0.5)
        cloth(0.05, [(side * 0.13, 1.225), (side * 0.14, 1.20), (side * 0.115, 0.93), (side * 0.10, 0.94)], seam)     # its strings
    cloth(0.095, [(-0.06, 1.07), (0.06, 1.07), (0.06, 0.93), (-0.06, 0.93)], (200, 204, 210))


def salt_bag(u, v, z, turned=False):
    a, b = (0.022, 0.034) if not turned else (0.034, 0.022)
    flat_top(u - a, v - b, u + a, v + b, z + 0.006, (250, 250, 250))
    flat_top(u - a * 0.45, v - b * 0.45, u + a * 0.45, v + b * 0.45, z + 0.0072, (52, 90, 170))


def tray(u, v, z, stage, dish=(224, 176, 96)):
    """A tray of a meal, 40 x 30 cm. stage 0 is empty, 7 is complete with its clear lid."""
    box(u - 0.20, v - 0.15, z, u + 0.20, v + 0.15, z + 0.022, (84, 102, 124), skip='z')
    flat_top(u - 0.185, v - 0.135, u + 0.185, v + 0.135, z + 0.0225, TRAY)
    z += 0.023
    if stage >= 1:      # napkin and cutlery
        box(u + 0.10, v - 0.12, z, u + 0.17, v + 0.11, z + 0.006, (246, 244, 236), skip='z')
        for du in (0.118, 0.146):
            flat_top(u + du, v - 0.09, u + du + 0.012, v + 0.08, z + 0.007, (150, 156, 164))
    if stage >= 2:
        salt_bag(u + 0.055, v + 0.09, z)
    if stage >= 3:
        roll(u - 0.13, v + 0.08, z, 0.045)
    if stage >= 4:
        cup(u + 0.03, v - 0.085, z, (240, 204, 96), height=0.055)
    if stage >= 5:      # the main dish in its foil bowl
        box(u - 0.17, v - 0.12, z, u - 0.02, v + 0.02, z + 0.03, (190, 194, 200), STEEL, skip='zZ')
        q.face([(u - 0.17, v - 0.12, z + 0.026), (u - 0.02, v - 0.12, z + 0.026), (u - 0.02, v + 0.02, z + 0.026), (u - 0.17, v + 0.02, z + 0.026)],
               (0, 0, 1), STEW, (255, 255, 255), 0.3)
        flat_top(u - 0.155, v - 0.09, u - 0.09, v - 0.02, z + 0.028, (246, 242, 224))     # rice
        flat_top(u - 0.075, v - 0.07, u - 0.04, v - 0.02, z + 0.028, dish)
    if stage >= 6:      # salad
        box(u - 0.065, v + 0.05, z, u + 0.035, v + 0.12, z + 0.022, (236, 236, 232), skip='z')
        flat_top(u - 0.055, v + 0.058, u + 0.025, v + 0.112, z + 0.023, (96, 148, 58))
        flat_top(u - 0.02, v + 0.07, u + 0.005, v + 0.095, z + 0.024, (196, 56, 40))
    if stage >= 7:      # the foil lid on the dish, with its label
        box(u - 0.175, v - 0.125, z + 0.042, u - 0.015, v + 0.025, z + 0.046, (214, 218, 224), STEEL, skip='')
        flat_top(u - 0.13, v - 0.085, u - 0.06, v - 0.035, z + 0.0475, (250, 250, 246))


# ---- the belt: empty trays come in at the west end and leave complete at the east end
BU0, BU1, BV0, BV1, BZ = 3.35, 9.45, 3.45, 4.00, 0.86
box(BU0, BV0, BZ - 0.02, BU1, BV1, BZ, RUBBER)
for v in (BV0 - 0.03, BV1):
    box(BU0, v, BZ - 0.12, BU1, v + 0.03, BZ + 0.012, (214, 218, 222), STEEL)
for u in (BU0 + 0.01, BU1 - 0.01):
    rod((u, BV0, BZ - 0.06), (u, BV1, BZ - 0.06), 0.055, DARK, 8)
for u in np.linspace(BU0 + 0.12, BU1 - 0.12, 4):
    for v in (BV0, BV1 - 0.04):
        box(u - 0.025, v, 0.0, u + 0.025, v + 0.04, BZ - 0.02, (168, 172, 178), STEEL, 'zZ')
    box(u - 0.025, BV0 + 0.04, 0.22, u + 0.025, BV1 - 0.04, 0.26, (168, 172, 178), STEEL, 'yY')
box(BU0 + 0.1, BV0 - 0.075, 0.55, BU0 + 0.42, BV0 - 0.03, 0.78, (210, 190, 60))     # the motor box with its two buttons
for u, colour in ((BU0 + 0.19, (40, 140, 60)), (BU0 + 0.33, (180, 40, 34))):
    rod((u, BV0 - 0.075, 0.68), (u, BV0 - 0.095, 0.68), 0.025, colour, 8, texture=PAINT)
solid(BU0, BV0 - 0.075, 0.0, BU1, BV1 + 0.03, BZ + 0.02)
for i in range(11):
    tray(BU0 + 0.30 + i * 0.55, (BV0 + BV1) / 2 - 0.015, BZ, min(i, 7) if i < 9 else 7, (222, 170, 90) if i % 2 else (238, 222, 190))

# ---- the two pots, as big as bathtubs, on their gas stands, from the one recipe
PU, POTS = 0.92, (('chicken', 2.55, (255, 232, 200)), ('fish', 4.45, (255, 250, 228)))
for name, v, tint in POTS:
    for du in (-0.45, 0.45):
        for dv in (-0.45, 0.45):
            box(PU + du - 0.05, v + dv - 0.05, 0.0, PU + du + 0.05, v + dv + 0.05, 0.26, BLACK, skip='zZ')
    box(PU - 0.55, v - 0.55, 0.20, PU + 0.55, v + 0.55, 0.27, DARK)
    for k in range(10):     # the gas flames
        a = k * math.pi / 5
        rod((PU + 0.38 * math.cos(a), v + 0.38 * math.sin(a), 0.27), (PU + 0.38 * math.cos(a), v + 0.38 * math.sin(a), 0.30), 0.025, (80, 130, 255), 4, False, 0.006, PAINT)
    q.vessel((PU, v, 0.30), 0.70, 0.62, 0.72, 0.60, (214, 220, 226), tint, STEEL, STEW, sides=18)
    ring = sets._ring(np.array((0.0, 0, 1)), 18)     # the rolled rim: one closed ring on the corners of the pot
    profile = ((0.72, 0.975), (0.748, 0.975), (0.748, 1.022), (0.695, 1.022), (0.695, 0.975), (0.72, 0.975))
    for one, two in zip(ring, ring[1:]):
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            out = (one + two) / 2 * (z1 - z0) + np.array((0, 0, r0 - r1))       # away from the middle of the rim's cross section
            q.face([(PU + one[0] * r0, v + one[1] * r0, z0), (PU + two[0] * r0, v + two[1] * r0, z0),
                    (PU + two[0] * r1, v + two[1] * r1, z1), (PU + one[0] * r1, v + one[1] * r1, z1)], out, PAINT, CHROME, 0.5)
    for side in (-1, 1):    # handles
        for du in (-0.13, 0.13):
            rod((PU + du, v + side * 0.69, 0.86), (PU + du, v + side * 0.80, 0.86), 0.018, DARK, 5)
        rod((PU - 0.13, v + side * 0.80, 0.86), (PU + 0.13, v + side * 0.80, 0.86), 0.022, DARK, 6)
    box(PU + 0.66, v - 0.34, 0.54, PU + 0.695, v + 0.34, 0.80, (250, 250, 250))
    sheet(name, (1, 0), PU + 0.695, v, 0.67, 0.66, 0.22)
    rod((PU + 0.62, v, 0.30), (PU + 0.74, v, 0.34), 0.03, BRASS if False else (176, 140, 70), 6)     # the tap to empty it
    solid(PU - 0.75, v - 0.75, 0.0, PU + 0.75, v + 0.75, 1.03)
    # a paddle that stands in the pot
    a, b = (PU + 0.10, v - 0.15, 0.94), (PU + 0.50, v + 0.34, 1.62)
    rod(a, b, 0.022, (176, 130, 84), 6, True, None, PAINT)
    box(PU + 0.04, v - 0.25, 0.885, PU + 0.17, v - 0.13, 0.95, (156, 110, 70))
# the extractor hood over both pots, and its pipe into the ceiling
box(0.0, 1.70, 2.18, 1.75, 5.30, 2.42, (214, 218, 222), STEEL, 'x')
box(0.0, 2.10, 2.42, 1.30, 4.90, 2.60, (196, 200, 206), STEEL, 'xz')
rod((0.55, 3.50, 2.60), (0.55, 3.50, 3.30), 0.24, (196, 200, 206), 10, False)
for k in range(6):
    box(1.75, 1.95 + 0.55 * k, 2.23, 1.758, 2.35 + 0.55 * k, 2.36, DARK, skip='x')
# the one recipe on the wall between the pots, above the step stool, and the note beside it
sheet('recipe', (1, 0), 0.0, 3.50, 1.55, 0.62, 0.80)
sheet('joke', (1, 0), 0.0, 4.10, 1.55, 0.36, 0.21, 4)
box(1.50, 3.30, 0.0, 1.90, 3.70, 0.03, DARK)
box(1.52, 3.32, 0.03, 1.88, 3.68, 0.24, (206, 200, 70), solid=True)      # the step to look into the pots
box(1.5, 3.30, 0.24, 1.9, 3.70, 0.27, DARK, skip='z')

# ---- the ovens in the south-west corner
box(0.0, 0.10, 0.0, 0.80, 1.45, 1.78, (206, 210, 216), STEEL, 'xz', solid=True)
for z0 in (0.22, 0.98):
    box(0.80, 0.20, z0, 0.815, 1.10, z0 + 0.64, DARK, skip='x')
    for k in range(3):
        box(0.815, 0.28, z0 + 0.12 + 0.18 * k, 0.819, 1.02, z0 + 0.15 + 0.18 * k, (190, 150, 90), skip='x')
    rod((0.85, 0.24, z0 + 0.58), (0.85, 1.06, z0 + 0.58), 0.016)
    for v in (0.24, 1.06):
        rod((0.81, v, z0 + 0.58), (0.85, v, z0 + 0.58), 0.012, DARK, 4)
    for k in range(3):
        rod((0.80, 1.28, z0 + 0.52 - 0.17 * k), (0.835, 1.28, z0 + 0.52 - 0.17 * k), 0.04, BLACK, 8, texture=PAINT)

# ---- the work table between the windows and the belt: rolls, salt, foil, trays to come
TU0, TU1, TV0, TV1 = 3.4, 7.6, 1.45, 2.20
box(TU0, TV0, 0.86, TU1, TV1, 0.90, CHROME, STEEL)
box(TU0 + 0.04, TV0 + 0.04, 0.24, TU1 - 0.04, TV1 - 0.04, 0.27, (190, 194, 200), STEEL)
for u in (TU0 + 0.05, (TU0 + TU1) / 2 - 0.03, TU1 - 0.11):
    for v in (TV0 + 0.05, TV1 - 0.11):
        box(u, v, 0.0, u + 0.06, v + 0.06, 0.86, (170, 174, 180), STEEL, 'zZ')
solid(TU0, TV0, 0.0, TU1, TV1, 0.90)


def crate(u0, v0, u1, v1, z, high, colour):
    box(u0, v0, z, u1, v1, z + 0.02, colour, skip='z')
    for a, b, c, d in ((u0, v0, u1, v0 + 0.02), (u0, v1 - 0.02, u1, v1), (u0, v0 + 0.02, u0 + 0.02, v1 - 0.02), (u1 - 0.02, v0 + 0.02, u1, v1 - 0.02)):
        box(a, b, z + 0.02, c, d, z + high, colour, skip='z')


crate(3.55, 1.55, 4.35, 2.10, 0.90, 0.11, (172, 128, 80))      # a crate of rolls, heaped
for i in range(5):
    for j in range(3):
        roll(3.66 + 0.145 * i, 1.67 + 0.155 * j, 0.92 + 0.012 * ((i + j) % 3), 0.068)
for i in range(4):
    for j in range(2):
        roll(3.76 + 0.15 * i, 1.74 + 0.15 * j, 1.00, 0.058)
sheet('bread', (0, -1), 3.95, 1.55, 0.96, 0.24, 0.09)
crate(4.55, 1.62, 5.05, 2.05, 0.90, 0.07, (70, 110, 170))      # a tub of tiny salt bags
for i in range(8):
    for j in range(5):
        salt_bag(4.60 + 0.055 * i, 1.68 + 0.078 * j, 0.925 + 0.004 * ((i * 3 + j) % 4), (i + j) % 3 == 0)
sheet('salt', (0, -1), 4.80, 1.62, 0.935, 0.18, 0.068)
for k in range(9):      # a stack of empty trays
    box(5.25, 1.66, 0.90 + 0.022 * k, 5.65, 1.96, 0.916 + 0.022 * k, TRAY if k % 2 else (96, 114, 136), skip='z')
rod((5.95, 1.65, 0.96), (5.95, 2.10, 0.96), 0.055, (214, 218, 224), 10)       # a roll of foil
for i in range(4):      # cups that wait for the pudding
    for j in range(3):
        cup(6.30 + 0.10 * i, 1.68 + 0.11 * j, 0.90, (240, 204, 96) if i < 2 else None)
box(7.0, 1.60, 0.90, 7.45, 2.05, 0.915, (236, 230, 210), skip='z')              # a board with cut lemons
for u, v in ((7.12, 1.74), (7.22, 1.88), (7.33, 1.72)):
    rod((u, v, 0.915), (u, v, 0.945), 0.045, (244, 214, 60), 8, texture=PAINT)
box(7.08, 1.92, 0.915, 7.36, 1.945, 0.925, DARK, skip='z')
# sacks and tins below it
for u in (3.85, 4.45):
    rod((u, 1.82, 0.27), (u, 1.82, 0.62), 0.21, (220, 208, 176), 8, False, 0.19, PAINT)
    rod((u, 1.82, 0.62), (u, 1.82, 0.74), 0.19, (200, 188, 156), 8, True, 0.07, PAINT)
for i in range(6):
    for k in range(2):
        kind = (i // 2 + k) % 3
        colour, name = (((188, 60, 44), 'tin_tomato'), ((60, 120, 70), 'tin_beans'), ((214, 160, 50), 'tin_pears'))[kind]
        rim, lid = (150, 156, 164), (226, 230, 234)
        can(5.2 + 0.25 * i, 1.82, 0.27 + 0.215 * k, 0.10, ((0.018, rim), (0.022, colour), (0.14, (240, 236, 224)), (0.022, colour), (0.013, lid)))
        sheet(name, (0, -1), 5.2 + 0.25 * i, 1.82 - 0.0925, 0.27 + 0.215 * k + 0.11, 0.07, 0.136)
        sheet(name, (0, 1), 5.2 + 0.25 * i, 1.82 + 0.0925, 0.27 + 0.215 * k + 0.11, 0.07, 0.136)


# ---- the trolleys with the flight numbers
def trolley(u, v, flight=None, door=True, turned=0):
    """An airline trolley, 32 cm wide and 75 cm deep, its short sides towards south and north. The card is on the south side."""
    for du in (-0.13, 0.13):
        for dv in (-0.33, 0.33):
            box(u + du - 0.02, v + dv - 0.05, 0.0, u + du + 0.02, v + dv + 0.05, 0.10, BLACK, skip='zZ')
    box(u - 0.16, v - 0.375, 0.10, u + 0.16, v + 0.375, 1.02, (206, 210, 216), STEEL)
    box(u - 0.17, v - 0.385, 1.02, u + 0.17, v + 0.385, 1.06, DARK, skip='z')
    for side in (-1, 1):
        y = v + side * 0.376
        a, b = sorted((y, y + side * 0.008))
        box(u - 0.145, a, 0.13, u + 0.145, b, 0.99, (178, 184, 192), skip='y' if side > 0 else 'Y')
        a, b = sorted((y + side * 0.008, y + side * 0.024))
        box(u + 0.07, a, 0.82, u + 0.12, b, 0.90, (190, 52, 40), skip='y' if side > 0 else 'Y')      # the red latch
    for side in (-1, 1):    # a rail and a seam on each long side
        x = u + side * 0.162
        for z0, z1, colour in ((0.93, 0.955, DARK), (0.54, 0.552, (150, 156, 164))):
            q.face([(x, v - 0.32, z0), (x, v + 0.32, z0), (x, v + 0.32, z1), (x, v - 0.32, z1)], (side, 0, 0), PAINT, colour, 0.5)
    if flight is not None:
        sheet('flight%d' % flight, (0, -1), u - 0.01, v - 0.384, 0.68, 0.23, 0.13, turned)
    solid(u - 0.17, v - 0.385, 0.0, u + 0.17, v + 0.385, 1.06)


for i in range(12):     # the row along the north wall
    trolley(4.45 + 0.37 * i + (0.14 if i >= 4 else 0) + (0.14 if i >= 8 else 0), D - 0.41, (0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2)[i])
for i, flight in enumerate((3, 3, 4)):      # the next load, ready in front of the belt's end
    trolley(8.15 + 0.38 * i, 5.90, flight, turned=(0, 2, -3)[i])
# one that stands open, with its trays in the slots
u, v = 6.60, 6.00
for du in (-0.28, 0.28):
    for dv in (-0.16, 0.16):
        box(u + du - 0.02, v + dv - 0.05, 0.0, u + du + 0.02, v + dv + 0.05, 0.10, BLACK, skip='zZ')
for a, b in ((u - 0.34, u - 0.31), (u + 0.31, u + 0.34)):
    box(a, v - 0.21, 0.10, b, v + 0.21, 1.10, (206, 210, 216), STEEL)
box(u - 0.31, v + 0.19, 0.10, u + 0.31, v + 0.21, 1.10, (186, 190, 196), STEEL, 'xX')
box(u - 0.34, v - 0.21, 1.10, u + 0.34, v + 0.21, 1.14, DARK, skip='z')
box(u - 0.31, v - 0.21, 0.10, u + 0.31, v + 0.19, 0.13, DARK, skip='xX')
for k in range(5):
    tray(u, v - 0.01, 0.17 + 0.19 * k, 7)
solid(u - 0.34, v - 0.21, 0.0, u + 0.34, v + 0.21, 1.14)

# ---- the cooling table behind the packers: two pans of fresh rolls, stacks of lids and napkins
IU0, IU1, IV0, IV1 = 4.05, 6.15, 6.10, 6.85
box(IU0, IV0, 0.86, IU1, IV1, 0.90, CHROME, STEEL)
box(IU0 + 0.04, IV0 + 0.04, 0.30, IU1 - 0.04, IV1 - 0.04, 0.33, (190, 194, 200), STEEL)
for u in (IU0 + 0.05, IU1 - 0.11):
    for v in (IV0 + 0.05, IV1 - 0.11):
        box(u, v, 0.0, u + 0.06, v + 0.06, 0.86, (170, 174, 180), STEEL, 'zZ')
solid(IU0, IV0, 0.0, IU1, IV1, 0.90)
for k in range(2):
    u = 4.15 + 0.62 * k
    box(u, 6.17, 0.90, u + 0.55, 6.78, 0.915, DARK, skip='z')
    for i in range(3):
        for j in range(3):
            roll(u + 0.11 + 0.165 * i + 0.012 * j, 6.29 + 0.18 * j, 0.915, 0.052 + 0.006 * ((i + j + k) % 2))
for k in range(8):      # clear lids, and packs of napkins
    box(5.50, 6.22, 0.90 + 0.018 * k, 5.82, 6.46, 0.912 + 0.018 * k, (214, 228, 236) if k % 2 else (188, 204, 214), skip='z')
for k in range(3):
    box(5.55, 6.55, 0.90 + 0.06 * k, 6.05 - 0.04 * k, 6.78, 0.955 + 0.06 * k, (246, 244, 236), skip='z')
for k in range(4):
    colour, label = (((214, 170, 110), 'box_napkins'), ((236, 236, 232), 'box_lids'))[k % 2]
    carton(4.20 + 0.45 * k, 6.20, 0.33, 4.56 + 0.45 * k, 6.74, 0.17 + 0.05 * (k % 2), colour, label, (0, -1))
    sheet(label, (0, 1), 4.38 + 0.45 * k, 6.733, 0.33 + (0.13 + 0.05 * (k % 2)) / 2, 0.2, 0.09)

# ---- the tasting table by the east window. One leg is too short, and a bread roll holds it up.
AU, AV = 10.35, 1.50
box(AU - 0.42, AV - 0.42, 0.70, AU + 0.42, AV + 0.42, 0.74, (250, 250, 246))
for du, dv in ((-0.37, -0.37), (0.31, -0.37), (-0.37, 0.31), (0.31, 0.31)):
    low = 0.070 if (du, dv) == (-0.37, -0.37) else 0.0
    box(AU + du, AV + dv, low, AU + du + 0.06, AV + dv + 0.06, 0.70, (150, 156, 164), STEEL, 'Z' if low else 'zZ')
roll(AU - 0.34, AV - 0.34, 0.0, 0.058)
solid(AU - 0.42, AV - 0.42, 0.0, AU + 0.42, AV + 0.42, 0.74)


def chair(u, v, to_u):
    """A chair whose sitter looks towards to_u, 1 or -1 along u."""
    def part(a0, a1, b0, b1, z0, z1, colour, skip=''):
        lo, hi = sorted((u + to_u * a0, u + to_u * a1))
        box(lo, v + b0, z0, hi, v + b1, z1, colour, skip=skip)
    part(-0.21, 0.21, -0.21, 0.21, 0.42, 0.47, (44, 62, 108))
    for a in (-0.20, 0.16):
        for b in (-0.20, 0.16):
            part(a, a + 0.04, b, b + 0.04, 0.0, 0.42, (150, 156, 164), 'zZ')
    for b in (-0.19, 0.16):
        part(-0.21, -0.18, b, b + 0.03, 0.47, 0.92, (150, 156, 164), 'z')
    part(-0.215, -0.175, -0.17, 0.17, 0.68, 0.92, (44, 62, 108))
    q.solid((u - 0.21, v - 0.21, 0.0), (u + 0.21, v + 0.21, 0.47))
    q.solid((u - to_u * 0.195 - 0.025, v - 0.21, 0.47), (u - to_u * 0.195 + 0.025, v + 0.21, 0.92))
    s.occupies((u - 0.21, v - 0.21, 0.0), (u + 0.21, v + 0.21, 0.92))


chair(AU - 0.66, AV, 1)
chair(AU + 0.66, AV, -1)
for du, card, dish in ((-0.20, 'capt', (222, 170, 90)), (0.20, 'fo', (238, 222, 190))):
    tray(AU + du, AV, 0.74, 6, dish)
    box(AU + du - 0.075, AV - 0.29, 0.74, AU + du + 0.075, AV - 0.275, 0.80, (250, 250, 246))
    sheet(card, (0, -1), AU + du, AV - 0.29, 0.77, 0.14, 0.044)
u, v = AU - 0.20, AV                # the captain has the chicken: two brown pieces on the sauce
for du, dv in ((-0.145, -0.02), (-0.09, -0.11)):
    flat_top(u + du, v + dv, u + du + 0.06, v + dv + 0.05, 0.7935, (150, 88, 40))
u = AU + 0.20                       # the first officer has the fish: a white fillet in a green sauce, with a slice of lemon
flat_top(u - 0.17, v - 0.12, u - 0.02, v + 0.02, 0.793, (150, 186, 120))
flat_top(u - 0.15, v - 0.09, u - 0.04, v - 0.03, 0.7945, (240, 238, 230))
flat_top(u - 0.09, v - 0.05, u - 0.05, v - 0.01, 0.796, (246, 216, 60))
sheet('taste', (-1, 0), W, 1.50, 1.62, 0.70, 0.31)

# ---- the wall of small cups, south of the door
box(W - 0.02, 2.55, 0.72, W, 5.65, 2.18, (120, 136, 156))
for level in (0.80, 1.14, 1.48, 1.82):
    box(W - 0.17, 2.55, level - 0.025, W - 0.02, 5.65, level, (214, 218, 222), STEEL, 'X')
    for i in range(15):
        v = 2.67 + 0.204 * i
        cup(W - 0.095, v, level, None, (244, 244, 240) if (i + int(level * 3)) % 7 else (214, 80, 60), 0.09 + 0.05 * ((i // 4 + int(level * 3)) % 2))
for v in (2.55, 5.62):
    box(W - 0.17, v, 0.0, W - 0.02, v + 0.03, 2.18, (170, 174, 180), STEEL, 'zX')
box(W - 0.19, 2.55, 0.0, W - 0.02, 5.65, 0.72, (170, 176, 186), STEEL, 'Xz')
for k in range(3):
    box(W - 0.20, 2.62 + 1.02 * k, 0.08, W - 0.19, 3.56 + 1.02 * k, 0.66, (196, 202, 210), skip='X')
    box(W - 0.215, 3.06 + 1.02 * k, 0.52, W - 0.20, 3.12 + 1.02 * k, 0.56, DARK, skip='X')
solid(W - 0.20, 2.55, 0.0, W, 5.65, 2.18)

# ---- the north wall: the board of the day, the clock, the radio on its shelf
box(5.05, D - 0.03, 1.28, 7.15, D, 2.58, (150, 108, 70), skip='Y')
sheet('board', (0, -1), 6.10, D - 0.03, 1.93, 1.98, 1.16)
box(7.75, D - 0.24, 1.55, 8.45, D, 1.59, (150, 156, 164), STEEL, 'Y')
box(7.85, D - 0.20, 1.59, 8.35, D - 0.04, 1.86, (150, 42, 36))
box(7.89, D - 0.21, 1.62, 8.12, D - 0.20, 1.83, (206, 210, 214), skip='Y')
for k in range(5):
    box(7.90, D - 0.214, 1.64 + 0.038 * k, 8.11, D - 0.21, 1.652 + 0.038 * k, DARK, skip='Y')
box(8.16, D - 0.207, 1.74, 8.31, D - 0.20, 1.82, (244, 224, 150), skip='Y')
for u in (8.19, 8.28):
    rod((u, D - 0.20, 1.66), (u, D - 0.225, 1.66), 0.028, CHROME, 8)
rod((8.30, D - 0.10, 1.86), (8.55, D - 0.10, 2.18), 0.006, CHROME, 4)
rod((6.10, D, 2.86), (6.10, D - 0.05, 2.86), 0.21, DARK, 14, texture=PAINT)
q.face([(6.10 + 0.18 * math.cos(k), D - 0.052, 2.86 + 0.18 * math.sin(k)) for k in np.arange(14) * 2 * math.pi / 14], (0, -1, 0), PAINT, (248, 248, 244), 0.5)
for k in range(12):
    a, b = 6.10 + 0.15 * math.sin(k * math.pi / 6), 2.86 + 0.15 * math.cos(k * math.pi / 6)
    box(a - 0.008, D - 0.056, b - 0.008, a + 0.008, D - 0.053, b + 0.008, BLACK, skip='Y')
box(6.09, D - 0.060, 2.85, 6.11, D - 0.056, 2.98, BLACK, skip='Y')
box(6.10, D - 0.064, 2.85, 6.19, D - 0.060, 2.87, BLACK, skip='Y')

# ---- the north-east corner: the tray for 14C on its own shelf, with the note; the hand basin
box(9.75, D - 0.46, 0.92, 10.65, D, 0.95, CHROME, STEEL, 'Y')
for u in (9.77, 10.59):
    box(u, D - 0.44, 0.0, u + 0.04, D - 0.40, 0.92, (170, 174, 180), STEEL, 'zZ')
    box(u, D - 0.05, 0.0, u + 0.04, D - 0.01, 0.92, (170, 174, 180), STEEL, 'zZ')
solid(9.75, D - 0.46, 0.0, 10.65, D, 0.95)
tray(10.02, D - 0.24, 0.95, 7)
box(10.28, D - 0.33, 0.95, 10.44, D - 0.32, 1.035, (250, 244, 190))
sheet('c14', (0, -1), 10.36, D - 0.33, 0.993, 0.15, 0.08)
rod((10.51, D - 0.26, 0.95), (10.51, D - 0.26, 1.07), 0.038, (90, 130, 170), 7, True, 0.03, PAINT)     # a jar with one carnation
rod((10.51, D - 0.26, 1.07), (10.50, D - 0.27, 1.24), 0.006, (60, 130, 60), 4)
rod((10.50, D - 0.27, 1.23), (10.50, D - 0.27, 1.28), 0.012, (214, 60, 80), 6, True, 0.045, PAINT)
sheet('why', (0, -1), 10.00, D, 1.46, 0.50, 0.425, -2)
sheet('card', (0, -1), 10.47, D, 1.44, 0.24, 0.17, 6)
# the hand basin on the east wall
box(W - 0.38, 9.20, 0.80, W, 9.75, 0.86, (236, 238, 240), skip='X')
for a, b, c, d in ((W - 0.38, 9.20, W - 0.33, 9.75), (W - 0.33, 9.20, W, 9.25), (W - 0.33, 9.70, W, 9.75), (W - 0.09, 9.25, W, 9.70)):
    box(a, b, 0.86, c, d, 0.93, (236, 238, 240), skip='z')
box(W - 0.33, 9.25, 0.861, W - 0.09, 9.70, 0.865, (160, 168, 176), skip='z')
rod((W - 0.05, 9.475, 0.93), (W - 0.05, 9.475, 1.08), 0.014)
rod((W - 0.05, 9.475, 1.08), (W - 0.21, 9.475, 1.05), 0.012)
for v, colour in ((9.36, (190, 50, 40)), (9.59, (50, 90, 190))):
    rod((W - 0.05, v, 0.93), (W - 0.05, v, 0.99), 0.02, colour, 6)
rod((W - 0.14, 9.475, 0.45), (W - 0.14, 9.475, 0.80), 0.03, (190, 194, 200), 6, False)
box(W - 0.11, 8.90, 1.20, W, 9.14, 1.55, (236, 238, 240), skip='X')       # paper towels
box(W - 0.09, 8.93, 1.13, W - 0.06, 9.11, 1.20, (250, 250, 246))
sheet('hands', (-1, 0), W, 9.475, 1.50, 0.50, 0.21)
solid(W - 0.38, 9.20, 0.0, W, 9.75, 0.93)
# white aprons on their hooks, and a fire extinguisher by the door
box(W - 0.03, 5.80, 1.70, W, 6.36, 1.76, (150, 108, 70), skip='X')
apron(5.93)
apron(6.23)
rod((W - 0.10, 8.55, 0.50), (W - 0.10, 8.55, 0.95), 0.075, (190, 40, 34), 8, texture=PAINT)
rod((W - 0.10, 8.55, 0.95), (W - 0.10, 8.55, 1.01), 0.025, BLACK, 6)

# ---- the cold room: its sign, the log, shelves with boxes and covered trays
sheet('cold', (1, 0), COLD_U + T, 8.95, 1.72, 0.55, 0.23)
sheet('temp', (1, 0), COLD_U + T, 9.55, 1.40, 0.30, 0.36, 2)
for z0, z1, v0, v1 in ((0.0, 2.07, COLD_DOOR[0] - 0.07, COLD_DOOR[0]), (0.0, 2.07, COLD_DOOR[1], COLD_DOOR[1] + 0.07), (2.07, 2.14, COLD_DOOR[0] - 0.07, COLD_DOOR[1] + 0.07)):
    box(COLD_U + T, v0, z0, COLD_U + T + 0.025, v1, z1, (150, 156, 164), STEEL, 'x')       # the thick frame of the heavy door
box(COLD_U + T, COLD_DOOR[1] + 0.10, 1.05, COLD_U + T + 0.04, COLD_DOOR[1] + 0.20, 1.20, (190, 52, 40))   # alarm button


def rack(u0, v0, u1, v1, levels=(0.25, 0.75, 1.25, 1.75)):
    for u in (u0, u1 - 0.03):
        for v in (v0, v1 - 0.03):
            box(u, v, 0.0, u + 0.03, v + 0.03, 1.95, (170, 174, 180), STEEL, 'z')
    for z in levels:
        box(u0, v0, z - 0.025, u1, v1, z, (200, 204, 210), STEEL)
    solid(u0, v0, 0.0, u1, v1, 1.95)


rack(0.0, 7.15, 0.55, 9.55)
for z in (0.25, 0.75, 1.25, 1.75):
    for k in range(4):
        v = 7.22 + 0.58 * k
        if (k + int(z * 2)) % 3 == 0:       # a pile of covered trays
            for i in range(3):
                box(0.08, v, z + 0.07 * i, 0.50, v + 0.34, z + 0.05 + 0.07 * i, TRAY)
                box(0.10, v + 0.02, z + 0.05 + 0.07 * i, 0.48, v + 0.32, z + 0.068 + 0.07 * i, (206, 212, 220), skip='z')
        else:
            colour = ((236, 236, 232), (96, 130, 180), (214, 170, 110))[(k * 2 + int(z * 4)) % 3]
            label = {(236, 236, 232): ('box_milk', 'box_cream'), (96, 130, 180): ('box_butter', 'box_custard'),
                     (214, 170, 110): ('box_onions', 'box_rice')}[colour][k % 2]
            carton(0.06, v, z, 0.50, v + 0.46, 0.24 + 0.04 * (k % 2), colour, label, (1, 0))
sheet('dairy', (1, 0), 0.553, 8.03, 1.215, 0.26, 0.085)      # on the front edges of the shelves
sheet('dessert', (1, 0), 0.553, 8.61, 0.215, 0.26, 0.085)
rack(0.75, D - 0.50, 2.75, D)
for z in (0.25, 0.75, 1.25, 1.75):
    for k in range(5):
        u = 0.82 + 0.38 * k
        if z == 1.25:
            for i in range(3):
                can(u + 0.14, D - 0.25, z + 0.11 * i, 0.15, ((0.015, (244, 232, 190)), (0.06, (244, 232, 190)), (0.03, (90, 130, 190))))
                sheet('box_custard' if k % 2 else 'box_cream', (0, -1), u + 0.14, D - 0.25 - 0.1386 + 0.007, z + 0.11 * i + 0.045, 0.11, 0.055)
        else:
            colour = ((236, 236, 232), (130, 170, 110), (214, 170, 110))[(k + int(z * 2)) % 3]
            label = ('box_tofu', 'box_peas', 'box_onions' if z < 1 else 'box_rice')[(k + int(z * 2)) % 3]
            carton(u, D - 0.46, z, u + 0.30, D - 0.06, 0.2 + 0.05 * ((k + int(z * 4)) % 3), colour, label, (0, -1))
sheet('veg', (0, -1), 1.73, D - 0.503, 0.715, 0.34, 0.085)

# ---- the yellow lines for the trolleys, and the drain in front of the pots
for v in (DOOR[0] - 0.05, DOOR[1] + 0.02):
    box(9.9, v, 0.0, W - 0.02, v + 0.06, 0.004, (232, 190, 40), skip='z')
box(1.95, 1.75, 0.0, 2.15, 5.25, 0.005, DARK, skip='z')
for k in range(17):
    flat_top(1.97, 1.78 + 0.20 * k, 2.13, 1.84 + 0.20 * k, 0.007, BLACK)
q.make()

sets.ceiling_lamps(p, L(6.0, 5.1), 270, 3.30, rows=3, columns=3, spacing=(3.9, 3.4), style='panel', colour=(244, 248, 255))
for a, b in WINDOWS:
    sets.window(p, L((a + b) / 2, 0.0), 270, width=b - a, sill=SILL, height=HEIGHT, wall=SOUTH_OUT - Y0, panes=3, drapes=None)

# ---------------------------------------------------------------------------------------------------------------- outside
# the sign over the door
o = sets.Set(p, 'outside', (0, 0, 0), -90, 3)      # facing -90: the set has the axes of the hangar
oy, oz = Y0 - (DOOR[0] + DOOR[1]) / 2, F + 2.30
o.mesh.box((EAST_OUT - 0.04, oy - 1.34, oz - 0.03), (EAST_OUT, oy + 1.34, oz + 0.51), PAINT, (60, 62, 66), skip='X')
texture, u0, v0, u1, v1 = CELLS['outside']
o.mesh.face([(EAST_OUT - 0.045, oy + 1.31, oz), (EAST_OUT - 0.045, oy - 1.31, oz), (EAST_OUT - 0.045, oy - 1.31, oz + 0.48), (EAST_OUT - 0.045, oy + 1.31, oz + 0.48)],
            (-1, 0, 0), texture, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)
for side in (-1, 1):    # the frame of the door
    o.mesh.box((EAST_OUT - 0.03, oy + side * 0.92 - 0.05, F - 0.05), (EAST_OUT, oy + side * 0.92 + 0.05, F + 2.12), 'sk_steel', (150, 156, 164), skip='X')
o.mesh.box((EAST_OUT - 0.03, oy - 0.97, F + 2.04), (EAST_OUT, oy + 0.97, F + 2.14), 'sk_steel', (150, 156, 164), skip='X')
p.wall_sign([o.mesh.part()], (0, 0, 0), name='ar_skykit_sign')
p.sets.remove(o.note)

# ---------------------------------------------------------------------------------------------------------------- the doors
p.door('kitchen', (EAST_OUT + 0.10, Y0 - DOOR[1] - 0.03, F), 90, (-90, 90))
p.door('kitchen', (EAST_OUT + 0.10, Y0 - DOOR[0] + 0.03, F), 270, (-90, 90))
p.door('steel', (cx + T / 2, Y0 - COLD_DOOR[0] + 0.03, F), 270, (-90, 90))

# ---------------------------------------------------------------------------------------------------------------- the hangar
# Its openings and the space inside. It gets its own number, because the model stands on the map 10 times.
holes = [((EAST_OUT - 0.2, door_hole[0], F - 0.005), (x_east + 0.02, door_hole[1], F + 2.07))]
holes += [((a, Y0 - 0.02, c), (b, SOUTH_OUT + 0.5, d)) for a, b, c, d in window_holes]
parts = []
for part in building.parts:
    for low, high in holes:
        part = cut.part(part, low, high)
    parts.append(part)
shape = building.collision
for low, high in [((x_east - 0.02, y_north - 0.02, F - 0.03), (x_west + 0.02, y_south + 0.02, H + 0.02))] + holes:
    shape = cut.collision(shape, low, high)
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, shape, building.number, building.quaternion)
p.model(ours, 'ar_skykit_hangar')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

# A panel of the fence in the yard reaches 1.7 m through the wall of the hangar, and would stand in the room. It moves east, to end at
# the wall.
p.move('dyn_mesh_2', (1944.1, -2227.5), (2.42, 0.03, 0.0))

# ---------------------------------------------------------------------------------------------------------------- the zone
a, b = world(-0.1, -0.1, -0.4), world(W + 0.1, D + 0.1, 3.5)
p.ini = '''[Indoor.SkyKitchenLS]
; a corner of the hangar by the cargo gate, which never had an enex
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=Flight Kitchen
Sky=4
Windows=1
''' % (*np.minimum(a, b), *np.maximum(a, b))

music.add(p, 'radio', L(8.1, D - 0.22, 1.72), 'CSR 103.9', hours=(5, 22), volume=0.35, reach=13)

# ---------------------------------------------------------------------------------------------------------------- the people
h = life.Home(p)
for name, u, v in (('street', 15.0, 7.4), ('outdoor', 13.4, 7.4), ('inside', 11.0, 7.4), ('mid', 9.8, 7.0), ('east', 10.6, 4.9),
                   ('south_e', 10.0, 2.9), ('window', 8.6, 0.85), ('windoww', 5.6, 0.8), ('table', 6.0, 0.85), ('westsouth', 2.6, 0.9),
                   ('pots', 2.45, 2.55), ('potn', 2.45, 4.45), ('beltw', 3.0, 4.75), ('belt1', 4.9, 4.75), ('belt2', 7.6, 4.75),
                   ('north', 5.4, 7.6), ('cooling', 4.6, 5.35), ('boardp', 6.1, 8.5), ('c14', 10.2, 8.9), ('basin', 10.9, 9.3), ('cups', 10.9, 4.0),
                   ('colddoor', 3.9, 7.9), ('cold', 1.9, 7.9)):
    h.point(name, *L(u, v, 0.0))
h.link('street', 'outdoor', 'inside', 'mid', 'east', 'south_e', 'window', 'table', 'windoww', 'westsouth', 'pots', 'potn', 'beltw', 'belt1', 'belt2', 'east')
h.link('mid', 'north', 'boardp', 'c14', 'basin', 'inside')
h.link('north', 'colddoor', 'cold')
h.link('beltw', 'colddoor')
h.link('beltw', 'cooling', 'belt1')
h.link('east', 'cups')
SPOTS = (
    ('stir_chicken', 'pots', (2.15, 2.55), (-1, 0), 'stand'),
    ('stir_fish', 'potn', (2.15, 4.45), (-1, 0), 'stand'),
    ('pack1', 'belt1', (4.9, 4.45), (0, -1), 'wash'),
    ('pack2', 'belt2', (7.6, 4.45), (0, -1), 'talk'),
    ('rolls', 'table', (5.6, 1.10), (0, 1), 'stand'),
    ('look_out', 'window', (7.5, 0.75), (0, -1), 'look'),
    ('the_board', 'boardp', (6.1, 8.95), (0, 1), 'look'),
    ('tray14c', 'c14', (10.2, 9.25), (0, 1), 'stand'),
    ('cups', 'cups', (11.35, 4.0), (1, 0), 'look'),
    ('basin', 'basin', (11.25, 9.47), (1, 0), 'stand'),
    ('cooling', 'cooling', (4.6, 5.75), (0, 1), 'stand'),
    ('cold', 'cold', (0.95, 7.9), (-1, 0), 'look'),
)
for name, point, at, look, action in SPOTS:
    x, y, _ = L(*at)
    h.spot(name, point, (x, y), (-look[0], -look[1]), action, F)
h.away(*L(13.0, 30.0, -0.1))
h.away(*L(20.0, 30.0, -0.1))
h.person(168, 'man', {5: 'stir_chicken', 9: 'stir_fish', 12: 'rolls', 14: 'stir_chicken', 17: 'the_board', 18: 'stir_fish', 21: 'out'})      # the cook
h.person(56, 'woman', {6: 'pack1', 10: 'cups', 11: 'pack1', 13: 'look_out', 14: 'pack2', 17: 'pack1', 22: 'out'})                           # fills the trays
h.person(209, 'man', {7: 'pack2', 10: 'cold', 12: 'basin', 13: 'cooling', 14: 'tray14c', 15: 'out', 21: 'the_board', 23: 'cooling', 2: 'cold', 3: 'out'})   # the late one

# ---------------------------------------------------------------------------------------------------------------- what must work
p.street = world(14.5, 7.4, 0.3)
p.opening((EAST_OUT, door_hole[0], F - 0.005), (x_east, door_hole[1], F + 2.07), 0)
p.goals = {name: world(u, v, 0.1) for name, u, v in (
    ('inside the door', 11.0, 7.4), ('at the pots', 2.45, 3.5), ('behind the belt', 6.0, 4.75), ('at the work table', 6.0, 0.85),
    ('at the east window', 8.6, 0.75), ('at the tasting table', 10.3, 2.45), ('at the cooling table', 5.0, 7.3), ('at the cups', 11.1, 4.0), ('in the cold room', 1.8, 8.5),
    ('at the board', 6.1, 9.0), ('at the 14C tray', 10.2, 9.0), ('at the hand basin', 11.1, 9.47))}
EYES = [world(u, v, 1.65) for u, v in ((11.2, 7.4), (10.6, 3.0), (8.5, 0.9), (3.0, 0.9), (2.5, 3.5), (2.5, 6.0), (6.0, 4.9), (6.0, 8.5),
                                       (10.8, 9.0), (4.0, 8.0), (1.9, 8.4), (5.8, 2.8))]

VIEWS = {  # name: (eye, target, field of view), in (u, v, z)
    'outside': ((17.5, 3.6, 1.75), (12.0, 7.6, 1.4), 70),
    'yard': ((26.0, 20.0, 5.0), (12.0, 6.0, 1.0), 60),
    'runway': ((8.5, -7.0, 1.6), (6.0, 2.0, 1.4), 60),
    'entry': ((11.7, 7.4, 1.7), (4.0, 3.6, 0.9), 85),
    'room': ((11.3, 9.0, 2.5), (3.0, 2.0, 0.5), 80),
    'room_back': ((3.6, 0.5, 2.5), (8.5, 8.5, 0.7), 85),
    'pots': ((4.0, 5.9, 2.1), (0.6, 3.0, 0.8), 75),
    'recipe': ((2.4, 3.7, 1.65), (0.0, 3.75, 1.5), 55),
    'belt': ((3.0, 6.0, 2.1), (6.8, 3.6, 0.8), 70),
    'belt_close': ((6.4, 5.0, 1.75), (6.4, 3.6, 0.85), 70),
    'end': ((9.9, 5.0, 1.8), (8.0, 3.7, 0.85), 65),
    'table': ((5.4, 3.0, 1.75), (4.9, 1.6, 0.9), 75),
    'window': ((6.6, 4.9, 1.65), (6.0, 0.0, 1.35), 80),
    'tasting': ((8.9, 3.2, 1.7), (10.6, 1.3, 0.7), 70),
    'leg': ((9.2, 0.45, 0.45), (10.1, 1.2, 0.2), 55),
    'cups': ((9.4, 4.6, 1.65), (12.0, 4.0, 1.3), 70),
    'north': ((7.4, 7.0, 1.75), (6.8, 10.2, 1.3), 80),
    'board': ((6.1, 8.0, 1.65), (6.1, 10.2, 1.9), 65),
    'thursday': ((10.2, 8.75, 1.6), (10.2, 10.2, 1.15), 65),
    'basin': ((9.6, 8.6, 1.65), (12.0, 9.3, 1.1), 65),
    'colddoor': ((5.6, 9.0, 1.65), (3.0, 8.3, 1.2), 70),
    'cold': ((2.85, 7.3, 1.85), (0.4, 9.4, 0.8), 90),
    'trolleys': ((7.0, 8.2, 1.6), (8.4, 5.9, 0.6), 75),
    'cooling': ((3.7, 5.0, 1.75), (5.5, 6.7, 0.75), 70),
}


def shot(name, size=(1600, 1000)):
    e, t, fov = VIEWS[name]
    return scene.picture(p.things(), world(*e), world(*t), size, fov, swings=p if name in ('outside', 'colddoor') else None,
                         textures={'sk_papers1': 1024, 'sk_papers2': 1024, None: 256})


if __name__ == '__main__':
    if 'pictures' not in sys.argv[1:]:
        problems = sets.clashes(p) + p.check(EYES) + h.check()
        print('\n'.join(problems) or 'every check passed')
    folder = p.save()
    print(folder)
    sheet_ = Image.new('RGB', (1600, 1350))
    for i, name in enumerate(('outside', 'entry', 'room', 'pots', 'belt', 'north')):
        sheet_.paste(shot(name, (800, 450)), ((i % 2) * 800, (i // 2) * 450))
    sheet_.save(os.path.join(folder, 'progress.png'))
    os.makedirs(os.path.join(folder, 'views'), exist_ok=True)
    for name in [a for a in sys.argv[1:] if a in VIEWS] or (VIEWS if 'views' in sys.argv[1:] else ()):
        shot(name).save(os.path.join(folder, 'views', name + '.png'))
    if 'views' in sys.argv[1:] or 'plan' in sys.argv[1:]:
        plan = scene.picture(p.things(), world(W / 2, D / 2, 22), world(W / 2, D / 2 + 0.01, 0), (1600, 1300), 36,
                             cut=p.building.position[2] + H - 0.3, swings=p)
        plan.save(os.path.join(folder, 'plan.png'))
        seats = scene.picture(p.things(), world(AU, AV, 3.2), world(AU, AV + 0.01, 0), (800, 800), 50, cut=p.building.position[2] + F + 2.0)
        seats.save(os.path.join(folder, 'views', 'seats.png'))
