"""The pottery of the two Pruitt sisters, in the plank house with a porch at the end of a dirt track in the east of Flint County.

The sisters have not spoken to each other for years and still share one room. A white line on the floor divides it exactly. Ruth's
side, to the left of someone who comes in, is blue and Ida's side is brown. Each has her wheel, shelves, drying boards, kettle,
radio and cash box. The one kiln stands on the line, with the timetable that both have signed. Above the back window a small shelf
sits on the line, with a bowl that is half blue and half brown.

The model des_westrn11_ is on the map twice, so the changed one has its own number and a Swap line. The ground inside the house
rises up to 55 cm above the porch floor, so we cut the land model cuntwland59b under the house. It is on the map once.

All positions are in the frame of the building: x to the right of someone who comes in, y from the porch to the back, z from the
floor of the porch."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import life
import music
import scene
import sets
from place import Place

p = Place('PotteryKiln', 'des_westrn11_', (-420.4, -1756.2), 100600)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'PotteryKiln')

WEST, EAST, FRONT, BACK = -1.9, 1.9, -2.9, 4.17  # the inner faces of our walls
F, CEILING = 0.02, 2.56
DOOR = (-1.42, -0.53)  # the opening of the door along x
# The painted windows of the building, which become real: wall, from and to along it, bottom and top.
WINDOWS = {'front': (0.28, 1.02, 0.87, 2.2), 'left': (2.67, 3.41, 0.87, 2.2), 'right': (0.49, 1.36, 0.6, 2.15), 'back': (-0.2, 0.54, 0.87, 2.2)}
KILN = (0.0, 1.95)
BLUE, BROWN = (78, 112, 178), (146, 94, 54)
SIDE_OF = {-1: BLUE, 1: BROWN}


# ---------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, seed=1, amount=6):
    noise = np.random.default_rng(seed).normal(0, amount, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image.convert('RGB')) + noise, 0, 255).astype(np.uint8))


def planks(colour, seam, width, seed, upright=True):
    image = Image.new('RGB', (256, 256), colour)
    d = ImageDraw.Draw(image)
    rnd = random.Random(seed)
    for i, x in enumerate(range(0, 256, width)):
        shade = rnd.randint(-10, 8)
        d.rectangle((x, 0, x + width - 1, 255), fill=tuple(c + shade for c in colour))
        d.line((x, 0, x, 255), fill=seam, width=3)
        y = rnd.randint(20, 230)
        d.line((x, y, x + width - 1, y), fill=seam, width=2)
        for _ in range(9):
            gx, gy = x + rnd.randint(4, width - 4), rnd.randint(0, 220)
            d.line((gx, gy, gx + rnd.randint(-2, 2), gy + rnd.randint(12, 34)), fill=tuple(c - 22 for c in colour))
    image = grain(image, seed, 5)
    return image if upright else image.rotate(90)


p.texture('pk_wall', planks((222, 218, 208), (160, 154, 142), 32, 3), plain=True)
p.texture('pk_floor', planks((150, 122, 92), (84, 64, 46), 43, 5), plain=True)
p.texture('pk_white', grain(Image.new('RGB', (64, 64), (236, 234, 228)), 6, 7), plain=True)
for name, colour in (('pk_cloth_blue', (70, 100, 164)), ('pk_cloth_brown', (150, 96, 56))):
    cloth = Image.new('RGB', (128, 128), colour)
    d = ImageDraw.Draw(cloth)
    for k in range(0, 128, 16):
        d.line((k, 0, k, 127), fill=tuple(c + 22 for c in colour), width=3)
    d.rectangle((0, 104, 127, 112), fill=(226, 218, 196))
    p.texture(name, grain(cloth, 4, 7), plain=True)

SHEET = {}  # name -> (texture, left, top, width, height) in pixels of 1024
glaze_sheet = Image.new('RGB', (1024, 128))
sheet = Image.new('RGB', (1024, 1024), (228, 218, 190))
draw = ImageDraw.Draw(sheet)


def cell(name, left, top, width, height, ground=(232, 224, 198)):
    SHEET[name] = ('pk_sheet', left, top, width, height)
    draw.rectangle((left, top, left + width - 1, top + height - 1), fill=ground)
    return left, top, width, height


def words(x, y, text, face, fill, width):
    assert draw.textlength(text, font=face) <= width * 0.92, (text, 'runs over its paper')
    draw.text((x, y), text, font=face, fill=fill, anchor='mm')


# The glazes: a pale rim, the body with specks, runs of darker glaze and the bare clay of the foot.
CLAY_FOOT = (172, 132, 100)
GLAZES = {'cobalt': ((34, 62, 150), (150, 176, 222)), 'sky': ((112, 160, 200), (214, 230, 236)), 'slate': ((62, 96, 128), (156, 186, 196)),
          'tenmoku': ((66, 38, 24), (150, 96, 50)), 'honey': ((166, 112, 46), (224, 190, 116)), 'rust': ((136, 62, 34), (206, 142, 86)),
          'green_clay': ((142, 140, 132), (166, 164, 156)), 'bisque': ((206, 160, 126), (222, 184, 150))}
BLUES, BROWNS = ('cobalt', 'sky', 'slate'), ('tenmoku', 'honey', 'rust')
rng = random.Random(8)
for i, (name, (body, rim)) in enumerate(GLAZES.items()):
    x, y, w, h = 128 * i, 0, 128, 128
    SHEET[name] = ('pk_glaze', x, y, w, h)
    draw = ImageDraw.Draw(glaze_sheet)
    draw.rectangle((x, y, x + w - 1, y + h - 1), fill=body)
    for _ in range(500):
        sx, sy = x + rng.randrange(w - 2), y + rng.randrange(h - 2)
        k = rng.choice((-30, -18, 22, 40))
        draw.rectangle((sx, sy, sx + 1, sy + 1), fill=tuple(max(0, min(255, c + k)) for c in body))
    draw.rectangle((x, y, x + w - 1, y + 9), fill=rim)
    for k in range(9):
        sx = x + 8 + 14 * k
        draw.line((sx, y + 8, sx, y + rng.randint(14, 46)), fill=rim, width=rng.choice((3, 5)))
    if name not in ('green_clay', 'bisque'):
        draw.rectangle((x, y + 108, x + w - 1, y + h - 1), fill=CLAY_FOOT)
        for k in range(8):
            draw.ellipse((x + 16 * k - 2, y + 96, x + 16 * k + 16, y + rng.randint(108, 118)), fill=body)

p.texture('pk_glaze', grain(glaze_sheet, 9, 3), plain=True)
draw = ImageDraw.Draw(sheet)

# The timetable of the kiln.
INK_BLUE, INK_BROWN = (30, 50, 150), (120, 60, 20)
x, y, w, h = cell('timetable', 0, 128, 384, 512, (236, 232, 214))
draw.rectangle((x + 130, y + 6, x + 254, y + 30), fill=(150, 150, 154))  # the clip of the board
words(x + w / 2, y + 66, 'THE KILN', font(52, 'georgiab'), (40, 34, 30), w)
words(x + 150, y + 116, '7 - 12', font(30), (40, 34, 30), 120)
words(x + 290, y + 116, '1 - 6', font(30), (40, 34, 30), 120)
for k, day in enumerate(('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat')):
    top = y + 140 + 46 * k
    draw.line((x + 14, top, x + w - 14, top), fill=(110, 100, 90), width=2)
    draw.text((x + 24, top + 23), day, font=font(28), fill=(40, 34, 30), anchor='lm')
    words(x + 150, top + 23, 'Ruth', font(32, 'Inkfree'), INK_BLUE, 120)
    words(x + 290, top + 23, 'Ida', font(32, 'Inkfree'), INK_BROWN, 120)
for lx in (84, 218):
    draw.line((x + lx, y + 100, x + lx, y + 416), fill=(110, 100, 90), width=2)
draw.line((x + 14, y + 416, x + w - 14, y + 416), fill=(110, 100, 90), width=2)
words(x + 100, y + 462, 'R. Pruitt', font(30, 'segoesc'), INK_BLUE, 180)
words(x + 290, y + 462, 'I. Pruitt', font(30, 'segoesc'), INK_BROWN, 180)

# The sign on the gable, blue to the left of the line and brown to the right.
x, y, w, h = cell('sign', 384, 128, 640, 128, tuple(BLUE))
draw.rectangle((x + 320, y, x + w - 1, y + h - 1), fill=BROWN)
draw.line((x + 320, y, x + 320, y + h), fill=(244, 240, 228), width=8)
words(x + 160, y + 66, 'PRUITT', font(66, 'georgiab'), (244, 236, 214), 320)
words(x + 480, y + 66, 'POTTERY', font(56, 'georgiab'), (244, 236, 214), 320)

x, y, w, h = cell('card', 384, 256, 320, 224, (240, 234, 214))
for k, (line, ink) in enumerate((('Blue pots:', INK_BLUE), ('pay RUTH.', INK_BLUE), ('Brown pots:', INK_BROWN), ('pay HER.', INK_BLUE))):
    words(x + w / 2, y + 30 + 54 * k, line, font(42, 'Inkfree'), ink, w)
for name, left, ink, rows in (('prices_blue', 704, INK_BLUE, ('Mug  $3', 'Bowl  $5', 'Plate  $6', 'Jug  $12')),
                              ('prices_brown', 864, INK_BROWN, ('Mugs $3', 'Bowls $5', 'Plates $6', 'Jugs $12'))):
    x, y, w, h = cell(name, left, 256, 160, 224, (238, 230, 206))
    for k, line in enumerate(rows):
        words(x + w / 2, y + 36 + 50 * k, line, font(30, 'Inkfree' if left == 704 else 'segoeprb'), ink, w)
for name, left, ground in (('dial_on', 384, (244, 200, 110)), ('dial_off', 576, (96, 90, 78))):
    x, y, w, h = cell(name, left, 480, 192, 96, ground)
    for k in range(13):
        draw.line((x + 14 + 13.6 * k, y + 20, x + 14 + 13.6 * k, y + 44 - 8 * (k % 2)), fill=(40, 30, 18), width=3)
    draw.line((x + 72, y + 12, x + 72, y + 60), fill=(170, 30, 24), width=4)
    words(x + w / 2, y + 74, '88  94  102  108', font(20), (40, 30, 18), w)
x, y, w, h = cell('controls', 768, 480, 128, 160, (70, 72, 76))
for k, label in enumerate(('LOW', 'HIGH')):
    draw.ellipse((x + 16 + 56 * k, y + 30, x + 56 + 56 * k, y + 70), fill=(24, 24, 26), outline=(190, 190, 196), width=3)
    draw.line((x + 36 + 56 * k, y + 50, x + 46 + 56 * k, y + 36), fill=(230, 230, 230), width=4)
    words(x + 36 + 56 * k, y + 96, label, font(18), (230, 230, 230), 56)
draw.ellipse((x + 54, y + 120, x + 74, y + 140), fill=(236, 90, 30))
x, y, w, h = cell('calendar_blue', 0, 640, 192, 256, (236, 232, 220))
x2, y2, _, _ = cell('calendar_brown', 192, 640, 192, 256, (236, 232, 220))
for cx0, cy0, colour in ((x, y, BLUE), (x2, y2, BROWN)):
    draw.rectangle((cx0, cy0, cx0 + 191, cy0 + 56), fill=colour)
    words(cx0 + 96, cy0 + 28, 'JUNE 1992', font(24), (244, 236, 218), 192)
    for k in range(30):
        cx, cy = cx0 + 22 + 25 * ((k + 1) % 7), cy0 + 80 + 34 * ((k + 1) // 7)
        draw.text((cx, cy), str(k + 1), font=font(15, 'arial'), fill=(40, 38, 36), anchor='mm')
p.texture('pk_sheet', grain(sheet, 7, 3))


def uv_of(name):
    texture, x, y, w, h = SHEET[name]
    tall = 128 if texture == 'pk_glaze' else 1024
    return ((x + 1.5) / 1024, (y + 1.5) / tall, (x + w - 1.5) / 1024, (y + h - 1.5) / tall)


# ---------------------------------------------------------------------------------------------- the building and the land
def open_up(q, low, high):
    return [cut.part(part, low, high) for part in q]


holes = [((-1.491, -3.02, -0.01), (-0.459, -2.84, 2.201))]  # the painted door with its frame
for side, (a, b, z0, z1) in WINDOWS.items():
    across = {'front': (-3.02, -2.89), 'back': (4.15, 4.29), 'left': (-2.02, -1.88), 'right': (1.88, 2.02)}[side]
    if side in ('front', 'back'):
        holes.append(((a - 0.001, across[0], z0 - 0.001), (b + 0.001, across[1], z1 + 0.001)))
    else:
        holes.append(((across[0], a - 0.001, z0 - 0.001), (across[1], b + 0.001, z1 + 0.001)))
parts, solid = building.parts, building.collision
for low, high in holes:
    parts, solid = open_up(parts, low, high), cut.collision(solid, low, high)
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_pottery_house')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

land = next(t for t in p.context if t.name == 'cuntwland59b')
under = ((-1.98, -2.98, -1.5), (1.98, 4.25, 1.2))
to_land = dict(rows=building.rows @ land.rows.T, origin=land.local(p.world((0, 0, 0)))[0])
land_cut = scene.Thing(land.name, land.archive, land.position, land.rows, [cut.part(q, *under, **to_land) for q in land.parts],
                       cut.collision(land.collision, *under, **to_land), land.number, land.quaternion)
p.context[p.context.index(land)] = land_cut


# ---------------------------------------------------------------------------------------------- drawing helpers
def frame_set(label, seed):
    """A set whose frame is the frame of the building."""
    return sets.Set(p, label, (0, 0, 0), -90, seed)


kit = frame_set('pottery', 3)
m = kit.mesh
WOOD, STEEL = sets.WOOD, sets.STEEL
rnd = random.Random(21)


def box(low, high, texture=WOOD, colour=(255, 255, 255), solid=False, tile=1.0, mesh=None, **more):
    (mesh or m).box(low, high, texture, colour, tile, solid, **more)


def panel(name, middle, facing, width, height, mesh=None, light=1.0):
    """A picture of the sheet, upright, seen from `facing` degrees (0 is +x, 90 is +y)."""
    a = math.radians(facing)
    out = np.array((math.cos(a), math.sin(a), 0.0))
    right, up = np.array((-out[1], out[0], 0.0)) * width / 2, np.array((0, 0, height / 2))
    c = np.asarray(middle, float)
    u0, v0, u1, v1 = uv_of(name)
    (mesh or m).face([c - right - up, c + right - up, c + right + up, c - right + up], out, 'pk_sheet',
                     uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=light)


def ring(x, y, z, r, sides=8, turn=0.0):
    return [np.array((x + r * math.cos(turn + k * 2 * math.pi / sides), y + r * math.sin(turn + k * 2 * math.pi / sides), z))
            for k in range(sides + 1)]


def disc(x, y, z, r, texture='pk_white', colour=(255, 255, 255), sides=8, turn=0.0, mesh=None):
    (mesh or m).face(ring(x, y, z, r, sides, turn)[:-1], (0, 0, 1), texture, colour, 0.6)


def drum(x, y, z0, z1, r0, r1, texture, colour, sides=8, turn=0.0, mesh=None, inward=False, light=None):
    low, high = ring(x, y, z0, r0, sides, turn), ring(x, y, z1, r1, sides, turn)
    for k in range(sides):
        out = (low[k] + low[k + 1]) / 2 - (x, y, z0)
        normal = (-out[0], -out[1], 0.0) if inward else (out[0], out[1], 0.0)
        (mesh or m).face([low[k], low[k + 1], high[k + 1], high[k]], normal, texture, colour, 0.5, light=light)


# Pots: (height, radius) from the foot to the rim, and the height of the floor inside. None: nobody can look in.
SHAPES = {
    'bowl': ([(0, 0.045), (0.035, 0.078), (0.085, 0.09)], 0.015),
    'wide': ([(0, 0.06), (0.04, 0.115), (0.075, 0.13)], 0.015),
    'plate': ([(0, 0.085), (0.026, 0.125)], 0.009),
    'mug': ([(0, 0.038), (0.095, 0.043)], 0.012),
    'jug': ([(0, 0.052), (0.08, 0.082), (0.17, 0.042), (0.225, 0.05)], 0.11),
    'vase': ([(0, 0.045), (0.11, 0.08), (0.21, 0.035), (0.25, 0.046)], 0.15),
    'jar': ([(0, 0.065), (0.06, 0.088), (0.15, 0.08), (0.18, 0.058)], 0.03),
    'crock': ([(0, 0.13), (0.16, 0.19), (0.34, 0.17), (0.42, 0.12)], 0.2),
}


def pot(x, y, z, shape, glaze, size=1.0, mesh=None, other=None, handle=None):
    """A pot of 8 sides with a glaze of the sheet, and its inside. other: the glaze of the half towards +x. handle: its direction in
    degrees; jugs and mugs have one."""
    mesh = mesh or m
    profile, floor = SHAPES[shape]
    profile = [(h * size, r * size) for h, r in profile]
    turn, top = math.pi / 2, profile[-1][0]
    for k in range(8):
        a0, a1 = turn + k * math.pi / 4, turn + (k + 1) * math.pi / 4
        mid = (a0 + a1) / 2
        out = (math.cos(mid), math.sin(mid), 0.0)
        u0, v0, u1, v1 = uv_of(other if other and math.cos(mid) > 0 else glaze)
        ua, ub = u0 + (u1 - u0) * (k % 4) / 4, u0 + (u1 - u0) * (k % 4 + 1) / 4
        point = lambda a, h, r: (x + r * math.cos(a), y + r * math.sin(a), z + h)
        for (h0, r0), (h1, r1) in zip(profile, profile[1:]):
            va, vb = v1 - (v1 - v0) * h0 / top, v1 - (v1 - v0) * h1 / top
            mesh.face([point(a0, h0, r0), point(a1, h0, r0), point(a1, h1, r1), point(a0, h1, r1)], out, 'pk_glaze',
                      uv=[(ua, va), (ub, va), (ub, vb), (ua, vb)], light=0.95 + 0.12 * math.cos(mid - 4.2))
        inner = profile[-1][1] - 0.009
        low = min(inner, profile[0][1])
        dim = (v1 - v0) * 0.45
        mesh.face([point(a0, floor * size, low), point(a1, floor * size, low), point(a1, top, inner), point(a0, top, inner)],
                  (-out[0], -out[1], 0.3), 'pk_glaze', uv=[(ua, v0 + dim), (ub, v0 + dim), (ub, v0 + 0.01), (ua, v0 + 0.01)], light=0.62)
        mesh.face([point(a0, top, inner), point(a1, top, inner), point(a1, top, profile[-1][1]), point(a0, top, profile[-1][1])],
                  (0, 0, 1), 'pk_glaze', uv=[(ua, v0 + 0.004)] * 4, light=1.1)
        mesh.face([point(a0, floor * size, low), point(a1, floor * size, low), (x, y, z + floor * size)], (0, 0, 1), 'pk_glaze',
                  uv=[(ua, v0 + dim)] * 3, light=0.55)
    if handle is not None:
        a = math.radians(handle)
        d = np.array((math.cos(a), math.sin(a), 0.0))
        c = np.array((x, y, z))
        r = max(r for _, r in profile)
        points = [c + d * profile[-1][1] + (0, 0, top * 0.88), c + d * (r + 0.042 * size) + (0, 0, top * 0.66), c + d * profile[0][1] * 1.3 + (0, 0, top * 0.25)]
        if shape == 'mug':
            points = [c + d * r + (0, 0, top * 0.82), c + d * (r + 0.032) + (0, 0, top * 0.5), c + d * r + (0, 0, top * 0.2)]
        for a_, b_ in zip(points, points[1:]):
            x0, y0, x1, y1 = uv_of(glaze)
            along = (b_ - a_) / np.linalg.norm(b_ - a_)
            side = np.cross(along, (-d[1], d[0], 0.0)) * 0.008
            wide = np.array((-d[1], d[0], 0.0)) * (0.006 if shape == 'mug' else 0.012)
            for n, off in ((side, side), (-side, -side)):
                mesh.face([a_ + off - wide, a_ + off + wide, b_ + off + wide, b_ + off - wide], n, 'pk_glaze', uv=[((x0 + x1) / 2, (y0 + y1) / 2)] * 4)
            for n in (wide, -wide):
                mesh.face([a_ + n - side, a_ + n + side, b_ + n + side, b_ + n - side], n, 'pk_glaze', uv=[((x0 + x1) / 2, (y0 + y1) / 2)] * 4)


def row(x, y0, y1, z, glazes, shapes, facing_in, gap=0.09):
    """Pots on a board that runs along y at x. facing_in: the direction of the handles towards the room, in degrees."""
    y = y0
    while True:
        shape = rnd.choice(shapes)
        profile = SHAPES[shape][0]
        size = rnd.choice((0.9, 1.0, 1.1))
        if shape == 'crock':
            size = min(size, 1.0)  # a bigger one does not go under the next board
        r = max(r for _, r in profile) * size
        if y + 2 * r > y1:
            return
        handle = facing_in + rnd.choice((-70, 70)) if shape in ('jug', 'mug') else None
        extra = 0.04 if handle is not None else 0.0
        at = y + r + extra
        if at + r + extra > y1:
            return
        glaze = rnd.choice(glazes)
        pot(x + rnd.uniform(-0.012, 0.012), at, z, shape, glaze, size, handle=handle)
        if shape == 'plate':
            for k in range(1, rnd.randint(2, 4)):
                pot(x, at, z + 0.022 * k, shape, glaze, size)
        y = at + r + extra + gap


# ---------------------------------------------------------------------------------------------- the shell of the room
def wall(axis, at, span, facing, holes_, colour):
    """A face of a wall at `at` on the axis (0 is x), seen towards `facing`, with holes (from, to, z from, z to)."""
    side = 1 - axis
    along = sorted({*span} | {min(max(h[i], span[0]), span[1]) for h in holes_ for i in (0, 1)})
    up = sorted({F, CEILING} | {min(max(h[i], F), CEILING) for h in holes_ for i in (2, 3)})
    normal = np.zeros(3)
    normal[axis] = facing
    for a0, a1 in zip(along, along[1:]):
        for z0, z1 in zip(up, up[1:]):
            if any(h[0] <= (a0 + a1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes_):
                continue
            c = np.full((4, 3), at, float)
            c[:, side] = [a0, a1, a1, a0]
            c[:, 2] = [z0, z0, z1, z1]
            m.face(c, normal, 'pk_wall', colour, 1.6)
            low, high = c.min(0), c.max(0)
            low[axis], high[axis] = sorted((at, at - facing * 0.05))
            m.solid(tuple(low), tuple(high))


BLUE_WALL, BROWN_WALL = (138, 172, 214), (204, 160, 116)
win = WINDOWS
wall(0, WEST, (FRONT, BACK), 1, [win['left']], BLUE_WALL)
wall(0, EAST, (FRONT, BACK), -1, [win['right']], BROWN_WALL)
wall(1, FRONT, (WEST, 0), 1, [(*DOOR, F, F + 2.07)], BLUE_WALL)
wall(1, FRONT, (0, EAST), 1, [win['front']], BROWN_WALL)
wall(1, BACK, (WEST, 0), -1, [win['back']], BLUE_WALL)
wall(1, BACK, (0, EAST), -1, [win['back']], BROWN_WALL)
for x0, x1 in ((-1.99, -0.035), (0.035, 1.99)):
    m.face([(x0, -2.99, F), (x1, -2.99, F), (x1, 4.26, F), (x0, 4.26, F)], (0, 0, 1), 'pk_floor', (255, 255, 255), 1.5)
m.face([(-0.035, -2.99, F), (0.035, -2.99, F), (0.035, 4.26, F), (-0.035, 4.26, F)], (0, 0, 1), 'pk_white', (255, 255, 255), 0.5, light=1.25)
m.solid((-1.99, -2.99, F - 0.12), (1.99, 4.26, F))
for x0, x1, colour in ((WEST, 0.0, (206, 214, 222)), (0.0, EAST, (224, 212, 192))):
    m.face([(x0, FRONT, CEILING), (x1, FRONT, CEILING), (x1, BACK, CEILING), (x0, BACK, CEILING)], (0, 0, -1), 'pk_wall', colour, 1.6, light=0.95)
for y in (-1.0, 1.1, 3.2):
    box((WEST, y - 0.06, CEILING - 0.07), (EAST, y + 0.06, CEILING), colour=(128, 98, 70), skip='Zxx')
for x, facing in ((WEST, 1), (EAST, -1)):  # skirting boards
    box((min(x, x + facing * 0.015), FRONT, F), (max(x, x + facing * 0.015), BACK, F + 0.08), colour=(110, 84, 62))

# ---------------------------------------------------------------------------------------------- the windows and the door
for side, at, facing, curtain in (('front', (0.65, FRONT, F), 90, BROWN), ('left', (WEST, 3.04, F), 0, BLUE),
                                  ('right', (EAST, 0.925, F), 180, BROWN), ('back', (0.17, BACK, F), 270, None)):
    a, b, z0, z1 = WINDOWS[side]
    sets.window(p, at, facing, width=b - a, sill=z0 - F, height=z1 - z0, wall=0.1, drapes='half' if curtain else None,
                cloth='pk_cloth_blue' if curtain == BLUE else 'pk_cloth_brown')

# The frame of the door, between the facade and our wall.
for x0, x1, z0, z1 in ((-1.5, DOOR[0], -0.02, 2.2), (DOOR[1], -0.45, -0.02, 2.2), (DOOR[0], DOOR[1], F + 2.07, 2.2)):
    box((x0, -3.015, z0), (x1, -2.893, z1), colour=(112, 86, 62), solid=True)
box((DOOR[0], -3.01, F - 0.04), (DOOR[1], -2.9, F + 0.004), colour=(96, 74, 54))
front_door = p.door('worn', (DOOR[0] - 0.03, -2.955, F), 0, (-95, 95))
p.opening((DOOR[0], -3.02, F), (DOOR[1], -2.9, F + 2.07), axis=1)


# ---------------------------------------------------------------------------------------------- the two halves
def cash_box(x, y, z, colour, side):
    box((x - 0.11, y - 0.15, z), (x + 0.11, y + 0.15, z + 0.085), STEEL, colour)
    box((x - 0.10, y - 0.14, z + 0.085), (x + 0.10, y + 0.14, z + 0.092), STEEL, (40, 38, 36))  # the gap under the lid
    box((x - 0.116, y - 0.156, z + 0.092), (x + 0.116, y + 0.156, z + 0.128), STEEL, colour)
    for dy in (-0.055, 0.055):
        box((x - 0.008, y + dy - 0.008, z + 0.128), (x + 0.008, y + dy + 0.008, z + 0.15), STEEL, (90, 92, 96))
    box((x - 0.012, y - 0.07, z + 0.15), (x + 0.012, y + 0.07, z + 0.164), STEEL, (90, 92, 96))  # the handle
    # The lock is towards the wall, where the sister takes the money: a brass plate on the box and the lid, and its keyhole.
    for out, half, low, high, brass in ((0.124, 0.032, 0.045, 0.115, (230, 196, 90)), (0.127, 0.007, 0.058, 0.082, (40, 30, 20))):
        a, b = x + side * 0.11, x + side * out
        box((min(a, b), y - half, z + low), (max(a, b), y + half, z + high), STEEL, brass)


def board(x0, x1, y0, y1, z, colour, thick=0.03):
    box((x0, y0, z - thick), (x1, y1, z), colour=colour)


def rack(x0, x1, y0, y1, levels, colour, top=None):
    """Open shelves along a side wall."""
    top = top or levels[-1]
    for z in levels:
        board(x0, x1, y0, y1, z, colour)
    for y in (y0, y1 - 0.04):
        for x in (x0, x1 - 0.04):
            box((x, y, F), (x + 0.04, y + 0.04, top), colour=colour)
    m.solid((x0, y0, F), (x1, y1, top))


def bucket(x, y, colour, z=F, r=0.13, h=0.26):
    drum(x, y, z + h * 0.45, z + h * 0.72, r * 0.93, r * 0.962, 'pk_white', colour)
    m.vessel((x, y, z), h, r * 0.82, r, h - 0.07, (168, 170, 176), colour, STEEL, 'pk_white', sides=8)
    drum(x, y, z + h - 0.008, z + h, r * 1.02, r * 1.02, STEEL, (120, 122, 128))


def tile_board(x, glazes):
    """A board on the back wall with test tiles on nails."""
    box((x - 0.36, BACK - 0.025, 1.3), (x + 0.36, BACK, 1.8), colour=(160, 128, 96))
    for i in range(5):
        for k in range(3):
            u0, v0, u1, v1 = uv_of(glazes[(i + k) % 3])
            cx, cz = x - 0.27 + 0.135 * i, 1.39 + 0.16 * k + rnd.uniform(-0.008, 0.008)
            top = v0 + (v1 - v0) * (0.02 + 0.2 * (i % 3))
            m.face([(cx - 0.045, BACK - 0.032, cz - 0.06), (cx + 0.045, BACK - 0.032, cz - 0.06), (cx + 0.045, BACK - 0.032, cz + 0.06),
                    (cx - 0.045, BACK - 0.032, cz + 0.06)], (0, -1, 0), 'pk_glaze',
                   uv=[(u0, top + (v1 - v0) * 0.55), (u1, top + (v1 - v0) * 0.55), (u1, top), (u0, top)])


def wheel(x, y, side, glaze_clay):
    """A wheel on a high frame, at which the potter stands, with her splash pan and water."""
    frame = tuple(int(c * 0.8) for c in SIDE_OF[side])
    drum(x, y, F, F + 0.05, 0.25, 0.25, STEEL, (70, 74, 82))
    disc(x, y, F + 0.05, 0.25, STEEL, (80, 84, 92))
    drum(x, y, F + 0.05, F + 0.7, 0.15, 0.11, 'pk_white', frame)
    pedal = x - side * 0.3
    box((pedal - 0.07, y - 0.2, F), (pedal + 0.07, y - 0.04, F + 0.05), STEEL, (60, 60, 66))
    disc(x, y, F + 0.7, 0.29, 'pk_white', (128, 118, 108))
    drum(x, y, F + 0.68, F + 0.82, 0.28, 0.31, 'pk_white', SIDE_OF[side])
    drum(x, y, F + 0.68, F + 0.82, 0.28, 0.31, 'pk_white', (150, 138, 124), inward=True)
    drum(x, y, F + 0.7, F + 0.84, 0.05, 0.05, STEEL, (120, 120, 126))
    drum(x, y, F + 0.84, F + 0.87, 0.17, 0.17, STEEL, (170, 172, 178))
    disc(x, y, F + 0.87, 0.17, STEEL, (184, 186, 192))
    pot(x, y, F + 0.87, 'jar', glaze_clay, 0.85)
    m.solid((x - 0.25, y - 0.25, F), (x + 0.25, y + 0.25, F + 0.86))
    bucket(x + side * 0.4, y - 0.48, (150, 140, 128), r=0.11, h=0.2)
    bx, by = x + side * 0.43, y + 0.45
    box((bx - 0.13, by - 0.1, F), (bx + 0.13, by + 0.1, F + 0.6), colour=(150, 118, 88), solid=True)
    box((bx - 0.07, by - 0.05, F + 0.6), (bx + 0.07, by + 0.05, F + 0.67), 'pk_white', (140, 132, 122))  # a lump of clay
    m.rod((bx - 0.1, by - 0.08, F + 0.612), (bx + 0.11, by - 0.07, F + 0.612), 0.009, WOOD, (170, 130, 90), sides=4)


def kettle(x, y, z, colour, side):
    drum(x, y, z, z + 0.13, 0.095, 0.075, 'pk_white', colour)
    drum(x, y, z + 0.13, z + 0.155, 0.075, 0.03, 'pk_white', colour)
    disc(x, y, z + 0.155, 0.03, STEEL, (40, 40, 40))
    m.rod((x - side * 0.08, y, z + 0.07), (x - side * 0.15, y, z + 0.14), 0.014, 'pk_white', colour, sides=5)
    for a, b in (((x - 0.06, y, z + 0.14), (x - 0.05, y, z + 0.21)), ((x - 0.05, y, z + 0.21), (x + 0.05, y, z + 0.21)),
                 ((x + 0.05, y, z + 0.21), (x + 0.06, y, z + 0.14))):
        m.rod(a, b, 0.009, STEEL, (40, 38, 36), sides=4)


def radio(x, y, z, on):
    box((x - 0.15, y - 0.075, z), (x + 0.15, y + 0.075, z + 0.19), colour=(122, 76, 44))
    panel('dial_on' if on else 'dial_off', (x + 0.045, y - 0.077, z + 0.11), 270, 0.17, 0.085, light=1.3 if on else 0.8)
    box((x - 0.13, y - 0.078, z + 0.04), (x - 0.06, y - 0.075, z + 0.16), STEEL, (110, 100, 88))
    for dx in (0.0, 0.09):
        m.rod((x + dx, y - 0.076, z + 0.035), (x + dx, y - 0.095, z + 0.035), 0.016, STEEL, (50, 40, 32), sides=6)
    m.rod((x + 0.13, y, z + 0.19), (x + 0.22, y, z + 0.44), 0.004, STEEL, (200, 200, 205), sides=4)


def lamp(x, y, colour, z=2.2):
    """A hanging lamp whose shade is a glazed bowl."""
    m.rod((x, y, z + 0.14), (x, y, CEILING), 0.006, STEEL, (50, 50, 50), sides=4)
    drum(x, y, z, z + 0.14, 0.2, 0.05, 'pk_white', colour)
    disc(x, y, z + 0.14, 0.05, 'pk_white', colour)
    drum(x, y, z, z + 0.14, 0.2, 0.05, 'pk_white', (255, 232, 180), inward=True, light=1.35)
    m.face(ring(x, y, z + 0.05, 0.05)[:-1], (0, 0, -1), 'pk_white', (255, 244, 200), 0.5, light=1.38)


for side, glazes, main in ((-1, BLUES, 'cobalt'), (1, BROWNS, 'tenmoku')):
    colour = SIDE_OF[side]
    painted = tuple(min(255, int(c * 1.25)) for c in colour)
    inward = 0 if side < 0 else 180  # towards the room
    span = lambda a, b: (min(side * a, side * b), max(side * a, side * b))

    # The shop: a table along her wall by the front, two boards above it, and her cash box.
    x0, x1 = span(1.52, 1.9)
    board(x0, x1, -2.45, -1.12, F + 0.8, painted, 0.05)
    for y in (-2.43, -1.19):
        for x in (x0 + 0.02, x1 - 0.07):
            box((x, y, F), (x + 0.05, y + 0.05, F + 0.75), colour=painted)
    board(x0 + 0.02, x1 - 0.02, -2.41, -1.16, F + 0.3, painted)
    m.solid((x0, -2.45, F), (x1, -1.12, F + 0.8))
    cash_box(side * 1.7, -1.31, F + 0.8, tuple(int(c * 0.9) for c in colour), side)
    row(side * 1.7, -2.43, -1.5, F + 0.8, glazes, ('jug', 'bowl', 'vase', 'wide', 'mug'), inward)
    row(side * 1.7, -2.38, -1.2, F + 0.3, glazes, ('crock',) if side < 0 else ('jar', 'crock'), inward, 0.08)
    x0, x1 = span(1.66, 1.9)
    for z, shapes in ((F + 1.28, ('mug', 'bowl', 'mug', 'jar')), (F + 1.66, ('vase', 'jug', 'jar'))):
        board(x0, x1, -2.4, -1.45, z, painted)
        for y in (-2.33, -1.55):
            m.rod((side * 1.9, y, z - 0.18), (side * 1.7, y, z - 0.03), 0.014, STEEL, (60, 56, 52), sides=4)
        row(side * 1.77, -2.38, -1.47, z, glazes, shapes, inward)
    panel('prices_blue' if side < 0 else 'prices_brown', (side * 1.893, -1.21, F + 1.4), inward, 0.27, 0.38)

    # Drying boards with pots that are not fired yet.
    x0, x1 = span(1.58, 1.9)
    rack(x0, x1, -0.92, 0.2, (F + 0.45, F + 0.9, F + 1.35), (170, 140, 104))
    for z, shapes in ((F + 0.45, ('crock', 'jar')), (F + 0.9, ('bowl', 'mug', 'wide')), (F + 1.35, ('bowl', 'vase', 'mug'))):
        row(side * 1.74, -0.88, 0.16, z, ('green_clay',) if z > F + 0.5 else ('green_clay', 'bisque'), shapes, inward, 0.1)

    # The shelves with her work.
    x0, x1 = span(1.6, 1.9)
    y0, y1 = (0.42, 2.38) if side < 0 else (1.62, 3.42)
    rack(x0, x1, y0, y1, (F + 0.3, F + 0.76, F + 1.22, F + 1.68), painted, F + 1.72)
    for z, shapes in ((F + 0.3, ('crock', 'jar')), (F + 0.76, ('plate', 'wide', 'plate')), (F + 1.22, ('jug', 'bowl', 'jar', 'bowl')),
                      (F + 1.68, ('vase', 'jug', 'jar'))):
        row(side * 1.75, y0 + 0.05, y1 - 0.05, z, glazes, shapes, inward, 0.12)

# Ruth sits at her window on the left, Ida at hers on the right. Both wheels are as far from the kiln.
wheel(-1.3, 3.2, -1, 'green_clay')
wheel(1.3, 0.74, 1, 'green_clay')
lamp(-0.95, 3.1, BLUE)
lamp(0.95, 0.8, BROWN)
lamp(-0.95, -1.6, BLUE)
lamp(0.95, -1.6, BROWN)

# The back wall: for each a barrel of clay, a table with kettle and radio, buckets of glaze and a board of test tiles.
for side, glazes, table_x, radio_dx, on in ((-1, BLUES, -0.78, -0.1, True), (1, BROWNS, 0.96, 0.1, False)):
    colour = SIDE_OF[side]
    painted = tuple(min(255, int(c * 1.25)) for c in colour)
    bx, by = side * 1.6, 3.86
    drum(bx, by, F, F + 0.36, 0.23, 0.27, WOOD, (158, 116, 80))
    drum(bx, by, F + 0.36, F + 0.72, 0.27, 0.23, WOOD, (158, 116, 80))
    for z in (0.12, 0.58):
        drum(bx, by, F + z, F + z + 0.04, 0.265, 0.265, STEEL, (96, 92, 88))
    disc(bx, by, F + 0.7, 0.23, 'pk_white', (146, 138, 126))
    drum(bx, by, F + 0.7, F + 0.78, 0.13, 0.04, 'pk_white', (138, 130, 118))
    m.solid((bx - 0.25, by - 0.25, F), (bx + 0.25, by + 0.25, F + 0.74))
    board(table_x - 0.3, table_x + 0.3, 3.77, 4.15, F + 0.66, painted, 0.04)
    for dx in (-0.27, 0.23):
        for y in (3.8, 4.08):
            box((table_x + dx, y, F), (table_x + dx + 0.04, y + 0.04, F + 0.62), colour=painted)
    m.solid((table_x - 0.3, 3.77, F), (table_x + 0.3, 4.15, F + 0.66))
    kettle(table_x - radio_dx * 1.5, 3.9, F + 0.66, colour, side)
    radio(table_x + radio_dx, 4.03, F + 0.66, on)
    pot(table_x + radio_dx * 0.4, 3.84, F + 0.66, 'mug', glazes[0], handle=0 if side < 0 else 180)
    for k, (x, y) in enumerate(((0.2, 3.97), (0.44, 3.72))):
        bucket(side * x, y, tuple(int(c * (1.0 if k else 0.7)) for c in colour))
        m.solid((side * x - 0.12, y - 0.12, F), (side * x + 0.12, y + 0.12, F + 0.26))
    m.rod((side * 0.2, 3.97, F + 0.24), (side * 0.3, 3.88, F + 0.46), 0.012, WOOD, (170, 130, 90), sides=4)
    tile_board(side * 1.25, glazes)
    panel('calendar_blue' if side < 0 else 'calendar_brown', (side * 1.893, 3.83, F + 1.5), 0 if side < 0 else 180, 0.3, 0.4)

# The card about the money hangs over Ruth's table, where a customer reads it on the way in.
panel('card', (WEST + 0.008, -1.19, F + 1.83), 0, 0.38, 0.27)

# The one kiln, on the line, with a flat side towards the door.
KX, KY = KILN
T = math.radians(22.5)
for k in range(4):
    a = math.radians(45 + 90 * k)
    m.rod((KX + 0.3 * math.cos(a), KY + 0.3 * math.sin(a), F), (KX + 0.3 * math.cos(a), KY + 0.3 * math.sin(a), F + 0.14), 0.035, STEEL, (60, 60, 64), sides=5)
drum(KX, KY, F + 0.14, F + 0.82, 0.42, 0.42, STEEL, (196, 196, 204), turn=T)
for z in (0.2, 0.74):
    drum(KX, KY, F + z, F + z + 0.035, 0.428, 0.428, STEEL, (110, 110, 118), turn=T)
drum(KX, KY, F + 0.82, F + 0.9, 0.44, 0.44, 'pk_white', (206, 172, 136), turn=T)
disc(KX, KY, F + 0.9, 0.44, STEEL, (172, 172, 180), turn=T)
disc(KX, KY, F + 0.14, 0.42, STEEL, (90, 90, 94), turn=T)
m.rod((KX - 0.14, KY, F + 0.9), (KX - 0.14, KY, F + 0.95), 0.012, STEEL, (50, 50, 52), sides=4)
m.rod((KX + 0.14, KY, F + 0.9), (KX + 0.14, KY, F + 0.95), 0.012, STEEL, (50, 50, 52), sides=4)
m.rod((KX - 0.15, KY, F + 0.95), (KX + 0.15, KY, F + 0.95), 0.016, WOOD, (100, 70, 50), sides=6)
face = KY - 0.42 * math.cos(T)
panel('timetable', (KX, face - 0.012, F + 0.5), 270, 0.3, 0.4)
box((KX - 0.11, KY + 0.37, F + 0.28), (KX + 0.11, KY + 0.43, F + 0.6), STEEL, (84, 86, 92))
panel('controls', (KX, KY + 0.432, F + 0.44), 90, 0.2, 0.25)
for q0, q1 in (((KX + 0.08, KY + 0.43, F + 0.34), (KX + 0.04, KY + 0.6, F + 0.012)), ((KX + 0.04, KY + 0.6, F + 0.012), (KX + 0.02, BACK, F + 0.012))):
    m.rod(q0, q1, 0.012, STEEL, (40, 40, 42), sides=4)
m.solid((KX - 0.4, KY - 0.4, F), (KX + 0.4, KY + 0.43, F + 0.92))

# The bowl of last spring, on a little shelf of its own, exactly on the line. Each half of the shelf has her colour.
for side in (-1, 1):
    colour = tuple(min(255, int(c * 1.3)) for c in SIDE_OF[side])
    box((min(0, side * 0.19), BACK - 0.19, 2.25), (max(0, side * 0.19), BACK, 2.275), colour=colour)
    m.rod((side * 0.14, BACK, 2.21), (side * 0.14, BACK - 0.13, 2.25), 0.011, STEEL, (60, 56, 52), sides=4)
pot(0.0, BACK - 0.1, 2.275, 'bowl', 'cobalt', 1.05, other='tenmoku')

# The front window has a low crate with plates that wait for a buyer, on Ida's side.
box((0.36, -2.9, F), (1.06, -2.52, F + 0.34), colour=(176, 140, 100), solid=True)
for i, y in enumerate((0.52, 0.87)):
    for k in range(3 - i):
        pot(y, -2.71, F + 0.34 + 0.022 * k, 'plate', 'honey' if i else 'rust', 1.15)
pot(1.5, -2.62, F, 'crock', 'rust', 1.1)
m.solid((1.3, -2.82, F), (1.7, -2.42, F + 0.46))

m.make()

# ---------------------------------------------------------------------------------------------- outside
out = frame_set('porch', 5)
o = out.mesh
# A plank step before the porch, which is up to 46 cm above the yard.
o.box((-1.75, -5.02, -0.9), (-0.2, -4.7, -0.22), WOOD, (84, 68, 52), 1.0, True)
# The sign on the gable and its board.
o.box((-1.32, -3.035, 2.74), (1.32, -3.0, 3.3), WOOD, (90, 68, 48), 1.0)
panel('sign', (0.0, -3.04, 3.02), 270, 2.56, 0.5, mesh=o, light=1.05)
# Frames of dark boards around the three windows that people see from the yard and the track.
for side, (a, b, z0, z1) in WINDOWS.items():
    for s0, s1, h0, h1 in ((a - 0.07, a, z0 - 0.07, z1 + 0.07), (b, b + 0.07, z0 - 0.07, z1 + 0.07), (a, b, z0 - 0.07, z0), (a, b, z1, z1 + 0.07)):
        if side == 'front':
            o.box((s0, -3.028, h0), (s1, -3.0, h1), WOOD, (104, 82, 62))
        elif side == 'back':
            o.box((s0, 4.27, h0), (s1, 4.298, h1), WOOD, (104, 82, 62))
        elif side == 'left':
            o.box((-2.028, s0, h0), (-2.0, s1, h1), WOOD, (104, 82, 62))
        else:
            o.box((2.0, s0, h0), (2.028, s1, h1), WOOD, (104, 82, 62))
# On the porch a large jar of each sister, and Ida's seconds on a bench under her window.
for x, glaze in ((-1.72, 'cobalt'), (1.68, 'tenmoku')):
    pot(x, -3.34, 0.0, 'crock', glaze, 1.15, mesh=o)
    o.solid((x - 0.2, -3.54, 0.0), (x + 0.2, -3.14, 0.48))
o.box((0.2, -3.38, 0.3), (1.2, -3.08, 0.34), WOOD, (140, 108, 78), 1.0)
for x in (0.24, 1.12):
    o.box((x, -3.35, 0.0), (x + 0.04, -3.11, 0.3), WOOD, (120, 92, 66), 1.0)
o.solid((0.2, -3.38, 0.0), (1.2, -3.08, 0.34))
for k, (shape, glaze) in enumerate((('jug', 'honey'), ('bowl', 'rust'), ('jar', 'tenmoku'), ('vase', 'honey'))):
    pot(0.34 + 0.24 * k, -3.23, 0.34, shape, glaze, mesh=o, handle=200 if shape == 'jug' else None)
for q in [o.part()]:
    thing = p.make([q], (0, 0, 0), o.collision)
    thing.outside = True

# ---------------------------------------------------------------------------------------------- sound and people
music.add(p, 'radio', (-0.88, 3.95, F + 0.76), 'K-DST', hours=(9, 18), volume=0.3, reach=11)


def ground_at(x, y):
    w = p.world((x, y, 3))[0]
    return max(z for _, found in scene.ground([w]).items() for _, z in found) - p.world((0, 0, 0))[0][2]


h = life.Home(p)
for name, x, y, z in (('street', -1.0, -6.6, ground_at(-1.0, -6.6)), ('step', -0.98, -4.88, -0.22), ('porch', -0.98, -4.2, 0.0),
                      ('inside', -0.98, -2.2, F), ('r front', -0.95, -0.9, F), ('r mid', -0.95, 0.9, F), ('r kiln', -0.95, 1.95, F), ('r back', -0.75, 2.6, F),
                      ('i front', 0.85, -1.75, F), ('i near', 0.45, -0.2, F), ('i wheel', 0.6, 0.5, F), ('i kiln', 0.85, 1.95, F), ('i back', 0.95, 2.75, F)):
    h.point(name, x, y, z)
h.link('street', 'step', 'porch', 'inside', 'r front', 'r mid', 'r kiln', 'r back')
h.link('inside', 'i front', 'i near', 'i wheel')
h.link('i near', 'i kiln', 'i back')
h.spot('ruth wheel', 'r back', (-0.8, 3.2), (-1, 0), 'wash', F)
h.spot('ruth shelf', 'r mid', (-1.15, 1.25), (-1, 0), 'look', F)
h.spot('ruth shop', 'r front', (-1.18, -1.75), (1, 0), 'stand', F)
h.spot('ruth kiln', 'r kiln', (-0.75, 1.95), (1, 0), 'look', F)
h.spot('ida wheel', 'i wheel', (0.8, 0.74), (1, 0), 'wash', F)
h.spot('ida shelf', 'i back', (1.15, 2.6), (1, 0), 'look', F)
h.spot('ida shop', 'i front', (1.18, -1.75), (-1, 0), 'stand', F)
h.spot('ida kiln', 'i kiln', (0.75, 1.95), (-1, 0), 'look', F)
for x, y in ((-2.0, -18.0), (11.0, -12.0)):
    h.away(x, y, ground_at(x, y))
# Ruth has the kiln in the morning and Ida in the afternoon, as the timetable says.
h.person(197, 'woman', {7: 'ruth kiln', 8: 'ruth wheel', 12: 'ruth shop', 14: 'ruth shelf', 15: 'ruth wheel', 17: 'out'})
h.person(196, 'woman', {9: 'ida shelf', 10: 'ida shop', 12: 'ida wheel', 13: 'ida kiln', 14: 'ida shop', 17: 'ida wheel', 19: 'out'})

p.ini = '''[Indoor.PotteryKiln]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Rotation=%.2f
Sky=12
Windows=1
''' % (*(p.world(((WEST + EAST) / 2, (FRONT + BACK) / 2, 0))[0] - (EAST, (BACK - FRONT) / 2, 0.3)),
       *(p.world(((WEST + EAST) / 2, (FRONT + BACK) / 2, 0))[0] + (EAST, (BACK - FRONT) / 2, CEILING + 0.1)),
       math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0])) % 180)

# ---------------------------------------------------------------------------------------------- what must work
p.street = p.world((-1.0, -8.0, ground_at(-1.0, -8.0) + 1.0))[0]
spot = lambda x, y, z=F: p.world((x, y, z + 0.6))[0]
p.goals = {'inside the door': spot(-0.98, -2.2), "Ruth's table": spot(-1.1, -1.7), "Ida's table": spot(1.1, -1.7),
           "Ruth's wheel": spot(-0.75, 2.6), "Ida's wheel": spot(0.6, 0.2), "Ruth's side of the kiln": spot(-0.9, 1.95),
           "Ida's side of the kiln": spot(0.9, 1.95), "Ruth's kettle": spot(-0.25, 3.35), "Ida's kettle": spot(0.25, 3.35)}
EYES = [p.world((x, y, F + 1.6))[0] for x, y in ((-0.98, -2.3), (0.6, -1.6), (-0.8, 0.0), (0.8, 0.2), (-0.9, 1.9), (0.9, 2.3), (-0.6, 3.5), (0.5, 3.3))]

VIEWS = {
    'front': ((2.6, -10.8, 1.9), (-0.2, -2.5, 1.5)),
    'door': ((-2.6, -6.2, 1.6), (-0.6, -3.0, 1.2)),
    'entry': ((-0.95, -2.75, F + 1.65), (0.1, 1.6, F + 0.8)),
    'ruth': ((0.9, -0.5, F + 1.75), (-1.6, 1.9, F + 0.8)),
    'ida': ((-0.9, -0.5, F + 1.75), (1.6, 1.7, F + 0.8)),
    'back': ((0.0, 0.3, F + 1.8), (0.0, 4.1, F + 0.9)),
    'kiln': ((-0.05, 0.3, F + 1.25), (0.0, 1.9, F + 0.5)),
    'shop_blue': ((0.6, -0.4, F + 1.65), (-1.7, -2.0, F + 0.9)),
    'shop_brown': ((-0.6, -0.4, F + 1.65), (1.7, -2.1, F + 0.9)),
    'front_wall': ((0.0, 0.2, F + 1.8), (0.0, -2.9, F + 1.0)),
    'wheel_blue': ((0.3, 1.9, F + 1.5), (-1.4, 3.1, F + 0.6)),
    'wheel_brown': ((-0.3, 2.0, F + 1.5), (1.4, 0.8, F + 0.6)),
    'bowl': ((-0.3, 3.0, F + 1.75), (0.02, 4.1, 2.25)),
    'kettles': ((0.0, 2.6, F + 1.6), (0.0, 4.1, F + 0.9)),
    'card': ((-0.7, -1.19, F + 1.65), (-1.9, -1.19, F + 1.62)),
    'timetable': ((0.0, 0.85, F + 1.05), (0.0, 1.6, F + 0.5)),
    'window_west': ((-4.6, 3.1, 2.0), (-1.9, 3.0, 1.4)),
    'window_east': ((5.0, 0.9, 1.9), (1.9, 0.9, 1.3)),
    'window_back': ((1.0, 7.2, 2.0), (0.1, 4.2, 1.5)),
}


def draw_views(names=None, size=(1600, 1000), tag=''):
    replaced = {t.name for t in p.context} | {'des_westrn11_'}
    things = p.things() + [t for t in scene.around(*p.world((0, 0, 0))[0][:2], 90) if t.parts and t.name not in replaced]
    for name, (eye, target) in VIEWS.items():
        if names is None or name in names:
            scene.picture(things, p.world(eye)[0], p.world(target)[0], size, fov=80, swings=p, textures={'pk_sheet': 1024, None: 512}).save(os.path.join(OUT, 'view_%s%s.png' % (name, tag)))


def plan(cut_at=2.0):
    """The floor from above with the circle of the door."""
    eye, target = p.world((0, -0.2, 27.0))[0], p.world((0, -0.2, 0.0))[0]
    up = p.world((0, 1, 0))[0] - p.world((0, 0, 0))[0]
    scene.picture(p.things(), eye, target, (900, 1600), fov=23, cut=p.world((0, 0, cut_at))[0][2], up=up, swings=p).save(os.path.join(OUT, 'plan.png'))


def progress():
    image = Image.new('RGB', (1600, 1500))
    for i, name in enumerate(('front', 'entry', 'ruth', 'ida', 'back', 'kiln')):
        image.paste(Image.open(os.path.join(OUT, 'view_%s.png' % name)).resize((800, 500)), (800 * (i % 2), 500 * (i // 2)))
    image.save(os.path.join(OUT, 'progress.png'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    problems = sets.clashes(p) + p.check(EYES)
    for problem in problems:
        print(problem)
    print('triangles', sum(len(q.t) for t in p.room for q in t.parts))
    p.changed[land_cut.name] = land_cut  # after the checks, which compare a changed model with the building
    p.save()
    print('every check passed' if not problems else '%d problems' % len(problems))
    if '--pictures' in sys.argv:
        plan()
        draw_views()
        progress()
