"""The Pilbeam School of the Table, in the low shop row on the Redsands West side of Las Venturas: the evening school for people who
want to deal cards and carry trays on the Strip. Nothing is played for money here, and CJ cannot play anything.

We replace the painted windows and the painted door of the middle unit of the row with two classroom windows and a glass entrance of
the same size, with a door of 0.95 m in it. Behind the glass is one classroom of 11 x 9.6 m with an office in its
back right corner:

    west wall      the mirrors, with a line on the floor for where people smile and where they do not
    front left     the card table, with chalk marks on the felt
    behind it      the layout table for the wheel. A child's cushion and chalk drawings are under it
    middle         a wheel cut in half, to show how it is built
    back           the waistcoats in every size, one far too small, the lesson board, the ten rules, the trays
    back right     the office of Mr. Pilbeam, with the diplomas
    front right    the coffee corner

All positions are (u, v, z): u goes east from the west wall of the room, v goes north from the front wall, z is up from the floor."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

import cut
import film
import life
import scene
import sets
from place import Place

p = Place('CardSchoolLV', 'smlbuildvgas05', (2093.6, 2488.8), 100840)
building = p.building
assert np.allclose(building.rows, np.eye(3)), 'the building is turned now'

# ---------------------------------------------------------------------------------------------------------------- measures
# In building coordinates, the unit is between x -34.5 and -23.42, its front wall is at y -2.2 and its back wall at y 13.31.
FRONT = -2.2                          # the outer face of the front wall
X0, Y0 = -34.40, -1.98                # the south-west corner of our room
W, D = 10.95, 9.6                     # the back of the unit stays closed behind our back wall
F = 0.30                              # our floor. The pavement outside is at 0.26
H = 3.0
WALL = Y0 - FRONT                     # thickness of the front wall


def local(u, v, z=0.0):
    return (X0 + u, Y0 + v, F + z)


def world(u, v, z=0.0):
    return p.world(local(u, v, z))[0]


# The openings, along u. The painted windows are at these places.
WINDOWS = ((0.59, 2.38), (3.09, 4.89))
SILL, HEAD = 0.855, 2.28
FRONT_GLASS = (5.66, 10.84)           # the shop front: two panes and the entrance between them
ENTRY = (7.38, 9.11)                  # the painted door was this wide
DOOR = (7.80, 8.69)                   # the opening of our door
DOOR_HIGH = 2.07

# The office in the back right corner
OU, OV = 7.55, 6.35                   # its west and south walls
OFFICE_DOOR = (7.95, 8.84)

# ---------------------------------------------------------------------------------------------------------------- textures
INK, CREAM, RED, GREEN, BLUE = (40, 32, 28), (238, 229, 201), (140, 38, 30), (34, 82, 60), (34, 50, 104)
CHALK = (232, 232, 222)


def font(size, name='timesbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise(a, seed, amount):
    rng = np.random.default_rng(seed)
    a = np.asarray(a, float)
    return Image.fromarray(np.clip(a + rng.normal(0, amount, a.shape[:2])[..., None], 0, 255).astype(np.uint8))


def blotches(a, seed, count, depth, radius):
    rng = np.random.default_rng(seed)
    a = np.asarray(a, float).copy()
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(count):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(*radius)
        dx, dy = np.abs(xx - x), np.abs(yy - y)
        far = np.hypot(np.minimum(dx, w - dx), np.minimum(dy, h - dy))
        a *= 1 - rng.uniform(-depth * 0.4, depth) * np.clip(1 - far / r, 0, 1)[..., None]
    return a


def text(d, at, words, size, colour, face='timesbd', room=None, anchor='mm'):
    f = font(size, face)
    while room and d.textlength(words, font=f) > room and f.size > 8:
        f = font(f.size - 1, face)
    d.text(at, words, font=f, fill=colour, anchor=anchor)


def chalk_dust(image, seed, amount=0.35):
    """Make the chalk uneven by thinning it in a fine grain."""
    a = np.asarray(image, float)
    rng = np.random.default_rng(seed)
    grain = rng.uniform(0, 1, a.shape[:2])
    a[..., 3] *= 1 - amount * grain
    return Image.fromarray(a.astype(np.uint8))


def surfaces():
    rng = np.random.default_rng(3)
    a = np.zeros((256, 256, 3))          # lino tiles of 50 cm, 1 m for the picture
    for i in range(2):
        for j in range(2):
            a[j * 128:(j + 1) * 128, i * 128:(i + 1) * 128] = (164, 150, 122) if (i + j) % 2 else (104, 116, 98)
    a *= 1 + rng.normal(0, 0.07, (256, 256, 1))
    a[::128] *= 0.72
    a[:, ::128] *= 0.72
    p.texture('cs_lino', noise(blotches(a, 4, 30, 0.14, (8, 50)), 5, 5), plain=True)
    a = np.full((256, 256, 3), (222, 208, 172), float)
    p.texture('cs_wall', noise(blotches(a, 6, 40, 0.07, (14, 80)), 7, 3), plain=True)
    image = Image.new('RGB', (256, 256), (52, 82, 64))      # a painted board wainscot, 1 m wide
    d = ImageDraw.Draw(image)
    for x in range(0, 256, 32):
        d.line((x, 0, x, 256), fill=(36, 58, 45), width=3)
        d.line((x + 3, 0, x + 3, 256), fill=(72, 106, 84), width=1)
    p.texture('cs_boards', noise(blotches(image, 8, 25, 0.18, (10, 50)), 9, 4), plain=True)
    a = np.full((128, 128, 3), (206, 204, 194), float)
    a[::64] *= 0.8
    a[:, ::64] *= 0.8
    p.texture('cs_ceil', noise(a, 10, 7), plain=True)
    a = np.full((64, 64, 3), 236, float)
    p.texture('cs_paint', noise(a, 11, 3), plain=True)
    # green felt, worn
    a = np.full((128, 128, 3), (36, 104, 66), float)
    p.texture('cs_felt', noise(blotches(a, 12, 20, 0.14, (8, 40)), 13, 8), plain=True)
    # silver glass of the mirror, for when the real mirror is off
    y, x = np.mgrid[0:128, 0:128]
    a = np.array((122, 138, 142)) + np.clip(1 - np.abs((x + 2 * y) % 512 - 200) / 90, 0, 1)[..., None] * 26 - y[..., None] * 0.12
    p.texture('cs_silver', noise(a, 14, 2), plain=True)
    # the cut side of the wheel: wood rings in a block of wood
    x = np.arange(256)
    a = np.zeros((128, 256, 3))
    for row in range(128):
        k = 0.86 + 0.14 * np.sin(row / 4.3 + 2 * np.sin(x / 57 + row / 31))
        a[row] = np.array((196, 138, 76)) * k[:, None]
    p.texture('cs_endwood', noise(a, 15, 6), plain=True)


surfaces()


def turned_text(image, at, words, size, colour, face='segoepr'):
    """Draw writing turned by half a turn, for somebody on the other side of the table."""
    w = int(ImageDraw.Draw(image).textlength(words, font=font(size, face))) + 8
    tile = Image.new('RGBA', (w, 2 * size), (0, 0, 0, 0))
    text(ImageDraw.Draw(tile), (w / 2, size), words, size, colour, face)
    image.alpha_composite(tile.rotate(180), (int(at[0] - w / 2), int(at[1] - size)))


def card_felt():
    """The felt of the half-moon table, seen from above: the straight side of the dealer at the top. 1.9 x 0.95 m."""
    w, h = 1024, 512
    base = noise(blotches(np.full((h, w, 3), (36, 104, 66), float), 20, 30, 0.14, (20, 120)), 21, 7).convert('RGBA')
    chalk = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(chalk)
    c = CHALK + (235,)
    for x, y, n in ((150, 195, 1), (320, 355, 2), (512, 410, 3), (704, 355, 4), (874, 195, 5)):
        d.ellipse((x - 46, y - 46, x + 46, y + 46), outline=c, width=7)
        text(d, (x, y), str(n), 48, c, 'segoepr')
    turned_text(chalk, (512, 232), 'the shoe stays HERE', 38, c)
    d.line((730, 222, 850, 116), fill=c, width=6)
    d.line((850, 116, 815, 124), fill=c, width=6)
    d.line((850, 116, 838, 150), fill=c, width=6)
    turned_text(chalk, (512, 140), 'LEFT HAND gives   RIGHT HAND takes', 30, c)
    for x in (372, 652):
        d.line((x - 22, 168, x + 22, 208), fill=c, width=7)
        d.line((x - 22, 208, x + 22, 168), fill=c, width=7)
    turned_text(chalk, (512, 300), '1st card  -  2nd card  -  yourself', 30, c)
    d.arc((60, -470, 964, 470), 25, 155, fill=c, width=5)
    base.alpha_composite(chalk_dust(chalk, 22))
    p.texture('cs_felt_card', base.convert('RGB'))


def wheel_felt():
    """The layout for the wheel, 2.0 x 1.0 m, with the dealer at the top: the numbers in chalk."""
    w, h = 1024, 512
    base = noise(blotches(np.full((h, w, 3), (34, 98, 72), float), 23, 30, 0.14, (20, 120)), 24, 7).convert('RGBA')
    chalk = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(chalk)
    c = CHALK + (235,)
    x0, x1, y0, y1 = 150, 990, 110, 370
    dx, dy = (x1 - x0) / 12, (y1 - y0) / 3
    for i in range(13):
        d.line((x0 + i * dx, y0, x0 + i * dx, y1), fill=c, width=4)
    for j in range(4):
        d.line((x0, y0 + j * dy, x1, y0 + j * dy), fill=c, width=4)
    for i in range(12):
        for j in range(3):
            text(d, (x0 + (i + 0.5) * dx, y0 + (j + 0.5) * dy), str(3 * i + 3 - j), 30, c, 'segoepr')
    d.polygon([(x0, y0), (x0 - 62, (y0 + y1) / 2), (x0, y1)], outline=c, width=4)
    text(d, (x0 - 26, (y0 + y1) / 2), '0', 34, c, 'segoepr')
    for i, words in enumerate(('1st 12', '2nd 12', '3rd 12')):
        d.rectangle((x0 + i * 4 * dx, y1 + 8, x0 + (i + 1) * 4 * dx, y1 + 68), outline=c, width=4)
        text(d, (x0 + (i + 0.5) * 4 * dx, y1 + 38), words, 30, c, 'segoepr')
    turned_text(chalk, (512, 62), 'COUNT OUT LOUD.   PAY THE FAR SIDE FIRST.', 32, c)
    text(d, (512, 478), 'do not lean on the table', 26, c, 'segoepr')
    base.alpha_composite(chalk_dust(chalk, 25))
    p.texture('cs_felt_wheel', base.convert('RGB'))


card_felt()
wheel_felt()


def board():
    w, h = 1024, 512
    base = noise(blotches(np.full((h, w, 3), (34, 52, 46), float), 30, 40, 0.3, (30, 170)), 31, 5).convert('RGBA')
    chalk = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(chalk)
    c, y = CHALK + (240,), (238, 214, 120, 240)
    text(d, (512, 58), "TONIGHT:  pour, carry, pay", 62, y, 'segoepr', 940)
    d.line((110, 106, 914, 106), fill=c, width=4)
    for i, words in enumerate(('one number   35 to 1', 'two numbers   17 to 1', 'three   11 to 1      four   8 to 1', 'red or black   1 to 1')):
        text(d, (80, 160 + 68 * i), words, 46, c, 'segoepr', 860, 'lm')
    text(d, (512, 462), 'Wed: exam.  Bring black shoes.', 46, y, 'segoepr', 920)
    base.alpha_composite(chalk_dust(chalk, 32))
    p.texture('cs_board', base.convert('RGB'))


board()

# The papers and small signs share one sheet.
CELLS, _shelf = {}, [0, 0, 0]
ATLAS = Image.new('RGB', (1024, 1024), CREAM)


def cell(name, image):
    w, h = image.size
    x, y, row = _shelf
    if x + w > 1024:
        x, y, row = 0, y + row + 4, 0
    assert y + h <= 1024, 'the sheet is full at ' + name
    ATLAS.paste(image, (x, y))
    CELLS[name] = ('cs_papers', (x + 1) / 1024, (y + 1) / 1024, (x + w - 1) / 1024, (y + h - 1) / 1024)
    _shelf[:] = [x + w + 4, y, max(row, h)]


def paper(name, size, ground, lines, border=None, age=0.08, own=None):
    """lines: (words, height as a share, letter size, colour, font[, left edge as a share])."""
    w, h = size
    image = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=max(3, w // 90))
    for words, y, letters, colour, face, *left in lines:
        if left:
            text(d, (left[0] * w, y * h), words, letters, colour, face, w * (0.94 - left[0]), 'lm')
        else:
            text(d, (w / 2, y * h), words, letters, colour, face, w * 0.88)
    image = noise(blotches(image, len(name) + w, 5, age, (w / 12, w / 4)), len(name) + 1, 3)
    if own:                                   # a large one has a texture of its own
        p.texture(own, image.resize((512, 1024 if h > w else 512), Image.LANCZOS))
        CELLS[name] = (own, 0, 0, 1, 1)
    else:
        cell(name, image)


RULES = ('Arrive ten minutes early.', 'Black shoes. Clean cuffs.', 'Hands where all can see.', 'Count out loud.',
         'Never touch a chip for yourself.', 'The tray is carried, not held.', 'Smile to greet. Not to pay.', 'No chewing. No perfume.',
         'You do not gamble. Ever.', 'Thank the person who leaves.')
paper('rules', (480, 640), CREAM, [('THE TEN RULES', .065, 52, RED, 'timesbd'), ('of this school', .122, 30, INK, 'timesi')]
      + [('%d.  %s' % (i + 1, words), .20 + .071 * i, 31, INK, 'timesbd', .055) for i, words in enumerate(RULES)]
      + [('H. Pilbeam', .945, 34, BLUE, 'segoesc')], INK, own='cs_rules')
NAMES = ('R. OKAFOR 1979', 'T. BELL 1981', 'M. SOTO 1983', 'J. LIM 1984', 'A. HURST 1986', 'D. PRICE 1987', 'C. VEGA 1989', 'L. ANDERS 1990',
         'P. NAKAMURA 1991', 'E. DIAZ 1992')
for i, name in enumerate(NAMES):
    paper('plate%d' % i, (192, 48), (190, 152, 80), [(name, .52, 23, (40, 26, 10), 'timesbd')], (96, 70, 30), 0.14)
paper('passed', (384, 64), (52, 40, 30), [('THEY PASSED', .52, 40, (224, 190, 112), 'timesbd')], (170, 138, 74))
for i, (name, year) in enumerate((('Howard Pilbeam', '1958'), ('Howard Pilbeam', '1964'), ('this School', '1967'))):
    paper('diploma%d' % i, (192, 144), (242, 234, 208),
          [(('CERTIFICATE', 'DIPLOMA', 'LICENCE')[i], .17, 24, INK, 'timesbd'), ('awarded to', .34, 14, INK, 'timesi'),
           (name, .50, 22, BLUE, 'segoesc'), (('Silver Service', 'Master of the Table', 'to teach adults')[i], .68, 16, INK, 'times'),
           (year, .84, 16, INK, 'times')], (150, 116, 50))
paper('tag', (128, 160), (236, 222, 180), [('NINA', .24, 40, RED, 'segoepr'), ('(do not', .55, 26, BLUE, 'segoepr'),
                                            ('lend)', .76, 26, BLUE, 'segoepr')])
paper('sizes', (384, 64), CREAM, [('BORROW ONE. BRING IT BACK PRESSED.', .52, 26, INK, 'timesbd')], INK)
paper('smile', (384, 96), (36, 34, 32), [('SMILE', .52, 70, (246, 208, 76), 'arialbd')], (246, 208, 76), 0.2)
paper('nosmile', (384, 96), (36, 34, 32), [('DO NOT SMILE', .52, 52, (236, 232, 220), 'arialbd')], (236, 232, 220), 0.2)
paper('cutwheel', (320, 96), CREAM, [('THE WHEEL, CUT IN HALF', .33, 26, RED, 'timesbd'), ('Look. Do not spin.', .72, 24, INK, 'timesi')], INK)
paper('office', (256, 64), (52, 40, 30), [('MR. PILBEAM', .52, 36, (224, 190, 112), 'timesbd')], (170, 138, 74))
paper('coffee', (256, 192), (244, 240, 224), [('Coffee 25c', .2, 38, BLUE, 'segoepr'), ('in the tin.', .45, 34, BLUE, 'segoepr'),
                                               ('Wash your cup!', .76, 32, RED, 'segoepr')])
paper('fees', (384, 320), CREAM, [('EVENING CLASSES', .11, 40, GREEN, 'timesbd'), ('Monday to Friday, 6 to 10', .26, 28, INK, 'times'),
                                    ('Dealing    $40 a week', .44, 30, INK, 'timesbd', .09), ('Table and floor    $30', .58, 30, INK, 'timesbd', .09),
                                    ('Waistcoats lent free.', .74, 26, INK, 'timesi'), ('Ask inside.', .87, 30, RED, 'timesbd')], GREEN)

# Drawings of a small child in chalk on the lino: a sun, a house of cards, rows of chips.
kid = Image.new('RGBA', (320, 256), (0, 0, 0, 0))
d = ImageDraw.Draw(kid)
d.ellipse((22, 20, 82, 80), outline=(246, 214, 90, 255), width=7)
for k in range(8):
    a = k * math.pi / 4
    d.line((52 + 38 * math.cos(a), 50 + 38 * math.sin(a), 52 + 50 * math.cos(a), 50 + 50 * math.sin(a)), fill=(246, 214, 90, 255), width=6)
for x in (120, 172, 224):
    d.rectangle((x, 40, x + 40, 100), outline=(240, 140, 140, 255), width=6)
for x in range(36, 250, 34):
    d.ellipse((x, 130, x + 24, 154), outline=(150, 190, 246, 255), width=6)
text(d, (160, 204), 'MY TABLE', 46, (236, 236, 226, 255), 'segoepr')
p.texture('cs_kid', chalk_dust(kid, 40, 0.25).resize((256, 256), Image.LANCZOS))

# The sign over the entrance.
image = Image.new('RGB', (1024, 128), (30, 56, 44))
d = ImageDraw.Draw(image)
d.rectangle((5, 5, 1018, 122), outline=(214, 178, 96), width=6)
text(d, (512, 46), 'PILBEAM SCHOOL OF THE TABLE', 58, (240, 226, 186), 'timesbd', 960)
text(d, (512, 99), 'DEALERS  -  WAITERS  -  EVENING CLASSES', 30, (214, 178, 96), 'timesbd', 940)
p.texture('cs_sign', noise(blotches(image, 50, 20, 0.1, (20, 120)), 51, 4))


def first_class():
    """The first class of 1967, before the door of the school: four people of the game, photographed where the school is."""
    people = []
    for i, (model, name) in enumerate(((57, 'omori'), (172, 'vwfycrp'), (171, 'vwmybjd'), (9, 'bfori'), (189, 'wmyva'))):
        people.append(film.person(name, tuple(p.world((X0 + 6.5 + 0.78 * i, -3.4 - 0.12 * (i % 2), 0.26))[0]),
                                  tuple(p.world((X0 + 6.5 + 0.78 * i + 0.1 * (2 - i), -9, 1.0))[0])))
    things = [p.building] + people
    eye, target = p.world((X0 + 8.06, -8.0, 1.55))[0], p.world((X0 + 8.06, -3.4, 1.35))[0]
    image = scene.picture(things, eye, target, (1280, 800), 46, textures=256).resize((640, 400), Image.LANCZOS)
    image = ImageOps.colorize(ImageOps.grayscale(image), (46, 30, 16), (240, 224, 188))
    photo = Image.new('RGB', (512, 384), (232, 220, 190))
    photo.paste(image.resize((480, 300), Image.LANCZOS), (16, 16))
    d = ImageDraw.Draw(photo)
    text(d, (256, 352), 'Our first class, spring 1967', 34, (60, 42, 24), 'segoesc', 470)
    p.texture('cs_photo', noise(np.asarray(photo, float), 60, 5).resize((512, 512), Image.LANCZOS))


first_class()
p.texture('cs_papers', ATLAS)

# ---------------------------------------------------------------------------------------------------------------- helpers
s = sets.Set(p, 'school', local(0, 0), -90, 3)      # facing -90: the set has the axes of the building, so it counts in (u, v, z)
q = s.mesh
PAINT, WOOD, STEEL = 'cs_paint', 'cj_wood1', 'metalic_64'
WHITE, DARKWOOD, TRIM, BLACK, BRASS, FRAME = (255, 255, 255), (120, 78, 56), (170, 122, 90), (14, 12, 12), (222, 180, 96), (18, 16, 16)


def box(u0, v0, z0, u1, v1, z1, texture=WOOD, colour=WHITE, skip='', tile=1.0, solid=False, light=1.0):
    q.box((u0, v0, z0), (u1, v1, z1), texture, colour, tile, False, skip, light=light)
    if solid:
        q.solid((u0, v0, z0), (u1, v1, z1))


def face(points, normal, texture=PAINT, colour=WHITE, light=None, uv=None, tile=1.0, fit=False):
    q.face(points, normal, texture, colour, tile, fit, light, uv)


def rod(a, b, radius, colour=BRASS, sides=6, end=None, texture=STEEL, caps=False):
    q.rod(a, b, radius, texture, colour, sides, caps, end)


def disc(u, v, z, radius, texture=PAINT, colour=WHITE, sides=10, light=None, up=1):
    face([(u + radius * math.cos(k), v + radius * math.sin(k), z) for k in np.arange(sides) * 2 * math.pi / sides], (0, 0, up),
         texture, colour, light)


def card(name, corners, normal, light=1.0):
    """A paper of the sheet. corners: lower left, lower right, upper right, upper left, as who reads it sees them."""
    texture, u0, v0, u1, v1 = CELLS[name]
    face(corners, normal, texture, light=light, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


def upright_paper(name, at, facing, width, height, light=1.0):
    """A paper that stands or hangs at `at`, its middle. facing: the side from which it is read, 'N', 'S', 'E' or 'W'."""
    normal, right = {'N': ((0, 1, 0), (-1, 0, 0)), 'S': ((0, -1, 0), (1, 0, 0)), 'E': ((1, 0, 0), (0, 1, 0)), 'W': ((-1, 0, 0), (0, -1, 0))}[facing]
    at, right, up = np.array(at, float), np.array(right, float) * width / 2, np.array((0, 0, height / 2))
    card(name, [at - right - up, at + right - up, at + right + up, at - right + up], normal, light)


def lying(name, u, v, z, width, height, angle=0.0, texture=None):
    """A paper that lies flat. angle: 0 is read by someone who looks north, counter-clockwise."""
    a = math.radians(angle)
    right, up = np.array((math.cos(a), math.sin(a), 0)) * width / 2, np.array((-math.sin(a), math.cos(a), 0)) * height / 2
    at = np.array((u, v, z), float)
    corners = [at - right - up, at + right - up, at + right + up, at - right + up]
    if texture:
        face(corners, (0, 0, 1), texture, light=1.0, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    else:
        card(name, corners, (0, 0, 1))


def framed(name, at, facing, width, height, frame=DARKWOOD):
    """A paper in a frame on a wall. at: its middle, on the wall."""
    out = np.array({'N': (0, 1, 0), 'S': (0, -1, 0), 'E': (1, 0, 0), 'W': (-1, 0, 0)}[facing], float)
    along = np.abs(np.array((out[1], out[0], 0)))
    at = np.array(at, float)
    half = along * (width / 2 + 0.035) + np.array((0, 0, height / 2 + 0.035))
    a, b = at - half, at + half + out * 0.022
    box(*np.minimum(a, b), *np.maximum(a, b), WOOD, frame)
    upright_paper(name, at + out * 0.026, facing, width, height)


def chips(u, v, z, count, colour, radius=0.026):
    """A stack of wooden practice chips."""
    top = z + 0.008 * count
    rod((u, v, z), (u, v, top), radius, colour, 8, texture=WOOD)
    disc(u, v, top, radius, WOOD, tuple(min(255, c + 25) for c in colour), 8)
    disc(u, v, top + 0.0005, radius * 0.5, WOOD, (238, 224, 190), 8)


CHIPS = ((190, 80, 60), (70, 130, 90), (80, 100, 160), (220, 180, 90), (110, 80, 70))


def legs(u0, v0, u1, v1, high, colour=DARKWOOD, thick=0.07):
    for u in (u0, u1 - thick):
        for v in (v0, v1 - thick):
            box(u, v, 0, u + thick, v + thick, high, WOOD, colour, skip='z')


CHAIRS = []  # (name, seat point (u, v), direction of the person)


def chair(model, u, v, look):
    """A chair of the game whose seat has its middle at (u, v), for somebody who looks in the direction `look` of (u, v)."""
    front, middle = {1720: ((0, -1), (0.01, 0.17)), 1806: ((0, 1), (0.01, 0.14))}[model]
    a = math.atan2(look[1], look[0]) - math.atan2(front[1], front[0])
    rows = np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1.0)))
    at = np.array(local(u, v)) - np.array((*middle, 0)) @ rows
    t = p.add(model, tuple(at))
    t.rows = rows @ building.rows


# ---------------------------------------------------------------------------------------------------------------- floor, ceiling
face([(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)], (0, 0, 1), 'cs_lino', light=1.0, tile=1.0)
face([(0, 0, H), (W, 0, H), (W, D, H), (0, D, H)], (0, 0, -1), 'cs_ceil', light=0.95, tile=1.2)
q.collision.add_faces(np.array([(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)], float), np.array([(0, 1, 2), (0, 2, 3)]), 4)


def wall_piece(axis, at, a0, a1, z0, z1, facing):
    """A stretch of an upright wall: boards up to the elbow and plaster above. axis: 0 for a wall along v at u=at, 1 along u."""
    n = [0, 0, 0]
    n[axis] = facing
    for low, high, texture, tile in ((z0, min(z1, 1.05), 'cs_boards', 1.05), (max(z0, 1.05), z1, 'cs_wall', 2.0)):
        if high - low < 0.001:
            continue
        pt = (lambda a, z: (at, a, z)) if axis == 0 else (lambda a, z: (a, at, z))
        sign = facing if axis == 0 else -facing
        face([pt(a0, low), pt(a1, low), pt(a1, high), pt(a0, high)], n, texture, light=0.95,
             uv=[(sign * a / tile, (1.05 - z) / tile) for a, z in ((a0, low), (a1, low), (a1, high), (a0, high))])
    if z0 < 1.05 < z1:
        e = facing * 0.03
        lo, hi = sorted((at, at + e))
        if axis == 0:
            box(lo, a0, 1.04, hi, a1, 1.085, WOOD, TRIM)
        else:
            box(a0, lo, 1.04, a1, hi, 1.085, WOOD, TRIM)


# west, east and back walls
wall_piece(0, 0, 0, D, 0, H, 1)
wall_piece(0, W, 0, D, 0, H, -1)
wall_piece(1, D, 0, W, 0, H, -1)
for low, high in (((-0.1, -0.02), (0, D)), ((W, -0.02), (W + 0.05, D)), ((-0.1, D), (W + 0.05, D + 0.1))):
    q.solid((*low, 0), (*high, H))
# the front wall around the openings
HOLES = [(*WINDOWS[0], SILL, HEAD), (*WINDOWS[1], SILL, HEAD), (FRONT_GLASS[0], ENTRY[0], SILL, HEAD), (ENTRY[0], ENTRY[1], 0, HEAD),
         (ENTRY[1], FRONT_GLASS[1], SILL, HEAD)]
edges = sorted({0, W} | {e for h in HOLES for e in h[:2]})
for a0, a1 in zip(edges, edges[1:]):
    hole = next((h for h in HOLES if h[0] <= (a0 + a1) / 2 <= h[1]), None)
    for z0, z1 in ([(0, H)] if hole is None else [(0, hole[2]), (hole[3], H)]):
        if z1 - z0 > 0.001:
            wall_piece(1, 0, a0, a1, z0, z1, 1)
            q.solid((a0, -0.06, z0), (a1, 0, z1))

# ---------------------------------------------------------------------------------------------------------------- the front
for n, (u0, u1) in enumerate(WINDOWS):
    sets.window(p, local((u0 + u1) / 2, 0), 90, width=u1 - u0, sill=SILL, height=HEAD - SILL, wall=WALL, panes=2, frame=(18, 16, 16),
                drapes='blind', seed=n)

# The entrance, in the size of the painted one: a dark metal frame, fixed glass beside the door and above it.
OUT_V = -WALL                                 # the outer face of the wall, in v
for u0, u1, z0, z1 in ((FRONT_GLASS[0], FRONT_GLASS[0] + 0.05, SILL, HEAD), (FRONT_GLASS[1] - 0.05, FRONT_GLASS[1], SILL, HEAD),
                       (ENTRY[0] - 0.03, ENTRY[0] + 0.03, 0, HEAD), (ENTRY[1] - 0.03, ENTRY[1] + 0.03, 0, HEAD),
                       (DOOR[0] - 0.06, DOOR[0], 0, HEAD), (DOOR[1], DOOR[1] + 0.06, 0, HEAD)):
    box(u0, OUT_V - 0.006, z0, u1, 0, z1, PAINT, FRAME)
for u0, u1, z0, z1 in ((FRONT_GLASS[0], ENTRY[0], HEAD - 0.05, HEAD), (FRONT_GLASS[0], ENTRY[0], SILL, SILL + 0.05),
                       (ENTRY[1], FRONT_GLASS[1], HEAD - 0.05, HEAD), (ENTRY[1], FRONT_GLASS[1], SILL, SILL + 0.05),
                       (ENTRY[0], ENTRY[1], HEAD - 0.05, HEAD), (DOOR[0], DOOR[1], DOOR_HIGH, DOOR_HIGH + 0.05),
                       (ENTRY[0], DOOR[0], 0, 0.14), (DOOR[1], ENTRY[1], 0, 0.14), (ENTRY[0], DOOR[0], 1.0, 1.05), (DOOR[1], ENTRY[1], 1.0, 1.05)):
    box(u0, OUT_V - 0.006, z0, u1, 0, z1, PAINT, FRAME, skip='z' if z0 == 0 else '')
# the threshold, from the pavement to our floor
box(ENTRY[0] - 0.02, OUT_V - 0.004, -0.04, ENTRY[1] + 0.02, 0, 0.002, STEEL, (160, 160, 165), skip='z')
q.collision.add_faces(np.array([(DOOR[0] - 0.06, OUT_V, 0.002), (DOOR[1] + 0.06, OUT_V, 0.002), (DOOR[1] + 0.06, 0, 0.002),
                                (DOOR[0] - 0.06, 0, 0.002)], float), np.array([(0, 1, 2), (0, 2, 3)]), 4)
GLASS_Y = OUT_V + 0.10
pane = sets.Mesh(s)
for u0, u1, z0, z1 in ((FRONT_GLASS[0] + 0.05, ENTRY[0] - 0.03, SILL + 0.05, HEAD - 0.05), (ENTRY[1] + 0.03, FRONT_GLASS[1] - 0.05, SILL + 0.05, HEAD - 0.05),
                       (ENTRY[0] + 0.03, DOOR[0] - 0.06, 0.14, HEAD - 0.05), (DOOR[1] + 0.06, ENTRY[1] - 0.03, 0.14, HEAD - 0.05),
                       (DOOR[0], DOOR[1], DOOR_HIGH + 0.05, HEAD - 0.05)):
    ring = [(u0, GLASS_Y, z0), (u1, GLASS_Y, z0), (u1, GLASS_Y, z1), (u0, GLASS_Y, z1)]
    pane.face(ring, (0, -1, 0), 'a51_glass', fit=True)
    q.solid((u0, GLASS_Y - 0.02, z0 - 0.05), (u1, GLASS_Y + 0.02, z1 + 0.05))
pane.make(glass=True)
door = p.door('shop_narrow', local(DOOR[0] - 0.03, OUT_V + 0.10), 0)

# the sign over the windows and the door, outside
sign = sets.Set(p, 'sign', local(0, 0), -90, 4)
SIGN_U, SIGN_W = (FRONT_GLASS[0] + FRONT_GLASS[1]) / 2, 4.4
sign.mesh.box((SIGN_U - SIGN_W / 2, OUT_V - 0.05, HEAD + 0.06), (SIGN_U + SIGN_W / 2, OUT_V - 0.001, HEAD + 0.61), PAINT, FRAME, skip='Y')
sign.mesh.face([(SIGN_U - SIGN_W / 2 + 0.02, OUT_V - 0.052, HEAD + 0.08), (SIGN_U + SIGN_W / 2 - 0.02, OUT_V - 0.052, HEAD + 0.08),
                (SIGN_U + SIGN_W / 2 - 0.02, OUT_V - 0.052, HEAD + 0.59), (SIGN_U - SIGN_W / 2 + 0.02, OUT_V - 0.052, HEAD + 0.59)], (0, -1, 0),
               'cs_sign', light=1.0, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
sign.mesh.make()
p.room[-1].outside = True
# the fees, inside the glass beside the door, read from the street
upright_paper('fees', (ENTRY[0] - 0.55, GLASS_Y - 0.006, 1.45), 'S', 0.48, 0.40)
upright_paper('fees', (ENTRY[0] - 0.55, GLASS_Y + 0.006, 1.45), 'N', 0.48, 0.40)

# ---------------------------------------------------------------------------------------------------------------- the mirrors
MV0, MV1, MZ0, MZ1 = 1.2, 6.0, 0.25, 2.25
face([(0.012, MV0, MZ0), (0.012, MV1, MZ0), (0.012, MV1, MZ1), (0.012, MV0, MZ1)], (1, 0, 0), 'cs_silver', light=1.0, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
for v0, v1 in [(MV0 - 0.05, MV0), (MV1, MV1 + 0.05)] + [(MV0 + (MV1 - MV0) * k / 4 - 0.012, MV0 + (MV1 - MV0) * k / 4 + 0.012) for k in (1, 2, 3)]:
    box(0, v0, MZ0 - 0.05, 0.045, v1, MZ1 + 0.05, WOOD, DARKWOOD)
box(0, MV0, MZ0 - 0.05, 0.045, MV1, MZ0, WOOD, DARKWOOD)
box(0, MV0, MZ1, 0.045, MV1, MZ1 + 0.05, WOOD, DARKWOOD)
p.mirror('CardSchoolLV', [world(0.03, MV0, MZ0), world(0.03, MV1, MZ0), world(0.03, MV1, MZ1), world(0.03, MV0, MZ1)], 4.0)
# the line on the floor: a strip of yellow tape, with the words on both sides of it
box(1.28, MV0 - 0.1, 0.0, 1.35, MV1 + 0.1, 0.004, PAINT, (236, 196, 60), skip='z')
for v in (2.1, 4.9):
    lying('smile', 0.82, v, 0.004, 0.72, 0.18, 90)
    lying('nosmile', 1.80, v, 0.004, 0.72, 0.18, 90)

# ---------------------------------------------------------------------------------------------------------------- the card table
CU, CV, CR, CH = 3.75, 2.75, 0.95, 0.80           # the middle of the straight side, the radius, the height


def half(radius, v_shift=0.0, n=14):
    return [(CU + radius * math.cos(math.pi + math.pi * k / n), CV + v_shift + radius * math.sin(math.pi + math.pi * k / n)) for k in range(n + 1)]


top = half(CR - 0.07)
face([(u, v, CH) for u, v in top], (0, 0, 1), 'cs_felt_card', light=1.0,
     uv=[((u - (CU - CR)) / (2 * CR), (CV - v) / CR) for u, v in top])
outer, inner = half(CR + 0.03), half(CR - 0.07)
for k in range(14):
    (a, b), (c, d_) = (outer[k], outer[k + 1]), (inner[k], inner[k + 1])
    face([(*a, CH + 0.03), (*b, CH + 0.03), (*d_, CH + 0.03), (*c, CH + 0.03)], (0, 0, 1), WOOD, (110, 56, 40))
    mid = np.array(((a[0] + b[0]) / 2 - CU, (a[1] + b[1]) / 2 - CV, 0))
    face([(*a, CH - 0.07), (*b, CH - 0.07), (*b, CH + 0.03), (*a, CH + 0.03)], mid, WOOD, DARKWOOD)
    face([(*c, CH), (*d_, CH), (*d_, CH + 0.03), (*c, CH + 0.03)], -mid, WOOD, (110, 56, 40))
for u0, u1 in ((CU - CR - 0.03, CU - CR + 0.07), (CU + CR - 0.07, CU + CR + 0.03)):        # where the padded rim ends
    face([(u0, CV, CH + 0.03), (u1, CV, CH + 0.03), (u1, CV, CH), (u0, CV, CH)], (0, 1, 0), WOOD, (110, 56, 40))
face([(CU - CR - 0.03, CV, CH - 0.07), (CU + CR + 0.03, CV, CH - 0.07), (CU + CR + 0.03, CV, CH), (CU - CR - 0.03, CV, CH)],
     (0, 1, 0), WOOD, DARKWOOD)
face([(u, v, CH - 0.07) for u, v in half(CR + 0.02)], (0, 0, -1), WOOD, DARKWOOD)
for u, v in ((CU - 0.55, CV - 0.2), (CU + 0.48, CV - 0.2), (CU - 0.04, CV - 0.58)):
    box(u, v, 0, u + 0.09, v + 0.09, CH - 0.07, WOOD, DARKWOOD, skip='z')
q.solid((CU - CR - 0.03, CV - 0.66, 0), (CU + CR + 0.03, CV, CH + 0.03))
q.solid((CU - 0.55, CV - CR - 0.03, 0), (CU + 0.55, CV - 0.66, CH + 0.03))
# chips, the shoe of cards, and cards on the felt
for k, colour in enumerate(CHIPS):
    chips(CU - 0.22 + 0.075 * k, CV - 0.085, CH, 9 - (k * 2) % 5, colour)
    if k % 2:
        chips(CU - 0.22 + 0.075 * k, CV - 0.165, CH, 4 + k, colour)
box(CU + 0.57, CV - 0.2, CH, CU + 0.73, CV - 0.09, CH + 0.075, PAINT, (44, 36, 40))
box(CU + 0.58, CV - 0.215, CH, CU + 0.66, CV - 0.2, CH + 0.045, PAINT, (236, 232, 222))
for n, (du, dv, a) in enumerate(((-0.50, -0.36, -35), (-0.45, -0.38, -35), (-0.02, -0.62, 0), (0.05, -0.62, 6), (0.48, -0.40, 40))):
    c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    pts = [(CU + du + x * c_ - y * s_, CV + dv + x * s_ + y * c_, CH + 0.002 + 0.001 * (n % 2))
           for x, y in ((-0.03, -0.045), (0.03, -0.045), (0.03, 0.045), (-0.03, 0.045))]
    face(pts, (0, 0, 1), PAINT, (244, 240, 230))
    face([(x, y, z + 0.0005) for x, y, z in [np.array(pts).mean(0) + 0.3 * (np.array(v) - np.array(pts).mean(0)) for v in pts]], (0, 0, 1), PAINT,
         (176, 36, 36) if n % 2 else (30, 28, 30))
# the places of the players: three chairs that look at the dealer
CHAIR_R = 1.56
for angle in (224, 270, 316):
    a = math.radians(angle)
    u, v = CU + CHAIR_R * math.cos(a), CV + CHAIR_R * math.sin(a)
    chair(1720, u, v, (CU - u, CV - v))

# ---------------------------------------------------------------------------------------------------------------- the layout table
LU0, LU1, LV0, LV1, LH = 2.55, 4.85, 4.45, 5.55, 0.82
face([(LU0 + 0.08, LV0 + 0.08, LH), (LU1 - 0.08, LV0 + 0.08, LH), (LU1 - 0.08, LV1 - 0.08, LH), (LU0 + 0.08, LV1 - 0.08, LH)], (0, 0, 1),
     'cs_felt_wheel', light=1.0, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
for u0, v0, u1, v1 in ((LU0, LV0, LU1, LV0 + 0.08), (LU0, LV1 - 0.08, LU1, LV1), (LU0, LV0 + 0.08, LU0 + 0.08, LV1 - 0.08),
                       (LU1 - 0.08, LV0 + 0.08, LU1, LV1 - 0.08)):
    box(u0, v0, LH - 0.1, u1, v1, LH + 0.035, WOOD, (112, 58, 42))
face([(LU0, LV0, LH - 0.1), (LU1, LV0, LH - 0.1), (LU1, LV1, LH - 0.1), (LU0, LV1, LH - 0.1)], (0, 0, -1), WOOD, DARKWOOD)
legs(LU0 + 0.06, LV0 + 0.06, LU1 - 0.06, LV1 - 0.06, LH - 0.1, thick=0.1)
q.solid((LU0, LV0, 0), (LU1, LV1, LH + 0.035))
for k, (du, dv, n) in enumerate(((0.55, 0.45, 3), (0.9, 0.62, 5), (1.36, 0.38, 2), (1.75, 0.6, 1), (1.95, 0.3, 4))):
    chips(LU0 + du, LV0 + dv, LH, n, CHIPS[k])
for k, colour in enumerate(CHIPS[:4]):
    for i in range(2):
        chips(LU1 - 0.45 + 0.08 * k, LV1 - 0.16 - 0.075 * i, LH, 10 - i * 3 - k, colour)
# The rake to pull in the chips.
rod((LU0 + 0.3, LV1 - 0.19, LH + 0.012), (LU0 + 1.2, LV1 - 0.17, LH + 0.012), 0.011, (200, 160, 110), 6, texture=WOOD)
box(LU0 + 1.19, LV1 - 0.26, LH, LU0 + 1.23, LV1 - 0.1, LH + 0.028, WOOD, (200, 160, 110))

# Under it is the place where Nina sat every evening while her mother learned.
lying('kid', LU0 + 1.3, LV0 + 0.52, 0.006, 0.8, 0.64, 0, texture='cs_kid')
rod((LU0 + 0.5, LV0 + 0.53, 0.0), (LU0 + 0.5, LV0 + 0.53, 0.045), 0.22, (176, 62, 60), 14, texture=PAINT)
rod((LU0 + 0.5, LV0 + 0.53, 0.045), (LU0 + 0.5, LV0 + 0.53, 0.085), 0.22, (204, 84, 76), 14, 0.14, PAINT)
disc(LU0 + 0.5, LV0 + 0.53, 0.085, 0.14, PAINT, (214, 96, 86), 14)
disc(LU0 + 0.5, LV0 + 0.53, 0.0855, 0.025, PAINT, (130, 44, 44), 8)
for k in range(4):
    chips(LU0 + 0.88 + 0.075 * k, LV0 + 0.22 + 0.02 * (k % 2), 0.0, 6 - k, CHIPS[(k + 1) % 5])
for k, colour in enumerate(((204, 50, 40), (50, 90, 190), (60, 150, 70))):
    rod((LU0 + 1.62 + 0.05 * k, LV0 + 0.3 + 0.07 * k, 0.012), (LU0 + 1.72 + 0.04 * k, LV0 + 0.24 + 0.09 * k, 0.012), 0.008, colour, 5, caps=True)

# ---------------------------------------------------------------------------------------------------------------- the cut wheel
WU, WV, WZ = 6.35, 3.25, 0.78          # the middle of the cut face, and the top of its stand
box(WU - 0.62, WV - 0.14, WZ - 0.05, WU + 0.62, WV + 0.58, WZ, WOOD, DARKWOOD)
legs(WU - 0.56, WV - 0.08, WU + 0.56, WV + 0.52, WZ - 0.05)
q.solid((WU - 0.62, WV - 0.14, 0), (WU + 0.62, WV + 0.58, WZ + 0.2))
# The profile from the rim to the middle: (radius, height), and what the surface between this point and the next one is.
PROFILE = [(0.52, 0.02, WOOD, (112, 58, 40)), (0.52, 0.11, WOOD, (168, 100, 62)), (0.47, 0.17, WOOD, (192, 128, 76)),
           (0.40, 0.15, STEEL, (205, 208, 212)), (0.37, 0.085, WOOD, (126, 70, 46)), (0.30, 0.07, None, None), (0.215, 0.085, WOOD, (196, 138, 84)),
           (0.08, 0.16, STEEL, BRASS), (0.035, 0.175, STEEL, BRASS), (0.0, 0.175, None, None)]
N = 12


def ring_point(r, z, k):
    a = math.pi * k / N
    return (WU + r * math.cos(a), WV + r * math.sin(a), WZ + z)


for (r0, z0, texture, colour), (r1, z1, *_) in zip(PROFILE, PROFILE[1:]):
    for k in range(N):
        pts = [ring_point(r0, z0, k), ring_point(r0, z0, k + 1), ring_point(r1, z1, k + 1), ring_point(r1, z1, k)]
        mid = math.pi * (k + 0.5) / N
        if r0 == r1:
            normal = (math.cos(mid), math.sin(mid), 0)
        else:
            slope = (z1 - z0) / (r0 - r1)
            normal = (math.cos(mid) * slope, math.sin(mid) * slope, 1.0)
        if r1 == 0:
            pts = pts[:3]
        if texture is None:                                   # the ring of the pockets: red and black
            texture_, colour_ = PAINT, (172, 34, 32) if k % 2 else (30, 28, 30)
        else:
            texture_, colour_ = texture, colour
        face(pts, normal, texture_, colour_)
    if texture is None:
        for k in range(1, N):                                 # the brass frets between the pockets
            a = ring_point(r0, z0 + 0.004, k)
            b = ring_point(r1, z1 + 0.004, k)
            rod(a, b, 0.006, BRASS, 4)
# the cut face: the block of wood under the profile, on both sides of the middle
for side in (-1, 1):
    for (r0, z0, *_), (r1, z1, *_) in zip(PROFILE, PROFILE[1:]):
        if r0 == r1:
            continue
        a, b = WU + side * r0, WU + side * r1
        pts = [(a, WV, WZ), (b, WV, WZ), (b, WV, WZ + z1), (a, WV, WZ + z0)]
        face(pts, (0, -1, 0), 'cs_endwood', light=1.0, uv=[(u * 1.3, -(z - WZ) * 5) for u, v, z in pts])
# what is inside: the spindle with two bearings, the steel weight ring and the screws
for u0, u1, z0, z1, colour in ((-0.022, 0.022, 0.0, 0.175, (188, 190, 196)), (-0.075, -0.022, 0.02, 0.05, (96, 98, 104)),
                               (0.022, 0.075, 0.02, 0.05, (96, 98, 104)), (-0.075, -0.022, 0.1, 0.128, (96, 98, 104)),
                               (0.022, 0.075, 0.1, 0.128, (96, 98, 104)), (-0.46, -0.40, 0.035, 0.085, (120, 122, 128)),
                               (0.40, 0.46, 0.035, 0.085, (120, 122, 128)), (-0.2, 0.2, 0.045, 0.06, BRASS)):
    face([(WU + u0, WV - 0.004, WZ + z0), (WU + u1, WV - 0.004, WZ + z0), (WU + u1, WV - 0.004, WZ + z1), (WU + u0, WV - 0.004, WZ + z1)],
         (0, -1, 0), STEEL, colour, light=1.0)
# the turret on top, whole, because it is screwed on
rod((WU, WV + 0.035, WZ + 0.175), (WU, WV + 0.035, WZ + 0.27), 0.022, BRASS, 8, 0.014)
rod((WU - 0.11, WV + 0.035, WZ + 0.245), (WU + 0.11, WV + 0.035, WZ + 0.245), 0.009, BRASS, 6, caps=True)
rod((WU, WV + 0.035, WZ + 0.27), (WU, WV + 0.035, WZ + 0.30), 0.02, BRASS, 8, 0.004)
rod((ring_point(0.385, 0.135, 8)), (ring_point(0.385, 0.165, 8)), 0.016, (240, 240, 236), 8, 0.008, caps=True)   # the ball
upright_paper('cutwheel', (WU, WV - 0.146, WZ - 0.062), 'S', 0.36, 0.108)

# ---------------------------------------------------------------------------------------------------------------- waistcoats


def waistcoat(u, v, z, size, colour, buttons=BRASS):
    """A waistcoat on its hanger, seen from the front, with its shoulders at z."""
    def pt(x, dz, side, depth):
        return (u + side * x * size, v + depth, z + dz * size)
    pieces = (((0.0, -0.30), (0.06, 0.0), (0.16, -0.035), (0.135, -0.15)), ((0.0, -0.30), (0.135, -0.15), (0.21, -0.25)),
              ((0.0, -0.30), (0.21, -0.25), (0.20, -0.56), (0.0, -0.55)), ((0.0, -0.55), (0.20, -0.56), (0.055, -0.63)))
    outline = ((0.0, -0.30), (0.06, 0.0), (0.16, -0.035), (0.135, -0.15), (0.21, -0.25), (0.20, -0.56), (0.055, -0.63), (0.0, -0.55))
    for side in (-1, 1):
        for piece in pieces:
            face([pt(x, dz, side, -0.012) for x, dz in piece], (0, -1, 0), PAINT, colour, light=1.0 if side < 0 else 0.86)
            face([pt(x, dz, side, 0.012) for x, dz in piece], (0, 1, 0), PAINT, tuple(int(c * 0.7) for c in colour))
        for (x0, d0), (x1, d1) in zip(outline, outline[1:]):        # the edge of the padded cloth, all around
            face([pt(x0, d0, side, -0.012), pt(x1, d1, side, -0.012), pt(x1, d1, side, 0.012), pt(x0, d0, side, 0.012)],
                 (side * (d0 - d1), 0, side and (x1 - x0)), PAINT, tuple(int(c * 0.62) for c in colour))
        face([pt(0.0, -0.30, side, -0.014), pt(0.06, 0.0, side, -0.014), pt(0.035, -0.01, side, -0.014)], (0, -1, 0), PAINT,
             tuple(int(c * 0.55) for c in colour))
    face([pt(-0.062, 0.0, 1, -0.0135), pt(0.062, 0.0, 1, -0.0135), pt(0.0, -0.31, 1, -0.0135)], (0, -1, 0), PAINT, (226, 222, 212))
    for k in range(3):
        c = z + (-0.34 - 0.075 * k) * size
        r = 0.012 * size
        face([(u - r, v - 0.016, c), (u, v - 0.016, c - r), (u + r, v - 0.016, c), (u, v - 0.016, c + r)], (0, -1, 0), STEEL, buttons, light=1.1)
    # the hanger
    for side in (-1, 1):
        rod(pt(0.0, 0.035, side, 0), pt(0.15, -0.03, side, 0), 0.009, (200, 160, 110), 5, texture=WOOD)
    rod((u, v, z + 0.035 * size), (u, v, 1.78), 0.004, (190, 190, 195), 4)


RACK_V = D - 0.34
rod((0.25, RACK_V, 1.78), (3.34, RACK_V, 1.78), 0.018, (200, 200, 205), 8, caps=True)
for u in (0.25, 3.34):
    rod((u, RACK_V, 1.78), (u, D, 1.78), 0.014, (200, 200, 205), 6)
for n, (size, colour) in enumerate(((1.28, (24, 22, 26)), (1.18, (112, 30, 38)), (1.1, (34, 66, 52)), (1.02, (40, 46, 82)),
                                    (0.96, (24, 22, 26)), (0.9, (122, 36, 40)))):
    waistcoat(0.52 + 0.45 * n, RACK_V + (0.02 if n % 2 else -0.02), 1.68, size, colour)
waistcoat(3.13, RACK_V - 0.03, 1.66, 0.55, (168, 34, 40), (240, 214, 120))
q.solid((0.25, RACK_V - 0.06, 0.95), (3.34, RACK_V + 0.06, 1.8))
upright_paper('tag', (3.2, RACK_V - 0.062, 1.33), 'S', 0.09, 0.112)
upright_paper('sizes', (1.55, D - 0.012, 2.0), 'S', 0.96, 0.16)
# the shoe shelf below them
box(0.25, D - 0.34, 0.16, 3.2, D, 0.2, WOOD, DARKWOOD, solid=True)
for u in (0.3, 1.7, 3.1):
    box(u, D - 0.3, 0, u + 0.05, D, 0.16, WOOD, DARKWOOD, skip='z')
for u in (0.55, 1.15, 2.05, 2.6):
    for du in (0.0, 0.13):
        middle, toe = u + du + 0.05, D - 0.31
        sole = [(middle + x, toe + y) for x, y in ((-0.03, 0.0), (0.03, 0.0), (0.05, 0.05), (0.042, 0.21), (-0.042, 0.21), (-0.05, 0.05))]
        upper = [(middle + (x - middle) * 0.75, toe + 0.012 + (y - toe) * 0.92, 0.255 if y - toe < 0.1 else 0.29) for x, y in sole]
        for k in range(6):
            (x0, y0), (x1, y1) = sole[k], sole[(k + 1) % 6]
            face([(x0, y0, 0.2), (x1, y1, 0.2), upper[(k + 1) % 6], upper[k]], (y1 - y0, x0 - x1, 0.3), PAINT, BLACK)
        for corners in ((0, 1, 2, 5), (5, 2, 3, 4)):
            face([upper[k] for k in corners], (0, -0.2, 1), PAINT, (26, 22, 22))

# ---------------------------------------------------------------------------------------------------------------- the back wall
BU0, BU1, BZ0, BZ1 = 3.55, 5.75, 0.95, 2.05
box(BU0 - 0.07, D - 0.035, BZ0 - 0.07, BU1 + 0.07, D, BZ1 + 0.07, WOOD, TRIM)
face([(BU0, D - 0.037, BZ0), (BU1, D - 0.037, BZ0), (BU1, D - 0.037, BZ1), (BU0, D - 0.037, BZ1)], (0, -1, 0), 'cs_board', light=1.0,
     uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
box(BU0, D - 0.09, BZ0 - 0.06, BU1, D - 0.035, BZ0 - 0.035, WOOD, TRIM)
for du in (0.3, 0.42, 1.6):
    box(BU0 + du, D - 0.075, BZ0 - 0.035, BU0 + du + 0.07, D - 0.063, BZ0 - 0.023, PAINT, (240, 240, 232))
# the plates of those who passed
upright_paper('passed', (4.65, D - 0.012, 2.72), 'S', 0.84, 0.14)
for i in range(len(NAMES)):
    u, z = 3.75 + 0.45 * (i % 5), 2.49 - 0.14 * (i // 5)
    upright_paper('plate%d' % i, (u, D - 0.012, z), 'S', 0.42, 0.105)
framed('rules', (6.35, D, 1.66), 'S', 0.72, 0.96)

# ---------------------------------------------------------------------------------------------------------------- the trays
# A side board against the back wall with the trays. Glasses of water, and glasses full of marbles.
TU0, TU1, TZ = 5.95, 7.4, 0.9
box(TU0, D - 0.5, TZ - 0.045, TU1, D - 0.02, TZ, WOOD, TRIM, solid=True)
legs(TU0 + 0.03, D - 0.47, TU1 - 0.03, D - 0.05, TZ - 0.045)
box(TU0 + 0.05, D - 0.47, 0.3, TU1 - 0.05, D - 0.05, 0.33, WOOD, DARKWOOD)
q.solid((TU0, D - 0.5, 0), (TU1, D - 0.02, TZ))


def tray(u, v, z, kind):
    for r0, r1, z0, z1 in ((0.0, 0.2, 0.0, 0.012),):
        rod((u, v, z + z0), (u, v, z + z1), r1, (185, 188, 194), 14)
        disc(u, v, z + z1, r1, STEEL, (168, 172, 178), 14)
    rod((u, v, z + 0.012), (u, v, z + 0.03), 0.2, (200, 203, 208), 14)
    rod((u, v, z + 0.03), (u, v, z + 0.012), 0.196, (150, 153, 160), 14)
    for n, (du, dv) in enumerate(((-0.09, 0.04), (0.05, 0.09), (0.09, -0.05), (-0.04, -0.09))):
        if kind == 'water':
            q.vessel((u + du, v + dv, z + 0.012), 0.11, 0.028, 0.038, 0.095, (196, 214, 220), (90, 165, 215), sides=8)
        else:
            q.vessel((u + du, v + dv, z + 0.012), 0.11, 0.028, 0.038, 0.078, (196, 214, 220), (60, 74, 86), sides=8)
            for k, colour in enumerate(((210, 60, 50), (60, 120, 200), (70, 170, 90), (230, 190, 60), (170, 80, 170))):
                a = k * 1.26 + n
                mu, mv = u + du + 0.019 * math.cos(a), v + dv + 0.019 * math.sin(a)
                mz = z + 0.012 + 0.092 + 0.008 * (k % 2)
                for up in (1, -1):
                    for quarter in range(4):
                        b0, b1 = quarter * math.pi / 2, (quarter + 1) * math.pi / 2
                        face([(mu + 0.015 * math.cos(b0), mv + 0.015 * math.sin(b0), mz), (mu + 0.015 * math.cos(b1), mv + 0.015 * math.sin(b1), mz),
                              (mu, mv, mz + up * 0.015)], (math.cos(b0 + 0.78), math.sin(b0 + 0.78), up), PAINT, colour, light=1.0)


tray(6.28, D - 0.27, TZ, 'water')
tray(7.02, D - 0.27, TZ, 'marbles')
tray(6.65, D - 0.26, 0.33, 'water')
# the walking line to the board and back, in white tape, with a corner to go round
for u0, v0, u1, v1 in ((1.9, 6.85, 6.7, 6.91), (1.9, 7.85, 6.7, 7.91), (1.9, 6.91, 1.96, 7.85), (6.64, 6.91, 6.7, 7.85)):
    box(u0, v0, 0, u1, v1, 0.004, PAINT, (236, 236, 228), skip='z')
# two chairs for those who wait for their turn, against the west wall
for v in (7.1, 7.75):
    chair(1720, 0.34, v, (1, 0))

# ---------------------------------------------------------------------------------------------------------------- the office


def partition(axis, at, span, hole=None):
    """A wall of the office. It is 10 cm thick, from at to at + 0.1 along `axis`."""
    pieces = [(span[0], span[1], 0, H)]
    if hole:
        pieces = [(span[0], hole[0], 0, H), (hole[1], span[1], 0, H), (hole[0], hole[1], DOOR_HIGH, H)]
    for a0, a1, z0, z1 in pieces:
        if a1 - a0 < 0.001:
            continue
        wall_piece(axis, at, a0, a1, z0, z1, -1)
        wall_piece(axis, at + 0.1, a0, a1, z0, z1, 1)
        if axis == 1:
            q.solid((a0, at, z0), (a1, at + 0.1, z1))
        else:
            q.solid((at, a0, z0), (at + 0.1, a1, z1))


partition(1, OV, (OU + 0.1, W), OFFICE_DOOR)
partition(0, OU, (OV + 0.1, D))
# the corner of the two walls, boards and rail around both of its sides
wall_piece(0, OU, OV, OV + 0.1, 0, H, -1)
wall_piece(1, OV, OU, OU + 0.1, 0, H, -1)
box(OU - 0.03, OV - 0.03, 1.04, OU, OV, 1.085, WOOD, TRIM)
# the frame of its door, and the underside above it
for u0, u1, z0, z1 in ((OFFICE_DOOR[0] - 0.05, OFFICE_DOOR[0], 0, DOOR_HIGH), (OFFICE_DOOR[1], OFFICE_DOOR[1] + 0.05, 0, DOOR_HIGH),
                       (OFFICE_DOOR[0] - 0.05, OFFICE_DOOR[1] + 0.05, DOOR_HIGH, DOOR_HIGH + 0.05)):
    box(u0, OV - 0.012, z0, u1, OV + 0.112, z1, WOOD, TRIM, skip='z' if z0 == 0 else '')
office_door = p.door('office', local(OFFICE_DOOR[0] - 0.03, OV + 0.05), 0)
upright_paper('office', (9.33, OV - 0.012, 1.62), 'S', 0.44, 0.11)
# the desk, with the chair behind it
DU0, DU1, DV0, DV1, DZ = 8.85, 10.35, 7.55, 8.25, 0.76
box(DU0, DV0, DZ - 0.045, DU1, DV1, DZ, WOOD, (132, 80, 54))
box(DU0 + 0.05, DV0 + 0.04, 0, DU0 + 0.1, DV1 - 0.04, DZ - 0.045, WOOD, DARKWOOD, skip='z')
box(DU1 - 0.45, DV0 + 0.04, 0, DU1 - 0.05, DV1 - 0.04, DZ - 0.045, WOOD, DARKWOOD, skip='z')
for k in range(3):
    box(DU1 - 0.33, DV1 - 0.04, 0.17 + 0.2 * k, DU1 - 0.17, DV1 - 0.025, 0.2 + 0.2 * k, STEEL, BRASS)
box(DU0 + 0.1, DV0 + 0.06, 0.25, DU1 - 0.45, DV0 + 0.1, DZ - 0.045, WOOD, DARKWOOD)
q.solid((DU0, DV0, 0), (DU1, DV1, DZ))
chair(1806, 9.45, 8.8, (0, -1))
q.solid((9.18, 8.6, 0), (9.72, 9.17, 0.5))
q.solid((9.18, 8.92, 0.5), (9.72, 9.17, 1.1))
chair(1720, 9.45, 6.98, (0, 1))
# on the desk: the register, papers, a lamp, a cup
box(9.3, 7.82, DZ, 9.62, 8.05, DZ + 0.02, PAINT, (60, 40, 90))
box(9.32, 7.84, DZ + 0.02, 9.6, 8.03, DZ + 0.026, PAINT, (236, 232, 218))
for k in range(4):
    box(9.75 + 0.008 * k, 7.72 - 0.006 * k, DZ + 0.008 * k, 9.98 + 0.008 * k, 8.02 - 0.006 * k, DZ + 0.008 * (k + 1), PAINT, (234, 230, 214), skip='z')
rod((10.16, 7.72, DZ), (10.16, 7.72, DZ + 0.02), 0.07, (40, 76, 56), 8, caps=True)
rod((10.16, 7.72, DZ), (10.16, 7.72, DZ + 0.3), 0.012, BRASS, 6)
rod((10.16, 7.72, DZ + 0.28), (10.16, 7.72, DZ + 0.36), 0.11, (40, 96, 66), 10, 0.05, caps=False)
rod((10.16, 7.72, DZ + 0.359), (10.16, 7.72, DZ + 0.28), 0.048, (240, 226, 180), 10, 0.105)
disc(10.16, 7.72, DZ + 0.36, 0.05, PAINT, (40, 96, 66), 10)
q.vessel((9.08, 7.75, DZ), 0.095, 0.036, 0.042, 0.072, (236, 232, 222), (74, 46, 28), sides=8)
for i, (u, z) in enumerate(((8.75, 1.72), (9.55, 1.82), (10.35, 1.72))):
    framed('diploma%d' % i, (u, D, z), 'S', 0.48, 0.36, (150, 112, 60))
# a filing cabinet and a shelf of ledgers
box(10.4, 8.7, 0, 10.93, 9.55, 1.3, PAINT, (108, 116, 104), solid=True, skip='z')
for k in range(4):
    box(10.385, 8.76, 0.08 + 0.31 * k, 10.4, 9.49, 0.35 + 0.31 * k, PAINT, (128, 136, 122))
    box(10.37, 9.04, 0.25 + 0.31 * k, 10.385, 9.22, 0.28 + 0.31 * k, STEEL, (60, 60, 62))
box(W - 0.24, 6.9, 1.45, W, 8.4, 1.48, WOOD, DARKWOOD)
for k, (colour, high) in enumerate((((110, 40, 36), 0.3), ((44, 70, 54), 0.28), ((110, 40, 36), 0.31), ((40, 46, 80), 0.27), ((140, 108, 60), 0.3),
                                    ((44, 70, 54), 0.29), ((60, 44, 40), 0.26), ((110, 40, 36), 0.3))):
    box(W - 0.21, 6.98 + 0.085 * k, 1.48, W - 0.01, 7.055 + 0.085 * k, 1.48 + high, PAINT, colour)

# ---------------------------------------------------------------------------------------------------------------- the old photo
# on the wall of the office, where one sees it from the door
u0, u1, z0, z1 = 9.75, 10.71, 1.27, 1.99
box(u0 - 0.06, OV - 0.026, z0 - 0.06, u1 + 0.06, OV, z1 + 0.06, WOOD, (150, 112, 60))
face([(u0, OV - 0.028, z0), (u1, OV - 0.028, z0), (u1, OV - 0.028, z1), (u0, OV - 0.028, z1)], (0, -1, 0), 'cs_photo', light=1.0,
     uv=[(0, 1), (1, 1), (1, 0), (0, 0)])

# ---------------------------------------------------------------------------------------------------------------- the coffee corner
box(W - 0.6, 3.1, 0, W, 4.9, 0.88, WOOD, (150, 104, 72), skip='zX', solid=True)
box(W - 0.63, 3.07, 0.88, W, 4.93, 0.92, PAINT, (206, 196, 176), skip='X')
for v in (3.14, 3.73, 4.32):
    box(W - 0.615, v, 0.08, W - 0.6, v + 0.53, 0.82, WOOD, (176, 126, 88))
    box(W - 0.63, v + 0.42, 0.55, W - 0.615, v + 0.46, 0.68, STEEL, (200, 200, 205))
# the coffee machine with its glass jug
box(10.55, 4.35, 0.92, 10.9, 4.68, 0.95, PAINT, (22, 18, 20))
box(10.76, 4.35, 0.95, 10.9, 4.68, 1.32, PAINT, (22, 18, 20))
box(10.55, 4.35, 1.22, 10.76, 4.68, 1.32, PAINT, (22, 18, 20))
q.vessel((10.65, 4.515, 0.95), 0.17, 0.075, 0.06, 0.1, (170, 190, 196), (70, 40, 22), sides=10)
rod((10.65, 4.43, 0.99), (10.65, 4.4, 1.08), 0.012, BLACK, 5)
# cups, a sugar tin, the money tin
for k, colour in enumerate(((214, 66, 52), (236, 232, 222), (60, 100, 160), (236, 232, 222), (230, 190, 70))):
    q.vessel((10.55 + 0.17 * (k % 2), 3.3 + 0.13 * k, 0.92), 0.09, 0.034, 0.041, 0.012, colour, (232, 228, 218), sides=8)
q.vessel((10.72, 4.12, 0.92), 0.13, 0.055, 0.055, 0.1, (150, 40, 40), (242, 240, 234), sides=10)
q.vessel((10.5, 4.15, 0.92), 0.08, 0.04, 0.04, 0.02, (188, 190, 196), (120, 100, 50), sides=8)
upright_paper('coffee', (W - 0.012, 3.55, 1.45), 'W', 0.34, 0.26)
# the table with two chairs near the door
TCU, TCV = 10.25, 1.45
rod((TCU, TCV, 0.0), (TCU, TCV, 0.025), 0.22, (60, 60, 62), 10, caps=True)
rod((TCU, TCV, 0.02), (TCU, TCV, 0.71), 0.035, (150, 150, 155), 8)
rod((TCU, TCV, 0.71), (TCU, TCV, 0.74), 0.34, (232, 224, 204), 14, texture=PAINT)
disc(TCU, TCV, 0.74, 0.34, PAINT, (232, 224, 204), 14)
disc(TCU, TCV, 0.71, 0.34, PAINT, (150, 140, 120), 14, up=-1)
q.solid((TCU - 0.3, TCV - 0.3, 0), (TCU + 0.3, TCV + 0.3, 0.74))
chair(1720, 10.3, 0.62, (0, 1))
chair(1720, 10.3, 2.3, (0, -1))
q.vessel((10.12, 1.35, 0.74), 0.095, 0.036, 0.042, 0.072, (60, 100, 160), (74, 46, 28), sides=8)
face([(10.2, 1.45, 0.742), (10.5, 1.4, 0.742), (10.54, 1.63, 0.742), (10.24, 1.68, 0.742)], (0, 0, 1), PAINT, (222, 218, 204))
# an umbrella stand and coat pegs by the door
box(W - 0.04, 5.15, 1.62, W, 6.2, 1.72, WOOD, DARKWOOD)
for v in (5.3, 5.55, 5.8, 6.05):
    rod((W - 0.04, v, 1.66), (W - 0.12, v, 1.68), 0.012, BRASS, 5, caps=True)
# a coat on one peg: the loop, the body, two sleeves, collar and buttons
COAT, COAT_DARK = (78, 58, 44), (56, 40, 30)


def coat_piece(points, depth, colour, thick=0.035):
    """A padded piece of cloth before the east wall. points: (v, z) in a ring. depth: how far its front is from the wall."""
    front, back = [(W - depth, v, z) for v, z in points], [(W - depth + thick, v, z) for v, z in points]
    face(front, (-1, 0, 0), PAINT, colour, light=0.95)
    middle = np.array(points).mean(0)
    for k in range(len(points)):
        j = (k + 1) % len(points)
        out = (np.array(points[k]) + points[j]) / 2 - middle
        face([front[k], front[j], back[j], back[k]], (0, out[0], out[1]), PAINT, COAT_DARK)


# its loop, over the peg
coat_piece(((5.268, 1.655), (5.30, 1.71), (5.30, 1.692), (5.283, 1.655)), 0.127, COAT_DARK, 0.008)
coat_piece(((5.317, 1.655), (5.30, 1.692), (5.30, 1.71), (5.332, 1.655)), 0.127, COAT_DARK, 0.008)
coat_piece(((5.22, 1.66), (5.38, 1.66), (5.48, 1.60), (5.46, 1.26), (5.50, 0.88), (5.10, 0.88), (5.14, 1.26), (5.12, 1.60)), 0.10, COAT)
coat_piece(((5.12, 1.60), (5.17, 1.54), (5.12, 1.08), (5.05, 1.09)), 0.115, COAT_DARK)
coat_piece(((5.48, 1.60), (5.55, 1.09), (5.48, 1.08), (5.43, 1.54)), 0.115, COAT_DARK)
coat_piece(((5.22, 1.66), (5.30, 1.40), (5.25, 1.61)), 0.112, COAT_DARK, 0.012)
coat_piece(((5.38, 1.66), (5.35, 1.61), (5.30, 1.40)), 0.112, COAT_DARK, 0.012)
for z in (1.30, 1.16, 1.02):
    coat_piece(((5.29, z), (5.305, z - 0.015), (5.32, z), (5.305, z + 0.015)), 0.104, (24, 18, 14), 0.004)

# the clock over the door of the office
rod((8.4, OV - 0.001, 2.55), (8.4, OV - 0.045, 2.55), 0.2, (52, 40, 30), 16, caps=True, texture=PAINT)
face([(8.4 + 0.17 * math.cos(k), OV - 0.047, 2.55 + 0.17 * math.sin(k)) for k in np.arange(16) * 2 * math.pi / 16], (0, -1, 0), PAINT, (242, 238, 224),
     light=1.1)
for a, length, width in ((math.radians(90 + 60), 0.09, 0.014), (math.radians(90), 0.14, 0.01)):
    d_ = np.array((math.cos(a), 0, math.sin(a)))
    n_ = np.array((-d_[2], 0, d_[0])) * width / 2
    c_ = np.array((8.4, OV - 0.05, 2.55))
    face([c_ - n_, c_ + n_, c_ + d_ * length + n_, c_ + d_ * length - n_], (0, -1, 0), PAINT, BLACK)

s.mesh.make()
sets.ceiling_lamps(p, local(W / 2 - 1.2, D / 2 - 0.6), 270, H, rows=3, columns=3, spacing=(3.3, 2.9), style='panel')
sets.ceiling_lamps(p, local(9.3, 8.0), 270, H, rows=1, columns=1, style='panel', seed=2)

# ---------------------------------------------------------------------------------------------------------------- the building
# Cut the openings, and take the room out of the solid building.
solid = building.collision
parts = building.parts
cuts = [(u0, u1, z0, z1) for u0, u1, z0, z1 in ((*WINDOWS[0], SILL, HEAD), (*WINDOWS[1], SILL, HEAD), (FRONT_GLASS[0], FRONT_GLASS[1], SILL, HEAD),
                                               (ENTRY[0], ENTRY[1], -0.028, HEAD))]
for u0, u1, z0, z1 in cuts:
    low, high = (X0 + u0, FRONT - 0.1, F + z0), (X0 + u1, FRONT + 0.1, F + z1)
    parts = [cut.part(part, low, high) for part in parts]
    solid = cut.collision(solid, (low[0], FRONT - 0.3, low[2]), (high[0], FRONT + 0.3, high[2]))
solid = cut.collision(solid, (X0 - 0.02, FRONT + 0.05, F - 0.02), (X0 + W + 0.02, Y0 + D + 0.05, F + H))
p.change_building(parts, solid)
for u0, u1, z0, z1 in ((FRONT_GLASS[0], DOOR[0], SILL, HEAD), (DOOR[0], DOOR[1], 0.0, DOOR_HIGH), (DOOR[0], DOOR[1], DOOR_HIGH + 0.05, HEAD),
                       (DOOR[1], FRONT_GLASS[1], SILL, HEAD)):
    p.opening(local(u0, OUT_V, z0), local(u1, 0, z1))
# The fixed glass beside the door is an opening down to nearly the floor. We leave out the door, which has its own opening.
for u0, u1 in ((ENTRY[0], DOOR[0] - 0.04), (DOOR[1] + 0.04, ENTRY[1])):
    p.opening(local(u0, OUT_V, 0.14), local(u1, 0, SILL + 0.01))

# ---------------------------------------------------------------------------------------------------------------- people
h = life.Home(p)
OUTSIDE = 0.26
h.point('street', X0 + 8.25, -4.6, OUTSIDE)


def point(name, u, v):
    h.point(name, *local(u, v)[:2], F)


point('in', 8.25, 0.75)
point('hall', 7.6, 2.3)
point('east', 9.3, 2.9)
point('mid', 5.4, 3.9)
point('front', 5.4, 2.3)
point('left', 2.6, 2.22)
point('right', 4.9, 2.22)
point('behind_card', 5.3, 3.45)
point('mirrors', 2.0, 3.9)
point('back', 5.9, 6.0)
point('westback', 1.6, 6.3)
point('rack', 1.6, 8.3)
point('door_o', 8.4, 5.6)
point('office', 8.4, 7.0)
point('desk', 8.5, 8.6)
point('coffee', 9.75, 3.6)
point('side', 9.7, 1.99)
h.link('street', 'in', 'hall', 'front', 'mid', 'back', 'door_o', 'office', 'desk')
h.link('hall', 'side')
h.link('hall', 'east', 'coffee')
h.link('hall', 'door_o')
h.link('mid', 'behind_card', 'mirrors', 'westback', 'rack')
h.link('mirrors', 'left')
h.link('front', 'right')
h.link('back', 'westback')


def spot(name, at_point, u, v, look, action, up=0.0):
    h.spot(name, at_point, local(u, v)[:2], look, action, F, up=up)


spot('deal', 'behind_card', CU, CV + 0.38, (0, -1), 'stand')
spot('player', 'left', CU + CHAIR_R * math.cos(math.radians(224)), CV + CHAIR_R * math.sin(math.radians(224)), (0.72, 0.69), 'at_table', 0.13)
spot('player_side', 'right', CU + CHAIR_R * math.cos(math.radians(316)), CV + CHAIR_R * math.sin(math.radians(316)), (-0.72, 0.69), 'at_table', 0.13)
spot('smile', 'mirrors', 0.85, 3.5, (-1, 0), 'talk')
spot('smile2', 'mirrors', 0.85, 4.9, (-1, 0), 'stand')
spot('layout', 'back', 3.7, 5.9, (0, -1), 'stand')
spot('board', 'back', 4.6, 8.4, (0, 1), 'look')
spot('rack', 'rack', 1.6, 8.65, (0, 1), 'look')
spot('watch', 'front', 5.45, 2.55, (-1, 0), 'look')
spot('wait', 'westback', 0.34, 7.1, (1, 0), 'sit', 0.13)
spot('desk', 'desk', 9.45, 8.8, (0, -1), 'at_table', 0.15)
spot('coffee', 'coffee', 10.0, 3.8, (1, 0), 'stand')
spot('cup', 'side', 10.3, 2.3, (0, -1), 'sit', 0.13)
spot('wheel', 'front', 6.35, 2.65, (0, 1), 'talk')
# Where people come from and go to, around the ends of the row.
h.away(X0 - 11.0, -4.6, OUTSIDE)
h.away(X0 + 26.0, -4.6, OUTSIDE)
h.person(57, 'man', {15: 'desk', 18: 'watch', 19: 'wheel', 20: 'coffee', 21: 'watch', 22: 'desk', 23: 'out'})       # Mr. Pilbeam
h.person(171, 'man', {18: 'deal', 19: 'smile', 20: 'cup', 21: 'layout', 22: 'out'})
h.person(172, 'woman', {17: 'smile2', 18: 'player', 19: 'deal', 20: 'board', 21: 'smile', 22: 'out'})
h.person(93, 'woman', {18: 'layout', 19: 'player_side', 20: 'rack', 21: 'deal', 22: 'out'})                           # Nina's mother

# ---------------------------------------------------------------------------------------------------------------- what must work
p.street = p.world((X0 + 8.25, -4.4, 0.9))[0]
p.ini += '\n[Indoor.CardSchoolLV]\nBox=%s\nSky=4\n' % '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(p.world(local(0, 0, -0.5))[0]), *(p.world(local(W, D, H + 0.2))[0]))
p.goals = {'inside the door': world(8.25, 1.0, 0.6), 'behind the card table': world(5.2, 3.5, 0.6), 'at the mirrors': world(1.8, 3.6, 0.6),
           'at the waistcoats': world(1.8, 8.4, 0.6), 'at the trays': world(6.6, 8.4, 0.6), 'behind the desk': world(8.4, 8.6, 0.6),
           'at the coffee': world(9.7, 3.7, 0.6)}
EYES = [world(*q_) for q_ in ((8.25, 0.7, 1.7), (5.6, 3.6, 1.7), (1.9, 3.5, 1.7), (2.0, 8.0, 1.7), (6.6, 8.0, 1.7), (8.5, 8.8, 1.7),
                              (9.6, 2.9, 1.7), (7.0, 5.0, 1.7), (2.0, 0.6, 1.7))]
DOORS = ()

# ---------------------------------------------------------------------------------------------------------------- pictures
VIEWS = {
    'street': ((X0 + 4.0, -14.0, 2.2), (X0 + 6.0, -2.0, 1.7), 70),
    'door_outside': ((X0 + 8.6, -6.0, 1.9), (X0 + 7.0, -1.0, 1.4), 65),
    'from_door': (local(8.4, 0.35, 1.75), local(3.6, 6.0, 0.8), 85),
    'card_table': (local(5.9, 1.0, 1.9), local(2.9, 3.0, 0.6), 70),
    'felt': (local(3.75, 3.35, 2.1), local(3.75, 2.2, 0.8), 70),
    'mirrors': (local(3.3, 6.5, 1.75), local(0.3, 2.6, 0.7), 75),
    'cut_wheel': (local(6.35, 2.0, 1.55), local(6.35, 3.4, 0.82), 55),
    'back': (local(4.0, 5.9, 1.8), local(3.2, 9.6, 1.35), 85),
    'waistcoats': (local(1.9, 7.6, 1.55), local(1.8, 9.6, 1.25), 75),
    'trays': (local(6.65, 8.3, 1.65), local(6.65, 9.4, 0.85), 70),
    'under_table': (local(3.9, 3.55, 0.85), local(3.7, 5.1, 0.1), 65),
    'office': (local(8.3, 6.65, 1.75), local(10.0, 9.4, 1.0), 85),
    'office_wall': (local(9.6, 4.2, 1.6), local(9.6, 6.4, 1.5), 75),
    'coffee': (local(8.2, 3.0, 1.75), local(10.9, 3.9, 0.8), 75),
    'to_front': (local(2.0, 6.3, 1.8), local(8.0, 0.5, 0.9), 85),
    'to_east': (local(3.0, 3.6, 1.8), local(10.5, 4.5, 0.9), 85),
}


def draw(name, size=(1600, 1000), textures=1024):
    eye, target, fov = VIEWS[name]
    return scene.picture(p.things(), p.world(eye)[0], p.world(target)[0], size, fov, textures={None: 256, **{t: textures for t in (
        'cs_papers', 'cs_rules', 'cs_board', 'cs_felt_card', 'cs_felt_wheel', 'cs_sign', 'cs_photo')}})


if __name__ == '__main__':
    problems = p.check(EYES, DOORS)
    print('\n'.join(problems) or 'every check passed')
    out = p.save()
    print(out)
    names = sys.argv[1:] or list(VIEWS)
    for name in names:
        if name in VIEWS:
            draw(name).save(os.path.join(out, 'view_%s.png' % name))
    sheet = Image.new('RGB', (1600, 1500))
    for i, name in enumerate(('door_outside', 'from_door', 'card_table', 'back', 'cut_wheel', 'mirrors')):
        sheet.paste(Image.open(os.path.join(out, 'view_%s.png' % name)).resize((800, 500)), (800 * (i % 2), 500 * (i // 2)))
    sheet.resize((1600, 1500)).save(os.path.join(out, 'progress.png'))
    top = scene.picture(p.things(), world(W / 2, D / 2 - 0.01, 14), world(W / 2, D / 2, 0), (1400, 1250), 52, cut=world(0, 0, 2.3)[2],
                        textures=256, swings=p, up=(0, 1, 0))
    top.save(os.path.join(out, 'plan.png'))
