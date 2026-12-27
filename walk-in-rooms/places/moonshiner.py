"""The log cabin in the woods of Shady Creeks, as the home of a woman who sells jam and a man who makes moonshine.

The front of the cabin is honest: a jam shop behind the porch door and the jam kitchen with the bed to its north. A plank door
in the wall of jar shelves leads to the still in the south part, where the windows are covered. A peephole between the boards of
the west window looks at the track, and a second door in the south wall opens under the lean-to.

The model logcabinn01 is on the map once. Its round logs outside are a model of their own, logcabinnlogs01, also on the map once,
so we cut the second door through both. The walls of the cabin are turned by 2.43 degrees against the axes of its model. All
positions are (u, v, z) in the frame of the walls: u to the east, v to the north, z from the origin of the cabin model."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import life
import music
import scene
import sets
import txd
from place import Place

p = Place('Moonshiner', 'logcabinn01', (-1633.2, -2238.8), 100220)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'Moonshiner')

TURN = 2.43
R = sets.turn(TURN)
F, CEILING = 0.09, 3.34
WEST, EAST, SOUTH, NORTH = -4.73, 4.70, -9.10, 6.78  # the inner faces of the log walls
STILL_WALL = (-2.45, -2.35)  # the two faces of the partition between the still and the shop
KITCHEN_WALL = (2.30, 2.40)  # between the shop and the kitchen
FRONT_DOOR = (-0.97, 0.38)  # the opening of the building in the west wall, along v
HATCH = (-0.445, 0.445)  # the second door, along u in the south wall
SILL, HEAD = F + 1.36, 2.91
# The window openings of the building: the wall and (from, to) along it.
WINDOWS = (('south', (-3.00, -1.50)), ('south', (1.48, 2.95)), ('north', (-3.03, -1.55)), ('north', (1.44, 2.91)),
           ('west', (-6.49, -5.13)), ('west', (3.73, 5.09)), ('east', (-6.46, -5.10)), ('east', (3.74, 5.10)))


def B(u, v, z=0.0):
    """A point of the frame of the walls in the frame of the building."""
    return tuple(np.array((u, v, z), float) @ R)


# ---------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, seed=1, amount=6):
    noise = np.random.default_rng(seed).normal(0, amount, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image.convert('RGB')) + noise, 0, 255).astype(np.uint8))


def plain(colour, seed, amount=12, size=(128, 128)):
    return grain(Image.new('RGB', size, colour), seed, amount)


def centred(d, x, y, words, face, fill, width):
    assert d.textlength(words, font=face) <= width * 0.92, (words, 'runs over its paper')
    d.text((x, y), words, font=face, fill=fill, anchor='mm')


# Painted boards for the walls of the shop and the kitchen.
boards = Image.new('RGB', (256, 256), (214, 196, 148))
d = ImageDraw.Draw(boards)
for x in range(0, 256, 43):
    d.line((x, 0, x, 255), fill=(150, 130, 92), width=3)
    d.line((x + 4, 0, x + 4, 255), fill=(232, 216, 170), width=2)
p.texture('mn_boards', grain(boards, 2, 9), plain=True)

copper = np.zeros((128, 128, 3))
for x in range(128):
    copper[:, x] = np.array((168, 98, 60)) * (0.9 + 0.18 * math.sin(x / 128 * 2 * math.pi) ** 2)
p.texture('mn_copper', grain(Image.fromarray(np.clip(copper, 0, 255).astype(np.uint8)), 3, 14), plain=True)

sack = plain((176, 150, 104), 4, 16)
d = ImageDraw.Draw(sack)
for k in range(0, 128, 5):
    d.line((0, k, 127, k), fill=(150, 126, 84))
    d.line((k, 0, k, 127), fill=(160, 134, 92))
p.texture('mn_burlap', grain(sack, 5, 8), plain=True)
p.texture('mn_white', plain((236, 232, 224), 6, 7, (64, 64)), plain=True)

# All labels and papers are on one sheet of 1024 x 1024, so that they cost one draw call. name -> (left, top, width, height).
SHEET = {}
sheet = Image.new('RGB', (1024, 1024), (228, 218, 186))
draw = ImageDraw.Draw(sheet)


def cell(name, left, top, width, height, ground=(232, 222, 190)):
    SHEET[name] = (left, top, width, height)
    draw.rectangle((left, top, left + width - 1, top + height - 1), fill=ground)
    return left, top, width, height


JAMS = {'PLUM': (84, 30, 74), 'PEACH': (214, 138, 44), 'APRICOT': (222, 160, 40), 'BLACKBERRY': (52, 22, 46), 'STRAWBERRY': (164, 30, 34)}
for i, jam in enumerate(JAMS):
    x, y, w, h = cell(jam, 0, 96 * i, 192, 96, (240, 232, 204))
    draw.rectangle((x + 6, y + 6, x + w - 7, y + h - 7), outline=JAMS[jam], width=6)
    centred(draw, x + w / 2, y + 38, jam, font(20, 'georgiab'), (50, 34, 26), w - 16)
    centred(draw, x + w / 2, y + 70, "Mae's  '92", font(24, 'Inkfree'), (60, 40, 30), w - 16)

x, y, w, h = cell('prices', 192, 0, 384, 480, (236, 228, 200))
draw.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=(96, 40, 30), width=6)
centred(draw, x + w / 2, y + 58, "MAE'S JAMS", font(48, 'georgiab'), (110, 40, 30), w)
centred(draw, x + w / 2, y + 108, 'by the jar', font(30, 'georgiai'), (60, 44, 32), w)
for i, (jam, price) in enumerate((('Strawberry', '$2'), ('Peach', '$2'), ('Apricot', '$2.50'), ('Blackberry', '$3'), ('Plum', '$14'))):
    draw.text((x + 40, y + 170 + 50 * i), jam, font=font(34, 'georgia'), fill=(40, 30, 24), anchor='lm')
    draw.text((x + w - 40, y + 170 + 50 * i), price, font=font(34, 'georgiab'), fill=(40, 30, 24), anchor='rm')
centred(draw, x + w / 2, y + 440, 'Bring the jars back.', font(32, 'Inkfree'), (50, 40, 60), w)

# The ledger lies open on the table of the still.
x, y, w, h = cell('ledger', 576, 0, 448, 320, (230, 222, 196))
draw.line((x + w / 2, y, x + w / 2, y + h), fill=(120, 100, 76), width=4)
for k in range(56, h, 40):
    draw.line((x + 10, y + k, x + w - 10, y + k), fill=(150, 168, 190), width=1)
hand = font(21, 'Inkfree')
for i, line in enumerate(('the Sheriff - 3 plum', 'Reverend - 1 plum', '   (for his cough)', 'Mrs. Tilly - 2 peach', '   (real peach!)')):
    draw.text((x + 14, y + 46 + 40 * i), line, font=hand, fill=(34, 36, 80), anchor='lm')
    assert draw.textlength(line, font=hand) < w / 2 - 20
for i, line in enumerate(('Mayor\'s man - 4 plum', 'Deputy - 1 plum', 'Sheriff again - 3 plum', 'Judge - 2 blackberry', 'owes $28')):
    draw.text((x + w / 2 + 12, y + 46 + 40 * i), line, font=hand, fill=(34, 36, 80), anchor='lm')
    assert draw.textlength(line, font=hand) < w / 2 - 18

x, y, w, h = cell('open', 576, 320, 384, 192, (64, 42, 28))
draw.rectangle((x + 10, y + 10, x + w - 11, y + h - 11), outline=(214, 186, 120), width=5)
centred(draw, x + w / 2, y + 66, 'JAM', font(84, 'georgiab'), (238, 214, 150), w)
centred(draw, x + w / 2, y + 144, '& PRESERVES - come in', font(30, 'georgia'), (238, 214, 150), w)

x, y, w, h = cell('note', 576, 512, 320, 256, (238, 232, 210))
for i, line in enumerate(('Earl,', 'if the can rattles,', 'blow out the fire and', 'go out by the back.', 'Leave the jars.  - M')):
    centred(draw, x + w / 2, y + 36 + 46 * i, line, font(30, 'Inkfree'), (30, 30, 60), w)

x, y, w, h = cell('dial', 0, 480, 192, 96, (206, 176, 112))
for k in range(13):
    draw.line((x + 14 + 13.6 * k, y + 20, x + 14 + 13.6 * k, y + 44 - 8 * (k % 2)), fill=(50, 36, 20), width=3)
draw.line((x + 112, y + 12, x + 112, y + 60), fill=(170, 30, 24), width=4)
centred(draw, x + w / 2, y + 74, '88  94  102  108', font(20), (50, 36, 20), w)

x, y, w, h = cell('scale', 512, 768, 192, 192, (236, 234, 224))      # the dial of the kitchen scale
draw.ellipse((x + 4, y + 4, x + w - 5, y + h - 5), outline=(120, 90, 50), width=12)
for k in range(11):
    a = math.radians(240 - 30 * k)
    draw.line((x + 96 + 70 * math.cos(a), y + 96 - 70 * math.sin(a), x + 96 + 80 * math.cos(a), y + 96 - 80 * math.sin(a)), fill=(30, 30, 30), width=4)
    draw.text((x + 96 + 54 * math.cos(a), y + 96 - 54 * math.sin(a)), str(k), font=font(18), fill=(30, 30, 30), anchor='mm')
draw.line((x + 96, y + 96, x + 140, y + 71), fill=(180, 28, 20), width=6)
draw.ellipse((x + 86, y + 86, x + 106, y + 106), fill=(40, 40, 40))
draw.text((x + 96, y + 128), 'lb', font=font(26), fill=(30, 30, 30), anchor='mm')

x, y, w, h = cell('gauge', 0, 576, 192, 192, (236, 234, 224))
draw.ellipse((x + 4, y + 4, x + w - 5, y + h - 5), outline=(120, 90, 50), width=12)
for k in range(9):
    a = math.radians(210 - 30 * k)
    draw.line((x + 96 + 62 * math.cos(a), y + 96 - 62 * math.sin(a), x + 96 + 78 * math.cos(a), y + 96 - 78 * math.sin(a)), fill=(30, 30, 30), width=5)
draw.line((x + 96, y + 96, x + 138, y + 50), fill=(180, 28, 20), width=7)
draw.ellipse((x + 86, y + 86, x + 106, y + 106), fill=(40, 40, 40))
centred(draw, x + w / 2, y + 138, '\u00b0F', font(30), (30, 30, 30), w)

for i, word in enumerate(('CORN', 'SUGAR')):
    x, y, w, h = cell(word, 192 + 192 * i, 480, 192, 192, (176, 150, 104))
    for k in range(0, 192, 7):
        draw.line((x, y + k, x + w - 1, y + k), fill=(156, 132, 90))
        draw.line((x + k, y, x + k, y + h - 1), fill=(164, 138, 94))
    centred(draw, x + w / 2, y + 80, word, font(46), (70, 40, 28), w)
    centred(draw, x + w / 2, y + 130, '100 LB', font(30), (70, 40, 28), w)

x, y, w, h = cell('gingham', 0, 768, 128, 128, (230, 224, 214))
for k in range(0, 128, 32):
    draw.rectangle((x + k, y, x + k + 15, y + h - 1), fill=(204, 112, 104))
for k in range(0, 128, 32):
    draw.rectangle((x, y + k, x + w - 1, y + k + 15), fill=(184, 60, 56))
x, y, w, h = cell('road', 128, 768, 192, 96, (214, 196, 150))
centred(draw, x + 80, y + 48, 'ROAD', font(42, 'segoeprb'), (50, 30, 20), 150)
draw.line((x + 150, y + 48, x + 182, y + 48), fill=(50, 30, 20), width=7)
draw.polygon([(x + 186, y + 48), (x + 168, y + 36), (x + 168, y + 60)], fill=(50, 30, 20))
x, y, w, h = cell('calendar', 320, 768, 192, 256, (236, 232, 220))
draw.rectangle((x, y, x + w - 1, y + 56), fill=(120, 60, 44))
centred(draw, x + w / 2, y + 28, 'AUGUST 1992', font(22), (244, 236, 218), w)
for k in range(31):
    cx, cy = x + 22 + 25 * ((k + 6) % 7), y + 78 + 27 * ((k + 6) // 7)
    draw.text((cx, cy), str(k + 1), font=font(15, 'arial'), fill=(40, 38, 36), anchor='mm')
    if k % 7 == 0:  # the Saturdays
        draw.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), outline=(170, 30, 30), width=3)
centred(draw, x + w / 2, y + 243, 'circle = plum day', font(19, 'Inkfree'), (40, 40, 70), w)
p.texture('mn_sheet', grain(sheet, 7, 4))


# ---------------------------------------------------------------------------------------------- the building
def cut_hatch(thing):
    """The thing of the map with the opening of the second door through it."""
    low, high = (HATCH[0], -9.95, F), (HATCH[1], -9.0, F + 2.07)
    frame = dict(rows=R @ thing.rows.T, origin=thing.local(p.world((0, 0, 0)))[0])
    parts = [cut.part(q, low, high, **frame) for q in thing.parts]
    solid = cut.collision(thing.collision, low, high, **frame) if thing.collision is not None else None
    return scene.Thing(thing.name, thing.archive, thing.position, thing.rows, parts, solid, thing.number, thing.quaternion)


cabin = cut_hatch(building)
p.change_building(cabin.parts, cabin.collision)
logs = next(t for t in p.context if t.name == 'logcabinnlogs01')
logs_cut = cut_hatch(logs)
p.context[p.context.index(logs)] = logs_cut
p.model(logs_cut, 'ar_moon_logs')  # its own number: the checks of the kit stop with an error on a changed model without collision
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (logs.number, logs_cut.number, *logs.position))

p.street = p.world(B(-10.4, 3.2, -1.52))[0]

# ---------------------------------------------------------------------------------------------- the model of our own
kit = sets.Set(p, 'cabin', (0, 0, 0), TURN - 90, 41)  # its frame is the frame of the walls
m = kit.mesh
rnd = random.Random(12)
WOOD, STEEL, WHITE = sets.WOOD, sets.STEEL, sets.WHITE
for name in (WOOD, STEEL):
    kit.texture(name)


def uv_of(name):
    x, y, w, h = SHEET[name]
    return ((x + 1) / 1024, (y + 1) / 1024, (x + w - 1) / 1024, (y + h - 1) / 1024)


def panel(mesh, name, middle, facing, width, height, lean=0.0):
    """A paper or a label of the sheet, upright, seen from `facing` degrees (0 is +u). lean: how far its top is behind its bottom."""
    a = math.radians(facing)
    out = np.array((math.cos(a), math.sin(a), 0.0))
    right = np.array((-out[1], out[0], 0.0))
    middle = np.asarray(middle, float)
    up = np.array((0, 0, height / 2)) - out * lean / 2
    q = [middle - right * width / 2 - up, middle + right * width / 2 - up, middle + right * width / 2 + up, middle - right * width / 2 + up]
    u0, v0, u1, v1 = uv_of(name)
    mesh.face(q, out, 'mn_sheet', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)


def flat(mesh, name, u, v, z, width, depth, turn=0.0):
    """A paper of the sheet that lies flat, to be read by someone who looks towards `turn` + 90 degrees (turn 0: towards +v)."""
    a = math.radians(turn)
    right, up = np.array((math.cos(a), math.sin(a), 0)) * width / 2, np.array((-math.sin(a), math.cos(a), 0)) * depth / 2
    c = np.array((u, v, z), float)
    u0, v0, u1, v1 = uv_of(name)
    mesh.face([c - right - up, c + right - up, c + right + up, c - right + up], (0, 0, 1), 'mn_sheet', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


def dial_face(name, middle, facing, radius):
    """A round dial of the sheet, upright, seen from `facing` degrees (0 is +u)."""
    u0, v0, u1, v1 = uv_of(name)
    a = math.radians(facing)
    out = np.array((math.cos(a), math.sin(a), 0.0))
    right = np.array((-out[1], out[0], 0.0))
    ring = [(0.95 * math.cos(k * math.pi / 6), 0.95 * math.sin(k * math.pi / 6)) for k in range(12)]
    m.face([np.asarray(middle, float) + right * x * radius + (0, 0, y * radius) for x, y in ring], out, 'mn_sheet',
           uv=[((u0 + u1) / 2 + x * (u1 - u0) / 2, (v0 + v1) / 2 - y * (v1 - v0) / 2) for x, y in ring])


def box(low, high, texture=WOOD, colour=(255, 255, 255), solid=False, tile=1.0, **more):
    m.box(low, high, texture, colour, tile, solid, **more)


def lathe(mesh, u, v, profile, texture, colour=(255, 255, 255), sides=10, tile=0.6):
    """A round body from (height, radius) pairs, from the bottom up."""
    for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
        mesh.rod((u, v, z0), (u, v, z1), r0, texture, colour, sides=sides, caps=False, end_radius=r1)


def disc(u, v, z, radius, texture, colour=(255, 255, 255), sides=10, up=1):
    ring = [(u + radius * math.cos(k * 2 * math.pi / sides), v + radius * math.sin(k * 2 * math.pi / sides), z) for k in range(sides)]
    m.face(ring, (0, 0, up), texture, colour, 0.6)


def jar(u, v, z, jam, facing=None, size=1.0, wall=None):
    """A jar of 11 cm with a cloth over its lid, and with its label to `facing`.
    wall: the direction from a shelf out into the room. The side of the jar against the wall is then left out."""
    r, h = 0.063 * size, 0.14 * size
    ring = sets._ring(np.array((0.0, 0, 1)), 5)
    sides = list(zip(ring, ring[1:]))
    if wall is not None:
        del sides[int(np.argmin([np.dot(a + b, wall) for a, b in sides]))]
    for a, b in sides:
        m.face([np.array((u, v, z)) + c * r + (0, 0, up) for c, up in ((a, 0), (b, 0), (b, h), (a, h))], a + b, 'mn_white', JAMS[jam], 0.5)
    if z + h < F + 1.75:  # nobody sees the top of a jar that is above the eyes
        u0, v0, u1, v1 = uv_of('gingham')
        # the cloth has the corners of the jar, so that it closes the jar and nowhere stands out over it
        m.face([(u + r * c[0], v + r * c[1], z + h) for c in ring[:-1]], (0, 0, 1), 'mn_sheet',
               uv=[((u0 + u1) / 2 + (u1 - u0) / 2 * c[0], (v0 + v1) / 2 - (v1 - v0) / 2 * c[1]) for c in ring[:-1]])
    if facing is not None:
        a = math.radians(facing)
        out = np.array((math.cos(a), math.sin(a), 0.0))
        panel(m, jam, np.array((u, v, z + h * 0.45)) + out * r * 1.02, facing, r * 1.5, h * 0.55)


def shelf_row(u0, v0, u1, v1, facing, levels, deep=0.26, gap=0.23, labels=0.6, frame=(150, 112, 74)):
    """Open shelves with jars along a wall, from (u0, v0) to (u1, v1) on the face of the wall, for someone who looks from `facing`."""
    a = math.radians(facing)
    out = np.array((math.cos(a), math.sin(a), 0.0))
    start, end = np.array((u0, v0, 0.0)), np.array((u1, v1, 0.0))
    length = np.linalg.norm(end - start)
    along = (end - start) / length
    for level, z in enumerate(levels):
        corners = [start, end + out * deep]
        low, high = np.minimum(*corners), np.maximum(*corners)
        box((low[0], low[1], z - 0.03), (high[0], high[1], z), colour=frame)
        t = 0.09
        jam = rnd.choice(list(JAMS))
        while t < length - 0.07:
            q = start + along * t + out * (deep - 0.09)
            if rnd.random() < (0.9 if level else 0.7):
                jar(q[0], q[1], z, jam, facing if rnd.random() < labels else None, rnd.choice((1.0, 1.0, 1.18)),
                    out if u0 == u1 else None)          # the rows along the west and east walls have a wall behind them
            t += gap
            if rnd.random() < 0.22:
                jam, t = rnd.choice(list(JAMS)), t + 0.06
    for t in np.linspace(0.02, length - 0.02, max(2, int(length / 1.3) + 1)):
        q = start + along * t
        low, high = np.minimum(q - along * 0.02, q + along * 0.02 + out * deep), np.maximum(q - along * 0.02, q + along * 0.02 + out * deep)
        box((low[0], low[1], F if len(levels) > 1 else levels[0] - 0.2), (high[0], high[1], levels[-1]), colour=frame)
    low, high = np.minimum(start, end + out * deep), np.maximum(start, end + out * deep)
    m.solid((low[0], low[1], levels[0] - 0.1), (high[0], high[1], levels[-1]))


def crate(u, v, z, size=(0.5, 0.36, 0.28), fill=None, colour=(196, 160, 110), solid=True):
    w, d, h = size
    for sign in (-1, 1):
        box((u - w / 2, v + sign * d / 2 - 0.012, z), (u + w / 2, v + sign * d / 2 + 0.012, z + h), colour=colour)
        box((u + sign * w / 2 - 0.012, v - d / 2, z), (u + sign * w / 2 + 0.012, v + d / 2, z + h), colour=colour)
    box((u - w / 2, v - d / 2, z), (u + w / 2, v + d / 2, z + 0.02), colour=colour)
    if fill == 'jars':
        for i in range(int(w / 0.155)):
            for k in range(int(d / 0.155)):
                q = (u - w / 2 + 0.09 + i * 0.152, v - d / 2 + 0.085 + k * 0.148, z + h - 0.1)
                m.rod(q, (q[0], q[1], q[2] + 0.11), 0.064, 'mn_white', (170, 196, 196), sides=4, caps=False)
                disc(q[0], q[1], q[2] + 0.11, 0.064, 'mn_white', (120, 140, 144), sides=4)
    if solid:
        m.solid((u - w / 2, v - d / 2, z), (u + w / 2, v + d / 2, z + h))


def jug(u, v, z, size=1.0):
    """A stoneware jug with a cork."""
    s = size
    lathe(m, u, v, [(z, 0.11 * s), (z + 0.2 * s, 0.12 * s)], 'mn_white', (192, 168, 130), sides=6)
    lathe(m, u, v, [(z + 0.2 * s, 0.12 * s), (z + 0.26 * s, 0.055 * s), (z + 0.32 * s, 0.032 * s)], 'mn_white', (112, 66, 40), sides=6)
    m.rod((u, v, z + 0.3 * s), (u, v, z + 0.36 * s), 0.028 * s, 'mn_white', (150, 104, 60), sides=4, caps=False)
    disc(u, v, z + 0.36 * s, 0.028 * s, 'mn_white', (170, 124, 76), sides=4)
    m.rod((u + 0.1 * s, v, z + 0.19 * s), (u + 0.035 * s, v, z + 0.3 * s), 0.014 * s, 'mn_white', (170, 140, 104), sides=4, caps=False)


def barrel(u, v, radius, high, content=None, z=F, solid=True):
    lathe(m, u, v, [(z, radius * 0.86), (z + high * 0.3, radius), (z + high * 0.7, radius), (z + high, radius * 0.86)], WOOD, (150, 108, 72), sides=10)
    for level in (0.16, 0.84):
        r = radius * (0.86 + 0.14 * min(level, 1 - level, 0.3) / 0.3) + 0.008
        m.rod((u, v, z + high * level - 0.03), (u, v, z + high * level + 0.03), r, STEEL, (110, 100, 92), sides=10, caps=False)
    disc(u, v, z + high - 0.004, radius * 0.87, 'mn_white' if content else WOOD, content or (170, 130, 90))
    if solid:
        m.solid((u - radius * 0.85, v - radius * 0.85, z), (u + radius * 0.85, v + radius * 0.85, z + high))


def full_sack(u, v, z, label, facing, size=1.0):
    """A full sack of 100 pounds, tied at the top, with its name to `facing`."""
    w, h = 0.3 * size, 0.62 * size
    lathe(m, u, v, [(z, w * 0.8), (z + h * 0.3, w), (z + h * 0.72, w * 0.82), (z + h * 0.9, w * 0.28), (z + h, w * 0.4)], 'mn_burlap', sides=6)
    disc(u, v, z + h, w * 0.4, 'mn_burlap', (190, 170, 140), sides=6)
    a = math.radians(facing)
    panel(m, label, (u + math.cos(a) * w * 1.01, v + math.sin(a) * w * 1.01, z + h * 0.38), facing, w * 1.1, h * 0.42)


def lantern(u, v, z=2.45):
    """A kerosene lantern on a wire from the ceiling."""
    m.rod((u, v, z + 0.34), (u, v, CEILING), 0.006, STEEL, (60, 60, 60), sides=4)
    m.rod((u, v, z), (u, v, z + 0.07), 0.09, 'mn_copper', sides=8)
    m.rod((u, v, z + 0.07), (u, v, z + 0.24), 0.055, 'mn_white', (255, 226, 140), sides=8, caps=False, end_radius=0.04)
    m.rod((u, v, z + 0.24), (u, v, z + 0.34), 0.1, 'mn_copper', sides=8, end_radius=0.02)


def table(u, v, w, d, high=0.74):
    box((u - w / 2, v - d / 2, F + high - 0.05), (u + w / 2, v + d / 2, F + high), colour=(178, 134, 90))
    for a in (-1, 1):
        for b in (-1, 1):
            box((u + a * (w / 2 - 0.09) - 0.035, v + b * (d / 2 - 0.09) - 0.035, F), (u + a * (w / 2 - 0.09) + 0.035, v + b * (d / 2 - 0.09) + 0.035, F + high - 0.05),
                colour=(130, 96, 64))
    m.solid((u - w / 2, v - d / 2, F), (u + w / 2, v + d / 2, F + high))


def pipe(points, radius, texture='mn_copper', colour=(255, 255, 255), sides=6, caps=False):
    for a, b in zip(points, points[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        along = (b - a) / max(np.linalg.norm(b - a), 1e-6) * radius * 0.7  # longer by this, so that the bends close
        m.rod(tuple(a - along), tuple(b + along), radius, texture, colour, sides=sides, caps=caps)


# ---------------------------------------------------------------------------------------------- walls
def wall(axis, at, span, facing, texture, holes=(), top=CEILING, colour=(255, 255, 255)):
    """One face of a wall at the coordinate `at` of `axis` (0 is u, 1 is v), seen towards `facing`, with holes (from, to, z from, z to)."""
    side = 1 - axis
    along = sorted({*span} | {min(max(h[i], span[0]), span[1]) for h in holes for i in (0, 1)})
    up = sorted({F, top} | {min(max(h[i], F), top) for h in holes for i in (2, 3)})
    normal = np.zeros(3)
    normal[axis] = facing
    for a0, a1 in zip(along, along[1:]):
        for z0, z1 in zip(up, up[1:]):
            if any(h[0] <= (a0 + a1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                continue
            c = np.full((4, 3), at, float)
            c[:, side] = [a0, a1, a1, a0]
            c[:, 2] = [z0, z0, z1, z1]
            m.face(c, normal, texture, colour, 1.2)


def partition(v0, v1, hole, textures):
    """A wall across the cabin from v0 to v1 with one doorway (from u, to u, height), textures for (south face, north face)."""
    a, b, high = hole
    for at, facing, texture in ((v0, -1, textures[0]), (v1, 1, textures[1])):
        wall(1, at, (WEST, EAST), facing, texture, holes=((a, b, F, F + high),),
             colour=(92, 70, 52) if facing < 0 and v0 == STILL_WALL[0] else (255, 255, 255))
    for u, facing in ((a, 1), (b, -1)):
        m.face([(u, v0, F), (u, v1, F), (u, v1, F + high), (u, v0, F + high)], (facing, 0, 0), WOOD, (120, 90, 64))
    m.face([(a, v0, F + high), (b, v0, F + high), (b, v1, F + high), (a, v1, F + high)], (0, 0, -1), WOOD, (120, 90, 64))
    for x0, x1, z0 in ((WEST, a, F), (b, EAST, F), (a, b, F + high)):
        m.solid((x0, v0, z0), (x1, v1, CEILING))


SECRET = (2.95, 3.84)  # the opening of the door to the still, along u
KITCHEN_WAY = (-0.80, 0.45)
partition(*STILL_WALL, (*SECRET, 2.07), ('mn_boards', 'mn_boards'))
partition(*KITCHEN_WALL, (*KITCHEN_WAY, 2.20), ('mn_boards', 'mn_boards'))


def lining(v0, v1):
    """Painted boards on the west and east walls of a room, around its door and windows."""
    for name, at, facing in (('west', WEST + 0.03, 1), ('east', EAST - 0.07, -1)):
        holes = [(a, b, SILL, HEAD) for side, (a, b) in WINDOWS if side == name]
        if name == 'west':
            holes.append((*FRONT_DOOR, F, HEAD))
        wall(0, at, (v0, v1), facing, 'mn_boards', holes)


lining(STILL_WALL[1], KITCHEN_WALL[0])
lining(KITCHEN_WALL[1], NORTH)
wall(1, NORTH - 0.03, (WEST, EAST), -1, 'mn_boards', [(a, b, SILL, HEAD) for side, (a, b) in WINDOWS if side == 'north'])

# The frames and the glass of the eight windows. Each frame lines the hole through the thick wall.
glass = sets.Set(p, 'panes', (0, 0, 0), TURN - 90, 2)
g = glass.mesh
sets.glass(p)
WALL_AT = {'south': (1, -9.50, SOUTH), 'north': (1, 7.18, NORTH), 'west': (0, -5.50, WEST), 'east': (0, 5.45, EAST)}  # with the outer face
FRAME = (138, 108, 80)
TRIM = (78, 62, 48)  # the boards outside, as dark as the old wood of the cabin
for side, (a, b) in WINDOWS:
    axis, outer, inner = WALL_AT[side]
    inward = 1 if inner < outer else -1  # from the room to the outside along the axis

    def at(t, z, d):
        q = [0.0, 0.0, z]
        q[axis], q[1 - axis] = d, t
        return tuple(q)

    def bar(t0, t1, z0, z1, d0, d1, colour=FRAME):
        low, high = np.minimum(at(t0, z0, d0), at(t1, z1, d1)), np.maximum(at(t0, z0, d0), at(t1, z1, d1))
        box(tuple(low), tuple(high), 'mn_boards', colour)

    d0, d1 = sorted((inner - inward * (0.085 if side == 'east' else 0.045), outer))  # through the whole wall, over the jagged ends of the logs
    for t0, t1, z0, z1 in ((a - 0.08, a + 0.055, SILL - 0.08, HEAD + 0.08), (b - 0.055, b + 0.08, SILL - 0.08, HEAD + 0.08),
                           (a + 0.055, b - 0.055, SILL - 0.08, SILL + 0.04), (a + 0.055, b - 0.055, HEAD - 0.065, HEAD + 0.08)):
        bar(t0, t1, z0, z1, d0, d1)
    if side in ('west', 'east'):  # wide boards outside, over the ends of the round logs
        t0, t1 = sorted((outer, outer + inward * 0.04))
        for s0, s1 in ((a - 0.24, a - 0.08), (b + 0.08, b + 0.24)):
            bar(s0, s1, SILL - 0.2, HEAD + 0.2, t0, t1, TRIM)
        for z0, z1 in ((SILL - 0.2, SILL - 0.08), (HEAD + 0.08, HEAD + 0.2)):
            bar(a - 0.08, b + 0.08, z0, z1, t0, t1, TRIM)
    mid, glass_at = (a + b) / 2, inner + inward * 0.05
    bar(mid - 0.02, mid + 0.02, SILL + 0.04, HEAD - 0.04, glass_at - 0.02, glass_at + 0.02)
    for way in (-1, 1):  # the pane is seen from the room and from outside
        normal = [0, 0, 0]
        normal[axis] = way
        g.face([at(a, SILL, glass_at), at(b, SILL, glass_at), at(b, HEAD, glass_at), at(a, HEAD, glass_at)], normal, sets.CLEAR_GLASS)
    g.solid(tuple(np.minimum(at(a, SILL, glass_at - 0.02), at(b, HEAD, glass_at + 0.02))),
            tuple(np.maximum(at(a, SILL, glass_at - 0.02), at(b, HEAD, glass_at + 0.02))))
    low, high = [0, 0, SILL], [0, 0, HEAD]
    low[axis], high[axis] = sorted((outer, inner - inward * 0.05))
    low[1 - axis], high[1 - axis] = a - 0.15, b + 0.15  # the edges of the holes in the logs are jagged
    p.opening(tuple(low), tuple(high), axis=axis, degrees=TURN)

# ---------------------------------------------------------------------------------------------- the two doors to the outside
# The front door: the opening of the building is wider and higher than our door, so planks fill the rest.
FRONT_LEAF = (-0.86, 0.28)
for a, b, z0, z1 in ((FRONT_DOOR[0], FRONT_LEAF[0], F, HEAD), (FRONT_LEAF[1], FRONT_DOOR[1], F, HEAD), (*FRONT_LEAF, F + 2.16, HEAD)):
    box((-4.92, a, z0), (-4.70, b, z1), colour=(104, 82, 62), solid=True)
box((-5.40, FRONT_DOOR[0], F - 0.04), (-4.70, FRONT_DOOR[1], F + 0.018), colour=(100, 76, 54))
p.door('barn', B(-4.81, FRONT_LEAF[0] - 0.03, F), 90 + TURN)
p.opening((-5.45, FRONT_LEAF[0], F), (-4.70, FRONT_LEAF[1], F + 2.16), axis=0, degrees=TURN)

# The second door, in the south wall, under the lean-to.
for u0, u1 in ((HATCH[0] - 0.08, HATCH[0]), (HATCH[1], HATCH[1] + 0.08)):
    box((u0, -9.62, F - 0.04), (u1, -9.07, F + 2.15), colour=(88, 68, 50), solid=True)
box((HATCH[0], -9.62, F + 2.07), (HATCH[1], -9.07, F + 2.15), colour=(88, 68, 50))
box((HATCH[0], -10.05, F - 0.06), (HATCH[1], -9.07, F + 0.018), colour=(100, 76, 54), solid=True)
box((-0.7, -10.45, -0.28), (0.7, -10.05, -0.07), colour=(96, 76, 56), solid=True)  # the step down to the ground
p.door('dark', B(HATCH[0] - 0.03, -9.17, F), TURN)
p.opening((HATCH[0], -9.70, F), (HATCH[1], -9.06, F + 2.07), axis=1, degrees=TURN)

# The door to the still, in the wall of jar shelves.
p.door('dark', B(SECRET[0] - 0.03, -2.40, F), TURN)

# ---------------------------------------------------------------------------------------------- the jam shop
SHOP_S, SHOP_N = STILL_WALL[1], KITCHEN_WALL[0]
LEVELS = (F + 0.45, F + 0.95, F + 1.45, F + 1.95)
# The wall of shelves that hides the door, and jars over the door.
shelf_row(-4.6, SHOP_S, SECRET[0] - 0.1, SHOP_S, 90, LEVELS, gap=0.33)
shelf_row(SECRET[1] + 0.1, SHOP_S, EAST - 0.05, SHOP_S, 90, LEVELS, gap=0.33)
box((SECRET[0] - 0.1, SHOP_S, F + 2.17), (SECRET[1] + 0.1, SHOP_S + 0.2, F + 2.2), colour=(150, 112, 74))
for k in range(6):
    jar(SECRET[0] + 0.06 + k * 0.155, SHOP_S + 0.11, F + 2.2, rnd.choice(list(JAMS)), 90)
# Behind the counter.
shelf_row(EAST - 0.08, -1.6, EAST - 0.08, 2.2, 180, LEVELS, labels=0.8, gap=0.32)

# The counter, with the scale, the till box and jars.
box((1.45, -1.15, F), (1.95, 1.45, F + 0.9), colour=(168, 120, 78), solid=True)
box((1.36, -1.2, F + 0.9), (2.02, 1.5, F + 0.95), colour=(216, 170, 116))
for k in range(5):
    box((1.43, -1.15 + 0.52 * k + 0.02, F + 0.06), (1.45, -1.15 + 0.52 * (k + 1) - 0.02, F + 0.86), colour=(140, 100, 66), skip='X')
TOP = F + 0.95
# A kitchen scale with a dial towards the customer.
box((1.56, 0.62, TOP), (1.84, 0.9, TOP + 0.06), STEEL, (170, 60, 50))
box((1.64, 0.70, TOP + 0.06), (1.76, 0.82, TOP + 0.3), STEEL, (170, 60, 50))
dial_face('scale', (1.635, 0.76, TOP + 0.2), 180, 0.085)
m.rod((1.70, 0.76, TOP + 0.3), (1.70, 0.76, TOP + 0.33), 0.02, STEEL, sides=6)
m.rod((1.70, 0.76, TOP + 0.33), (1.70, 0.76, TOP + 0.36), 0.14, STEEL, sides=10, end_radius=0.17)
for k, jam in enumerate(('STRAWBERRY', 'PEACH', 'APRICOT', 'BLACKBERRY')):
    for row in range(2):
        jar(1.57 + 0.14 * row, -0.85 + 0.16 * k, TOP, jam, 180)
# A cash box of tin, its lock to the seller.
box((1.62, 0.05, TOP), (1.9, 0.42, TOP + 0.13), STEEL, (70, 100, 80))
box((1.9, 0.2, TOP + 0.05), (1.912, 0.27, TOP + 0.1), STEEL, (220, 190, 90))
# The price list hangs on the wall to the kitchen, where a customer reads it from the door.
box((-2.05, SHOP_N - 0.02, F + 0.98), (-1.29, SHOP_N, F + 1.93), colour=(110, 80, 54))
panel(m, 'prices', (-1.67, SHOP_N - 0.025, F + 1.455), 270, 0.68, 0.85)
# Jars on the wall to the kitchen, beside the way through.
shelf_row(0.9, SHOP_N, 4.3, SHOP_N, 270, (F + 0.95, F + 1.45, F + 1.95), gap=0.34)
crate(1.4, SHOP_N - 0.24, F, (0.6, 0.38, 0.34), 'jars')
crate(2.2, SHOP_N - 0.24, F, (0.6, 0.38, 0.34), 'jars')
# The stove in the corner, the woodbox, and the table with the radio.
lathe(m, -4.2, 1.75, [(F + 0.16, 0.2), (F + 0.3, 0.3), (F + 0.66, 0.3), (F + 0.8, 0.2)], STEEL, (52, 48, 46))
disc(-4.2, 1.75, F + 0.8, 0.22, STEEL, (60, 56, 54))
for dx in (-0.16, 0.16):
    for dy in (-0.16, 0.16):
        box((-4.22 + dx, 1.73 + dy, F), (-4.18 + dx, 1.77 + dy, F + 0.2), STEEL, (40, 38, 36))
pipe([(-4.2, 1.75, F + 0.8), (-4.2, 1.75, CEILING)], 0.07, STEEL, (50, 46, 44), 8)
box((-3.93, 1.64, F + 0.34), (-3.89, 1.86, F + 0.56), STEEL, (210, 100, 40))  # the little door with the glow
m.solid((-4.5, 1.45, F), (-3.9, 2.05, F + 0.82))
m.solid((-4.27, 1.68, F + 0.82), (-4.13, 1.82, CEILING))
crate(-3.45, 2.04, F, (0.52, 0.4, 0.3))
for k in range(7):
    z = F + 0.08 + 0.09 * (k // 3)
    m.rod((-3.68 + 0.06 * (k % 2), 1.93 + 0.11 * (k % 3), z), (-3.24 + 0.06 * (k % 2), 1.93 + 0.11 * (k % 3), z), 0.05, WOOD, (150, 118, 84), sides=5)
m.solid((-3.72, 1.86, F), (-3.2, 2.24, F + 0.45))  # the wood in the box
table(-2.35, 2.02, 0.62, 0.44, 0.66)
# The radio: a small wooden set of the forties with a lit dial.
box((-2.55, 1.92, F + 0.66), (-2.13, 2.14, F + 0.93), colour=(120, 70, 40), solid=True)
panel(m, 'dial', (-2.27, 1.915, F + 0.83), 270, 0.2, 0.1)
box((-2.52, 1.912, F + 0.70), (-2.39, 1.92, F + 0.89), 'mn_burlap', (150, 130, 110))
for du in (-2.31, -2.19):
    m.rod((du, 1.92, F + 0.72), (du, 1.9, F + 0.72), 0.022, STEEL, (60, 40, 30), sides=6)
music.add(p, 'radio', B(-2.34, 1.9, F + 0.8), 'K-Rose', hours=(7, 23), volume=0.3, reach=10)
# A rug before the stove.
kit.texture('ab_rug')
m.face([(-4.0, 0.35, F + 0.012), (-2.2, 0.35, F + 0.012), (-2.2, 1.6, F + 0.012), (-4.0, 1.6, F + 0.012)], (0, 0, 1), sets.RUG, fit=True)
table(-1.7, -1.45, 0.9, 0.6, 0.66)
for k, jam in enumerate(('PEACH', 'STRAWBERRY', 'PLUM', 'APRICOT')):
    jar(-2.0 + 0.19 * k, -1.36, F + 0.66, jam, 90)
disc(-1.55, -1.6, F + 0.663, 0.12, 'mn_white', (200, 196, 180), sides=8)
for k in range(3):
    box((-1.62 + 0.06 * k, -1.63, F + 0.666), (-1.58 + 0.06 * k, -1.57, F + 0.69), 'mn_white', (214, 180, 120))  # bread to taste it on
m.face([(-1.5, -0.95, F + 0.012), (0.8, -0.95, F + 0.012), (0.8, 0.85, F + 0.012), (-1.5, 0.85, F + 0.012)], (0, 0, 1), sets.RUG, fit=True)
# The old shotgun on two nails over the front door.
for v in (-0.62, 0.1):
    m.rod((-4.70, v, 2.62), (-4.62, v, 2.62), 0.012, STEEL, (70, 70, 70), sides=4)
for dz in (0.0, 0.035):
    m.rod((-4.65, -0.42, 2.655 + dz), (-4.65, 0.42, 2.655 + dz), 0.017, STEEL, (64, 66, 72), sides=6)
box((-4.675, -0.66, 2.63), (-4.625, -0.40, 2.70), colour=(120, 74, 44))
m.face([(-4.65, -0.98, 2.55), (-4.65, -0.66, 2.63), (-4.65, -0.66, 2.70), (-4.65, -0.98, 2.68)], (1, 0, 0), WOOD, (120, 74, 44))
# Empty jars that customers brought back, by the door.
crate(-4.35, -1.75, F, (0.5, 0.62, 0.3))
crate(-4.35, -1.75, F + 0.3, (0.5, 0.62, 0.3), 'jars')
panel(m, 'calendar', (WEST + 0.045, 1.0, F + 1.62), 0, 0.34, 0.45)
for u, v in ((-2.8, 0.4), (2.9, 0.2)):
    lantern(u, v)

# ---------------------------------------------------------------------------------------------- the jam kitchen and the bed
K_S = KITCHEN_WALL[1]
table(-1.9, 4.5, 1.15, 0.78)
for k, jam in enumerate(('PEACH', 'PEACH', 'PEACH', 'PEACH')):
    jar(-2.35 + 0.14 * k, 4.75, F + 0.74, jam, 270)
flat(m, 'PEACH', -1.62, 4.45, F + 0.743, 0.2, 0.1, 12)
flat(m, 'PEACH', -1.55, 4.62, F + 0.744, 0.2, 0.1, -20)
disc(-1.75, 4.32, F + 0.742, 0.13, 'mn_white', (200, 196, 180))
for k in range(6):
    u, v = -1.75 + 0.07 * math.cos(k), 4.32 + 0.07 * math.sin(k)
    m.rod((u, v, F + 0.743), (u, v, F + 0.8), 0.038, 'mn_white', (214, 130, 50), sides=6, end_radius=0.02)
m.rod((-2.28, 4.4, F + 0.75), (-2.0, 4.28, F + 0.77), 0.012, STEEL, sides=4)  # the ladle
disc(-2.3, 4.41, F + 0.748, 0.045, STEEL, sides=8)
# Shelves with sugar and jars beside the west window, and crates of empty jars.
shelf_row(WEST + 0.03, K_S + 0.05, WEST + 0.03, 3.55, 0, (F + 0.95, F + 1.45, F + 1.95), deep=0.3, labels=0.7, gap=0.3)
shelf_row(WEST + 0.03, 5.3, WEST + 0.03, NORTH - 0.05, 0, (F + 0.95, F + 1.45, F + 1.95), deep=0.3, labels=0.7, gap=0.3)
for k, jam in enumerate(('STRAWBERRY', 'STRAWBERRY', 'PLUM', 'APRICOT', 'APRICOT')):
    jar(WEST + 0.12, 3.95 + 0.21 * k, SILL + 0.04, jam, 0)
for u, v in ((-3.55, 6.4), (-3.0, 6.45)):
    full_sack(u, v, F, 'SUGAR', 270, 0.95)
    m.solid((u - 0.25, v - 0.25, F), (u + 0.25, v + 0.25, F + 0.6))
crate(-4.1, 4.4, F, (0.5, 0.7, 0.34), 'jars')
crate(3.9, 6.5, F, (0.62, 0.4, 0.34), 'jars')
shelf_row(3.0, K_S, EAST - 0.1, K_S, 90, (F + 0.95, F + 1.45), gap=0.3)
shelf_row(-4.3, K_S, -1.3, K_S, 90, (F + 1.45,), gap=0.27)
lantern(-1.9, 4.55, 2.2)
lantern(2.6, 4.5)

# ---------------------------------------------------------------------------------------------- the still
S_N = STILL_WALL[0]
BRICK = 'mn_brick'
brick = Image.new('RGB', (128, 128), (120, 104, 92))
d = ImageDraw.Draw(brick)
for row in range(8):
    for k in range(-1, 5):
        x = 32 * k + 16 * (row % 2)
        d.rectangle((x + 1, 16 * row + 1, x + 29, 16 * row + 14), fill=random.Random(row * 9 + k).choice(((146, 66, 46), (162, 78, 52), (128, 58, 42))))
p.texture(BRICK, grain(brick, 8, 12), plain=True)

# The pot of copper on its firebox of brick.
SU, SV = -1.7, -6.1
box((SU - 0.75, SV - 0.75, F), (SU + 0.75, SV + 0.75, F + 0.55), BRICK, solid=True, tile=0.9)
box((SU - 0.22, SV + 0.75, F + 0.08), (SU + 0.22, SV + 0.765, F + 0.38), STEEL, (40, 34, 32))
for k in range(3):  # the glow of the fire behind the door of the firebox
    box((SU - 0.14, SV + 0.765, F + 0.13 + 0.07 * k), (SU + 0.14, SV + 0.772, F + 0.16 + 0.07 * k), 'mn_white', (255, 140, 40))
B0 = F + 0.55
lathe(m, SU, SV, [(B0, 0.56), (B0 + 0.3, 0.72), (B0 + 0.72, 0.68), (B0 + 0.95, 0.5), (B0 + 1.12, 0.22), (B0 + 1.3, 0.17), (B0 + 1.42, 0.24),
                  (B0 + 1.55, 0.1)], 'mn_copper', sides=14)
disc(SU, SV, B0 + 1.55, 0.1, 'mn_copper', sides=14)
m.rod((SU, SV, B0 + 0.68), (SU, SV, B0 + 0.75), 0.71, STEEL, (150, 110, 70), sides=14, caps=False)
m.solid((SU - 0.62, SV - 0.62, B0), (SU + 0.62, SV + 0.62, B0 + 1.2))
dial_face('gauge', (SU, SV + 0.745, B0 + 0.45), 90, 0.13)
pipe([(SU, SV - 0.75, F + 0.45), (SU, SV - 1.1, F + 0.7), (SU, SV - 1.1, CEILING)], 0.09, STEEL, (60, 54, 50), 8, caps=True)
m.solid((SU - 0.09, SV - 1.19, F + 0.4), (SU + 0.09, SV - 1.01, CEILING))  # the pipe of the fire
# Wall plates under the roof in the south-west corner, where the eave of the cabin model comes up to 7 cm through its ceiling.
box((WEST - 0.25, SOUTH - 0.05, CEILING - 0.085), (STILL_WALL[0], SOUTH + 0.24, CEILING + 0.02), p.texture('mn_beam', like=(building.archive, 'gen_scaffold_wood_under')))
box((WEST - 0.05, SOUTH + 0.24, CEILING - 0.085), (WEST + 0.14, NORTH, CEILING + 0.02), 'mn_beam')
# The swan neck to the thump keg and on to the coil of the worm barrel.
KU, WU = -0.35, 1.1
pipe([(SU, SV, B0 + 1.5), (SU + 0.35, SV, B0 + 1.72), (KU - 0.2, SV, B0 + 1.45), (KU, SV, F + 0.8)], 0.055)
barrel(KU, SV, 0.3, 0.82)
m.solid((SU + 0.6, SV - 0.1, F + 0.8), (WU - 0.3, SV + 0.1, F + 1.3))  # nobody walks between the pipes
coil = [(KU + 0.1, SV, F + 0.8), (KU + 0.25, SV, F + 1.85), (WU, SV + 0.26, F + 1.72)]
for k in range(1, 37):
    a = math.pi / 2 + k * math.pi / 5
    coil.append((WU + 0.26 * math.cos(a), SV + 0.26 * math.sin(a), F + 1.72 - 0.026 * k))
pipe(coil[:14], 0.028, sides=4, caps=True)  # people look into the bends of its upper half
pipe(coil[13:], 0.028, sides=4)
barrel(WU, SV, 0.46, 0.95, (90, 130, 140))
pipe([coil[-1], (WU, SV + 0.3, F + 0.55), (WU, SV + 0.62, F + 0.46)], 0.026)
jug(WU, SV + 0.66, F, 1.2)
m.rod((WU, SV + 0.66, F + 0.42), (WU, SV + 0.66, F + 0.52), 0.02, 'mn_copper', sides=8, caps=False, end_radius=0.1, inside=True)  # the funnel
m.solid((WU - 0.13, SV + 0.53, F), (WU + 0.13, SV + 0.79, F + 0.5))  # the jug under the spout
# The cold water: a barrel, a hose over three buckets into the worm barrel, and the hose out.
barrel(1.35, -8.45, 0.42, 1.05, (60, 90, 110))
for u, v, z in ((2.05, -7.75, 0.28), (2.0, -6.9, 0.5), (1.75, -6.45, 0.72)):
    lathe(m, u, v, [(F + z - 0.28, 0.12), (F + z, 0.15)], STEEL, (130, 130, 134), sides=8)
    disc(u, v, F + z - 0.003, 0.15, 'mn_white', (60, 90, 110), sides=8)
    if z > 0.3:
        crate(u, v, F, (0.34, 0.34, z - 0.28), solid=False)
    m.solid((u - 0.15, v - 0.15, F), (u + 0.15, v + 0.15, F + z))
pipe([(1.55, -8.2, F + 0.98), (2.05, -7.75, F + 0.36), (2.0, -6.9, F + 0.58), (1.75, -6.45, F + 0.8), (1.3, -6.25, F + 1.02)], 0.03, 'mn_white', (44, 40, 38), 5)
pipe([(0.72, -6.3, F + 0.2), (0.5, -7.3, F + 0.04), (1.1, -8.1, F + 0.2)], 0.028, 'mn_white', (44, 40, 38), 5)
m.solid((1.4, -8.2, F), (2.15, -6.4, F + 0.5))  # the hose over the buckets
m.solid((0.45, -8.1, F), (1.15, -6.3, F + 0.25))
# Three barrels of mash along the south-west corner, with a paddle.
for u, v, colour in ((-4.15, -8.5, (196, 164, 84)), (-3.15, -8.55, (172, 140, 76)), (-4.18, -7.45, (208, 180, 96))):
    barrel(u, v, 0.45, 0.98, colour)
pipe([(-3.15, -8.55, F + 0.85), (-2.75, -8.9, F + 1.55)], 0.022, WOOD, (180, 140, 90), 5, caps=True)
box((-3.26, -8.62, F + 0.9), (-3.06, -8.5, F + 0.95), colour=(180, 140, 90))
# Firewood under the west window side.
for row, count in enumerate((7, 6, 5)):
    for k in range(count):
        v = -4.6 + 0.19 * k + 0.095 * row
        z = F + 0.1 + 0.165 * row
        m.rod((-4.68, v, z), (-4.2, v, z), 0.095, WOOD, (120 + 8 * ((k + row) % 3), 88, 60), sides=5, caps=False)
        m.face([np.array((-4.2, v, z)) + q * 0.095 for q in sets._ring(np.array((1.0, 0, 0)), 5)[:-1]], (1, 0, 0), WOOD, (240, 206, 150))
m.solid((-4.7, -4.7, F), (-4.2, -3.35, F + 0.52))
# Sacks of corn and sugar.
for u, v, z, word in ((4.35, -3.0, 0, 'CORN'), (4.35, -3.65, 0, 'CORN'), (4.35, -4.3, 0, 'SUGAR'), (4.38, -3.32, 0.6, 'CORN'), (4.38, -3.98, 0.6, 'SUGAR'),
                      (4.33, -4.92, 0, 'SUGAR')):
    full_sack(u, v, F + z, word, 180)
m.solid((4.05, -5.2, F), (EAST, -2.7, F + 1.1))
for u, v, word in ((3.9, -8.55, 'CORN'), (3.25, -8.6, 'CORN'), (2.55, -8.65, 'SUGAR')):
    full_sack(u, v, F, word, 90)
    m.solid((u - 0.27, v - 0.27, F), (u + 0.27, v + 0.27, F + 0.6))
# Jugs with corks along the wall to the shop.
for z in (F + 0.02, F + 0.78):
    box((-4.5, S_N - 0.34, z - 0.03 + 0.03), (-0.9, S_N, z + 0.03), colour=(140, 108, 76))
    for k in range(10):
        if rnd.random() < 0.9:
            jug(-4.3 + 0.36 * k, S_N - 0.17, z + 0.03, rnd.uniform(0.85, 1.05))
for u in (-4.5, -2.7, -0.9):
    box((u - 0.025, S_N - 0.34, F), (u + 0.025, S_N, F + 0.81), colour=(110, 84, 60))
m.solid((-4.55, S_N - 0.36, F), (-0.85, S_N, F + 1.15))
# Red cloth over the best crate, and more jugs in crates.
crate(0.1, S_N - 0.25, F, (0.6, 0.42, 0.34))
box((-0.22, S_N - 0.47, F + 0.34), (0.42, S_N - 0.03, F + 0.37), 'mn_burlap', (190, 50, 44))
crate(0.9, S_N - 0.25, F, (0.6, 0.42, 0.34))
for k in range(4):
    jug(0.72 + 0.12 * k, S_N - 0.25 + 0.06 * (-1) ** k, F + 0.02, 0.85)
# The table with the ledger, before the east window, and the note.
table(3.7, -5.95, 0.62, 1.1)
box((3.48, -6.26, F + 0.74), (3.92, -5.74, F + 0.765), colour=(90, 40, 30))
flat(m, 'ledger', 3.7, -6.0, F + 0.768, 0.5, 0.36, 90)
pipe([(3.55, -5.62, F + 0.775), (3.8, -5.55, F + 0.775)], 0.007, 'mn_white', (60, 60, 90), 4)
jug(3.6, -5.55, F + 0.74, 0.8)
m.rod((3.85, -6.4, F + 0.74), (3.85, -6.4, F + 0.82), 0.035, 'mn_white', (220, 230, 230), sides=6)  # a glass to taste
panel(m, 'note', (EAST - 0.012, -4.82, F + 1.55), 180, 0.36, 0.29)
# The cot along the east wall.
for u in (3.82, 4.62):
    for v in (-7.95, -6.75):
        box((u - 0.03, v - 0.03, F), (u + 0.03, v + 0.03, F + 0.36), colour=(90, 68, 48))
box((3.78, -8.0, F + 0.36), (4.66, -6.70, F + 0.48), 'mn_burlap', (170, 170, 150), solid=True)
box((3.9, -7.98, F + 0.48), (4.54, -7.66, F + 0.57), 'mn_white', (200, 190, 170))
box((3.77, -7.3, F + 0.48), (4.67, -6.72, F + 0.515), 'mn_burlap', (150, 70, 56))
m.solid((3.78, -8.0, F), (4.66, -6.70, F + 0.36))

# The west window is boarded from inside. Between two boards is the peephole, at the height of the eyes, towards the track.
for z0, z1 in ((SILL - 0.08, F + 1.64), (F + 1.73, F + 2.02), (F + 2.05, F + 2.34), (F + 2.37, F + 2.66), (F + 2.69, HEAD + 0.1)):
    jog = rnd.uniform(-0.05, 0.05)
    box((WEST + 0.035, -6.58 + jog, z0), (WEST + 0.07, -5.04 + jog, z1), colour=(132 + rnd.randint(-14, 14), 104, 76))
    for v in (-6.5, -5.12):
        m.rod((WEST + 0.07, v, (z0 + z1) / 2), (WEST + 0.078, v, (z0 + z1) / 2), 0.012, STEEL, (80, 70, 60), sides=5)
panel(m, 'road', (WEST + 0.012, -4.72, F + 1.68), 0, 0.3, 0.15)
# The alarm: a cord from the west window along the ceiling to a tin can with nails in it, over the table.
pipe([(WEST + 0.06, -5.2, F + 2.55), (-4.3, -5.3, CEILING - 0.06), (3.9, -5.95, CEILING - 0.06), (3.9, -5.95, F + 2.35)], 0.006, 'mn_white', (150, 120, 80), 3)
m.rod((3.9, -5.95, F + 2.18), (3.9, -5.95, F + 2.35), 0.06, STEEL, (190, 190, 196), sides=8)
for k in range(3):
    m.rod((3.86 + 0.04 * k, -5.95, F + 2.08), (3.87 + 0.035 * k, -5.94, F + 2.2), 0.007, STEEL, (90, 80, 70), sides=3)


# Sacks nailed over the other windows of the still, with a gap that lets some light in.
def curtain(side, a, b, cover):
    axis, _, inner = WALL_AT[side]
    inward = 1 if inner > 0 else -1
    d = inner - inward * 0.045
    low, high = SILL - 0.1, HEAD + 0.08
    for t0, t1 in ((a - 0.1, a - 0.1 + (b - a) * cover), (b + 0.1 - (b - a) * cover * 0.8, b + 0.1)):
        for k in range(3):
            s0, s1 = t0 + (t1 - t0) * k / 3, t0 + (t1 - t0) * (k + 1) / 3
            e0, e1 = d - inward * 0.035 * (k % 2), d - inward * 0.035 * ((k + 1) % 2)
            q = [(s0, e0, low + 0.07 * (k % 2)), (s1, e1, low + 0.07 * ((k + 1) % 2)), (s1, e1, high), (s0, e0, high)]
            q = [(x, y, z) if axis == 1 else (y, x, z) for x, y, z in q]
            for way in (-inward, inward):  # the sack is seen from the room and through the window
                m.face(q, (0, way, 0) if axis == 1 else (way, 0, 0), 'mn_burlap', tile=0.5)
    pipe([(a - 0.15, d, high), (b + 0.15, d, high)] if axis == 1 else [(d, a - 0.15, high), (d, b + 0.15, high)], 0.012, WOOD, (110, 84, 60), 4)


curtain('south', -3.00, -1.50, 0.55)
curtain('south', 1.48, 2.95, 0.55)
curtain('east', -6.46, -5.10, 0.52)
for u, v in ((-2.9, -4.1), (2.6, -5.0)):
    lantern(u, v)

m.make()
g.make(glass=True)

# ---------------------------------------------------------------------------------------------- the things of the game
CHAIR = 2120  # a wooden dining chair with its front at -x


def game(number, u, v, spin, z=F, solid=True):
    thing = kit.game(number, u, v, z, spin)
    if solid:
        kit.solid_game(thing, u, v)
    return thing


def seat(number, u, v, look, front):
    """A seat that looks towards `look` degrees. front: the side of the model to which a person on it looks."""
    return game(number, u, v, look - front)


ROCKER, ROCKER_LOOK = (-2.5, 0.78), 150  # towards the stove
rocker = kit.game(2096, *ROCKER, F, ROCKER_LOOK - 270)
kit.solid_game(rocker, *ROCKER)
seat(CHAIR, -2.72, 4.5, 0, 180)
seat(CHAIR, -1.08, 4.5, 180, 180)
seat(CHAIR, 4.32, -5.95, 180, 180)
# The bed of the two, with its head at the east wall.
sets.bed(p, B(EAST, 4.45, F), 180 + TURN, model=1794, stands=0, lamp=False, rug=None, seed=5)
# The jam kitchen along the north wall, between the two windows, with the pots on the cooker.
kitchen = sets.kitchen(p, B(-0.05, NORTH - 0.02, F), 270 + TURN, units=('small', 'cooker', 'sink'), style='green', splash=None,
                       wall_shelf=False, things=0, seed=8)
pots = sets.Set(p, 'pots', (0, 0, 0), TURN - 90, 3)
m = pots.mesh
for u, radius, high, colour in ((-0.26, 0.17, 0.22, (170, 176, 184)), (0.17, 0.13, 0.15, (60, 80, 130))):
    z = F + 1.0
    m.rod((u, 6.42, z), (u, 6.42, z + high), radius, STEEL, colour, sides=10, caps=False)
    disc(u, 6.42, z + high - 0.003, radius * 0.99, 'mn_white', (170, 60, 46))
    m.rod((u - radius - 0.07, 6.42, z + high - 0.03), (u - radius, 6.42, z + high - 0.03), 0.012, STEEL, sides=4)
pipe([(0.17, 6.42, F + 1.15), (0.3, 6.2, F + 1.32)], 0.012, WOOD, (180, 140, 90), 4)  # the spoon
m.make()

# ---------------------------------------------------------------------------------------------- the porch and the sign
porch = sets.Set(p, 'porch', (0, 0, 0), TURN - 90, 9)
m = porch.mesh
sign = sets.Set(p, 'sign', (0, 0, 0), TURN - 90, 4).mesh
for low, high in (((-5.45, 0.56, 1.5), (-5.38, 1.56, 2.06)),):
    sign.box(low, high, WOOD, (110, 80, 54))
panel(sign, 'open', (-5.456, 1.06, 1.78), 180, 0.94, 0.47)
crate(-5.75, 1.15, F, (0.55, 0.8, 0.42), None)
for k, jam in enumerate(('PEACH', 'APRICOT', 'STRAWBERRY', 'PLUM', 'PEACH', 'BLACKBERRY')):
    jar(-5.75, 0.82 + 0.14 * k, F + 0.42, jam, 180)
crate(-5.8, -1.75, F, (0.55, 0.55, 0.45), 'jars')
table(-6.35, 4.0, 0.55, 0.55, 0.55)
jug(-6.35, 4.0, F + 0.55, 0.7)
# A woodpile under the lean-to, which hides the second door from the side of the track.
for row, count in enumerate((6, 6, 5, 4)):
    for k in range(count):
        u = -2.55 + 0.21 * k + 0.1 * (row % 2) + 0.1 * (row // 2)
        m.rod((u, -10.95, -0.12 + 0.18 * row), (u, -10.35, -0.12 + 0.18 * row), 0.1, WOOD, (96 + 8 * ((k + row) % 3), 76, 56), sides=5)
m.solid((-2.65, -10.95, -0.25), (-1.3, -10.35, 0.55))
for mesh, group in ((porch.mesh, 'porch'), (sign, 'sign')):
    thing = p.make([mesh.part()], B(0, 0, 0), mesh.collision, rows=R @ building.rows)
    thing.outside = True

m = porch.mesh
PORCH_CHAIR = (-6.55, 3.1)
chair = game(CHAIR, *PORCH_CHAIR, 180 - 180)
chair.rows = sets.turn(TURN) @ building.rows  # its front, -x, looks west at the track
chair.outside = True

# ---------------------------------------------------------------------------------------------- people
h = life.Home(p)
for name, u, v in (('street', -10.4, 3.2), ('ramp foot', -10.4, 1.55), ('ramp 1', -10.4, 0.2), ('ramp 2', -10.4, -1.2), ('ramp 3', -10.4, -2.6), ('ramp 4', -10.4, -3.8), ('ramp top', -10.4, -5.0), ('landing', -7.4, -6.2), ('porch', -6.4, -0.4), ('chair side', -7.65, 3.1),
                   ('inside', -3.9, -0.35), ('middle', -0.4, -0.1), ('before counter', 0.7, -1.7), ('corner', 2.6, -1.7), ('behind', 2.65, 0.2),
                   ('by the stove', -3.5, 0.3), ('rocker side', -3.4, 1.05), ('way', -0.18, 1.8), ('kitchen', -0.18, 3.3), ('by the range', 0.0, 5.4), ('by the table', -1.55, 3.45),
                   ('by the bed', 1.9, 3.0), ('door shop', 3.4, -1.6), ('door still', 3.4, -3.3), ('still east', 2.7, -4.6),
                   ('by the ledger', 3.6, -4.95), ('by the still', -0.6, -4.6), ('peep way', -3.2, -4.9)):
    h.point(name, *B(u, v)[:2], {'street': -1.52, 'ramp foot': -1.2, 'ramp 1': -0.93, 'ramp 2': -0.64, 'ramp 3': -0.36, 'ramp 4': -0.11}.get(name, F))
h.link('street', 'ramp foot', 'ramp 1', 'ramp 2', 'ramp 3', 'ramp 4', 'ramp top', 'landing', 'porch', 'inside', 'middle', 'before counter', 'corner', 'behind')
h.link('porch', 'chair side')
h.link('middle', 'way', 'kitchen', 'by the range')
h.link('kitchen', 'by the table')
h.link('middle', 'by the stove', 'rocker side')
h.link('kitchen', 'by the bed')
h.link('corner', 'door shop', 'door still', 'still east', 'by the still', 'peep way')
h.link('still east', 'by the ledger')


def spot(name, point, u, v, look, action, up=0.0, z=F):
    a = math.radians(look + TURN)
    h.spot(name, point, B(u, v)[:2], (math.cos(a), math.sin(a)), action, z, up=up)


spot('counter', 'behind', 2.35, 0.3, 180, 'stand')
spot('range', 'by the range', -0.1, 5.6, 90, 'wash')
spot('labels', 'by the table', -1.9, 3.75, 90, 'stand')
spot('rocker', 'rocker side', *ROCKER, ROCKER_LOOK, 'sit', up=0.08)
spot('bed', 'by the bed', 3.6, 3.95, 270, 'sleep_right', up=-0.09)
spot('porch chair', 'chair side', *PORCH_CHAIR, 180, 'sit', up=0.08)
spot('still', 'by the still', -1.1, -4.75, 250, 'look')
spot('ledger', 'by the ledger', 3.6, -4.95, 270, 'look')
spot('peephole', 'peep way', -4.05, -5.8, 180, 'stand')
for u, v in ((-15.0, 12.0), (-20.0, 4.0)):
    at = B(u, v)
    ground = max(z for t, found in scene.ground([p.world((at[0], at[1], 3))[0]]).items() for _, z in found if 'fir' not in t.name)
    h.away(at[0], at[1], ground - building.position[2])
h.away_during('CPRACE', 'TRIA')
h.person(197, 'woman', {6: 'range', 9: 'counter', 12: 'labels', 14: 'counter', 18: 'range', 19: 'rocker', 22: 'bed'})
h.person(161, 'man', {6: 'bed', 13: 'porch chair', 19: 'still', 23: 'ledger', 1: 'still', 3: 'peephole', 4: 'still'})

p.goals = {'the shop': p.world(B(-1.5, 0.0, F + 1))[0], 'behind the counter': p.world(B(2.6, 0.2, F + 1))[0],
           'the kitchen': p.world(B(-0.3, 3.6, F + 1))[0], 'the still': p.world(B(-0.2, -4.2, F + 1))[0],
           'the peephole': p.world(B(-3.8, -5.6, F + 1))[0]}

# ---------------------------------------------------------------------------------------------- checks and pictures
# The round logs outside are cut roughly around the windows in the model of the game. Through the west and east windows we see the
# back of those cut ends. The faces are the game's, and they are in our model only because we cut the second door through it. We
# explain only the two planes of the logs, which are outside the walls.
for where in ('(-1638.6', '(-1628.2'):
    p.explain('one-sided: a surface near %s' % where, 'the cut ends of the logs of the game, seen through a window')
EYES = [p.world(B(u, v, F + 1.65))[0] for u, v in ((-3.9, -0.3), (0.3, 0.3), (2.8, 0.6), (-0.2, 3.2), (-2.8, 5.4), (2.0, 5.0),
                                                     (3.4, -3.3), (-0.3, -4.4), (-3.2, -6.3), (0.0, -8.0), (2.8, -7.0))]

VIEWS = {
    'front': ((-10.4, -3.6, 1.75), (-4.9, 0.9, 1.35)),
    'door': ((-8.2, -1.6, F + 1.65), (-4.9, 0.3, F + 1.3)),
    'shop': ((-4.3, -0.4, F + 1.75), (2.2, 0.0, F + 1.0)),
    'shop_secret': ((0.2, 1.8, F + 1.75), (1.8, -2.35, F + 1.0)),
    'shop_stove': ((0.2, -1.6, F + 1.75), (-3.4, 1.8, F + 0.8)),
    'counter': ((0.0, 0.9, F + 1.7), (2.6, -0.1, F + 1.0)),
    'kitchen': ((-0.2, 2.75, F + 1.8), (-0.6, 6.5, F + 0.9)),
    'kitchen_bed': ((-3.2, 3.3, F + 1.8), (3.6, 4.8, F + 0.7)),
    'kitchen_west': ((1.2, 5.8, F + 1.8), (-4.3, 3.6, F + 0.9)),
    'still': ((3.4, -2.9, F + 1.85), (-0.9, -6.6, F + 0.9)),
    'still_jugs': ((0.6, -6.9, F + 1.9), (-2.6, -2.5, F + 0.7)),
    'still_table': ((1.4, -3.4, F + 1.8), (4.2, -6.4, F + 0.8)),
    'still_back': ((-3.4, -3.6, F + 1.85), (1.4, -8.3, F + 0.8)),
    'mash': ((-0.6, -5.0, F + 1.9), (-4.4, -8.6, F + 0.6)),
    'peephole': ((-2.6, -4.8, F + 1.7), (-4.7, -5.9, F + 1.5)),
    'ledger': ((3.98, -6.0, F + 1.35), (3.66, -6.0, F + 0.77)),
    'hatch': ((2.2, -13.3, 1.7), (-0.4, -9.4, 1.0)),
    'window_north': ((1.9, 10.2, 2.2), (0.9, 5.5, 1.4)),
    'window_west': ((-8.0, 5.4, F + 1.7), (-4.7, 4.3, F + 1.6)),
    'window_south': ((2.6, -12.0, 1.9), (1.8, -8.0, 1.5)),
}


def draw_views(names=None, size=(1600, 1000), tag=''):
    things = [t for t in scene.around(*p.world((0, 0, 0))[0][:2], 90) if t.parts and t.name not in {t.name for t in p.context}]
    things = p.things() + things
    for name, (eye, target) in VIEWS.items():
        if names is None or name in names:
            scene.picture(things, p.world(B(*eye))[0], p.world(B(*target))[0], size, fov=80, swings=p).save(os.path.join(OUT, 'view_%s%s.png' % (name, tag)))


def plan(name='plan', cut_at=2.2):
    """The floor from above with the circles of the doors."""
    eye, target = p.world(B(-0.5, -1.2, 46.0))[0], p.world(B(-0.5, -1.2, 0.0))[0]
    up = p.world(B(0, 1, 0))[0] - p.world(B(0, 0, 0))[0]
    scene.picture(p.things(), eye, target, (1000, 1600), fov=30, cut=p.world((0, 0, cut_at))[0][2], up=up, swings=p).save(os.path.join(OUT, name + '.png'))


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
