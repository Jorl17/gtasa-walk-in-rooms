"""The control cabin of the Big Ear, the radio telescope in the desert: the long portacabin at the foot of the dish.

The cabin is 8 x 20 m. It has a door with steps on the south, three windows on the south and three on the north, towards the dish.
We keep all of them and make them real. The two north windows of the control end are joined into one long window, so that the
people at the desk see the dish. Inside, from east (local -y) to west: the control room with the tape machines, the desk and the
pen recorder, the middle room with the door, the blackboard and the coffee, and behind it a room for night shifts and a tape store.

Local frame: x goes north (towards the dish), y goes west. The floor is F above the ground."""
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
import flat
import life
import moving
import scene
import sets
import txd
from place import Place

p = Place('BigEar', 'des_teleshed2_01', (-327, 1541), 19480)
B = p.building
F = 1.06                        # our floor, the landing of the steps
C = F + 2.55                    # our ceiling, just under the eaves
X, Y = 3.86, 9.87               # inner faces of the outer walls
OX, OY = 4.0, 10.0              # outer faces
DOOR = (2.57, 3.46)             # the opening of the street door along y
DOOR_TOP = F + 2.07
PART = 5.10                     # the wall between the middle room and the two back rooms
NIGHT_DOOR = (-2.97, -2.08)
PASSAGE = (1.45, 3.0)
DIVIDER = -0.25                 # the wall between the night room and the tape store
SILL, HEAD = 2.09, 3.18         # the small windows
SMALL = ((-7.55, -5.72), (-3.37, -1.52), (5.64, 7.48))
BIG = (-7.55, -1.52)            # the long window to the dish
BIG_SILL, BIG_HEAD = F + 0.94, F + 2.21
rng = random.Random(7)

# ------------------------------------------------------------------------------------------------------------- textures


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/' + name, size)


def speckled(size, base, spread, seed):
    r = np.random.RandomState(seed)
    a = np.clip(np.array(base, float) + r.randn(size[1], size[0], 1) * spread, 0, 255)
    return Image.fromarray(a.astype(np.uint8))


# Plain colours, all on one sheet, so that all furniture has one material.
COLOURS = {'white': (226, 224, 214), 'cream': (205, 196, 168), 'beige': (186, 176, 148), 'grey': (138, 140, 138), 'dark': (62, 64, 66),
           'black': (30, 30, 32), 'silver': (178, 182, 186), 'wood': (128, 90, 56), 'darkwood': (86, 58, 38), 'green': (74, 104, 82),
           'red': (156, 52, 40), 'blue': (62, 82, 122), 'brown': (84, 56, 34), 'paper': (232, 228, 208), 'olive': (108, 108, 74),
           'blanket': (132, 60, 48), 'yellow': (214, 176, 62), 'lamp': (250, 226, 150), 'oil': (22, 14, 8), 'slate': (92, 100, 108)}
NAMES = list(COLOURS)
sheet = Image.new('RGB', (256, 256))
for i, name in enumerate(NAMES):
    sheet.paste(speckled((48, 48), COLOURS[name], 4, i), (i % 5 * 48 + 4 * 0, i // 5 * 48))
PALETTE = p.texture('be_colours', sheet, plain=True)

floor = speckled((256, 256), (128, 132, 122), 9, 3)
d = ImageDraw.Draw(floor)
for k in range(0, 257, 64):
    d.line((k, 0, k, 256), fill=(100, 104, 96), width=1)
    d.line((0, k, 256, k), fill=(100, 104, 96), width=1)
FLOOR = p.texture('be_floor', floor, plain=True)

wall = speckled((64, 256), (206, 199, 174), 4, 4)                       # one repeat is the whole height of the room
wall.paste(speckled((64, 100), (104, 126, 108), 4, 5), (0, 156))
ImageDraw.Draw(wall).rectangle((0, 152, 63, 159), fill=(84, 60, 42))
ImageDraw.Draw(wall).rectangle((0, 248, 63, 255), fill=(64, 60, 54))
WALL = p.texture('be_wall', wall, plain=True)

# All papers, screens and dials, on one sheet.
atlas = Image.new('RGB', (1024, 1024), (40, 40, 40))
REGION = {}


def region(name, box, image):
    atlas.paste(image.resize((box[2] - box[0], box[3] - box[1])), box[:2])
    REGION[name] = box


def screen(kind, seed):
    r = random.Random(seed)
    im = Image.new('RGB', (256, 192), (6, 22, 10))
    d = ImageDraw.Draw(im)
    g, dim = (130, 255, 160), (60, 180, 96)
    for x in range(8, 256, 40):
        d.line((x, 8, x, 184), fill=(24, 74, 40))
    for y in range(8, 192, 35):
        d.line((8, y, 248, y), fill=(24, 74, 40))
    mono = font('consola.ttf', 15)
    if kind == 'spectrum':
        pts = [(8 + i * 3, 150 - r.random() * 14 - (105 if i == 49 else 40 if i in (48, 50) else 0)) for i in range(81)]
        d.line(pts, fill=g, width=4)
        d.text((12, 10), 'CH 37  1420.4556 MHz', font=mono, fill=g)
        d.text((12, 168), 'BAND 50 kHz   GAIN 8', font=mono, fill=dim)
    elif kind == 'text':
        d.text((10, 8), 'HORN A   INTEGRATE 12 s', font=mono, fill=g)
        for row in range(8):
            d.text((10, 30 + row * 18), '%02d:%02d:%02d  %04d  %04d  %02d' % (3, 10 + row, r.randint(0, 59), r.randint(100, 999),
                   r.randint(100, 999), r.randint(1, 9)), font=mono, fill=g if row != 5 else (210, 255, 210))
        d.rectangle((10, 176, 18, 186), fill=g)
    else:
        for i in range(160):
            x, y = r.randint(12, 244), r.randint(26, 180)
            d.rectangle((x, y, x + 1, y + 1), fill=g)
        d.ellipse((60, 40, 196, 176), outline=dim)
        d.line((128, 40, 128, 176), fill=dim)
        d.line((60, 108, 196, 108), fill=dim)
        d.ellipse((146, 66, 174, 94), outline=g, width=5)
        d.text((10, 6), 'SKY  RA 19h  DEC +27', font=mono, fill=g)
    return im


region('spectrum', (0, 0, 256, 192), screen('spectrum', 1))
region('columns', (256, 0, 512, 192), screen('text', 2))
region('sky', (512, 0, 768, 192), screen('sky', 3))

# The printout: columns of numbers on striped paper, one group circled in red.
im = Image.new('RGB', (384, 512), (238, 236, 222))
d = ImageDraw.Draw(im)
for y in range(40, 500, 48):
    d.rectangle((24, y, 360, y + 23), fill=(210, 230, 208))
for y in range(10, 512, 22):
    d.ellipse((6, y, 14, y + 8), fill=(120, 116, 106))
    d.ellipse((370, y, 378, y + 8), fill=(120, 116, 106))
mono = font('consolab.ttf', 20)
d.text((34, 12), 'BIG EAR  HORN A  03:14', font=mono, fill=(40, 40, 40))
r = random.Random(11)
for row in range(19):
    for column in range(6):
        value = '%d' % r.choice((1, 1, 1, 2, 1, 2, 1, 3))
        if column == 3 and 6 <= row <= 11:
            value = '7KTQ41'[row - 6]
        d.text((48 + column * 52, 44 + row * 24), value, font=mono, fill=(50, 50, 60))
d.ellipse((184, 178, 230, 340), outline=(196, 30, 30), width=5)
d.text((240, 232), 'HUH?', font=font('segoeprb.ttf', 38), fill=(196, 30, 30))
region('printout', (0, 192, 384, 704), im)


def note(size, lines, paper=(240, 236, 214), ink=(34, 40, 90), face='segoepr.ttf', pin=True, margin=14):
    im = Image.new('RGB', size, paper)
    d = ImageDraw.Draw(im)
    y = margin
    for text, height, colour in lines:
        f = font(face, height)
        while d.textlength(text, font=f) > size[0] * 0.9:
            f = font(face, height := height - 1)
        d.text((margin, y), text, font=f, fill=colour or ink)
        y += round(height * 1.4)
    assert y <= size[1], 'the text is too long for its paper: %d' % y
    if pin:
        d.ellipse((size[0] // 2 - 7, 3, size[0] // 2 + 7, 17), fill=(170, 40, 36))
    return im


RED = (176, 34, 30)
region('bet', (384, 192, 640, 512), note((256, 320), [('THE BET', 34, RED), ('A real signal', 24, None), ('before 2000.', 24, None),
       ('PELL: yes, $20', 26, None), ('AMARA: no, $20', 26, None), ('and one month', 22, None), ('of night shifts.', 22, None)], margin=22))
region('letter', (640, 192, 1024, 704), note((384, 512), [('THE LIL\' PROBE INN', 30, (30, 96, 50)), ('To the people at the dish,', 20, None),
       ('Last week one of you told', 20, None), ('my customers that the lights', 20, None), ('were a weather balloon.', 20, None),
       ('Three of them went home', 20, None), ('sober. Please keep your', 20, None), ('science up your own hill.', 20, None),
       ('Your dish may drink at', 20, None), ('my bar. You may not.', 20, None), ('  - The Management', 22, None)],
       paper=(244, 242, 232), face='cour.ttf', margin=30))
region('sleeping', (640, 896, 896, 1024), note((256, 128), [('SHHH.', 36, RED), ('On nights. No banging.', 20, None)], margin=20))

# The paper of the pen recorder: two traces on ruled paper.
im = Image.new('RGB', (512, 128), (236, 232, 212))
d = ImageDraw.Draw(im)
for x in range(0, 512, 16):
    d.line((x, 0, x, 128), fill=(196, 208, 190))
for y in range(0, 128, 16):
    d.line((0, y, 512, y), fill=(196, 208, 190))
r = random.Random(5)
for base, colour, spike in ((40, (170, 30, 30), 0), (90, (30, 36, 110), 300)):
    d.line([(x, base + r.uniform(-4, 4) - (34 * math.exp(-((x - spike) / 7) ** 2) if spike else 0)) for x in range(0, 513, 3)], fill=colour, width=2)
region('chart', (0, 704, 512, 832), im)

# The map of the sky on the table: hour circles, stars and one pencil ring.
im = Image.new('RGB', (384, 256), (24, 34, 62))
d = ImageDraw.Draw(im)
for k in range(1, 8):
    d.line((k * 48, 8, k * 48, 248), fill=(70, 86, 120))
    d.text((k * 48 + 3, 236), '%dh' % (15 + k), font=font('consola.ttf', 13), fill=(190, 196, 210))
for k in range(1, 5):
    d.line((8, k * 51, 376, k * 51), fill=(70, 86, 120))
r = random.Random(9)
for i in range(420):
    x, y = r.randint(6, 376), r.randint(6, 228)
    s = r.choice((1, 1, 1, 1, 2, 2, 3))
    d.ellipse((x, y, x + s, y + s), fill=(232, 232, 220))
d.ellipse((196, 70, 232, 106), outline=(240, 196, 60), width=3)
d.text((238, 74), 'again?', font=font('Inkfree.ttf', 24), fill=(240, 196, 60))
region('skymap', (0, 832, 384, 1024), im)


def label(text):
    im = Image.new('RGB', (128, 32), (232, 226, 200))
    d = ImageDraw.Draw(im)
    size = 26
    while d.textlength(text, font=font('Inkfree.ttf', size)) > 116:
        size -= 1
    d.text((64, 16), text, font=font('Inkfree.ttf', size), fill=(30, 30, 60), anchor='mm', stroke_width=1 if size > 18 else 0,
           stroke_fill=(30, 30, 60))
    return im


for i, text in enumerate(('1987 SPRING', '1988 VEGA', '1989 ALL SKY', '1990 HORN B', '1991 NIGHTS', '1992 KEEP', 'KEEP TOO', '1986 NOISE')):
    region('label%d' % i, (384 + i % 4 * 128, 832 + i // 4 * 32, 512 + i % 4 * 128, 864 + i // 4 * 32), label(text))
for n, (text, hour, minute) in enumerate((('LOCAL', 3, 14), ('SIDEREAL', 9, 42))):
    im = Image.new('RGB', (128, 128), (58, 60, 62))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 124, 124), fill=(238, 236, 226), outline=(20, 20, 20), width=4)
    for k in range(12):
        a = k * math.pi / 6
        d.line((64 + 46 * math.sin(a), 64 - 46 * math.cos(a), 64 + 54 * math.sin(a), 64 - 54 * math.cos(a)), fill=(20, 20, 20), width=3)
    for a, length, width in (((hour + minute / 60) * math.pi / 6, 30, 6), (minute * math.pi / 30, 44, 4)):
        d.line((64, 64, 64 + length * math.sin(a), 64 - length * math.cos(a)), fill=(20, 20, 20), width=width)
    d.text((64, 88), text, font=font('arialbd.ttf', 13), fill=(120, 30, 30), anchor='mm')
    region('clock%d' % n, (384 + n * 128, 896, 512 + n * 128, 1024), im)
im = Image.new('RGB', (128, 64), (196, 198, 190))
d = ImageDraw.Draw(im)
for k in range(2):
    d.rectangle((6 + k * 62, 8, 60 + k * 62, 56), fill=(232, 226, 196), outline=(40, 40, 40), width=2)
    d.arc((12 + k * 62, 20, 54 + k * 62, 62), 215, 325, fill=(30, 30, 30), width=2)
    d.line((33 + k * 62, 50, 24 + k * 74, 24), fill=(170, 30, 30), width=2)
region('meters', (896, 896, 1024, 960), im)
region('model', (896, 960, 1024, 992), label('BIG EAR 1:100'))
region('log', (896, 992, 1024, 1024), label('LOG 1992'))
PAPERS = p.texture('be_papers', atlas)

# The blackboard: the sum of the received frequency, which leaves something over.
board = speckled((1024, 512), (44, 66, 54), 5, 8)
d = ImageDraw.Draw(board)
CHALK = (226, 230, 222)


def chalk(x, y, text, size, colour=CHALK):
    y += 30                                   # the board is 1024 x 512, the sum is in its middle
    f = font('Inkfree.ttf', size)
    assert x + d.textlength(text, font=f) < 1010, text
    d.text((x, y), text, font=f, fill=colour, stroke_width=1, stroke_fill=colour)


chalk(36, 16, 'CHANNEL 37, 03:14', 46, (240, 214, 120))
chalk(36, 84, 'what we heard             1420.4556', 44)
chalk(36, 138, 'hydrogen at rest        - 1420.4058', 44)
chalk(36, 192, 'Earth spins, Earth orbits -    0.0391', 44)
chalk(36, 246, 'the Sun drifts            -    0.0517', 44)
d.line((36, 336, 800, 336), fill=CHALK, width=4)
chalk(36, 318, 'LEFT OVER                    - 0.0410', 50)
chalk(36, 384, '(should be 0.0000.  checked 9 times)', 38, (240, 150, 140))
chalk(830, 318, '???', 70, (240, 150, 140))
chalk(770, 40, 'NOT the', 34)
chalk(770, 82, 'microwave', 34)
chalk(770, 124, '(Pell)', 30)
BOARD = p.texture('be_board', board)


# ------------------------------------------------------------------------------------------------------------- helpers


def shade(facing):
    return (196, 140) if facing[2] > 0.7 else (178, 126) if abs(facing[0]) > 0.7 else (160, 114)


def plain(colour):
    i = NAMES.index(colour)
    u, v = (i % 5 * 48 + 24) / 256, (i // 5 * 48 + 24) / 256
    return lambda pts: np.array([(u + 0.01 * (k % 2), v + 0.01 * (k // 2 % 2)) for k in range(len(pts))])


def poly(m, points, facing, colour, solid=False, light=None):
    m.face(points, facing, PALETTE, plain(colour), light or shade(np.asarray(facing, float) / np.linalg.norm(facing)), solid)


def box(m, low, high, colour, solid=False, skip=''):
    """A box in one colour. skip: faces that nobody sees, of 'xXyYzZ'."""
    x0, y0, z0 = low
    x1, y1, z1 = high
    faces = {'x': ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)),
             'X': ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
             'y': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
             'Y': ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),
             'z': ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)),
             'Z': ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1))}
    for key, (points, facing) in faces.items():
        if key not in skip:
            poly(m, points, facing, colour)
    if solid:
        m.solid.boxes.append((*map(float, low), *map(float, high), 0, 0, 187, 0))


def paper(m, corners, facing, name):
    """A part of the sheet of papers. corners: top left, top right, bottom right, bottom left, as the reader sees them."""
    x0, y0, x1, y1 = [q / 1024 for q in REGION[name]]
    table = {tuple(np.round(c, 4)): uv for c, uv in zip(np.asarray(corners, float), ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))}
    m.face(corners, facing, PAPERS, lambda pts: np.array([table[tuple(np.round(q, 4))] for q in pts]), (188, 150))


def upright(m, axis, at, a0, a1, z0, z1, facing, name):
    """A paper or screen on an upright plane. a0 to a1 along the other axis."""
    # The reader looks against `facing`: their right is +x for a face to -y, -x to +y, +y to +x, -y to -x.
    left, right = (a0, a1) if (axis == 1 and facing < 0) or (axis == 0 and facing > 0) else (a1, a0)
    pt = (lambda a, z: (at, a, z)) if axis == 0 else (lambda a, z: (a, at, z))
    n = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    paper(m, [pt(left, z1), pt(right, z1), pt(right, z0), pt(left, z0)], n, name)


def lying(m, centre, width, depth, z, look, name):
    """A paper that lies flat. look: degrees, the direction in which its reader looks."""
    a = math.radians(look)
    up = np.array((math.cos(a), math.sin(a)))
    right = np.array((math.sin(a), -math.cos(a)))
    c = np.asarray(centre, float)
    q = [c - right * width / 2 + up * depth / 2, c + right * width / 2 + up * depth / 2,
         c + right * width / 2 - up * depth / 2, c - right * width / 2 - up * depth / 2]
    paper(m, [(*v, z) for v in q], (0, 0, 1), name)


def mug(m, x, y, z, colour):
    ring = [(x + 0.042 * math.cos(a), y + 0.042 * math.sin(a)) for a in np.arange(8) * math.pi / 4]
    for k in range(8):
        a, b = ring[k], ring[(k + 1) % 8]
        poly(m, [(*a, z), (*b, z), (*b, z + 0.095), (*a, z + 0.095)], (a[0] + b[0] - 2 * x, a[1] + b[1] - 2 * y, 0), colour)
    poly(m, [(*q, z + 0.085) for q in ring], (0, 0, 1), 'oil')
    box(m, (x + 0.04, y - 0.008, z + 0.02), (x + 0.065, y + 0.008, z + 0.075), colour, skip='x')


def legs(m, x0, y0, x1, y1, z0, z1, colour, size=0.05):
    for x in (x0, x1 - size):
        for y in (y0, y1 - size):
            box(m, (x, y, z0), (x + size, y + size, z1), colour, skip='zZ')


# ------------------------------------------------------------------------------------------------------------- the shell
shell = flat.Model(p)
SMALL_HOLES = [(a, b, SILL, HEAD) for a, b in SMALL]
NORTH_HOLES = [(*BIG, BIG_SILL, BIG_HEAD), (*SMALL[2], SILL, HEAD)]
SOUTH_HOLES = SMALL_HOLES + [(*DOOR, F, DOOR_TOP)]
V = (F, C)
for axis, at, span, facing, holes in ((0, -X, (-Y, Y), 1, SOUTH_HOLES), (0, X, (-Y, Y), -1, NORTH_HOLES),
                                      (1, -Y, (-X, X), 1, []), (1, Y, (-X, X), -1, [])):
    shell.wall(axis, at, span, C, facing, WALL, holes, uv=0.5, v=V, base=F, solid=False)
# The walls are solid boxes from the inner to the outer face, so that nobody gets between them.


def slab(low, high):
    shell.solid.boxes.append((*map(float, low), *map(float, high), 0, 0, 187, 0))


for x0, x1, holes in ((-OX, -X, SOUTH_HOLES), (X, OX, NORTH_HOLES)):
    edge = -Y
    for a, b, z0, z1 in sorted(holes):
        slab((x0, edge, F), (x1, a, C))
        if z0 > F:
            slab((x0, a, F), (x1, b, z0))
        slab((x0, a, z1), (x1, b, C))
        edge = b
    slab((x0, edge, F), (x1, Y, C))
    slab((x0, -OY, 0), (x1, OY, F))
for y0, y1 in ((-OY, -Y), (Y, OY)):
    slab((-X, y0, 0), (X, y1, C))
shell.rect(2, F, (-X, -Y), (X, Y), 1, FLOOR, 0.5, light=(172, 122))
slab((-X, -Y, F - 0.12), (X, Y, F))
tiles = speckled((128, 128), (214, 210, 194), 9, 6)                  # acoustic tiles, 60 cm
d = ImageDraw.Draw(tiles)
for k in (0, 64):
    d.line((k, 0, k, 127), fill=(160, 158, 148), width=2)
    d.line((0, k, 127, k), fill=(160, 158, 148), width=2)
CEILING = p.texture('be_ceiling', tiles, plain=True)
shell.rect(2, C, (-X, -Y), (X, Y), -1, CEILING, 1 / 1.2, light=(168, 122), solid=True)
# The frame of the street door, and the threshold over the steps.
slab((-OX - 0.01, DOOR[0], F - 0.12), (-X, DOOR[1], F))
shell.reveal(0, (*DOOR, F, DOOR_TOP), -OX, -X, PALETTE, floor=PALETTE, solid=False)
# The wall to the back rooms, and the wall between them.
for y_from, face, holes in ((PART, -1, None), (PART + 0.12, 1, None)):
    shell.wall(1, y_from, (-X, X), C, face, WALL, [(*NIGHT_DOOR, F, DOOR_TOP), (*PASSAGE, F, F + 2.2)], uv=0.5, v=V, base=F, solid=False)
for a, b, top in ((*NIGHT_DOOR, DOOR_TOP), (*PASSAGE, F + 2.2)):
    # The bottom of the doorway ends just under the floor, which runs through it.
    shell.reveal(1, (a, b, F - 0.01, top), PART, PART + 0.12, PALETTE, solid=False)
for x0, x1, z0 in ((-X, NIGHT_DOOR[0], F), (NIGHT_DOOR[1], PASSAGE[0], F), (PASSAGE[1], X, F), (*NIGHT_DOOR, DOOR_TOP), (*PASSAGE, F + 2.2)):
    slab((x0, PART, z0), (x1, PART + 0.12, C))
for x_at, face in ((DIVIDER, -1), (DIVIDER + 0.12, 1)):
    shell.wall(0, x_at, (PART + 0.12, Y), C, face, WALL, uv=0.5, v=V, base=F, solid=False)
slab((DIVIDER, PART + 0.12, F), (DIVIDER + 0.12, Y, C))
# The reveal helper uses uv by position, so the frame of the door gets one colour from the sheet.
for k, q in enumerate(shell.faces.get(PALETTE, [])):
    points, facing, uv, light = q
    shell.faces[PALETTE][k] = (points, facing, plain('darkwood'), light)
# The frame outside, over the edges of the old opening of the painted door.
for y0, y1, z0, z1 in ((2.50, DOOR[0], F, DOOR_TOP + 0.07), (DOOR[1], 3.53, F, DOOR_TOP + 0.07), (DOOR[0], DOOR[1], DOOR_TOP, DOOR_TOP + 0.07)):
    box(shell, (-OX - 0.012, y0, z0), (-OX + 0.01, y1, z1), 'silver', skip='X')
shell.make('ar_bigear_shell')

# ------------------------------------------------------------------------------------------------------------- the building
cuts = [((-4.3, a, SILL), (-3.5, b, HEAD)) for a, b in SMALL]
cuts += [((3.5, SMALL[2][0], SILL), (4.3, SMALL[2][1], HEAD)), ((3.5, BIG[0], BIG_SILL), (4.3, BIG[1], BIG_HEAD))]
# The two painted windows that the long window replaces.
cuts += [((4.005, a, SILL), (4.3, b, HEAD)) for a, b in SMALL[:2]]
cuts += [((-4.06, DOOR[0], F + 0.004), (-3.99, DOOR[1], DOOR_TOP)), ((-3.99, 2.50, F - 0.05), (-3.7, 3.53, 3.16))]
parts = []
for q in B.parts:
    for low, high in cuts:
        q = cut.part(q, low, high)
    parts.append(q)
solid = B.collision
# The cabin was one solid box.
solid = cut.collision(solid, (-4.01, -10.02, 0.0), (4.01, 10.02, 3.655))
p.change_building(parts, solid)
B = p.building

# ------------------------------------------------------------------------------------------------------------- windows
p.texture('ah_curtains1', like=('svcunthoose', 'ah_curtains1'))
for (a, b), drapes, seed in ((SMALL[0], 'blind', 1), (SMALL[1], 'blind', 2), (SMALL[2], 'half', 3)):
    sets.window(p, (-X, (a + b) / 2, F), 0, width=b - a, sill=SILL - F, height=HEAD - SILL, wall=OX - X, drapes=drapes, seed=seed)
sets.window(p, (X, sum(SMALL[2]) / 2, F), 180, width=SMALL[2][1] - SMALL[2][0], sill=SILL - F, height=HEAD - SILL, wall=OX - X, drapes='open', seed=4)
sets.window(p, (X, sum(BIG) / 2, F), 180, width=BIG[1] - BIG[0], sill=BIG_SILL - F, height=BIG_HEAD - BIG_SILL, wall=OX - X, drapes=None, panes=4, seed=5)

# ------------------------------------------------------------------------------------------------------------- doors
p.opening((-OX, DOOR[0], F), (-X, DOOR[1], DOOR_TOP), 0)
street_door = p.door('steel', (-3.93, DOOR[1] + 0.03, F), 270)
night_door = p.door('panel', (NIGHT_DOOR[0] - 0.03, PART + 0.06, F), 0)

# ------------------------------------------------------------------------------------------------------------- tape machines
TAPES = [-3.30 + 0.86 * k for k in range(6)]     # the middle of each cabinet along x, against the east wall
FRONT = -Y + 0.55


def reel(m, x, y, z, angle):
    """A reel of tape that faces +y."""
    def at(r, a, out):
        return (x + r * math.cos(a), y + out, z + r * math.sin(a))
    ring = np.arange(12) * math.pi / 6 + angle
    poly(m, [at(0.168, a, 0.025) for a in ring], (0, 1, 0), 'silver')
    for k in range(3):                                                       # the windows of the flange show the tape
        a = angle + k * math.tau / 3
        poly(m, [at(0.062, a - 0.5, 0.027), at(0.135, a - 0.62, 0.027), at(0.142, a - 0.2, 0.027), at(0.142, a + 0.2, 0.027),
                 at(0.135, a + 0.62, 0.027), at(0.062, a + 0.5, 0.027)], (0, 1, 0), 'brown', light=(150, 108))
    poly(m, [at(0.045, a, 0.034) for a in ring[::2]], (0, 1, 0), 'white')
    poly(m, [at(0.014, a, 0.036) for a in ring[::3]], (0, 1, 0), 'black')


tapes = flat.Model(p)
turning = []
for k, x in enumerate(TAPES):
    box(tapes, (x - 0.40, -Y, F), (x + 0.40, FRONT, F + 1.95), 'slate', solid=True, skip='yz')
    box(tapes, (x - 0.36, FRONT, F + 0.95), (x + 0.36, FRONT + 0.006, F + 1.88), 'silver', skip='yz')
    for j, z in enumerate((F + 1.66, F + 1.27)):
        if k in (1, 4):
            turning.append((x, FRONT + 0.008, z, 0.3 * j + k))
        else:
            reel(tapes, x, FRONT + 0.008, z, rng.uniform(0, 2))
    box(tapes, (x - 0.30, FRONT + 0.006, F + 1.01), (x + 0.30, FRONT + 0.03, F + 1.07), 'black', skip='y')  # the heads
    upright(tapes, 1, FRONT + 0.004, x - 0.19, x + 0.19, F + 0.72, F + 0.91, 1, 'meters')
    for i in range(5):
        kx = x - 0.26 + i * 0.13
        box(tapes, (kx - 0.03, FRONT, F + 0.60), (kx + 0.03, FRONT + 0.035, F + 0.66), 'red' if i == 4 else 'black', skip='y')
    for i in range(5):
        box(tapes, (x - 0.30, FRONT, F + 0.16 + i * 0.07), (x + 0.30, FRONT + 0.008, F + 0.19 + i * 0.07), 'dark', skip='y')
    upright(tapes, 1, FRONT + 0.009, x - 0.17, x + 0.17, F + 0.50, F + 0.585, 1, 'label%d' % k)
# The receiver rack beside them, and two clocks above it.
box(tapes, (2.05, -Y, F), (3.55, -Y + 0.6, F + 1.75), 'dark', solid=True, skip='yz')
for i, z in enumerate((0.20, 0.52, 0.84, 1.16, 1.46)):
    box(tapes, (2.11, -Y + 0.6, F + z), (3.49, -Y + 0.62, F + z + 0.26), 'silver' if i % 2 else 'beige', skip='y')
    if i in (2, 4):
        upright(tapes, 1, -Y + 0.624, 2.2, 2.72, F + z + 0.02, F + z + 0.24, 1, 'meters')
        upright(tapes, 1, -Y + 0.624, 2.84, 3.40, F + z + 0.02, F + z + 0.24, 1, 'spectrum' if i == 4 else 'meters')
    else:
        for j in range(8):
            kx = 2.24 + j * 0.16
            box(tapes, (kx - 0.035, -Y + 0.62, F + z + 0.08), (kx + 0.035, -Y + 0.65, F + z + 0.16), 'black', skip='y')
for n, x in enumerate((2.42, 3.18)):
    upright(tapes, 1, -Y + 0.02, x - 0.19, x + 0.19, F + 1.92, F + 2.30, 1, 'clock%d' % n)
tapes.make('ar_bigear_tapes')
for n, (x, y, z, angle) in enumerate(turning):
    m = flat.Model(p)
    reel(m, 0, 0, 0, angle)
    thing = p.make([dff.merge(m.parts())], (x, y, z), col.Collision('new', 0), name='ar_bigear_reel%d' % n)
    moving.turn(p, thing, 'y', 55 + 6 * (n % 2))

# ------------------------------------------------------------------------------------------------------------- the long desk
desk = flat.Model(p)
TOP = F + 0.75
DX0, DX1, DY0, DY1 = 1.30, 2.20, -7.30, -2.10
box(desk, (DX0, DY0, TOP - 0.05), (DX1, DY1, TOP), 'beige')
desk.solid.boxes.append((DX0, DY0, F, DX1, DY1, TOP, 0, 0, 187, 0))
desk.solid.boxes.append((1.75, DY0, TOP, 2.18, DY1, TOP + 0.40, 0, 0, 187, 0))     # the screens
box(desk, (DX1 - 0.06, DY0 + 0.04, F + 0.12), (DX1 - 0.03, DY1 - 0.04, TOP - 0.05), 'green')          # the panel to the window
for y in (DY0, DY0 + 1.75, DY1 - 1.75, DY1 - 0.06):
    box(desk, (DX0 + 0.06, y, F), (DX1 - 0.06, y + 0.06, TOP - 0.05), 'dark', skip='zZ')
SEATS_Y = (-6.45, -4.70, -2.95)
SEAT_X = 0.70


def monitor(m, y, name):
    """A thick screen of 1992 that faces the sitter, who looks towards +x."""
    box(m, (1.90, y - 0.12, TOP), (2.08, y + 0.12, TOP + 0.05), 'beige', skip='z')
    box(m, (1.80, y - 0.21, TOP + 0.05), (2.14, y + 0.21, TOP + 0.39), 'cream')
    box(m, (1.793, y - 0.18, TOP + 0.08), (1.80, y + 0.18, TOP + 0.36), 'black', skip='X')
    upright(m, 0, 1.788, y - 0.165, y + 0.165, TOP + 0.095, TOP + 0.345, -1, name)


for y, name in zip(SEATS_Y, ('spectrum', 'columns', 'sky')):
    monitor(desk, y, name)
    box(desk, (1.38, y - 0.23, TOP), (1.56, y + 0.23, TOP + 0.03), 'cream', skip='z')                # keyboard
    for k in range(3):
        box(desk, (1.40 + k * 0.05, y - 0.20, TOP + 0.03), (1.435 + k * 0.05, y + 0.20, TOP + 0.038), 'grey', skip='z')
monitor(desk, -5.55, 'columns')
mug(desk, 1.50, -6.05, TOP, 'red')
mug(desk, 1.62, -3.45, TOP, 'white')
mug(desk, 1.95, -5.05, TOP, 'blue')
box(desk, (1.55, -4.15, TOP), (1.82, -3.80, TOP + 0.04), 'darkwood', skip='z')                         # logbook
lying(desk, (1.68, -3.97), 0.30, 0.09, TOP + 0.042, 0, 'log')
box(desk, (1.70, -2.55, TOP), (1.92, -2.30, TOP + 0.07), 'dark', skip='z')                             # telephone
box(desk, (1.73, -2.54, TOP + 0.07), (1.80, -2.31, TOP + 0.12), 'black')
lying(desk, (1.55, -7.0), 0.28, 0.37, TOP + 0.004, 0, 'printout')
# All of the desk stands a little nearer to the window, so that people can sit down between it and the chairs.
SHIFT = np.array((0.14, 0, 0))
desk.faces = {t: [(q + SHIFT, n, lambda pts, uv=uv: uv(pts - SHIFT), light) for q, n, uv, light in faces] for t, faces in desk.faces.items()}
desk.solid.boxes = [(b[0] + 0.14, *b[1:3], b[3] + 0.14, *b[4:]) for b in desk.solid.boxes]
desk.make('ar_bigear_desk')


def chair(number, x, y, look, z=F):
    """A chair of the game whose sitter looks in the direction `look`, in degrees."""
    thing = p.add(number, (x, y, z))
    own = 90 if number in (1806, 2356) else 270          # the direction in which its sitter looks, in the model
    thing.rows = sets.turn(look - own) @ B.rows
    v = np.vstack([q.v for q in thing.parts]) @ sets.turn(look - own)
    low, high = v.min(0), v.max(0)
    mid = (low + high) / 2
    thing.position = p.world((x - mid[0], y - mid[1], z - low[2]))[0]
    return thing


# The desk chairs get a smaller collision of their own, so that people can pass between them and sit down.
seats_ = [chair(1806, SEAT_X, y, 0) for y in SEATS_Y]
first = p.model(seats_[0])
first.collision = col.Collision(first.name, first.number)
first.collision.boxes = [(-0.14, -0.02, 0.0, 0.16, 0.28, 0.5, 0, 0, 187, 0), (-0.16, -0.13, 0.5, 0.18, -0.05, 1.0, 0, 0, 187, 0)]
for other in seats_[1:]:
    other.name, other.number, other.collision, other.flags = first.name, first.number, first.collision, first.flags
    other.copy_of, other.copy_name = first.copy_of, first.copy_name

# ------------------------------------------------------------------------------------------------------------- the pen recorder
pen = flat.Model(p)
box(pen, (-X, -5.55, F + 0.72), (-3.02, -3.55, F + 0.76), 'wood')
pen.solid.boxes.append((-X, -5.55, F, -3.02, -3.55, F + 0.76, 0, 0, 187, 0))
legs(pen, -X + 0.02, -5.52, -3.05, -3.58, F, F + 0.72, 'dark')
T = F + 0.76
box(pen, (-3.80, -5.15, T), (-3.14, -4.25, T + 0.17), 'olive', skip='z')                              # the recorder
box(pen, (-3.72, -5.10, T + 0.17), (-3.22, -4.55, T + 0.185), 'black', skip='z')
lying(pen, (-3.47, -4.62), 0.34, 0.95, T + 0.19, 90, 'chart')                                          # paper on the recorder
for i, colour in enumerate(('red', 'blue')):
    py = -4.87 + i * 0.13
    box(pen, (-3.82, py, T + 0.215), (-3.45, py + 0.014, T + 0.228), 'silver')                         # the pen arms
    box(pen, (-3.47, py - 0.012, T + 0.19), (-3.43, py + 0.026, T + 0.235), colour, skip='z')
for i in range(4):
    box(pen, (-3.75 + i * 0.14, -4.25, T + 0.06), (-3.68 + i * 0.14, -4.215, T + 0.11), 'black', skip='y')
# The paper runs over the edge of the table and in folds over the floor.
BAND = 0.34


def strip(m, a, b):
    """A piece of chart paper between two cross lines ((x, y, z) of the middle, direction of the width)."""
    (p0, w0), (p1, w1) = a, b
    q = [np.add(p0, np.multiply(w0, BAND / 2)), np.add(p1, np.multiply(w1, BAND / 2)),
         np.subtract(p1, np.multiply(w1, BAND / 2)), np.subtract(p0, np.multiply(w0, BAND / 2))]
    if np.cross(q[1] - q[0], q[3] - q[0])[2] > 0:       # its picture would be seen mirrored from above
        q = [q[1], q[0], q[3], q[2]]
    paper(m, q, -np.cross(q[1] - q[0], q[3] - q[0]), 'chart')


def back(m, a, b):
    (p0, w0), (p1, w1) = a, b
    q = [np.add(p0, np.multiply(w0, BAND / 2)), np.add(p1, np.multiply(w1, BAND / 2)),
         np.subtract(p1, np.multiply(w1, BAND / 2)), np.subtract(p0, np.multiply(w0, BAND / 2))]
    n = np.cross(q[1] - q[0], q[3] - q[0])
    if n[2] > 0:
        n = -n
    poly(m, q, n, 'paper')


path = [((-3.47, -4.14, T + 0.19), (1, 0, 0)), ((-3.47, -3.90, T + 0.004), (1, 0, 0)), ((-3.47, -3.53, T + 0.004), (1, 0, 0)),
        ((-3.45, -3.44, F + 0.45), (1, 0, 0)), ((-3.38, -3.20, F + 0.006), (1, 0, 0)), ((-3.05, -2.75, F + 0.008), (0.8, -0.6, 0)),
        ((-2.35, -2.55, F + 0.07), (0.3, -0.95, 0)), ((-1.90, -2.95, F + 0.008), (-0.7, -0.7, 0)), ((-1.95, -3.75, F + 0.05), (-1, 0.05, 0)),
        ((-2.30, -4.25, F + 0.012), (-0.8, 0.6, 0)), ((-2.25, -4.95, F + 0.06), (-1, -0.1, 0)), ((-1.75, -5.25, F + 0.01), (-0.5, -0.87, 0))]
for a, b in zip(path, path[1:]):
    strip(pen, a, b)
    if abs(a[0][2] - b[0][2]) > 0.15:
        back(pen, a, b)
# Boxes of fresh paper under the table.
box(pen, (-3.80, -5.45, F), (-3.30, -4.95, F + 0.30), 'beige', skip='z')
box(pen, (-3.78, -5.42, F + 0.30), (-3.34, -4.98, F + 0.38), 'paper', skip='z')

# A stack of old printouts and a low shelf under the windows.
for i in range(14):
    j = rng.uniform(-0.02, 0.02)
    box(pen, (-3.78 + j, -7.35 + j, F + i * 0.035), (-3.33 + j, -6.75 + j, F + i * 0.035 + 0.033), 'paper' if i % 3 else 'cream', skip='z')
pen.solid.boxes.append((-3.8, -7.38, F, -3.3, -6.73, F + 0.5, 0, 0, 187, 0))
box(pen, (-X, -2.95, F), (-3.50, -1.75, F + 0.66), 'darkwood', solid=True, skip='xz')
for k in range(2):
    box(pen, (-3.51, -2.90 + k * 0.57, F + 0.08), (-3.49, -2.38 + k * 0.57, F + 0.60), 'wood', skip='x')
    box(pen, (-3.49, -2.40 + k * 0.10, F + 0.34), (-3.47, -2.37 + k * 0.10, F + 0.42), 'silver', skip='x')
lying(pen, (-3.68, -2.3), 0.3, 0.22, F + 0.662, 180, 'label3')

# The table with the map of the sky, and the circled signal on it.
MX, MY = -1.25, -6.35
box(pen, (MX - 0.60, MY - 0.85, F + 0.74), (MX + 0.60, MY + 0.85, F + 0.78), 'darkwood')
pen.solid.boxes.append((MX - 0.6, MY - 0.85, F, MX + 0.6, MY + 0.85, F + 0.78, 0, 0, 187, 0))
legs(pen, MX - 0.57, MY - 0.82, MX + 0.57, MY + 0.82, F, F + 0.74, 'dark', 0.06)
lying(pen, (MX + 0.08, MY - 0.05), 1.45, 0.97, F + 0.784, 0, 'skymap')
lying(pen, (MX - 0.28, MY + 0.50), 0.36, 0.48, F + 0.788, 15, 'printout')
box(pen, (MX + 0.02, MY + 0.55, F + 0.79), (MX + 0.20, MY + 0.562, F + 0.80), 'red', skip='z')            # the red pencil
mug(pen, MX - 0.42, MY - 0.62, F + 0.78, 'white')
pen.make('ar_bigear_pen')

# ------------------------------------------------------------------------------------------------------------- the middle room
mid = flat.Model(p)
# The blackboard on the north wall, across from the door.
BY0, BY1 = 0.10, 3.30
box(mid, (X - 0.035, BY0 - 0.06, F + 0.86), (X, BY1 + 0.06, F + 2.34), 'wood', skip='X')
corners = [(X - 0.04, BY1, F + 2.28), (X - 0.04, BY0, F + 2.28), (X - 0.04, BY0, F + 0.92), (X - 0.04, BY1, F + 0.92)]
table = {tuple(np.round(c, 4)): uv for c, uv in zip(np.asarray(corners, float), ((0, 0), (1, 0), (1, 1), (0, 1)))}
mid.face(corners, (-1, 0, 0), BOARD, lambda pts: np.array([table[tuple(np.round(q, 4))] for q in pts]), (180, 140))
box(mid, (X - 0.11, BY0, F + 0.83), (X - 0.03, BY1, F + 0.86), 'darkwood', skip='X')                      # chalk tray
for y in (0.6, 0.75, 2.4):
    box(mid, (X - 0.09, y, F + 0.86), (X - 0.07, y + 0.08, F + 0.875), 'white', skip='z')
box(mid, (X - 0.10, 2.8, F + 0.86), (X - 0.05, 2.98, F + 0.90), 'brown', skip='z')
# The corkboard beside it, with the bet and the letter.
box(mid, (X - 0.02, 3.62, F + 0.98), (X, 4.98, F + 1.90), 'brown', skip='X')
upright(mid, 0, X - 0.022, 4.45, 4.89, F + 1.20, F + 1.75, -1, 'bet')
upright(mid, 0, X - 0.024, 3.72, 4.29, F + 1.04, F + 1.80, -1, 'letter')
# The printout of the night in a frame of tape, between the board and the long window.
upright(mid, 0, X - 0.012, -0.92, -0.32, F + 1.05, F + 1.85, -1, 'printout')
for z in (F + 1.83, F + 1.06):
    box(mid, (X - 0.016, -0.67, z), (X - 0.013, -0.57, z + 0.05), 'yellow', skip='X')
# Filing cabinets and a shelf of logbooks on the south wall.
for k in range(3):
    y = -1.05 + k * 0.52
    box(mid, (-X, y, F), (-X + 0.62, y + 0.5, F + 1.32), 'grey', solid=True, skip='xz')
    for j in range(3):
        box(mid, (-X + 0.62, y + 0.03, F + 0.05 + j * 0.42), (-X + 0.635, y + 0.47, F + 0.43 + j * 0.42), 'silver', skip='x')
        box(mid, (-X + 0.635, y + 0.18, F + 0.30 + j * 0.42), (-X + 0.66, y + 0.32, F + 0.33 + j * 0.42), 'dark', skip='x')
for z in (F + 1.55, F + 1.98):
    box(mid, (-X, -1.05, z), (-X + 0.30, 0.95, z + 0.03), 'wood')
    y = -1.0
    while y < 0.75:
        w, h = rng.uniform(0.05, 0.09), rng.uniform(0.27, 0.33)
        box(mid, (-X + 0.02, y, z + 0.03), (-X + 0.25, y + w - 0.008, z + 0.03 + h), rng.choice(('blue', 'green', 'red', 'darkwood', 'cream', 'dark')), skip='xz')
        y += w
box(mid, (-X + 0.05, 0.02, F + 1.32), (-X + 0.45, 0.40, F + 1.55), 'darkwood', skip='z')                  # an old radio valve tester
upright(mid, 0, -X + 0.452, 0.05, 0.37, F + 1.36, F + 1.51, 1, 'meters')
# Coat hooks beside the door.
box(mid, (-X, 1.55, F + 1.70), (-X + 0.03, 2.25, F + 1.78), 'darkwood', skip='x')
box(mid, (-X + 0.04, 1.62, F + 0.88), (-X + 0.14, 2.02, F + 1.70), 'white', skip='')                      # a lab coat
box(mid, (-X + 0.05, 1.77, F + 1.45), (-X + 0.15, 1.87, F + 1.70), 'grey', skip='x')
for y in (1.7, 2.15):
    box(mid, (-X + 0.03, y, F + 1.72), (-X + 0.10, y + 0.03, F + 1.75), 'silver', skip='x')
# A small table with two chairs.
TX, TY = 0.85, 1.35
SIP = 0.90                     # from the middle of the table to a chair that is pushed back a little
ring = [(TX + 0.40 * math.cos(a), TY + 0.40 * math.sin(a)) for a in np.arange(12) * math.pi / 6]
poly(mid, [(*q, F + 0.74) for q in ring], (0, 0, 1), 'cream')
for k in range(12):
    a, b = ring[k], ring[(k + 1) % 12]
    poly(mid, [(*a, F + 0.71), (*b, F + 0.71), (*b, F + 0.74), (*a, F + 0.74)], (a[0] + b[0] - 2 * TX, a[1] + b[1] - 2 * TY, 0), 'silver')
box(mid, (TX - 0.04, TY - 0.04, F), (TX + 0.04, TY + 0.04, F + 0.71), 'dark', skip='zZ')
box(mid, (TX - 0.25, TY - 0.25, F), (TX + 0.25, TY + 0.25, F + 0.02), 'dark', skip='z')
mid.solid.boxes.append((TX - 0.22, TY - 0.22, F, TX + 0.22, TY + 0.22, F + 0.74, 0, 0, 187, 0))
mug(mid, TX - 0.24, TY + 0.05, F + 0.74, 'white')
mug(mid, TX + 0.20, TY - 0.14, F + 0.74, 'green')
for k in range(5):
    a = rng.uniform(0, math.tau)
    x, y = TX + 0.06 + 0.09 * math.cos(a), TY + 0.12 + 0.09 * math.sin(a)
    box(mid, (x - 0.03, y - 0.03, F + 0.74), (x + 0.03, y + 0.03, F + 0.752), 'yellow', skip='z')        # crackers
# A model of the dish on a stand, 1 : 100.
MDX, MDY = 2.35, -0.80
box(mid, (MDX - 0.45, MDY - 0.45, F + 0.78), (MDX + 0.45, MDY + 0.45, F + 0.82), 'darkwood')
legs(mid, MDX - 0.42, MDY - 0.42, MDX + 0.42, MDY + 0.42, F, F + 0.78, 'darkwood', 0.06)
mid.solid.boxes.append((MDX - 0.45, MDY - 0.45, F, MDX + 0.45, MDY + 0.45, F + 0.82, 0, 0, 187, 0))
box(mid, (MDX - 0.32, MDY - 0.32, F + 0.82), (MDX + 0.32, MDY + 0.32, F + 0.84), 'olive', skip='z')
box(mid, (MDX - 0.09, MDY - 0.09, F + 0.84), (MDX + 0.09, MDY + 0.09, F + 1.05), 'white', skip='z')
box(mid, (MDX - 0.13, MDY - 0.13, F + 1.05), (MDX + 0.13, MDY + 0.13, F + 1.09), 'silver')
hub = np.array((MDX, MDY, F + 1.14))
axis = np.array((-0.55, -0.25, 0.80)) / np.linalg.norm((-0.55, -0.25, 0.80))      # it looks up, towards the door
u = np.cross(axis, (0, 0, 1))
u = u / np.linalg.norm(u)
v = np.cross(axis, u)
rings = [[hub + axis * deep + (u * math.cos(a) + v * math.sin(a)) * r for a in np.arange(14) * math.tau / 14]
         for r, deep in ((0.05, 0.0), (0.19, 0.035), (0.31, 0.11))]
for inner, outer in zip(rings, rings[1:]):
    for k in range(14):
        q = [inner[k], inner[(k + 1) % 14], outer[(k + 1) % 14], outer[k]]
        n = np.cross(q[2] - q[0], q[3] - q[1])
        n = n / np.linalg.norm(n)
        if n @ axis < 0:
            n = -n
        poly(mid, q, n, 'white' if k % 2 else 'cream', light=(190, 140))
        poly(mid, q, -n, 'grey', light=(140, 100))
tip = hub + axis * 0.30
for k in (0, 5, 9):
    a, side = rings[2][k], u * 0.006
    for n in (np.cross(tip - a, side), -np.cross(tip - a, side)):
        poly(mid, [a - side, a + side, tip + side, tip - side], n, 'dark')
box(mid, tuple(tip - 0.025), tuple(tip + 0.025), 'dark')
upright(mid, 0, MDX - 0.456, MDY - 0.14, MDY + 0.14, F + 0.70, F + 0.77, -1, 'model')
for low, high in (((MDX - 0.34, MDY - 0.34, F + 0.82), (MDX + 0.34, MDY + 0.34, F + 1.5)),             # the model
                  ((-X, -1.05, F + 1.32), (-X + 0.45, 0.95, F + 2.35)),                                      # tester and shelves
                  ((-X, 1.6, F + 0.85), (-X + 0.16, 2.06, F + 1.75))):                                      # the coat
    mid.solid.boxes.append((*low, *high, 0, 0, 187, 0))
mid.make('ar_bigear_middle')
chair(1810, TX - SIP, TY, 0)
chair(1810, TX + SIP, TY, 180)

# ------------------------------------------------------------------------------------------------------------- coffee
sets.kitchen(p, (-0.42, PART, F), 270, units=('fridge', 'sink'), style='steel', splash='mp_gs_kitchwall', wall_shelf=False, seed=3)
coffee = flat.Model(p)
CT = F + 0.93
box(coffee, (0.55, 4.68, CT), (0.92, 5.02, CT + 0.07), 'black', skip='z')                                  # the coffee machine
box(coffee, (0.55, 4.90, CT + 0.07), (0.92, 5.02, CT + 0.45), 'black', skip='z')
box(coffee, (0.55, 4.66, CT + 0.34), (0.92, 4.90, CT + 0.45), 'dark')
ring = [(0.735 + 0.085 * math.cos(a), 4.78 + 0.085 * math.sin(a)) for a in np.arange(8) * math.pi / 4]
for k in range(8):
    a, b = ring[k], ring[(k + 1) % 8]
    poly(coffee, [(*a, CT + 0.07), (*b, CT + 0.07), (*b, CT + 0.23), (*a, CT + 0.23)], (a[0] + b[0] - 1.47, a[1] + b[1] - 9.56, 0), 'oil')
poly(coffee, [(*q, CT + 0.23) for q in ring], (0, 0, 1), 'red')
for i, colour in enumerate(('red', 'white', 'blue')):
    mug(coffee, -0.02 + i * 0.14, 4.72, CT, colour)
# Shelf with tins above the counter.
box(coffee, (-0.35, 4.84, F + 1.62), (0.95, PART - 0.004, F + 1.65), 'wood')
for i, colour in enumerate(('red', 'olive', 'cream', 'blue', 'silver')):
    x = -0.25 + i * 0.23
    box(coffee, (x, 4.90, F + 1.65), (x + 0.13, 5.03, F + 1.65 + 0.17 + 0.03 * (i % 2)), colour, skip='z')
coffee.make('ar_bigear_coffee')

# ------------------------------------------------------------------------------------------------------------- night room
night = flat.Model(p)
# A cot along the west wall, with its head in the corner.
CX0, CX1, CY0, CY1 = -3.84, -1.80, 8.92, 9.85
legs(night, CX0, CY0, CX1, CY1, F, F + 0.34, 'dark', 0.06)
box(night, (CX0, CY0, F + 0.30), (CX1, CY1, F + 0.38), 'darkwood')
box(night, (CX0 + 0.03, CY0 + 0.02, F + 0.38), (CX1 - 0.03, CY1 - 0.02, F + 0.52), 'white', skip='z')
box(night, (CX0 + 0.55, CY0 - 0.01, F + 0.36), (CX1 - 0.02, CY1 - 0.01, F + 0.545), 'blanket', skip='')
box(night, (CX0 + 0.55, CY0 - 0.012, F + 0.545), (CX0 + 0.75, CY1 - 0.01, F + 0.555), 'white', skip='z')
box(night, (CX0 + 0.08, CY0 + 0.14, F + 0.52), (CX0 + 0.46, CY1 - 0.14, F + 0.63), 'paper', skip='z')
box(night, (CX0, CY0, F + 0.30), (CX0 + 0.05, CY1, F + 0.95), 'darkwood', skip='z')
night.solid.boxes.append((CX0, CY0, F, CX1, CY1, F + 0.55, 0, 0, 187, 0))
# Night stand with a lamp and a clock.
box(night, (-1.70, 9.40, F), (-1.20, 9.85, F + 0.55), 'wood', solid=True, skip='Yz')
box(night, (-1.62, 9.39, F + 0.34), (-1.28, 9.40, F + 0.48), 'darkwood', skip='Y')
box(night, (-1.52, 9.60, F + 0.55), (-1.38, 9.74, F + 0.57), 'dark', skip='z')
box(night, (-1.46, 9.66, F + 0.57), (-1.44, 9.68, F + 0.82), 'silver', skip='zZ')
box(night, (-1.55, 9.57, F + 0.82), (-1.35, 9.77, F + 0.99), 'lamp')
box(night, (-1.68, 9.46, F + 0.55), (-1.56, 9.54, F + 0.64), 'red', skip='z')
# Lockers on the wall to the tape store.
for k in range(3):
    y = 7.55 + k * 0.45
    box(night, (DIVIDER - 0.50, y, F), (DIVIDER, y + 0.43, F + 1.85), 'slate', solid=True, skip='Xz')
    for j in range(4):
        box(night, (DIVIDER - 0.51, y + 0.10, F + 1.55 + j * 0.05), (DIVIDER - 0.50, y + 0.33, F + 1.57 + j * 0.05), 'dark', skip='X')
    box(night, (DIVIDER - 0.53, y + 0.34, F + 0.95), (DIVIDER - 0.50, y + 0.37, F + 1.10), 'silver', skip='X')
box(night, (-2.9, 7.6, F + 0.001), (-1.3, 8.7, F + 0.012), 'blue', skip='z')                              # rug
box(night, (-2.82, 7.68, F + 0.012), (-1.38, 8.62, F + 0.015), 'blanket', skip='z')
for k, x in enumerate((-2.0, -1.82)):                                                                    # slippers
    box(night, (x, 8.55, F + 0.015), (x + 0.11, 8.82, F + 0.07), 'brown', skip='z')
upright(night, 1, Y - 0.012, -3.1, -2.3, F + 1.25, F + 1.65, -1, 'sleeping')
upright(night, 1, PART - 0.008, -2.90, -2.18, F + 2.12, F + 2.48, -1, 'sleeping')
night.make('ar_bigear_night')
chair(1810, -3.35, 8.35, -30)

# ------------------------------------------------------------------------------------------------------------- tape store
store = flat.Model(p)


def shelf(m, x0, y0, x1, y1, front):
    """A shelf of boxed reels. front: the side that people see, 'x' (towards -x), 'X' or 'y' (towards -y)."""
    along = 0 if front == 'y' else 1
    for z in (F + 0.08, F + 0.55, F + 1.02, F + 1.49, F + 1.96):
        box(m, (x0, y0, z - 0.025), (x1, y1, z), 'grey')
    for x in (x0, x1 - 0.03):
        for y in (y0, y1 - 0.03):
            box(m, (x, y, F), (x + 0.03, y + 0.03, F + 1.98), 'dark', skip='zZ')
    m.solid.boxes.append((x0, y0, F, x1, y1, F + 1.98, 0, 0, 187, 0))
    for level, z in enumerate((F + 0.08, F + 0.55, F + 1.02, F + 1.49)):
        s = (x0, y0)[along] + 0.05
        end = (x1, y1)[along] - 0.05
        while s < end - 0.1:
            w = rng.uniform(0.07, 0.10)
            colour = rng.choice(('beige', 'beige', 'cream', 'olive', 'brown', 'slate'))
            h = 0.33 if rng.random() < 0.9 else 0.28
            lean = rng.random() < 0.06
            if not lean:
                lo, hi = [x0 + 0.02, y0 + 0.02, z], [x1 - 0.02, y1 - 0.02, z + h]
                lo[along], hi[along] = s, s + w - 0.006
                box(m, lo, hi, colour, skip='z')
                if rng.random() < 0.5:
                    if front == 'y':
                        box(m, (s + 0.012, y0 + 0.012, z + 0.10), (s + w - 0.018, y0 + 0.02, z + 0.24), 'paper', skip='Y')
                    else:
                        face = x0 + 0.012 if front == 'x' else x1 - 0.02
                        box(m, (face, s + 0.012, z + 0.10), (face + 0.008, s + w - 0.018, z + 0.24), 'paper', skip='X' if front == 'x' else 'x')
            s += w


shelf(store, 0.10, Y - 0.36, 3.80, Y - 0.01, 'y')
shelf(store, DIVIDER + 0.13, 6.35, DIVIDER + 0.47, 9.30, 'X')
# A reading desk under the window, with a lamp and an open log.
box(store, (3.20, 5.85, F + 0.70), (X, 7.20, F + 0.74), 'wood')
store.solid.boxes.append((3.20, 5.85, F, X, 7.20, F + 0.74, 0, 0, 187, 0))
legs(store, 3.22, 5.88, X - 0.02, 7.17, F, F + 0.70, 'darkwood')
lying(store, (3.46, 6.45), 0.42, 0.30, F + 0.745, 0, 'printout')
box(store, (3.55, 6.95, F + 0.74), (3.70, 7.10, F + 0.77), 'dark', skip='z')
box(store, (3.62, 7.02, F + 0.77), (3.64, 7.04, F + 0.95), 'silver', skip='zZ')
box(store, (3.45, 6.90, F + 0.93), (3.66, 7.10, F + 0.99), 'green')
mug(store, 3.42, 6.05, F + 0.74, 'blue')
# Crates of blank reels.
for x, y, z, colour in ((2.95, 9.0, 0, 'beige'), (2.99, 9.02, 0.32, 'cream'), (2.30, 9.03, 0, 'beige')):
    box(store, (x, y - 0.45, F + z), (x + 0.55, y + 0.0, F + z + 0.31), colour, solid=True, skip='z')
    upright(store, 1, y - 0.452, x + 0.12, x + 0.43, F + z + 0.10, F + z + 0.19, -1, 'label%d' % (6 if z else 7))
store.make('ar_bigear_store')
chair(1810, 2.80, 6.45, 0)

# ------------------------------------------------------------------------------------------------------------- lamps
for at, rows_, columns, spacing in (((0.0, -5.4, F), 2, 2, (3.6, 3.6)), ((0.0, 2.0, F), 1, 2, (3.6, 3.0)),
                                    ((-2.0, 7.5, F), 1, 1, (2, 2)), ((1.8, 7.5, F), 1, 1, (2, 2))):
    sets.ceiling_lamps(p, at, 0, ceiling=C - F, rows=rows_, columns=columns, spacing=spacing)

# ------------------------------------------------------------------------------------------------------------- the zone
w0, w1 = p.world((-X, -Y, F))[0], p.world((X, Y, F))[0]
p.ini = '''[Indoor.BigEar]
; the control cabin of the radio telescope, which never had an enex. It has no music: here people listen to the sky.
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Big Ear
Sky=4
Windows=1
''' % (min(w0[0], w1[0]) - 0.1, min(w0[1], w1[1]) - 0.1, w0[2] - 0.6, max(w0[0], w1[0]) + 0.1, max(w0[1], w1[1]) + 0.1, B.position[2] + C + 0.3)

# ------------------------------------------------------------------------------------------------------------- the people
h = life.Home(p)
for name, x, y, z in (('street', -4.75, -1.2, 0.0), ('stairs', -4.75, 0.3, 0.0), ('landing', -4.75, 3.0, F), ('door', -2.9, 3.0, F),
                      ('middle', -1.6, 1.6, F), ('table', 0.46, 0.30, F), ('tableb', 1.24, 0.30, F), ('board', 2.6, 1.7, F),
                      ('coffee', -0.9, 3.5, F), ('south', -1.6, -1.3, F), ('lane', 0.1, -2.0, F), ('deskA', 1.0, -5.65, F), ('a0', -0.05, -5.65, F),
                      ('deskB', 1.0, -3.80, F), ('b0', -0.05, -3.80, F), ('eastw', -2.45, -8.3, F), ('east', -0.3, -8.2, F), ('penw', -2.55, -6.0, F), ('nightdoor', -2.52, 3.8, F),
                      ('night', -2.52, 6.2, F), ('cot', -2.7, 8.3, F), ('boardn', 1.0, 2.9, F)):
    h.point(name, x, y, z)
h.link('street', 'stairs', 'landing', 'door', 'middle', 'south', 'lane')
h.link('middle', 'table')
h.link('lane', 'tableb')
h.link('middle', 'coffee', 'boardn', 'board')
h.link('coffee', 'nightdoor', 'night', 'cot')
h.link('lane', 'b0', 'a0', 'east', 'eastw', 'penw')
h.link('b0', 'deskB')
h.link('a0', 'deskA')
h.spot('desk_a', 'deskA', (SEAT_X, SEATS_Y[0]), (1, 0), 'at_table', F, up=0.13)
h.spot('desk_b', 'deskB', (SEAT_X, SEATS_Y[2]), (1, 0), 'at_table', F, up=0.13)
h.spot('tea_a', 'table', (TX - SIP, TY), (1, 0), 'at_table', F, up=0.08)
h.spot('tea_b', 'tableb', (TX + SIP, TY), (-1, 0), 'sit', F, up=0.08)
h.spot('board', 'board', (2.9, 1.7), (1, 0), 'look', F)
h.spot('coffee', 'coffee', (-0.2, 3.9), (0, 1), 'stand', F)
h.spot('chart', 'east', (-0.3, -6.3), (-1, 0), 'look', F)
h.spot('pen', 'penw', (-2.55, -4.5), (-1, 0), 'look', F)
h.spot('tapes', 'east', (-1.58, -8.6), (0, -1), 'stand', F)
h.spot('cot', 'cot', (-2.85, 9.38), (0, -1), 'sleep_right', F, up=-0.15)
h.away(-6.0, -13.0, 0.0)
h.away(-12.0, -9.0, 0.0)
h.person(70, 'man', {8: 'desk_a', 10: 'chart', 11: 'desk_a', 12: 'tea_a', 13: 'board', 15: 'pen', 17: 'desk_a', 20: 'out'})
h.person(141, 'woman', {19: 'desk_b', 22: 'pen', 0: 'tapes', 1: 'coffee', 2: 'cot', 5: 'desk_b', 7: 'tea_b', 9: 'out'})

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = p.world((-4.75, -1.2, 0.3))[0]
p.goals = {name: p.world((x, y, F + 0.1))[0] for name, x, y in (
    ('inside the door', -2.9, 3.0), ('at the desk', 0.2, -4.7), ('at the tape machines', -1.4, -8.4), ('at the long window', 3.0, -4.5),
    ('at the pen recorder', -2.4, -4.6), ('at the blackboard', 2.8, 1.7), ('at the coffee', -0.2, 4.0), ('at the cot', -2.6, 8.2),
    ('in the tape store', 1.6, 7.6))}
EYES = [p.world((x, y, F + z))[0] for x, y, z in ((-2.9, 3.0, 1.7), (0.0, 0.0, 1.7), (-1.5, -3.0, 1.7), (0.0, -7.8, 1.7), (3.0, -4.5, 1.7),
                                                  (-2.0, -7.0, 1.7), (-2.6, 4.2, 1.7), (-2.0, 7.0, 1.7), (1.8, 7.0, 1.7), (2.5, 3.5, 1.7))]

# ------------------------------------------------------------------------------------------------------------- pictures
VIEWS = {  # name: (eye, target), local
    'front': ((-15.0, -9.0, 3.2), (-4.0, 0.0, 1.8)),
    'back': ((9.0, -5.0, 2.6), (4.0, -1.0, 1.8)),
    'door_out': ((-7.5, 0.0, 2.6), (-4.0, 3.2, 1.9)),
    'door_in': ((-3.3, 2.0, F + 1.65), (1.5, 1.2, F + 1.0)),
    'control': ((-2.6, -0.9, F + 2.2), (0.8, -7.5, F + 0.6)),
    'desk': ((-0.9, -7.9, F + 1.75), (2.6, -3.8, F + 0.8)),
    'tapes': ((0.0, -4.6, F + 1.7), (0.0, -9.8, F + 1.0)),
    'pen': ((-0.9, -2.0, F + 1.8), (-3.4, -5.0, F + 0.5)),
    'board': ((-0.9, 1.0, F + 1.65), (3.86, 2.2, F + 1.4)),
    'papers': ((2.2, 4.2, F + 1.55), (3.86, 4.2, F + 1.4)),
    'coffee': ((-1.2, 1.9, F + 1.75), (0.2, 5.0, F + 1.0)),
    'night': ((-2.5, 5.5, F + 1.85), (-2.2, 9.6, F + 0.5)),
    'store': ((0.6, 5.5, F + 1.85), (2.6, 9.0, F + 0.8)),
    'model': ((0.2, -0.2, F + 1.75), (2.35, -0.8, F + 1.0)),
    'door_night': ((-1.2, 3.3, F + 2.2), (-2.6, 5.2, F + 0.6)),
    'seats': ((-2.6, -4.6, F + 2.45), (0.9, -4.6, F + 0.4)),
    'sill': ((-5.2, 3.0, F + 1.7), (-3.9, 3.0, F)),
    'window_in': ((-0.6, -3.2, F + 1.65), (6.0, -4.3, F + 1.6)),
}


def full_textures():
    """The pictures of the kit shrink textures to 128 pixels. Ours must stay readable, as in the game."""
    small = txd.image

    def image(archive, texture, size=128):
        return small(archive, texture, 1024 if archive == p.archive else size)
    image.cache_clear = small.cache_clear
    txd.image = image


def pictures(names, size=(800, 500), swings=True):
    return [scene.picture(p.things(), p.world(VIEWS[n][0])[0], p.world(VIEWS[n][1])[0], size, 78, swings=p if swings and n.startswith('door') else None)
            for n in names]


def contact(images, columns=2):
    w, h_ = images[0].size
    out = Image.new('RGB', (w * columns, h_ * ((len(images) + columns - 1) // columns)))
    for i, im in enumerate(images):
        out.paste(im, (w * (i % columns), h_ * (i // columns)))
    return out


def plan(size=(900, 900), collision=False):
    return scene.picture(p.things(), p.world((0, 0, 30))[0], p.world((0.0, 0.01, 0))[0], size, 40, cut=B.position[2] + F + 2.3, collision=collision)


if __name__ == '__main__':
    folder = p.save()
    if 'pictures' not in sys.argv[1:]:
        problems = sets.clashes(p) + p.check(EYES) + h.check()
        print('\n'.join(problems) or 'every check passed')
        folder = p.save()
    print(folder)
    full_textures()
    contact(pictures(('front', 'control', 'desk', 'board'))).save(os.path.join(folder, 'progress.png'))
    for name, image in zip(VIEWS, pictures(list(VIEWS), (1600, 1000))):
        image.save(os.path.join(folder, 'tmp', name + '.png'))
    plan((1600, 1600)).save(os.path.join(folder, 'plan.png'))
