"""A family's fallout shelter of 1961 under the double garage of a mansion in Richman, kept in order until 1992.

The people door on the side of the garage opens. A steel stair in the back goes down to a small lobby, and a round steel door that
stands open leads into the shelter. The garage is the model bevmangar_law2, which is on the map 6 times, so this one gets a copy with
its own number. The floor is at the height of the land, so the land under the garage (tcelandbivf4v_03, 58 x 59 m, on the map once)
also gets a copy, with a hole for the stair. All positions are in the frame of the building."""
import math
import os
import random
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import ammu
import assets
from assets import chunks
import col
import cut
import dff
import json
import music
import people
import pictures
import scene
import sets
import stairs
import txd
from place import Place

p = Place('FalloutShelter', 'bevmangar_law2', (271.6, -1257.7), 19700)
building = p.building

X0, X1, Y0, Y1 = -7.08, 7.07, -4.55, 4.66       # inner faces of the garage
F, H = -2.44, 0.46                              # floor and ceiling of the garage, 6 cm above the land
FC, TC = F - 3.04, F - 0.6                      # floor and ceiling of the shelter
DOOR = (0.915, 1.805)                           # the opening of the side door along y
PAINTED_DOOR = (0.74, 1.98)
WINDOW_Y, SILL, TOP = (-3.07, -0.95), F + 0.67, F + 2.6
STAIR = (-0.2, 3.45, 4.4, 4.6)                  # top at x0, foot at x1
HOLE = (-0.2, 3.43, 4.15, 4.62)                  # the opening in the floor of the garage
LOBBY = (-0.4, 3.25, 6.8, 4.66)                 # at the foot of the stair
ROOM = (-1.8, -4.0, 6.8, 2.95)                  # the shelter
ROUND = (5.6, FC + 0.95, 1.1)                   # the round doorway: middle along x, height of the middle, radius


# ---------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(d, x, y, words, face, fill, width):
    assert d.textlength(words, font=face) <= width * 0.94, (words, 'runs over its paper')
    d.text((x, y), words, font=face, fill=fill, anchor='mm')


def grain(image, seed=1, amount=5):
    noise = np.random.default_rng(seed).normal(0, amount, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image.convert('RGB')) + noise, 0, 255).astype(np.uint8))


def tex(name, image):
    """A texture of ours, with sides that are powers of two. The face that shows it has the real shape."""
    side = lambda n: min(1024, 2 ** math.ceil(math.log2(n) - 0.2))
    p.texture(name, image.resize((side(image.width), side(image.height))))


def game_picture(archive, name, size=(256, 256)):
    return txd.decode(txd.find(archive, name)).convert('RGB').resize(size)


floor = game_picture('weemap', 'concretenewb256')
p.texture('fs_floor', floor)
dark = Image.eval(floor, lambda v: v * 9 // 20)
p.texture('fs_oil', Image.composite(dark, floor, ammu._patch(random.Random(4), [(128, 120, 230), (150, 170, 160), (100, 150, 110)], 40, 7)))
p.texture('fs_block', game_picture('a51', 'concretewall22_256'))
p.texture('fs_grain', game_picture('weemap', 'concretenewb256').filter(ImageFilter.SMOOTH))
p.texture('ammu_grating', game_picture('cj_ff_acc2', 'grate'))
p.texture('fs_garagedoor', like=(building.archive, 'garagedoor4_law'))

# The wallpaper of 1961: cream stripes with small sprigs.
paper = Image.new('RGB', (256, 256), (222, 211, 178))
d = ImageDraw.Draw(paper)
for x in range(0, 256, 64):
    d.rectangle((x + 6, 0, x + 24, 256), fill=(212, 200, 168))
    d.line((x + 3, 0, x + 3, 256), fill=(160, 132, 96), width=2)
for i in range(4):
    for j in range(4):
        x, y = 64 * i + 44, 64 * j + 16 + 32 * (i % 2)
        d.line((x, y - 2, x, y + 14), fill=(108, 128, 92), width=2)
        d.ellipse((x - 9, y + 3, x - 1, y + 8), fill=(108, 128, 92))
        for dx, dy in ((0, -7), (-5, -3), (5, -3), (-3, 2), (3, 2)):
            d.ellipse((x + dx - 3, y + dy - 6, x + dx + 3, y + dy), fill=(172, 82, 74))
p.texture('fs_paper', grain(paper), plain=True)

lino = Image.new('RGB', (256, 256), (150, 92, 72))
d = ImageDraw.Draw(lino)
for i in range(4):
    for j in range(4):
        if (i + j) % 2:
            d.rectangle((64 * i, 64 * j, 64 * i + 63, 64 * j + 63), fill=(196, 182, 148))
p.texture('fs_lino', grain(lino, 2, 9), plain=True)

# The wool of the blankets: a light weave with two stripes near one end.
wool = Image.new('RGB', (128, 128), (206, 200, 188))
d = ImageDraw.Draw(wool)
for top, bottom in ((24, 39), (50, 57)):
    d.rectangle((0, top, 127, bottom), fill=(132, 62, 52))
p.texture('fs_wool', grain(wool, 3, 16), plain=True)
curtain = np.zeros((128, 128, 3))
for x in range(128):
    curtain[:, x] = np.array((158, 66, 52)) * (0.78 + 0.3 * math.sin(x / 128 * 2 * math.pi * 6))
p.texture('fs_curtain', grain(Image.fromarray(np.clip(curtain, 0, 255).astype(np.uint8)), 4, 6), plain=True)

# The painted window: the view from the hill, as somebody painted it on the wall.
# The far models of the map: they leave no holes in the city, which would show as white and black patches.
view = pictures.photo((330, -1230, 115), (700, -1500, 30), size=(512, 384), lod=True)
view = ImageEnhance.Color(view.filter(ImageFilter.MedianFilter(5))).enhance(1.3)
view = ImageEnhance.Brightness(view).enhance(1.1)
d = ImageDraw.Draw(view)
for box in ((0, 0, 511, 13), (0, 370, 511, 383), (0, 0, 13, 383), (498, 0, 511, 383), (249, 0, 262, 383), (0, 180, 511, 192)):
    d.rectangle(box, fill=(232, 226, 205))
tex('fs_window', view)

card = game_picture('weemap', 'concretenewb256')
card = Image.merge('RGB', [card.convert('L').point(lambda v, k=k: min(255, int(v * k))) for k in (1.32, 1.04, 0.72)])
d = ImageDraw.Draw(card)
d.rectangle((0, 112, 255, 140), fill=(150, 112, 70))
p.texture('fs_carton', card, plain=True)
labels = Image.new('RGB', (256, 512), (232, 228, 212))
d = ImageDraw.Draw(labels)
for i, words in enumerate(('XMAS LIGHTS', 'JUNE - sewing', 'PHOTOS 1955-70', "RICHARD school", 'DOROTHY dolls', 'kitchen', 'camping', 'TAX')):
    centred(d, 128, 64 * i + 32, words, font(28, 'Inkfree'), (26, 26, 40), 256)
p.texture('fs_labels', labels)

# Strips of tape on the edges of the shelves, written by hand. Each row of the picture is one strip: one for each tin and jar, with
# the day on which that shelf was filled, and then two notes that fit any shelf.
FILLED = ('April 1961', 'Oct. 1968', 'May 1975', 'June 1981', 'Sept. 1986', 'Jan. 1990')
STOCK = [words for kind in ('soup', 'preserves') for words, _, _ in sets.OWN_GOODS[kind][4]]
NOTES = ('all counted  3/92', 'EAT FIRST  -  1993')
STRIPS = ['%s  -  %s' % ('milk powder' if words == 'MILK' else words, FILLED[i % len(FILLED)]) for i, words in enumerate(STOCK)]
STRIPS += NOTES
ROWS = 16
tape = Image.new('RGB', (512, 64 * ROWS), (228, 218, 180))
d = ImageDraw.Draw(tape)
for i, words in enumerate(STRIPS):
    centred(d, 256, 64 * i + 32, words, font(40, 'Inkfree'), (30, 30, 50), 512)
    d.line((0, 64 * i, 511, 64 * i), fill=(190, 178, 140), width=3)
p.texture('fs_dates', tape)

# The list of who may come in: typed in 1961, changed by hand since.
note = Image.new('RGB', (512, 768), (232, 226, 205))
d = ImageDraw.Draw(note)
centred(d, 256, 52, 'WHO MAY COME IN', font(44, 'courbd'), (30, 30, 34), 512)
d.line((60, 84, 452, 84), fill=(30, 30, 34), width=3)
PEOPLE = (('1. Frank', None), ('2. June', None), ('3. Dorothy', None), ('4. Richard', None), ('5. Grandma Ruth', 'x'),
          ('6. Uncle Walt', 'x'), ('7. The Hollisters', 'x'), ('8. Biscuit (dog)', 'x'))
for i, (name, crossed) in enumerate(PEOPLE):
    y = 128 + 54 * i + (34 if i > 5 else 0)     # room for the remark under Uncle Walt
    d.text((70, y), name, font=font(38, 'cour'), fill=(35, 35, 40), anchor='lm')
    if crossed:
        d.line((64, y + 2, 86 + d.textlength(name, font=font(38, 'cour')), y - 3), fill=(60, 40, 40), width=4)
d.text((130, 128 + 54 * 5 + 34), '(you know why)', font=font(32, 'Inkfree'), fill=(60, 60, 74), anchor='lm')
centred(d, 256, 640, '+ Mrs. Ortega, next door.', font(40, 'Inkfree'), (80, 80, 92), 512)
centred(d, 256, 694, 'She has nobody.', font(40, 'Inkfree'), (80, 80, 92), 512)
tex('fs_list', grain(note, 5, 4))

# The calendar: every day is crossed off up to yesterday.
page = Image.new('RGB', (512, 640), (236, 232, 220))
d = ImageDraw.Draw(page)
d.rectangle((0, 0, 511, 130), fill=(150, 46, 38))
centred(d, 256, 68, 'SEPTEMBER 1992', font(50), (244, 236, 218), 512)
for i, day in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    d.text((48 + 69 * i, 168), day, font=font(30), fill=(60, 56, 52), anchor='mm')
rnd = random.Random(8)
for n in range(1, 31):
    column, row = (n + 1) % 7, (n + 1) // 7
    x, y = 48 + 69 * column, 232 + 82 * row
    d.text((x, y), str(n), font=font(30, 'arial'), fill=(40, 38, 36), anchor='mm')
    if n < 17:
        j = lambda: rnd.randint(-5, 5)
        d.line((x - 26 + j(), y - 28 + j(), x + 26 + j(), y + 28 + j()), fill=(40, 52, 130), width=5)
        d.line((x + 26 + j(), y - 28 + j(), x - 26 + j(), y + 28 + j()), fill=(40, 52, 130), width=5)
tex('fs_calendar', page)


def sign(name, lines, size, ground=(226, 214, 170), ink=(40, 30, 24)):
    image = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(image)
    d.rectangle((6, 6, size[0] - 7, size[1] - 7), outline=ink, width=6)
    step = size[1] / (len(lines) + 0.5)
    for i, (words, high) in enumerate(lines):
        centred(d, size[0] / 2, step * (i + 0.75), words, font(high), ink, size[0] - 20)
    tex(name, grain(image, 6, 4))


sign('fs_pumpsign', (('AIR PUMP', 60), ('TURN 10 MINUTES', 42), ('OF EVERY HOUR', 42), ('40 turns a minute', 36)), (512, 384))
sign('fs_water', (('DRINKING', 44), ('WATER', 44), ('new: 4/92', 34)), (256, 256), (236, 232, 222))
sign('fs_dig', (('IF THE DOOR', 44), ('IS BLOCKED', 44)), (384, 160))
sign('fs_after', (('FOR AFTER', 36),), (256, 64), (232, 226, 205))

# The lid of the game, with the map of the state as it is, still in its foil.
lid = Image.new('RGB', (512, 384), (30, 58, 96))
lid.paste(pictures.state_map(size=(300, 300)), (106, 66))
d = ImageDraw.Draw(lid)
centred(d, 256, 34, 'TOUR OF SAN ANDREAS', font(38), (244, 214, 90), 512)
d.ellipse((400, 270, 496, 366), fill=(232, 90, 40))
centred(d, 448, 318, '$2.98', font(30), (255, 250, 235), 96)
d.line((20, 120, 130, 30), fill=(150, 176, 206), width=9)
d.line((44, 130, 150, 44), fill=(130, 156, 188), width=4)
tex('fs_game', lid)

dial = Image.new('RGB', (256, 128), (216, 196, 140))
d = ImageDraw.Draw(dial)
for i, words in enumerate(('55', '70', '90', '120', '160')):
    d.text((32 + 48 * i, 42), words, font=font(22), fill=(50, 36, 24), anchor='mm')
for x in range(16, 244, 8):
    d.line((x, 66, x, 80 if x % 40 == 16 else 74), fill=(50, 36, 24), width=2)
d.line((150, 20, 150, 108), fill=(180, 40, 30), width=4)
p.texture('fs_dial', dial)


# The height of the children, in pencil on a strip of board.
chart = grain(Image.new('RGB', (128, 512), (222, 196, 120)), 6, 6)
d = ImageDraw.Draw(chart)
for i in range(0, 512, 16):
    d.line((0, i, 34 if i % 64 == 0 else 18, i), fill=(60, 44, 30), width=3)
for y, words in ((60, "RICH '68"), (130, "RICH '65"), (185, "DOT '68"), (260, "DOT '65"), (340, "RICH '62"), (430, "DOT '62")):
    d.line((14, y, 124, y), fill=(52, 48, 60), width=3)
    centred(d, 75, y - 17, words, font(22, 'Inkfree'), (30, 28, 44), 116)
p.texture('fs_heights', chart)

# A pegboard with the outline of every tool painted on it, so that each goes back to its place.
board = grain(Image.new('RGB', (512, 256), (206, 168, 112)), 7, 5)
d = ImageDraw.Draw(board)
for x in range(12, 512, 24):
    for y in range(12, 256, 24):
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(112, 84, 52))
OUTLINE = dict(fill=(52, 108, 150), outline=(236, 232, 214), width=4)
d.polygon([(34, 40), (108, 40), (108, 68), (82, 68), (82, 208), (60, 208), (60, 68), (34, 68)], **OUTLINE)                  # hammer
d.polygon([(140, 60), (152, 36), (166, 36), (166, 62), (178, 62), (178, 36), (192, 36), (204, 60), (186, 92), (186, 190), (200, 214),
           (184, 228), (160, 228), (144, 214), (158, 190), (158, 92)], **OUTLINE)                                           # spanner
d.polygon([(232, 44), (256, 44), (256, 120), (250, 130), (250, 214), (238, 214), (238, 130), (232, 120)], **OUTLINE)        # screwdriver
d.polygon([(284, 52), (480, 78), (480, 126), (466, 116), (452, 130), (438, 112), (424, 126), (410, 108), (396, 122), (382, 104),
           (368, 118), (354, 100), (340, 112), (340, 140), (284, 140)], **OUTLINE)                                          # saw
d.ellipse((306, 160, 386, 240), **OUTLINE)                                                                                  # tape
d.polygon([(420, 156), (440, 156), (456, 196), (470, 156), (490, 156), (466, 208), (484, 240), (462, 240), (455, 220), (446, 240),
           (426, 240), (444, 208)], **OUTLINE)                                                                              # pliers
p.texture('fs_pegboard', board)

pennant = Image.new('RGB', (256, 128), (128, 34, 40))
d = ImageDraw.Draw(pennant)
d.rectangle((0, 0, 22, 127), fill=(232, 204, 120))
centred(d, 100, 46, 'HILLTOP', font(30), (240, 228, 190), 150)
centred(d, 90, 84, 'HIGH', font(30), (240, 228, 190), 120)
p.texture('fs_pennant', pennant)

# The station wagon: the paints of a car become the colours of this family, and its textures come from the game.
CAR_TEXTURES = txd.textures(open(assets.GAME + 'models/generic/vehicle.txd', 'rb').read())
CAR_TEXTURES.update(txd.load('regina'))


# ---------------------------------------------------------------------------------------------- tools for our own models
def mesh(label, at=(0, 0, 0), facing=-90):
    """A mesh in the frame of the building, or of a part of it that is turned."""
    return sets.Set(p, label, at, facing, 1)


def put(s, name=None, flat=False):
    """Make the model of a mesh. flat: it is below the ground, so night looks like day."""
    part = s.mesh.part()
    if flat:
        part.night = part.day.copy()
    rows = sets.turn(s.yaw) @ p.building.rows
    return p.make([part], s.at, s.mesh.collision, rows=rows, name=name)


def rectangles(a0, a1, z0, z1, holes):
    edges = sorted({a0, a1, *(v for h in holes for v in h[:2] if a0 < v < a1)})
    for a, b in zip(edges, edges[1:]):
        heights = sorted({z0, z1, *(v for h in holes if h[0] < b - 1e-6 and h[1] > a + 1e-6 for v in h[2:] if z0 < v < z1)})
        for c, d in zip(heights, heights[1:]):
            if not any(h[0] <= a + 1e-6 and h[1] >= b - 1e-6 and h[2] <= c + 1e-6 and h[3] >= d - 1e-6 for h in holes):
                yield a, b, c, d


def cells(a0, a1, size):
    n = max(1, round((a1 - a0) / size))
    return [(a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n) for k in range(n)]


def wall(m, axis, at, a0, a1, z0, z1, side, texture, colour=(255, 255, 255), tile=2.0, holes=(), back=0.1, size=1.6):
    """A wall seen from its side `side`, in squares so that the light can change, with collision behind it."""
    normal = [0, 0, 0]
    normal[axis] = side
    point = lambda a, z: (at, a, z) if axis == 0 else (a, at, z)
    for a, b, c, d in rectangles(a0, a1, z0, z1, holes):
        for e, f in cells(a, b, size):
            for g, h in cells(c, d, size):
                m.face([point(e, g), point(f, g), point(f, h), point(e, h)], normal, texture, colour, tile)
        if back:
            near, far = sorted((at, at - side * back))
            low, high = [near, a, c], [far, b, d]
            if axis == 1:
                low, high = [a, near, c], [b, far, d]
            m.solid(low, high)


def plane(m, z, x0, y0, x1, y1, up, texture, colour=(255, 255, 255), tile=2.0, holes=(), size=1.6):
    for a, b, c, d in rectangles(x0, x1, y0, y1, holes):
        for e, f in cells(a, b, size):
            for g, h in cells(c, d, size):
                m.face([(e, g, z), (f, g, z), (f, h, z), (e, h, z)], (0, 0, up), texture, colour, tile)


def paper_on(m, texture, axis, at, side, middle, z, width, height, out=0.015, uv=None):
    """A picture on a wall at `at` of `axis`, towards `side`."""
    right = -side if axis == 1 else side
    q = []
    for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        along = middle + right * u * width / 2
        q.append((at + side * out, along, z + v * height / 2) if axis == 0 else (along, at + side * out, z + v * height / 2))
    normal = [0, 0, 0]
    normal[axis] = side
    m.face(q, normal, texture, fit=uv is None, uv=uv, light=1.0)


def soft(m, x, y, z, r, texture, tint, tile=None):
    """A thing of cloth with soft edges. x, y, z: from and to. r: how round. The picture lies once over it, or repeats every `tile` metres."""
    def section(at, inset):
        y0, y1, top = y[0] + inset, y[1] - inset, z[1] - inset
        return np.array([(at, y0, z[0]), (at, y0, top - r), (at, y0 + r, top), (at, y1 - r, top), (at, y1, top - r), (at, y1, z[0])])

    sections = [section(x[0], r * 0.7), section(x[0] + r, 0), section(x[1] - r, 0), section(x[1], r * 0.7)]
    middle = np.array((sum(x) / 2, sum(y) / 2, z[0]))

    def face(q):
        q = np.asarray(q)
        n = np.cross(q[1] - q[0], q[2] - q[0])
        if n @ (q.mean(0) - middle) < 0:
            n = -n
        flat = np.stack([(q[:, 0] - x[0]) / (x[1] - x[0]), (q[:, 1] - y[0]) / (y[1] - y[0])], 1)
        m.face(q, n, texture, tint, uv=flat if tile is None else flat * (np.ptp((x, y), axis=1) / tile))

    for a, b in zip(sections, sections[1:]):
        for k in range(5):
            face([a[k], b[k], b[k + 1], a[k + 1]])
    face(sections[0])
    face(sections[-1])


# ---------------------------------------------------------------------------------------------- the garage
shell = mesh('garage')
m = shell.mesh
WALL = dict(texture='fs_block', colour=(206, 202, 190))
windows = [(WINDOW_Y[0], WINDOW_Y[1], SILL, TOP)]
wall(m, 0, X1, Y0, Y1, F, H, -1, holes=windows + [(DOOR[0], DOOR[1], F, F + 2.07)], **WALL)
wall(m, 0, X0, Y0, Y1, F, H, 1, holes=windows, **WALL)
wall(m, 1, Y0, X0, X1, F, H, 1, **WALL)
wall(m, 1, Y1, X0, X1, F, H, -1, **WALL)
hole = [(HOLE[0], HOLE[2], HOLE[1], HOLE[3])]
oil = ((-3.9, -2.4), (2.75, 0.35))
patches = [(x - 0.8, x + 0.8, y - 0.8, y + 0.8) for x, y in oil]
plane(m, F, X0, Y0, X1, Y1, 1, 'fs_floor', (206, 200, 190), 2.4, hole + patches)
for x0, x1, y0, y1 in patches:
    m.face([(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)], (0, 0, 1), 'fs_oil', (206, 200, 190), fit=True)
plane(m, H, X0, Y0, X1, Y1, -1, 'fs_grain', (196, 190, 176), 3.0)
for a, b, c, d in rectangles(X0, X1, Y0, Y1, hole):
    m.solid((a, c, F - 0.12), (b, d, F))
m.solid((X0, Y0, H), (X1, Y1, H + 0.1))
for y in (-1.6, 1.4):
    m.box((X0, y - 0.08, H - 0.14), (X1, y + 0.08, H), sets.WOOD, (120, 92, 64), 1.0, skip='xXZ')

# The two car doors, seen from inside, with their tracks. They do not open.
for a, b in ((-5.42, -0.34), (0.29, 5.38)):
    wall(m, 1, Y0 + 0.02, a, b, F + 0.01, F + 2.6, 1, 'fs_garagedoor', (225, 222, 212), 2.6, back=0, size=9)
    for x in (a - 0.05, b + 0.05):
        m.box((x - 0.025, Y0, F), (x + 0.025, Y0 + 0.07, F + 2.64), sets.STEEL, (110, 112, 116))
        m.box((x - 0.025, Y0, F + 2.6), (x + 0.025, Y0 + 2.5, F + 2.65), sets.STEEL, (110, 112, 116))
    m.rod((a, Y0 + 0.14, F + 2.74), (b, Y0 + 0.14, F + 2.74), 0.035, sets.STEEL, (90, 92, 96), sides=6)

# The side door: a wooden casing over the painted door, which is wider than a real one.
CASE = (78, 54, 40)
for y0, y1 in ((PAINTED_DOOR[0] - 0.02, DOOR[0]), (DOOR[1], PAINTED_DOOR[1] + 0.02)):
    m.box((X1 - 0.015, y0, -2.55), (7.305, y1, F + 2.14), sets.WOOD, CASE, solid=True)
m.box((X1 - 0.015, DOOR[0], F + 2.07), (7.305, DOOR[1], F + 2.14), sets.WOOD, CASE, solid=True)
m.box((X1, DOOR[0], -2.56), (7.3, DOOR[1], F), sets.STEEL, (100, 102, 106), solid=True)  # the threshold

# The windows: the lining through the wall, two casements with six panes each.
CREAM = dict(texture=sets.WHITE, colour=(176, 172, 150))
glass = mesh('glass')
sets.glass(p, 'a51_glass')
for side, inner, outer, pane in ((1, X1, 7.28, 7.2), (-1, X0, -7.31, -7.22)):
    a, b = sorted((inner - side * 0.02, outer - side * 0.015))
    y0, y1 = WINDOW_Y
    for low, high in (((a, y0 - 0.02, SILL - 0.03), (b, y0 + 0.05, TOP + 0.02)), ((a, y1 - 0.05, SILL - 0.03), (b, y1 + 0.02, TOP + 0.02)),
                      ((a, y0 + 0.05, SILL - 0.03), (b, y1 - 0.05, SILL + 0.04)), ((a, y0 + 0.05, TOP - 0.05), (b, y1 - 0.05, TOP + 0.02))):
        m.box(low, high, **CREAM)
    middle = (y0 + y1) / 2
    for y, wide in ((middle, 0.05), (middle - 0.5, 0.012), (middle + 0.5, 0.012)):
        m.box((pane - 0.03, y - wide, SILL), (pane + 0.03, y + wide, TOP), **CREAM)
    for k in (1, 2):
        z = SILL + (TOP - SILL) * k / 3
        m.box((pane - 0.025, y0, z - 0.012), (pane + 0.025, y1, z + 0.012), **CREAM)
    glass.mesh.face([(pane, y0, SILL), (pane, y1, SILL), (pane, y1, TOP), (pane, y0, TOP)], (side, 0, 0), 'a51_glass', fit=True)
    m.solid((pane - 0.02, y0, SILL), (pane + 0.02, y1, TOP), 45)
    p.opening((min(inner, outer) - 0.0, y0, SILL), (max(inner, outer), y1, TOP), 0)
p.opening((X1, DOOR[0], F), (7.3, DOOR[1], F + 2.07), 0)

# The rail around the stair, and the hatch that closed it, standing open against the back wall.
hx0, hy0, hx1, hy1 = HOLE
for a, b in (((hx0, hy0 - 0.04), (hx1 + 0.04, hy0 - 0.04)), ((hx1 + 0.04, hy0 - 0.04), (hx1 + 0.04, hy1))):
    for t in np.linspace(0, 1, 5 if a[1] == b[1] else 2):
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        m.rod((x, y, F), (x, y, F + 1.0), 0.022, sets.STEEL, (70, 72, 76), sides=5, caps=False)
    for z in (0.55, 1.0):
        m.rod((*a, F + z), (*b, F + z), 0.026, sets.STEEL, (186, 160, 50), sides=6)
    m.solid((min(a[0], b[0]) - 0.02, min(a[1], b[1]) - 0.02, F), (max(a[0], b[0]) + 0.02, max(a[1], b[1]) + 0.02, F + 1.0))
m.box((0.5, Y1 - 0.09, F + 0.03), (2.3, Y1 - 0.03, F + 1.23), sets.STEEL, (118, 122, 108))     # the hatch
for z in (0.2, 1.0):
    m.box((0.56, Y1 - 0.11, F + z), (2.24, Y1 - 0.09, F + z + 0.07), sets.STEEL, (90, 94, 82))
for x, y0 in ((1.2, Y1 - 0.15), (1.56, Y1 - 0.15)):
    m.box((x, y0, F + 0.62), (x + 0.04, Y1 - 0.09, F + 0.66), sets.STEEL, (186, 160, 50))
m.box((1.2, Y1 - 0.17, F + 0.62), (1.6, Y1 - 0.14, F + 0.66), sets.STEEL, (186, 160, 50))
# The table tennis table of the children, in the bay without a car.
NX, NY = -3.7, -1.1
for x in (NX - 1.2, NX + 1.14):
    for y in (NY - 0.62, NY + 0.56):
        m.box((x, y, F), (x + 0.06, y + 0.06, F + 0.73), sets.STEEL, (70, 72, 76))
m.box((NX - 1.37, NY - 0.76, F + 0.73), (NX + 1.37, NY + 0.76, F + 0.76), sets.WHITE, (42, 96, 72))
m.solid((NX - 1.37, NY - 0.84, F), (NX + 1.37, NY + 0.84, F + 0.92))
for u0, u1, v0, v1 in ((-1.37, 1.37, -0.76, -0.74), (-1.37, 1.37, 0.74, 0.76), (-1.37, -1.35, -0.74, 0.74), (1.35, 1.37, -0.74, 0.74),
                       (-1.35, 1.35, -0.008, 0.008)):
    m.face([(NX + u0, NY + v0, F + 0.762), (NX + u1, NY + v0, F + 0.762), (NX + u1, NY + v1, F + 0.762), (NX + u0, NY + v1, F + 0.762)],
           (0, 0, 1), sets.WHITE, (226, 226, 214))
for y in (NY - 0.84, NY + 0.82):
    m.box((NX - 0.02, y, F + 0.73), (NX + 0.02, y + 0.02, F + 0.92), sets.STEEL, (60, 62, 66))
m.box((NX - 0.006, NY - 0.82, F + 0.775), (NX + 0.006, NY + 0.82, F + 0.91), 'ammu_grating', (200, 200, 196), 0.12)
for x, y in ((-0.85, 0.3), (0.75, -0.35)):
    m.rod((NX + x, NY + y, F + 0.762), (NX + x, NY + y, F + 0.782), 0.085, sets.WHITE, (170, 48, 40), sides=10)
    m.box((NX + x - 0.02, NY + y - 0.19, F + 0.762), (NX + x + 0.02, NY + y - 0.08, F + 0.78), sets.WOOD, (170, 126, 84))

# Moving boxes, with what is inside written on each, against the car door.
def carton(x, y, z, w, d_, h, row):
    m.box((x - w / 2, y - d_ / 2, z), (x + w / 2, y + d_ / 2, z + h), 'fs_carton', (255, 255, 255), 0.8)
    v0, v1 = row / 8 + 0.004, (row + 1) / 8 - 0.004
    q = [(x - w * 0.36, y + d_ / 2 + 0.004, z + h * 0.35), (x + w * 0.36, y + d_ / 2 + 0.004, z + h * 0.35),
         (x + w * 0.36, y + d_ / 2 + 0.004, z + h * 0.7), (x - w * 0.36, y + d_ / 2 + 0.004, z + h * 0.7)]
    m.face(q, (0, 1, 0), 'fs_labels', uv=[(1, v1), (0, v1), (0, v0), (1, v0)][::1], light=1.0)


for x, y, z, w, d_, h, row in [(x - 3.1, y, *rest) for x, y, *rest in ((2.0, -3.9, 0, 0.75, 0.6, 0.5, 0), (2.02, -3.92, 0.5, 0.6, 0.5, 0.36, 1), (2.85, -3.95, 0, 0.7, 0.55, 0.42, 2),
                              (3.7, -3.9, 0, 0.62, 0.6, 0.55, 3), (3.68, -3.9, 0.55, 0.62, 0.55, 0.4, 4), (3.72, -3.88, 0.95, 0.45, 0.4, 0.28, 5),
                              (4.55, -3.95, 0, 0.8, 0.55, 0.38, 6))]:
    carton(x, y, F + z, w, d_, h, row)
    m.solid((x - w / 2, y - d_ / 2, F + z), (x + w / 2, y + d_ / 2, F + z + h))

# Tube lamps under the ceiling.
for x in (-4.0, 0.2, 4.4):
    for y in (-2.9, -0.1, 2.5):
        m.box((x - 0.62, y - 0.11, H - 0.07), (x + 0.62, y + 0.11, H), sets.STEEL, (170, 172, 168), skip='Z')
        for side in (-0.05, 0.05):
            m.face([(x - 0.58, y + side - 0.032, H - 0.072), (x + 0.58, y + side - 0.032, H - 0.072), (x + 0.58, y + side + 0.032, H - 0.072),
                    (x - 0.58, y + side + 0.032, H - 0.072)], (0, 0, -1), sets.WHITE, (255, 250, 232), light=1.38)
for i in range(len(m.v)):
    if m.normal[i][2] < -0.7 and m.light[i][0] < 1.1:
        m.light[i] = m.light[i] * 1.45


def ring(centre, radius, thick, colour, sides=14):
    """A wheel that stands upright and goes along y."""
    x, y, z = centre
    q = [(x, y + radius * math.cos(a), z + radius * math.sin(a)) for a in np.linspace(0, 2 * math.pi, sides + 1)]
    for a, b in zip(q, q[1:]):
        m.rod(a, b, thick, sets.STEEL, colour, sides=4, caps=False)


# The bicycles of the children, against the wall beside the window, and the mower.
for x, y, paint in ((6.55, -0.95, (170, 46, 40)), (6.85, -0.7, (48, 92, 140))):
    back, front, seat, head = (x, y - 0.45, F + 0.3), (x, y + 0.5, F + 0.3), (x, y - 0.2, F + 0.66), (x, y + 0.33, F + 0.68)
    pedal = (x, y - 0.05, F + 0.3)
    for c in (back, front):
        ring(c, 0.28, 0.022, (36, 36, 40))
        for a in np.arange(4) * math.pi / 4:
            d_ = np.array((0, math.cos(a), math.sin(a))) * 0.26
            m.rod(np.array(c) - d_, np.array(c) + d_, 0.004, sets.STEEL, (170, 172, 176), sides=3, caps=False)
    for a, b in ((back, pedal), (back, seat), (pedal, seat), (pedal, head), (seat, head), (head, front)):
        m.rod(a, b, 0.018, sets.STEEL, paint, sides=5, caps=False)
    m.box((x - 0.035, y - 0.32, F + 0.7), (x + 0.035, y - 0.1, F + 0.74), sets.STEEL, (50, 40, 34))
    m.rod(head, (x, y + 0.3, F + 0.82), 0.016, sets.STEEL, paint, sides=5, caps=False)
    m.rod((x - 0.2, y + 0.3, F + 0.82), (x + 0.2, y + 0.3, F + 0.82), 0.016, sets.STEEL, (170, 172, 176), sides=5)
    m.solid((x - 0.12, y - 0.73, F), (x + 0.12, y + 0.78, F + 0.85))
MX, MY = 5.0, -2.9
for x in (MX - 0.26, MX + 0.26):
    ring((x, MY, F + 0.17), 0.15, 0.022, (40, 40, 44))
m.rod((MX - 0.23, MY, F + 0.17), (MX + 0.23, MY, F + 0.17), 0.1, sets.STEEL, (60, 110, 62), sides=8)
for x in (MX - 0.22, MX + 0.22):
    m.rod((x, MY, F + 0.2), (x, MY + 0.75, F + 0.92), 0.016, sets.STEEL, (170, 172, 176), sides=5, caps=False)
m.rod((MX - 0.3, MY + 0.75, F + 0.92), (MX + 0.3, MY + 0.75, F + 0.92), 0.02, sets.WOOD, (150, 108, 70), sides=6)
m.solid((MX - 0.3, MY - 0.17, F), (MX + 0.3, MY + 0.77, F + 0.95))
# The station wagon of the family, a car of the game with its body panels and wheels, without the inside.
CAR = (2.85, -1.42, F + 0.73)
PAINTS = {(60, 255, 0): (92, 140, 132), (255, 0, 175): (222, 214, 190), (255, 175, 0): (190, 60, 50), (185, 255, 0): (190, 60, 50),
          (0, 255, 200): (236, 230, 204), (255, 60, 0): (236, 230, 204)}


def station_wagon(m):
    b = assets.files().get('regina.dff')
    clump = next((s, e) for k, s, e, _ in chunks(b, 0, len(b)) if k == 0x10)
    frames, names, geometry, atomics = [], [], [], []
    for kind, s, e, _ in chunks(b, *clump):
        if kind == 0xE:
            inside = list(chunks(b, s, e))
            count = struct.unpack_from('<I', b, inside[0][1])[0]
            frames = [struct.unpack_from('<12fiI', b, inside[0][1] + 4 + 56 * i) for i in range(count)]
            names = [next((b[s3:e3].decode('latin1') for k3, s3, e3, _ in chunks(b, s2, e2) if k3 == 0x253F2FE), '') for _, s2, e2, _ in inside[1:]]
        elif kind == 0x1A:
            geometry = [dff._geometry(b, s2, e2) for k2, s2, e2, _ in chunks(b, s, e) if k2 == 0xF]
        elif kind == 0x14:
            atomics.append(struct.unpack_from('<2I', b, list(chunks(b, s, e))[0][1]))

    def add(part, i, mirror=False):
        v = part.v * (-1, -1, 1) if mirror else part.v
        while i > 0:
            f = frames[i]
            v = v @ np.array(f[:9]).reshape(3, 3) + f[9:12]
            i = f[12]
        v = v + CAR
        for k, triangle in enumerate(part.t):
            material = part.materials[part.mat[k]]
            texture, colour = (material['texture'] or '').lower(), tuple(material['colour'])
            if 'interior' in texture or 'dash' in texture or 'steering' in texture:
                continue
            q = v[triangle]
            n = np.cross(q[1] - q[0], q[2] - q[0])
            if np.linalg.norm(n) < 1e-8:
                continue
            if len(colour) > 3 and colour[3] < 255:         # a window
                m.face(q, n, sets.WHITE, (66, 80, 92))
            elif texture not in CAR_TEXTURES or np.ptp(part.uv[triangle], axis=0).max() < 0.005:     # a seal, one dot of the picture
                m.face(q, n, sets.WHITE, (30, 30, 34))
            else:
                name = 'fs_car_' + texture[:16]
                txd.own.setdefault(p.archive, {})[name] = txd.ready(name, CAR_TEXTURES[texture])
                m.face(q, n, name, PAINTS.get(colour[:3], colour[:3]), uv=part.uv[triangle])

    for frame, index in atomics:
        what, part = names[frame], geometry[index]
        if what.endswith(('_dam', '_vlo')) or what.startswith(('ug_', 'extra', 'plate', 'exhaust')):
            continue
        if what == 'wheel':
            for i, other in enumerate(names):
                if other.startswith('wheel_') and other.endswith('_dummy'):
                    add(part, i, '_l' in other)
        else:
            add(part, frame)


station_wagon(m)
m.solid((CAR[0] - 1.1, CAR[1] - 2.95, F), (CAR[0] + 1.1, CAR[1] + 2.8, F + 1.05))
m.solid((CAR[0] - 1.0, CAR[1] - 2.8, F + 1.05), (CAR[0] + 1.0, CAR[1] + 0.7, F + 1.7))

# The old sofa under a dust sheet.
SHEET = dict(texture=sets.WHITE, tint=(206, 200, 184))
soft(m, (-1.75, 0.45), (-1.3, -0.35), (F, F + 0.52), 0.14, **SHEET)
soft(m, (-1.75, 0.45), (-1.38, -1.0), (F + 0.4, F + 1.0), 0.16, **SHEET)
for x0, x1 in ((-1.85, -1.55), (0.25, 0.55)):
    soft(m, (x0, x1), (-1.3, -0.3), (F, F + 0.72), 0.12, **SHEET)
m.solid((-1.85, -1.38, F), (0.55, -0.3, F + 0.95))

# The rocking horse.
hx, hy = -0.8, -2.45
for y in (hy - 0.17, hy + 0.17):
    q = [(hx + 0.62 * math.sin(a), y, F + 0.04 + 0.5 * (1 - math.cos(a))) for a in np.linspace(-0.85, 0.85, 8)]
    for a, b in zip(q, q[1:]):
        m.rod(a, b, 0.028, sets.WOOD, (178, 50, 42), sides=4)
    for x in (-0.24, 0.24):
        m.rod((hx + x * 1.35, y, F + 0.08), (hx + x, y * 0.4 + hy * 0.6, F + 0.55), 0.03, sets.WOOD, (222, 210, 180), sides=5, caps=False)
m.box((hx - 0.34, hy - 0.11, F + 0.5), (hx + 0.3, hy + 0.11, F + 0.74), sets.WOOD, (222, 210, 180))
m.rod((hx + 0.24, hy, F + 0.68), (hx + 0.42, hy, F + 0.98), 0.075, sets.WOOD, (222, 210, 180), sides=6)
m.rod((hx + 0.38, hy, F + 0.98), (hx + 0.66, hy, F + 0.9), 0.07, sets.WOOD, (222, 210, 180), sides=6)
m.rod((hx + 0.24, hy, F + 0.76), (hx + 0.4, hy, F + 1.04), 0.04, sets.WOOD, (96, 60, 40), sides=4)
m.box((hx - 0.16, hy - 0.125, F + 0.74), (hx + 0.08, hy + 0.125, F + 0.78), sets.WOOD, (150, 40, 36))
m.rod((hx - 0.34, hy, F + 0.68), (hx - 0.56, hy, F + 0.42), 0.04, sets.WOOD, (96, 60, 40), sides=4)
m.solid((hx - 0.62, hy - 0.2, F), (hx + 0.7, hy + 0.2, F + 1.0))


def toy_cart(x, y):
    """The red hand cart of the children, with a ball in it."""
    for dx in (-0.34, 0.34):
        for dy in (-0.27, 0.23):
            m.rod((x + dx, y + dy, F + 0.12), (x + dx, y + dy + 0.04, F + 0.12), 0.12, sets.WHITE, (34, 34, 38), sides=10)
    m.box((x - 0.46, y - 0.23, F + 0.16), (x + 0.46, y + 0.23, F + 0.2), sets.STEEL, (176, 44, 38))
    for low, high in (((-0.46, -0.23), (0.46, -0.2)), ((-0.46, 0.2), (0.46, 0.23)), ((-0.46, -0.2), (-0.43, 0.2)), ((0.43, -0.2), (0.46, 0.2))):
        m.box((x + low[0], y + low[1], F + 0.2), (x + high[0], y + high[1], F + 0.36), sets.STEEL, (176, 44, 38))
    soft(m, (x - 0.1, x + 0.18), (y - 0.13, y + 0.15), (F + 0.2, F + 0.45), 0.1, sets.WHITE, (232, 180, 40))
    m.rod((x + 0.46, y, F + 0.18), (x + 0.86, y, F + 0.55), 0.015, sets.STEEL, (40, 40, 44), sides=4)
    m.rod((x + 0.86, y - 0.1, F + 0.55), (x + 0.86, y + 0.1, F + 0.55), 0.018, sets.STEEL, (40, 40, 44), sides=4)
    m.solid((x - 0.46, y - 0.3, F), (x + 0.9, y + 0.3, F + 0.55))


toy_cart(-0.5, 0.75)

# The model railway on its own table, left in the middle of a round.
TX0, TY0 = -3.2, 1.6
for x in (TX0 - 0.95, TX0 + 0.89):
    for y in (TY0 - 0.6, TY0 + 0.54):
        m.box((x, y, F), (x + 0.06, y + 0.06, F + 0.62), sets.WOOD, (150, 118, 84))
m.box((TX0 - 1.05, TY0 - 0.7, F + 0.62), (TX0 + 1.05, TY0 + 0.7, F + 0.67), sets.WHITE, (84, 128, 66))
m.solid((TX0 - 1.05, TY0 - 0.7, F), (TX0 + 1.05, TY0 + 0.7, F + 0.92))
for rx, ry in ((0.82, 0.52), (0.72, 0.42)):
    q = [(TX0 + rx * math.cos(a), TY0 + ry * math.sin(a), F + 0.678) for a in np.linspace(0, 2 * math.pi, 25)]
    for a, b in zip(q, q[1:]):
        m.rod(a, b, 0.009, sets.STEEL, (90, 92, 98), sides=3, caps=False)
for k, paint in enumerate(((30, 30, 34), (176, 44, 38), (222, 176, 40), (56, 96, 156))):
    a = math.pi / 2 + 0.3 * k
    at = np.array((TX0 + 0.77 * math.cos(a), TY0 + 0.47 * math.sin(a), F + 0.73))
    along = np.array((-0.77 * math.sin(a), 0.47 * math.cos(a), 0))
    along = along / np.linalg.norm(along) * 0.09
    m.rod(at - along, at + along, 0.045, sets.STEEL, paint, sides=6)
    if k == 0:
        m.rod(at - along * 0.5, at - along * 0.5 + (0, 0, 0.11), 0.022, sets.STEEL, paint, sides=5)
soft(m, (TX0 - 0.45, TX0 + 0.2), (TY0 - 0.25, TY0 + 0.25), (F + 0.67, F + 0.92), 0.11, sets.WHITE, (118, 104, 74))  # the hill
for x, y, paint in ((0.3, -0.1, (222, 210, 180)), (0.45, 0.15, (196, 96, 72))):
    m.box((TX0 + x - 0.08, TY0 + y - 0.06, F + 0.67), (TX0 + x + 0.08, TY0 + y + 0.06, F + 0.78), sets.WHITE, paint)
    m.box((TX0 + x - 0.095, TY0 + y - 0.075, F + 0.78), (TX0 + x + 0.095, TY0 + y + 0.075, F + 0.82), sets.WHITE, (96, 50, 44))

# Spare tyres, a red can of petrol and tins of paint.
for x, y, count in ((4.75, -4.0, 3),):
    for k in range(count):
        turns = np.linspace(0, 2 * math.pi, 11)
        at = lambda a: (x + 0.27 * math.cos(a), y + 0.27 * math.sin(a), F + 0.1 + 0.19 * k)
        for a0, a1 in zip(turns, turns[1:]):       # the pieces overlap, so that the joints are closed
            a, b = at(a0 - 0.11), at(a1 + 0.11)
            m.rod(a, b, 0.095, sets.WHITE, (36, 36, 40), sides=6, caps=False)
    m.solid((x - 0.37, y - 0.37, F), (x + 0.37, y + 0.37, F + 0.19 * count))
m.box((5.5, -4.45, F), (5.85, -4.28, F + 0.44), sets.STEEL, (178, 40, 36), solid=True)
m.rod((5.57, -4.36, F + 0.44), (5.57, -4.36, F + 0.54), 0.03, sets.STEEL, (60, 60, 64), sides=6)
for k, (x, y, z, paint) in enumerate(((-6.5, 2.9, 0, (232, 226, 206)), (-6.55, 3.25, 0, (206, 120, 96)), (-6.2, 3.1, 0, (120, 160, 150)),
                                     (-6.5, 2.92, 0.28, (240, 200, 90)))):
    m.rod((x, y, F + z), (x, y, F + z + 0.27), 0.14, sets.STEEL, (150, 152, 150), sides=10)
    m.rod((x, y, F + z + 0.27), (x, y, F + z + 0.278), 0.13, sets.WHITE, paint, sides=10)
m.solid((-6.7, 2.75, F), (-6.05, 3.4, F + 0.56))

# The walls: the tools on their board, the heights of the children and their pennant.
paper_on(m, 'fs_pegboard', 0, X0, 1, 1.4, F + 1.72, 1.9, 0.95, out=0.02)
paper_on(m, 'fs_heights', 0, X1, -1, 0.42, F + 1.02, 0.46, 1.6, out=0.02)
m.face([(-2.1, Y1 - 0.02, F + 1.72), (-2.1, Y1 - 0.02, F + 2.28), (-0.8, Y1 - 0.02, F + 2.0)], (0, -1, 0), 'fs_pennant',
       uv=[(0, 1), (0, 0), (1, 0.5)], light=1.0)
m.rod((-2.12, Y1 - 0.025, F + 1.68), (-2.12, Y1 - 0.025, F + 2.32), 0.014, sets.WOOD, (150, 118, 84), sides=5)
put(shell, 'ar_shelter_garage')
g = put(glass, 'ar_shelter_glass')
g.flags = 0x200004

# ---------------------------------------------------------------------------------------------- the stair and the shelter
below = mesh('cellar')
m = below.mesh
LAMPS = [(0.8, -1.6), (4.6, -1.6), (2.6, 1.4), (5.6, 3.9), (0.8, 3.9)]


def shade(first):
    """Warm and bright under the bulbs, dim in the corners."""
    for i in range(first, len(m.v)):
        x, y, z = m.v[i]
        if z > F - 0.01:
            continue
        value = 0.56 + 0.56 * sum(math.exp(-((x - a) ** 2 + (y - b) ** 2) / 4.5) for a, b in LAMPS)
        m.light[i] = m.light[i] * min(1.18, value) * np.array((1.04, 1.0, 0.9))


ammu.stair(m, STAIR[0], STAIR[2], STAIR[1], STAIR[3], F, FC, tread=0.27)
stairs.add(p, (4.4, 4.02, FC), (-0.2, 4.02, F), 1.15, 17)
# The walls of the opening in the floor above.
for axis, at, a0, a1, side in ((0, hx0, hy0, hy1, 1), (0, hx1, hy0, hy1, -1), (1, hy0, hx0, hx1, 1), (1, hy1, hx0, hx1, -1)):
    wall(m, axis, at, a0, a1, TC, F - 0.001, side, 'fs_block', (150, 146, 136), back=0)

lx0, ly0, lx1, ly1 = LOBBY
rx0, ry0, rx1, ry1 = ROOM
RAW = dict(texture='fs_block', colour=(178, 172, 158))
wall(m, 0, lx0, ly0, ly1, FC, TC, 1, **RAW)
wall(m, 0, lx1, ly0, ly1, FC, TC, -1, **RAW)
wall(m, 1, ly1, lx0, lx1, FC, TC, -1, **RAW)
plane(m, FC, lx0, ly0, lx1, ly1, 1, 'fs_floor', (170, 164, 152))
PAPER = dict(texture='fs_paper', tile=1.1)
wall(m, 0, rx0, ry0, ry1, FC, TC, 1, **PAPER)
wall(m, 0, rx1, ry0, ry1, FC, TC, -1, **PAPER)
wall(m, 1, ry0, rx0, rx1, FC, TC, 1, **PAPER)
plane(m, FC, rx0, ry0, rx1, ry1, 1, 'fs_lino', (222, 214, 200), 1.6, size=1.0)
plane(m, TC, min(rx0, lx0), ry0, rx1, ly1, -1, 'fs_grain', (170, 164, 150), 3.0, hole, size=1.2)
for y in (-2.6, -0.3, 2.0):
    m.box((rx0, y - 0.09, TC - 0.12), (rx1, y + 0.09, TC), sets.WOOD, (100, 76, 54), 1.0, skip='xXZ')
m.solid((rx0 - 0.2, ry0 - 0.2, FC - 0.2), (lx1 + 0.2, ly1 + 0.2, FC))
for a, b, c, d in rectangles(rx0, rx1, ry0, ly1, hole):
    m.solid((a, c, TC), (b, d, TC + 0.06))

# The thick wall with the round doorway.
cx, cz, R = ROUND
WY = (ry1, ly0)                  # its two faces
steps = 24
xs = [cx + R * math.cos(math.pi * (1 - k / steps)) for k in range(steps + 1)]
circle = lambda x, up: cz + up * math.sqrt(max(0.0, R * R - (x - cx) ** 2))
for face, y, side, x_low, x_high, texture, tile in ((0, WY[0], -1, rx0, rx1, 'fs_paper', 1.1), (1, WY[1], 1, lx0, lx1, 'fs_block', 2.0)):
    colour = (255, 255, 255) if face == 0 else (178, 172, 158)
    for a, b in ((x_low, cx - R), (cx + R, x_high)):
        wall(m, 1, y, a, b, FC, TC, side, texture, colour, tile, back=0)
    for a, b in zip(xs, xs[1:]):
        m.face([(a, y, circle(a, 1)), (b, y, circle(b, 1)), (b, y, TC), (a, y, TC)], (0, side, 0), texture, colour, tile)
        low_a, low_b = max(FC, circle(a, -1)), max(FC, circle(b, -1))
        if max(low_a, low_b) > FC + 0.005:
            m.face([(a, y, FC), (b, y, FC), (b, y, low_b), (a, y, low_a)], (0, side, 0), texture, colour, tile)
m.face([(cx - R, WY[0], FC), (cx + R, WY[0], FC), (cx + R, WY[1], FC), (cx - R, WY[1], FC)], (0, 0, 1), sets.STEEL, (96, 102, 96), 0.6)
m.solid((rx0, WY[0], FC), (cx - R, WY[1], TC))
m.solid((cx + R, WY[0], FC), (rx1, WY[1], TC))
for a, b in zip(xs, xs[1:]):
    mid = (a + b) / 2
    m.solid((a, WY[0], min(circle(a, 1), circle(b, 1))), (b, WY[1], TC))
    if circle(mid, -1) > FC + 0.01:
        m.solid((a, WY[0], FC), (b, WY[1], circle(mid, -1)))
# The steel lining of the round doorway and a flange on each face.
STEEL = (112, 122, 112)
angles = np.linspace(0, 2 * math.pi, 33)
ring = lambda a, r, y: (cx + r * math.cos(a), y, max(FC, cz + r * math.sin(a)))
for a, b in zip(angles, angles[1:]):
    mid = (a + b) / 2
    if cz + R * math.sin(mid) > FC + 0.02:
        m.face([ring(a, R - 0.004, WY[0] - 0.03), ring(b, R - 0.004, WY[0] - 0.03), ring(b, R - 0.004, WY[1] + 0.03),
                ring(a, R - 0.004, WY[1] + 0.03)], (-math.cos(mid), 0, -math.sin(mid)), sets.STEEL, STEEL, 0.6)
    for y, side in ((WY[0] - 0.03, -1), (WY[1] + 0.03, 1)):
        if cz + R * math.sin(mid) > FC + 0.02:
            m.face([ring(a, R - 0.004, y), ring(b, R - 0.004, y), ring(b, R + 0.15, y), ring(a, R + 0.15, y)], (0, side, 0),
                   sets.STEEL, (96, 106, 98), 0.6)
for a in np.linspace(0, 2 * math.pi, 13)[:-1]:
    if cz + (R + 0.075) * math.sin(a) > FC + 0.1:
        c = ring(a, R + 0.075, WY[0] - 0.05)
        m.box((c[0] - 0.025, c[1], c[2] - 0.025), (c[0] + 0.025, c[1] + 0.025, c[2] + 0.025), sets.STEEL, (70, 74, 70))
# The door itself, swung all the way into the shelter.
dx, dr = cx - R - 0.19, R + 0.08
dy = WY[0] - 0.09 - dr
m.rod((dx - 0.09, dy, cz), (dx + 0.09, dy, cz), dr, sets.STEEL, STEEL, sides=28)
for side in (-1, 1):
    face = dx + side * 0.092
    m.rod((face, dy, cz), (face + side * 0.05, dy, cz), 0.8, sets.STEEL, (100, 110, 100), sides=24)
    out = face + side * 0.13
    wheel = [(out, dy + 0.34 * math.cos(a), cz + 0.34 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)]
    for a, b in zip(wheel, wheel[1:]):
        m.rod(a, b, 0.024, sets.STEEL, (164, 52, 40), sides=5, caps=False)
    for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
        m.rod((out, dy, cz), (out, dy + 0.34 * math.cos(a), cz + 0.34 * math.sin(a)), 0.018, sets.STEEL, (164, 52, 40), sides=5, caps=False)
    m.rod((face, dy, cz), (out + side * 0.02, dy, cz), 0.05, sets.STEEL, (70, 74, 70), sides=8)
for z in (cz - 0.55, cz + 0.55):
    m.box((dx - 0.1, dy + dr - 0.25, z - 0.06), (cx - R - 0.02, WY[0] - 0.01, z + 0.06), sets.STEEL, (66, 70, 66))
m.solid((dx - 0.14, dy - dr, FC), (dx + 0.14, WY[0] - 0.03, cz + dr))

# Two bunk beds along the west wall, with folded blankets.
for by in (-3.9, -1.6):
    bx0, bx1, by1 = rx0 + 0.03, rx0 + 0.93, by + 2.0
    for x in (bx0, bx1 - 0.05):
        for y in (by, by1 - 0.05):
            m.box((x, y, FC), (x + 0.05, y + 0.05, FC + 1.85), sets.STEEL, (96, 108, 96))
    for z in (0.32, 1.32):
        m.box((bx0, by, FC + z), (bx1, by1, FC + z + 0.06), sets.STEEL, (96, 108, 96))
        m.box((bx0 + 0.04, by + 0.04, FC + z + 0.06), (bx1 - 0.04, by1 - 0.04, FC + z + 0.2), sets.WHITE, (196, 190, 172), 0.8)
        m.box((bx0 + 0.14, by1 - 0.42, FC + z + 0.2), (bx1 - 0.14, by1 - 0.08, FC + z + 0.29), sets.WHITE, (236, 232, 222), 0.6)
        # The blanket, folded at the foot.
        tint = ((255, 255, 255), (168, 188, 214), (186, 198, 156), (224, 196, 150))[int(by > -2) * 2 + int(z > 1)]
        soft(m, (bx0 + 0.06, bx1 - 0.06), (by + 0.09, by + 0.66), (FC + z + 0.2, FC + z + 0.33), 0.055, 'fs_wool', tint)
    for z in (0.6, 0.95, 1.6):
        m.box((bx1 - 0.02, by1 - 0.05, FC + z), (bx1 + 0.02, by1 - 0.01, FC + z + 0.03), sets.STEEL, (96, 108, 96))
    m.solid((bx0, by, FC), (bx1, by1, FC + 1.85))

# The hand pump for the air: a blower on a stand with a crank, and the duct up through the ceiling.
px, py = rx0 + 0.45, 1.75
for y in (py - 0.22, py + 0.18):
    m.box((px - 0.2, y, FC), (px + 0.2, y + 0.04, FC + 0.04), sets.STEEL, (60, 62, 66))
    m.box((px - 0.04, y, FC), (px + 0.04, y + 0.04, FC + 0.78), sets.STEEL, (60, 62, 66))
m.rod((px, py - 0.18, FC + 0.95), (px, py + 0.18, FC + 0.95), 0.28, sets.STEEL, (142, 60, 46), sides=20)
m.rod((px, py - 0.18, FC + 0.95), (px, py - 0.27, FC + 0.95), 0.05, sets.STEEL, (70, 72, 76), sides=8)
crank = (px + 0.2, py - 0.27, FC + 0.78)
m.rod((px, py - 0.27, FC + 0.95), crank, 0.022, sets.STEEL, (150, 152, 156), sides=6)
m.rod(crank, (crank[0], crank[1] - 0.14, crank[2]), 0.03, sets.WOOD, (150, 108, 70), sides=8)
m.rod((px - 0.12, py, FC + 1.15), (px - 0.12, py, TC), 0.09, sets.STEEL, (150, 152, 156), sides=10, caps=False)
m.rod((px - 0.12, py, FC + 1.9), (px - 0.12, py, FC + 1.96), 0.105, sets.STEEL, (100, 104, 108), sides=10)
m.solid((px - 0.3, py - 0.45, FC), (px + 0.3, py + 0.25, FC + 1.25))
paper_on(m, 'fs_pumpsign', 0, rx0, 1, 2.45, FC + 1.55, 0.56, 0.42)

# The painted window with its curtains, on the south wall.
wx, wz = 2.0, FC + 1.45
paper_on(m, 'fs_window', 1, ry0, 1, wx, wz, 1.4, 1.02)
for side in (-1, 1):
    for k in range(4):
        a = wx + side * (0.62 + 0.085 * k)
        m.box((a - 0.043, ry0 + 0.02, FC + 0.82), (a + 0.043, ry0 + 0.06 + 0.035 * (k % 2), FC + 2.08), 'fs_curtain', (255, 255, 255), 0.6)
m.rod((wx - 1.05, ry0 + 0.07, FC + 2.1), (wx + 1.05, ry0 + 0.07, FC + 2.1), 0.018, sets.WOOD, (90, 62, 40), sides=6)

# The radio on a small cabinet below the window.
m.box((3.4, ry0 + 0.02, FC), (4.4, ry0 + 0.45, FC + 0.66), sets.WOOD, (128, 90, 58), 1.0, solid=True)
m.box((3.88, ry0 + 0.45, FC + 0.06), (3.92, ry0 + 0.458, FC + 0.6), sets.WOOD, (70, 48, 32))
m.box((3.56, ry0 + 0.1, FC + 0.66), (4.12, ry0 + 0.34, FC + 0.98), sets.WOOD, (86, 46, 30), 0.8)
paper_on(m, 'fs_dial', 1, ry0 + 0.34, 1, 3.72, FC + 0.87, 0.24, 0.12, out=0.004)
for k in range(5):
    m.box((3.9, ry0 + 0.34, FC + 0.71 + 0.05 * k), (4.08, ry0 + 0.348, FC + 0.73 + 0.05 * k), sets.WHITE, (190, 170, 124))
for x in (3.64, 3.8):
    m.rod((x, ry0 + 0.34, FC + 0.74), (x, ry0 + 0.375, FC + 0.74), 0.028, sets.WHITE, (222, 210, 180), sides=8)
m.rod((4.04, ry0 + 0.15, FC + 0.98), (4.24, ry0 + 0.1, FC + 1.5), 0.006, sets.STEEL, (170, 172, 176), sides=4)
# An envelope on the cabinet, for the day they come out.
m.box((4.17, ry0 + 0.18, FC + 0.66), (4.38, ry0 + 0.32, FC + 0.675), sets.WHITE, (228, 214, 170))
paper_on(m, 'fs_after', 1, ry0 + 0.45, 1, 3.64, FC + 0.45, 0.24, 0.09, out=0.006)

paper_on(m, 'fs_calendar', 1, ry0, 1, 5.3, FC + 1.45, 0.46, 0.575)
m.rod((5.3, ry0 + 0.01, FC + 1.76), (5.3, ry0 + 0.03, FC + 1.76), 0.012, sets.STEEL, (90, 92, 96), sides=6)
paper_on(m, 'fs_list', 1, ry1, -1, 2.9, FC + 1.45, 0.48, 0.72)
m.box((2.63, ry1 - 0.012, FC + 1.07), (3.17, ry1, FC + 1.83), sets.WOOD, (96, 66, 44), skip='Y')

# The table with the game that nobody opened, and a rug.
TX, TY = 2.6, -1.4
m.box((TX - 1.6, TY - 1.3, FC + 0.001), (TX + 1.6, TY + 1.3, FC + 0.012), 'ab_rug', fit=True, skip='xXyYz')
for x in (TX - 0.56, TX + 0.49):
    for y in (TY - 0.41, TY + 0.34):
        m.box((x, y, FC), (x + 0.07, y + 0.07, FC + 0.7), sets.WOOD, (130, 92, 60))
m.box((TX - 0.62, TY - 0.47, FC + 0.7), (TX + 0.62, TY + 0.47, FC + 0.75), sets.WOOD, (170, 126, 84), 1.0, solid=True)
m.box((TX - 0.23, TY - 0.17, FC + 0.75), (TX + 0.23, TY + 0.17, FC + 0.815), sets.WHITE, (52, 80, 124), skip='Zz')
m.face([(TX - 0.23, TY - 0.17, FC + 0.815), (TX + 0.23, TY - 0.17, FC + 0.815), (TX + 0.23, TY + 0.17, FC + 0.815),
        (TX - 0.23, TY + 0.17, FC + 0.815)], (0, 0, 1), 'fs_game', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)

# Water, in drums with a paper on each.
for y in (1.75, 2.45):
    m.rod((rx1 - 0.36, y, FC), (rx1 - 0.36, y, FC + 0.9), 0.3, sets.STEEL, (62, 92, 130), sides=14)
    for z in (0.22, 0.68):
        m.rod((rx1 - 0.36, y, FC + z), (rx1 - 0.36, y, FC + z + 0.04), 0.315, sets.STEEL, (50, 76, 108), sides=14, caps=False)
    paper_on(m, 'fs_water', 0, rx1 - 0.685, -1, y, FC + 0.47, 0.22, 0.22, out=0.0)
    m.solid((rx1 - 0.66, y - 0.3, FC), (rx1 - 0.06, y + 0.3, FC + 0.9))

paper_on(m, 'fs_dig', 1, lx0 * 0 + ly1, -1, 6.3, FC + 1.75, 0.5, 0.21)
m.box((6.27, ly1 - 0.06, FC + 1.42), (6.33, ly1, FC + 1.48), sets.STEEL, (90, 92, 96))

# Bulbs under plain shades.
for x, y in LAMPS:
    m.rod((x, y, TC), (x, y, TC - 0.22), 0.008, sets.DARK and sets.STEEL, (50, 50, 52), sides=4, caps=False)
    m.rod((x, y, TC - 0.22), (x, y, TC - 0.32), 0.04, sets.STEEL, (90, 110, 96), sides=10, end_radius=0.17, caps=False, inside=True)
    first = len(m.v)
    m.rod((x, y, TC - 0.27), (x, y, TC - 0.35), 0.035, sets.WHITE, (255, 236, 180), sides=8)
shade(0)
for i in range(len(m.v)):
    if m.materials[0] and any(math.hypot(m.v[i][0] - x, m.v[i][1] - y) < 0.04 and TC - 0.36 < m.v[i][2] < TC - 0.26 for x, y in LAMPS):
        m.light[i] = np.array((1.35, 1.25, 0.95))

# ---- the shelves of tins up to the ceiling, along the east wall. In their own frame x goes along the shelf and y to the wall.
TINS_Y = -1.3
tins = mesh('tins', (rx1, TINS_Y, FC), 180)
m = tins.mesh
W, DEEP = 2.65, 0.4
rnd = random.Random(61)
for x in np.linspace(-W, W, 6):
    m.box((x - 0.02, -DEEP, 0), (x + 0.02, -0.02, TC - FC - 0.1), sets.WOOD, (132, 98, 66))
levels = [0.08 + 0.34 * k for k in range(7)]
dated = 0
for k, z in enumerate(levels):
    m.box((-W, -DEEP, z), (W, -0.01, z + 0.03), sets.WOOD, (158, 120, 82))
    for bay in range(5):
        a, b = -W + bay * 2 * W / 5 + 0.05, -W + (bay + 1) * 2 * W / 5 - 0.05
        kind = ('soup', 'soup', 'preserves', 'preserves', 'soup', 'preserves', 'soup')[(k + 2 * bay) % 7]
        width, height, depth, style, labels = sets.OWN_GOODS[kind]
        label = rnd.randrange(len(labels))
        tall = min(1.0, 0.27 / height)
        x = a + width / 2
        while x < b - width / 2:
            if rnd.random() > 0.04:
                m.product(kind, label, x, -DEEP + 0.035, z + 0.03, 1, scale=tall)
            x += width + 0.012
        # A strip of tape with a date on the edge of some boards.
        if (k + bay) % 2 == 0 and k < 6:
            dated += 1
            if dated % 6 == 0:
                row = len(STOCK) + dated // 6 % len(NOTES)
            else:
                row = label + (len(sets.OWN_GOODS['soup'][4]) if kind == 'preserves' else 0)
            mid = (a + b) / 2
            v0, v1 = (row + 0.03) / ROWS, (row + 0.97) / ROWS
            m.face([(mid - 0.22, -DEEP - 0.003, z - 0.025), (mid + 0.22, -DEEP - 0.003, z - 0.025),
                    (mid + 0.22, -DEEP - 0.003, z + 0.03), (mid - 0.22, -DEEP - 0.003, z + 0.03)], (0, -1, 0), 'fs_dates',
                   uv=[(0, v1), (1, v1), (1, v0), (0, v0)], light=1.0)
m.solid((-W, -DEEP, 0), (W, 0, TC - FC - 0.1))
world_points = np.array([tins.point(*q) for q in m.v])
for i, q in enumerate(world_points):
    value = 0.56 + 0.56 * sum(math.exp(-((q[0] - a) ** 2 + (q[1] - b) ** 2) / 4.5) for a, b in LAMPS)
    m.light[i] = m.light[i] * min(1.15, value)


def join(into, other):
    """Put the faces and boxes of a turned mesh into a mesh of the building's frame, so that the cellar is one model."""
    turn, at = sets.turn(other.set.yaw), other.set.at
    start = len(into.v)
    into.v += [np.asarray(v) @ turn + at for v in other.v]
    into.normal += [np.asarray(n) @ turn for n in other.normal]
    into.uv += other.uv
    into.light += other.light
    into.t += [tuple(i + start for i in t) for t in other.t]
    into.mat += [into.material(other.materials[k]) for k in other.mat]
    for box in other.collision.boxes:
        corners = np.array([[box[i], box[j], box[k]] for i in (0, 3) for j in (1, 4) for k in (2, 5)]) @ turn + at
        into.solid(corners.min(0), corners.max(0))


join(below.mesh, tins.mesh)
cellar = put(below, 'ar_shelter_cellar', flat=True)


# ---------------------------------------------------------------------------------------------- things of the game
def game(number, x, y, z, yaw=0, solid=True):
    """A model of the game with the middle of its footprint at (x, y) and its lowest point at z."""
    thing = p.add(number, (x, y, z))
    thing.rows = sets.turn(yaw) @ p.building.rows
    v = np.vstack([q.v for q in thing.parts])
    low, high = v.min(0), v.max(0)
    thing.position = p.world((x, y, z))[0] - np.array([(low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]]) @ thing.rows
    return thing


# The chairs of the shelter. Their front is at -x, and each looks at the table.
chairs = []
for (x, y), look in (((TX - 0.3, TY - 0.72), (0, 1)), ((TX + 0.3, TY - 0.72), (0, 1)), ((TX - 0.3, TY + 0.72), (0, -1)), ((TX + 0.3, TY + 0.72), (0, -1))):
    chairs.append(game(2120, x, y, FC, yaw=math.degrees(math.atan2(look[1], look[0])) - 180))
    low_mesh = None
p.part([cellar, *chairs], ((X0, Y0, F - 0.3), (X1, Y1, H + 0.2)), ((X1, -4.5, F - 0.3), (16.0, 6.0, H + 0.5)))
p.cellar((rx0 - 0.2, ry0 - 0.2, FC - 0.2), (7.0, ly1, TC), HOLE)

# The garage: the workbench, the shelves of the family, tyres, crates, boards and a ladder of boxes.
sets.shelves(p, (-4.6, Y1, F), 270, units=4, goods=('paint', 'tools', 'paper'), levels=4, height=1.9, frame=sets.WOOD,
             colour=(150, 118, 84), empty=0.25, seed=9)
game(941, X0 + 0.66, 1.4, F, yaw=90)
game(2977, -6.1, -3.8, F - 0.12, yaw=6)
game(2912, -4.95, -3.95, F, yaw=20)
game(1481, -2.0, -3.95, F)
game(2912, 6.45, -3.9, F)
game(2912, 6.45, -3.9, F + 0.7, yaw=12)
game(2969, -6.55, 0.4, F, yaw=88)
for k, x in enumerate((-6.7, -6.25)):
    game(2405, X0 + 0.22 + 0.02 * k, 3.6 + 0.5 * k, F, yaw=90)
for y, yaw in ((2.35, 90), (3.05, 90)):    # the washing machine and the dryer
    game(1208, X1 - 0.36, y, F, yaw=yaw)
washers = mesh('washers')
washers.mesh.solid((X1 - 0.72, 2.0, F), (X1 - 0.02, 3.4, F + 0.91))
washers.mesh.make()
for k in range(2):      # folding chairs for the garden
    game(1810, 5.4 + 0.55 * k, 4.25, F, yaw=8 * k)

# ---------------------------------------------------------------------------------------------- the building and the land
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('lasbevcit7', 'aamanbev7x')])
    q = cut.part(q, (6.9, DOOR[0], F), (7.45, DOOR[1], F + 2.07))
    # The eave of the roof is closed by a face at 0.38 m that goes right across the garage.
    q = cut.part(q, (X0, Y0, F - 0.3), (X1, Y1, H + 0.1))
    parts.append(q)
solid = building.collision
for low, high in (((X0 - 0.02, Y0 - 0.02, F - 0.3), (X1 + 0.02, Y1 + 0.02, H + 0.1)),
                  ((X1, DOOR[0], F - 0.3), (7.45, DOOR[1], F + 2.07)),
                  ((X1, WINDOW_Y[0], SILL), (7.45, WINDOW_Y[1], TOP)), ((-7.45, WINDOW_Y[0], SILL), (X0, WINDOW_Y[1], TOP)),
                  ((HOLE[0], HOLE[1], F - 3.2), (HOLE[2], HOLE[3], F + 0.1))):
    solid = cut.collision(solid, low, high)
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_shelter_house')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

# The roads around the house, whose origins are far away. The checks need them for the ground beside the door.
here = {(t.name, *t.position.round(1)) for t in p.context}
p.context += [t for t in scene.ground([p.world((x, y, 0))[0] for x in (7.7, 9.0) for y in (-7.0, -1.0, 4.0)])
              if (t.name, *t.position.round(1)) not in here and t.name != building.name]
land = min((t for t in p.context if t.name == 'tcelandbivf4v_03'), key=lambda t: np.linalg.norm(t.position - building.position))
box = ((HOLE[0], HOLE[1], F - 1.0), (HOLE[2], HOLE[3], F + 0.5))
to_land = dict(rows=ours.rows @ land.rows.T, origin=land.local(ours.world(np.zeros((1, 3))))[0])
land_cut = scene.Thing(land.name, land.archive, land.position, land.rows, [cut.part(q, *box, **to_land) for q in land.parts],
                       cut.collision(land.collision, *box, **to_land), land.number, land.quaternion)
p.context[p.context.index(land)] = land_cut

# ---------------------------------------------------------------------------------------------- door, sound, things to find
p.door('dark', (7.17, DOOR[0] - 0.03, F), 90, (-95, 95))
music.add(p, 'radio', (3.8, ry0 + 0.4, FC + 0.85), 'K-Rose', hours=(0, 0), volume=0.35, reach=9)
SHOVEL = (6.3, ly1 - 0.2, FC + 0.95)
CASH = (4.28, ry0 + 0.25, FC + 0.92)
p.script('AR FalloutShelter', people.pickups(b'ARFSHL', tuple(p.world((2, 0, FC + 1.0))[0]), [(337, 1, tuple(p.world(SHOVEL)[0]))],
                                            [(100, tuple(p.world(CASH)[0]))]))

# ---------------------------------------------------------------------------------------------- the zone
def turned_box(x0, y0, x1, y1, z0, z1):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + z0,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + z1)


ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))
p.ini = '''[Indoor.FalloutShelter]
Box=%s
Rotation=%.2f
Sky=4
Windows=1
''' % (turned_box(X0, Y0, X1, Y1, FC - 0.2, H + 0.05), ANGLE)

# ---------------------------------------------------------------------------------------------- what must work
p.street = p.world((7.65, -7.0, F + 0.5))[0]
at = lambda x, y, z=F: p.world((x, y, z + 0.5))[0]
p.goals = {'inside the side door': at(6.0, 1.36), 'the head of the stair': at(-0.9, 4.0), 'the back of the garage': at(-4.6, 3.4),
           'the workbench': at(-4.8, 1.4), 'the foot of the stair': at(5.4, 4.0, FC), 'inside the shelter': at(5.6, 1.6, FC),
           'the table': at(1.3, -1.4, FC), 'the shelves': at(5.6, -2.0, FC), 'the radio': at(2.0, -2.9, FC), 'the pump': at(-0.4, 1.4, FC)}
EYES = [p.world(q)[0] for q in ((6.0, 1.36, F + 1.6), (0.0, 0.0, F + 1.6), (-4.5, -2.5, F + 1.6), (-1.0, 4.0, F + 1.6), (5.6, -2.0, F + 1.6),
                                (5.6, 3.9, FC + 1.6), (5.6, 1.5, FC + 1.6), (0.2, 0.5, FC + 1.6), (3.0, -2.8, FC + 1.6))]
W = lambda *q: p.world(q)[0]


def save():
    """Save, and add the land with its hole: a new number, the model and collision files, and the line that swaps it in."""
    folder = p.save()
    with open(os.path.join(folder, 'place.json')) as f:
        data = json.load(f)
    # save() numbers the joined furniture without telling p, so the land takes the number after the last one of the file.
    p.used = max(int(line.split(',')[0]) for line in data['ide']) + 1 - p.numbers
    p.model(land_cut, 'ar_shelter_land')
    open(os.path.join(folder, land_cut.name + '.dff'), 'wb').write(dff.write(land_cut.parts, lambda t: txd.see_through(land.archive, t)))
    v = np.vstack([q.v for q in land_cut.parts])
    land_cut.collision.cover = np.vstack([v.min(0), v.max(0)])
    open(os.path.join(folder, land_cut.name + '.col'), 'wb').write(col.write(land_cut.collision))
    number, distance, flags = land_cut.number, assets.models()[land.number][2], assets.models()[land.number][3]
    data['ide'].append('%d, %s, %s, %g, %d' % (number, land_cut.name, land.archive, distance, flags))
    data['new'].append(land_cut.name)
    data['enex'].append('Swap=%d, %d, %.3f, %.3f, %.3f' % (land.number, number, *land.position))
    with open(os.path.join(folder, 'place.json'), 'w') as f:
        json.dump(data, f, indent=1)
    return folder


def shot(eye, target, size=(1600, 1000), fov=80, **options):
    return scene.picture(p.things(), W(*eye), W(*target), size, fov=fov, **options)


if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    folder = save()
    print(folder)
    top = F + building.position[2]
    views = {'garage_from_door': shot((6.6, 1.36, F + 1.7), (-3, 0.5, F + 0.8)), 'garage_back': shot((-5.5, -3.0, F + 1.8), (3, 3.5, F + 0.6)),
             'garage_west': shot((2.0, -1.0, F + 1.8), (-7, 1.2, F + 0.8)), 'stair': shot((-1.5, 3.9, F + 1.8), (3.0, 4.0, FC + 0.6)),
             'lobby': shot((3.6, 4.1, FC + 1.9), (6.2, 2.2, FC + 0.8)), 'through_door': shot((5.6, 4.4, FC + 1.6), (4.6, -2.0, FC + 0.7)),
             'bunks': shot((2.6, 0.5, FC + 1.85), (-1.8, -1.6, FC + 0.8)), 'south': shot((2.4, 1.6, FC + 1.6), (2.8, -4.0, FC + 1.0)),
             'shelves': shot((-0.2, -0.4, FC + 1.7), (6.8, -1.8, FC + 1.0)), 'back': shot((4.8, -3.2, FC + 1.8), (0.4, 2.4, FC + 0.8)),
             'pump': shot((1.6, 0.6, FC + 1.6), (-1.8, 2.1, FC + 1.0)), 'list': shot((2.9, 0.9, FC + 1.5), (2.9, 3.0, FC + 1.35), fov=60),
             'outside_door': shot((13, 5, F + 2.2), (6, 0, F + 1.0)), 'outside_window': shot((11, -3.5, F + 1.7), (0, 0, F + 0.6)),
             'west_window': shot((-11, -1.5, F + 1.7), (0, 0, F + 0.6)), 'front': shot((-9, -15, F + 3), (0, 0, F + 1)),
             'door_swing': scene.picture(p.things(), W(7.3, 1.3, F + 7), W(7.3, 1.36, F), (1600, 1000), fov=50, cut=top + 2.2, swings=p),
             'table_above': scene.picture(p.things(), W(TX, TY - 0.05, FC + 2.3), W(TX, TY, FC), (1600, 1000), fov=90, cut=top - 3.04 + 1.5),
             'plan_garage': scene.picture(p.things(), W(0, -0.1, F + 16), W(0, 0, F), (1600, 1000), fov=60, cut=top + 2.2),
             'plan_cellar': scene.picture(p.things(), W(0, -0.1, FC + 14), W(0, 0, FC), (1600, 1000), fov=60, cut=top - 3.04 + 1.9)}
    os.makedirs(os.path.join(folder, 'tmp'), exist_ok=True)
    for name, image in views.items():
        image.save(os.path.join(folder, 'tmp', name + '.png'))
    sheet = Image.new('RGB', (1600, 900))
    for i, name in enumerate(('through_door', 'bunks', 'shelves', 'garage_back')):
        sheet.paste(views[name].resize((800, 500)).crop((0, 25, 800, 475)), (800 * (i % 2), 450 * (i // 2)))
    sheet.save(os.path.join(folder, 'progress.png'))
    all_ = Image.new('RGB', (1600, 250 * ((len(views) + 3) // 4)))
    for i, v in enumerate(views.values()):
        all_.paste(v.resize((400, 250)), (400 * (i % 4), 250 * (i // 4)))
    all_.save(os.path.join(folder, 'views.png'))
