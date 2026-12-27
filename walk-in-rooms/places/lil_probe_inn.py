"""The Lil' Probe Inn, the UFO bar near the restricted area, with the room UFOBAR of the game.

The room of the game was made for this building: the same door, windows on the same side, the back door at the same spot. It is
1.3 m longer at the end with the pool table and 0.7 m wider, so those two walls move in. Nothing is mirrored or turned."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import music
import pictures
import scene
import sets
from place import Place

p = Place('LilProbeInn', 'des_ufoinn', (-89, 1378), 18840)
# The desert ground is in large models whose centres are far from the house.
near = {(t.name, tuple(t.position.round(1))) for t in p.context}
p.context += [t for t in scene.around(-89, 1378, 220) if (t.name, tuple(t.position.round(1))) not in near and t.name.startswith('des')
              and t.name != 'des_ufoinn']

# ---------------------------------------------------------------- the room of the game, fitted to the building
SHIFT = 0.7             # the wall behind the bar and the back room move this far towards the windows
STAGE_EDGE, END, END_NEW = 1399.02, 1393.43, 1394.88  # the raised floor with the pool table is made shorter
CEILING_UP = 0.25       # the hall ceiling goes up to the top of the windows of the building
ANCHOR = (-229.45, 1401.19, 26.77)  # the window wall at the middle of the street door
AT = (-8.35, -3.66, -2.93)          # where that point is in the building


def L(q):
    """A point of the room of the game, after the walls have moved, in the frame of the building."""
    return tuple(np.asarray(q, float) - ANCHOR + AT)


FLOOR = AT[2]
STAGE = FLOOR + 0.6
TOP = L((0, 0, 29.77 + CEILING_UP))[2]


def fit(v):
    """Move points of the room (game coordinates) so that the room fits in the building."""
    v = np.array(v, float)
    stage = v[:, 1] < STAGE_EDGE + 0.5
    v[v[:, 0] > np.where(stage, -223.7, -223.3), 0] -= SHIFT
    low = v[:, 1] < STAGE_EDGE
    v[low, 1] = STAGE_EDGE - (STAGE_EDGE - v[low, 1]) * (STAGE_EDGE - END_NEW) / (STAGE_EDGE - END)
    # The south wall of the back room was at the outer face of the building.
    v[(v[:, 0] > -223.3 + 0.5) & (abs(v[:, 1] - 1400.23) < 0.04), 1] += 0.17
    return v


room = p.interior(-225, 1403, 27, 24, 18)
NAMES = ('ufo_barinterior', 'ufo_bar', 'ufo_booths', 'ufo_photos', 'ufo_backroom', 'ufo_backrmstuff', 'k_pooltablesm')
room = {t.name: t for t in room if t.name in NAMES}
assert len(room) == len(NAMES), room.keys()
shell = room['ufo_barinterior']

# The shell and the flat photos are fitted point by point. Furniture moves as a whole, so that it keeps its shape.
for thing in (shell, room['ufo_photos']):
    for q in thing.parts:
        world = thing.world(q.v)
        if thing is shell:
            world[(world[:, 2] > 29.7) & (world[:, 0] < -221.8), 2] += CEILING_UP
        q.v = thing.local(fit(world))
        # The lamps are points of their own and move with the walls.
        q.extension = dff.move_effects(q, lambda points, thing=thing: thing.local(fit(thing.world(points))))
        q.extension = dff.hide_glow_behind_walls(q)
c = shell.collision
if len(c.v):
    c.v = shell.local(fit(shell.world(c.v)))
boxes = []
for b in c.boxes:
    ends = shell.local(fit(shell.world(np.array([b[0:3], b[3:6]]))))
    boxes.append((*ends.min(0), *ends.max(0), *b[6:]))
c.boxes = boxes
for name in ('ufo_bar', 'ufo_backroom', 'ufo_backrmstuff'):
    room[name].position = room[name].position - (SHIFT, 0, 0)
table = room['k_pooltablesm']
table.position = table.position + (-0.4, 0.75, 0)

crates = room['ufo_backroom']
for q in crates.parts:
    world = crates.world(q.v)
    world[world[:, 1] < 1401.5, 1] += 0.17
    q.v = crates.local(world)
moved = p.put(list(room.values()), 0, ANCHOR, AT)
things = dict(zip(room, moved))
shell = things['ufo_barinterior']
B = p.building.local


def faces(part, thing, test):
    """The part without the faces whose corners (building frame) pass the test."""
    v = B(thing.world(part.v))
    return part.keep([i for i, f in enumerate(part.t) if not test(v[f], part.texture(i))])


# The texture and the light of the wooden wall, before we take the wall with the windows away.
wood = shell.parts[0]
v = B(shell.world(wood.v))
front = [f for i, f in enumerate(wood.t) if wood.texture(i) == 'des_ghotwood1' and np.abs(v[f][:, 0] + 8.35).max() < 0.05]
points = np.unique(np.concatenate(front))
fitted = np.linalg.lstsq(np.c_[v[points][:, 1:], np.ones(len(points))], wood.uv[points], rcond=None)[0]
WOOD_UV = lambda c: np.c_[c[:, 1:], np.ones(len(c))] @ fitted
WOOD_DAY = np.median(wood.day[points], 0).astype(np.uint8)
WOOD_NIGHT = np.median(wood.night[points], 0).astype(np.uint8)


def gone(q, texture):
    """Faces of the room that we replace."""
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    if texture in ('black32', 'des_intufowin', 'vgsclubdoor01_128', 'des_backdoor1', ''):
        return True
    if (x < -8.3).all() and (y > -4.7).all() and (z < TOP + 0.01).all():
        return True  # the wall with the windows and the alcove of the door
    return False


shell.parts = [faces(q, shell, gone) for q in shell.parts]

# The same group of UFO pictures hung on five walls. Three of them make place for the cue rack and for pictures of our own.
# The group at the bar moves up, above the green tube.
photos = things['ufo_photos']
for i, q in enumerate(photos.parts):
    q = faces(q, photos, lambda c, t: (np.abs(c[:, 1] + 9.94) < 0.1).all() and c[:, 0].min() > -4.5 and c[:, 0].max() < -2.8
              or (np.abs(c[:, 0] + 8.32) < 0.1).all() and (1.3 < c[:, 1].mean() < 2.5 or 5.7 < c[:, 1].mean() < 7.3))
    v, world = B(photos.world(q.v)), photos.world(q.v)
    world[(np.abs(v[:, 0] + 1.66) < 0.1) & (v[:, 1] > 1.0) & (v[:, 1] < 3.3), 2] += 0.25
    q.v = photos.local(world)
    photos.parts[i] = q
if len(shell.collision.triangles()):
    shell.collision = cut.collision(shell.collision, (-13.0, -4.75, FLOOR + 0.05), (-8.2, 7.68, TOP + 0.3), **p.in_building(shell))

# ---------------------------------------------------------------- openings
SILL = FLOOR - 0.005
WINDOWS = ((-1.52, 0.35), (1.73, 3.60), (4.92, 6.79))  # the painted windows outside
WINDOW_Z = (-0.84, 0.27)

door = p.swap_door('gen_doorshop01')  # the see-through shop door, in the porch where it was
dv = np.vstack([B(door.world(q.v)) for q in door.parts])
DOOR_LOW, DOOR_HIGH = dv.min(0), dv.max(0)
DOOR_Y, DOOR_TOP = (DOOR_LOW[1] + 0.03, DOOR_HIGH[1] - 0.03), DOOR_HIGH[2] - 0.03
BACK_Y, BACK_TOP = (-2.565, -1.675), FLOOR + 2.07

# The window wall, again, with the holes where the windows of the building are.
wall_y = [-4.64, DOOR_Y[0], DOOR_Y[1], *[y for w in WINDOWS for y in w], 7.70]
for y0, y1 in zip(wall_y, wall_y[1:]):
    if (y0, y1) == DOOR_Y:
        spans = [(DOOR_TOP, TOP)]
    elif (y0, y1) in WINDOWS:
        spans = [(FLOOR, WINDOW_Z[0]), (WINDOW_Z[1], TOP)]
    else:
        spans = [(FLOOR, TOP)]
    for z0, z1 in spans:
        p.close_wall(shell, (y0, z0), (y1, z1), 0, -8.35, 1, ('des_ghotwood1', WOOD_UV))
# The painted double door led to nothing. Its place becomes wall.
back_like = ('des_ghotwood1', WOOD_UV)
wall_x = L((-222.05 - SHIFT, 0, 0))[0]
p.close_wall(shell, (4.90, FLOOR), (7.06, FLOOR + 2.12), 0, wall_x, -1, back_like)
# The doorway of the back door is wider than our door. Strips of the brick wall close the difference.
brick = [q for q in shell.parts if any(m['texture'] == 'offwhitebrix' for m in q.materials)][0]
BRICK_X = L((-217.14 - SHIFT, 0, 0))[0]
for y0, y1, z0, z1 in ((-2.63, BACK_Y[0], FLOOR, BACK_TOP), (BACK_Y[1], -1.61, FLOOR, BACK_TOP), (-2.63, -1.61, BACK_TOP, FLOOR + 2.11)):
    p.close_wall(shell, (y0, z0), (y1, z1), 0, BRICK_X, -1, ('offwhitebrix', lambda c: np.c_[c[:, 1] * 0.5, -c[:, 2] * 0.5]))

# The building: take out the room, the windows, the dark box behind the door and the painted back door.
HALL = ((-8.34, -9.96, FLOOR - 0.05), (-1.66, 7.69, TOP + 0.01))
BACK = ((-1.66, -4.44, FLOOR - 0.05), (BRICK_X + 0.08, 3.02, -0.2))  # the roof comes down to -0.14 here
ROOF = ('shingles1', 'ws_metalpanel1', 'block2_high')  # also the sides of the porch
parts = []
for q in p.building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) != 'black32'])
    for low, high in (HALL, BACK):
        q = cut.part(q, low, high, only=lambda i, q=q: q.texture(i) not in ROOF)
    # The floor and the ceiling of the porch reach into the room, a few millimetres from the faces of the lobby.
    for z in (FLOOR, DOOR_TOP):
        q = cut.part(q, (-8.352, DOOR_Y[0] - 0.01, z - 0.06), (-7.0, DOOR_Y[1] + 0.01, z + 0.05),
                     only=lambda i, q=q: q.texture(i) in ('block2_high', 'newall4-4') and np.ptp(B(p.building.world(q.v[q.t[i]]))[:, 2]) < 0.01)
    # The roof of the porch reaches into the room over the street door.
    q = cut.part(q, (-8.34, -5.4, -1.0), (-4.0, -1.9, TOP + 0.01),
                 only=lambda i, q=q: q.texture(i) in ('pcut_bot_law', 'ws_metalpanel1', 'shingles1'))
    for y0, y1 in WINDOWS:
        q = cut.part(q, (-8.8, y0, WINDOW_Z[0]), (-8.3, y1, WINDOW_Z[1]))
    q = cut.part(q, (3.3, BACK_Y[0], FLOOR - 0.01), (3.66, BACK_Y[1], BACK_TOP))
    parts.append(q)
solid = p.building.collision
for low, high in (HALL, BACK):
    solid = cut.collision(solid, low, high)
for y0, y1 in WINDOWS:
    solid = cut.collision(solid, (-9.0, y0, WINDOW_Z[0]), (-8.3, y1, WINDOW_Z[1]))
solid = cut.collision(solid, (-8.8, DOOR_Y[0] - 0.02, FLOOR), (-7.75, DOOR_Y[1] + 0.02, DOOR_TOP))
solid = cut.collision(solid, (3.2, BACK_Y[0] - 0.06, FLOOR - 0.01), (3.8, BACK_Y[1] + 0.06, BACK_TOP + 0.05))
# The solid wall of the room goes through its painted back door.
shell.collision = cut.collision(shell.collision, (3.2, BACK_Y[0], FLOOR + 0.02), (3.45, BACK_Y[1], BACK_TOP), **p.in_building(shell))

parts.append(cut.frame((BRICK_X - 0.005, BACK_Y[0], SILL), (3.63, BACK_Y[1], BACK_TOP), 0, 'des_ghotwood1', uv=0.8))
p.change_building(parts, solid)
for thing in moved:
    if thing.name != 'k_pooltablesm':
        p.model(thing)
back_door = p.door('steel', (3.53, BACK_Y[0] - 0.03, FLOOR), 90, limits=(-90, 90))


# ---------------------------------------------------------------- our own models
def texture(name, im, plain=False):
    return p.texture('lpi_' + name, im, plain=plain)


texture('white', Image.new('RGB', (8, 8), (255, 255, 255)), plain=True)


class Model:
    """Faces gathered by texture into one model of ours. Points are in the frame of the building."""

    def __init__(self, origin):
        self.origin, self.faces, self.solid = np.array(origin, float), {}, col.Collision('new', 0)

    def face(self, points, facing, tex, uv=None, day=(170, 170, 170), night=None):
        points = np.asarray(points, float)
        uv = np.asarray(uv if uv is not None else [(0, 1), (1, 1), (1, 0), (0, 0)][:len(points)], float)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if np.dot(n, facing) < 0:
            points, uv = points[::-1], uv[::-1]
        night = night if night is not None else tuple(int(v * 0.8) for v in day)
        self.faces.setdefault(tex, []).append((points - self.origin, uv, np.asarray(facing, float), (*day, 255), (*night, 255)))

    def box(self, low, high, tex='lpi_white', day=(120, 120, 120), night=None, scale=1.0, solid=False, skip=''):
        for i, letter in enumerate('xXyYzZ'):
            if letter in skip:
                continue
            axis, side = divmod(i, 2)
            a, b = [k for k in range(3) if k != axis]
            c = np.tile(np.array(low, float), (4, 1))
            c[:, axis] = (low, high)[side][axis]
            c[:, a] = [low[a], high[a], high[a], low[a]]
            c[:, b] = [low[b], low[b], high[b], high[b]]
            facing = np.zeros(3)
            facing[axis] = 2 * side - 1
            shade = (1.0, 0.86, 0.72)[0 if letter == 'Z' else 1 if axis == 1 else 2]
            self.face(c, facing, tex, c[:, [a, b]] * scale, tuple(int(v * shade) for v in day),
                      None if night is None else tuple(int(v * shade) for v in night))
        if solid:
            x0, y0, z0 = np.array(low) - self.origin
            x1, y1, z1 = np.array(high) - self.origin
            self.solid.boxes.append((x0, y0, z0, x1, y1, z1, 0, 0, 0, 0))

    def make(self):
        parts = []
        for tex, group in self.faces.items():
            v, t, uv, normal, day, night = [], [], [], [], [], []
            for points, uvs, facing, d, n in group:
                base = len(v)
                v += list(points)
                uv += list(uvs)
                normal += [facing] * len(points)
                day += [d] * len(points)
                night += [n] * len(points)
                t += [(base, base + k, base + k + 1) for k in range(1, len(points) - 1)]
            parts.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [dff.material(tex)], np.array(uv), np.array(normal),
                                  np.array(day, np.uint8), np.array(night, np.uint8)))
        return p.make(parts, self.origin, self.solid)


def paper(model, x, y, z, w, h, tex, tilt=0.0, day=(175, 172, 165)):
    """A flat sheet on a wall that faces +x. z is the middle."""
    a = math.radians(tilt)
    across, up = np.array((0, math.cos(a), math.sin(a))), np.array((0, -math.sin(a), math.cos(a)))
    middle = np.array((x, y, z))
    q = [middle + across * sx * w / 2 + up * sz * h / 2 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    model.face(q, (1, 0, 0), tex, day=day)


def font(size, name='segoepr'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def note(name, lines, size=(256, 256), letters=23, paper_colour=(228, 220, 188)):
    im = Image.new('RGB', size, paper_colour)
    d = ImageDraw.Draw(im)
    f = font(letters, 'segoeprb')
    step = letters * 1.45
    top = (size[1] - step * len(lines)) / 2
    for i, line in enumerate(lines):
        width = d.textlength(line, font=f)
        assert width < size[0] * 0.9, line
        d.text(((size[0] - width) / 2, top + i * step), line, font=f, fill=(30, 34, 70))
    return texture(name, im)


# The map of sightings: the real map of Bone County with red pins and what people wrote beside them.
LOW, HIGH, SIZE = (-950, 650), (650, 2250), (1024, 1024)
chart = pictures.state_map(LOW, HIGH, SIZE).convert('RGB')
chart = Image.blend(chart, Image.new('RGB', SIZE, (214, 198, 160)), 0.22)
d = ImageDraw.Draw(chart)
pins = (((-89, 1378), 'WE ARE HERE'), ((210, 1900), 'LIGHTS  x3'), ((-350, 1590), 'HUM, 4 AM'), ((-700, 960), 'DEAD RADIO'),
        ((420, 1180), 'SILVER DISC'), ((-560, 2030), 'MISSING COW'), ((150, 870), None), ((-160, 1650), None), ((330, 2080), None), ((-420, 1100), None))
for (wx, wy), words in pins:
    x, y = pictures.on_map(wx, wy, LOW, HIGH, SIZE)
    d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(196, 24, 20), outline=(70, 0, 0), width=3)
    d.ellipse((x - 7, y - 9, x - 1, y - 3), fill=(255, 150, 140))
    if words:
        f = font(36, 'segoeprb')
        wide = d.textlength(words, font=f)
        tx = min(max(x - wide / 2, 20), SIZE[0] - wide - 20)
        d.rectangle((tx - 8, y + 18, tx + wide + 8, y + 70), fill=(232, 226, 200), outline=(90, 80, 60))
        d.text((tx, y + 16), words, font=f, fill=(150, 20, 15) if words == 'WE ARE HERE' else (25, 28, 60))
texture('map', chart)
title = Image.new('RGB', (512, 64), (232, 226, 200))
d = ImageDraw.Draw(title)
words = 'SIGHTINGS  -  BONE COUNTY'
f = font(28, 'segoeprb')
assert d.textlength(words, font=f) < 470
d.text(((512 - d.textlength(words, font=f)) / 2, 6), words, font=f, fill=(25, 28, 60))
texture('title', title)

p.texture('sa_wood08_128', like=('ufo_bar', 'sa_wood08_128'))
own = Model((-8.3, -7.6, STAGE))
# The map stands on the wall beside the pool table, in a wooden frame.
MY, MZ, MW = -7.55, STAGE + 1.45, 1.55
own.box((-8.35, MY - MW / 2 - 0.05, MZ - MW / 2 - 0.05), (-8.335, MY + MW / 2 + 0.05, MZ + MW / 2 + 0.22), 'sa_wood08_128', (150, 140, 125), skip='x')
paper(own, -8.33, MY, MZ, MW, MW, 'lpi_map')
paper(own, -8.33, MY, MZ + MW / 2 + 0.095, 1.25, 0.17, 'lpi_title')
note('mark', ['Saw something?', 'Put a pin in it.', 'Date and time!'])
paper(own, -8.325, MY + 1.12, STAGE + 1.35, 0.34, 0.26, 'lpi_mark', 4)



def snapshot(name, eye, target, words, fov=55):
    """A photo of the desert from the game on white paper, with a line by hand under it."""
    im = Image.new('RGB', (256, 256), (236, 232, 220))
    im.paste(pictures.photo(eye, target, size=(232, 188), radius=600, fov=fov, lod=True), (12, 12))
    d = ImageDraw.Draw(im)
    f = font(18, 'segoeprb')
    width = d.textlength(words, font=f)
    assert width < 236, words
    d.text(((256 - width) / 2, 208), words, font=f, fill=(30, 34, 70))
    return texture(name, im)


# Two photos beside the map. The second one has the one joke of the room.
snapshot('dome', (-20, 1330, 11), (-89, 1378, 14), 'The dome listens.', fov=70)
snapshot('base', (120, 1780, 30), (215, 1870, 45), 'NOT a weather station.', fov=60)
paper(own, -8.33, -9.15, STAGE + 1.75, 0.50, 0.50, 'lpi_dome', -4)
paper(own, -8.33, -9.05, STAGE + 1.15, 0.50, 0.50, 'lpi_base', 3)
own.make()

# Over the booths: a front page and a drawing of a child, and two more photos.
wall_things = Model((-8.3, 4.0, FLOOR + 1.6))
paper_page = Image.new('RGB', (256, 256), (222, 216, 196))
d = ImageDraw.Draw(paper_page)
d.text((128, 26), 'BONE COUNTY HERALD', font=font(20, 'timesbd'), fill=(24, 22, 20), anchor='mm')
d.line((12, 44, 244, 44), fill=(24, 22, 20), width=3)
for i, words in enumerate(('LIGHTS OVER', 'THE DESERT')):
    d.text((128, 70 + 34 * i), words, font=font(31, 'timesbd'), fill=(24, 22, 20), anchor='mm')
paper_page.paste(pictures.photo((-20, 1330, 30), (215, 1870, 80), size=(120, 100), radius=600, fov=65, old=True, lod=True), (12, 130))
for x in (142, 196):
    for y in range(134, 236, 9):
        d.line((x, y, x + 46, y), fill=(130, 124, 112), width=3)
texture('herald', paper_page)
drawing = Image.new('RGB', (256, 256), (240, 238, 228))
d = ImageDraw.Draw(drawing)
d.ellipse((56, 44, 200, 90), outline=(40, 60, 170), width=6)
d.arc((96, 20, 160, 80), 180, 360, fill=(40, 60, 170), width=6)
for x in (80, 120, 160):
    d.line((x + 8, 92, x - 10 + (x - 120) // 2, 160), fill=(226, 180, 30), width=5)
d.rectangle((88, 168, 156, 200), outline=(90, 56, 30), width=5)
for x in (96, 112, 136, 150):
    d.line((x, 200, x, 222), fill=(90, 56, 30), width=5)
d.ellipse((150, 150, 180, 176), outline=(90, 56, 30), width=5)
d.line((10, 224, 246, 224), fill=(60, 140, 60), width=6)
d.text((128, 241), 'for Uncle Ray', font=font(20, 'segoeprb'), fill=(30, 34, 70), anchor='mm')
texture('child', drawing)
snapshot('ridge', (-700, 900, 40), (-560, 1150, 20), 'Ridge road, 1:40 AM', fov=65)
snapshot('field', (-420, 1100, 25), (-300, 1400, 20), 'It stood right here.', fov=65)
paper(wall_things, -8.33, 1.62, FLOOR + 1.65, 0.62, 0.62, 'lpi_herald', -3, day=(150, 148, 140))
paper(wall_things, -8.33, 2.30, FLOOR + 1.45, 0.42, 0.42, 'lpi_ridge', 4)
paper(wall_things, -8.33, 6.20, FLOOR + 1.55, 0.55, 0.55, 'lpi_child', 5)
paper(wall_things, -8.33, 6.85, FLOOR + 1.75, 0.46, 0.46, 'lpi_field', -4)
wall_things.make()


def turned(model, x, y, z, rings, day, sides=8):
    """A round thing: rings of (radius, height over z), closed at the top."""
    ring = lambda r, h: [(x + r * math.cos(2 * math.pi * k / sides), y + r * math.sin(2 * math.pi * k / sides), z + h) for k in range(sides)]
    for (r0, h0), (r1, h1) in zip(rings, rings[1:]):
        a, b = ring(r0, h0), ring(r1, h1)
        for k in range(sides):
            j, turn = (k + 1) % sides, 2 * math.pi * (k + 0.5) / sides
            shade = 0.78 + 0.22 * max(0.0, math.cos(turn - 0.6))
            model.face([a[k], a[j], b[j], b[k]], (math.cos(turn), math.sin(turn), 0.1), 'lpi_white', day=tuple(int(c * shade) for c in day))
    model.face(ring(*rings[-1]), (0, 0, 1), 'lpi_white', uv=[(0, 0)] * sides, day=day)


def beer(model, x, y, z):
    turned(model, x, y, z, ((0.030, 0.0), (0.040, 0.13)), (196, 132, 30))
    turned(model, x, y, z + 0.13, ((0.040, 0.0), (0.042, 0.02)), (232, 226, 208))


def bottle(model, x, y, z, colour):
    turned(model, x, y, z, ((0.034, 0.0), (0.034, 0.15), (0.013, 0.20), (0.013, 0.26)), colour)
    turned(model, x, y, z + 0.05, ((0.036, 0.0), (0.036, 0.07)), (220, 212, 180))


def ashtray(model, x, y, z):
    turned(model, x, y, z, ((0.055, 0.0), (0.07, 0.028)), (150, 156, 160))
    turned(model, x, y, z + 0.029, ((0.045, 0.0), (0.04, 0.003)), (60, 56, 52))


# Glasses, bottles and ashtrays on the bar and on the tables of the booths.
BAR_TOP, TABLE_TOP = FLOOR + 0.96, FLOOR + 0.93
drinks = Model((-6.0, 2.0, FLOOR + 1.0))
for y in (-1.9, 0.55, 1.45, 3.35):
    beer(drinks, -3.86, y, BAR_TOP)
for y, colour in ((-2.35, (70, 110, 50)), (0.75, (96, 56, 26)), (3.55, (70, 110, 50))):
    bottle(drinks, -3.72, y, BAR_TOP, colour)
for y in (0.1, 2.5):
    ashtray(drinks, -3.8, y, BAR_TOP)
for k, y in enumerate((-0.37, 1.85, 4.33, 6.55)):
    beer(drinks, -7.35, y - 0.22, TABLE_TOP)
    ashtray(drinks, -7.9, y + 0.05, TABLE_TOP)
    if k % 2:
        beer(drinks, -7.55, y + 0.24, TABLE_TOP)
    else:
        bottle(drinks, -7.5, y + 0.2, TABLE_TOP, (96, 56, 26))
drinks.make()
# The till at the end of the bar, its keys to the barman.
till = sets.Set(p, 'till', (-3.68, -1.15, BAR_TOP), 180, 5)
till.game(2369, 0, 0, 0)

# The cue rack on the wall beside the pool table: a board, five cues, and the balls in their triangle on a shelf.
rack = Model((-3.6, -9.8, STAGE))
WOOD_DARK = (112, 78, 52)
rack.box((-4.15, -9.94, STAGE + 0.42), (-3.13, -9.915, STAGE + 1.72), 'sa_wood08_128', (140, 128, 112), skip='y')
for z in (0.50, 1.38):
    rack.box((-4.11, -9.915, STAGE + z), (-3.17, -9.85, STAGE + z + 0.07), 'lpi_white', WOOD_DARK, skip='y')
for i in range(5):
    x = -4.02 + 0.13 * i
    rack.box((x - 0.016, -9.875, STAGE + 0.57), (x + 0.016, -9.843, STAGE + 0.95), 'lpi_white', (86, 42, 30))
    rack.box((x - 0.011, -9.87, STAGE + 0.95), (x + 0.011, -9.848, STAGE + 1.68), 'lpi_white', (214, 176, 122), skip='z')
    rack.box((x - 0.012, -9.871, STAGE + 1.68), (x + 0.012, -9.847, STAGE + 1.71), 'lpi_white', (60, 90, 170), skip='z')
rack.box((-3.46, -9.915, STAGE + 0.82), (-3.17, -9.82, STAGE + 0.85), 'lpi_white', WOOD_DARK, skip='y')
colours = ((226, 184, 30), (40, 70, 160), (180, 36, 28), (90, 40, 110), (226, 110, 26), (30, 110, 60), (120, 30, 36), (24, 22, 22))
n = 0
for row, count in enumerate((4, 3, 2, 1)):
    for i in range(count):
        x = -3.315 + 0.056 * (i - (count - 1) / 2)
        turned(rack, x, -9.87, STAGE + 0.85 + 0.048 * row, ((0.014, 0.0), (0.027, 0.012), (0.027, 0.038), (0.014, 0.05)),
               colours[n % len(colours)], sides=6)
        n += 1
rack.make()

# The green light: a tube along the top of the shelf with the bottles, and a second one under the counter.
SHELF_X = wall_x
green = Model((SHELF_X - 0.1, 0.5, -0.5))
glow = dict(day=(120, 255, 120), night=(120, 255, 120))
for y0, y1 in ((-1.55, 0.35), (0.45, 2.35)):
    green.box((SHELF_X - 0.09, y0, FLOOR + 2.34), (SHELF_X - 0.03, y1, FLOOR + 2.40), 'lpi_white', **glow)
    green.box((SHELF_X - 0.11, y0 - 0.05, FLOOR + 2.40), (SHELF_X - 0.005, y1 + 0.05, FLOOR + 2.45), 'lpi_white', (55, 58, 55))
green.make()



def block(thing, low, high):
    """Collision for furniture that the room of the game has none for. low and high are in the frame of the building."""
    corners = np.array([[x, y, z] for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])])
    v = thing.local(p.world(corners))
    thing.collision.boxes.append((*v.min(0), *v.max(0), 0, 0, 0, 0))


block(things['ufo_bar'], (-2.12, -0.30, FLOOR), (-1.65, 3.10, FLOOR + 1.1))  # the shelf with the bottles and the fridge

for low_, high_ in (((2.27, -0.15, FLOOR), (3.29, 0.40, FLOOR + 1.40)),   # the filing cabinet at the back door
                   ((2.30, 1.10, FLOOR), (3.29, 3.02, FLOOR + 0.78)),    # the desk and its chair
                   ((-1.49, -4.45, FLOOR), (2.30, -3.40, FLOOR + 1.40)),
                   ((1.20, 1.90, FLOOR), (3.29, 3.05, FLOOR + 0.90))):  # the crates
    block(things['ufo_backroom'], low_, high_)

JUKE = (-8.04, -5.3, FLOOR)
juke = p.add(1732, JUKE)
juke.rows = scene.move([scene.Thing('x', '', (0, 0, 0), p.building.rows, parts=[], collision=col.Collision('x'))], 90, (0, 0, 0), (0, 0, 0))[0].rows
box = np.vstack([B(juke.world(q.v)) for q in juke.parts])
juke.position = juke.position + p.world((-8.34 - box[:, 0].min(), -5.3 - (box[:, 1].min() + box[:, 1].max()) / 2, FLOOR - box[:, 2].min()))[0] - p.world((0, 0, 0))[0]


def tint(thing, near, strength=0.35):
    """The green light falls on what is near it: less red and blue in the colours of the points."""
    for q in thing.parts:
        if q.day is None:
            continue
        v = B(thing.world(q.v))
        d = np.hypot(v[:, 0] - SHELF_X, np.maximum(np.maximum(-1.5 - v[:, 1], v[:, 1] - 2.4), 0))
        k = np.clip(1 - d / near, 0, 1)[:, None] * strength
        for name in ('day', 'night'):
            a = getattr(q, name).astype(float)
            a[:, [0, 2]] *= 1 - k
            setattr(q, name, a.astype(np.uint8))


for name in ('ufo_barinterior', 'ufo_bar'):
    tint(things[name], 3.0)

# ---------------------------------------------------------------- windows, vestibule of the door
for i, (y0, y1) in enumerate(WINDOWS):
    sets.window(p, (-8.35, (y0 + y1) / 2, FLOOR), 0, width=y1 - y0, sill=WINDOW_Z[0] - FLOOR, height=WINDOW_Z[1] - WINDOW_Z[0], wall=0.37,
                panes=3, frame=(128, 122, 112), drapes=None, seed=i)

# The iron bars that the painted windows had.
bars = Model((-8.7, 2.6, -0.3))
p.texture('lpi_iron', like=('contachou1_lae2', 'metalic_64'))
IRON = (150, 152, 150)
for y0, y1 in WINDOWS:
    for y in np.linspace(y0 + 0.08, y1 - 0.08, 12):
        bars.box((-8.725, y - 0.012, WINDOW_Z[0]), (-8.70, y + 0.012, WINDOW_Z[1]), 'lpi_iron', IRON, skip='zZX')
    for z in (WINDOW_Z[0] + 0.12, WINDOW_Z[1] - 0.14):
        bars.box((-8.73, y0, z), (-8.705, y1, z + 0.028), 'lpi_iron', IRON, skip='X')
bars.make()

# The door is in the porch, 0.4 m behind the wall of the room. A small lobby of wood joins them.
lobby = Model((-8.1, -3.6, FLOOR))
wood_day, wood_night = tuple(int(v) for v in WOOD_DAY[:3]), tuple(int(v) for v in WOOD_NIGHT[:3])
p.texture('lpi_wood', like=('ufo_bar', 'des_ghotwood1'))
p.texture('lpi_wood', like=('ufo_bar', 'des_ghotwood1'))


def planks(low, high, faces):
    """Faces of the lobby with the planks of the wall, at the same scale."""
    for letter in faces:
        axis, side = 'xXyYzZ'.index(letter) // 2, 'xXyYzZ'.index(letter) % 2
        a, b = [k for k in range(3) if k != axis]
        c = np.tile(np.array(low, float), (4, 1))
        c[:, axis] = (low, high)[side][axis]
        c[:, a] = [low[a], high[a], high[a], low[a]]
        c[:, b] = [low[b], low[b], high[b], high[b]]
        facing = np.zeros(3)
        facing[axis] = 2 * side - 1
        flat = c.copy()
        flat[:, 1] = c[:, 1] if axis != 1 else c[:, 0]
        lobby.face(c, facing, 'lpi_wood', WOOD_UV(flat), wood_day, wood_night)
    x0, y0_, z0 = np.array(low) - lobby.origin
    x1, y1_, z1 = np.array(high) - lobby.origin
    lobby.solid.boxes.append((x0, y0_, z0, x1, y1_, z1, 0, 0, 0, 0))


for y0, y1 in ((DOOR_Y[0] - 0.10, DOOR_Y[0]), (DOOR_Y[1], DOOR_Y[1] + 0.10)):
    planks((-8.35, y0, FLOOR), (-7.90, y1, TOP), 'xXyY')
planks((-8.35, DOOR_Y[0], DOOR_TOP), (-7.90, DOOR_Y[1], TOP), 'xXz')
lobby.make()

p.opening((-8.095, DOOR_Y[0], SILL), (-7.9, DOOR_Y[1], DOOR_TOP), axis=0)  # the door in the porch
p.opening((BRICK_X, BACK_Y[0], SILL), (3.63, BACK_Y[1], BACK_TOP), axis=0)

# ---------------------------------------------------------------- what runs in the room
p.remove_door('UFOBAR', -88.59, 1378.36)
p.remove_door('K_ALIEN', -101.77, 1374.63)  # the back door of Enterable Hidden Interiors into the back room
p.explain('is mirrored compared with the outside', 'the planks and bricks of the room of the game, without letters or pictures')
p.date_door('UFOBAR')  # a drink with a girlfriend: the game only counts it through its own door

# The bar scripts of the game work in the room behind the counter, which moved with the wall.
zone_anchor = p.world((AT[0] - SHIFT, AT[1], AT[2]))[0]
numbers = p.zone_numbers.split('\n')[0] + '\nAnchor=%.4f,%.4f,%.4f, %.4f,%.4f,%.4f' % (ANCHOR + tuple(zone_anchor))
p.zone_numbers = numbers
low, high = p.box()
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))


def heading(d):
    return math.degrees(math.atan2(*(np.array([*d, 0]) @ p.building.rows)[:2] * (-1, 1))) % 360


# Preview1 stands in for the barman: bar_ambience always creates him with this model, at this first point of his.
p.ini = '''[Zone.LilProbeInn]
Interior=UFOBAR
Area=18
Box=%s
%s
Virtual=BAR,BARSTAF,FFPNC
Aware=INTMAN
Preview1=172, -223.26,1405.63,26.77, 87
PreviewRadius=50

[Indoor.LilProbeInn]
Box=%s
Name=UFOBAR
Sky=4
''' % (box, numbers, box)

# Who believes, and what they do. The barman comes from the bar script of the game.
BENCH = FLOOR + 0.2  # the booths stand on a low platform
PEOPLE = [
    (161, (-7.55, -1.22, BENCH), (0, 1), 'INT_OFFICE, OFF_Sit_Read'),        # the man with the notebook, in the first booth
    (32, (-7.55, 4.99, BENCH), (0, -1), 'INT_OFFICE, OFF_Sit_Bored_Loop'),   # waits for the lights, looks over his table
    (73, (-7.05, -7.55, STAGE), (-1, 0), 'COP_AMBIENT, Coplook_think'),      # studies the map of sightings
    (159, (-3.35, -7.85, STAGE), (-1, 0), 'POOL, POOL_Idle_Stance'),         # plays pool
]
p.ini += '\n[Crowd.LilProbeInn]\nCenter=%.2f,%.2f,%.2f\nRadius=45\n' % tuple(p.world((-5, -1, FLOOR + 1))[0]) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *p.world((at[0], at[1], at[2] + 0.1))[0], heading(d), i + 1, anim)
    for i, (model, at, d, anim) in enumerate(PEOPLE))

music.add(p, 'jukebox', (-7.72, -5.3, FLOOR + 1.0), 'K-DST', hours=(11, 23), volume=0.45)

# ---------------------------------------------------------------- checks
p.street = p.world((-11.6, -3.63, -3.13 + 0.6))[0]
P = lambda x, y, z=FLOOR: p.world((x, y, z + 0.6))[0]
p.goals = {'inside the street door': P(-7.3, -3.6), 'at the bar': P(-5.6, 0.0), 'between the booths and the bar': P(-6.2, 4.0),
           'at the pool table': P(-5.0, -6.6, STAGE), 'at the jukebox': P(-7.2, -5.3), 'behind the bar': P(-2.8, 1.0),
           'back room': P(0.8, 0.0), 'back door': P(2.7, -2.1), 'behind the house': P(4.9, -2.1, -3.13)}
p.climb('behind the house', back_door, 'the yard behind the house has the fences of the map, which were there before; they break and can be climbed')
EYES = [p.world((x, y, z + 1.65))[0] for x, y, z in (
    (-6.0, -3.6, FLOOR), (-6.0, 2.0, FLOOR), (-6.0, 6.5, FLOOR), (-3.0, -4.0, FLOOR), (-5.0, -8.0, STAGE), (-7.4, -3.6, FLOOR),
    (-2.6, 1.0, FLOOR), (0.5, 0.5, FLOOR), (2.4, -2.1, FLOOR))]


def views():
    """out/LilProbeInn/progress.png and views.png."""
    def shot(eye, target, fov=80, **kw):
        return scene.picture(p.things(), p.world(eye)[0], p.world(target)[0], (800, 450), fov, **kw)
    folder = os.path.join(p.save(), '')
    h = FLOOR + 1.7
    a = [shot((-20, -9, -0.8), (-8, -1, -1.3), 70), shot((-7.3, -3.9, h), (-3.0, 3.0, -2.2)),
         shot((-3.0, -2.6, h), (-8.0, 3.5, -2.0)), shot((-5.0, -1.0, h), (-5.2, -9.0, -1.9))]
    b = [shot((-6.4, 7.2, h), (-3.5, -5.0, -2.0)), shot((-2.6, -5.0, h + 0.4), (-8.0, -7.6, -1.4)),
         shot((-1.2, -0.9, h), (3.2, 0.8, -2.0), 90), shot((-6.0, -1.5, h), (-8.3, -4.6, -1.9), 90),
         shot((14, -9, 0.2), (3, -1, -1.8), 65), shot((-3, -1.0, 24), (-3, -0.9, -3), 55, cut=p.building.position[2] - 0.3)]
    for name, list_ in (('progress', a), ('views', a + b)):
        sheet = Image.new('RGB', (1600, 450 * ((len(list_) + 1) // 2)))
        for i, im in enumerate(list_):
            sheet.paste(im, (800 * (i % 2), 450 * (i // 2)))
        sheet.save(folder + name + '.png')


if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    views()
    print(p.zone_numbers.replace('\n', ' '))
