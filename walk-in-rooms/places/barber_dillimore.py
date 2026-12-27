"""The barber shop of Dillimore: a men's barber on the corner of the main street, with regulars who sit and wait.

The building is a square of 10 x 8.3 m with its door and a window at the street (east) and a window at the north. The chairs stand
before long mirrors on the south wall, the only long wall without a window. The wait is in the north west corner. The haircut is the
one of the game, with the room number BARBER2 that the teleport led to (kit/barber.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import barber
import cut
import music
import pictures
import scene
import sets
from place import Place

p = Place('BarberDillimore', 'sw_block03', (672, -497), 12600, shared=True)
building = p.building

# Frame of the building. +x is the street with the door, +y the side street, -y the wall that the next building shares.
OUTER_EAST, OUTER_NORTH = 29.51, 12.95
WEST, EAST, SOUTH, NORTH = 19.66, 29.36, 4.77, 12.80
FLOOR, CEILING = -3.70, -0.47
HIGH = CEILING - FLOOR
# The openings that the building already has: y of the east window and the door, x of the north window, and their heights.
EAST_WINDOW, NORTH_WINDOW, DOOR = (6.20, 9.17), (23.84, 26.81), (10.45, 11.95)
SILL, HEAD = -2.96 - FLOOR, -1.04 - FLOOR      # from the floor
# The door of 1.535 x 2.53 m needs 2.5 cm of wall behind each side and the top.
WAY, DOOR_HEAD = (10.47, 11.945), -1.262 - FLOOR
CHAIR = (23.4, 6.80, FLOOR)
SECOND_CHAIR = (26.4, 6.80, FLOOR)
INSIDE_DOOR = (28.55, 11.20, FLOOR)

# ---- textures
for archive, names in (('cj_barb', ('cj_tiles_5', 'cj_wood_dark', 'barberspic1', 'barberspic2', 'barberspic3', 'whiteceil_int')),
                       ('carls_kit1', ('wall6', 'wall7'))):
    for name in names:
        p.texture(name, like=(archive, name))
CHECKS, DARKWOOD, BEADS, PLASTER, CEILTILE = 'cj_tiles_5', 'cj_wood_dark', 'wall7', 'wall6', 'whiteceil_int'


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/' + name, size)


def aged(image, seed):
    noise = np.random.default_rng(seed).normal(0, 5, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image.convert('RGB')) + noise, 0, 255).astype(np.uint8))


def centred(d, width, y, text, face, ink):
    w = d.textlength(text, font=face)
    assert w <= 0.9 * width, 'does not fit: ' + text
    d.text(((width - w) / 2, y), text, font=face, fill=ink)


def price_board():
    """A board with screwed on white letters on black felt."""
    board = Image.new('RGB', (512, 512), (30, 30, 34))
    d = ImageDraw.Draw(board)
    d.rectangle((12, 12, 499, 499), outline=(150, 112, 70), width=14)
    white, gold = (232, 228, 214), (226, 184, 96)
    centred(d, 512, 30, 'DILLIMORE', font('arialbd.ttf', 62), gold)
    centred(d, 512, 98, 'BARBER SHOP', font('arialbd.ttf', 44), gold)
    d.line((60, 160, 452, 160), fill=gold, width=4)
    for i, (what, price) in enumerate((('HAIRCUT', '$6'), ('FLAT TOP', '$7'), ('CREW CUT', '$5'), ('BOYS UNDER 12', '$4'),
                                       ('BEARD TRIM', '$3'), ('HOT TOWEL SHAVE', '$5'))):
        y = 178 + 44 * i
        d.text((50, y), what, font=font('arialbd.ttf', 30), fill=white)
        d.text((462 - d.textlength(price, font=font('arialbd.ttf', 30)), y), price, font=font('arialbd.ttf', 30), fill=white)
    centred(d, 512, 450, 'CLOSED SUNDAYS', font('arialbd.ttf', 30), gold)
    return aged(board, 3)


def note():
    """A note in the handwriting of the barber, stuck to the mirror."""
    sheet = Image.new('RGB', (256, 256), (238, 230, 158))
    d = ImageDraw.Draw(sheet)
    for i, line in enumerate(('Earl - your hat', 'is still here.', 'So is your tab.')):
        centred(d, 256, 58 + 52 * i, line, font('segoepr.ttf', 28), (32, 40, 96))
    d.rectangle((96, 0, 160, 24), fill=(206, 197, 170))
    return aged(sheet, 4)


def old_photo():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'BarberDillimore', 'photo.png')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pictures.photo((720, -497, 24), (668, -497, 17), (480, 416), radius=200, fov=58, old=True).save(path)
    card = Image.new('RGB', (512, 512), (234, 226, 206))
    card.paste(Image.open(path).convert('RGB'), (16, 16))
    centred(ImageDraw.Draw(card), 512, 446, 'Our corner, opening week', font('segoepr.ttf', 28), (70, 46, 28))
    return card


p.texture('ar_bdprices', price_board())
p.texture('ar_bdnote', note())
p.texture('ar_bdphoto', old_photo())
p.texture('ar_bdblack', Image.new('RGB', (32, 32), (24, 22, 22)), plain=True)


def neon_front():
    """The sign that is painted in the windows of the building, drawn sharp: red tubes in a white tube, on a dark box."""
    face = font('arialbd.ttf', 146)
    image = Image.new('RGB', (512, 256), (46, 40, 40))
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((8, 8, 503, 247), radius=26, outline=(196, 228, 238), width=16)
    d.rounded_rectangle((14, 14, 497, 241), radius=20, outline=(255, 255, 255), width=4)
    left = (512 - d.textlength('OPEN', font=face)) / 2
    assert left > 26, 'the word does not fit in its sign'
    for width, ink in ((11, (170, 40, 16)), (6, (240, 84, 28)), (2, (255, 190, 90))):
        d.text((left, 46), 'OPEN', font=face, fill=(46, 40, 40), stroke_width=width, stroke_fill=ink)
    d.text((left, 46), 'OPEN', font=face, fill=(120, 34, 20))
    return image


p.texture('ar_bdopen', neon_front())


def neon_back():
    """What the room sees of a neon sign: the tin box behind the tubes, with its rim, screws and transformer."""
    image = Image.new('RGB', (256, 128), (150, 150, 144))
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 255, 127), outline=(205, 205, 196), width=7)
    d.rectangle((10, 10, 245, 117), outline=(112, 112, 108), width=2)
    for x in (18, 238):
        for y in (18, 110):
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(96, 96, 92))
    d.rectangle((150, 74, 226, 108), fill=(72, 74, 76), outline=(48, 48, 50))  # the transformer
    d.line((188, 74, 188, 40, 128, 24, 128, 0), fill=(40, 38, 36), width=4)    # its cord
    return aged(image, 5)


p.texture('ar_bdback', neon_back(), plain=True)


def checkerboard():
    image = Image.new('RGB', (256, 256), (86, 52, 32))
    d = ImageDraw.Draw(image)
    for i in range(8):
        for j in range(8):
            d.rectangle((16 + 28 * i, 16 + 28 * j, 43 + 28 * i, 43 + 28 * j), fill=(48, 34, 26) if (i + j) % 2 else (214, 190, 146))
    for colour, rows in (((160, 32, 28), (0, 1, 2)), ((28, 26, 26), (5, 6, 7))):  # the draughts of a game under way
        for j in rows:
            for i in range((j + 1) % 2, 8, 2):
                if (i, j) not in ((4, 1), (3, 6)):
                    d.ellipse((19 + 28 * i, 19 + 28 * j, 40 + 28 * i, 40 + 28 * j), fill=colour, outline=(230, 210, 180))
    return aged(image, 6)


def rug():
    image = Image.new('RGB', (256, 192), (112, 40, 34))
    d = ImageDraw.Draw(image)
    for inset, ink, width in ((6, (210, 180, 130), 5), (16, (44, 46, 70), 9), (30, (210, 180, 130), 3)):
        d.rectangle((inset, inset, 255 - inset, 191 - inset), outline=ink, width=width)
    d.polygon(((128, 48), (196, 96), (128, 144), (60, 96)), outline=(210, 180, 130), width=5)
    return aged(image.resize((256, 256)), 7)


p.texture('ar_bdboard', checkerboard(), plain=True)
p.texture('ar_bdrug', rug(), plain=True)

# ---- the chair of the script
shop = barber.Barber(p, 'BARBER2', CHAIR, 270)
chair = shop.chair()
chair2 = shop.another_chair(SECOND_CHAIR)

# ---- walls, floor and ceiling. The mesh has x and y of the building and z from the floor.
shell = sets.Set(p, 'shell', (0, 0, FLOOR), -90, 1)
m = shell.mesh
MIDDLE = np.array(((WEST + EAST) / 2, (SOUTH + NORTH) / 2, 1.0))
LOWER = 1.15  # the beadboard


def wall(axis, at, start, end, holes=()):
    """A wall across `axis` at `at`, from start to end on the other axis. holes: (from, to, low, high)."""
    normal = np.zeros(3)
    normal[axis] = 1 if at < MIDDLE[axis] else -1
    stops = sorted({start, end} | {x for h in holes for x in h[:2]})
    layers = ((0.0, 0.14, DARKWOOD, 0.8), (0.14, LOWER, BEADS, LOWER), (LOWER, LOWER + 0.07, DARKWOOD, 0.8),
              (LOWER + 0.07, HIGH - 0.13, PLASTER, 1.6), (HIGH - 0.13, HIGH, DARKWOOD, 0.8))

    def point(s, z):
        q = [0.0, 0.0, z]
        q[axis], q[1 - axis] = at, s
        return q

    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for low, high, texture, tile in layers:
            for z0, z1 in ([(low, high)] if not hole else [(low, min(high, hole[2])), (max(low, hole[3]), high)]):
                if z1 - z0 > 0.002:
                    m.face([point(s, z0), point(e, z0), point(e, z1), point(s, z1)], normal, texture, tile=tile, light=1.0 if axis else 0.93)
    # collision, 6 cm behind the face
    back = -0.06 * normal[axis]
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for z0, z1 in ([(0, HIGH)] if not hole else [(0, hole[2]), (hole[3], HIGH)]):
            if z1 - z0 > 0.002:
                low, high = point(s, z0), point(e, z1)
                low[axis], high[axis] = sorted((at, at + back))
                m.solid(low, high)


wall(0, WEST, SOUTH, NORTH)
wall(1, SOUTH, WEST, EAST)
wall(0, EAST, SOUTH, NORTH, [(*EAST_WINDOW, SILL, HEAD), (*WAY, 0.0, DOOR_HEAD)])
wall(1, NORTH, WEST, EAST, [(*NORTH_WINDOW, SILL, HEAD)])
# floor, with the threshold of the door out to the face of the building, and ceiling
for x0, x1, y0, y1 in ((WEST, EAST, SOUTH, NORTH), (EAST, OUTER_EAST, *DOOR)):
    m.face([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], (0, 0, 1), CHECKS, tile=1.3)
    m.solid((x0, y0, -0.12), (x1, y1, 0))
m.face([(WEST, SOUTH, HIGH), (EAST, SOUTH, HIGH), (EAST, NORTH, HIGH), (WEST, NORTH, HIGH)], (0, 0, -1), CEILTILE, (222, 212, 188), tile=1.2, light=1.0)
# the step of the threshold, down to the pavement
m.face([(OUTER_EAST, DOOR[0], -0.07), (OUTER_EAST, DOOR[1], -0.07), (OUTER_EAST, DOOR[1], 0), (OUTER_EAST, DOOR[0], 0)], (1, 0, 0), DARKWOOD)
# The frame of the door goes from the wall of the room to the face of the building, around the edges of the closed door. Only the
# part before the door is solid, so that it does not stop the door.
BACK, FACE = 29.43, OUTER_EAST - 0.004
for low, high in ((DOOR[0] - 0.005, WAY[0]), (WAY[1], DOOR[1] + 0.005)):
    m.box((EAST, low, 0), (FACE, high, DOOR_HEAD), DARKWOOD, (210, 165, 130), skip='x')
    m.solid((EAST, low, 0), (BACK, high, DOOR_HEAD))
m.box((EAST, DOOR[0] - 0.005, DOOR_HEAD), (FACE, DOOR[1] + 0.005, -1.245 - FLOOR), DARKWOOD, (210, 165, 130), skip='x')
for y0, y1, z0, z1 in ((WAY[0] - 0.09, WAY[0], 0, DOOR_HEAD + 0.09), (WAY[1], WAY[1] + 0.09, 0, DOOR_HEAD + 0.09),
                       (WAY[0], WAY[1], DOOR_HEAD, DOOR_HEAD + 0.09)):
    m.box((EAST - 0.025, y0, z0), (EAST, y1, z1), DARKWOOD, (190, 150, 120), skip='X')


def framed(axis, at, along, z, width, height, texture, frame=True, out=0.0):
    """A picture on the wall across `axis` at `at`."""
    side = 1 if at < MIDDLE[axis] else -1

    def box(a0, a1, z0, z1, d0, d1, **options):
        low, high = [0, 0, z0], [0, 0, z1]
        low[1 - axis], high[1 - axis] = a0, a1
        low[axis], high[axis] = sorted((at + side * d0, at + side * d1))
        m.box(low, high, **options)

    a0, a1, z0, z1 = along - width / 2, along + width / 2, z - height / 2, z + height / 2
    depth = out + (0.028 if frame else 0.006)
    if frame:
        box(a0 - 0.05, a1 + 0.05, z0 - 0.05, z1 + 0.05, out, out + 0.025, texture=DARKWOOD, colour=(215, 170, 130))
    corners = []
    for a, h in ((a0, z0), (a1, z0), (a1, z1), (a0, z1)):
        q = [0, 0, h]
        q[axis], q[1 - axis] = at + side * depth, a
        corners.append(q)
    normal = [0, 0, 0]
    normal[axis] = side
    m.face(corners, normal, texture, fit=True, light=1.15)


framed(1, NORTH, 21.75, 2.0, 2.2, 0.70, 'barberspic3')                 # the haircuts, over the couch and clear of the television
framed(0, EAST, 9.80, 1.70, 0.90, 0.90, 'ar_bdprices')
framed(0, WEST, 7.25, 1.85, 0.75, 1.03, 'barberspic1')
framed(0, WEST, 11.35, 1.80, 0.80, 0.90, 'barberspic2')
framed(0, WEST, 6.15, 1.80, 0.60, 0.60, 'ar_bdphoto')

# ---- the mirror wall: the mirror, its frame, a shelf with plants over it and the counter below
MIRROR = (22.45, 27.45, 1.08, 2.14)  # x from, x to, height from, to
shop.mirror('BarberDillimore', (MIRROR[0] - CHAIR[0], FLOOR + MIRROR[2]), (MIRROR[1] - CHAIR[0], FLOOR + MIRROR[3]), CHAIR[1] - SOUTH)
x0, x1, z0, z1 = MIRROR
for low, high in (((x0 - 0.07, z0 - 0.07), (x1 + 0.07, z0)), ((x0 - 0.07, z1), (x1 + 0.07, z1 + 0.07)), ((x0 - 0.07, z0), (x0, z1)),
                  ((x1, z0), (x1 + 0.07, z1)), ((24.87, z0), (24.95, z1))):
    m.box((low[0], SOUTH, low[1]), (high[0], SOUTH + 0.04, high[1]), DARKWOOD, (200, 160, 125), skip='y')
for a, b in ((22.42, 24.78), (24.92, 27.28)):  # two clay troughs on the wall, which the trailing plants grow out of
    m.box((a, SOUTH, 2.98), (b, SOUTH + 0.34, 3.14), PLASTER, (178, 100, 66), skip='y')
framed(1, SOUTH, 26.95, 1.42, 0.24, 0.24, 'ar_bdnote', frame=False, out=0.032)
# The counter: cupboards with doors towards the barber, and a top of dark wood.
CX0, CX1, DEPTH = 21.80, 27.65, 0.42
m.box((CX0, SOUTH, 0.86), (CX1, SOUTH + DEPTH + 0.03, 0.92), DARKWOOD, (255, 215, 180), skip='y')
for a in (CX0, 24.35, CX1 - 1.15):
    m.box((a, SOUTH, 0.08), (a + 1.15, SOUTH + DEPTH - 0.04, 0.86), 'mp_diner_woodwall', (215, 190, 170), tile=1.0, skip='yZ')
    for k in (0.04, 0.595):
        m.box((a + k, SOUTH + DEPTH - 0.04, 0.14), (a + k + 0.51, SOUTH + DEPTH - 0.02, 0.80), 'mp_diner_woodwall', (240, 215, 195), skip='y')
        knob = a + k + (0.44 if k < 0.3 else 0.07)
        m.rod((knob, SOUTH + DEPTH - 0.02, 0.62), (knob, SOUTH + DEPTH + 0.015, 0.62), 0.018)
    m.box((a, SOUTH, 0.0), (a + 1.15, SOUTH + DEPTH - 0.1, 0.08), 'ar_bdblack', skip='yzZ')
m.solid((CX0, SOUTH, 0), (CX1, SOUTH + DEPTH + 0.03, 0.92))
# on the counter: folded towels, and the blue jar with combs
for a, count in ((25.6, 3), (24.05, 2)):
    for k in range(count):
        m.box((a, SOUTH + 0.06, 0.92 + k * 0.05), (a + 0.30, SOUTH + 0.32, 0.965 + k * 0.05), PLASTER, (255, 252, 240) if k % 2 else (205, 222, 235))
for a in (22.95, 26.0):
    m.rod((a, SOUTH + 0.22, 0.92), (a, SOUTH + 0.22, 1.12), 0.05, PLASTER, (70, 150, 215), sides=10)
    for dx, dy in ((0.015, 0.0), (-0.02, 0.012), (0.0, -0.022)):
        m.rod((a + dx, SOUTH + 0.22 + dy, 1.10), (a + dx * 2, SOUTH + 0.22 + dy * 2, 1.20), 0.007, 'ar_bdblack', sides=4)

# ---- the neon signs in the windows, where the outside has them painted
def neon(corners, normal):
    m.face(corners, normal, 'ar_bdopen', fit=True, light=1.38)
    back = [np.array(c, float) - np.array(normal) * 0.012 for c in corners]
    m.face(back, -np.array(normal, float), 'ar_bdback', fit=True)
    # The thin sides of the box, or one looks past its edge at the unseen side of the front.
    front = [np.array(c, float) for c in corners]
    for i in range(4):
        j = (i + 1) % 4
        m.face([front[i], front[j], back[j], back[i]], (front[i] + front[j]) / 2 - np.mean(front, 0), 'ar_bdblack')


low, high = 1.42, 1.93
neon([(29.425, 6.59, low), (29.425, 8.13, low), (29.425, 8.13, high), (29.425, 6.59, high)], (1, 0, 0))
neon([(26.42, 12.865, low), (24.88, 12.865, low), (24.88, 12.865, high), (26.42, 12.865, high)], (0, 1, 0))
for a in (6.75, 7.97):
    m.rod((29.425, a, high), (29.425, a, HEAD - 0.02), 0.004, 'ar_bdblack', sides=3, caps=False)
for a in (26.26, 25.04):
    m.rod((a, 12.865, high), (a, 12.865, HEAD - 0.02), 0.004, 'ar_bdblack', sides=3, caps=False)

# a small shelf in the north west corner for the television, and a table with magazines beside the couch
m.face([(WEST, NORTH - 0.75, 2.20), (WEST + 0.75, NORTH, 2.20), (WEST, NORTH, 2.20)], (0, 0, 1), DARKWOOD)
m.face([(WEST, NORTH - 0.75, 2.17), (WEST + 0.75, NORTH, 2.17), (WEST, NORTH, 2.17)], (0, 0, -1), DARKWOOD)
m.face([(WEST, NORTH - 0.75, 2.17), (WEST + 0.75, NORTH, 2.17), (WEST + 0.75, NORTH, 2.20), (WEST, NORTH - 0.75, 2.20)], (1, -1, 0), DARKWOOD)
TABLE = (22.45, 12.20, 23.10, 12.75)
m.box((TABLE[0], TABLE[1], 0.48), (TABLE[2], TABLE[3], 0.53), DARKWOOD, (220, 175, 140))
for a in (TABLE[0] + 0.03, TABLE[2] - 0.07):
    for b in (TABLE[1] + 0.03, TABLE[3] - 0.07):
        m.box((a, b, 0), (a + 0.04, b + 0.04, 0.48), sets.STEEL)
m.solid((TABLE[0], TABLE[1], 0), (TABLE[2], TABLE[3], 0.53))
# in the middle of the room, a rug with a table where people play draughts while they wait
GAME = (22.6, 10.2)
gx, gy = GAME
m.face([(gx - 1.5, gy - 1.05, 0.004), (gx + 1.5, gy - 1.05, 0.004), (gx + 1.5, gy + 1.05, 0.004), (gx - 1.5, gy + 1.05, 0.004)],
       (0, 0, 1), 'ar_bdrug', fit=True)
m.box((gx - 0.38, gy - 0.38, 0.70), (gx + 0.38, gy + 0.38, 0.74), DARKWOOD, (220, 175, 140))
m.face([(gx - 0.3, gy - 0.3, 0.742), (gx + 0.3, gy - 0.3, 0.742), (gx + 0.3, gy + 0.3, 0.742), (gx - 0.3, gy + 0.3, 0.742)],
       (0, 0, 1), 'ar_bdboard', fit=True)
m.rod((gx, gy, 0.03), (gx, gy, 0.70), 0.05, DARKWOOD, sides=8)
m.box((gx - 0.24, gy - 0.24, 0.0), (gx + 0.24, gy + 0.24, 0.04), DARKWOOD, (180, 140, 110), skip='z')
m.solid((gx - 0.38, gy - 0.38, 0), (gx + 0.38, gy + 0.38, 0.74))
# a coat rail beside the door
m.box((EAST - 0.03, 12.15, 1.66), (EAST, 12.72, 1.76), DARKWOOD, (210, 165, 130), skip='X')
for a in (12.24, 12.43, 12.62):
    m.rod((EAST - 0.03, a, 1.70), (EAST - 0.11, a, 1.73), 0.012)
# cut hair around the chairs
rng = np.random.default_rng(11)
for cx, cy, amount in ((23.45, 6.75, 90), (23.9, 6.25, 45), (26.4, 6.8, 25)):
    for _ in range(amount):
        at = np.array((rng.normal(cx, 0.3), rng.normal(cy, 0.32), 0.003 + rng.uniform(0, 0.002)))
        a, long, wide = rng.uniform(0, math.pi), rng.uniform(0.03, 0.08), rng.uniform(0.005, 0.014)
        d, e = np.array((math.cos(a), math.sin(a), 0)) * long / 2, np.array((-math.sin(a), math.cos(a), 0)) * wide / 2
        m.face([at - d - e, at + d - e, at + d + e, at - d + e], (0, 0, 1), DARKWOOD, (150, 120, 100), light=0.8)
m.solid((19.75, SOUTH, 0), (20.65, 5.75, 1.0))              # the plant of the game has no collision of its own
m.make()

def W(*q):
    return p.world(q)[0]


# ---- things of the game
items = sets.Set(p, 'things', (0, 0, FLOOR), -90, 2)


def stand(number, x, y, z=0.0, spin=0, solid=False, height=None):
    thing = items.game(number, x, y, z, spin)
    if solid:
        items.solid_game(thing, x, y, height)
    return thing


stand(1703, 21.02, 12.29, solid=True)                      # the couch of the waiting corner, facing south
for y in (8.35, 9.35, 10.35):
    stand(2120, WEST + 0.37, y, spin=180, solid=True)      # wooden chairs along the west wall
for x, spin in ((GAME[0] - 0.68, 180), (GAME[0] + 0.68, 0)):  # the two chairs at the draughts
    stand(2120, x, GAME[1], spin=spin, solid=True)
stand(2855, 22.66, 12.50, 0.53, 20)                        # magazines
stand(2852, 22.90, 12.36, 0.53, -35)
stand(1518, WEST + 0.30, NORTH - 0.30, 2.20, 45)           # the television
stand(1736, WEST + 0.33, 9.35, 1.95, 90)                   # a stag's head
# The trailing plants of the game's barber. As a model of our own they are seen from far, not only from 30 m.
plant = p.model(stand(2345, 23.6, SOUTH + 0.24, 2.42))
p.room.append(scene.Thing(plant.name, plant.archive, plant.position + W(26.1, 0, 0) - W(23.6, 0, 0), plant.rows, plant.parts, plant.collision,
                          plant.number))
stand(2103, 27.05, SOUTH + 0.22, 0.92, 180)                # the radio
music.add(p, 'radio', (27.05, SOUTH + 0.40, FLOOR + 1.15), 'K-DST', hours=(8, 19), volume=0.4, reach=12)
stand(1514, 22.15, SOUTH + 0.22, 0.92, 0)                  # the till, its keys towards the room
for number, x, y in ((2749, 23.75, 0.14), (2752, 23.88, 0.22), (2751, 23.64, 0.25), (2749, 25.35, 0.16), (2751, 25.12, 0.24),
                     (2752, 26.35, 0.15)):
    stand(number, x, SOUTH + y, 0.92, 180)
stand(2523, 28.35, SOUTH + 0.23, spin=180, solid=True)     # the basin where hair is washed, with its taps
stand(2712, 29.08, 5.05, spin=90)                          # mop and bucket
stand(2713, 29.02, 5.55, solid=True)
stand(2241, 20.20, 5.30)                       # a plant in the south west corner

sets.drinks_machine(p, (27.70, NORTH, FLOOR), 270, kinds=('sprunk',), waste_bin=False, seed=3)
sets.ceiling_lamps(p, (24.5, 8.8, FLOOR), 270, ceiling=HIGH, columns=2, rows=2, spacing=(4.6, 3.4), style='shade', colour=(150, 185, 150),
                   seed=4)
# ---- windows in the holes of the building
shades = sets.Set(p, 'shades', (0, 0, FLOOR), -90, 7)
blind = shades.mesh
WOOD_FRAME = (112, 74, 48)
sets.window(p, (EAST, sum(EAST_WINDOW) / 2, FLOOR), 180, width=EAST_WINDOW[1] - EAST_WINDOW[0], sill=SILL, height=HEAD - SILL,
            wall=OUTER_EAST - EAST, panes=3, frame=WOOD_FRAME, drapes=None, seed=5)
sets.window(p, (sum(NORTH_WINDOW) / 2, NORTH, FLOOR), 270, width=NORTH_WINDOW[1] - NORTH_WINDOW[0], sill=SILL, height=HEAD - SILL,
            wall=OUTER_NORTH - NORTH, panes=3, frame=WOOD_FRAME, drapes=None, seed=6)
# pull shades, a little way down
SHADE = (196, 184, 140)
for low, high in (((EAST - 0.05, EAST_WINDOW[0] - 0.04, 2.15), (EAST - 0.035, EAST_WINDOW[1] + 0.04, HEAD + 0.05)),
                  ((NORTH_WINDOW[0] - 0.04, NORTH - 0.05, 2.15), (NORTH_WINDOW[1] + 0.04, NORTH - 0.035, HEAD + 0.05))):
    blind.box(low, high, PLASTER, SHADE)
    blind.box((low[0] - 0.005, low[1] - 0.005, 2.11), (high[0] + 0.005, high[1] + 0.005, 2.15), DARKWOOD, (215, 170, 130))
blind.make()

# ---- the building: the painted windows and the black box behind the old door go, and its collision leaves the room free
parts = []
for q in building.parts:
    def painted(i, q=q):
        v = q.v[q.t[i]]
        return q.texture(i) in ('sw_wind04', 'black16') and v[:, 0].min() > 19.5 and v[:, 1].min() > 4.6

    parts.append(cut.part(q, (19.5, 4.6, -3.9), (29.6, 13.0, -0.2), only=painted))
solid = building.collision
for low, high in (((WEST, SOUTH, FLOOR + 0.02), (EAST, NORTH, CEILING + 0.05)),
                  ((EAST - 0.1, DOOR[0], FLOOR + 0.02), (OUTER_EAST + 0.05, DOOR[1], FLOOR + DOOR_HEAD)),
                  ((EAST - 0.01, EAST_WINDOW[0], FLOOR + SILL), (OUTER_EAST + 0.05, EAST_WINDOW[1], FLOOR + HEAD)),
                  ((NORTH_WINDOW[0], NORTH - 0.01, FLOOR + SILL), (NORTH_WINDOW[1], OUTER_NORTH + 0.05, FLOOR + HEAD))):
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

# ---- the door, and Open San Andreas
p.explain('the front of plant_pot_23', 'a trailing plant on the shelf over the mirrors, as in the game. Nobody uses its front')
p.remove_door('BARBER2', 672.355, -496.834)
p.swap_door('gen_doorext03', 'shop_tall')
p.opening((EAST, WAY[0], FLOOR), (OUTER_EAST, WAY[1], FLOOR + DOOR_HEAD), 0)
p.street = p.world((31.0, 11.2, -3.0))[0]

lo, hi = p.box()
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(lo - (0, 0, 1)), *(hi + (0, 0, 1)))
p.ini = shop.zone(box, INSIDE_DOOR) + '''
[Indoor.BarberDillimore]
Box=%s
Name=BARBER2
Street=1
Sky=4
Windows=1
''' % box

# The people who are inside already: (model, local point, local direction of looking, animation).
sitter, looks_to = shop.customer(SECOND_CHAIR)
PEOPLE = [(158, (20.70, 12.20), (0, -1), 'INT_OFFICE, OFF_Sit_Read'),            # on the couch, reading
          (159, (20.05, 9.35), (1, 0), 'INT_OFFICE, OFF_Sit_Bored_Loop'),        # on a chair, waiting
          (202, tuple(sitter[:2]), tuple(looks_to[:2]), 'HAIRCUTS, BRB_SIT_LOOP')]  # in the second chair
p.ini += '''
[Crowd.BarberDillimore]
Center=%.2f,%.2f,%.2f
''' % tuple(p.world((24.5, 8.8, FLOOR + 1.0))[0])
for n, (model, (x, y), (dx, dy), animation) in enumerate(PEOPLE, 1):
    at = p.world((x, y, FLOOR + 1.0))[0]
    ahead = p.world((x + dx, y + dy, FLOOR + 1.0))[0] - at
    p.ini += 'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (n, model, *at, math.degrees(math.atan2(-ahead[0], ahead[1])) % 360, n,
                                                              animation)

# ---- what must work
F = FLOOR + 0.1
p.goals = {name: p.world((x, y, F + 0.9))[0] for name, (x, y) in {
    'inside the door': (28.4, 11.2), 'behind the chair': (22.6, 8.4), 'before the couch': (21.2, 11.2), 'the basin': (28.3, 5.9),
    'the drinks machine': (27.7, 11.2), 'between the chairs': (24.9, 7.0)}.items()}
EYES = [p.world((x, y, FLOOR + 1.65))[0] for x, y in ((28.6, 11.2), (24.8, 9.4), (20.6, 6.0), (27.8, 6.4), (22.0, 10.8), (25.5, 11.8),
                                                      (28.6, 8.2))]
# The road model at the side of the building has its origin far away. The walk check needs it.
p.context += [t for t in scene.around(*p.street[:2], 110) if t.parts and t.name != 'gen_doorext03' and t.name not in {c.name for c in p.context}
              and np.min(np.linalg.norm(np.vstack([t.world(q.v) for q in t.parts])[:, :2] - p.street[:2], axis=1)) < 8]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)


def I(x, y, height):
    return W(x, y, FLOOR + height)


def outside():
    near = {(t.name, tuple(t.position.round(1))) for t in p.context}
    return [t for t in scene.around(p.building.position[0] + 26, p.building.position[1] + 9, 140)
            if (t.name, tuple(t.position.round(1))) not in near
            and t.name not in (p.building.name, 'gen_doorext03')]


def sheet(name, shots, size, columns, things, fov=75):
    image = Image.new('RGB', (size[0] * columns, size[1] * ((len(shots) + columns - 1) // columns)))
    for i, shot in enumerate(shots):
        eye, target, more = shot if len(shot) == 3 else (*shot, {})
        image.paste(scene.picture(things, eye, target, size, more.pop('fov', fov), **more), (size[0] * (i % columns), size[1] * (i // columns)))
    os.makedirs(OUT, exist_ok=True)
    image.save(os.path.join(OUT, name))


def progress():
    sheet('progress.png', [(W(40.0, 17.0, -1.6), W(28.0, 9.5, -2.2), {'fov': 62}), (I(28.9, 11.6, 1.85), I(22.5, 6.2, 0.9)),
                           (I(27.6, 6.1, 1.8), I(20.3, 11.0, 0.9)), (I(21.0, 6.2, 1.8), I(27.5, 11.2, 0.9))], (800, 450), 2,
          p.things() + outside())


def views():
    things, height = p.things() + outside(), p.building.position[2]
    sheet('views.png', [(W(40.0, 9.5, -1.8), W(29.5, 9.5, -2.2)), (W(27.0, 23.0, -1.8), W(25.5, 12.9, -2.2)),
                        (I(28.9, 11.4, 1.7), I(22.0, 7.0, 1.0)), (I(25.0, 12.3, 1.8), I(23.6, 5.0, 1.0)),
                        (I(24.8, 6.3, 1.8), I(21.5, 12.5, 1.0)), (I(20.4, 8.0, 1.8), I(29.3, 9.0, 1.2)),
                        (W(24.5, 8.8, 14.0), W(24.5, 8.81, -3.7), {'cut': height - 1.0, 'fov': 50}),
                        (W(24.5, 8.8, 14.0), W(24.5, 8.81, -3.7), {'cut': height - 2.3, 'collision': True, 'fov': 50})], (800, 500), 2, things)
    close = []
    for y in (DOOR[0], DOOR[1]):
        close += [(W(30.9, y + 0.1, -2.3), W(29.4, y, -2.6)), (I(28.0, y - 0.1, 1.4), I(29.4, y, 1.1))]
    close += [(W(30.9, 11.2, -1.9), W(29.4, 11.2, -1.3)), (W(30.8, 11.2, -2.4), W(29.4, 11.2, -3.7)),
              (I(27.9, 11.2, 1.7), I(29.4, 11.2, 2.45)), (I(28.1, 11.2, 1.5), I(29.4, 11.2, 0.0))]
    close += [(W(31.2, EAST_WINDOW[0] - 0.3, -1.9), W(29.4, 6.7, -2.0)), (W(31.2, EAST_WINDOW[1] + 0.3, -1.9), W(29.4, 8.7, -2.0)),
              (W(NORTH_WINDOW[0] - 0.3, 14.7, -1.9), W(24.4, 12.9, -2.0)), (W(NORTH_WINDOW[1] + 0.3, 14.7, -1.9), W(26.3, 12.9, -2.0))]
    sheet('doors.png', close, (400, 400), 4, things, fov=70)


def haircut():
    """What the five cameras of BARB see, with a figure where the barber and CJ are."""
    sheet('haircut.png', shop.views(), (640, 480), 3, p.things(), fov=70)


if __name__ == '__main__':
    low, high = np.array((WEST, SOUTH, FLOOR)), np.array((EAST, NORTH, CEILING))
    if 'look' in sys.argv:
        progress()
        sys.exit()
    if 'views' in sys.argv:
        views()
        sys.exit()
    if 'haircut' in sys.argv:
        haircut()
        sys.exit()
    problems = sets.clashes(p) + shop.check(low, high, INSIDE_DOOR) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print(p.save(), 'zone:', p.zone_numbers.replace('\n', ' '))
    print('door', W(29.46, 11.2, FLOOR).round(3), 'box', box)
    progress()
