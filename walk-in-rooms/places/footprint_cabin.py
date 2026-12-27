"""The shed at the back of the scrapyard under Mount Chiliad, as the cabin of a retired surveyor who has looked for the big
hairy man of the woods since 1962. His shelves of footprint casts have cards with what each print really was. Nothing in the
room proves that the man exists, and nothing proves that he does not. On the porch there is a second chair and a second cup.

The model cuntwjunk09 is on the map once. It is a plank shed of 7.6 x 15.2 m with one painted window in its west wall. We use
the south end of it: a room with a floor 1.3 m above the yard, so that the window is at the height of a standing person, and a
porch with stairs before a door in the west wall. All positions are in the frame of the building, which is not turned."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

import cut
import life
import pictures
import scene
import sets
import stairs
import visible
from place import Place

p = Place('FootprintCabin', 'cuntwjunk09', (-1888.8, -1604.1), 100760)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'FootprintCabin')

GROUND = -2.63  # the yard
F = -1.35  # the floor of the room and of the porch
C = F + 2.70
WEST, EAST, SOUTH, NORTH = -3.58, 2.80, -7.40, -1.35  # the inner faces of our walls
OUTER = -3.80  # the outer face of the west wall of the shed
DOOR = (-6.645, -5.755)  # the opening of the door, along y
WINDOW = (-5.06, -2.56)  # the window of the shed, along y
SILL, HEAD = F + 1.12, F + 2.62
WOOD, STEEL = sets.WOOD, sets.STEEL
rnd = random.Random(30)


# ---------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, seed=1, amount=6):
    noise = np.random.default_rng(seed).normal(0, amount, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image.convert('RGB')) + noise, 0, 255).astype(np.uint8))


p.texture('fc_shed', like=(building.archive, 'was_scrpyd_shack'))
p.texture('fc_roof', like=(building.archive, 'was_scrpyd_shack_wall'))
p.texture('fc_white', grain(Image.new('RGB', (64, 64), (236, 232, 224)), 1, 6), plain=True)
p.texture('fc_plaster', grain(Image.new('RGB', (64, 64), (226, 220, 206)), 2, 14), plain=True)
p.texture('fc_canvas', grain(Image.new('RGB', (64, 64), (188, 176, 140)), 3, 7), plain=True)

SHEET = {}
sheet = Image.new('RGB', (1024, 1024), (228, 218, 190))
draw = ImageDraw.Draw(sheet)


def cell(name, left, top, width, height, ground=(232, 224, 198)):
    SHEET[name] = (left, top, width, height)
    draw.rectangle((left, top, left + width - 1, top + height - 1), fill=ground)
    return left, top, width, height


def words(name, text, size, face='Inkfree', ink=(34, 34, 62), at=0.5):
    """One line in the middle of a cell. The letters get smaller until the line fits."""
    x, y, w, h = SHEET[name]
    while draw.textlength(text, font=font(size, face)) > w * 0.88:
        size -= 1
    draw.text((x + w / 2, y + h * at), text, font=font(size, face), fill=ink, anchor='mm')


# The cards of the casts, from the lower shelf to the top shelf, and from north to south on each.
CASTS = (('bear', 'bear'), ('boot', 'my own boot'), ('bear', 'bear'), ('cow', "Gerald's cow"),
         ('bear', 'bear'), ('man', '?'), ('dog', "Ranger's dog"), ('elk', 'elk, in thaw'),
         ('paw', 'raccoon, twice'), ('bear', 'bear'), ('man', '?'), ('boot', 'my boot again'))
for i, (_, text) in enumerate(CASTS):
    cell('card%d' % i, 256 * (i % 4), 64 * (i // 4), 256, 64, (240, 234, 214))
    words('card%d' % i, text, 40 if text != '?' else 56)

for i, text in enumerate(('KIND', 'UNKIND', 'ALSO SAW IT')):
    cell('tray%d' % i, 256 * i, 192, 256, 64, (236, 228, 204))
    words('tray%d' % i, text, 34, 'courbd', (30, 30, 30))

TAPES = ('MAY 64  owls', 'OCT 69  rain', 'JUN 73  nothing', 'AUG 78  a truck', 'SEP 83  nothing', 'JUL 87  snoring (me)',
         'APR 90  one knock', 'SEP 91  nothing')
for i, text in enumerate(TAPES):
    cell('tape%d' % i, 256 * (i % 4), 256 + 48 * (i // 4), 256, 48, (222, 212, 180))
    words('tape%d' % i, text, 30)

for i, text in enumerate(('bear', 'bear', 'horse', 'dog', '?')):
    cell('jar%d' % i, 128 * i, 352, 128, 64, (240, 234, 214))
    words('jar%d' % i, text, 40)

# Six photographs of trees from the game, moved while they were taken.
FOREST = (((-2792, -1496), (-2806, -1470)), ((-2253, -2000), (-2244, -1987)), ((-2591, -2195), (-2585, -2208)),
          ((-2792, -1496), (-2800, -1485)), ((-2253, -2000), (-2270, -1990)), ((-2792, -1496), (-2780, -1510)))


def height_at(x, y):
    return max(z for t, found in scene.ground([(x, y)]).items() for _, z in found if 'fir' not in t.name and 'tree' not in t.name)


for i, (eye, target) in enumerate(FOREST):
    x, y, w, h = cell('photo%d' % i, 256 * (i % 4), 416 + 192 * (i // 4), 256, 192)
    low = height_at(*eye)
    shot = pictures.photo((*eye, low + 1.7), (*target, low + 2.6), (232, 168), radius=110, fov=55)
    pixels = np.asarray(shot, float)
    shift = (3 + i % 3, (i % 2) * 2)  # the hand of the photographer moved
    pixels = sum(np.roll(pixels, (k * shift[1] // 2, k * shift[0] // 2), (0, 1)) for k in range(5)) / 5
    shot = Image.fromarray(pixels.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    if i % 3 == 1:
        shot = ImageOps.colorize(ImageOps.grayscale(shot), (30, 28, 26), (232, 228, 216))
    sheet.paste(shot, (x + 12, y + 12))

x, y, w, h = cell('letter', 512, 608, 192, 256, (240, 236, 220))
for k in range(9):
    draw.text((x + 16, y + 30 + 24 * k), ('Dear sir,', 'I read your card in the', 'feed store. My husband', 'says it was a bear.', 'I say bears do not',
              'close a gate behind', 'them. I do not say what', 'it was.', '        Mrs. D. Pugh')[k], font=font(15, 'Inkfree'), fill=(40, 40, 70), anchor='lm')
x, y, w, h = cell('envelope', 704, 608, 192, 128, (226, 212, 176))
draw.rectangle((x + 148, y + 12, x + 178, y + 48), fill=(150, 60, 50))
for k, line in enumerate(('Mr. A. Whitlock', 'Box 17', 'Angel Pine, S.A.')):
    draw.text((x + 42, y + 62 + 22 * k), line, font=font(17, 'Inkfree'), fill=(40, 40, 60), anchor='lm')
x, y, w, h = cell('calendar', 704, 736, 192, 224, (236, 232, 220))
draw.rectangle((x, y, x + w - 1, y + 50), fill=(60, 84, 60))
draw.text((x + w / 2, y + 26), 'SEPTEMBER 1992', font=font(19), fill=(240, 236, 220), anchor='mm')
for k in range(30):
    cx, cy = x + 20 + 25 * ((k + 2) % 7), y + 74 + 30 * ((k + 2) // 7)
    draw.text((cx, cy), str(k + 1), font=font(14, 'arial'), fill=(40, 38, 36), anchor='mm')
    if k < 19:
        draw.line((cx - 9, cy + 9, cx + 9, cy - 9), fill=(40, 50, 110), width=2)
x, y, w, h = cell('book', 896, 608, 128, 192, (230, 222, 196))
for k in range(14, 190, 14):
    draw.line((x + 6, y + k, x + w - 6, y + k), fill=(150, 168, 190))
for k, line in enumerate(('21.40  owl', '22.15  owl', '23.05  a knock?', '23.06  no', '01.30  rain')):
    draw.text((x + 12, y + 26 + 28 * k), line, font=font(16, 'Inkfree'), fill=(34, 36, 80), anchor='lm')
x, y, w, h = cell('tag', 896, 800, 128, 64, (244, 238, 180))
words('tag', 'me: here', 28)
x, y, w, h = cell('since', 0, 864, 384, 64, (240, 234, 214))
words('since', 'heard of, 1962 - 1992', 38)
p.texture('fc_sheet', grain(sheet, 4, 4))

# The wall map: the radar map of the game from Mount Chiliad down to the farms in the south.
MAP_LOW, MAP_HIGH = (-3000, -2900), (-800, -700)
wallmap = pictures.state_map(MAP_LOW, MAP_HIGH, (512, 512)).convert('RGB')
paper = np.asarray(wallmap, float) * 0.82 + np.array((230, 214, 170)) * 0.18
p.texture('fc_map', grain(Image.fromarray(paper.clip(0, 255).astype(np.uint8)), 5, 3))


# ---------------------------------------------------------------------------------------------- the building
def cut_building():
    """The painted pane of the window goes, and the door gets an opening."""
    parts = [q.keep([i for i in range(len(q.t)) if q.texture(i) != 'was_scrpyd_shack_win']) for q in building.parts]
    solid = building.collision
    holes = (((-3.95, DOOR[0], F), (-3.45, DOOR[1], F + 2.07)), ((-3.95, WINDOW[0], SILL), (-3.45, WINDOW[1], HEAD)))
    for low, high in holes:
        parts = [cut.part(q, low, high) for q in parts]
        solid = cut.collision(solid, low, high)
    p.change_building(parts, solid)


cut_building()
p.street = p.world((-9.0, -6.2, GROUND))[0]

# ---------------------------------------------------------------------------------------------- the model of our own
kit = sets.Set(p, 'cabin', (0, 0, 0), -90, 41)  # its frame is the frame of the building
m = kit.mesh
for name in (WOOD, STEEL, 'mp_diner_woodwall', 'ab_rug'):
    kit.texture(name)


def box(low, high, texture=WOOD, colour=(255, 255, 255), solid=False, tile=1.0, **more):
    m.box(low, high, texture, colour, tile, solid, **more)


def uv_of(name):
    x, y, w, h = SHEET[name]
    return ((x + 1) / 1024, (y + 1) / 1024, (x + w - 1) / 1024, (y + h - 1) / 1024)


def panel(mesh, name, middle, facing, width, height, lean=0.0):
    """A paper of the sheet, upright, seen from `facing` degrees (0 is +x). lean: how far its top is behind its bottom."""
    a = math.radians(facing)
    out = np.array((math.cos(a), math.sin(a), 0.0))
    right = np.array((-out[1], out[0], 0.0))
    middle = np.asarray(middle, float)
    up = np.array((0, 0, height / 2)) - out * lean / 2
    q = [middle - right * width / 2 - up, middle + right * width / 2 - up, middle + right * width / 2 + up, middle - right * width / 2 + up]
    u0, v0, u1, v1 = uv_of(name)
    mesh.face(q, out, 'fc_sheet', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)


def lying(name, x, y, z, width, depth, turn=0.0):
    """A paper that lies flat, to be read by someone who looks towards `turn` + 90 degrees (turn 0: towards +y)."""
    a = math.radians(turn)
    right, up = np.array((math.cos(a), math.sin(a), 0)) * width / 2, np.array((-math.sin(a), math.cos(a), 0)) * depth / 2
    c = np.array((x, y, z), float)
    u0, v0, u1, v1 = uv_of(name)
    m.face([c - right - up, c + right - up, c + right + up, c - right + up], (0, 0, 1), 'fc_sheet', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


def rod(a, b, radius, texture=STEEL, colour=(255, 255, 255), sides=6, caps=True, end=None, inside=False):
    m.rod(a, b, radius, texture, colour, sides=sides, caps=caps, end_radius=end, inside=inside)


def disc(x, y, z, radius, texture, colour=(255, 255, 255), sides=10):
    m.face([(x + radius * math.cos(k * 2 * math.pi / sides), y + radius * math.sin(k * 2 * math.pi / sides), z) for k in range(sides)],
           (0, 0, 1), texture, colour, 0.6)


def mug(x, y, z, colour, level=0.065):
    m.vessel((x, y, z), 0.09, 0.038, 0.043, level, colour, (72, 46, 30), 'fc_white', 'fc_white', sides=8)
    for dz in (0.028, 0.068):
        rod((x, y + 0.04, z + dz), (x, y + 0.066, z + dz), 0.007, 'fc_white', colour, 4)
    rod((x, y + 0.066, z + 0.028), (x, y + 0.066, z + 0.068), 0.007, 'fc_white', colour, 4)


def table(x, y, w, d, high=0.74, z=F, colour=(176, 132, 92)):
    box((x - w / 2, y - d / 2, z + high - 0.045), (x + w / 2, y + d / 2, z + high), colour=colour)
    for a in (-1, 1):
        for b in (-1, 1):
            cx, cy = x + a * (w / 2 - 0.06), y + b * (d / 2 - 0.06)
            box((cx - 0.03, cy - 0.03, z), (cx + 0.03, cy + 0.03, z + high - 0.045), colour=(128, 94, 64))
    m.solid((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + high))


# ---- floor, ceiling and walls
def wall(axis, at, span, facing, holes=(), colour=(178, 172, 156)):
    """One face of a wall at the coordinate `at` of `axis` (0 is x, 1 is y), seen towards `facing`, with holes (from, to, z from, z to)."""
    side = 1 - axis
    along = sorted({*span} | {h[i] for h in holes for i in (0, 1)})
    up = sorted({F, C} | {h[i] for h in holes for i in (2, 3)})
    normal = np.zeros(3)
    normal[axis] = facing
    for a0, a1 in zip(along, along[1:]):
        for z0, z1 in zip(up, up[1:]):
            if any(h[0] <= (a0 + a1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                continue
            c = np.full((4, 3), at, float)
            c[:, side] = [a0, a1, a1, a0]
            c[:, 2] = [z0, z0, z1, z1]
            m.face(c, normal, 'mp_diner_woodwall', colour, 1.4)


wall(0, WEST, (SOUTH, NORTH), 1, ((*DOOR, F, F + 2.07), (*WINDOW, SILL, HEAD)))
wall(0, EAST, (SOUTH, NORTH), -1)
wall(1, SOUTH, (WEST, EAST), 1)
wall(1, NORTH, (WEST, EAST), -1)
for low, high in (((WEST - 0.1, NORTH, F), (EAST + 0.1, NORTH + 0.1, C)), ((WEST - 0.1, SOUTH - 0.1, F), (EAST + 0.1, SOUTH, C)),
                  ((EAST, SOUTH, F), (EAST + 0.1, NORTH, C)), ((WEST - 0.1, SOUTH, F), (WEST, DOOR[0], C)),
                  ((WEST - 0.1, DOOR[1], F), (WEST, WINDOW[0], C)), ((WEST - 0.1, WINDOW[1], F), (WEST, NORTH, C)),
                  ((WEST - 0.1, WINDOW[0], F), (WEST, WINDOW[1], SILL)), ((WEST - 0.1, DOOR[0], F + 2.07), (WEST, DOOR[1], C))):
    m.solid(low, high)
m.face([(WEST, SOUTH, F), (EAST, SOUTH, F), (EAST, NORTH, F), (WEST, NORTH, F)], (0, 0, 1), WOOD, (112, 100, 92), 1.6)
m.solid((WEST - 0.2, SOUTH, F - 0.12), (EAST, NORTH, F))
m.face([(WEST, SOUTH, C), (EAST, SOUTH, C), (EAST, NORTH, C), (WEST, NORTH, C)], (0, 0, -1), 'mp_diner_woodwall', (128, 122, 114), 1.6)
m.solid((WEST, SOUTH, C), (EAST, NORTH, C + 0.1))
for x in (-2.0, 0.0, 2.0):
    box((x - 0.08, SOUTH, C - 0.14), (x + 0.08, NORTH, C), colour=(86, 66, 50), skip='Z')

# The door, with the faces inside its opening through the two walls.
y0, y1, top = DOOR[0], DOOR[1], F + 2.07
for y, way in ((y0, 1), (y1, -1)):
    m.face([(OUTER, y, F), (WEST, y, F), (WEST, y, top), (OUTER, y, top)], (0, way, 0), WOOD, (120, 90, 64))
m.face([(OUTER, y0, top), (WEST, y0, top), (WEST, y1, top), (OUTER, y1, top)], (0, 0, -1), WOOD, (120, 90, 64))
box((OUTER, DOOR[0], F - 0.1), (WEST, DOOR[1], F + 0.004), colour=(150, 142, 132), solid=True)  # the threshold
p.door('dark', (-3.68, DOOR[0] - 0.03, F), 90)
p.opening((OUTER, DOOR[0], F), (WEST, DOOR[1], F + 2.07), axis=0)
for y in (DOOR[0] - 0.05, DOOR[1] + 0.05):
    box((WEST - 0.005, y - 0.05, F), (WEST + 0.025, y + 0.05, F + 2.17), colour=(120, 88, 60))
box((WEST - 0.005, DOOR[0], F + 2.07), (WEST + 0.025, DOOR[1], F + 2.17), colour=(120, 88, 60))

# ---- the north wall: the map, the desk with the tapes, the stove
MAP_X, MAP_Z, MAP_SIZE = -0.2, F + 1.80, 1.30
half = MAP_SIZE / 2
box((MAP_X - half - 0.05, NORTH - 0.02, MAP_Z - half - 0.05), (MAP_X + half + 0.05, NORTH, MAP_Z + half + 0.05), colour=(110, 80, 54))
m.face([(MAP_X - half, NORTH - 0.025, MAP_Z - half), (MAP_X + half, NORTH - 0.025, MAP_Z - half),
        (MAP_X + half, NORTH - 0.025, MAP_Z + half), (MAP_X - half, NORTH - 0.025, MAP_Z + half)],
       (0, -1, 0), 'fc_map', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)


def on_wall(x, y):
    """Where a point of the world is on the wall map: (x, z) in the room."""
    share = [(v - low) / (high - low) for v, low, high in zip((x, y), MAP_LOW, MAP_HIGH)]
    return MAP_X - half + share[0] * MAP_SIZE, MAP_Z - half + share[1] * MAP_SIZE


HOME = on_wall(-1888.8, -1604.1)
PINS = [on_wall(x, y) for x, y in ((-2790, -1500), (-2350, -1450), (-2450, -1950), (-2550, -2450), (-1500, -2250), (-1150, -1600),
                                    (-1250, -1150), (-2100, -1150), (-1650, -2650))]
for i, (x, z) in enumerate(PINS + [HOME]):
    colour = (40, 40, 44) if i == len(PINS) else ((190, 40, 36), (44, 84, 170), (222, 180, 40))[i % 3]
    rod((x, NORTH - 0.025, z), (x, NORTH - 0.055, z), 0.004, STEEL, (200, 200, 200), 4, caps=False)
    rod((x, NORTH - 0.05, z), (x, NORTH - 0.072, z), 0.018, 'fc_white', colour, 6)
for x, z in PINS:  # threads from home to every place where somebody saw something
    rod((HOME[0], NORTH - 0.048, HOME[1]), (x, NORTH - 0.048, z), 0.0028, 'fc_white', (168, 30, 30), 3, caps=False)
panel(m, 'tag', (HOME[0] + 0.12, NORTH - 0.08, HOME[1] - 0.07), 270, 0.17, 0.085)
panel(m, 'since', (MAP_X, NORTH - 0.03, MAP_Z - half - 0.11), 270, 0.6, 0.1)

# The desk with the reel recorder.
D = NORTH + 1.10  # how far the desk and its things are from their places at y = -1.10
DESK_Y = D - 1.42
table(-0.3, DESK_Y, 1.7, 0.66)
m.solid((-1.05, DESK_Y - 0.25, F + 0.74), (0.5, NORTH, F + 1.12))  # the things on the desk
TOP = F + 0.74
box((-1.02, D - 1.62, TOP), (-0.54, D - 1.24, TOP + 0.13), STEEL, (96, 100, 96))
box((-1.0, D - 1.63, TOP + 0.015), (-0.56, D - 1.62, TOP + 0.075), STEEL, (190, 190, 184))
for k in range(4):
    rod((-0.92 + 0.09 * k, D - 1.63, TOP + 0.045), (-0.92 + 0.09 * k, D - 1.655, TOP + 0.045), 0.018, STEEL, (50, 50, 52), 6)
for x in (-0.9, -0.66):
    rod((x, D - 1.4, TOP + 0.13), (x, D - 1.4, TOP + 0.145), 0.105, STEEL, (200, 200, 205), 12)
    rod((x, D - 1.4, TOP + 0.145), (x, D - 1.4, TOP + 0.15), 0.062, 'fc_white', (110, 66, 40), 10)
    rod((x, D - 1.4, TOP + 0.15), (x, D - 1.4, TOP + 0.168), 0.018, STEEL, (60, 60, 60), 5)
    for k in range(3):
        a = k * 2 * math.pi / 3 + x
        rod((x, D - 1.4, TOP + 0.151), (x + 0.058 * math.cos(a), D - 1.4 + 0.058 * math.sin(a), TOP + 0.151), 0.008, STEEL, (210, 210, 214), 3)
for x in (-0.42, -0.26):  # the headphones, lying on the desk
    rod((x, D - 1.56, TOP), (x, D - 1.56, TOP + 0.045), 0.045, 'fc_white', (40, 38, 36), 8)
arc = [(-0.34 - 0.08 * math.cos(k * math.pi / 6), D - 1.56 + 0.11 * math.sin(k * math.pi / 6), TOP + 0.035) for k in range(7)]
for a, b in zip(arc, arc[1:]):
    rod(a, b, 0.008, STEEL, (60, 60, 62), 4)
lying('book', -0.05, D - 1.56, TOP + 0.004, 0.22, 0.31, 6)
rod((0.02, D - 1.62, TOP + 0.012), (0.15, D - 1.5, TOP + 0.012), 0.005, 'fc_white', (214, 170, 40), 4)
m.vessel((0.14, D - 1.28, TOP), 0.11, 0.038, 0.042, 0.02, (70, 100, 80), (50, 50, 50), 'fc_white', sides=8)
for k, c in enumerate(((214, 170, 40), (160, 40, 40), (40, 60, 120))):
    rod((0.135 + 0.008 * k, D - 1.28, TOP + 0.03), (0.11 + 0.03 * k, D - 1.27, TOP + 0.19), 0.006, 'fc_white', c, 4)
for k in range(3):  # tapes that he has not listened to again yet
    box((0.27, D - 1.4, TOP + 0.038 * k), (0.47, D - 1.2, TOP + 0.038 * k + 0.034), 'fc_canvas', (190 - 25 * k, 168 - 20 * k, 130))
# A desk lamp with a green shade.
rod((0.42, D - 1.55, TOP), (0.42, D - 1.55, TOP + 0.025), 0.07, STEEL, (60, 90, 70), 8)
rod((0.42, D - 1.55, TOP + 0.02), (0.47, D - 1.47, TOP + 0.27), 0.009, STEEL, (60, 90, 70), 4)
rod((0.47, D - 1.47, TOP + 0.27), (0.34, D - 1.55, TOP + 0.33), 0.009, STEEL, (60, 90, 70), 4)
rod((0.33, D - 1.56, TOP + 0.34), (0.29, D - 1.59, TOP + 0.24), 0.03, STEEL, (70, 108, 82), 8, caps=False, end=0.085, inside=True)

# The shelf with the tapes, on a cupboard.
box((WEST, NORTH - 0.34, F), (-1.62, NORTH, F + 0.84), colour=(140, 102, 70))
m.solid((WEST, NORTH - 0.34, F), (-1.6, NORTH, F + 2.2))
for k in range(3):
    x = WEST + 0.03 + 0.64 * k
    box((x, NORTH - 0.355, F + 0.07), (x + 0.6, NORTH - 0.34, F + 0.78), colour=(166, 124, 86), skip='Y')
    rod((x + 0.52, NORTH - 0.355, F + 0.48), (x + 0.52, NORTH - 0.375, F + 0.48), 0.016, STEEL, (90, 80, 60), 5)
box((WEST, NORTH - 0.36, F + 0.84), (-1.6, NORTH, F + 0.88), colour=(178, 134, 90))
tape = 0
for level, z in enumerate((F + 0.88, F + 1.36, F + 1.84)):
    if level:
        box((WEST, NORTH - 0.26, z - 0.03), (-1.62, NORTH, z), colour=(140, 102, 70))
    x = WEST + 0.06
    k = 0
    while x < -1.9:
        if k in (1, 4):  # a box that faces the room with its label
            box((x, NORTH - 0.2, z), (x + 0.36, NORTH - 0.13, z + 0.3), 'fc_canvas', (176, 150, 116))
            panel(m, 'tape%d' % tape, (x + 0.18, NORTH - 0.205, z + 0.16), 270, 0.34, 0.064)
            tape += 1
            x += 0.39
        else:
            shade = rnd.choice(((168, 70, 52), (60, 84, 110), (176, 150, 116), (92, 104, 70)))
            box((x, NORTH - 0.23, z), (x + 0.05, NORTH - 0.03, z + rnd.uniform(0.27, 0.31)), 'fc_canvas', shade)
            x += 0.058
        k += 1
    if level == 0:
        for q in range(2):
            rod((-1.76, NORTH - 0.17, z + 0.012 + 0.026 * q), (-1.76, NORTH - 0.17, z + 0.034 + 0.026 * q), 0.1, STEEL, (190, 190, 196), 10)
for x in (WEST + 0.02, -1.63):
    box((x - 0.018, NORTH - 0.26, F + 0.88), (x + 0.018, NORTH, F + 2.2), colour=(140, 102, 70))

# The stove, its pipe, the coffee pot, the wood and the mugs.
SX, SY = 2.25, -1.74
for dx in (-0.14, 0.14):
    for dy in (-0.14, 0.14):
        box((SX + dx - 0.022, SY + dy - 0.022, F), (SX + dx + 0.022, SY + dy + 0.022, F + 0.18), STEEL, (44, 42, 40))
for (z0, r0), (z1, r1) in zip(((0.16, 0.18), (0.3, 0.27), (0.62, 0.27)), ((0.3, 0.27), (0.62, 0.27), (0.76, 0.18))):
    rod((SX, SY, F + z0), (SX, SY, F + z1), r0, STEEL, (56, 52, 50), 10, caps=False, end=r1)
disc(SX, SY, F + 0.16, 0.18, STEEL, (40, 38, 36))
disc(SX, SY, F + 0.76, 0.2, STEEL, (66, 62, 58))
box((SX - 0.1, SY - 0.29, F + 0.34), (SX + 0.1, SY - 0.26, F + 0.54), STEEL, (84, 70, 62))
for k in range(3):
    box((SX - 0.07, SY - 0.296, F + 0.39 + 0.045 * k), (SX + 0.07, SY - 0.29, F + 0.405 + 0.045 * k), 'fc_white', (255, 140, 40))
rod((SX, SY + 0.05, F + 0.76), (SX, SY + 0.05, C), 0.065, STEEL, (52, 48, 46), 8, caps=False)
rod((SX - 0.07, SY - 0.07, F + 0.76), (SX - 0.07, SY - 0.07, F + 0.93), 0.075, STEEL, (70, 100, 150), 10, caps=False, end=0.055)
disc(SX - 0.07, SY - 0.07, F + 0.93, 0.055, STEEL, (60, 86, 130))
rod((SX - 0.07, SY - 0.07, F + 0.93), (SX - 0.07, SY - 0.07, F + 0.96), 0.014, STEEL, (30, 30, 30), 5)
rod((SX - 0.13, SY - 0.09, F + 0.84), (SX - 0.2, SY - 0.12, F + 0.92), 0.016, STEEL, (70, 100, 150), 5)
m.solid((SX - 0.3, SY - 0.3, F), (SX + 0.3, SY + 0.3, F + 0.95))
box((2.56, -2.14, F), (2.78, -1.72, F + 0.04), colour=(110, 84, 60))
for k in range(5):
    y = -2.07 + 0.11 * (k % 3) + 0.05 * (k // 3)
    rod((2.57, y, F + 0.1 + 0.1 * (k // 3)), (2.77, y, F + 0.1 + 0.1 * (k // 3)), 0.055, WOOD, (150, 118, 84), 6)
m.solid((2.55, -2.14, F), (2.8, -1.72, F + 0.3))
box((0.75, NORTH - 0.14, F + 1.3), (1.65, NORTH, F + 1.33), colour=(140, 102, 70))
mug(0.95, NORTH - 0.08, F + 1.33, (206, 188, 150), 0.01)
mug(1.2, NORTH - 0.08, F + 1.33, (90, 120, 140), 0.01)
rod((1.48, NORTH - 0.08, F + 1.33), (1.48, NORTH - 0.08, F + 1.49), 0.055, 'fc_white', (150, 44, 36), 8)
disc(1.48, NORTH - 0.08, F + 1.491, 0.056, STEEL, (190, 190, 190), 8)
panel(m, 'calendar', (1.2, NORTH - 0.012, F + 1.8), 270, 0.36, 0.42)

# ---- the east wall: the casts
SHELF_Y = (-5.95, -2.25)
LEVELS = (F + 0.70, F + 1.28, F + 1.86)
for z in LEVELS:
    box((EAST - 0.30, SHELF_Y[0], z - 0.035), (EAST, SHELF_Y[1], z), colour=(150, 112, 74))
for y in (SHELF_Y[0] - 0.02, (SHELF_Y[0] + SHELF_Y[1]) / 2, SHELF_Y[1] + 0.02):
    box((EAST - 0.05, y - 0.025, F), (EAST, y + 0.025, F + 2.35), colour=(120, 90, 62))
m.solid((EAST - 0.30, SHELF_Y[0], F), (EAST, SHELF_Y[1], F + 2.35))
# Under the lowest shelf: boxes of plaster and of casts that did not come out.
for k, y in enumerate((-5.6, -4.7, -3.3, -2.6)):
    high = 0.34 + 0.05 * (k % 2)
    box((EAST - 0.28, y - 0.25, F), (EAST - 0.02, y + 0.25, F + high), 'fc_canvas', (156 - 8 * k, 120 - 6 * k, 84))
    box((EAST - 0.285, y - 0.04, F), (EAST - 0.02, y + 0.04, F + high + 0.003), 'fc_canvas', (200, 178, 130), skip='z')

PRINT = (128, 112, 92)


def oval(a, b, ra, rb, turn=0.0, sides=9):
    t = math.radians(turn)
    return [(a + ra * math.cos(k * 2 * math.pi / sides) * math.cos(t) - rb * math.sin(k * 2 * math.pi / sides) * math.sin(t),
             b + ra * math.cos(k * 2 * math.pi / sides) * math.sin(t) + rb * math.sin(k * 2 * math.pi / sides) * math.cos(t)) for k in range(sides)]


def prints(kind):
    """The hollows of one print as polygons (a to the right, b up the slab) on a slab of 0.28 x 0.38."""
    if kind == 'bear':
        return [oval(0, 0.14, 0.092, 0.062)] + [oval(a, b, 0.019, 0.024) for a, b in ((-0.085, 0.215), (-0.047, 0.248), (-0.004, 0.258), (0.04, 0.25), (0.08, 0.225))] \
            + [oval(a * 1.06, b + 0.043, 0.005, 0.015, sides=5) for a, b in ((-0.085, 0.215), (-0.047, 0.248), (-0.004, 0.258), (0.04, 0.25), (0.08, 0.225))]
    if kind == 'boot':
        sole = [oval(0, 0.235, 0.062, 0.095), oval(0.004, 0.083, 0.048, 0.048)]
        return sole
    if kind == 'cow':
        return [[(s * a, b) for a, b in ((0.008, 0.09), (0.05, 0.09), (0.08, 0.14), (0.076, 0.21), (0.045, 0.27), (0.012, 0.29), (0.03, 0.2), (0.008, 0.14))]
                for s in (-1, 1)]
    if kind == 'elk':
        return [[(s * a, b) for a, b in ((0.008, 0.07), (0.045, 0.085), (0.055, 0.16), (0.032, 0.25), (0.006, 0.315), (0.014, 0.2))] for s in (-1, 1)] \
            + [oval(s * 0.05, 0.045, 0.014, 0.014) for s in (-1, 1)]
    if kind == 'dog':
        return [oval(0, 0.14, 0.055, 0.045)] + [oval(a, b, 0.022, 0.03, t) for a, b, t in ((-0.072, 0.2, 25), (-0.027, 0.243, 8), (0.027, 0.243, -8), (0.072, 0.2, -25))]
    if kind == 'paw':  # two small hands
        out = []
        for cx, cy in ((-0.055, 0.1), (0.05, 0.22)):
            out.append(oval(cx, cy, 0.028, 0.025))
            out += [oval(cx + 0.047 * math.sin(math.radians(t)), cy + 0.047 * math.cos(math.radians(t)), 0.006, 0.024, -t, 6) for t in (-70, -35, 0, 35, 70)]
        return out
    # A long bare foot with five toes.
    sole = [(-0.04, 0.03), (0.0, 0.018), (0.042, 0.035), (0.048, 0.09), (0.042, 0.15), (0.072, 0.23), (0.07, 0.268), (0.02, 0.282),
            (-0.066, 0.262), (-0.082, 0.228), (-0.064, 0.17), (-0.048, 0.1)]
    return [sole] + [oval(a, b, r, r * 1.2, 0, 7) for a, b, r in ((-0.066, 0.308, 0.028), (-0.022, 0.32, 0.018), (0.012, 0.318, 0.016),
                                                                    (0.043, 0.308, 0.014), (0.07, 0.293, 0.013))]


def cast(kind, y, z, lean=0.2):
    """A plaster cast that leans against the east wall, standing on a shelf at height z, seen from the room."""
    up = np.array((math.sin(lean), 0.0, math.cos(lean)))
    right = np.array((0.0, -1.0, 0.0))  # to the right of someone who looks east
    out = np.array((-math.cos(lean), 0.0, math.sin(lean)))
    base = np.array((EAST - 0.135, y, z + 0.008))

    def at(a, b, d=0.0):
        return base + right * a + up * b + out * d

    edge = [(-0.11, 0.0), (0.1, 0.004), (0.14, 0.06), (0.135, 0.31), (0.09, 0.375), (-0.08, 0.385), (-0.14, 0.33), (-0.138, 0.05)]
    edge = [(a * rnd.uniform(0.94, 1.03), b * rnd.uniform(0.97, 1.02)) for a, b in edge]
    shade = rnd.choice(((255, 255, 255), (240, 232, 214), (232, 224, 204)))
    m.face([at(a, b, 0.03) for a, b in edge], out, 'fc_plaster', shade, 0.5, light=1.0)
    for (a0, b0), (a1, b1) in zip(edge, edge[1:] + edge[:1]):
        normal = right * (b1 - b0) - up * (a1 - a0)
        m.face([at(a0, b0), at(a1, b1), at(a1, b1, 0.03), at(a0, b0, 0.03)], normal, 'fc_plaster', (214, 204, 184), 0.5)
    for shape in prints(kind):
        m.face([at(a, b, 0.033) for a, b in shape], out, 'fc_plaster', PRINT, 0.5, light=1.0)
    if kind == 'boot':  # the tread, which stands up in the hollow
        for b, half_width in ((0.065, 0.035), (0.09, 0.04), (0.19, 0.048), (0.22, 0.055), (0.25, 0.055), (0.28, 0.045)):
            m.face([at(-half_width, b, 0.036), at(0, b + 0.012, 0.036), at(half_width, b, 0.036), at(half_width, b + 0.009, 0.036),
                    at(0, b + 0.021, 0.036), at(-half_width, b + 0.009, 0.036)], out, 'fc_plaster', (206, 196, 174), 0.5, light=1.0)


for i, (kind, _) in enumerate(CASTS):
    level, slot = i // 4, i % 4
    y = SHELF_Y[1] - 0.45 - slot * 0.92
    cast(kind, y, LEVELS[level])
    panel(m, 'card%d' % i, (EAST - 0.304, y, LEVELS[level] - 0.042), 180, 0.26, 0.066)

# ---- the south wall: the letters, the jars with hairs, the photographs, the hammock
box((-2.55, SOUTH, F), (-0.35, SOUTH + 0.46, F + 0.76), colour=(132, 96, 66), solid=True)
box((-2.6, SOUTH, F + 0.76), (-0.3, SOUTH + 0.5, F + 0.8), colour=(176, 132, 92))
for k in range(4):
    x = -2.52 + 0.54 * k
    box((x, SOUTH + 0.46, F + 0.08), (x + 0.5, SOUTH + 0.475, F + 0.7), colour=(160, 120, 84), skip='y')
    rod((x + 0.25, SOUTH + 0.475, F + 0.55), (x + 0.25, SOUTH + 0.5, F + 0.55), 0.018, STEEL, (90, 80, 60), 5)
for i, (x, count) in enumerate(((-2.2, 7), (-1.45, 2), (-0.7, 11))):
    z = F + 0.8
    box((x - 0.3, SOUTH + 0.06, z), (x + 0.3, SOUTH + 0.44, z + 0.012), colour=(110, 80, 54))
    for low, high in (((x - 0.3, SOUTH + 0.06), (x - 0.28, SOUTH + 0.44)), ((x + 0.28, SOUTH + 0.06), (x + 0.3, SOUTH + 0.44)),
                      ((x - 0.28, SOUTH + 0.06), (x + 0.28, SOUTH + 0.08)), ((x - 0.28, SOUTH + 0.42), (x + 0.28, SOUTH + 0.44))):
        box((*low, z + 0.012), (*high, z + 0.075), colour=(150, 112, 74))
    for k in range(count):
        lying('envelope', x + rnd.uniform(-0.04, 0.04), SOUTH + 0.25 + rnd.uniform(-0.03, 0.03), z + 0.016 + 0.006 * k, 0.24, 0.16,
              180 + rnd.uniform(-9, 9))
    panel(m, 'tray%d' % i, (x, SOUTH + 0.446, z + 0.04), 90, 0.34, 0.075)

# Jars with one tuft of hair each, on a shelf of their own.
glass = sets.Set(p, 'jars', (0, 0, 0), -90, 2)
g = glass.mesh
sets.glass(p)
box((-2.55, SOUTH, F + 1.34), (-0.35, SOUTH + 0.2, F + 1.37), colour=(150, 112, 74))
for x in (-2.4, -0.5):
    box((x - 0.015, SOUTH, F + 1.18), (x + 0.015, SOUTH + 0.14, F + 1.34), colour=(120, 90, 62))
for i, hair in enumerate(((66, 40, 22), (34, 24, 18), (78, 70, 64), (168, 108, 36), (100, 40, 22))):
    x, y, z = -2.3 + 0.45 * i, SOUTH + 0.11, F + 1.37
    ring = [(x + 0.07 * math.cos(k * math.pi / 4), y + 0.07 * math.sin(k * math.pi / 4)) for k in range(9)]
    for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
        normal = np.array(((x0 + x1) / 2 - x, (y0 + y1) / 2 - y, 0.0))
        for way in (normal, -normal):
            g.face([(x0, y0, z), (x1, y1, z), (x1, y1, z + 0.18), (x0, y0, z + 0.18)], way, sets.CLEAR_GLASS)
    rod((x, y, z + 0.18), (x, y, z + 0.205), 0.074, STEEL, (150, 140, 110), 8)
    for k in range(14):
        a, b = rnd.uniform(0, 6.3), rnd.uniform(0.01, 0.05)
        rod((x, y, z + 0.012), (x + b * math.cos(a), y + b * math.sin(a), z + rnd.uniform(0.07, 0.15)), 0.004, 'fc_canvas', hair, 3, caps=False)
    panel(m, 'jar%d' % i, (x, y + 0.074, z + 0.055), 90, 0.105, 0.052)

# Photographs of trees, pinned on the wall over the hammock.
for i, (x, z) in enumerate(((2.35, F + 1.98), (1.72, F + 1.92), (1.05, F + 2.02), (2.12, F + 1.5), (1.42, F + 1.46), (0.42, F + 1.7))):
    panel(m, 'photo%d' % i, (x, SOUTH + 0.008 + 0.001 * i, z), 90, 0.52, 0.39)
    rod((x, SOUTH + 0.01, z + 0.17), (x, SOUTH + 0.025, z + 0.17), 0.012, 'fc_white', (190, 40, 36), 5)

# The hammock, from a post to a hook in the east wall.
HY = -6.86
box((-0.22, HY - 0.06, F), (-0.1, HY + 0.06, C), colour=(104, 78, 56), solid=True)
spine = [(0.26 + 1.98 * k / 8, F + 0.52 + 0.34 * ((k - 4) / 4) ** 2) for k in range(9)]
for k, ((x0, z0), (x1, z1)) in enumerate(zip(spine, spine[1:])):
    w0, w1 = (0.2 + 0.14 * math.sin(math.pi * q / 8) for q in (k, k + 1))
    colour = ((176, 78, 56), (222, 204, 160), (84, 108, 96), (222, 204, 160))[k % 4]
    for side in (-1, 1):
        q = [(x0, HY, z0 - 0.03), (x1, HY, z1 - 0.03), (x1, HY + side * w1, z1 + 0.09), (x0, HY + side * w0, z0 + 0.09)]
        for way in ((0, -side * 0.4, 1), (0, side * 0.4, -1)):
            m.face(q, way, 'fc_canvas', colour, 0.8)
for x, end, z in ((spine[0][0], -0.11, spine[0][1]), (spine[-1][0], EAST - 0.01, spine[-1][1])):
    for side in (-0.2, -0.07, 0.07, 0.2):
        rod((x, HY + side, z + 0.09 * abs(side) / 0.2 - 0.02), (end, HY, F + 1.18), 0.006, 'fc_white', (206, 190, 150), 3, caps=False)
box((1.7, HY - 0.15, F + 0.6), (2.02, HY + 0.15, F + 0.68), 'fc_white', (210, 204, 190))  # his pillow
m.solid((0.2, HY - 0.3, F + 0.3), (2.3, HY + 0.3, F + 0.95))

# ---- the southwest corner: the tools of his trade, and his hat
for k, (dx, dy) in enumerate(((0.0, 0.0), (0.16, 0.03))):
    foot, top = np.array((-3.42 + dx, -7.05 + dy, F)), np.array((-3.55 + dx * 0.4, -7.36, F + 2.05))
    for q in range(8):
        rod(tuple(foot + (top - foot) * q / 8), tuple(foot + (top - foot) * (q + 1) / 8), 0.016, 'fc_white',
            (196, 40, 34) if q % 2 == k else (236, 234, 224), 5, caps=q in (0, 7))
TX, TY = -2.92, -7.06
for a in (90, 210, 330):
    c = math.radians(a)
    rod((TX + 0.24 * math.cos(c), TY + 0.24 * math.sin(c), F), (TX, TY, F + 1.12), 0.018, WOOD, (196, 150, 90), 5)
rod((TX, TY, F + 1.1), (TX, TY, F + 1.15), 0.09, STEEL, (90, 90, 96), 8)
box((TX - 0.06, TY - 0.05, F + 1.15), (TX + 0.06, TY + 0.05, F + 1.27), STEEL, (200, 176, 70))
rod((TX - 0.13, TY, F + 1.3), (TX + 0.13, TY, F + 1.3), 0.035, STEEL, (60, 60, 66), 8)
m.solid((TX - 0.22, TY - 0.22, F), (TX + 0.22, TY + 0.22, F + 1.3))
m.solid((WEST, SOUTH, F), (-3.25, -6.95, F + 1.8))
rod((WEST, -5.42, F + 1.72), (WEST + 0.09, -5.42, F + 1.74), 0.012, WOOD, (120, 90, 62), 5)
rod((WEST + 0.05, -5.42, F + 1.69), (WEST + 0.075, -5.42, F + 1.7), 0.17, 'fc_canvas', (140, 116, 80), 10)
rod((WEST + 0.075, -5.42, F + 1.7), (WEST + 0.16, -5.42, F + 1.71), 0.09, 'fc_canvas', (140, 116, 80), 10, end=0.072)
rod((WEST + 0.078, -5.42, F + 1.7), (WEST + 0.1, -5.42, F + 1.703), 0.094, 'fc_white', (70, 50, 36), 10, caps=False)

# ---- the telescope at the window
TUBE_X, TUBE_Y = -2.82, -3.55
low, high = np.array((-2.5, TUBE_Y, F + 1.40)), np.array((-3.34, TUBE_Y - 0.1, F + 1.62))
rod(tuple(low), tuple(low + (high - low) * 0.66), 0.045, STEEL, (196, 150, 70), 10)
rod(tuple(low + (high - low) * 0.66), tuple(high), 0.06, STEEL, (196, 150, 70), 10)
rod(tuple(low - (high - low) * 0.09), tuple(low), 0.022, STEEL, (50, 50, 52), 8)
middle = low + (high - low) * 0.42
for a in (20, 140, 260):
    c = math.radians(a)
    rod((middle[0] + 0.3 * math.cos(c), middle[1] + 0.3 * math.sin(c), F), (middle[0], middle[1], middle[2] - 0.06), 0.018, WOOD, (150, 112, 74), 5)
rod((middle[0], middle[1], middle[2] - 0.09), (middle[0], middle[1], middle[2] - 0.02), 0.035, STEEL, (60, 60, 62), 6)
m.solid((middle[0] - 0.28, middle[1] - 0.28, F), (middle[0] + 0.28, middle[1] + 0.28, F + 1.5))

# ---- the northwest corner: where he mixes plaster
m.vessel((-3.25, -2.1, F), 0.3, 0.14, 0.17, 0.2, (150, 154, 160), (232, 228, 214), STEEL, 'fc_plaster', sides=12)
rod((-3.2, -2.08, F + 0.2), (-3.06, -1.99, F + 0.45), 0.012, WOOD, (176, 132, 92), 5)
m.solid((-3.44, -2.29, F), (-3.06, -1.91, F + 0.3))
LEATHER, SOLE, LACE = (150, 92, 52), (60, 44, 34), (214, 190, 140)
for y in (-2.62, -2.4):  # his boots, which made two of the casts
    box((-3.47, y - 0.072, F), (-3.14, y + 0.072, F + 0.025), 'fc_canvas', SOLE)
    box((-3.45, y - 0.058, F + 0.025), (-3.25, y + 0.058, F + 0.11), 'fc_canvas', LEATHER)
    rod((-3.25, y, F + 0.025), (-3.25, y, F + 0.085), 0.058, 'fc_canvas', LEATHER, 8)  # the round toe
    # the shaft, open at the top: a wider cuff, and the dark inside
    ring = [np.array((math.cos(k * math.pi / 4), math.sin(k * math.pi / 4), 0.0)) for k in range(9)]
    for a, b in zip(ring, ring[1:]):
        at = np.array((-3.38, y, F))
        for r0, z0, r1, z1, colour, way in ((0.055, 0.11, 0.06, 0.26, LEATHER, 1), (0.072, 0.26, 0.072, 0.30, SOLE, 1),
                                            (0.06, 0.26, 0.072, 0.26, SOLE, 0), (0.072, 0.30, 0.058, 0.30, LACE, 2),
                                            (0.058, 0.13, 0.058, 0.30, (14, 8, 4), -1)):
            out = (a + b) * way if way in (1, -1) else np.array((0.0, 0, -1 if way == 0 else 1))
            m.face([at + a * r0 + (0, 0, z0), at + b * r0 + (0, 0, z0), at + b * r1 + (0, 0, z1), at + a * r1 + (0, 0, z1)], out, 'fc_canvas', colour, 0.5)
    disc(-3.38, y, F + 0.13, 0.058, 'fc_canvas', (8, 4, 2), 8)
    for k in range(3):  # the laces over the front of the shaft
        box((-3.325, y - 0.026, F + 0.14 + 0.038 * k), (-3.315, y + 0.026, F + 0.152 + 0.038 * k), 'fc_canvas', LACE, skip='x')

# ---- the table in the middle, where a visitor reads letters
TX, TY = 0.0, -4.1
m.face([(-1.25, -5.1, F + 0.012), (1.25, -5.1, F + 0.012), (1.25, -3.2, F + 0.012), (-1.25, -3.2, F + 0.012)], (0, 0, 1), sets.RUG, fit=True)
table(TX, TY, 0.7, 0.6)
lying('letter', TX - 0.2, TY - 0.02, F + 0.744, 0.21, 0.28, -82)
lying('envelope', TX + 0.18, TY + 0.17, F + 0.743, 0.22, 0.15, 24)
lying('envelope', TX + 0.22, TY + 0.14, F + 0.747, 0.22, 0.15, -8)
mug(TX + 0.24, TY - 0.2, F + 0.74, (206, 188, 150))
for k in range(10):
    a, b = k * math.pi / 5, (k + 1) * math.pi / 5
    rod((TX + 0.01 + 0.055 * math.cos(a), TY - 0.16 + 0.055 * math.sin(a), F + 0.752),
        (TX + 0.01 + 0.055 * math.cos(b), TY - 0.16 + 0.055 * math.sin(b), F + 0.752), 0.008, STEEL, (190, 160, 90), 4)
rod((TX + 0.06, TY - 0.19, F + 0.752), (TX + 0.14, TY - 0.25, F + 0.752), 0.012, 'fc_white', (50, 36, 28), 5)


def lantern(x, y, z):
    rod((x, y, z + 0.34), (x, y, C), 0.006, STEEL, (60, 60, 60), 4, caps=False)
    rod((x, y, z), (x, y, z + 0.07), 0.09, STEEL, (90, 110, 90), 8)
    rod((x, y, z + 0.07), (x, y, z + 0.24), 0.055, 'fc_white', (255, 226, 140), 8, caps=False, end=0.04)
    rod((x, y, z + 0.24), (x, y, z + 0.34), 0.1, STEEL, (90, 110, 90), 8, end=0.02)


lantern(TX, TY, F + 1.98)

m.make()
g.make(glass=True)
window = sets.window(p, (WEST, (WINDOW[0] + WINDOW[1]) / 2, F), 0, width=WINDOW[1] - WINDOW[0], sill=SILL - F, height=HEAD - SILL,
                     wall=WEST - OUTER, panes=3, frame=(120, 100, 76), drapes=None, seed=3)

# ---------------------------------------------------------------------------------------------- the porch
porch = sets.Set(p, 'porch', (0, 0, 0), -90, 9)
kit, m = porch, porch.mesh
kit.texture(WOOD)
kit.texture(STEEL)
BOARDS = (150, 142, 132)
TIMBER = (118, 110, 100)
EDGE, SOUTH_END, NORTH_END = -5.65, -7.35, -1.55
for k in range(12):
    y = SOUTH_END + k * (NORTH_END - SOUTH_END) / 12
    box((EDGE, y + 0.006, F - 0.05), (OUTER, y + (NORTH_END - SOUTH_END) / 12 - 0.006, F), texture=WOOD, colour=BOARDS)
m.solid((EDGE, SOUTH_END, F - 0.14), (OUTER, NORTH_END, F))
box((EDGE, SOUTH_END, F - 0.22), (EDGE + 0.06, NORTH_END, F - 0.05), texture=WOOD, colour=TIMBER)
for y in (SOUTH_END + 0.06, -5.45, -3.5, NORTH_END - 0.06):
    for x in (EDGE + 0.08, OUTER - 0.30):
        box((x - 0.06, y - 0.06, GROUND - 0.66), (x + 0.06, y + 0.06, F - 0.05), texture=WOOD, colour=TIMBER, solid=True)  # down into the slope
# The roof over the porch.
ROOF_HIGH, ROOF_LOW = F + 2.98, F + 2.34
q = [(EDGE - 0.15, SOUTH_END - 0.1, ROOF_LOW), (OUTER, SOUTH_END - 0.1, ROOF_HIGH), (OUTER, NORTH_END + 0.1, ROOF_HIGH),
     (EDGE - 0.15, NORTH_END + 0.1, ROOF_LOW)]
m.face(q, (-0.2, 0, 1), 'fc_roof', (255, 255, 255), 2.0)
m.face([(x, y, z - 0.03) for x, y, z in q], (0.2, 0, -1), WOOD, TIMBER, 1.2)
box((EDGE - 0.02, SOUTH_END, ROOF_LOW - 0.1), (EDGE + 0.1, NORTH_END, ROOF_LOW), texture=WOOD, colour=TIMBER)
for y in (SOUTH_END + 0.06, -5.45, NORTH_END - 0.06):
    box((EDGE + 0.01, y - 0.055, F), (EDGE + 0.12, y + 0.055, ROOF_LOW - 0.02), texture=WOOD, colour=TIMBER, solid=True)


def rail(x0, y0, x1, y1):
    a, b = np.array((x0, y0, 0.0)), np.array((x1, y1, 0.0))
    length = np.linalg.norm(b - a)
    low, high = np.minimum(a, b) - (0.03, 0.03, 0), np.maximum(a, b) + (0.03, 0.03, 0)
    for z0, z1 in ((0.88, 0.94), (0.45, 0.5)):
        box((low[0], low[1], F + z0), (high[0], high[1], F + z1), texture=WOOD, colour=BOARDS)
    for t in np.linspace(0, 1, int(length / 0.9) + 2):
        at = a + (b - a) * t
        box((at[0] - 0.035, at[1] - 0.035, F), (at[0] + 0.035, at[1] + 0.035, F + 0.9), texture=WOOD, colour=TIMBER)
    m.solid((low[0], low[1], F), (high[0], high[1], F + 0.95))


rail(EDGE + 0.05, -5.42, EDGE + 0.05, NORTH_END + 0.04)
rail(EDGE + 0.05, NORTH_END + 0.04, OUTER - 0.05, NORTH_END + 0.04)
rail(EDGE + 0.05, SOUTH_END + 0.04, OUTER - 0.05, SOUTH_END + 0.04)

# The stairs to the yard, before the door.
STEPS, RUN = 8, 0.25
STAIR = (-6.85, -5.55)
rise = (F - GROUND) / STEPS
for i in range(1, STEPS):
    x1 = EDGE - RUN * (i - 1)
    top = F - rise * i
    box((x1 - RUN, STAIR[0], top - 0.05), (x1, STAIR[1], top), texture=WOOD, colour=BOARDS)
    m.solid((x1 - RUN, STAIR[0], GROUND - 0.1), (x1, STAIR[1], top))
    box((x1 - 0.04, STAIR[0] + 0.03, top - rise), (x1 - 0.02, STAIR[1] - 0.03, top - 0.05), texture=WOOD, colour=(90, 84, 76))
FOOT = EDGE - RUN * (STEPS - 1)
for y in STAIR:
    q = [(FOOT - 0.1, y, GROUND), (EDGE, y, F - 0.05), (EDGE, y, F - 0.35), (FOOT + 0.3, y, GROUND)]
    for way in (-1, 1):
        m.face(q, (0, way, 0), WOOD, TIMBER)
stairs.add(p, (FOOT - 0.1, -6.2, GROUND), (EDGE + 0.1, -6.2, F), STAIR[1] - STAIR[0], STEPS)

# The two chairs of the evening, the table between them and the two cups.
table(-4.3, -3.55, 0.46, 0.46, 0.6, colour=(150, 120, 90))
mug(-4.34, -3.44, F + 0.6, (206, 188, 150))
mug(-4.3, -3.68, F + 0.6, (90, 120, 140))
rod((-4.17, -3.5, F + 0.6), (-4.17, -3.5, F + 0.82), 0.05, 'fc_white', (150, 44, 36), 8)
rod((-4.17, -3.5, F + 0.82), (-4.17, -3.5, F + 0.86), 0.035, STEEL, (200, 200, 200), 8)
porch_thing = p.make([m.part()], (0, 0, 0), m.collision)
porch_thing.outside = True
porch_thing.group = visible.Group.ALWAYS  # people see the porch from the north and the south, where there is no window

# ---------------------------------------------------------------------------------------------- the things of the game
CHAIR = 2120  # a wooden dining chair with its front at -x
ROCKING = 2096  # its front is at -y
kit = sets.Set(p, 'seats', (0, 0, 0), -90, 5)


def seat(number, x, y, look, front, outside=False):
    """A seat that looks towards `look` degrees. front: the side of the model to which a person on it looks."""
    thing = kit.game(number, x, y, F, look - front)
    kit.solid_game(thing, x, y)
    thing.outside = outside
    if outside:
        thing.group = visible.Group.ALWAYS
    return thing


DESK_CHAIR = (-0.45, -2.6)
seat(CHAIR, *DESK_CHAIR, 90, 180)
CHAIR_WEST, CHAIR_EAST = (TX - 1.0, TY - 0.16), (TX + 1.0, TY - 0.16)
seat(CHAIR, *CHAIR_WEST, 0, 180)
seat(CHAIR, *CHAIR_EAST, 180, 180)
# His rocking chair and the other one, both turned a little to the table between them.
ROCKER, EMPTY = (-4.3, -2.72), (-4.3, -4.34)
seat(ROCKING, *ROCKER, 225, 270, True)
seat(CHAIR, *EMPTY, 135, 180, True)
kit.mesh.make()

# ---------------------------------------------------------------------------------------------- people
h = life.Home(p)
for name, x, y, z in (('street', -9.0, -6.2, GROUND), ('stair foot', -7.7, -6.2, GROUND), ('stair top', -5.3, -6.2, F), ('deck', -4.6, -6.2, F),
                      ('porch walk', -5.05, -4.3, F), ('rocker side', -5.05, -2.75, F), ('inside', -2.9, -6.2, F), ('middle', -1.9, -5.3, F),
                      ('north', -1.8, -3.35, F), ('scope', -1.9, -3.55, F), ('stove way', 0.8, -3.35, F), ('desk side', -1.25, -2.35, F),
                      ('table west', -0.8, -5.2, F), ('table east', 0.55, -5.2, F), ('south', -0.1, -5.7, F),
                      ('east', 1.6, -5.3, F), ('casts', 1.7, -3.6, F), ('hammock side', 1.2, -6.0, F)):
    h.point(name, x, y, z)
h.link('street', 'stair foot', 'stair top', 'deck', 'inside', 'middle', 'south', 'east', 'casts', 'stove way', 'north', 'middle')
h.link('deck', 'porch walk', 'rocker side')
h.link('north', 'scope')
h.link('east', 'hammock side')
h.link('north', 'desk side')
h.link('middle', 'table west')
h.link('east', 'table east')


def spot(name, point, at, look, action, up=0.0):
    a = math.radians(look)
    h.spot(name, point, at, (math.cos(a), math.sin(a)), action, F, up=up)


spot('stove', 'stove way', (1.85, -2.25), 50, 'wash')
spot('map', 'stove way', (0.2, -2.55), 115, 'look')
spot('desk', 'desk side', DESK_CHAIR, 90, 'sit', 0.08)
spot('table', 'table west', CHAIR_WEST, 0, 'at_table', 0.08)
spot('window', 'scope', (-2.15, -3.55), 180, 'stand')
spot('casts', 'casts', (1.95, -3.2), 0, 'look')
spot('rocker', 'rocker side', ROCKER, 225, 'sit', 0.08)
spot('hammock', 'hammock side', (1.3, HY), 90, 'sleep_right', -0.1)
spot('guest chair', 'table east', CHAIR_EAST, 180, 'sit', 0.08)
spot('guest casts', 'casts', (1.95, -5.0), 0, 'stand')
for x, y in ((-6.0, -19.0), (-8.0, 12.0)):
    h.away(x, y, height_at(*p.world((x, y, 0))[0][:2]) - building.position[2])
# The surveyor. His visitor comes some afternoons.
h.person(236, 'man', {5: 'stove', 8: 'map', 9: 'desk', 12: 'table', 13: 'window', 15: 'casts', 17: 'stove', 19: 'rocker', 23: 'hammock'})
h.person(196, 'woman', {14: 'guest chair', 16: 'guest casts', 17: 'out'})

p.goals = {'the room': p.world((-1.6, -5.2, F + 1))[0], 'the desk': p.world((-1.4, -2.7, F + 1))[0],
           'the casts': p.world((1.7, -3.6, F + 1))[0], 'the hammock': p.world((1.2, -6.0, F + 1))[0],
           'the porch': p.world((-5.05, -3.6, F + 1))[0], 'the top of the stairs': p.world((-5.3, -6.2, F + 1))[0]}

# ---------------------------------------------------------------------------------------------- checks and pictures
EYES = [p.world((x, y, F + 1.65))[0] for x, y in ((-2.9, -6.2), (-1.8, -5.2), (-2.0, -2.8), (-2.2, -3.6), (0.2, -2.7), (1.7, -2.5), (1.8, -4.0),
                                                   (1.4, -5.8), (-0.6, -5.8), (-1.5, -6.6))]

VIEWS = {
    'front': ((-12.5, -9.5, GROUND + 1.8), (-4.5, -4.2, F + 0.9)),
    'porch': ((-8.6, -1.6, GROUND + 2.6), (-4.3, -4.2, F + 0.7)),
    'porch_chairs': ((-5.2, -5.9, F + 1.65), (-4.2, -3.3, F + 0.5)),
    'from_door': ((-3.2, -6.1, F + 1.7), (0.8, -2.8, F + 1.0)),
    'map': ((-0.3, -3.3, F + 1.65), (-0.2, -1.35, F + 1.55)),
    'desk': ((-1.1, -2.6, F + 1.6), (-0.3, -1.6, F + 0.8)),
    'tapes': ((-1.9, -2.9, F + 1.65), (-2.6, -1.35, F + 1.4)),
    'stove': ((0.3, -3.2, F + 1.7), (2.1, -1.6, F + 1.0)),
    'casts': ((-0.3, -4.2, F + 1.7), (2.7, -3.9, F + 1.2)),
    'casts_near': ((1.4, -3.5, F + 1.6), (2.7, -3.2, F + 1.2)),
    'casts_near2': ((1.4, -4.7, F + 1.6), (2.7, -5.0, F + 1.2)),
    'letters': ((-1.3, -5.9, F + 1.65), (-1.45, -7.4, F + 1.05)),
    'jars': ((-1.45, -6.45, F + 1.6), (-1.45, -7.35, F + 1.3)),
    'hammock': ((-1.0, -4.6, F + 1.7), (1.4, -7.2, F + 1.0)),
    'window': ((0.4, -2.9, F + 1.7), (-3.5, -4.4, F + 1.2)),
    'southwest': ((-1.0, -5.3, F + 1.7), (-3.5, -6.9, F + 0.9)),
    'northwest': ((-1.4, -3.9, F + 1.7), (-3.4, -1.9, F + 0.5)),
    'table': ((-1.6, -5.6, F + 1.7), (0.1, -3.9, F + 0.7)),
}


def draw_views(names=None, size=(1600, 1000), tag=''):
    things = [t for t in scene.around(*p.world((0, 0, 0))[0][:2], 90) if t.parts and t.name not in {t.name for t in p.context}]
    things = p.things() + things
    for name, (eye, target) in VIEWS.items():
        if names is None or name in names:
            scene.picture(things, p.world(eye)[0], p.world(target)[0], size, fov=75, swings=p,
                          textures={'fc_sheet': 1024, 'fc_map': 512, None: 256}).save(os.path.join(OUT, 'view_%s%s.png' % (name, tag)))


def plan(name='plan'):
    """The floor from above with the circles of the doors."""
    eye, target = p.world((-2.0, -4.3, 30.0))[0], p.world((-2.0, -4.3, 0.0))[0]
    scene.picture(p.things(), eye, target, (1600, 1200), fov=24, cut=p.world((0, 0, F + 2.2))[0][2], up=(0, 1, 0), swings=p,
                  textures={'fc_sheet': 1024, None: 256}).save(os.path.join(OUT, name + '.png'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    problems = sets.clashes(p) + p.check(EYES)
    for problem in problems:
        print(problem)
    print('triangles', sum(len(q.t) for t in p.room for q in t.parts))
    p.save()
    print('every check passed' if not problems else '%d problems' % len(problems))
    if '--pictures' in sys.argv:
        plan()
        draw_views()
