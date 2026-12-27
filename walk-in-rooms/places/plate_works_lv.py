"""A small works that stamps licence plates and souvenir plates for tourists, in the low shop `genshop01_lvs` between the two long
arcades on the road through the south of Las Venturas.

The painted front has two doors and two windows, and all four become real. The building is 17 m deep and wide, so we close the back
with a wall: the room is 5.7 m deep and as wide as the front. The south half is for customers: the counter with the till near the
door, the wall of finished plates, a stand of name plates and two chairs. The north half is the works: the stamping press in its
safety cage, the trays of blanks, the drawers of letters and numbers, the paint bench, the roller and the drying racks.

In the frame of the building the street is at +x."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import cut
import dff
import flat
import life
import moving
import music
import pictures
import scene
import sets
from place import Place

p = Place('PlateWorksLV', 'genshop01_lvs', (1850.4, 1014.5), 101200)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'PlateWorksLV')

GROUND = -3.008                     # the pavement before the doors
F = GROUND + 0.08                   # the floor of the room
C = F + 3.10                        # the ceiling
X0, X1 = 1.20, 6.90                 # the back wall and the inner face of the front wall
Y0, Y1 = -8.45, 8.50
FRONT = 7.06                        # the painted front of the building
DOORS_Y = ((-7.055, -5.615), (1.615, 3.055))
DOOR_TOP = F + 2.39
WINDOWS = ((-3.20, 4.60, 3), (5.475, 4.55, 3))   # middle, width, panes
SILL, HIGH = 1.23, 1.20             # of the windows, over the floor

# ---- 1. The building: cut the painted doors and windows, and take the room out of it.
CUTS = [((6.5, a, F), (7.2, b, DOOR_TOP)) for a, b in DOORS_Y]
CUTS += [((6.5, y - w / 2, F + SILL), (7.2, y + w / 2, F + SILL + HIGH)) for y, w, _ in WINDOWS]
parts, solid = list(p.building.parts), p.building.collision
for low, high in CUTS:
    parts = [cut.part(q, low, high) for q in parts]
    solid = cut.collision(solid, low, high)
solid = cut.collision(solid, (X0, Y0, -3.05), (X1, Y1, C))
p.change_building(parts, solid)


# ---- 2. Textures.
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise(width, height, colour, amount, seed, blur=0.6):
    rng = np.random.default_rng(seed)
    a = np.array(colour, float) + rng.normal(0, amount, (height, width, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))


def blocks(colour, seed):
    """Painted cinder blocks, four courses of 40 cm in one picture of 1.6 m."""
    image = noise(128, 128, colour, 7, seed, 0.8)
    d = ImageDraw.Draw(image)
    joint = tuple(c * 84 // 100 for c in colour)
    for row in range(8):
        y = row * 16
        d.line((0, y, 128, y), fill=joint)
        for x in range(16 * (row % 2), 128, 32):
            d.line((x, y, x, y + 16), fill=joint)
    return image


def concrete():
    image = noise(256, 256, (132, 128, 120), 9, 3, 0.9)
    d = ImageDraw.Draw(image, 'RGBA')
    rng = random.Random(4)
    for _ in range(26):
        x, y, r = rng.randrange(20, 236), rng.randrange(20, 236), rng.randrange(3, 14)
        d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=rng.choice(((60, 52, 44, 45), (176, 170, 158, 40), (40, 30, 70, 30))))
    d.line((0, 0, 255, 0), fill=(92, 88, 82, 255), width=2)
    d.line((0, 0, 0, 255), fill=(92, 88, 82, 255), width=2)
    return image.filter(ImageFilter.GaussianBlur(0.5))


def wire():
    """The mesh of the safety cage. Between the wires one looks through."""
    image = Image.new('RGBA', (128, 128), (150, 152, 150, 0))
    d = ImageDraw.Draw(image)
    for i in range(0, 129, 16):
        d.line((i, 0, i, 128), fill=(188, 190, 186, 255), width=2)
        d.line((0, i, 128, i), fill=(160, 162, 160, 255), width=2)
    return image


def fit_text(d, box, text, size, fill, face='arialbd'):
    """Text in the middle of a box, as large as `size` allows."""
    x0, y0, x1, y1 = box
    while d.textlength(text, font=font(size, face)) > (x1 - x0) * 0.92:
        size -= 1
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=font(size, face), fill=fill, anchor='mm')


# The finished plates: the line above, the number, the line below, the paint and the letters. All numbers are invented.
CREAM, NAVY, WHITE_, BLACK, RED, GREEN, GOLD = (240, 232, 205), (28, 44, 92), (238, 238, 232), (28, 28, 30), (168, 36, 34), (40, 98, 62), (232, 178, 40)
PLATES = [
    ('LOS SANTOS', '4LS 2718', 'SAN ANDREAS', WHITE_, NAVY), ('SAN FIERRO', 'FGB 0413', 'THE BAY', NAVY, CREAM),
    ('LAS VENTURAS', 'LV 77 031', 'DESERT CITY', GOLD, BLACK), ('ANGEL PINE', 'PNE 560', 'TIMBER COUNTRY', GREEN, CREAM),
    ('BLUEBERRY', 'BRY 1186', 'RED COUNTY', CREAM, RED), ('DILLIMORE', 'DLM 402', 'RED COUNTY', CREAM, NAVY),
    ('PALOMINO CREEK', 'PLC 9035', 'SAN ANDREAS', WHITE_, GREEN), ('MONTGOMERY', 'MTG 227', 'SAN ANDREAS', NAVY, GOLD),
    ('BAYSIDE', 'BAY 6148', 'TIERRA ROBADA', WHITE_, NAVY), ('FORT CARSON', 'FCN 815', 'BONE COUNTY', GOLD, RED),
    ('EL QUEBRADOS', 'QBR 3309', 'TIERRA ROBADA', RED, CREAM), ('LAS BARRANCAS', 'LBS 172', 'TIERRA ROBADA', CREAM, BLACK),
    ('MOUNT CHILIAD', 'TOP 1526', 'WHETSTONE', GREEN, WHITE_), ('FERN RIDGE', 'FRN 648', 'RED COUNTY', WHITE_, BLACK),
    ('SAN ANDREAS', 'TONY', 'LOS SANTOS', BLACK, GOLD), ('SAN ANDREAS', 'LINDA', 'SAN FIERRO', WHITE_, RED),
    ('SAN ANDREAS', 'BOBBY 7', 'ANGEL PINE', NAVY, WHITE_), ('SAN ANDREAS', 'CARLA', 'LAS VENTURAS', RED, WHITE_),
    ('SAN ANDREAS', 'DAD', 'NUMBER ONE', GOLD, NAVY), ('SAN ANDREAS', 'MARIA', 'LOS SANTOS', CREAM, GREEN),
    ('SAN ANDREAS', 'BIG RIG', 'FLINT COUNTY', BLACK, CREAM), ('SAN ANDREAS', 'JUST WED', 'LAS VENTURAS', WHITE_, GOLD),
    ('SAN ANDREAS', 'GRANDPA', 'BONE COUNTY', GREEN, GOLD), ('LAS VENTURAS', 'BROKE', 'ASK ME HOW', CREAM, BLACK),
    ('SAN ANDREAS', 'KENNY', 'SAN FIERRO', NAVY, CREAM), ('SAN ANDREAS', 'ROSA', 'LAS PAYASADAS', RED, CREAM),
    ('ROCKSHORE', 'RSW 2094', 'LAS VENTURAS', WHITE_, NAVY), ('WHITEWOOD', 'WWE 731', 'LAS VENTURAS', GOLD, BLACK),
]
JOKE = 23
SOUVENIRS = 28      # the cells after the plates: a picture with a greeting
# A second sheet, so that the wall never shows the same plate twice. Its plates have the numbers 32 and up.
PAINTS = ((WHITE_, NAVY), (CREAM, RED), (NAVY, GOLD), (GOLD, BLACK), (GREEN, CREAM), (RED, CREAM), (BLACK, CREAM), (CREAM, GREEN))
_rng = random.Random(77)
TOWNS = (('LOS SANTOS', 'LSA', 'SAN ANDREAS'), ('SAN FIERRO', 'SFR', 'THE BAY'), ('LAS VENTURAS', 'LVA', 'THE STRIP'),
         ('ANGEL PINE', 'ANP', 'WHETSTONE'), ('BLUEBERRY', 'BBY', 'RED COUNTY'), ('PALOMINO CREEK', 'PCK', 'RED COUNTY'),
         ('BONE COUNTY', 'BNC', 'THE DESERT'), ('BAYSIDE', 'BSD', 'MARINA'), ('MONTGOMERY', 'MGY', 'RED COUNTY'),
         ('DILLIMORE', 'DIL', 'RED COUNTY'), ('FLINT COUNTY', 'FLT', 'SAN ANDREAS'), ('PRICKLE PINE', 'PKP', 'LAS VENTURAS'),
         ('IDLEWOOD', 'IDW', 'LOS SANTOS'), ('DOHERTY', 'DHY', 'SAN FIERRO'), ('PILGRIM', 'PLG', 'LAS VENTURAS'),
         ('VERONA BEACH', 'VBH', 'LOS SANTOS'), ('CHINATOWN', 'CHT', 'SAN FIERRO'), ('REDSANDS', 'RDS', 'LAS VENTURAS'),
         ('EASTER BASIN', 'EBS', 'SAN FIERRO'), ('LAS PAYASADAS', 'PYS', 'TIERRA ROBADA'))
MORE = [(town, '%s %0*d' % (code, 3 + i % 2, _rng.randrange(100, 999 if i % 2 == 0 else 9999)), region, *PAINTS[(i * 3) % 8])
        for i, (town, code, region) in enumerate(TOWNS)]
MORE += [('SAN ANDREAS', name, town, *PAINTS[(i * 5 + 1) % 8]) for i, (name, town) in enumerate((
    ('DANNY', 'LOS SANTOS'), ('SUSIE', 'BAYSIDE'), ('BIG AL', 'LAS VENTURAS'), ('NANA', 'DILLIMORE'), ('PEDRO', 'EL QUEBRADOS'),
    ('JENNY', 'SAN FIERRO'), ('THE BOSS', 'LAS VENTURAS'), ('MIKE 2', 'BLUEBERRY'), ('DOLLY', 'FORT CARSON'), ('SURF', 'SANTA MARIA'),
    ('HONEY', 'ANGEL PINE'), ('RAY', 'MONTGOMERY')))]
NAMES = [14, 15, 16, 17, 18, 19, 21, 22, 24, 25, 20, 26] + list(range(52, 64))      # the plates with a first name


def stamped(entry, seed):
    top, number, bottom, paint, ink = entry
    image = noise(256, 128, paint, 3, seed)
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((5, 5, 250, 122), 12, outline=ink, width=4)
    fit_text(d, (20, 10, 236, 36), top, 22, ink)
    fit_text(d, (10, 36, 246, 94), number, 56, ink, 'impact')
    fit_text(d, (20, 94, 236, 118), bottom, 18, ink)
    for x, y in ((24, 20), (231, 20), (24, 107), (231, 107)):
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(70, 70, 72), outline=(190, 190, 190))
    return image


def plate_sheet(entries):
    sheet = Image.new('RGB', (1024, 1024), (128, 128, 128))
    for k, entry in enumerate(entries):
        sheet.paste(stamped(entry, 40 + k), ((k % 4) * 256, (k // 4) * 128))
    return sheet


def with_souvenirs(sheet):
    views = (('GREETINGS FROM', 'LAS VENTURAS', pictures.photo((2120, 1050, 40), (2050, 1300, 30), (256, 128), 220)),
             ('GREETINGS FROM', 'MOUNT CHILIAD', pictures.photo((-2000, -1250, 180), (-2320, -1640, 330), (256, 128), 250, lod=True)))
    for i, (above, name, view) in enumerate(views):
        image = view.convert('RGB')
        d = ImageDraw.Draw(image)
        d.rectangle((0, 0, 255, 26), fill=CREAM)
        fit_text(d, (0, 0, 256, 26), above, 19, RED)
        d.rectangle((0, 98, 255, 127), fill=NAVY)
        fit_text(d, (0, 98, 256, 127), name, 24, CREAM)
        d.rounded_rectangle((3, 3, 252, 124), 10, outline=WHITE_, width=4)
        k = SOUVENIRS + i
        sheet.paste(image, ((k % 4) * 256, (k // 4) * 128))
    return sheet


def sign(size, lines, paint, ink, seed=3, face='arialbd', border=True):
    """lines: (text, size). The lines share the height by their sizes."""
    image = noise(size[0], size[1], paint, 3, seed)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((4, 4, size[0] - 5, size[1] - 5), outline=ink, width=4)
    high = sum(s * 1.3 for _, s in lines)
    assert high <= size[1] - 6, 'too high: ' + lines[0][0]
    y = (size[1] - high) / 2
    for text, s in lines:
        fit_text(d, (8, y, size[0] - 8, y + s * 1.3), text, s, ink, face)
        y += s * 1.3
    return image


SIGNS = {
    'header': sign((512, 96), (('PLATES FROM ALL OVER THE STATE', 34),), NAVY, CREAM),
    'prices': sign((384, 256), (('PRICES', 40), ('Name plate ........ $6', 28), ('Town souvenir ... $4', 28), ('Pair for a car ... $15', 28),
                                ('While you wait', 30)), CREAM, NAVY),
    'guard': sign((384, 128), (('GUARD DOWN', 42), ('before you pedal', 32)), (232, 184, 30), BLACK),
    'wet': sign((256, 96), (('WET PAINT', 40),), WHITE_, RED),
    **{'drawer%d' % i: sign((128, 64), ((text, 32),), CREAM, BLACK, border=False) for i, text in enumerate(
        ('A B', 'C D', 'E F', 'G H', 'I J', 'K L', 'M N', 'O P', 'Q R', 'S T', 'U V', 'W X', 'Y Z', '0 - 4', '5 - 9'))},
    'names': sign((384, 96), (('FIND YOUR NAME', 40),), RED, CREAM),
    'note': sign((256, 192), (('Order for Friday:', 26), ('12 x GOLF CLUB', 26), ('gold on green', 26), ('- ring first', 26)),
                 (236, 224, 150), NAVY, face='segoepr', border=False),
    'outside': sign((1024, 160), (('SAN ANDREAS PLATE WORKS', 70), ('name plates and souvenirs while you wait', 34)), CREAM, NAVY, face='georgiab'),
}


def atlas(images, side=1024):
    sheet, rects, x, y, row = Image.new('RGB', (side, side), (128, 128, 128)), {}, 0, 0, 0
    for name, image in sorted(images.items(), key=lambda q: -q[1].height):
        if x + image.width > side:
            x, y, row = 0, y + row + 4, 0
        assert y + image.height <= side, 'the signs do not fit'
        sheet.paste(image, (x, y))
        rects[name] = ((x + 0.5) / side, (y + 0.5) / side, (x + image.width - 0.5) / side, (y + image.height - 0.5) / side)
        x, row = x + image.width + 4, max(row, image.height)
    return sheet, rects


SIGN_SHEET, RECTS = atlas(SIGNS)
PLATE = p.texture('ar_pw_plates', with_souvenirs(plate_sheet(PLATES)))
PLATE2 = p.texture('ar_pw_plates2', plate_sheet(MORE))
PAPER = p.texture('ar_pw_signs', SIGN_SHEET)
WALL = p.texture('ar_pw_wall', blocks((214, 205, 180), 1), plain=True)
DADO = p.texture('ar_pw_dado', blocks((76, 108, 104), 2), plain=True)
FLOOR = p.texture('ar_pw_floor', concrete(), plain=True)
CEIL = p.texture('ar_pw_ceil', noise(64, 64, (206, 204, 196), 5, 7), plain=True)
WIRE = p.texture('ar_pw_wire', wire(), plain=True)
TRIM = p.texture('ar_pw_paint', noise(16, 16, (210, 208, 200), 2, 8), plain=True)

# ---- 3. The shell of the room.
m = flat.Model(p)
holes = [(a, b, F, DOOR_TOP) for a, b in DOORS_Y] + [(y - w / 2, y + w / 2, F + SILL, F + SILL + HIGH) for y, w, _ in WINDOWS]
for axis, at, span, facing, cuts in ((0, X0, (Y0, Y1), 1, ()), (0, X1, (Y0, Y1), -1, holes), (1, Y0, (X0, X1), 1, ()), (1, Y1, (X0, X1), -1, ())):
    m.wall(axis, at, span, F + 1.1, facing, DADO, cuts, uv=0.625, base=F)
    m.wall(axis, at, span, C, facing, WALL, cuts, uv=0.625, base=F + 1.1)
m.rect(2, F, (X0, Y0), (X1, Y1), 1, FLOOR, 0.5, solid=True)
m.rect(2, C, (X0, Y0), (X1, Y1), -1, CEIL, 0.5, light=(190, 135), solid=True)
for a, b in DOORS_Y:
    m.reveal(0, (a, b, F, DOOR_TOP), X1, FRONT, TRIM, floor=FLOOR)
    m.rect(0, FRONT, (a, GROUND - 0.02), (b, F), 1, FLOOR, 0.5)                        # the step
# The outer skin of the back and the sides. Without it one could look into the room from behind the neighbours.
for axis, at, span, facing in ((0, X0 - 0.1, (Y0, Y1), -1), (1, Y0 - 0.1, (X0, FRONT), -1), (1, Y1 + 0.1, (X0, FRONT), 1)):
    m.wall(axis, at, span, C, facing, CEIL, base=F, solid=False)
m.make('ar_plateworks_shell')

doors = [p.door('shop', (FRONT - 0.09, a - 0.03, F), 90) for a, b in DOORS_Y]
for i, (y, width, panes) in enumerate(WINDOWS):
    sets.window(p, (X1, y, F), 180, width=width, sill=SILL, height=HIGH, wall=FRONT - X1, panes=panes, frame=(186, 192, 196), drapes=None, seed=i)
for a, b in DOORS_Y:
    p.opening((X1, a, F), (FRONT, b, DOOR_TOP), axis=0)

# The name of the works on the band over the doors.
board = flat.Model(p)
u0, v0, u1, v1 = RECTS['outside']
board.face([(8.095, -4.2, 0.95), (8.095, 4.2, 0.95), (8.095, 4.2, 2.27), (8.095, -4.2, 2.27)], (1, 0, 0), PAPER,
           lambda pts: np.array([(u0 if q[1] < 0 else u1, v1 if q[2] < 1.6 else v0) for q in pts]), light=(178, 126))
p.wall_sign([dff.merge(board.parts())], (0, 0, 0))

# ---- 4. Furniture, in the frame of the building, z from the floor.
S = sets.Set(p, 'works', (0, 0, F), 270, 5)           # turned like this, the set has the coordinates of the building
M = S.mesh
W, STEEL, WOOD, DARK = sets.WHITE, sets.STEEL, sets.WOOD, sets.DARK
ALU, YELLOW, MACHINE, IRON = (196, 200, 204), (232, 184, 30), (70, 104, 82), (84, 86, 92)


def box(low, high, colour=(255, 255, 255), texture=W, solid=False, **options):
    M.box(low, high, texture, colour, solid=solid, **options)


def rod(a, b, radius, colour, texture=W, sides=6, **options):
    M.rod(a, b, radius, texture, colour, sides=sides, **options)


def picture(centre, normal, width, height, uv, texture, up=(0, 0, 1)):
    n = np.asarray(normal, float)
    n /= np.linalg.norm(n)
    up = np.asarray(up, float) - n * np.dot(up, n)
    up /= np.linalg.norm(up)
    right = np.cross(up, n)
    c = np.asarray(centre, float)
    corners = [c + right * width / 2 * i + up * height / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    u0, v0, u1, v1 = uv
    M.face(corners, n, texture, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.05)


def plate(k, centre, normal, width=0.30, up=(0, 0, 1)):
    sheet, k = (PLATE2, k - 32) if k >= 32 else (PLATE, k)
    x, y = (k % 4) * 256, (k // 4) * 128
    picture(centre, normal, width, width / 2, ((x + 1) / 1024, (y + 1) / 1024, (x + 255) / 1024, (y + 127) / 1024), sheet, up)


def paper(name, centre, normal, width, up=(0, 0, 1)):
    image = SIGNS[name]
    picture(centre, normal, width, width * image.height / image.width, RECTS[name], PAPER, up)


def legs(x0, y0, x1, y1, high, colour=IRON, thick=0.045):
    for x in (x0, x1 - thick):
        for y in (y0, y1 - thick):
            box((x, y, 0), (x + thick, y + thick, high), colour, STEEL, skip='zZ')


def table(x0, y0, x1, y1, high, top=(170, 140, 100), texture=WOOD):
    legs(x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, high - 0.05)
    box((x0, y0, high - 0.05), (x1, y1, high), top, texture, tile=0.8)
    M.solid((x0, y0, 0), (x1, y1, high))


# The wall of finished plates, behind the counter.
rng = random.Random(9)
order = [k for k in range(28) if k != JOKE] + list(range(32, 64))
rng.shuffle(order)
order.insert(1 * 12 + 7, JOKE)
for i, k in enumerate(order):
    row, col = divmod(i, 12)
    y = -8.00 + col * 0.55 + (0.012 if row % 2 else -0.012) * rng.random()
    plate(k, (X0 + 0.012, y, 1.20 + row * 0.25), (1, 0, 0), 0.40)
paper('header', (X0 + 0.012, -4.95, 2.66), (1, 0, 0), 3.0)
# A low cupboard with the boxes for the parcels, under the plates.
box((X0, -8.45, 0), (X0 + 0.34, -5.0, 0.86), (150, 112, 74), WOOD, solid=True)
for i in range(6):
    box((X0 + 0.34, -8.36 + 0.57 * i, 0.08), (X0 + 0.352, -7.86 + 0.57 * i, 0.78), (128, 94, 62), WOOD, skip='x')
    box((X0 + 0.352, -7.99 + 0.57 * i, 0.55), (X0 + 0.37, -7.92 + 0.57 * i, 0.58), (200, 180, 120), STEEL)
for i, (y, w, h) in enumerate(((-7.9, 0.5, 0.16), (-7.3, 0.34, 0.24), (-5.6, 0.42, 0.12))):
    box((X0 + 0.04, y, 0.86), (X0 + 0.28, y + w, 0.86 + h), (176, 138, 92), W)

# The counter, with the till near the door.
sets.counter(p, (3.05, -6.30, F), 0, width=2.3, height=0.96, front=WOOD, front_colour=(120, 84, 58), top=WOOD, top_colour=(196, 168, 126),
             style='panels', till=False, items=('bell',), seed=3)
till = S.game(2369, 3.30, -5.72, 0.96, spin=90)
for k, n in enumerate((0, 14, 2)):              # plates on the front of the counter
    plate(n, (3.735, -7.05 + 0.75 * k, 0.55), (1, 0, 0), 0.42)
for k in range(3):                              # a pile of finished ones that wait for their owner
    box((3.20, -6.95, 0.96 + 0.012 * k), (3.36, -6.65, 0.97 + 0.012 * k), ALU, STEEL)
plate(16, (3.28, -6.80, 0.998), (0, 0, 1), 0.29, up=(-1, 0, 0))
box((3.14, -6.35, 0.96), (3.42, -6.10, 0.972), (232, 228, 214))     # the order book
box((3.16, -6.33, 0.972), (3.27, -6.12, 0.975), (90, 90, 130))
paper('prices', (3.80, -8.438, 1.75), (0, 1, 0), 0.85)

# Two chairs for those who wait.
for x in (4.55, 5.30):
    chair = S.game(2121, x, -8.10, 0, spin=180)
    S.solid_game(chair, x, -8.10)

# The stand of name plates, seen from both sides.
RX, RY0, RY1 = 4.60, -3.75, -2.05
for y in (RY0, RY1):
    rod((RX, y, 0), (RX, y, 1.62), 0.022, IRON, STEEL)
    box((RX - 0.26, y - 0.025, 0), (RX + 0.26, y + 0.025, 0.035), IRON, STEEL)
box((RX - 0.012, RY0, 0.50), (RX + 0.012, RY1, 1.40), (58, 44, 36), WOOD)
M.solid((RX - 0.14, RY0, 0), (RX + 0.14, RY1, 1.45))
for side in (-1, 1):
    for i, k in enumerate(NAMES[12:] if side > 0 else NAMES[:12]):
        row, col = divmod(i, 3)
        plate(k, (RX + side * 0.016, RY0 + 0.30 + 0.55 * col, 0.64 + 0.22 * row), (side, 0, 0), 0.40)
    paper('names', (RX + side * 0.016, (RY0 + RY1) / 2, 1.52), (side, 0, 0), 0.95)
box((RX - 0.012, -3.40, 1.40), (RX + 0.012, -2.40, 1.64), (150, 40, 36))

# The souvenirs in the south window, turned to the street.
table(6.32, -4.90, 6.80, -1.35, 0.90, top=(150, 60, 50), texture=W)
for i, k in enumerate((SOUVENIRS, 12, SOUVENIRS + 1, 2, SOUVENIRS, 8, SOUVENIRS + 1)):
    y = -4.62 + 0.50 * i
    plate(k, (6.52, y, 1.04), (-1, 0, 0.35), 0.40)
    M.face([(6.495, y - 0.2, 0.95), (6.495, y + 0.2, 0.95), (6.562, y + 0.2, 1.135), (6.562, y - 0.2, 1.135)], (1, 0, 0.35), STEEL, ALU)
    box((6.54, y - 0.02, 0.90), (6.58, y + 0.02, 1.06), IRON, STEEL)
for i in range(5):                                   # blank boxes to carry one home, on the side of the room
    box((6.62, -4.6 + 0.66 * i, 0.90), (6.78, -4.24 + 0.66 * i, 0.93), (188, 152, 106))

# The packing table between the two halves: brown paper, string, and the parcels that wait.
table(3.30, -1.05, 4.90, -0.25, 0.84, top=(158, 120, 86))
rod((3.44, -0.95, 0.91), (3.44, -0.35, 0.91), 0.07, (168, 128, 82), sides=10)
for y in (-0.97, -0.33):
    box((3.40, y - 0.012, 0.84), (3.48, y + 0.012, 0.93), IRON, STEEL)
M.face([(3.45, -0.92, 0.843), (3.92, -0.92, 0.843), (3.92, -0.38, 0.843), (3.45, -0.38, 0.843)], (0, 0, 1), W, (180, 142, 96))
plate(20, (3.74, -0.65, 0.848), (0, 0, 1), 0.34, up=(-1, 0, 0))
rod((4.06, -0.45, 0.84), (4.06, -0.45, 0.93), 0.045, (214, 204, 176), sides=9)
for x, y, z, w, d, hh in ((4.25, -0.95, 0.84, 0.36, 0.24, 0.07), (4.27, -0.93, 0.91, 0.32, 0.20, 0.07), (4.45, -0.60, 0.84, 0.36, 0.24, 0.07)):
    box((x, y, z), (x + w, y + d, z + hh), (176, 136, 90))
    box((x + w / 2 - 0.006, y - 0.002, z), (x + w / 2 + 0.006, y + d + 0.002, z + hh + 0.002), (226, 218, 190))
for i in range(3):
    box((3.45 + 0.46 * i, -0.90, 0.16), (3.83 + 0.46 * i, -0.40, 0.40 - 0.06 * (i % 2)), (188, 152, 106))

# The stamping press, with its cage.
# the pedestal and the bed with the die
box((1.50, 1.95, 0), (2.40, 2.75, 0.12), IRON, STEEL)
box((1.62, 2.07, 0.12), (2.28, 2.63, 0.80), MACHINE)
box((1.50, 1.95, 0.80), (2.60, 2.75, 0.90), IRON, STEEL)
box((2.18, 2.15, 0.90), (2.54, 2.55, 0.94), (168, 170, 172), STEEL)
box((2.24, 2.20, 0.94), (2.48, 2.50, 0.955), ALU, STEEL)
# the column at the back, the head and the ram
box((1.45, 2.10, 0.90), (1.75, 2.60, 1.62), MACHINE)
box((1.40, 2.05, 1.55), (2.55, 2.65, 1.92), MACHINE)
rod((2.36, 2.35, 1.22), (2.36, 2.35, 1.55), 0.07, (190, 192, 196), STEEL, sides=8)
box((2.22, 2.18, 1.12), (2.50, 2.52, 1.22), IRON, STEEL)
for y in (2.14, 2.56):
    rod((2.50, y, 0.90), (2.50, y, 1.55), 0.022, (190, 192, 196), STEEL)
box((2.552, 2.27, 1.70), (2.556, 2.43, 1.77), (196, 164, 92), STEEL)
box((1.55, 2.05, 1.92), (1.95, 2.45, 2.12), (60, 80, 68))           # the motor
# the belt to the flywheel
rod((1.75, 2.62, 2.02), (1.90, 2.80, 1.98), 0.014, (26, 24, 22))
rod((1.75, 2.62, 2.02), (1.90, 2.80, 1.52), 0.014, (26, 24, 22))
# the pedal
box((2.62, 2.25, 0.03), (2.82, 2.45, 0.06), IRON, STEEL)
rod((2.40, 2.35, 0.10), (2.66, 2.35, 0.05), 0.018, IRON, STEEL)
rod((1.90, 2.62, 1.75), (1.90, 2.80, 1.75), 0.035, (190, 192, 196), STEEL)
M.solid((1.40, 1.95, 0), (2.60, 2.75, 2.12))
# the cage
CX0, CX1, CY0, CY1, CH = 1.24, 2.74, 1.50, 3.20, 2.20
posts = ((CX0, CY0), (CX1, CY0), (CX0, CY1), (CX1, CY1), (CX1, 1.90), (CX1, 2.80))
for x, y in posts:
    box((x - 0.025, y - 0.025, 0), (x + 0.025, y + 0.025, CH), YELLOW, solid=True)
for z in (0.10, CH - 0.04):
    for low, high in (((CX0, CY0), (CX1, CY0)), ((CX0, CY1), (CX1, CY1)), ((CX0, CY0), (CX0, CY1))):
        rod((*low, z), (*high, z), 0.018, YELLOW, sides=4)
    for a, b in ((CY0, 1.90), (2.80, CY1)):
        rod((CX1, a, z), (CX1, b, z), 0.018, YELLOW, sides=4)
rod((CX1, CY0, CH), (CX1, CY1, CH), 0.022, YELLOW, sides=4)
for z in (1.62, 2.12):                                              # the guard, pushed up over the opening
    rod((CX1 + 0.02, 1.90, z), (CX1 + 0.02, 2.80, z), 0.016, YELLOW, sides=4)
for low, high in (((CX0, CY0), (CX1, CY0)), ((CX0, CY1), (CX1, CY1)), ((CX0, CY0), (CX0, CY1))):
    M.solid((min(low[0], high[0]) - 0.01, min(low[1], high[1]) - 0.01, 0), (max(low[0], high[0]) + 0.01, max(low[1], high[1]) + 0.01, CH))
paper('guard', (CX1 + 0.035, 1.70, 1.45), (1, 0, 0), 0.36)
pane = sets.Mesh(S)


def mesh_panel(a, b, z0, z1):
    length = math.dist(a, b)
    n = np.array((b[1] - a[1], a[0] - b[0], 0.0))
    pane.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], n, WIRE, uv=[(0, z1 / 0.4), (length / 0.4, z1 / 0.4), (length / 0.4, z0 / 0.4), (0, z0 / 0.4)])


mesh_panel((CX0, CY0), (CX1, CY0), 0.10, CH - 0.04)
mesh_panel((CX0, CY1), (CX1, CY1), 0.10, CH - 0.04)
mesh_panel((CX0, CY0), (CX0, CY1), 0.10, CH - 0.04)
mesh_panel((CX1, CY0), (CX1, 1.90), 0.10, CH - 0.04)
mesh_panel((CX1, 2.80), (CX1, CY1), 0.10, CH - 0.04)
mesh_panel((CX1 + 0.02, 1.90), (CX1 + 0.02, 2.80), 1.62, 2.12)
pane.make(glass=True)
# a yellow line on the floor around the press
for low, high in (((X0, 1.22), (3.02, 1.28)), ((X0, 3.42), (3.02, 3.48)), ((2.96, 1.28), (3.02, 3.42))):
    M.face([(low[0], low[1], 0.004), (high[0], low[1], 0.004), (high[0], high[1], 0.004), (low[0], high[1], 0.004)], (0, 0, 1), W, YELLOW)

# The bench with the trays of blank plates, and the radio.
table(1.22, 3.60, 1.92, 4.95, 0.86, top=(150, 120, 86))
for i, y in enumerate((3.66, 4.09)):
    box((1.30, y, 0.86), (1.86, y + 0.38, 0.875), IRON, STEEL)
    for low, high in (((1.30, y), (1.86, y + 0.015)), ((1.30, y + 0.365), (1.86, y + 0.38)), ((1.30, y), (1.315, y + 0.38)), ((1.845, y), (1.86, y + 0.38))):
        box((low[0], low[1], 0.875), (high[0], high[1], 0.91), IRON, STEEL)
    for j in range(2):
        for k in range(4 + 3 * ((i + j) % 2)):
            box((1.34 + 0.25 * j, y + 0.04 + 0.006 * (k % 2), 0.875 + 0.009 * k), (1.54 + 0.25 * j, y + 0.34, 0.882 + 0.009 * k),
                ALU if k % 2 else (220, 224, 228), STEEL, skip='z')
for i in range(3):                                                  # sheets and boxes below
    box((1.34, 3.70 + 0.40 * i, 0.02), (1.82, 4.04 + 0.40 * i, 0.22 + 0.07 * (i % 2)), (176, 138, 92))
box((1.34, 4.54, 0.86), (1.52, 4.90, 1.06), (120, 40, 36))           # the radio
box((1.52, 4.58, 0.90), (1.528, 4.72, 1.02), (30, 30, 32), skip='x')
box((1.52, 4.76, 0.97), (1.528, 4.87, 1.02), (210, 200, 160), skip='x')
for y in (4.79, 4.84):
    rod((1.52, y, 0.92), (1.54, y, 0.92), 0.014, (200, 200, 205), STEEL, sides=6)
rod((1.40, 4.62, 1.06), (1.33, 4.95, 1.34), 0.004, (190, 190, 195), STEEL, sides=4)

# The drawers with the letters and numbers, and one of them open.
box((X0, 5.15, 0), (1.70, 6.85, 1.24), (86, 96, 104), STEEL, tile=1.0, solid=True)
box((X0, 5.13, 1.24), (1.73, 6.87, 1.28), (150, 112, 74), WOOD)
for row in range(5):
    for col in range(3):
        y, z = 5.19 + 0.55 * col, 0.08 + 0.23 * row
        open_ = (row, col) == (3, 1)
        x = 2.02 if open_ else 1.712
        box((x - 0.014, y, z), (x, y + 0.51, z + (0.14 if open_ else 0.20)), (150, 162, 172))
        box((x, y + 0.19, z + 0.03), (x + 0.02, y + 0.32, z + 0.05), (210, 190, 130), STEEL)
        paper('drawer%d' % ((4 - row) * 3 + col), (x + 0.002, y + 0.255, z + 0.095), (1, 0, 0), 0.14)
y, z = 5.19 + 0.55, 0.08 + 0.69
box((1.70, y + 0.02, z + 0.01), (2.006, y + 0.49, z + 0.03), IRON, STEEL)
for side in (y + 0.02, y + 0.47):
    box((1.70, side, z + 0.03), (2.006, side + 0.02, z + 0.17), IRON, STEEL)
for i in range(5):
    for j in range(8):
        box((1.73 + 0.052 * i, y + 0.06 + 0.050 * j, z + 0.03), (1.765 + 0.052 * i, y + 0.094 + 0.050 * j, z + 0.13 + 0.012 * ((i * 3 + j) % 3)),
            (204, 206, 210), STEEL, skip='z')
M.solid((1.70, y, z), (2.02, y + 0.51, z + 0.2))
for i in range(4):                                                  # dies that wait on top
    box((1.38 + 0.06 * (i % 2), 5.35 + 0.11 * i, 1.28), (1.45 + 0.06 * (i % 2), 5.41 + 0.11 * i, 1.35), (204, 206, 210), STEEL)
box((1.30, 6.20, 1.28), (1.62, 6.70, 1.40), (176, 138, 92))
paper('note', (X0 + 0.012, 5.60, 1.75), (1, 0, 0), 0.42)

# The shear that cuts the sheets to size.
table(1.25, 7.05, 1.95, 7.75, 0.82, top=(150, 154, 158), texture=STEEL)
box((1.30, 7.10, 0.82), (1.36, 7.70, 0.90), IRON, STEEL)
rod((1.33, 7.08, 0.92), (1.62, 7.66, 1.16), 0.022, (60, 62, 66), STEEL)
rod((1.62, 7.66, 1.16), (1.70, 7.82, 1.23), 0.032, (170, 40, 34))
box((1.45, 7.15, 0.82), (1.90, 7.55, 0.828), ALU, STEEL)

# The paint bench, where the letters get their colour by hand.
PX0, PY0, PX1, PY1 = 4.58, 4.55, 5.22, 6.05
table(PX0, PY0, PX1, PY1, 0.76, top=(176, 150, 112))
for k, (y, colour) in enumerate(((5.72, RED), (5.86, NAVY), (5.93, GOLD), (5.76, GREEN))):
    x = 4.78 + 0.22 * (k % 2) + 0.12 * (k // 2)
    rod((x, y, 0.76), (x, y, 0.88), 0.055, (180, 182, 186), STEEL, sides=9, caps=False)
    M.face([(x + 0.055 * math.cos(a), y + 0.055 * math.sin(a), 0.875) for a in np.arange(9) * 2 * math.pi / 9], (0, 0, 1), W, colour)
M.vessel((5.07, 5.45, 0.76), 0.11, 0.035, 0.045, 0.07, (190, 200, 200), (120, 130, 140), texture=W)
for k, (dx, dy) in enumerate(((0.05, 0.01), (-0.03, 0.04), (0.0, -0.05))):
    rod((5.07, 5.45, 0.80), (5.07 + dx, 5.45 + dy, 1.00), 0.006, (170, 130, 80), sides=4)
    rod((5.07 + dx, 5.45 + dy, 1.00), (5.07 + dx * 1.15, 5.45 + dy * 1.15, 1.035), 0.01, (RED, NAVY, BLACK)[k], sides=4)
plate(4, (4.79, 5.28, 0.763), (0, 0, 1), 0.30, up=(1, 0, 0))        # the one that is being painted, towards the painter
for k, y in enumerate((4.70, 4.90)):
    plate((7, 9)[k], (5.01, y, 0.763), (0, 0, 1), 0.28, up=(1, 0.2 * k, 0))
M.vessel((4.70, 4.88, 0.76), 0.095, 0.04, 0.042, 0.075, (206, 90, 60), (76, 50, 34), texture=W)
chair = S.game(2121, 4.02, 5.28, 0, spin=90)
S.solid_game(chair, 4.02, 5.28)

# The roller in the north window that lays the colour on the raised letters.
table(6.22, 4.30, 6.78, 5.95, 0.82, top=(150, 154, 158), texture=STEEL)
for x, z, r in ((6.40, 0.92, 0.075), (6.59, 0.92, 0.075), (6.50, 1.06, 0.055)):
    rod((x, 4.50, z), (x, 5.25, z), r, (40, 40, 46) if r > 0.06 else (168, 36, 34), sides=10)
    rod((x, 4.44, z), (x, 5.31, z), 0.014, (180, 182, 186), STEEL)
for y in (4.40, 5.31):
    box((6.33, y, 0.82), (6.67, y + 0.04, 1.13), MACHINE)
box((6.30, 5.42, 0.82), (6.72, 5.88, 0.85), IRON, STEEL)
M.face([(6.33, 5.45, 0.853), (6.69, 5.45, 0.853), (6.69, 5.85, 0.853), (6.33, 5.85, 0.853)], (0, 0, 1), W, (150, 34, 30))
for i in range(3):
    box((6.30, 4.45 + 0.45 * i, 0.04), (6.70, 4.80 + 0.45 * i, 0.30), (176, 138, 92))

# The drying racks on the north wall, with rows of painted plates.
rng = random.Random(21)
drying = [k for k in list(range(28)) + list(range(32, 64)) if k != JOKE]
rng.shuffle(drying)
for x0, x1 in ((2.25, 4.15), (4.35, 6.25)):
    for x in (x0, x1):
        for y in (8.02, 8.43):
            box((x - 0.022, y - 0.022, 0), (x + 0.022, y + 0.022, 1.95), IRON, STEEL, skip='z')
    for level, z in enumerate((0.25, 0.62, 0.99, 1.36, 1.73)):
        for y, h in ((8.05, 0.0), (8.26, 0.0), (8.40, 0.14)):
            rod((x0, y, z + h), (x1, y, z + h), 0.009, (176, 178, 182), STEEL, sides=4, caps=False)
        for i in range(5):
            if rng.random() < 0.12:
                continue
            k = drying.pop()
            x = x0 + 0.21 + 0.37 * i
            plate(k, (x, 8.24, z + 0.09), (0, -1, 0.3), 0.33)
            M.face([(x - 0.165, 8.217, z + 0.012), (x + 0.165, 8.217, z + 0.012), (x + 0.165, 8.269, z + 0.172), (x - 0.165, 8.269, z + 0.172)],
                   (0, 1, -0.3), STEEL, ALU)                     # the bare back
    M.solid((x0 - 0.03, 8.0, 0), (x1 + 0.03, 8.45, 1.95))
paper('wet', (4.25, 8.488, 2.25), (0, -1, 0), 0.55)

# Sheet metal on a pallet beside the works door.
for k in range(3):
    box((5.95, -0.55 + 0.42 * k, 0), (6.75, -0.41 + 0.42 * k, 0.09), (160, 124, 82), WOOD)
box((5.95, -0.55, 0.09), (6.75, 0.43, 0.13), (160, 124, 82), WOOD)
for k in range(9):
    box((6.00 + 0.012 * (k % 3), -0.50, 0.13 + 0.022 * k), (6.70 + 0.012 * (k % 3), 0.38, 0.148 + 0.022 * k), ALU if k % 2 else (216, 220, 224), STEEL)
M.solid((5.95, -0.55, 0), (6.75, 0.43, 0.33))

# A clock, a fire extinguisher, a board with the orders and a broom.
sets.picture(p, (X0, -0.20, F), 0, image=pictures.state_map(size=(256, 256)), name='ar_pw_map', width=0.95, height=0.95, z=1.78)
rod((X0, 0.72, 2.35), (X0 + 0.05, 0.72, 2.35), 0.19, (40, 40, 44), sides=14)
M.face([(X0 + 0.052, 0.72 + 0.165 * math.cos(a), 2.35 + 0.165 * math.sin(a)) for a in np.arange(14) * 2 * math.pi / 14], (1, 0, 0), W, (240, 238, 226))
for k in range(12):
    a = k * math.pi / 6
    rod((X0 + 0.055, 0.72 + 0.13 * math.sin(a), 2.35 + 0.13 * math.cos(a)), (X0 + 0.055, 0.72 + 0.155 * math.sin(a), 2.35 + 0.155 * math.cos(a)), 0.006, BLACK, sides=4)
rod((X0 + 0.06, 0.72, 2.35), (X0 + 0.06, 0.64, 2.40), 0.009, BLACK, sides=4)
rod((X0 + 0.06, 0.72, 2.35), (X0 + 0.06, 0.74, 2.48), 0.007, BLACK, sides=4)
rod((X0 + 0.09, 1.10, 0.55), (X0 + 0.09, 1.10, 1.00), 0.075, (180, 36, 30), sides=10)
rod((X0 + 0.09, 1.10, 1.00), (X0 + 0.09, 1.10, 1.08), 0.028, (30, 30, 32), sides=6)
rod((X0 + 0.09, 1.10, 1.06), (X0 + 0.16, 1.16, 0.90), 0.012, (30, 30, 32), sides=4)
box((X0, 1.04, 0.70), (X0 + 0.03, 1.16, 0.75), IRON, STEEL)
rod((1.30, 8.30, 0.06), (1.24, 8.42, 1.50), 0.016, (176, 130, 76))
box((1.22, 8.16, 0), (1.62, 8.30, 0.09), (170, 140, 70))
M.make()

# Lamps: flat office lights in one row.
sets.ceiling_lamps(p, (4.05, 0.0, F), 270, C - F, rows=4, columns=1, spacing=(2.2, 4.1), style='panel', seed=2)

# The flywheel of the press turns while somebody works.
wheel = flat.Model(p)
AXLE = np.array((1.90, 2.82, F + 1.75))
for i in range(14):
    a, b = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14
    ring = [np.array((math.cos(t) * r, 0, math.sin(t) * r)) for t, r in ((a, 0.30), (b, 0.30), (b, 0.23), (a, 0.23))]
    for y, f in ((0.03, 1), (-0.03, -1)):
        wheel.face([q + (0, y, 0) for q in ring], (0, f, 0), TRIM, lambda pts: pts[:, [0, 2]], light=(90, 70))
    rim = [ring[0] + (0, -0.03, 0), ring[1] + (0, -0.03, 0), ring[1] + (0, 0.03, 0), ring[0] + (0, 0.03, 0)]
    wheel.face(rim, ring[0] + ring[1], TRIM, lambda pts: pts[:, [0, 1]], light=(70, 55))
for low, high in (((-0.24, -0.015, -0.025), (0.24, 0.015, 0.025)), ((-0.025, -0.017, -0.24), (0.025, 0.017, 0.24)), ((-0.05, -0.05, -0.05), (0.05, 0.05, 0.05))):
    wheel.box(low, high, TRIM, light=(150, 105), solid=False)
for y in (-0.05, 0.05):
    wheel.rect(1, y, (-0.05, -0.05), (0.05, 0.05), 1 if y > 0 else -1, TRIM, light=(150, 105))
fly = p.make([dff.merge(wheel.parts())], tuple(AXLE), name='ar_plateworks_wheel')
moving.turn(p, fly, 'y', 240, hours=(8, 12, 13, 18))

music.add(p, 'radio', (1.55, 4.72, F + 0.96), 'K-DST', hours=(8, 18), volume=0.4, reach=12)

# ---- 5. The people: three who work here, and a visitor.
h = life.Home(p)
for name, x, y in (('street', 8.6, -6.33), ('inside', 6.0, -6.33), ('door', 5.2, -5.3), ('shop', 3.9, -4.55), ('behind', 2.55, -4.55),
                   ('clerk', 2.55, -5.9), ('by chairs', 4.55, -6.9), ('names', 5.45, -2.9), ('middle', 5.45, -0.9), ('past', 5.45, 0.55), ('works', 3.6, 0.7),
                   ('press', 3.45, 2.35), ('aisle', 3.45, 3.9), ('drawers', 2.60, 6.1), ('bench', 4.05, 3.95), ('racks', 4.2, 7.2)):
    h.point(name, x, y, F if x < 7 else GROUND)
h.link('street', 'inside', 'door', 'shop', 'behind', 'clerk')
h.link('door', 'by chairs')
h.link('door', 'names', 'middle', 'past', 'works', 'press', 'aisle', 'bench')
h.link('aisle', 'drawers')
h.link('drawers', 'racks')
h.spot('counter', 'clerk', (2.65, -6.25), (1, 0), 'stand', F)
h.spot('press', 'press', (3.10, 2.35), (-1, 0), 'stand', F)
h.spot('drawers', 'drawers', (2.35, 6.02), (-1, 0), 'look', F)
h.spot('paint', 'bench', (4.02, 5.28), (1, 0), 'at_table', F, up=0.08)
h.spot('wait', 'by chairs', (4.55, -8.10), (0, 1), 'sit', F, up=0.08)
h.spot('names', 'names', (5.20, -2.90), (-1, 0), 'look', F)
h.spot('rack', 'racks', (4.20, 7.55), (0, 1), 'look', F)
h.away(8.0, 14.0, GROUND)
h.away(8.4, 18.0, GROUND)
h.person(151, 'woman', {8: 'counter', 19: 'out'})
h.person(50, 'man', {8: 'press', 11: 'drawers', 13: 'press', 18: 'out'})
h.person(56, 'woman', {9: 'paint', 12: 'rack', 14: 'paint', 17: 'out'})
h.person(59, 'man', {10: 'wait', 11: 'names', 12: 'out', 14: 'names', 15: 'wait', 17: 'out'})

# ---- what must work
p.street = p.world((9.0, -6.33, GROUND + 0.1))[0]
spot = lambda x, y: p.world((x, y, F + 0.2))[0]
p.goals = {'inside the shop door': spot(5.3, -6.33), 'at the counter': spot(4.2, -6.0), 'behind the counter': spot(2.4, -6.0),
           'at the chairs': spot(4.9, -7.2), 'at the name plates': spot(5.4, -2.9), 'inside the works door': spot(5.6, 2.3),
           'at the press': spot(3.3, 2.35), 'at the drawers': spot(2.5, 6.1), 'at the paint bench': spot(4.4, 4.0),
           'at the drying racks': spot(3.4, 7.3), 'behind the roller': spot(5.6, 5.0)}
EYES = [p.world((x, y, F + 1.65))[0] for x, y in ((5.6, -6.3), (2.5, -5.5), (3.6, -1.0), (5.6, 2.3), (3.5, 4.0), (3.5, 7.0), (6.2, -0.8), (6.0, 7.2), (2.4, 0.3))]


def views():
    shown = p.things()
    at = lambda q: p.world(q)[0]
    size = (1600, 1000)
    out = {}
    for name, eye, target, fov in (
            ('front', (19.0, -3.0, -0.6), (7.0, -0.3, -1.0), 75), ('front_north', (12.5, 10.5, -1.2), (6.8, 3.0, -1.8), 70),
            ('shop_from_door', (6.4, -6.0, F + 1.65), (1.2, -5.0, F + 1.2), 80), ('counter', (5.6, -3.6, F + 1.75), (2.2, -7.3, F + 0.9), 80),
            ('waiting', (2.0, -5.2, F + 1.7), (5.2, -8.3, F + 0.6), 75), ('names', (6.2, -0.6, F + 1.65), (3.6, -3.6, F + 0.9), 75),
            ('south_window', (4.2, -0.6, F + 1.75), (6.7, -3.6, F + 0.9), 75), ('press', (4.9, 0.4, F + 1.7), (1.9, 2.6, F + 1.0), 72),
            ('press_front', (4.6, 3.1, F + 1.65), (1.8, 2.2, F + 1.1), 70), ('drawers', (4.0, 7.2, F + 1.65), (1.4, 5.0, F + 0.8), 75),
            ('paint_bench', (5.9, 3.5, F + 1.8), (4.0, 5.5, F + 0.7), 75), ('racks', (2.6, 4.4, F + 1.7), (4.6, 8.4, F + 0.9), 75),
            ('works_from_door', (6.4, 2.3, F + 1.65), (2.0, 4.6, F + 1.0), 85), ('north_end', (1.8, 8.0, F + 1.8), (6.0, 3.0, F + 0.8), 85),
            ('through_window', (12.0, 5.5, F + 1.75), (4.0, 5.5, F + 0.9), 55)):
        out[name] = scene.picture(shown, at(eye), at(target), size, fov, swings=None, textures=512)
    return out


def plan():
    return scene.picture(p.things(), p.world((4.05, 0.02, 14))[0], p.world((4.05, 0.03, F))[0], (1600, 1000), 66, cut=p.building.position[2] + F + 2.4,
                         swings=p, textures=256, up=(1, 0, 0))


if __name__ == '__main__':
    problems = p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
    os.makedirs(OUT, exist_ok=True)
    pics = views()
    for name, image in pics.items():
        image.save(os.path.join(OUT, 'view_%s.png' % name))
    plan().save(os.path.join(OUT, 'plan.png'))
    sheet = Image.new('RGB', (1600, 1500))
    for i, name in enumerate(('front', 'shop_from_door', 'counter', 'press', 'works_from_door', 'racks')):
        sheet.paste(pics[name].resize((800, 500)), (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(OUT, 'progress.png'))
