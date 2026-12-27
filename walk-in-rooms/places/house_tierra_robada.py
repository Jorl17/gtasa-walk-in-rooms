"""The house that the player can buy in Tierra Robada (property 24), as a house that people walk into. Lorna and Wes Pardee kept
forty hives of bees here. Wes died in 1990, and Lorna went on alone until the autumn of 1992, when she moved to her daughter.
The honey house is still full: the extractor, the hive boxes, the jars that nobody has bought.

One floor: a sitting room behind the porch, the middle room with their bee gear, a jar pantry, a bathroom, a farm kitchen, the
honey house and the bedroom where CJ saves and changes. The model of the building also stands in El Quebrados, so this one
gets a copy with its own number, and Open San Andreas swaps it."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import music
import pictures
import saving
import scene
import sets
import txd
from place import Place

p = Place('HouseTierraRobada', 'cxrf_savhus1_', (-1057, 1556), 19440)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'HouseTierraRobada')

# All positions are in the frame of the building, which is turned by 40 degrees. The front door and the porch are at -y.
FLOOR, CEILING = 0.42, 2.915
H = CEILING - FLOOR
# Inner faces of the outer walls. The house is an L: the main part and a wing at +x.
WEST, SOUTH, NORTH = -3.97, -8.17, 6.27
EAST_MAIN = 4.07  # the outer wall behind the kitchen, where the wing is shorter
WING_EAST, WING_NORTH = 10.41, 3.97
SPLIT = 4.07  # the wall between the main part and the wing, from here 0.1 m
FRONT_WALL = -3.40  # between the sitting room and the middle room
KITCHEN_WALL = 0.90  # between the middle room and the kitchen
BATH_WALL = -1.40  # the east wall of the bathroom and the pantry
PANTRY_WALL = -0.60
BED_WALL = -3.50  # between the bedroom and the honey house
INNER_TOP = FLOOR + 2.07
OUTER_TOP = FLOOR + 2.44  # the front door
BACK_TOP = FLOOR + 2.07
ARCH = (-0.65, 0.65)  # the two open doorways on the way from the front door to the back door
BED_DOOR = (-7.20, -6.31)  # along y
HONEY_DOOR = (1.45, 2.65)  # along y
BATH_DOOR = (-2.75, -1.86)  # along y
PANTRY_DOOR = (-0.38, 0.78)  # along y
FRONT_DOOR, BACK_DOOR = (-0.72, 0.70), (-0.445, 0.445)  # along x
UP = np.array((0.0, 0.0, 1.0))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, seed=1, amount=6):
    noise = np.random.default_rng(seed).normal(0, amount, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image) + noise, 0, 255).astype(np.uint8))


def paper(background, draw, size=(256, 256), seed=1):
    image = Image.new('RGB', size, background)
    draw(ImageDraw.Draw(image))
    return grain(image, seed)


def centred(d, width, y, text, face, fill):
    assert d.textlength(text, font=face) <= width * 0.92, text
    d.text(((width - d.textlength(text, font=face)) / 2, y), text, font=face, fill=fill)


# ---- textures
def boards():
    """Upright boards with a groove every 16 cm, painted. The colour of each wall comes from the points."""
    rnd = random.Random(5)
    a = np.full((128, 128), 232.0)
    for x in range(0, 128, 21):
        a[:, x:x + 21] += rnd.uniform(-9, 9)
        a[:, x:x + 2] -= 55
        a[:, x + 2:x + 3] += 14
    return grain(Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGB'), 5, 4)


p.texture('ar_board', boards(), plain=True)


def ceiling_boards():
    """Painted boards with soft joints, so that the ceiling stays calm."""
    a = np.full((512, 512), 236.0)
    rnd = random.Random(8)
    for x in range(0, 512, 128):
        a[:, x:x + 128] += rnd.uniform(-4, 4)
        a[:, x:x + 4] -= 16
    return grain(Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGB'), 3, 12)


def beam_wood():
    """Old wood with its grain along the picture."""
    rnd = random.Random(9)
    a = np.zeros((64, 512, 3))
    a[:] = (112, 76, 50)
    for _ in range(90):
        y, x, long = rnd.randrange(64), rnd.randrange(512), rnd.randrange(80, 420)
        a[y, np.arange(x, x + long) % 512] += rnd.uniform(-30, 16)
    return grain(Image.fromarray(a.clip(0, 255).astype(np.uint8)), 4, 13)


def wallpaper():
    """Cream paper with thin green stripes and small sprigs of clover, which repeats without a seam."""
    image = Image.new('RGB', (512, 512), (226, 214, 188))
    d = ImageDraw.Draw(image)
    for x in range(0, 512, 128):
        d.rectangle((x + 60, 0, x + 66, 511), fill=(196, 200, 170))
        for y, shift in ((40, 0), (168, 0), (296, 0), (424, 0)):
            cx, cy = x + (10 if (y // 128) % 2 else 118), y
            for ox, oy in ((-512, 0), (0, 0), (512, 0)):
                u, v = cx + ox, cy + oy
                d.line((u, v, u + 4, v + 34), fill=(130, 150, 110), width=3)
                d.ellipse((u - 2, v + 16, u + 16, v + 25), fill=(142, 162, 118))
                for i, j in ((-8, -2), (8, -2), (0, -12)):
                    d.ellipse((u + i - 8, v + j - 8, u + i + 8, v + j + 8), fill=(178, 112, 118))
    return grain(image, 4, 14)


def patchwork():
    """The quilt: squares of six cloths, with stitches."""
    rnd = random.Random(10)
    image = Image.new('RGB', (512, 512))
    d = ImageDraw.Draw(image)
    cloths = ((188, 92, 72), (216, 168, 74), (112, 136, 106), (232, 220, 192), (96, 118, 148), (170, 120, 110))
    last = None
    for x in range(0, 512, 64):
        for y in range(0, 512, 64):
            colour = rnd.choice(cloths)
            d.rectangle((x, y, x + 63, y + 63), fill=colour)
            if rnd.random() < 0.5:
                d.polygon(((x, y), (x + 63, y), (x, y + 63)), fill=rnd.choice(cloths))
            d.rectangle((x + 4, y + 4, x + 59, y + 59), outline=tuple(min(v + 26, 255) for v in colour))
    return grain(image, 6, 15)


def spines():
    """A row of books about bees, seen from the front."""
    rnd = random.Random(12)
    image = Image.new('RGB', (512, 128), (62, 42, 28))
    titles = ('THE HIVE', 'QUEENS', 'BEE DISEASES', 'WINTERING', 'HONEY PLANTS', 'WAX', 'THE SWARM', 'MITES', 'ALMANAC 1991',
              'COMB HONEY', 'BEGIN WITH BEES', 'CLOVER', 'ACCOUNTS')
    x, k = 3, 0
    while x < 500:
        wide, high = rnd.randrange(26, 42), rnd.randrange(96, 124)
        wide = min(wide, 509 - x)
        colour = rnd.choice(((132, 52, 40), (52, 84, 60), (44, 62, 96), (176, 136, 60), (102, 74, 52), (196, 180, 148)))
        d = ImageDraw.Draw(image)
        d.rectangle((x, 126 - high, x + wide - 2, 127), fill=colour)
        label = Image.new('RGB', (high - 12, wide - 8), colour)
        ImageDraw.Draw(label).text((2, (wide - 8) // 2), titles[k % len(titles)], font=font(13, 'georgiab'), anchor='lm',
                                   fill=(40, 30, 20) if sum(colour) > 420 else (238, 222, 180))
        image.paste(label.rotate(90, expand=True), (x + 3, 132 - high))
        x, k = x + wide, k + 1
    return image


p.texture('ar_canvas', grain(Image.new('RGB', (64, 64), (232, 226, 206)), 9, 11), plain=True)  # cloth and straw
for name, archive in (('mp_diner_woodwall', 'rybath'), ('ws_stationfloor', 'genintint711_1'), ('ah_curtains1', 'svcunthoose'), ('metalic_64', 'contachou1_lae2'), ('sa_wood07_128', 'ufo_bar'),
                      ('ah_bantisto', 'contachou1_lae2')):
    p.texture(name, like=(archive, name))
BOARD, FLOORBOARDS, WOOD, STEEL = 'ar_board', 'mp_diner_woodwall', 'sa_wood07_128', 'metalic_64'

# The window of the building, with the glass made see-through. The frame stays as it is.
glass_image = np.array(txd.image(building.archive, 'des_ntwnwin2', 512))
glass_image[..., 3] = 255
for x0, y0, x1, y1 in ((66, 34, 446, 240), (66, 274, 446, 480)):
    inside = glass_image[y0:y1, x0:x1]
    inside[..., 3][inside[..., :3].mean(2) < 175] = 55
p.texture('ar_pane', Image.fromarray(glass_image, 'RGBA'), plain=True)


def jar_skin(d):
    """Around a jar of honey: the glass with the honey in it and a paper label."""
    for x in range(128):
        k = 0.78 + 0.34 * math.sin(math.pi * x / 127)
        d.line((x, 0, x, 127), fill=tuple(int(v * k) for v in (205, 135, 30)))
    d.rectangle((16, 48, 112, 96), fill=(235, 224, 190), outline=(120, 80, 30), width=2)
    centred(d, 128, 54, 'PARDEE', font(19), (90, 50, 20))
    centred(d, 128, 76, 'WILD HONEY', font(12), (90, 50, 20))
    d.rectangle((40, 10, 48, 40), fill=(255, 215, 120))


for name, image in (('ar_ceiling', ceiling_boards()), ('ar_beam', beam_wood()), ('ar_paper', wallpaper()), ('ar_quilt', patchwork()),
                    ('ar_books', spines()),
                    # the screen of the changing corner is 2.5 m high and shows its texture once: the paper four times in one
                    ('ar_screen', Image.fromarray(np.tile(np.asarray(wallpaper()), (2, 2, 1))).resize((512, 512), Image.LANCZOS))):
    p.texture(name, image, plain=True)
p.texture('ar_jar', paper((0, 0, 0), jar_skin, (128, 128)))


def price_board(d):
    d.rectangle((0, 0, 255, 255), outline=(150, 115, 80), width=10)
    centred(d, 256, 26, 'HONEY', font(40, 'segoeprb'), (240, 236, 220))
    for y, text in ((92, 'pint ....... $3'), (130, 'quart ...... $5'), (168, 'comb ....... $4')):
        centred(d, 256, y, text, font(24, 'segoepr'), (235, 232, 215))
    centred(d, 256, 212, 'bring your jar back', font(18, 'segoepr'), (200, 205, 185))


p.texture('ar_prices', paper((42, 58, 46), price_board))


def sign(d):
    d.rectangle((6, 6, 505, 249), outline=(95, 60, 25), width=8)
    centred(d, 512, 30, "PARDEE'S", font(62, 'georgiab'), (95, 60, 25))
    centred(d, 512, 110, 'WILD HONEY', font(56, 'georgiab'), (175, 100, 10))
    centred(d, 512, 195, 'knock at the door', font(34, 'segoepr'), (60, 50, 40))


p.texture('ar_sign', paper((228, 214, 172), sign, (512, 256), 3))


def note(lines, colour, size, seed):
    def draw(d):
        for i, text in enumerate(lines):
            centred(d, 256, 30 + 38 * i, text, font(size, 'segoepr'), (32, 34, 70))
    return paper(colour, draw, seed=seed)


p.texture('ar_june', note(('Mum,', 'the bus leaves', 'Friday at 9.', 'Mr. Ortiz takes', 'the last hives.', 'Love, June'), (232, 228, 214), 25, 8))
p.texture('ar_joke', note(('FOR SALE:', 'the house.', 'Bees not', 'included.', 'Most of them.'), (232, 222, 150), 25, 9))
p.texture('ar_jobs', note(('MARCH  feed', 'MAY  new queens', 'JULY  take honey', 'SEPT  mites!', 'NOV  wrap hives'), (228, 224, 206), 24, 10))


def calendar(d):
    d.rectangle((0, 0, 255, 92), fill=(150, 105, 30))
    centred(d, 256, 10, 'TIERRA ROBADA', font(27), (250, 240, 205))
    centred(d, 256, 52, 'FEED & SEED  1992', font(21, 'arial'), (250, 240, 205))
    centred(d, 256, 100, 'OCTOBER', font(26), (30, 30, 30))
    for i in range(31):
        x, y = 18 + 33 * ((i + 4) % 7), 138 + 22 * ((i + 4) // 7)
        d.text((x, y), str(i + 1), font=font(15, 'arial'), fill=(40, 40, 40))
        if i == 15:
            d.ellipse((x - 5, y - 3, x + 22, y + 19), outline=(170, 40, 30), width=3)


p.texture('ar_calendar', paper((232, 228, 212), calendar))


def ribbon(d):
    d.rectangle((0, 0, 127, 255), fill=(226, 218, 196))
    d.polygon([(40, 80), (64, 90), (46, 240), (36, 215), (20, 232)], fill=(35, 60, 150))
    d.polygon([(88, 80), (64, 90), (82, 240), (92, 215), (108, 232)], fill=(30, 50, 135))
    for i in range(18):
        a = i * math.pi / 9
        d.ellipse((64 + 40 * math.cos(a) - 14, 64 + 40 * math.sin(a) - 14, 64 + 40 * math.cos(a) + 14, 64 + 40 * math.sin(a) + 14),
                  fill=(40, 70, 170))
    d.ellipse((28, 28, 100, 100), fill=(236, 205, 100))
    centred(d, 128, 40, '1st', font(30), (40, 40, 90))
    centred(d, 128, 74, "FAIR '87", font(12), (40, 40, 90))


p.texture('ar_ribbon', paper((226, 218, 196), ribbon, (128, 256)))

LOW, HIGH, SIZE = (-2400, 500), (-400, 2500), (512, 512)
hives = pictures.state_map(LOW, HIGH, SIZE)
pen = ImageDraw.Draw(hives)
rnd = random.Random(4)
for name, x, y, count in (('HOME 12', -1051, 1550, 12), ('DAM 10', -780, 1980, 10), ('ORCHARD 8', -1500, 1900, 8),
                          ('RIVER 10', -1750, 1300, 10)):
    u, v = pictures.on_map(x, y, LOW, HIGH, SIZE)
    pen.ellipse((u - 13, v - 13, u + 13, v + 13), outline=(235, 190, 30), width=6)
    pen.rectangle((u - 52, v + 16, u + 52, v + 40), fill=(235, 226, 196))
    pen.text((u - pen.textlength(name, font=font(17)) / 2, v + 18), name, font=font(17), fill=(60, 30, 10))
p.texture('ar_hivemap', hives, plain=True)


def photo(name, eye_at, target):
    saved = os.path.join(OUT, name + '.png')
    if not os.path.exists(saved):
        os.makedirs(OUT, exist_ok=True)
        pictures.photo(eye_at, target, (384, 288), radius=260, fov=55, old=name.startswith('old')).save(saved)
    return Image.open(saved).convert('RGB')


# ---- the walls, floor and ceiling: one set in the frame of the building, z over the floor
shell = sets.Set(p, 'shell', (0, 0, FLOOR), -90, 1)
s = shell.mesh
shell_boxes = []
CREAM, SAGE, BUTTER, COMB, PINK, WHITISH, LID = ((244, 234, 206), (170, 186, 150), (244, 214, 132), (232, 200, 140), (230, 206, 196),
                                                (225, 228, 228), (228, 222, 206))


def wall(axis, at, a, b, facing, colour, texture=BOARD, holes=(), tile=1.0):
    """One face of a wall: it lies at `at` along `axis` (0 = x, 1 = y), runs from a to b and looks to `facing` (+1 or -1).
    holes: (from, to, low, high), with low and high over the floor."""
    point = lambda t, z: (at, t, z) if axis == 0 else (t, at, z)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    stops = sorted({a, b} | {x for h in holes for x in h[:2] if a < x < b})
    for t0, t1 in zip(stops, stops[1:]):
        inside = [h for h in holes if h[0] < (t0 + t1) / 2 < h[1]]
        spans = [(0.0, H)]
        for h in inside:
            spans = [q for z0, z1 in spans for q in ((z0, min(z1, h[2])), (max(z0, h[3]), z1)) if q[1] - q[0] > 0.004]
        for z0, z1 in spans:
            s.face([point(t0, z0), point(t1, z0), point(t1, z1), point(t0, z1)], normal, texture, colour, tile)
            if z0 == 0.0:  # a skirting board
                off = lambda q: tuple(np.add(q, np.multiply(normal, 0.012)))
                s.face([off(point(t0, 0)), off(point(t1, 0)), off(point(t1, 0.11)), off(point(t0, 0.11))], normal, WOOD, (170, 130, 95))


def partition(axis, at, a, b, low, high, holes=()):
    """An inner wall 0.1 m thick from `at`. low, high: (colour, texture) of the face on the low and on the high side."""
    for face, side, (colour, texture) in ((at, -1, low), (at + 0.1, 1, high)):
        wall(axis, face, a, b, side, colour, texture, [(h0, h1, 0, top - FLOOR) for h0, h1, top in holes])
    stops = [a, *(x for h in holes for x in h[:2]), b]
    box = lambda t0, t1, z0, z1: ((at, t0, z0), (at + 0.1, t1, z1)) if axis == 0 else ((t0, at, z0), (t1, at + 0.1, z1))
    for t0, t1 in zip(stops[0::2], stops[1::2]):
        s.solid(*box(t0, t1, 0, H))
    for t0, t1, top in holes:
        z = top - FLOOR
        s.solid(*box(t0, t1, z, H))
        swap = (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))
        for value, side in ((t0, 1), (t1, -1)):
            s.face([swap(q) for q in ((at, value, 0), (at + 0.1, value, 0), (at + 0.1, value, z), (at, value, z))],
                   swap((0, side, 0)), WOOD, (190, 160, 120))
        s.face([swap(q) for q in ((at, t0, z), (at + 0.1, t0, z), (at + 0.1, t1, z), (at, t1, z))], (0, 0, -1), WOOD, (190, 160, 120))
        for x0, x1 in ((at - 0.015, at), (at + 0.1, at + 0.115)):
            for y0, y1, z0, z1 in ((t0 - 0.07, t0, 0, z + 0.07), (t1, t1 + 0.07, 0, z + 0.07), (t0, t1, z, z + 0.07)):
                skip = ('x' if x0 > at else 'X') if axis == 0 else ('y' if x0 > at else 'Y')
                low_, high_ = (swap((x0, y0, z0)), swap((x1, y1, z1)))
                s.box(low_, high_, WOOD, (190, 160, 120), skip=skip)


# The painted windows of the building: axis of the wall, glass, inner face of our wall, (from, to), the heights over the floor.
WINDOWS = ((0, -4.05, WEST, (1.69, 3.37), (1.92, 2.90)),
           (1, -8.25, SOUTH, (6.54, 8.30), (1.63, 2.90)),
           (0, 10.49, WING_EAST, (-5.67, -4.12), (1.99, 2.90)),
           (1, 6.33, NORTH, (1.49, 2.97), (1.57, 2.90)))
TOP = CEILING - 0.015
hole = lambda i: (*WINDOWS[i][3], WINDOWS[i][4][0] - FLOOR, TOP - FLOOR)
P = lambda colour, texture=BOARD: (colour, texture)

# sitting room
wall(0, WEST, SOUTH, FRONT_WALL, 1, SAGE)
wall(1, SOUTH, WEST, SPLIT, 1, SAGE, holes=[(*FRONT_DOOR, 0, OUTER_TOP - FLOOR)])
partition(1, FRONT_WALL, WEST, SPLIT, P(SAGE), P(CREAM), [(*ARCH, INNER_TOP)])
# the wall between the two parts of the house, seen from the main part and from the wing
for a, b, low in ((SOUTH, FRONT_WALL, SAGE), (FRONT_WALL + 0.1, KITCHEN_WALL, CREAM), (KITCHEN_WALL + 0.1, WING_NORTH, BUTTER)):
    wall(0, SPLIT, a, b, -1, low, holes=[(*BED_DOOR, 0, INNER_TOP - FLOOR), (*HONEY_DOOR, 0, INNER_TOP - FLOOR)])
wall(0, SPLIT + 0.1, SOUTH, BED_WALL, 1, (255, 255, 255), 'ar_paper', [(*BED_DOOR, 0, INNER_TOP - FLOOR)])
wall(0, SPLIT + 0.1, BED_WALL + 0.1, WING_NORTH, 1, COMB, holes=[(*HONEY_DOOR, 0, INNER_TOP - FLOOR)])
for y0, y1, top in ((*BED_DOOR, INNER_TOP), (*HONEY_DOOR, INNER_TOP)):
    for value, side in ((y0, 1), (y1, -1)):
        s.face([(SPLIT, value, 0), (SPLIT + 0.1, value, 0), (SPLIT + 0.1, value, top - FLOOR), (SPLIT, value, top - FLOOR)],
               (0, side, 0), WOOD, (190, 160, 120))
    z = top - FLOOR
    s.face([(SPLIT, y0, z), (SPLIT + 0.1, y0, z), (SPLIT + 0.1, y1, z), (SPLIT, y1, z)], (0, 0, -1), WOOD, (190, 160, 120))
    for x0, x1, skip in ((SPLIT - 0.015, SPLIT, 'X'), (SPLIT + 0.1, SPLIT + 0.115, 'x')):
        for q0, q1, z0, z1 in ((y0 - 0.07, y0, 0, z + 0.07), (y1, y1 + 0.07, 0, z + 0.07), (y0, y1, z, z + 0.07)):
            s.box((x0, q0, z0), (x1, q1, z1), WOOD, (190, 160, 120), skip=skip)
stops = [SOUTH, *BED_DOOR, *HONEY_DOOR, WING_NORTH]
for a, b in zip(stops[0::2], stops[1::2]):
    s.solid((SPLIT, a, 0), (SPLIT + 0.1, b, H))
for a, b in (BED_DOOR, HONEY_DOOR):
    s.solid((SPLIT, a, INNER_TOP - FLOOR), (SPLIT + 0.1, b, H))
# middle room, bathroom and pantry
partition(0, BATH_WALL, FRONT_WALL + 0.1, KITCHEN_WALL, P(WHITISH), P(CREAM),
          [(*BATH_DOOR, INNER_TOP), (*PANTRY_DOOR, INNER_TOP)])
partition(1, PANTRY_WALL, WEST, BATH_WALL, P(WHITISH), P(CREAM))
wall(1, FRONT_WALL + 0.1, WEST, BATH_WALL, 1, WHITISH)
wall(0, WEST, FRONT_WALL + 0.1, PANTRY_WALL, 1, WHITISH)
wall(0, WEST, PANTRY_WALL + 0.1, KITCHEN_WALL, 1, CREAM)
partition(1, KITCHEN_WALL, WEST, SPLIT, P(CREAM), P(BUTTER), [(*ARCH, INNER_TOP)])
# kitchen
wall(0, WEST, KITCHEN_WALL + 0.1, NORTH, 1, BUTTER, holes=[hole(0)])
wall(1, NORTH, WEST, EAST_MAIN, -1, BUTTER, holes=[(*BACK_DOOR, 0, BACK_TOP - FLOOR), hole(3)])
wall(0, EAST_MAIN, WING_NORTH, NORTH, -1, BUTTER)
# honey house
wall(1, BED_WALL + 0.1, SPLIT + 0.1, WING_EAST, 1, COMB)
wall(0, WING_EAST, BED_WALL + 0.1, WING_NORTH, -1, COMB)
wall(1, WING_NORTH, SPLIT, WING_EAST, -1, COMB)
# bedroom
partition_colour = P((255, 255, 255), 'ar_paper')
wall(1, BED_WALL, SPLIT + 0.1, WING_EAST, -1, (255, 255, 255), 'ar_paper')
s.solid((SPLIT + 0.1, BED_WALL, 0), (WING_EAST, BED_WALL + 0.1, H))
wall(0, WING_EAST, SOUTH, BED_WALL, -1, (255, 255, 255), 'ar_paper', [hole(2)])
wall(1, SOUTH, SPLIT + 0.1, WING_EAST, 1, (255, 255, 255), 'ar_paper', [hole(1)])


def plane(x0, y0, x1, y1, z, texture, tile, up, colour=(255, 255, 255)):
    for x in np.arange(x0, x1 - 1e-6, 2.4):
        for y in np.arange(y0, y1 - 1e-6, 2.4):
            x2, y2 = min(x + 2.4, x1), min(y + 2.4, y1)
            s.face([(x, y, z), (x2, y, z), (x2, y2, z), (x, y2, z)], (0, 0, up), texture, colour, tile)


plane(WEST, SOUTH, SPLIT + 0.1, FRONT_WALL + 0.1, 0, FLOORBOARDS, 2.0, 1)
plane(BATH_WALL, FRONT_WALL + 0.1, SPLIT + 0.1, KITCHEN_WALL + 0.1, 0, FLOORBOARDS, 2.0, 1, (200, 190, 180))
plane(WEST, FRONT_WALL + 0.1, BATH_WALL, PANTRY_WALL, 0, 'ws_stationfloor', 1.2, 1, (230, 220, 200))
plane(WEST, PANTRY_WALL, BATH_WALL, KITCHEN_WALL + 0.1, 0, FLOORBOARDS, 2.0, 1, (200, 190, 180))
plane(WEST, KITCHEN_WALL + 0.1, SPLIT + 0.1, NORTH, 0, FLOORBOARDS, 2.0, 1)
plane(SPLIT + 0.1, SOUTH, WING_EAST, BED_WALL + 0.1, 0, FLOORBOARDS, 2.0, 1, (225, 205, 190))
plane(SPLIT + 0.1, BED_WALL + 0.1, WING_EAST, WING_NORTH, 0, 'ws_stationfloor', 1.6, 1)
plane(WEST, SOUTH, SPLIT + 0.1, NORTH, H, 'ar_ceiling', 1.2, -1, (226, 212, 186))
plane(SPLIT + 0.1, SOUTH, WING_EAST, WING_NORTH, H, 'ar_ceiling', 1.2, -1, (226, 212, 186))
# beams under the ceiling: one length of wood along each
for x0, x1, ys in ((WEST, SPLIT, (-5.8, 3.6)), (SPLIT + 0.1, WING_EAST, (-1.0, 1.6))):
    for y in ys:
        low, high, long = H - 0.12, H, (x1 - x0) / 2.4
        for corners, normal in ((((x0, y - 0.07, low), (x1, y - 0.07, low), (x1, y + 0.07, low), (x0, y + 0.07, low)), (0, 0, -1)),
                                (((x0, y - 0.07, low), (x1, y - 0.07, low), (x1, y - 0.07, high), (x0, y - 0.07, high)), (0, -1, 0)),
                                (((x0, y + 0.07, low), (x1, y + 0.07, low), (x1, y + 0.07, high), (x0, y + 0.07, high)), (0, 1, 0))):
            s.face(corners, normal, 'ar_beam', uv=[(0, 0), (long, 0), (long, 1), (0, 1)], light=0.95)
# the thresholds of the doors to the outside
for (x0, x1), y0, y1 in ((FRONT_DOOR, -8.39, SOUTH), (BACK_DOOR, NORTH, 6.47)):
    s.face([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], (0, 0, 1), WOOD, (170, 135, 100))

# ---- the windows: the wooden lining from our wall to the glass, and the pane itself with the frame of the building
panes = sets.Set(p, 'panes', (0, 0, FLOOR), -90, 2)
for i, (axis, glass_at, inner, (a, b), (z0, z1)) in enumerate(WINDOWS):
    swap = (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))
    low_z, high_z = z0 - FLOOR, TOP - FLOOR
    end = glass_at + (-0.02 if inner > glass_at else 0.02)  # a little past the glass, so that no slot is left beside it
    for value, side in ((a, 1), (b, -1)):
        s.face([swap(q) for q in ((inner, value, low_z), (end, value, low_z), (end, value, high_z), (inner, value, high_z))],
               swap((0, side, 0)), WOOD, (225, 215, 195))
    for z, side in ((low_z, 1), (high_z, -1)):
        s.face([swap(q) for q in ((inner, a, z), (end, a, z), (end, b, z), (inner, b, z))], (0, 0, side), WOOD,
               (225, 215, 195))
    # a sill board and a casing around the hole
    out = 1 if inner > glass_at else -1
    x0, x1 = sorted((inner, inner + 0.05 * out))
    s.box(swap((x0, a - 0.08, low_z - 0.04)), swap((x1, b + 0.08, low_z)), WOOD, (230, 222, 205))
    x0, x1 = sorted((inner, inner + 0.015 * out))
    for q0, q1 in ((a - 0.07, a), (b, b + 0.07)):
        s.box(swap((x0, q0, low_z)), swap((x1, q1, high_z)), WOOD, (230, 222, 205))
for q in building.parts:
    for j in range(len(q.t)):
        if q.texture(j) == 'des_ntwnwin2':
            corners = q.v[q.t[j]] - (0, 0, FLOOR)
            normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
            panes.mesh.face(corners, normal, 'ar_pane', uv=q.uv[q.t[j]], light=1.1)
            panes.mesh.face(corners[::-1], -normal, 'ar_pane', uv=q.uv[q.t[j]][::-1], light=1.1)
for axis, glass_at, inner, (a, b), (z0, z1) in WINDOWS:
    low, high = sorted((glass_at - 0.02, glass_at + 0.02))
    panes.mesh.solid(*(((low, a, z0 - FLOOR), (high, b, z1 - FLOOR)) if axis == 0 else
                       ((a, low, z0 - FLOOR), (b, high, z1 - FLOOR))))
s.make()
panes.mesh.make(glass=True)

# ---- the things of the Pardees. x and y are those of the building, z is over the floor.
things = sets.Set(p, 'things', (0, 0, FLOOR), -90, 7)
m = things.mesh


def lean(mesh):
    """Leaves out the faces that nobody can see, so that the room stays within its triangles: the underside of everything below
    the eyes, the top of everything above them, and the end of an upright bar that stands on something."""
    box, rod = mesh.box, mesh.rod

    def lean_box(low, high, *args, skip='', **options):
        hidden = 'z' if low[2] < 1.45 else 'Z' if high[2] > 1.75 else ''
        box(low, high, *args, skip=skip + hidden, **options)

    def lean_rod(start, end, radius, texture=sets.STEEL, colour=(255, 255, 255), sides=8, caps=True, end_radius=None, inside=False):
        a, b = np.asarray(start, float), np.asarray(end, float)
        sides = min(sides, 4) if radius < 0.03 else min(sides, 6) if radius < 0.075 else min(sides, 8) if radius < 0.2 else sides
        upright = caps and b[2] > a[2] and np.linalg.norm((b - a)[:2]) < 0.01
        rod(a, b, radius, texture, colour, sides, caps and not upright, end_radius, inside)
        if upright and b[2] < 1.75:
            far = radius if end_radius is None else end_radius
            turns = np.arange(sides) * 2 * math.pi / sides
            mesh.face([b + (far * math.cos(t), far * math.sin(t), 0) for t in turns], (0, 0, 1), texture, colour, 0.5)

    mesh.box, mesh.rod = lean_box, lean_rod


lean(m)
WHITE_PAINT = (238, 236, 226)


def board(centre, facing, width, height, texture, light=1.2):
    """All of a texture on an upright rectangle. facing: the direction it looks, in degrees, 0 is +x."""
    n = np.array((math.cos(math.radians(facing)), math.sin(math.radians(facing)), 0.0))
    across = np.cross(UP, n)
    c = [np.asarray(centre) + across * width / 2 * i + UP * height / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(c, n, texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=light)


def lying(x, y, z, width, depth, texture, turned=0.0):
    """A sheet that lies flat, with its top towards +y, turned counter-clockwise."""
    a = math.radians(turned)
    u, v = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    c = np.array((x, y, z))
    q = [c + u * width / 2 * i + v * depth / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(q, (0, 0, 1), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.1)


def jar(x, y, z, front, size=1.0, shelf=False):
    """A jar of honey, 9 cm wide and 13 cm high, with its label towards `front` (degrees). shelf=True: only what one sees of a jar
    that stands against a wall."""
    r, high = 0.045 * size, 0.12 * size
    angles = math.radians(front) + np.arange(7) * math.pi / 3 - math.pi / 6
    for k in (5, 0, 1) if shelf else range(6):
        a0, a1 = angles[k], angles[k + 1]
        corners = [(x + r * math.cos(a), y + r * math.sin(a), z + h) for a, h in ((a0, 0), (a1, 0), (a1, high), (a0, high))]
        u0, u1 = (0.12, 0.88) if k == 0 else (0.0, 0.12) if k % 2 else (0.88, 1.0)
        m.face(corners, (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0), 'ar_jar', uv=[(u0, 1), (u1, 1), (u1, 0), (u0, 0)],
               light=1.15)
    if shelf and z > 1.3:
        return
    m.face([(x + 0.9 * r * math.cos(a), y + 0.9 * r * math.sin(a), z + high + 0.001) for a in angles[:6]], (0, 0, 1), STEEL,
           (215, 180, 110))


def table(x0, y0, x1, y1, height, colour=(255, 255, 255), legs=(120, 90, 70), solid=True):
    m.box((x0, y0, height - 0.04), (x1, y1, height), WOOD, colour, 1.0)
    for x in (x0 + 0.05, x1 - 0.11):
        for y in (y0 + 0.05, y1 - 0.11):
            m.box((x, y, 0), (x + 0.06, y + 0.06, height - 0.04), WOOD, legs, skip='zZ')
    if solid:
        m.solid((x0, y0, 0), (x1, y1, height))


def hive(x, y, z, turned=False, colour=WHITE_PAINT):
    """One box of a beehive, 50 x 41 x 24 cm, with a hand hold on its long sides."""
    w, d = (0.41, 0.50) if turned else (0.50, 0.41)
    m.box((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + 0.235), BOARD, colour, 0.8)
    if turned:  # the hand hold on the side that looks into the room, to -x
        u = x - w / 2 - 0.004
        m.face([(u, y - 0.08, z + 0.13), (u, y + 0.08, z + 0.13), (u, y + 0.08, z + 0.165), (u, y - 0.08, z + 0.165)], (-1, 0, 0),
               WOOD, (90, 70, 55))
    else:
        v = y - d / 2 - 0.004
        m.face([(x - 0.08, v, z + 0.13), (x + 0.08, v, z + 0.13), (x + 0.08, v, z + 0.165), (x - 0.08, v, z + 0.165)], (0, -1, 0),
               WOOD, (90, 70, 55))


def stack(x, y, count, turned=False, seed=0, lid=True):
    rnd = random.Random(seed)
    for k in range(count):
        colour = rnd.choice((WHITE_PAINT, WHITE_PAINT, (226, 220, 196), (178, 196, 190), (232, 206, 130)))
        hive(x + rnd.uniform(-0.015, 0.015), y + rnd.uniform(-0.015, 0.015), 0.08 + 0.24 * k, turned, colour)
    w, d = (0.45, 0.54) if turned else (0.54, 0.45)
    m.box((x - w / 2, y - d / 2, 0.0), (x + w / 2, y + d / 2, 0.08), WOOD, (110, 85, 65))
    if lid:
        top = 0.08 + 0.24 * count
        m.box((x - w / 2, y - d / 2, top), (x + w / 2, y + d / 2, top + 0.05), STEEL, (185, 188, 190))
    m.solid((x - w / 2, y - d / 2, 0), (x + w / 2, y + d / 2, 0.13 + 0.24 * count))


def veil_hat(x, y, z, facing):
    """A straw hat hung flat on the wall that looks to `facing`, with its black veil below it."""
    n = np.array((math.cos(math.radians(facing)), math.sin(math.radians(facing)), 0))
    u = np.cross(UP, n)
    c = np.array((x, y, z + 0.06))
    m.rod(c + n * 0.03, c + n * 0.05, 0.2, 'ar_canvas', (240, 205, 120), sides=10)
    m.rod(c + n * 0.05, c + n * 0.14, 0.1, 'ar_canvas', (205, 165, 90), sides=10, end_radius=0.075)
    m.face([c + n * 0.025 + u * a + (0, 0, h) for a, h in ((-0.19, -0.04), (0.19, -0.04), (0.14, -0.36), (-0.14, -0.36))], n, STEEL,
           (50, 52, 50), 0.5)


def suit(x, y, facing, colour=(205, 188, 148)):
    """A white bee suit on a peg, flat against a wall that looks to `facing`."""
    n = np.array((math.cos(math.radians(facing)), math.sin(math.radians(facing)), 0))
    u = np.cross(UP, n)
    c = np.array((x, y, 0.0)) + n * 0.07
    part = lambda a, z0, b, z1, w0, w1, deep=0.045: m.face(
        [c + u * (a - w0) + (0, 0, z0) + n * deep, c + u * (a + w0) + (0, 0, z0) + n * deep, c + u * (b + w1) + (0, 0, z1) + n * deep,
         c + u * (b - w1) + (0, 0, z1) + n * deep], n, 'ar_canvas', colour, 0.9)
    part(-0.09, 0.42, -0.07, 1.06, 0.07, 0.09)
    part(0.09, 0.42, 0.07, 1.06, 0.07, 0.09)
    part(0.0, 1.06, 0.0, 1.62, 0.19, 0.23, 0.05)
    part(-0.3, 0.98, -0.2, 1.6, 0.05, 0.07, 0.035)
    part(0.3, 0.98, 0.2, 1.6, 0.05, 0.07, 0.035)
    m.rod(np.array((x, y, 1.72)), np.array((x, y, 1.72)) + n * 0.11, 0.012, WOOD, sides=4)
    m.rod(c + (0, 0, 1.62) + n * 0.04, c + (0, 0, 1.72) + n * 0.02, 0.009, STEEL, sides=4)


def smoker(x, y, z):
    """The can with a spout and bellows that calms the bees."""
    m.rod((x, y, z), (x, y, z + 0.2), 0.055, STEEL, (165, 165, 170), sides=10)
    m.rod((x, y, z + 0.2), (x + 0.07, y, z + 0.28), 0.05, STEEL, (165, 165, 170), sides=8, end_radius=0.018)
    m.box((x - 0.14, y - 0.05, z + 0.02), (x - 0.06, y + 0.05, z + 0.18), WOOD, (170, 110, 70))


def frame_(x, y, z, along_x=True, comb=True):
    """A wooden frame of a hive, 45 x 20 cm, full of wax."""
    u = np.array((1.0, 0, 0)) if along_x else np.array((0, 1.0, 0))
    v = np.array((0, 1.0, 0)) if along_x else np.array((1.0, 0, 0))
    c = np.array((x, y, z))
    box = lambda a0, a1, z0, z1, t, colour: m.box(np.minimum(c + u * a0 - v * t + (0, 0, z0), c + u * a1 + v * t + (0, 0, z1)),
                                                  np.maximum(c + u * a0 - v * t + (0, 0, z0), c + u * a1 + v * t + (0, 0, z1)),
                                                  WOOD, colour, skip='z')
    box(-0.23, 0.23, 0.2, 0.22, 0.014, (220, 185, 130))
    if comb:
        box(-0.21, 0.21, 0.02, 0.2, 0.007, (255, 185, 60))


def pipe(points, radius, colour, sides=6):
    for a, b in zip(points, points[1:]):
        m.rod(a, b, radius, STEEL, colour, sides=sides, caps=False)


def mug(x, y, z, colour=(90, 130, 160)):
    m.rod((x, y, z), (x, y, z + 0.095), 0.042, STEEL, colour, sides=8)


# -- the sitting room: a heater, their photos, Lorna's desk with the hive book, and Wes's fair ribbons
# a wood box and the low heater against the west wall
m.box((WEST, -7.9, 0), (WEST + 0.5, -7.2, 0.45), WOOD, (170, 125, 85), solid=True)
for k in range(5):
    m.rod((WEST + 0.06, -7.82 + 0.13 * k, 0.51), (WEST + 0.44, -7.82 + 0.13 * k, 0.51), 0.055, WOOD, (150, 105, 75), sides=6)
# the desk against the wall to the middle room
D = FRONT_WALL
table(1.55, D - 0.66, 3.05, D, 0.76, (235, 200, 165))
m.box((2.62, D - 0.6, 0.3), (3.0, D - 0.03, 0.72), WOOD, (215, 180, 145))
for z in (0.42, 0.6):
    m.box((2.77, D - 0.615, z), (2.85, D - 0.6, z + 0.025), STEEL, (210, 180, 90))
m.box((1.93, D - 0.5, 0.76), (2.41, D - 0.2, 0.785), WOOD, (120, 60, 45))
lying(2.17, D - 0.35, 0.788, 0.44, 0.27, 'ar_jobs')
m.rod((2.55, D - 0.42, 0.775), (2.7, D - 0.36, 0.775), 0.006, STEEL, (40, 50, 110), sides=4)
mug(1.72, D - 0.3, 0.76)
jar(2.9, D - 0.2, 0.76, 270)
m.rod((1.72, D - 0.14, 0.76), (1.72, D - 0.14, 0.79), 0.08, STEEL, (60, 90, 60), sides=10)
m.rod((1.72, D - 0.14, 0.79), (1.72, D - 0.14, 1.07), 0.012, STEEL, (60, 90, 60), sides=4)
m.rod((1.72, D - 0.2, 1.02), (1.72, D - 0.2, 1.14), 0.12, BOARD, (90, 140, 90), sides=10, end_radius=0.05, inside=True)
board((2.3, D - 0.016, 1.57), 270, 0.9, 0.9, 'ar_hivemap')
m.box((1.82, D - 0.012, 1.09), (2.78, D, 2.05), WOOD, (120, 85, 60), skip='Y')
# the fair ribbons on the partition to the bedroom
for k, y in enumerate((-4.35, -4.62, -4.89)):
    board((SPLIT - 0.008, y, 1.62 - 0.06 * (k % 2)), 180, 0.17, 0.34, 'ar_ribbon')
board((SPLIT - 0.008, -5.45, 1.6), 180, 0.38, 0.45, 'ar_calendar')
# a low shelf with jars under them
m.box((SPLIT - 0.34, -5.1, 0.74), (SPLIT, -4.1, 0.78), WOOD, (200, 160, 115))
m.box((SPLIT - 0.34, -5.1, 0.36), (SPLIT, -4.1, 0.39), WOOD, (200, 160, 115))
for y in (-5.1, -4.12):
    m.box((SPLIT - 0.34, y, 0), (SPLIT, y + 0.02, 0.74), WOOD, (170, 130, 95))
m.solid((SPLIT - 0.34, -5.1, 0), (SPLIT, -4.1, 0.78))
for k in range(6):
    jar(SPLIT - 0.17, -5.0 + 0.16 * k, 0.78, 180, shelf=True)
for k, colour in enumerate(((150, 60, 50), (60, 90, 130), (90, 110, 70), (180, 150, 90), (90, 60, 100), (150, 90, 50), (60, 60, 70))):
    y = -5.0 + 0.085 * k
    m.box((SPLIT - 0.27, y, 0.39), (SPLIT - 0.07, y + 0.06, 0.63 - 0.02 * (k % 3)), STEEL, colour)
# the small table of the television
table(-2.95, SOUTH + 0.06, -2.0, SOUTH + 0.6, 0.56, (215, 175, 140))

# -- the middle room: everything that they put on before they went out to the hives
for y in (-2.55, -1.55):
    suit(SPLIT, y, 180)
for y in (-2.55, -1.55, -0.55):
    veil_hat(SPLIT, y, 1.82, 180)
m.box((SPLIT - 0.02, -3.0, 1.74), (SPLIT, -0.3, 1.82), WOOD, (170, 130, 95), skip='X')
# a bench with boots under it, on the wall to the kitchen
W = KITCHEN_WALL
table(1.5, W - 0.45, 3.1, W, 0.47, (225, 190, 150))
for k, x in enumerate((1.72, 1.92, 2.42, 2.62)):
    colour = (45, 60, 45) if k < 2 else (50, 42, 38)
    m.rod((x, W - 0.2, 0.0), (x, W - 0.2, 0.34), 0.062, STEEL, colour, sides=8)
    m.box((x - 0.065, W - 0.42, 0.0), (x + 0.065, W - 0.2, 0.1), STEEL, colour)
smoker(1.85, W - 0.22, 0.47)
smoker(2.3, W - 0.2, 0.47)
m.box((2.6, W - 0.36, 0.47), (2.98, W - 0.08, 0.6), STEEL, (150, 50, 40))
# the board with the hive tools above the bench
m.box((1.6, W - 0.02, 1.15), (3.0, W, 1.85), WOOD, (170, 135, 100), skip='Y')
for k, x in enumerate((1.75, 1.95, 2.15)):
    m.box((x - 0.022, W - 0.035, 1.3), (x + 0.022, W - 0.02, 1.66), STEEL, (200, 70, 40) if k == 1 else (150, 150, 155), skip='Y')
    m.box((x - 0.045, W - 0.035, 1.3), (x + 0.045, W - 0.02, 1.34), STEEL, (150, 150, 155), skip='Y')
for x in (2.45, 2.75):
    m.rod((x, W - 0.04, 1.68), (x, W - 0.04, 1.5), 0.018, WOOD, (190, 140, 95), sides=6)
    m.box((x - 0.07, W - 0.05, 1.3), (x + 0.07, W - 0.03, 1.5), WOOD, (120, 90, 60))
# new frames that Wes nailed together, on the wall to the sitting room
F = FRONT_WALL + 0.1
table(1.35, F, 2.55, F + 0.55, 0.72, (215, 180, 140))
for k in range(4):
    frame_(1.95, F + 0.1 + 0.11 * k, 0.72, True, comb=False)
    for x in (1.74, 2.16):
        m.box((x - 0.012, F + 0.088 + 0.11 * k, 0.72), (x + 0.012, F + 0.112 + 0.11 * k, 0.92), WOOD, (220, 185, 130))
stack(3.55, F + 0.32, 3, seed=3)
# a rug where they laced their boots
m.face([(0.3, -2.3, 0.008), (2.6, -2.3, 0.008), (2.6, -0.3, 0.008), (0.3, -0.3, 0.008)], (0, 0, 1), 'ah_bantisto', (200, 165, 140), 2.3)
# -- the sitting room: a rug under the low table, the bee books, a standing lamp
m.face([(-3.6, -6.35, 0.006), (-1.25, -6.35, 0.006), (-1.25, -4.3, 0.006), (-3.6, -4.3, 0.006)], (0, 0, 1), 'ah_bantisto',
       (235, 195, 165), 2.35, fit=True)
X0, X1, Y = 1.7, 2.9, SOUTH
for x in (X0, X1 - 0.035):
    m.box((x, Y, 0), (x + 0.035, Y + 0.3, 1.5), WOOD, (170, 125, 85), skip='y')
for z in (0.08, 0.53, 0.98, 1.44):
    m.box((X0, Y, z), (X1, Y + 0.3, z + 0.035), WOOD, (185, 140, 95), skip='yxX')
for k, z in enumerate((0.115, 0.565, 1.015)):
    u0, u1, x0, x1 = k * 0.07, 0.86 + k * 0.07, X0 + 0.035, X1 - 0.035 - 0.12 * (k == 2)
    m.face([(x0, Y + 0.24, z), (x1, Y + 0.24, z), (x1, Y + 0.24, z + 0.3), (x0, Y + 0.24, z + 0.3)], (0, 1, 0), 'ar_books',
           uv=[(u1, 1), (u0, 1), (u0, 0), (u1, 0)], light=1.15)
m.solid((X0, Y, 0), (X1, Y + 0.3, 1.5))
LX, LY = -0.85, -3.75
m.rod((LX, LY, 0), (LX, LY, 0.035), 0.16, STEEL, (90, 70, 50), sides=8)
m.rod((LX, LY, 0.035), (LX, LY, 1.42), 0.016, STEEL, (110, 85, 60), sides=4)
m.rod((LX, LY, 1.36), (LX, LY, 1.64), 0.21, 'ar_canvas', (250, 214, 150), sides=8, caps=False, end_radius=0.12, inside=True)
m.solid((LX - 0.17, LY - 0.17, 0), (LX + 0.17, LY + 0.17, 1.64))
# -- the honey house: a work table with crates of frames, a drum of honey and a scale
table(5.35, -1.0, 6.65, -0.15, 0.8, (215, 180, 135))
for x, y, z in ((5.7, -0.58, 0.8), (6.28, -0.56, 0.8), (6.3, -2.55, 0.0)):
    for a, b in (((x - 0.25, y - 0.2), (x + 0.25, y - 0.18)), ((x - 0.25, y + 0.18), (x + 0.25, y + 0.2))):
        m.box((*a, z), (*b, z + 0.16), WOOD, (200, 155, 105))
    for a, b in (((x - 0.25, y - 0.18), (x - 0.23, y + 0.18)), ((x + 0.23, y - 0.18), (x + 0.25, y + 0.18))):
        m.box((*a, z), (*b, z + 0.16), WOOD, (175, 130, 90))
    for k in range(4):
        frame_(x, y - 0.12 + 0.08 * k, z + 0.02, True)
    if not z:
        m.solid((x - 0.25, y - 0.2, 0), (x + 0.25, y + 0.2, 0.25))
DX, DY = 9.95, 0.35
m.rod((DX, DY, 0), (DX, DY, 0.9), 0.29, STEEL, (205, 150, 60), sides=10)
for z in (0.22, 0.66):
    m.rod((DX, DY, z), (DX, DY, z + 0.04), 0.3, STEEL, (120, 100, 70), sides=10, caps=False)
m.solid((DX - 0.3, DY - 0.3, 0), (DX + 0.3, DY + 0.3, 0.9))
# the scale: a platform, a column and a dial
m.box((5.55, -3.0, 0), (6.05, -2.55, 0.1), STEEL, (70, 110, 90))
m.box((5.58, -2.97, 0.1), (6.02, -2.58, 0.12), STEEL, (200, 204, 208))
m.box((5.77, -3.0, 0.1), (5.83, -2.94, 1.0), STEEL, (70, 110, 90))
turns = np.arange(12) * 2 * math.pi / 12
for r, ahead, colour in ((0.16, -2.955, (60, 90, 75)), (0.13, -2.952, (238, 236, 225))):
    m.face([(5.8 + r * math.cos(t), ahead, 1.12 + r * math.sin(t)) for t in turns], (0, 1, 0), 'ar_canvas', colour, 0.5)
m.face([(5.79, -2.95, 1.12), (5.81, -2.95, 1.12), (5.87, -2.95, 1.21)], (0, 1, 0), STEEL, (170, 40, 35))
m.solid((5.55, -3.0, 0), (6.05, -2.55, 1.28))

# the note of the daughter by the way to the kitchen
board((0.98, W - 0.008, 1.5), 270, 0.3, 0.3, 'ar_june')

# -- the pantry: shelves full of the honey of the last summer
for z in (0.35, 0.8, 1.25, 1.7):
    m.box((WEST, PANTRY_WALL + 0.12, z), (WEST + 0.3, KITCHEN_WALL - 0.02, z + 0.03), WOOD, (200, 160, 115))
    for k in range(10):
        if (z, k) not in ((1.7, 3), (1.7, 4), (0.35, 7), (1.25, 9)):
            jar(WEST + 0.17, PANTRY_WALL + 0.21 + 0.135 * k, z + 0.03, 0, 1.0 if z > 1 else 1.25, shelf=True)
for y in (PANTRY_WALL + 0.11, KITCHEN_WALL - 0.035):
    m.box((WEST, y, 0), (WEST + 0.3, y + 0.025, 1.95), WOOD, (170, 130, 95))
m.solid((WEST, PANTRY_WALL + 0.1, 0), (WEST + 0.3, KITCHEN_WALL, 1.95))
for k in range(2):
    m.box((-3.0 + 0.5 * k, PANTRY_WALL + 0.12, 0), (-2.55 + 0.5 * k, PANTRY_WALL + 0.45, 0.3), WOOD, (185, 140, 95), solid=True)

# -- the kitchen: the cast-iron range under the chimney, the table with four chairs, the dresser under the west window
CX = -2.12
m.box((CX - 0.62, 4.6, 0), (CX + 0.62, 5.7, 0.03), STEEL, (120, 85, 70))
for x in (CX - 0.45, CX + 0.38):
    for y in (4.78, 5.32):
        m.box((x, y, 0.03), (x + 0.07, y + 0.07, 0.2), STEEL, (40, 40, 44))
m.box((CX - 0.48, 4.74, 0.2), (CX + 0.48, 5.42, 0.86), STEEL, (58, 58, 62))
m.box((CX - 0.52, 4.71, 0.86), (CX + 0.52, 5.45, 0.9), STEEL, (80, 80, 86))
for x, y in ((CX - 0.27, 4.93), (CX + 0.22, 4.93), (CX - 0.27, 5.23), (CX + 0.22, 5.23)):
    m.rod((x, y, 0.9), (x, y, 0.91), 0.115, STEEL, (35, 35, 38), sides=12)
    m.rod((x, y, 0.91), (x, y, 0.915), 0.07, STEEL, (90, 90, 96), sides=10)
for x0, x1 in ((CX - 0.43, CX - 0.02), (CX + 0.06, CX + 0.43)):
    m.box((x0, 4.725, 0.3), (x1, 4.74, 0.68), STEEL, (80, 80, 86), skip='Y')
    m.rod((x0 + 0.08, 4.71, 0.62), (x1 - 0.08, 4.71, 0.62), 0.012, STEEL, (215, 215, 220), sides=6)
for k in range(4):
    x = CX - 0.3 + 0.2 * k
    m.rod((x, 4.74, 0.78), (x, 4.7, 0.78), 0.028, STEEL, (215, 215, 220), sides=8)
pipe([(CX, 5.33, 0.9), (CX, 5.33, H)], 0.09, (50, 50, 54), 10)
# a kettle and a pot on the range
m.rod((CX - 0.27, 4.93, 0.915), (CX - 0.27, 4.93, 1.07), 0.105, STEEL, (80, 130, 150), sides=10, end_radius=0.07)
m.rod((CX - 0.2, 4.93, 0.99), (CX - 0.1, 4.93, 1.07), 0.018, STEEL, (80, 130, 150), sides=6)
pipe([(CX - 0.33, 4.93, 1.07), (CX - 0.31, 4.93, 1.14), (CX - 0.23, 4.93, 1.14), (CX - 0.21, 4.93, 1.07)], 0.008, (40, 40, 42), 4)
m.rod((CX + 0.22, 5.23, 0.915), (CX + 0.22, 5.23, 1.1), 0.12, STEEL, (170, 60, 45), sides=12)
# the wood box beside it
m.box((-3.75, 5.6, 0), (-3.05, 6.22, 0.42), WOOD, (170, 125, 85), solid=True)
for k in range(5):
    m.rod((-3.68 + 0.14 * k, 5.66, 0.47), (-3.68 + 0.14 * k, 6.14, 0.47), 0.058, WOOD, (150, 105, 75), sides=6)
m.solid((CX - 0.52, 4.71, 0), (CX + 0.52, 5.45, 1.0))
# the dresser under the west window, lower than its sill
m.box((WEST, 1.62, 0), (WEST + 0.48, 3.45, 0.9), BOARD, (130, 165, 170), 0.8, solid=True)
m.box((WEST, 1.58, 0.9), (WEST + 0.52, 3.49, 0.94), WOOD, (215, 175, 135))
for y in (1.75, 2.34, 2.93):
    m.box((WEST + 0.48, y, 0.08), (WEST + 0.495, y + 0.46, 0.66), BOARD, (150, 185, 188), 0.8, skip='x')
    m.box((WEST + 0.48, y, 0.71), (WEST + 0.495, y + 0.46, 0.86), BOARD, (150, 185, 188), 0.8, skip='x')
    for z, v in ((0.38, y + 0.38), (0.785, y + 0.23)):
        m.rod((WEST + 0.495, v, z), (WEST + 0.52, v, z), 0.022, STEEL, (60, 50, 45), sides=6)
# her radio, and a crock with wooden spoons
RADIO_AT = (WEST + 0.3, 2.0, FLOOR + 1.05)
m.box((WEST + 0.1, 1.78, 0.94), (WEST + 0.3, 2.2, 1.17), WOOD, (150, 95, 65))
m.box((WEST + 0.3, 1.82, 0.98), (WEST + 0.304, 2.02, 1.13), STEEL, (185, 160, 120), skip='x')
m.box((WEST + 0.3, 2.05, 1.06), (WEST + 0.304, 2.16, 1.12), STEEL, (250, 230, 160), skip='x')
for y in (2.07, 2.14):
    m.rod((WEST + 0.3, y, 1.01), (WEST + 0.32, y, 1.01), 0.018, STEEL, (50, 45, 40), sides=8)
m.rod((WEST + 0.25, 3.15, 0.94), (WEST + 0.25, 3.15, 1.09), 0.07, STEEL, (190, 150, 100), sides=10)
for dx, dy in ((0.02, -0.02), (-0.03, 0.02), (0.01, 0.04)):
    m.rod((WEST + 0.25, 3.15, 1.0), (WEST + 0.25 + dx * 3, 3.15 + dy * 3, 1.28), 0.011, WOOD, sides=4)
for y in (2.45, 2.6, 2.75):
    jar(WEST + 0.22, y, 0.94, 0, shelf=True)
# the kitchen table, with bread, honey with its dipper, two plates and two mugs
TX, TY = -2.0, 2.65
table(TX - 0.75, TY - 0.45, TX + 0.75, TY + 0.45, 0.75, (240, 205, 165))
m.box((TX - 0.62, TY - 0.45 - 0.002, 0.752), (TX + 0.62, TY + 0.45 + 0.002, 0.754), BOARD, (240, 220, 170), 0.6, skip='zxXyY')
for x, y in ((TX - 0.4, TY - 0.23), (TX + 0.4, TY + 0.23)):
    m.rod((x, y, 0.754), (x, y, 0.764), 0.11, STEEL, (235, 235, 230), sides=12, end_radius=0.125)
    mug(x + 0.2, y, 0.754)
jar(TX, TY, 0.754, 270, 1.4)
m.rod((TX + 0.02, TY, 0.9), (TX + 0.14, TY + 0.03, 1.02), 0.008, WOOD, sides=4)
m.box((TX - 0.45, TY + 0.1, 0.754), (TX - 0.1, TY + 0.34, 0.772), WOOD, (225, 185, 135))
m.rod((TX - 0.4, TY + 0.22, 0.83), (TX - 0.2, TY + 0.22, 0.83), 0.06, WOOD, (230, 160, 80), sides=8)
# a cupboard for plates on the wall to the middle room
K = KITCHEN_WALL + 0.1
m.box((1.55, K, 0), (2.85, K + 0.45, 0.9), BOARD, (130, 165, 170), 0.8, solid=True)
m.box((1.51, K, 0.9), (2.89, K + 0.49, 0.93), WOOD, (215, 175, 135))
for x in (1.62, 2.24):
    m.box((x, K + 0.45, 0.08), (x + 0.54, K + 0.465, 0.84), BOARD, (150, 185, 188), 0.8, skip='y')
for x in (2.1, 2.3):
    m.rod((x, K + 0.465, 0.55), (x, K + 0.49, 0.55), 0.022, STEEL, (60, 50, 45), sides=6)
for z in (1.35, 1.75):
    m.box((1.55, K, z), (2.85, K + 0.22, z + 0.025), WOOD, (200, 160, 115))
    for k in range(6):
        x = 1.68 + 0.21 * k
        if z < 1.5:
            turns = np.arange(12) * 2 * math.pi / 12
            for r, ahead, colour in ((0.1, 0.05, ((235, 232, 222), (170, 190, 200))[k % 2]), (0.062, 0.052, (250, 248, 240))):
                m.face([(x + r * math.cos(t), K + ahead, z + 0.125 + r * math.sin(t)) for t in turns], (0, 1, 0), STEEL, colour, 0.3)
        else:
            m.rod((x, K + 0.11, z + 0.025), (x, K + 0.11, z + 0.17), 0.055, STEEL,
                  ((200, 90, 60), (230, 220, 190), (90, 130, 110))[k % 3], sides=8)
board((-2.7, K + 0.008, 1.55), 90, 0.42, 0.42, 'ar_jobs')
board((-1.9, K + 0.008, 1.6), 90, 0.34, 0.34, 'ar_joke')

# -- the honey house: the extractor, the long uncapping tray, the hive boxes and the bottling table
E = np.array((7.55, 0.35, 0.0))
for a in (0.5, 2.6, 4.7):
    foot = E + (0.42 * math.cos(a), 0.42 * math.sin(a), 0)
    m.rod(foot, foot + (0, 0, 0.42), 0.028, STEEL, (90, 90, 95), sides=6)
m.rod(E + (0, 0, 0.36), E + (0, 0, 1.12), 0.45, STEEL, (215, 220, 224), sides=16, caps=False, inside=True)
m.face([E + (0.45 * math.cos(a), 0.45 * math.sin(a), 0.36) for a in np.arange(16) * math.pi / 8], (0, 0, -1), STEEL, (150, 150, 155))
m.face([E + (0.44 * math.cos(a), 0.44 * math.sin(a), 0.92) for a in np.arange(16) * math.pi / 8], (0, 0, 1), STEEL, (200, 150, 70))
for z in (0.55, 0.95):
    m.rod(E + (0, 0, z), E + (0, 0, z + 0.04), 0.462, STEEL, (120, 125, 130), sides=16, caps=False)
m.box(E + (-0.47, -0.035, 1.12), E + (0.47, 0.035, 1.16), STEEL, (110, 110, 118))
pipe([E + (0, 0, 0.9), E + (0, 0, 1.28), E + (0.26, 0, 1.28), E + (0.26, 0, 1.4)], 0.022, (90, 90, 95))
m.rod(E + (0.26, 0, 1.4), E + (0.26, 0, 1.5), 0.028, WOOD, (170, 90, 60), sides=8)
pipe([E + (0, -0.45, 0.43), E + (0, -0.58, 0.43), E + (0, -0.58, 0.36)], 0.035, (200, 170, 90))
m.rod(E + (0, -0.6, 0.0), E + (0, -0.6, 0.3), 0.15, STEEL, (170, 175, 180), sides=12, end_radius=0.18)
m.solid((E[0] - 0.47, E[1] - 0.77, 0), (E[0] + 0.47, E[1] + 0.47, 1.16))
# the tray where the wax caps come off the combs, along the wall to the bedroom
B = BED_WALL + 0.1
table(5.1, B, 7.3, B + 0.65, 0.82, (200, 165, 125))
m.box((5.18, B + 0.05, 0.82), (7.22, B + 0.6, 0.85), STEEL, (205, 210, 215))
for y0, y1 in ((B + 0.05, B + 0.08), (B + 0.57, B + 0.6)):
    m.box((5.18, y0, 0.85), (7.22, y1, 0.96), STEEL, (185, 190, 196))
for x0, x1 in ((5.18, 5.21), (7.19, 7.22)):
    m.box((x0, B + 0.08, 0.85), (x1, B + 0.57, 0.96), STEEL, (185, 190, 196))
m.solid((5.18, B + 0.05, 0.82), (7.22, B + 0.6, 0.98))
for k in range(6):
    frame_(5.4 + 0.13 * k, B + 0.33, 0.86, False)
m.box((6.45, B + 0.2, 0.85), (6.85, B + 0.24, 0.862), STEEL, (230, 230, 235))
m.box((6.85, B + 0.2, 0.85), (7.02, B + 0.25, 0.88), WOOD, (120, 80, 55))
board((6.2, B + 0.008, 1.62), 90, 0.75, 0.75, 'ar_prices')
# a rack of frames on the same wall
for z in (1.25, 1.75):
    m.box((8.0, B, z - 0.03), (9.7, B + 0.3, z), WOOD, (185, 140, 95))
    for k in range(3):
        x = 8.3 + 0.55 * k
        frame_(x, B + 0.12, z, True, comb=(k + int(z)) % 3 != 0)
        for side in (-0.22, 0.22):
            m.box((x + side - 0.012, B + 0.108, z), (x + side + 0.012, B + 0.132, z + 0.2), WOOD, (220, 185, 130), skip='zZ')
# stacks of hive boxes along the far wall
for k, (y, count) in enumerate(((-2.95, 6), (-2.35, 4), (-1.75, 5), (-1.15, 3), (-0.55, 3))):
    stack(10.08, y, count, turned=True, seed=10 + k, lid=count < 6)
stack(9.45, -2.95, 2, seed=20, lid=False)
for k in range(4):
    frame_(9.45, -3.08 + 0.09 * k, 0.56, True)
stack(9.4, -0.6, 1, seed=21)
smoker(9.4, -0.6, 0.37)
# shelves with jars on the far wall
for z in (0.45, 0.95, 1.45):
    m.box((WING_EAST - 0.3, 1.0, z), (WING_EAST, 3.6, z + 0.035), WOOD, (185, 140, 95))
    for k in range(16):
        if (z, k) not in ((1.45, 4), (1.45, 5), (1.45, 6), (1.45, 7), (1.45, 8), (0.95, 11), (0.95, 12), (0.95, 13), (0.95, 14), (0.95, 15),
                          (0.45, 3), (0.45, 4), (0.45, 5)):
            jar(WING_EAST - 0.16, 1.12 + 0.155 * k, z + 0.035, 180, 1.15, shelf=True)
for y in (0.98, 2.28, 3.6):
    m.box((WING_EAST - 0.3, y, 0), (WING_EAST, y + 0.03, 1.75), WOOD, (150, 110, 80))
m.solid((WING_EAST - 0.3, 0.98, 0), (WING_EAST, 3.63, 1.75))
# the bottling table under the north wall: the tank with its tap, full jars, labels and the cash tin
N = WING_NORTH
table(5.5, N - 0.75, 8.1, N, 0.78, (240, 210, 170))
m.rod((5.95, N - 0.36, 0.86), (5.95, N - 0.36, 1.42), 0.27, STEEL, (215, 220, 224), sides=14)
m.rod((5.95, N - 0.36, 1.42), (5.95, N - 0.36, 1.45), 0.285, STEEL, (150, 155, 160), sides=14)
m.rod((5.95, N - 0.36, 1.45), (5.95, N - 0.36, 1.5), 0.035, WOOD, sides=8)
for dx, dy in ((-0.17, -0.17), (0.17, -0.17), (0.17, 0.17), (-0.17, 0.17)):
    m.box((5.93 + dx, N - 0.38 + dy, 0.78), (5.97 + dx, N - 0.34 + dy, 0.86), STEEL, (110, 110, 115))
m.solid((5.68, N - 0.64, 0.78), (6.22, N - 0.09, 1.5))
pipe([(5.95, N - 0.62, 0.92), (5.95, N - 0.7, 0.92), (5.95, N - 0.7, 0.885)], 0.02, (200, 170, 90))
m.box((5.9, N - 0.69, 0.935), (6.0, N - 0.67, 0.95), STEEL, (170, 40, 35))
jar(5.95, N - 0.7, 0.78, 270)
for k in range(5):
    for j in range(3):
        if k + j < 5:
            jar(7.2 + 0.14 * k, N - 0.45 + 0.13 * j, 0.78, 270)
for k, turned in enumerate((-8, 4, 17)):
    lying(6.55 + 0.02 * k, N - 0.52, 0.783 + 0.002 * k, 0.16, 0.1, 'ar_sign', turned)
m.box((6.75, N - 0.3, 0.78), (7.0, N - 0.12, 0.87), STEEL, (80, 110, 90))
board((7.6, N - 0.008, 1.5), 270, 0.84, 0.42, 'ar_sign')
# the sink with its tap, where the buckets were washed
m.box((8.55, N - 0.55, 0.6), (9.45, N, 0.82), STEEL, (195, 200, 205), skip='Z')
m.face([(8.6, N - 0.5, 0.68), (9.4, N - 0.5, 0.68), (9.4, N - 0.05, 0.68), (8.6, N - 0.05, 0.68)], (0, 0, 1), STEEL, (120, 125, 130))
for low, high in (((8.55, N - 0.55), (9.45, N - 0.5)), ((8.55, N - 0.05), (9.45, N)), ((8.55, N - 0.5), (8.6, N - 0.05)),
                  ((9.4, N - 0.5), (9.45, N - 0.05))):
    m.box((*low, 0.8), (*high, 0.86), STEEL, (215, 220, 224))
for x in (8.58, 9.37):
    for y in (N - 0.52, N - 0.09):
        m.box((x, y, 0), (x + 0.05, y + 0.05, 0.6), STEEL, (110, 110, 115), skip='zZ')
pipe([(9.0, N, 1.1), (9.0, N - 0.2, 1.1), (9.0, N - 0.2, 1.02)], 0.018, (220, 222, 228))
for x in (8.88, 9.12):
    m.rod((x, N, 1.1), (x, N - 0.04, 1.1), 0.028, STEEL, (220, 222, 228), sides=8)
m.solid((8.55, N - 0.55, 0), (9.45, N, 0.9))
# crates of jars that are packed for nobody, by the wall to the kitchen
for x, y, z in ((4.5, -2.75, 0.0), (4.5, -2.2, 0.0), (4.52, -2.72, 0.3), (5.05, -2.75, 0.0)):
    m.box((x - 0.24, y - 0.24, z), (x + 0.24, y + 0.24, z + 0.02), WOOD, (185, 140, 95))
    for a, b in (((x - 0.24, y - 0.24), (x + 0.24, y - 0.22)), ((x - 0.24, y + 0.22), (x + 0.24, y + 0.24)),
                 ((x - 0.24, y - 0.22), (x - 0.22, y + 0.22)), ((x + 0.22, y - 0.22), (x + 0.24, y + 0.22))):
        m.box((*a, z + 0.02), (*b, z + 0.14), WOOD, (195, 150, 100))
    for i in range(3):
        for j in range(3):
            if z or y < -2.5 and x > 5:
                jar(x - 0.13 + 0.13 * i, y - 0.13 + 0.13 * j, z + 0.02, 0)
    m.solid((x - 0.24, y - 0.24, z), (x + 0.24, y + 0.24, z + 0.3))

# -- the bedroom: a chest of drawers under the east window, a quilt and their photos
m.box((WING_EAST - 0.5, -5.5, 0), (WING_EAST, -4.3, 0.95), WOOD, (190, 145, 105), solid=True)
for z in (0.12, 0.4, 0.68):
    m.box((WING_EAST - 0.515, -5.42, z), (WING_EAST - 0.5, -4.38, z + 0.22), WOOD, (215, 170, 125), skip='X')
    for y in (-5.16, -4.64):
        m.rod((WING_EAST - 0.515, y, z + 0.11), (WING_EAST - 0.545, y, z + 0.11), 0.022, STEEL, (215, 180, 90), sides=6)
m.box((WING_EAST - 0.4, -5.25, 0.95), (WING_EAST - 0.1, -4.9, 1.1), WOOD, (120, 75, 55))
jar(WING_EAST - 0.25, -4.55, 0.95, 180)
# her quilt, which hangs over the sides, and two pillows at the head
x0, x1, y0, y1, z = 8.11, 9.89, -6.2, -4.3, 0.715
for corners, normal, high in ((((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)), (0, 0, 1), y1 - y0),
                              (((x0 - 0.02, y0, z - 0.24), (x0 - 0.02, y1, z - 0.24), (x0, y1, z), (x0, y0, z)), (-1, 0, 0), 0.25),
                              (((x1 + 0.02, y0, z - 0.24), (x1 + 0.02, y1, z - 0.24), (x1, y1, z), (x1, y0, z)), (1, 0, 0), 0.25),
                              (((x0, y0 - 0.02, z - 0.24), (x1, y0 - 0.02, z - 0.24), (x1, y0, z), (x0, y0, z)), (0, -1, 0), 0.25)):
    wide = (x1 - x0) if normal[0] == 0 else (y1 - y0)
    m.face(corners, normal, 'ar_quilt', uv=[(0, 0), (wide / 1.1, 0), (wide / 1.1, high / 1.1), (0, high / 1.1)], light=1.1)
m.face([(x0, y1, z + 0.006), (x1, y1, z + 0.006), (x1, y1 + 0.16, z + 0.006), (x0, y1 + 0.16, z + 0.006)], (0, 0, 1), 'ar_canvas',
       (240, 236, 224), 0.6)  # the sheet, turned down
for cx in (8.56, 9.44):
    low, top = [(cx + i * 0.37, -3.84 + j * 0.23, z - 0.02) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], \
               [(cx + i * 0.3, -3.84 + j * 0.16, z + 0.13) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(top, (0, 0, 1), 'ar_canvas', (255, 252, 244), 0.6)
    for k, n in enumerate(((0, -1, 0.4), (1, 0, 0.4), (0, 1, 0.4), (-1, 0, 0.4))):
        m.face([low[k], low[(k + 1) % 4], top[(k + 1) % 4], top[k]], n, 'ar_canvas', (236, 232, 222), 0.6)
# a rug beside the bed
m.face([(7.65, -6.2, 0.01), (10.0, -6.2, 0.01), (10.0, -4.55, 0.01), (7.65, -4.55, 0.01)], (0, 0, 1), 'ah_bantisto', (225, 190, 170), 2.4)
# a braided mat before the front window, where the chair stands
m.face([(6.75 + 0.6 * math.cos(a), -7.45 + 0.5 * math.sin(a), 0.012) for a in np.arange(14) * math.pi / 7], (0, 0, 1),
       'ah_bantisto', (220, 180, 160), 1.2)
mug(7.55, -7.82, 0.55)
m.rod((7.55, -7.82, 0.52), (7.55, -7.82, 0.55), 0.22, WOOD, sides=12)
m.rod((7.55, -7.82, 0.0), (7.55, -7.82, 0.52), 0.03, WOOD, sides=6)
m.rod((7.55, -7.82, 0.0), (7.55, -7.82, 0.03), 0.15, WOOD, sides=10)
m.solid((7.33, -8.04, 0), (7.77, -7.6, 0.55))

# mats inside both doors
for y0, y1 in ((SOUTH + 0.12, SOUTH + 0.62), (NORTH - 0.62, NORTH - 0.12)):
    m.face([(-0.5, y0, 0.012), (0.5, y0, 0.012), (0.5, y1, 0.012), (-0.5, y1, 0.012)], (0, 0, 1), WOOD, (120, 90, 60), 0.3)
m.make()

# old photos of the county, over the couch and in the bedroom
sets.picture(p, (-2.45, FRONT_WALL, FLOOR), 270, image=photo('old_dam', (-560, 1960, 75), (-720, 2070, 35)), width=0.85,
             height=0.62, z=1.62, name='ar_old_dam', mount=0.05, seed=3)
sets.picture(p, (-1.3, FRONT_WALL, FLOOR), 270, image=photo('old_home', (-1010, 1500, 55), (-1051, 1555, 34)), width=0.5,
             height=0.4, z=1.75, name='ar_old_home', mount=0.04, seed=4)
sets.picture(p, (WEST, -4.4, FLOOR), 0, image=photo('old_bridge', (-1300, 1050, 60), (-1460, 1150, 30)), width=0.6, height=0.45,
             z=1.6, name='ar_old_bridge', mount=0.04, seed=5)
sets.picture(p, (WING_EAST, -7.0, FLOOR), 180, image=photo('old_hills', (-1150, 1650, 55), (-1350, 1850, 40)), width=0.6,
             height=0.45, z=1.6, name='ar_old_hills', mount=0.04, seed=6)

# ---- furniture of the game
extra = sets.Set(p, 'furniture', (0, 0, FLOOR), -90, 9)


def stand(number, x, y, spin=0, z=0.0, solid=None):
    """A model of the game, turned counter-clockwise, with the middle of its outline at (x, y) and its underside z over the floor.
    solid: the (width, depth, height) of a box for a model that has no collision."""
    thing = extra.game(number, x, y, z, spin)
    if solid:
        w, d, h = solid
        extra.mesh.solid((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h))
    return thing


# sitting room: the couch looks at the television across the low table, the armchair too
stand(1757, -2.47, -3.98, 0)
stand(1814, -2.47, -5.35, 0)
stand(2852, -2.7, -5.35, 25, 0.47)
stand(1748, -2.47, SOUTH + 0.34, 180, 0.561)
stand(1711, -0.75, -4.95, -38)
stand(2096, 2.35, D - 1.05, 180, solid=(0.6, 0.7, 1.0))       # her rocking chair at the desk
# kitchen: four chairs that look at the table
# the chair model looks to -x: turned to the north below the table and to the south above it
for x, y, spin in ((TX - 0.38, TY - 0.72, -90), (TX + 0.38, TY - 0.72, -90), (TX - 0.38, TY + 0.72, 90), (TX + 0.38, TY + 0.72, 90)):
    stand(2636, x, y, spin, solid=(0.45, 0.45, 1.1))
# the stool at the bottling table
stand(2636, 6.7, N - 1.05, -90, solid=(0.45, 0.45, 1.1))
# bedroom: her chair at the front window
stand(2096, 6.75, -7.0, 32, solid=(0.6, 0.7, 1.0))

sets.kitchen(p, (2.45, NORTH, FLOOR), 270, units=('sink', 'unit'), style='marble', splash=None, wall_shelf=False, things=0, seed=4)
sets.kitchen(p, (SPLIT, 3.35, FLOOR), 180, units=('fridge',), style='marble', splash=None, wall_shelf=False, things=0, seed=5)
sets.bathroom(p, (WEST, -1.95, FLOOR), 0, width=PANTRY_WALL - FRONT_WALL - 0.1, mirror='cabinet', tiles='mp_gs_kitchwall', towel=(215, 165, 60), seed=3)
# a shower in the corner of the bathroom
stand(2517, -1.97, -1.17, 0)
extra.mesh.make()
sets.bed(p, (9.0, BED_WALL, FLOOR), 270, model=2302, stands=1, rug=None, shade=(240, 205, 130), seed=2)
wardrobe = sets.changing_corner(p, (5.62, BED_WALL, FLOOR), 270, width=2.9, behind=1.2, height=H, wall='ar_screen', end='right',
                                colour=(255, 255, 255), door_frame=WOOD, floor=(-1.45, 1.45, 3.2), seed=8)

# curtains in yellow at the windows. The window holes end at the ceiling, so the rod is inside the lining.
for i, (axis, glass_at, inner, (a, b), (z0, z1)) in enumerate(WINDOWS):
    facing = {(0, WEST): 0, (1, SOUTH): 90, (0, WING_EAST): 180, (1, NORTH): 270}[(axis, inner)]
    at = (inner, (a + b) / 2, FLOOR) if axis == 0 else ((a + b) / 2, inner, FLOOR)
    c = sets.Set(p, 'curtain', at, facing, 30 + i)
    w, rail = (b - a) / 2, H - 0.05
    c.mesh.rod((-w - 0.25, -0.09, rail), (w + 0.25, -0.09, rail), 0.014, WOOD)
    for side in (-1, 1):
        sets._drape(c.mesh, side * (w - 0.07), side * (w + 0.22), z0 - FLOOR - 0.12, rail - 0.01, 'ah_curtains1', (250, 205, 110))
    c.mesh.make()

# lamps under the ceiling
for x, y, colour in ((-1.9, -5.6, (235, 195, 110)), (2.0, -5.0, (235, 195, 110)), (1.3, -1.3, (210, 200, 180)),
                     (-2.0, 2.65, (225, 120, 80)), (2.2, 4.0, (225, 120, 80)), (6.0, 1.0, (190, 195, 195)),
                     (8.6, -1.6, (190, 195, 195)), (7.6, -6.2, (230, 180, 170)), (-2.6, -2.0, (220, 220, 215))):
    sets.ceiling_lamps(p, (x, y, FLOOR), -90, ceiling=H, columns=1, style='shade', colour=colour, seed=int(x * 7 + y) % 50)

# ---- outside: two old hive boxes on the porch and the honey sign beside the door
out = sets.Set(p, 'porch', (0, 0, FLOOR), -90, 11)
m = out.mesh
stack(3.45, -8.75, 3, seed=40)
stack(2.85, -8.72, 1, seed=41)
m.box((1.05, -8.43, 1.32), (2.35, -8.405, 1.98), WOOD, (200, 170, 130), skip='Y')
board((1.7, -8.436, 1.65), 270, 1.22, 0.61, 'ar_sign')
porch = p.wall_sign([m.part()], (0, 0, FLOOR), name='ar_pardee_porch')
porch.collision = m.collision
porch.collision.name, porch.collision.model = porch.name, porch.number
m = things.mesh

# ---- doors
old_front = next(t for t in p.context if t.number == 1506 and np.linalg.norm(building.local(t.position)[:2] - (-0.76, -8.33)) < 0.2)
front_door = p.swap_door(old_front.name, 'front', (-88, 88))
back_door = p.door('worn', (-0.475, 6.41, FLOOR), 0, (-90, 90))
p.door('panel', (SPLIT + 0.05, BED_DOOR[0] - 0.03, FLOOR), 90, (-90, 90))
p.door('worn', (BATH_WALL + 0.05, BATH_DOOR[0] - 0.03, FLOOR), 90, (-90, 90))

# ---- the building: the painted back door and windows go, and the space inside
INSIDE = [((WEST - 0.01, SOUTH - 0.02, FLOOR - 0.1), (SPLIT + 0.12, NORTH + 0.01, CEILING)),
          ((SPLIT + 0.06, SOUTH - 0.02, FLOOR - 0.1), (WING_EAST + 0.01, WING_NORTH + 0.01, CEILING)),
          ((SPLIT - 0.02, WING_NORTH - 0.02, FLOOR - 0.1), (EAST_MAIN + 0.02, NORTH + 0.01, CEILING))]
STREET = ((FRONT_DOOR[0], -8.45, FLOOR - 0.03), (FRONT_DOOR[1], SOUTH + 0.05, OUTER_TOP))
YARD = ((BACK_DOOR[0], NORTH - 0.05, FLOOR - 0.03), (BACK_DOOR[1], 6.52, BACK_TOP))
HOLES = []
for axis, glass_at, inner, (a, b), (z0, _) in WINDOWS:
    outer = glass_at + (-0.03 if inner > glass_at else 0.03)
    low, high = sorted((inner + (0.02 if inner > glass_at else -0.02), outer))
    HOLES.append(((low, a, z0), (high, b, TOP)) if axis == 0 else ((a, low, z0), (b, high, TOP)))


def old(q, i):
    if q.texture(i) == 'des_ntwnwin2':
        return True
    return q.texture(i) == 'des_adobedoor3' and q.v[q.t[i], 1].min() > 6.4


parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if not old(q, i)])
    for low, high in INSIDE + HOLES + [STREET, YARD]:
        q = cut.part(q, low, high)
    parts.append(q)


def boards_outside(y, facing, door, top, u_right, shade):
    """Upright boards around a door of a real size, to the edges of the wider door that was painted or left dark there.
    u_right: where the picture of the wall beside it is at x = 0.76. shade(x, z): the day colour of that wall there."""
    out = sets.Mesh(shell)
    like = building.parts[0]
    for x0, x1, z0, z1 in ((-0.76, door[0], 0.38, 2.91), (door[1], 0.77, 0.38, 2.91), (*door, top, 2.91)):
        corners = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        out.face([(x, y, z) for x, z in corners], (0, facing, 0), 'des_woodslats2',
                 uv=[(u_right + facing * (0.76 - x) * 0.3563, -1.97 - (z - 0.4) * 0.5) for x, z in corners])
    out.materials = ['des_woodslats2']
    part = out.part()
    for i, (x, _, z) in enumerate(part.v):
        part.day[i, :3] = shade(x, z)
    part.night[:] = np.median(like.night, 0)
    return part


parts.append(boards_outside(6.47, 1, BACK_DOOR, BACK_TOP, 1.381, lambda x, z: 20))
parts.append(boards_outside(-8.391, -1, FRONT_DOOR, OUTER_TOP, -0.381, lambda x, z: np.interp(x, (-0.72, 0.7), (34, 112 - 16 * z))))
parts.append(cut.frame((BACK_DOOR[0], NORTH, FLOOR - 0.03), (BACK_DOOR[1], 6.47, BACK_TOP), 1, 'des_woodslats2'))
parts.append(cut.frame((FRONT_DOOR[0], -8.392, FLOOR - 0.03), (FRONT_DOOR[1], SOUTH, OUTER_TOP), 1, 'des_woodslats2'))
solid = building.collision
wide = lambda o: ((o[0][0] - 0.06, o[0][1], o[0][2] - 0.02), (o[1][0] + 0.06, o[1][1], o[1][2]))
for low, high in [((a[0], a[1], FLOOR - 0.03), (b[0], b[1], CEILING + 0.02)) for a, b in INSIDE] + [wide(STREET), wide(YARD)] + HOLES:
    solid = cut.collision(solid, low, high)
# a floor to stand on, and the thresholds
solid.boxes = list(solid.boxes)
for (x0, y0), (x1, y1) in (((WEST, SOUTH), (SPLIT + 0.1, NORTH)), ((SPLIT + 0.1, SOUTH), (WING_EAST, WING_NORTH)),
                           ((FRONT_DOOR[0], -8.42), (FRONT_DOOR[1], SOUTH)), ((BACK_DOOR[0], NORTH), (BACK_DOOR[1], 6.5))):
    solid.boxes.append((x0, y0, FLOOR - 0.12, x1, y1, FLOOR, 0, 0, 187, 0))
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number,
                   building.quaternion)
p.model(ours, 'ar_pardee_shell')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

# ---- Open San Andreas: the teleport goes, the save point, the wardrobe and the locks come
p.remove_door('SVCUNT', -1051.47, 1549.76)
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))
xyz = lambda q: '%.3f,%.3f,%.3f' % tuple(q)
at_ = lambda x, y, z: xyz(p.world((x, y, z))[0])


def turned_box(x0, y0, x1, y1):
    """A box for [Indoor.]: straight sides around its middle, then turned by Rotation."""
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + FLOOR - 0.3,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + CEILING + 0.3)


# The save point of the room SVCUNT is slot 5 of the save script, the same for every house with that room.
SAVE_PICKUP, SAVE_POINT = (8.6, -6.55, FLOOR + 0.9), (5.9, -6.3, FLOOR + 0.02)
# The faces of the bedroom that CJ can stand before from elsewhere: the porch side, the front, the side and the other rooms.
bedroom_walls = (((SPLIT + 0.1, SOUTH), (SPLIT + 0.1, BED_WALL)), ((SPLIT, SOUTH), (WING_EAST, SOUTH)),
                 ((WING_EAST, SOUTH), (WING_EAST, BED_WALL)), ((SPLIT, BED_WALL), (WING_EAST, BED_WALL)))
door_corners = [(v.min(0), v.max(0)) for v in (np.vstack([building.local(t.world(q.v)) for q in t.parts])
                                               for t in p.doors + [front_door])]
saving.check(SAVE_PICKUP, SAVE_POINT, bedroom_walls, door_corners)
assert math.dist(SAVE_PICKUP[:2], wardrobe.spot[:2]) > saving.REACH + 0.2, 'the wardrobe scene would start a save'
away = p.world(SAVE_POINT)[0] - p.world(SAVE_PICKUP)[0]
HEADING = math.degrees(math.atan2(-away[0], away[1])) % 360  # CJ looks away from the icon
DOOR_LINES = ['Door%d=%d, %s' % (n + 1, t.number, xyz(t.position)) for n, t in enumerate((front_door, back_door))]
p.ini = '''[Indoor.HouseTierraRobada]
Box=%(main)s
Rotation=%(angle).2f
Name=SVCUNT
Sky=12
Windows=1

[Indoor.HouseTierraRobadaWing]
Box=%(wing)s
Rotation=%(angle).2f
Name=SVCUNT
Sky=12
Windows=1

[SavePoint.HouseTierraRobada]
Slot=5
Pickup=%(pickup)s
Point=%(point)s,%(heading).1f
Vanilla=2342.873,-1063.939,1048.523,2339.254,-1063.86,1048.023,90.773
Radius=60

; shut until the house is bought (property 24: $Property_Bought_Flags[24] = 1, at byte 2912 + 4 * 24)
[LockedDoors.HouseTierraRobada]
Bit=3008,0
%(doors)s

[SwingDoors.HouseTierraRobada]
%(swing)s
''' % {'main': turned_box(WEST, SOUTH, SPLIT, NORTH), 'wing': turned_box(SPLIT, SOUTH, WING_EAST, WING_NORTH), 'angle': ANGLE % 180,
       'pickup': at_(*SAVE_PICKUP), 'point': at_(*SAVE_POINT), 'heading': HEADING, 'doors': '\n'.join(DOOR_LINES),
       'swing': DOOR_LINES[0] + ', -88,88'}  # p.door writes the lines of the other doors
p.ini += wardrobe.zone
music.add(p, 'radio', RADIO_AT, 'K-DST', hours=(0, 0), volume=0.4, reach=10)  # nobody lives here now, so it starts only by hand

# ---- what must work
p.explain('des_woodslats2 on ar_pardee_shell is mirrored', 'plain boards without text, inside the two doorways and around the back door')
p.street = p.world((5.2, -10.3, 0.1))[0]
p.opening((FRONT_DOOR[0], -8.392, FLOOR - 0.03), (FRONT_DOOR[1], SOUTH, OUTER_TOP))
p.opening((BACK_DOOR[0], NORTH, FLOOR - 0.03), (BACK_DOOR[1], 6.49, BACK_TOP))
for (axis, glass_at, inner, (a, b), (z0, _)) in WINDOWS:
    outer = glass_at + (-0.02 if inner > glass_at else 0.02)
    low, high = sorted((inner, outer))
    p.opening(*(((low, a, z0), (high, b, TOP)) if axis == 0 else ((a, low, z0), (b, high, TOP))), axis)
spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'inside the front door': spot(0.1, -6.6), 'couch': spot(-0.7, -4.2), 'desk': spot(1.0, -4.6),
           'middle room': spot(0.2, -1.3), 'bee suits': spot(3.2, -1.9), 'pantry': spot(-2.5, 0.2), 'bathroom': spot(-2.0, -1.8),
           'kitchen table': spot(-0.4, 2.2), 'range': spot(-2.0, 4.1), 'sink': spot(2.4, 5.2), 'back door': spot(0.0, 4.6),
           'honey house': spot(5.3, 2.0), 'extractor': spot(6.8, 0.5), 'far stacks': spot(9.0, -1.5),
           'bottling table': spot(7.6, 2.8), 'bedroom': spot(5.5, -6.8), 'bed': spot(7.4, -4.8),
           'wardrobe': p.world(wardrobe.spot)[0], 'save point': spot(*SAVE_POINT[:2]), 'save icon': spot(*SAVE_PICKUP[:2])}
eye = lambda x, y: p.world((x, y, FLOOR + 1.65))[0]
EYES = [eye(*q) for q in ((0.0, -7.0), (0.0, -3.9), (-3.0, -7.5), (3.4, -7.5), (0.0, -1.3), (3.0, -0.3), (-2.5, -1.8), (-2.4, 0.2),
                          (0.0, 1.8), (-2.0, 4.0), (0.0, 5.2), (2.4, 5.0), (-3.2, 2.5), (5.2, 2.0), (6.3, -1.6), (8.8, 1.8),
                          (9.0, -1.6), (5.0, -6.8), (7.4, -6.2), (9.6, -6.8))]


def shot(eye_at, target, fov=85, size=(800, 500), cut_at=None):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov,
                         cut=None if cut_at is None else building.position[2] + cut_at)


Z = FLOOR
VIEWS = {
    'sitting': ((0.9, -7.7, Z + 1.85), (-2.8, -4.0, Z + 0.6)), 'desk': ((-1.0, -7.4, Z + 1.85), (3.0, -4.0, Z + 0.7)),
    'sitting_back': ((-3.6, -3.9, Z + 1.85), (1.0, -7.8, Z + 0.8)), 'middle': ((-1.0, -3.0, Z + 1.85), (3.5, -0.2, Z + 0.7)),
    'middle_frames': ((0.0, 0.5, Z + 1.85), (2.6, -3.0, Z + 0.6)), 'pantry': ((-1.55, 0.55, Z + 1.75), (-4.0, -0.1, Z + 0.8)),
    'bathroom': ((-1.55, -2.9, Z + 1.85), (-3.8, -1.3, Z + 0.5)), 'kitchen': ((3.6, 1.6, Z + 1.95), (-2.6, 4.2, Z + 0.6)),
    'kitchen_sink': ((-3.3, 1.5, Z + 1.95), (2.2, 5.2, Z + 0.7)), 'kitchen_back': ((0.6, 5.6, Z + 1.95), (-1.0, 1.0, Z + 0.7)),
    'honey': ((4.5, 2.4, Z + 1.95), (8.8, -1.8, Z + 0.6)), 'honey_back': ((9.6, -1.9, Z + 1.95), (5.6, 3.0, Z + 0.7)),
    'honey_jars': ((5.6, -0.8, Z + 1.85), (10.4, 2.6, Z + 0.8)), 'honey_tray': ((8.6, 1.8, Z + 1.95), (5.0, -3.0, Z + 0.7)),
    'bed': ((4.6, -7.8, Z + 1.95), (9.4, -4.2, Z + 0.5)), 'bed_window': ((9.9, -5.0, Z + 1.95), (6.4, -8.0, Z + 0.7)),
    'wardrobe': ((8.0, -7.8, Z + 1.8), (5.4, -3.8, Z + 0.9)), 'front': ((5.0, -18.0, 2.6), (1.0, -8.0, 1.6), 65),
    'porch': ((6.5, -12.5, 2.4), (0.5, -8.3, 1.4), 75), 'back': ((5.0, 15.0, 2.6), (0.0, 6.0, 1.6), 65),
    'east': ((20.0, -10.0, 3.0), (8.0, -3.0, 1.5), 65), 'west': ((-17.0, -6.0, 2.8), (-4.0, -1.0, 1.5), 65),
}
PLAN = ((3.2, -1.6, 22.0), (3.2, -1.55, 0.0), 58, CEILING - 0.05)

if __name__ == '__main__':
    # With the argument "views" or "progress" we only draw pictures, so that each run stays short.
    if 'views' in sys.argv:
        os.makedirs(os.path.join(OUT, 'tmp'), exist_ok=True)
        for name, v in VIEWS.items():
            if len(sys.argv) == 2 or name in sys.argv:
                shot(v[0], v[1], v[2] if len(v) > 2 else 85, (1600, 1000)).save(os.path.join(OUT, 'tmp', name + '.png'))
    elif 'plan' in sys.argv:
        shot(PLAN[0], PLAN[1], PLAN[2], (1600, 1600), PLAN[3]).save(os.path.join(OUT, 'tmp', 'plan.png'))
    elif 'progress' in sys.argv:
        os.makedirs(OUT, exist_ok=True)
        image = Image.new('RGB', (1600, 900), (30, 30, 30))
        for i, name in enumerate(('porch', 'sitting', 'kitchen', 'honey', 'middle', 'bed')):
            v = VIEWS[name]
            image.paste(shot(v[0], v[1], v[2] if len(v) > 2 else 85, (533, 450)), (533 * (i % 3), 450 * (i // 3)))
        image.save(os.path.join(OUT, 'progress.png'))
    else:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
