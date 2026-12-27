"""The Cluckin' Bell of Angel Pine, with the room FDCHICK of the game, a restroom and a storeroom with a back exit.

The building is turned by 38.5 degrees, so everything here is measured along its walls: u to the right seen from the front, v from
the front to the back, z up. The room is placed with its own x along u: u = x - SHIFT_U, v = y + SHIFT_V."""
import math
import os
import random
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import scene
from place import Place, bend, lower_ceiling
import sets

TURN = -38.5
_C, _S = math.cos(math.radians(TURN)), math.sin(math.radians(TURN))
AXES = np.array([[_C, _S, 0], [-_S, _C, 0], [0, 0, 1]])  # local = (u, v, z) @ AXES

SHIFT_U, SHIFT_V = 372.2, 4.15
FLOOR = 1000.85                      # the floor in the room's coordinates
GROUND = 0.06                        # and where it comes in the building
HEIGHT = 2.9                         # the new ceiling above the floor. The rear roof of the building is at 3.05
OLD_HEIGHT = 3.86
DOOR_TOP = 2.45                      # the top of an opening above the floor
STREET_TOP = 2.31                    # the door of the game at the front is lower


class Measured:
    """Thing.local for a building that is measured along its walls. A class, so that the checks can send it to other processes."""

    def __init__(self, position):
        self.position = position

    def __call__(self, v):
        return (np.asarray(v) - self.position) @ AXES.T


class TurnedPlace(Place):
    """A place whose building stands at an angle: "local" means measured along the walls of the building."""

    def turn_frame(self):
        self.building.local = Measured(self.building.position)

    def world(self, v):
        return np.atleast_2d(np.asarray(v, float)) @ AXES + self.building.position

    def change_building(self, parts=None, collision=None):
        super().change_building(parts, collision)
        self.turn_frame()

    def in_building(self, thing):
        return dict(rows=AXES @ thing.rows.T, origin=thing.building_origin)

    def opening(self, low, high, axis=1):
        self.openings.append({'low': low, 'high': high, 'axis': axis, 'rows': AXES, 'origin': self.building.position})

    def add(self, number, position, turn=0.0):
        """A model of the game at (u, v, z), turned counter-clockwise from the direction of the walls."""
        thing = super().add(number, position)
        a = math.radians(turn)
        thing.rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ AXES
        return thing


p = TurnedPlace('CluckinBellAngelPine', 'cuntw_dinerwst', (-2155, -2460), 12120)
p.turn_frame()


def uv(x, y, z=0.0):
    """(u, v, z) of a point of the room. z is above the floor."""
    return (x - SHIFT_U, y + SHIFT_V, GROUND + z)


# 1. The room of the game: interior 9. The dining room is 18.6 m long and the building 18.5 m, so the far end of the dining room
#    moves in by 0.7 m. The ceiling comes down from 3.86 to 2.9 m.
room = p.interior(368, -6, 1001, 25, 9)
lower = lower_ceiling(FLOOR, 1.2, OLD_HEIGHT, HEIGHT)


def squash(v):
    v = np.array(v, float)
    v[:, 0] -= np.clip((v[:, 0] - 376.0) / 0.9, 0, 1) * 0.7
    return v


def change(v):
    v = squash(lower(v))
    v[:, 2] = np.minimum(v[:, 2], FLOOR + HEIGHT)
    return v


SHELL, DUCT = 'int_chick_main', 'cj_aircon2'
BENT = (SHELL, DUCT)
# The doors of the old entrance, and the menu that hangs where the corner is cut off.
room = [t for t in room if t.number not in (1533, 1537) and t.name not in ('cj_cb_list2', 'donut_blinds', 'donut_blinds2')]
for i, t in enumerate(room):
    if t.name in BENT:
        room[i] = bend(t, change)
        continue
    points = np.vstack([t.world(q.v) for q in t.parts])
    above = points[:, 2].max() - t.position[2]
    new = change(t.position[None])[0]
    new[2] = min(new[2], FLOOR + HEIGHT - 0.04 - above)
    t.position = new
# The room has the board with the meals twice. The one over the juke box goes, and a sheet of our own hangs there.
room = [t for t in room if not (t.name == 'cj_cb_list1' and t.position[0] > 374)]


# 2. The parts of the room that do not fit in the building, in the room's coordinates.
def box(x0, y0, x1, y1, z0=-2.0, z1=8.0):
    return np.array((x0, y0, FLOOR + z0)), np.array((x1, y1, FLOOR + z1))


ROOM_AXES = np.eye(3)
CORNER_AXES = np.array([[1, 1, 0], [-1, 1, 0], [0, 0, 2 ** 0.5]]) / 2 ** 0.5
CORNER_LINE = 352.3  # x + y of the wall that cuts off the front left corner, which is round outside


def cut_room(thing, low, high, axes=ROOM_AXES):
    """Remove what is inside a box from the model and the collision of a thing of the room. The box is in room @ axes.T."""
    keywords = dict(rows=axes @ thing.rows.T, origin=-thing.position @ thing.rows.T)
    thing.parts = [q for q in (cut.part(q, low, high, **keywords) for q in thing.parts) if len(q.t)]
    if thing.collision is not None:
        thing.collision = cut.collision(thing.collision, low, high, **keywords)


PORCH = box(355, -25, 366.9, -11.7501)
NOTCH = box(374.75, -25, 395, -8.7)          # the covered walk outside the front door
corner = CORNER_LINE / 2 ** 0.5
CORNER = (np.array((0, -9999, 0)), np.array((corner, 9999, 9999)))
shell = next(t for t in room if t.name == SHELL)
for t in [t for t in room if t.name in BENT]:
    cut_room(t, *PORCH)
    cut_room(t, *NOTCH)
    cut_room(t, *CORNER, CORNER_AXES)
# The two doors that were only painted: to the restroom, and from the kitchen to the storeroom.
INNER_TOP = 2.07                     # a door inside the house
TOILET_DOOR, KITCHEN_DOOR = (364.465, 365.355), (-4.53, -3.64)
# The way to the restroom was a boxed niche of walls and ceiling at all heights. All of it goes, for one straight wall.
cut_room(shell, *box(363.5, -5.76, 366.665, -2.84, 0.001, HEIGHT + 0.3))  # from just above the floor, to leave no rim
cut_room(shell, *box(363.17, -5.749, 363.5, -2.84, 0.001, HEIGHT + 0.3))
cut_room(shell, *box(372.7, KITCHEN_DOOR[0], 372.99, KITCHEN_DOOR[1], 0.012, INNER_TOP))
# A few millimetres of one of its red walls stay below the cut and showed as a thin red line on the floor.
for k, q in enumerate(shell.parts):
    c = (q.v @ shell.rows + shell.position)[q.t]
    wall = np.array([q.materials[m]['texture'] == 'diner_wall5' for m in q.mat])
    rim = wall & (np.abs(c[..., 2] - FLOOR) < 0.009).all(1) & (np.abs(c[..., 1] + 3.14) < 0.05).all(1)
    shell.parts[k] = q.keep(np.where(~rim)[0])


def overlaps(t, test):
    v = np.vstack([t.world(q.v) for q in t.parts])
    return test(v.min(0), v.max(0))


# Loose things where the walls moved. Right of the front door there has to be room to come in.
for t in [t for t in room if t.name not in BENT]:
    if (overlaps(t, lambda low, high: high[0] > 373.6 and low[1] < -8.75)
            or overlaps(t, lambda low, high: low[0] + low[1] < CORNER_LINE + 0.3)
            or overlaps(t, lambda low, high: low[1] < -11.9)):
        room.remove(t)
# A low counter in the far part leaves no way past it now that the wall is closer. It goes, with what lay on it.
DIVIDER = (376.3, -8.65, 379.0, -5.8)
cut_room(shell, *box(*DIVIDER, 0.03, 1.3))
for t in [t for t in room if t.name not in BENT]:
    if overlaps(t, lambda low, high: low[0] > DIVIDER[0] and high[0] < DIVIDER[2] and low[1] > DIVIDER[1] and high[2] - FLOOR < 1.3):
        room.remove(t)
cut_room(shell, *box(374.6, -11.75, 374.76, -11.3, 0.6, 1.1))     # half a napkin dispenser left on the wall
# The front door opens inwards too. The table nearest to it left no way past the open door, so it goes; its bench
# stays, as a place to wait.
TABLE = (371.75, -11.74, 372.9, -9.3)
cut_room(shell, *box(*TABLE, 0.03, 1.2))
for t in [t for t in room if t.name not in BENT]:
    if overlaps(t, lambda low, high: low[0] > TABLE[0] - 0.3 and high[0] < TABLE[2] and high[1] < TABLE[3] and high[2] - FLOOR < 1.5):
        room.remove(t)
# The bits of the booth that stood right behind the door.
for i, q in enumerate(shell.parts):
    cut_room(shell, *box(373.6, -11.6, 374.74, -8.75, 0.03, 1.3))
    break

# 3. New walls, in the room's coordinates. Their light is the light of the closest points of the room.
light = [(shell.world(q.v), q.day, q.night) for q in shell.parts]
LIGHT_V = np.vstack([a for a, _, _ in light])
LIGHT_DAY, LIGHT_NIGHT = np.vstack([a for _, a, _ in light]), np.vstack([a for _, _, a in light])


def face(corners, facing, texture, uvs, day=None, night=None):
    """A rectangle or other flat polygon that is visible from the side of `facing`."""
    c = np.array(corners, float)
    if np.cross(c[1] - c[0], c[2] - c[0]) @ facing < 0:
        c, uvs = c[::-1], np.asarray(uvs)[::-1]
    t = [(0, i, i + 1) for i in range(1, len(c) - 1)]
    uvs = np.array(uvs, float)
    a, b = uvs[1] - uvs[0], uvs[2] - uvs[0]
    if a[0] * b[1] - a[1] * b[0] > 0:
        uvs[:, 0] = uvs[:, 0].min() + uvs[:, 0].max() - uvs[:, 0]
    if day is None:
        near = [int(np.argmin(np.linalg.norm(LIGHT_V - q, axis=1))) for q in c]
        day, night = LIGHT_DAY[near], LIGHT_NIGHT[near]
    else:
        day = np.tile(np.array((day, day, day, 255), np.uint8), (len(c), 1))
        night = np.tile(np.array((night, night, night, 255), np.uint8), (len(c), 1))
    normal = np.tile(np.asarray(facing, float) / np.linalg.norm(facing), (len(c), 1))
    return dff.Part(c, t, np.zeros(len(t), int), [dff.material(texture)], np.asarray(uvs, float), normal, day, night, flags=shell.parts[0].flags)


def unsqueezed(h):
    return h if h <= 1.2 else 1.2 + (h - 1.2) * (OLD_HEIGHT - 1.2) / (HEIGHT - 1.2)


def panelling(a, b, z0, z1, facing):
    """The wall of the dining room, from a to b (x, y), between two heights above the floor."""
    length = math.dist(a, b)
    levels = sorted({z0, z1} | {h for h in (1.2,) if z0 < h < z1})
    out = []
    for low, high in zip(levels, levels[1:]):
        c = [(*a, FLOOR + low), (*b, FLOOR + low), (*b, FLOOR + high), (*a, FLOOR + high)]
        t = [(0, 1 - unsqueezed(low) * 0.3885), (length * 0.31, 1 - unsqueezed(low) * 0.3885),
             (length * 0.31, 1 - unsqueezed(high) * 0.3885), (0, 1 - unsqueezed(high) * 0.3885)]
        out.append(face(c, facing, 'diner_wall5', t))
    return out


DOOR_Y = (-11.03, -9.59)  # the opening behind the front door
# The windows of the building, where its painted glass is, in (u, v). The painted frames around them stay.
SILL_Z, HEAD_Z = 0.84, 2.41
FRONT_OUT, LEFT_OUT = -7.83, -9.23
FRONT_WINDOWS = ((-7.79, -5.58), (-5.44, -3.23))  # u
LEFT_WINDOWS = ((-6.41, -4.71), (-4.59, -2.42), (-2.28, -0.11))  # v
ROUND_OUT = [(-9.194, -6.507), (-8.98, -7.02), (-8.42, -7.58), (-7.897, -7.798)]  # one window around the round corner
ROUND_IN = [(-9.02, -6.55), (-8.84, -6.90), (-8.36, -7.40), (-7.90, -7.60)]
FRONT_Y, LEFT_X = -11.75, 363.16  # the walls of the room behind them
to_room = lambda u, v: (u + SHIFT_U, v - SHIFT_V)

# The old walls with their painted windows go, and the floor keeps its place.
for low, high in (box(362.9, FRONT_Y - 0.2, 374.75, FRONT_Y + 0.15, 0.012, HEIGHT - 0.005),
                  box(362.9, -11.8, LEFT_X + 0.09, -5.6, 0.012, HEIGHT - 0.005),
                  box(380.85, -8.75, 381.4, -5.76, 0.012, HEIGHT - 0.005),
                  # The step between the dining room and the way to the restroom: the last window is there.
                  box(362.9, -5.7501, 364.2, -2.86, -0.1, HEIGHT + 0.2)):
    cut_room(shell, low, high)


def floor_uv(x, y):
    """The place of a floor point on the tile texture, as the floor of the room has it."""
    return x - 367.63, -y - 8.26


def with_holes(a, b, holes, facing):
    """A wall of the dining room from a to b, with windows. holes: (from, to) along the wall in metres."""
    length = math.dist(a, b)
    at = lambda s: (a[0] + (b[0] - a[0]) * s / length, a[1] + (b[1] - a[1]) * s / length)
    out, done = [], 0.0
    for s0, s1 in sorted(holes):
        if s0 - done > 0.005:
            out += panelling(at(done), at(s0), 0, HEIGHT, facing)
        out += panelling(at(s0), at(s1), 0, SILL_Z - GROUND, facing)
        out += panelling(at(s0), at(s1), HEAD_Z - GROUND, HEIGHT, facing)
        done = s1
    if length - done > 0.005:
        out += panelling(at(done), b, 0, HEIGHT, facing)
    return out
walls = []
walls += panelling((374.75, -11.75), (374.75, DOOR_Y[0]), 0, HEIGHT, (-1, 0, 0))
walls += panelling((374.75, DOOR_Y[1]), (374.75, -8.7), 0, HEIGHT, (-1, 0, 0))
walls += panelling((374.75, DOOR_Y[0]), (374.75, DOOR_Y[1]), STREET_TOP, HEIGHT, (-1, 0, 0))
walls += panelling((374.75, -8.7), (381.06, -8.7), 0, HEIGHT, (0, 1, 0))
front_x = to_room(-7.82, 0)[0]
walls += with_holes((front_x, FRONT_Y), (374.75, FRONT_Y), [(to_room(a, 0)[0] - front_x, to_room(b, 0)[0] - front_x) for a, b in FRONT_WINDOWS], (0, 1, 0))
left_y = to_room(0, -6.42)[1]
walls += with_holes((LEFT_X, left_y), (LEFT_X, -2.87), [(to_room(0, a)[1] - left_y, to_room(0, b)[1] - left_y) for a, b in LEFT_WINDOWS], (1, 0, 0))
# The round corner.
corner_wall = [to_room(*q) for q in [(-9.04, -6.42)] + ROUND_IN + [(-7.82, -7.60)]]
for i, (a, b) in enumerate(zip(corner_wall, corner_wall[1:])):
    facing = (-(b[1] - a[1]), b[0] - a[0], 0) if (b[0] - a[0]) * 1 - (b[1] - a[1]) * -1 else (1, 1, 0)
    if np.dot(facing[:2], (1, 1)) < 0:
        facing = (-facing[0], -facing[1], 0)
    walls += with_holes(a, b, [(0, math.dist(a, b))] if 0 < i < len(corner_wall) - 2 else [], facing)
# Its floor and ceiling, which the straight cut left open.
middle = to_room(-8.3, -6.6)
for a, b in zip(corner_wall, corner_wall[1:]):
    for z, up in ((0.0, 1), (HEIGHT, -1)):
        c = [(*middle, FLOOR + z - 0.001 * up), (*a, FLOOR + z - 0.001 * up), (*b, FLOOR + z - 0.001 * up)]
        walls.append(face(c, (0, 0, up), 'cj_tile1' if up > 0 else 'ceilingtile1_128',
                          [floor_uv(*q[:2]) if up > 0 else (q[0] * 0.5, q[1] * 0.5) for q in c]))
# The end wall of the dining room, and the nook beside the way to the restroom.
walls += panelling((381.06, -8.7), (381.06, -5.75), 0, HEIGHT, (-1, 0, 0))
walls += panelling((LEFT_X, -2.87), (TOILET_DOOR[0], -2.87), 0, HEIGHT, (0, -1, 0))
walls += panelling((TOILET_DOOR[0], -2.87), (TOILET_DOOR[1], -2.87), INNER_TOP, HEIGHT, (0, -1, 0))
walls += panelling((TOILET_DOOR[1], -2.87), (366.47, -2.87), 0, HEIGHT, (0, -1, 0))
walls += panelling((366.45, -5.75), (366.45, -2.87), 0, HEIGHT, (-1, 0, 0))
for way in (-1, 1):       # the end of that wall, seen from both sides; the end of the counter is just behind it
    walls.append(face([(x, -5.75, FLOOR + z) for x, z in ((366.45, 0), (366.68, 0), (366.68, HEIGHT), (366.45, HEIGHT))], (0, way, 0),
                      'diner_wall5', [(0, 0), (0.07, 0), (0.07, 1), (0, 1)]))
walls.append(face([(366.47, y, FLOOR + z) for y, z in ((-5.75, 0), (-1.7, 0), (-1.7, HEIGHT), (-5.75, HEIGHT))], (1, 0, 0),
                  'swimpoolbtm1_128', [(0, HEIGHT), (4.05, HEIGHT), (4.05, 0), (0, 0)]))      # its side in the kitchen
# The end of the shelf under the windows, which the niche used to hide.
walls.append(face([(x, -5.75, FLOOR + z) for x, z in ((363.25, 0.93), (363.41, 0.93), (363.41, 1.05), (363.25, 1.05))], (0, 1, 0),
                  'cj_wood1', [(0, 0), (0.2, 0), (0.2, 0.1), (0, 0.1)]))
# Behind the long wall of the far part: it has a thin slot, and does not reach into the corner.
walls += panelling((376.0, -5.735), (381.09, -5.735), 0, HEIGHT, (0, -1, 0))
walls += panelling((381.075, -5.9), (381.075, -5.72), 0, HEIGHT, (-1, 0, 0))
for z, up, texture in ((0.0, 1, 'cj_tile1'), (HEIGHT, -1, 'ceilingtile1_128')):
    c = [(LEFT_X, -5.75), (366.65, -5.75), (366.65, -2.87), (LEFT_X, -2.87)]
    if up > 0:      # just under the floor of the room, which has gaps here
        z = -0.002
    if up < 0:      # a little over its neighbours, so that no seam is open
        c, z = [(LEFT_X, -5.765), (366.69, -5.765), (366.69, -2.83), (LEFT_X, -2.83)], z
    walls.append(face([(*q, FLOOR + z) for q in c], (0, 0, up), texture,
                      [floor_uv(x, y) if up > 0 else (x * 0.5, y * 0.5) for x, y in c]))
walls.append(face([(x, y, FLOOR + HEIGHT) for x, y in ((380.9, -8.72), (381.1, -8.72), (381.1, -5.73), (380.9, -5.73))],
                  (0, 0, -1), 'ceilingtile1_128', [(0, 0), (0.1, 0), (0.1, 1.5), (0, 1.5)]))
# The strip of kitchen ceiling that the old niche hid.
walls.append(face([(x, y, FLOOR + HEIGHT) for x, y in ((365.98, -2.84), (366.69, -2.84), (366.69, -1.68), (365.98, -1.68))],
                  (0, 0, -1), 'ceilingtile1_128', [(0, 0), (0.36, 0), (0.36, 0.58), (0, 0.58)]))
for q in walls:
    q.v = q.v - shell.position
    shell.parts.append(q)
    shell.collision.add_faces(q.v, q.t, int(shell.collision.mat[0]))

# 4. The restroom and the storeroom, behind the kitchen.
# Copies of textures of the room, for the archive of our models.
TILE, FLOOR_TILE, CEILING = [p.texture(n, like=(shell.archive, n)) for n in ('swimpoolbtm1_128', 'cj_tile1', 'ceilingtile1_128')]
ceiling_at = FLOOR + HEIGHT
back = []


def wear(image, strength):
    """Stains and grain, so that nothing looks new."""
    r = random.Random(image.tobytes()[:64])
    a = np.asarray(image, float)
    noise = np.random.default_rng(r.randrange(1 << 30)).normal(0, strength, a.shape[:2])
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for _ in range(6):
        cx, cy, radius = r.uniform(0, a.shape[1]), r.uniform(0, a.shape[0]), r.uniform(12, 50)
        noise -= 14 * np.clip(1 - np.hypot(x - cx, y - cy) / radius, 0, 1)
    image.paste(Image.fromarray(np.clip(a + noise[..., None], 0, 255).astype(np.uint8)))


def rough(name, colour, lines):
    """A grey surface with stains. lines: draw the joints of concrete blocks."""
    image = Image.new('RGB', (256, 256), colour)
    if lines:
        d = ImageDraw.Draw(image)
        for row in range(5):
            y = row * 256 // 5
            d.line((0, y, 256, y), fill=tuple(c - 34 for c in colour), width=3)
            for x in range(64 if row % 2 else 0, 256, 128):
                d.line((x, y, x, y + 51), fill=tuple(c - 34 for c in colour), width=3)
    wear(image, 13)
    return p.texture(name, image, plain=True)


BLOCKS = rough('cb_blocks', (150, 152, 134), True)
CONCRETE = rough('cb_concrete', (112, 108, 100), False)


def tiles(a, b, facing, hole=None, texture=BLOCKS, top=DOOR_TOP):
    """A wall of the back rooms from a to b. hole: (from, to) along the wall in metres, for a doorway."""
    length = math.dist(a, b)
    at = lambda s: (a[0] + (b[0] - a[0]) * s / length, a[1] + (b[1] - a[1]) * s / length)
    spans = [(0, length, 0, HEIGHT)]
    if hole:
        spans = [(0, hole[0], 0, HEIGHT), (hole[1], length, 0, HEIGHT), (hole[0], hole[1], top, HEIGHT)]
    for s0, s1, z0, z1 in spans:
        c = [(*at(s0), FLOOR + z0), (*at(s1), FLOOR + z0), (*at(s1), FLOOR + z1), (*at(s0), FLOOR + z1)]
        back.append(face(c, facing, texture, [(s0, -z0), (s1, -z0), (s1, -z1), (s0, -z1)], 118 if texture == BLOCKS else 135, 38))


def flat(x0, y0, x1, y1, floor=CONCRETE):
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    scale = 1.0 if floor == FLOOR_TILE else 0.5  # the tiles as large as in the dining room
    back.append(face([(*q, FLOOR) for q in c], (0, 0, 1), floor, [(x * scale, y * scale) for x, y in c], 120, 40))
    back.append(face([(*q, ceiling_at) for q in c], (0, 0, -1), CEILING, [(x * 0.5, y * 0.5) for x, y in c], 130, 55))


# The restroom.
flat(363.16, -2.75, 366.0, 0.2, FLOOR_TILE)
tiles((363.16, 0.2), (366.0, 0.2), (0, -1, 0), texture=TILE)
tiles((363.16, -2.75), (363.16, 0.2), (1, 0, 0), texture=TILE)
tiles((366.0, -2.75), (366.0, 0.2), (-1, 0, 0), texture=TILE)
tiles((363.16, -2.75), (366.0, -2.75), (0, 1, 0), (TOILET_DOOR[0] - 363.16, TOILET_DOOR[1] - 363.16), TILE, INNER_TOP)
# The storeroom, with a short leg to the kitchen door.
EXIT_U = (-3.21, -1.78)
EXIT = (SHIFT_U + EXIT_U[0], SHIFT_U + EXIT_U[1])
flat(366.2, -1.7, 373.01, 0.2)
flat(373.01, -5.6, 375.4, 0.2)
tiles((366.2, 0.2), (375.4, 0.2), (0, -1, 0), (EXIT[0] - 366.2, EXIT[1] - 366.2))
tiles((366.2, -1.7), (366.2, 0.2), (1, 0, 0))
tiles((366.2, -1.7), (373.01, -1.7), (0, 1, 0))
tiles((373.01, -5.6), (373.01, -1.7), (1, 0, 0), (KITCHEN_DOOR[0] + 5.6, KITCHEN_DOOR[1] + 5.6), top=INNER_TOP)
tiles((373.01, -5.6), (375.4, -5.6), (0, 1, 0))
for y, way in zip(KITCHEN_DOOR, (1, -1)):      # the sides of the doorway, between the door and this wall
    tiles((372.83, y), (373.01, y), (0, way, 0))
for x, way in zip(TOILET_DOOR, (1, -1)):       # and of the restroom door, through the wall
    tiles((x, -2.87), (x, -2.75), (way, 0, 0), texture=TILE)


def lintel(x0, y0, x1, y1):
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    back.append(face([(*q, FLOOR + INNER_TOP) for q in c], (0, 0, -1), TILE, [(x * 0.5, y * 0.5) for x, y in c], 120, 40))


lintel(TOILET_DOOR[0], -2.87, TOILET_DOOR[1], -2.75)
lintel(372.83, KITCHEN_DOOR[0], 373.01, KITCHEN_DOOR[1])
tiles((375.4, -5.6), (375.4, 0.2), (-1, 0, 0))

# 5. Everything goes into the building. The anchor is the till, as in the zones of Open San Andreas.
ANCHOR = (368.37, -4.99, FLOOR)
moved = p.put(room, TURN, ANCHOR, uv(*ANCHOR[:2]))

def keep_effects(extension, wanted):
    """The extension of a model with only the wanted effects, in the order of dff.effects."""
    out = b''
    for kind, start, end, version in assets.chunks(extension, 0, len(extension)):
        body = extension[start:end]
        if kind == dff.EFFECTS:
            entries, at = [], 4
            for _ in range(struct.unpack_from('<I', body, 0)[0]):
                size = 20 + struct.unpack_from('<I', body, at + 16)[0]
                entries.append(body[at:at + size])
                at += size
            entries = [e for e, keep in zip(entries, wanted) if keep]
            body = struct.pack('<I', len(entries)) + b''.join(entries)
        out += struct.pack('<III', kind, len(body), version) + body
    return out


# The nine lamps and glows of the shell hang below the new ceiling and do not shine through the roof.
for t in moved:
    if t.name == SHELL:
        for q in t.parts:
            q.extension = dff.move_effects(q, lambda points: points - (0, 0, 0.2))
            q.extension = dff.hide_glow_behind_walls(q)
            places = t.world(dff.effect_points(q))
            where = (places - p.building.position) @ AXES.T
            q.extension = keep_effects(q.extension, ~((where[:, 0] > 374.75 - SHIFT_U) & (where[:, 1] < -8.7 + SHIFT_V)))
    if t.name in BENT:
        p.model(t)

# The boards above the counter are only drawn from 20 m, and can be seen through the windows from further away.
boards = [t for t in moved if t.name == 'cj_cb_list1']
BOARD_SIZE = 0.8  # smaller than in the game, under the same top edge, so that it does not hide who serves
for board in boards:
    v = np.vstack([q.v for q in board.parts])
    anchor = (v.min(0) + v.max(0)) / 2
    anchor[2] = v[:, 2].max()
    size = np.where(np.arange(3) == np.argmin(np.ptp(v, axis=0)), 1.0, BOARD_SIZE)  # its depth stays
    for q in board.parts:
        q.v = anchor + (q.v - anchor) * size
    p.model(board)


def material_merge(parts):
    """One part for each texture, so that a model of ours is one mesh."""
    return dff.merge(parts) if len(parts) > 1 else parts[0]


def ours(parts, solid=True, origin=(368.0, -5.0, FLOOR)):
    """A model of ours from parts in the room's coordinates."""
    origin = np.array(origin, float)
    for q in parts:
        q.v = q.v - origin
        q.flags = shell.parts[0].flags
    mesh = material_merge(parts)
    mesh.render = shell.parts[0].render
    collision = col.Collision('new', 0)
    if solid:
        collision.add_faces(mesh.v, mesh.t, 0)
    here = uv(origin[0], origin[1], origin[2] - FLOOR)
    return p.make([mesh], here, collision, rows=AXES)


ours(back)


# 6. Our own things. Textures first.
def font(size, name='arialbd.ttf'):
    return ImageFont.truetype(name, size)


def paper(name, lines, size=(256, 256), back_colour=(226, 214, 184), frame=(120, 30, 24), head=None):
    """A printed sheet: lines of (text, size, colour), centred, on worn paper."""
    w, h = size
    image = Image.new('RGB', size, back_colour)
    d = ImageDraw.Draw(image)
    y = 14
    if head:
        d.rectangle((0, 0, w, head[1]), fill=frame)
        d.text((w / 2, head[1] / 2), head[0], font=font(head[2]), fill=(250, 232, 150), anchor='mm')
        y = head[1] + 8
    for text, points, colour in lines:
        while d.textlength(text, font=font(points)) > w * 0.88:
            points -= 1
        d.text((w / 2, y), text, font=font(points), fill=colour, anchor='ma')
        y += points + 8
    assert y <= h * 0.95, (name, 'text below the sheet', y)
    if head:
        assert d.textlength(head[0], font=font(head[2])) <= w * 0.9, (name, 'heading too wide')
    d.rectangle((2, 2, w - 3, h - 3), outline=frame, width=4)
    wear(image, 9)
    return p.texture(name, image)


INK, RED = (40, 30, 26), (150, 24, 20)


POSTERS = {
    'cb_hiring': paper('cb_hiring', [('COOKS AND', 26, INK), ('CASHIERS', 26, INK), ('ALL SHIFTS', 26, RED), ('Uniform provided', 17, INK),
                                     ('Ask at the counter', 17, INK)], head=('NOW HIRING', 56, 34)),
    'cb_hours': paper('cb_hours', [('Monday to Friday', 22, INK), ('10 AM - 11 PM', 30, RED), ('Saturday and Sunday', 20, INK),
                                   ('11 AM - 1 AM', 30, RED)], head=('OPEN', 56, 40)),
    'cb_grade': paper('cb_grade', [('San Andreas Health Dept.', 16, INK), ('B', 110, RED), ('Food service permit', 18, INK), ('Inspected 1991', 14, INK)],
                      head=('FOOD INSPECTION', 44, 22)),
    'cb_missing': paper('cb_missing', [('FAMILY BUCKET', 24, RED), ('12 pieces', 24, INK), ('and 4 sodas', 24, INK), ('Ask at the counter', 18, INK)],
                        head=('TRY OUR', 56, 34)),
    'cb_wash': paper('cb_wash', [('EMPLOYEES', 30, INK), ('MUST WASH', 30, INK), ('HANDS', 44, RED), ('Soap 25c. No credit.', 17, INK)],
                     back_colour=(230, 232, 226), frame=(30, 60, 110)),
    'cb_freeze': paper('cb_freeze', [('KEEP THE', 30, RED), ('FREEZER SHUT', 26, RED), ('Check the date', 20, INK), ('on every box', 20, INK)],
                       head=('NOTICE', 56, 34)),
}
def menu(name, rows):
    """A dark board of the menu: dishes and prices, then a line of small print."""
    image = Image.new('RGB', (256, 256), (58, 28, 16))
    d = ImageDraw.Draw(image)
    d.rectangle((4, 4, 251, 251), outline=(214, 160, 44), width=5)
    y = 16
    for dish, price, small in rows:
        d.text((128, y), dish, font=font(29), fill=(252, 236, 170), anchor='ma')
        d.text((128, y + 34), price, font=font(46), fill=(232, 60, 36), anchor='ma')
        d.text((128, y + 86), small, font=font(16), fill=(238, 224, 196), anchor='ma')
        y += 118
    wear(image, 7)
    return p.texture(name, image)


menu('cb_menu1', [("LITTLE MEAL", '$2', 'For the kids'), ("BIG MEAL", '$5', 'With fries and soda')])
menu('cb_menu2', [("HUGE MEAL", '$10', 'Feeds two'), ("SALAD MEAL", '$10', 'With house dressing')])
WOMEN_MEN = paper('cb_restroom', [('RESTROOM', 40, (245, 240, 225)), ('Customers only', 24, (245, 240, 225))], (256, 128), (30, 50, 96), (210, 200, 170))
STAFF = paper('cb_staff', [('STAFF ONLY', 40, (245, 240, 225)), ('No customers', 22, (245, 240, 225))], (256, 128), (126, 28, 24), (210, 200, 170))
EXIT_SIGN = paper('cb_exit', [('EXIT', 72, (245, 240, 225))], (256, 128), (30, 104, 52), (220, 220, 200))


def poster(name, centre, facing, width, height):
    """A sheet 8 mm before a wall. centre: (x, y, height above the floor) on the wall, facing: the direction out of the wall."""
    n = np.array((facing[0], facing[1], 0), float)
    n /= np.linalg.norm(n)
    right = np.cross((0, 0, 1), n)
    c = np.array((centre[0], centre[1], FLOOR + centre[2])) + 0.008 * n
    corners = [c + right * sx * width / 2 + np.array((0, 0, sy * height / 2)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return face(corners, n, name, [(0, 1), (1, 1), (1, 0), (0, 0)])


sheets = [
    poster('cb_hiring', (381.06, -7.3, 1.6), (-1, 0), 0.6, 0.6),
    poster('cb_grade', (374.75, -9.15, 1.55), (-1, 0), 0.45, 0.55),
    poster('cb_hours', (377.1, -5.76, 1.95), (0, -1), 0.65, 0.7),
    poster('cb_missing', (375.4, -8.7, 1.65), (0, 1), 0.55, 0.62),
    poster('cb_wash', (366.0, -1.2, 1.5), (-1, 0), 0.45, 0.45),
    poster('cb_freeze', (372.0, -1.7, 1.6), (0, 1), 0.5, 0.5),
    poster('cb_restroom', (364.91, -2.87, 2.62), (0, -1), 0.7, 0.28),
    poster('cb_mirror', (364.55, 0.2, 1.48), (0, -1), 0.48, 0.62),  # above the basin of the restroom
    poster('cb_staff', (372.83, -4.08, 2.62), (-1, 0), 0.7, 0.28),
    poster('cb_exit', (0.5 * (EXIT[0] + EXIT[1]), 0.2, 2.66), (0, -1), 0.6, 0.26),
]
# The boards above the counter have two empty frames in their middle.
for board in boards:
    points = (np.vstack([board.world(q.v) for q in board.parts]) - p.building.position) @ AXES.T
    left, bottom = points[:, 0].min() + SHIFT_U, points[:, 2].min() - GROUND
    wall_y = points[:, 1].max() - SHIFT_V - 0.06 + 0.012
    for k, name in enumerate(('cb_menu1', 'cb_menu2')):
        sheets.append(poster(name, (left + BOARD_SIZE * (1.11 + 0.72 * k), wall_y - 0.008, bottom + BOARD_SIZE * 0.58), (0, -1), BOARD_SIZE * 0.66, BOARD_SIZE * 0.99))
ours(sheets, solid=False)


def mirror():
    """A mirror in a steel frame: pale glass with two slanted streaks of light."""
    y, x = np.mgrid[0:128, 0:128]
    shine = np.clip(1 - np.abs((x + y) % 128 - 50) / 14, 0, 1)
    a = np.array((150.0, 168, 176)) + (60 - y / 2.5)[..., None] * 0.6 + shine[..., None] * 45
    image = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    ImageDraw.Draw(image).rectangle((0, 0, 127, 127), outline=(120, 124, 128), width=5)
    return image


p.texture('cb_mirror', mirror(), plain=True)


def cardboard():
    image = Image.new('RGB', (128, 128), (150, 116, 72))
    d = ImageDraw.Draw(image)
    d.rectangle((0, 56, 128, 70), fill=(122, 94, 58))
    d.text((64, 22), "CLUCKIN' BELL", font=font(15), fill=(128, 22, 18), anchor='mm')
    d.text((64, 42), 'FROZEN PARTS', font=font(13), fill=INK, anchor='mm')
    d.text((64, 88), 'KEEP', font=font(12), fill=INK, anchor='mm')
    d.text((64, 104), 'FROZEN', font=font(12), fill=INK, anchor='mm')
    d.rectangle((1, 1, 126, 126), outline=(92, 68, 40), width=3)
    wear(image, 12)
    return p.texture('cb_box', image)


def plain(name, colour, grain=10):
    image = Image.new('RGB', (64, 64), colour)
    wear(image, grain)
    return p.texture(name, image, plain=True)


BOX, STEEL = cardboard(), plain('cb_steel', (112, 116, 120))
UNDERSIDE = plain('cb_underside', (84, 86, 90))


def block(x0, y0, z0, x1, y1, z1, texture, day=150, night=48):
    """A closed box in the room's coordinates, z above the floor."""
    out = []
    x, y, z = (x0, x1), (y0, y1), (FLOOR + z0, FLOOR + z1)
    for axis, side in ((0, 0), (0, 1), (1, 0), (1, 1), (2, 1), (2, 0)):
        a, b = [i for i in range(3) if i != axis]
        corners = []
        for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
            q = [x[0], y[0], z[0]]
            q[axis] = (x, y, z)[axis][side]
            q[a], q[b] = (x, y, z)[a][i], (x, y, z)[b][j]
            corners.append(q)
        normal = np.zeros(3)
        normal[axis] = 1 if side else -1
        texture_points = [(0, 1), (1, 1), (1, 0), (0, 0)]
        out.append(face(corners, normal, UNDERSIDE if texture == STEEL and axis == 2 and not side else texture, texture_points, day, night))
    return out


def shelving(x0, x1, y0, y1, seed):
    """A steel rack with three boards and boxes on them."""
    r = random.Random(seed)
    parts = []
    for x in (x0, x1 - 0.05):
        for y in (y0, y1 - 0.05):
            parts += block(x, y, 0, x + 0.05, y + 0.05, 2.0, STEEL)
    for z in (0.25, 0.85, 1.45):
        parts += block(x0, y0, z, x1, y1, z + 0.04, STEEL)
        at = x0 + 0.08
        while at < x1 - 0.5:
            w, h = r.uniform(0.34, 0.5), r.uniform(0.24, 0.45)
            parts += block(at, y0 + 0.03, z + 0.04, at + w, y1 - 0.03 - r.uniform(0, 0.1), z + 0.04 + h, BOX)
            at += w + r.uniform(0.03, 0.2)
    return parts


racks = shelving(366.3, 368.3, -0.3, 0.18, 1) + shelving(370.7, 372.7, -0.3, 0.18, 2)
racks += block(374.65, -1.3, 0, 375.35, -0.55, 0.45, BOX) + block(374.7, -1.25, 0.45, 375.3, -0.65, 0.85, BOX)
ours(racks)

# A folding sign where the floor has just been mopped, and the worn mat inside the door.
YELLOW = paper('cb_wet', [('CAUTION', 46, INK), ('WET FLOOR', 34, INK), ('Watch your step', 24, RED)], (256, 256), (226, 184, 24), INK)
mat_image = Image.new('RGB', (256, 128), (62, 52, 46))
ImageDraw.Draw(mat_image).text((128, 64), 'WIPE YOUR FEET', font=font(24), fill=(128, 110, 88), anchor='mm')
ImageDraw.Draw(mat_image).rectangle((6, 6, 249, 121), outline=(110, 40, 30), width=6)
wear(mat_image, 22)
MAT = p.texture('cb_mat', mat_image)


def wet_sign(x, y):
    parts = []
    for side in (-1, 1):
        c = [(x - 0.17, y + side * 0.16, FLOOR), (x + 0.17, y + side * 0.16, FLOOR), (x + 0.13, y + side * 0.012, FLOOR + 0.62),
             (x - 0.13, y + side * 0.012, FLOOR + 0.62)]
        t = [(0, 1), (1, 1), (1, 0), (0, 0)] if side < 0 else [(1, 1), (0, 1), (0, 0), (1, 0)]
        out = np.array((0, side, 0.24))
        parts.append(face(c, out, YELLOW, t, 170, 55))
        parts.append(face([np.array(q) - (0, side * 0.012, 0) for q in c], -out, YELLOW, t, 120, 40))
    ridge = [(x + dx, y + dy, FLOOR + 0.62) for dx, dy in ((-0.13, -0.012), (0.13, -0.012), (0.13, 0.012), (-0.13, 0.012))]
    parts.append(face(ridge, np.array((0.0, 0, 1)), YELLOW, [(0, 0.04), (1, 0.04), (1, 0), (0, 0)], 170, 55))
    return parts


ours(wet_sign(365.3, -10.2))
ours([face([(373.55, -10.95, FLOOR + 0.006), (374.7, -10.95, FLOOR + 0.006), (374.7, -9.7, FLOOR + 0.006), (373.55, -9.7, FLOOR + 0.006)],
           (0, 0, 1), MAT, [(0, 1), (0, 0), (1, 0), (1, 1)])], solid=False)


# 7. Things of the game.
def put_game(number, x, y, z, turn=0.0):
    """turn: counter-clockwise from the room's own axes."""
    return p.add(number, uv(x, y, z), turn)


put_game(2452, 374.9, -3.6, 0, -90)           # drinks cooler with Sprunk, stock in the storeroom
_front_row = np.array(uv(374.9, -3.6, 0)) + (-0.23, -0.3, 0)  # the origin of the cooler is 0.3 m from its middle
sets.drinks(p, _front_row, 180, 1.3, (0.175, 0.565, 1.04, 1.475))  # its shelves are empty in the game
put_game(1732, 377.6, -6.05, 0.86, 0)         # juke box, against the wall of the far part
put_game(2714, 367.9, -11.70, 1.75, 0)       # the neon sign in a front window
put_game(2714, 367.9, -11.53, 1.75, 180)     # its second face, so that it also reads right from the tables
put_game(2690, 372.68, -5.3, 0.45, -90)      # fire extinguisher in the kitchen
put_game(2525, 363.7, -0.31, 0, 0)           # toilet
put_game(2523, 364.55, -0.32, 0, 0)          # basin
put_game(1230, 374.2, -1.25, 0.4, 12)        # a box that nobody has put away
put_game(2147, 374.9, -2.0, 0, -90)          # fridge in the storeroom
put_game(2361, 373.6, -0.35, 0, 0)           # chest freezer in the storeroom
put_game(1778, 373.4, -5.1, 0, 90)           # mop and pail
put_game(2690, 373.1, -2.3, 0.45, 90)
for x, y in ((364.6, -1.3), (368.2, -0.9), (371.6, -0.9), (374.2, -3.6)):
    put_game(2740, x, y, HEIGHT - 0.165)     # lamps
# Doors that open. The front door is the one of the game.
SILL = GROUND - 0.02                 # the bottom of a doorway, clearly under the floor of the room
exit_v = SHIFT_V + 0.2 + 0.17
p.add(1533, (-3.25, exit_v, GROUND - 0.005))

# The doors inside have a real size. Each turns at the wall, 3 cm outside its opening.
INSIDE_DOORS = [p.door('panel', uv(TOILET_DOOR[0] - 0.03, -2.81), TURN),     # p.door counts from the model, not the walls
                p.door('kitchen', uv(372.92, KITCHEN_DOOR[0] - 0.03), 90 + TURN)]

# What hung on the kitchen side of the old wall moves with it.
for t in p.room:
    if t.name == 'cj_fly_killer' and p.building.local(t.position)[0] < 367.5 - SHIFT_U:
        t.position = t.position - p.world(uv(0.19, 0))[0] + p.world(uv(0, 0))[0]

# 8. The building.
building = p.building
WALL_OUT = 4.67                      # the back wall of the building
STREET_OUT = 2.845                   # the dark surround of the front door
STREET_V = (DOOR_Y[0] + SHIFT_V, DOOR_Y[1] + SHIFT_V)
STREET_ROOM = 374.75 - SHIFT_U


def in_frame(q):
    return q.v[q.t] @ AXES.T


def along_segment(a, b):
    """A frame for a straight piece of the round corner: rows (along, inward, up), its start in (u, v, z), its length."""
    a, b = np.array((*a, 0.0)), np.array((*b, 0.0))
    s = (b - a) / np.linalg.norm(b - a)
    n = np.cross((0, 0, 1), s)
    if n[0] + n[1] < 0:
        n = -n
    return np.array([s, n, (0, 0, 1)]), a, float(np.linalg.norm(b - a))


parts = []
for q in building.parts:
    corners = in_frame(q)
    drop = []
    for i in range(len(q.t)):
        if q.texture(i) == 'metaldoor01_256':
            drop.append(i)
        # The dark box behind the front door, and the sides of the doorway, which our frame replaces.
        elif q.texture(i) == 'patio1' and not (np.ptp(corners[i][:, 0]) < 0.05 and corners[i][:, 0].mean() > 2.8):
            drop.append(i)
    q = q.keep([i for i in range(len(q.t)) if i not in drop])
    frame = dict(rows=AXES, origin=np.zeros(3))
    q = cut.part(q, (2.4, STREET_V[0], 0.025), (3.0, STREET_V[1], GROUND + STREET_TOP), **frame)
    q = cut.part(q, (EXIT_U[0], 4.3, 0.025), (EXIT_U[1], 4.8, GROUND + DOOR_TOP), **frame)
    for a, b in FRONT_WINDOWS:
        q = cut.part(q, (a, FRONT_OUT - 0.15, SILL_Z), (b, FRONT_OUT + 0.15, HEAD_Z), **frame)
    for a, b in LEFT_WINDOWS:
        q = cut.part(q, (LEFT_OUT - 0.15, a, SILL_Z), (LEFT_OUT + 0.15, b, HEAD_Z), **frame)
    for a, b in zip(ROUND_OUT, ROUND_OUT[1:]):
        rows, origin, length = along_segment(a, b)
        q = cut.part(q, (-0.003, -0.08, SILL_Z), (length + 0.003, 0.08, HEAD_Z), rows=rows @ AXES, origin=origin @ AXES)
    parts.append(q)


def turned(part):
    """A part that was made along the walls of the building, turned into the building model."""
    part.v = part.v @ AXES
    part.normal = part.normal @ AXES
    return part


# The frames of the two doorways, and the strips beside the front door where the surround was wider than the door.
parts.append(turned(cut.frame((STREET_ROOM, STREET_V[0], SILL), (STREET_OUT, STREET_V[1], GROUND + STREET_TOP), 0, 'vgs_whitewall_128', uv=0.5)))
parts.append(turned(cut.frame((EXIT_U[0], SHIFT_V + 0.2, SILL), (EXIT_U[1], WALL_OUT, GROUND + DOOR_TOP), 1, 'vgs_whitewall_128', uv=0.5)))
sample = building.parts[0]
patio = next(sample.uv[sample.t[i]].mean(0) for i in range(len(sample.t)) if sample.texture(i) == 'patio1')


def strip(v0, v1, z0, z1):
    c = [(STREET_OUT, v0, z0), (STREET_OUT, v1, z0), (STREET_OUT, v1, z1), (STREET_OUT, v0, z1)]
    return turned(face(c, (1, 0, 0), 'patio1', [patio] * 4, 110, 45))


parts += [strip(-6.955, STREET_V[0], SILL, GROUND + STREET_TOP), strip(STREET_V[1], -5.385, SILL, GROUND + STREET_TOP),
          strip(-6.955, -5.385, GROUND + STREET_TOP, 2.481)]
solid = building.collision
keywords = dict(rows=AXES, origin=np.zeros(3))
TOP = GROUND + HEIGHT + 0.03
for low, high in (((-9.1, -7.65, 0.02), (2.55, -4.5, TOP)), ((-9.1, -4.55, 0.02), (8.95, -1.55, TOP)), ((-9.1, -1.6, 0.02), (3.25, 4.35, TOP)),
                  ((2.5, STREET_V[0] - 0.08, 0.02), (3.1, STREET_V[1] + 0.08, GROUND + STREET_TOP)),
                  ((EXIT_U[0] - 0.08, 4.3, 0.02), (EXIT_U[1] + 0.08, 4.8, GROUND + DOOR_TOP))):
    solid = cut.collision(solid, low, high, **keywords)
for u0, v0, u1, v1, axis in ((STREET_ROOM, STREET_V[0], STREET_OUT, STREET_V[1], 0), (EXIT_U[0], SHIFT_V + 0.2, EXIT_U[1], WALL_OUT, 1)):
    side = cut.frame((u0 - 0.1 * axis, v0 - 0.1 * (1 - axis), SILL), (u1 + 0.1 * axis, v1 + 0.1 * (1 - axis), GROUND + DOOR_TOP + 0.08), axis, 'x')
    solid.add_faces(side.v @ AXES, side.t, int(solid.mat[0]))
    low = (u0, v0, SILL)
    floor = np.array([(u0, v0, SILL), (u1, v0, SILL), (u1, v1, SILL), (u0, v1, SILL)])
    solid.add_faces(floor @ AXES, [(0, 1, 2), (0, 2, 3)], int(solid.mat[0]))

# Each window: a metal frame from the painted frame outside to the wall of the room, and a pane of glass with collision.
FRAME = plain('cb_frame', (176, 180, 182), 6)
sets.glass(p)
WINDOWS = [([(a, FRONT_OUT), (b, FRONT_OUT)], [(a, -7.60), (b, -7.60)]) for a, b in FRONT_WINDOWS]
WINDOWS += [([(LEFT_OUT, a), (LEFT_OUT, b)], [(-9.04, a), (-9.04, b)]) for a, b in LEFT_WINDOWS]
WINDOWS += [(ROUND_OUT, ROUND_IN)]
panes, reveals = [], []


def strip_of(points, facing, texture, uvs, day, night):
    part = face(points, facing, texture, uvs, day, night)
    return turned(part)


for outer, inner in WINDOWS:
    centre = np.mean(inner + outer, axis=0)
    for i in range(len(outer) - 1):
        o0, o1, i0, i1 = (np.array(q) for q in (outer[i], outer[i + 1], inner[i], inner[i + 1]))
        width = float(np.linalg.norm(o1 - o0))
        for z, up in ((SILL_Z, 1), (HEAD_Z, -1)):
            reveals.append(strip_of([(*o0, z), (*o1, z), (*i1, z), (*i0, z)], (0, 0, up), FRAME, [(0, 0), (width, 0), (width, 0.25), (0, 0.25)], 165, 70))
        g0, g1 = o0 + (i0 - o0) * 0.35, o1 + (i1 - o1) * 0.35
        across = g1 - g0
        inward = np.array((-across[1], across[0], 0))
        panes.append(strip_of([(*g0, SILL_Z), (*g1, SILL_Z), (*g1, HEAD_Z), (*g0, HEAD_Z)], inward, 'a51_glass', [(0, 1), (1, 1), (1, 0), (0, 0)], 200, 105))
    for o, i, other in ((outer[0], inner[0], outer[1]), (outer[-1], inner[-1], outer[-2])):
        facing = np.array((*(np.array(other) - np.array(o)), 0.0))
        reveals.append(strip_of([(*o, SILL_Z), (*i, SILL_Z), (*i, HEAD_Z), (*o, HEAD_Z)], facing, FRAME, [(0, 0), (0.25, 0), (0.25, 1.5), (0, 1.5)], 150, 60))
for q in panes:
    solid.add_faces(q.v, q.t, int(solid.mat[0]))
    solid.add_faces(q.v, q.t[:, ::-1], int(solid.mat[0]))
p.change_building(parts, solid)


def placed(parts, name):
    """A model of ours from parts that already are in the coordinates of the building."""
    for q in parts:
        q.flags = shell.parts[0].flags
    mesh = material_merge(parts)
    mesh.render = shell.parts[0].render
    thing = p.make([mesh], (0, 0, 0), col.Collision('new', 0), rows=np.eye(3), name=name)
    thing.position = p.building.position
    return thing


placed(reveals, 'ar_cbframes')
glass = placed(panes, 'ar_cbglass')
glass.flags = 0x200004  # seen from both sides, and drawn last

# 9. The teleport goes, and Open San Andreas runs the shop in the new room.
p.remove_door('FDCHICK', -2155.03, -2460.28)
p.date_door('FDCHICK')      # the date script takes its girlfriend there, so the teleport comes back during a date
p.swap_door('gen_doorshop3')      # a shop with real windows has a glass door
low, high = p.box()
box_text = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))
p.ini = '''[Zone.CluckinBellAngelPine]
Interior=FDCHICK
Area=9
Shop=FDCHICK
Box=%s
%s
Virtual=PSHOP,JFUD,SKBRAIN,FFPNC
Aware=INTMAN,PCUSTOM,PCHAIR
Preview1=167, 368.789,-4.357,1000.839, 180
Preview2=167, 371.5365,-4.4935,1000.859, 180

[Indoor.CluckinBellAngelPine]
Box=%s
Name=FDCHICK
Audio=Fdchick
Sky=4
Windows=1
''' % (box_text, p.zone_numbers, box_text)

# The people of the original room: the scripts that put a cook and guests there only know its old place, so OSA does it here.
# They are there before CJ can see the room. Points and headings are those of the room of the game.
def at(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(p.world(uv(x, y, z))[0])


# Model, x, y, height of the feet, heading, animation. The loops of FOOD have the body 0.35 m lower than the ped.
PEOPLE = [(167, 370.17, -3.38, 0.0, 180, 'INT_SHOP, shop_loop'),             # the cook
          (7, 368.75, -10.4, 0.35, 270, 'FOOD, FF_Sit_Eat1'),                # eating, in the booth at the front
          (56, 374.6, -6.3, 0.0, 180, 'INT_OFFICE, OFF_Sit_Drink'),          # drinking, in the booth beside the counter
          (44, 378.9, -6.9, 0.35, 270, 'FOOD, FF_Sit_Look'),                 # looking around, in the far booth
          (13, 372.3, -6.25, 0.0, 0, 'INT_SHOP, shop_lookA')]                # reading the menu at the counter
people = ['[Crowd.CluckinBellAngelPine]', 'Center=' + at(370.0, -6.0, 1.0)]
for i, (model, x, y, z, heading, move) in enumerate(PEOPLE):
    people += ['Ped%d=%d, %s, %.0f' % (i + 1, model, at(x, y, z), (heading + TURN) % 360), 'Ped%dAnim=%s' % (i + 1, move)]
p.ini += '\n' + '\n'.join(people) + '\n'

# 10. What must work.
p.street = p.world((5.5, -6.2, 0.6))[0]
p.opening((STREET_ROOM, STREET_V[0], SILL), (STREET_OUT, STREET_V[1], GROUND + STREET_TOP), axis=0)
p.opening((EXIT_U[0], SHIFT_V + 0.2, SILL), (EXIT_U[1], WALL_OUT, GROUND + DOOR_TOP))
for a, b in FRONT_WINDOWS:
    p.opening((a, FRONT_OUT, SILL_Z), (b, -7.60, HEAD_Z))
for a, b in LEFT_WINDOWS:
    p.opening((LEFT_OUT, a, SILL_Z), (-9.04, b, HEAD_Z), axis=0)
for a, b in zip(ROUND_OUT, ROUND_OUT[1:]):
    rows, origin, length = along_segment(a, b)
    outwards = rows * np.array((1, -1, 1))[:, None]
    p.openings.append({'low': (-0.12, 9.7, SILL_Z), 'high': (length + 0.12, 10.03, HEAD_Z), 'axis': 1, 'rows': outwards @ AXES,
                       'origin': p.building.position + (origin - 10 * outwards[1]) @ AXES})
at = lambda x, y, z=0.6: p.world(uv(x, y, z))[0]
p.goals = {'inside the front door': at(374.1, -10.3), 'in front of the till': at(368.4, -6.5), 'behind the counter': at(368.4, -4.1),
           'the far booths': at(378.0, -7.9), 'the front left booths': at(364.6, -7.3), 'restroom': at(365.0, -1.4),
           'storeroom': at(369.7, -0.9), 'alley behind the back door': p.world((-2.5, 5.8, 0.6))[0]}
EYES = [at(x, y, 1.6) for x, y in ((368.4, -7.6), (374.0, -10.3), (364.6, -7.8), (378.5, -7.6), (369.5, -3.6), (369.7, -0.7), (365.0, -1.0), (374.2, -3.0))]
DOORS = (p.swapped[0].name, 'gen_doorext12') + tuple(d.name for d in INSIDE_DOORS)

if __name__ == '__main__':
    folder = p.save()
    if '--no-check' not in sys.argv:
        p.explain('ar_cluckinbella0 has', 'it is the duct of the extractor hood, a model of the game; the plain faces are its own')
        p.explain('near (-2164.92, -2454.53, 30.9), 12 pixels', 'these are 12 pixels of the glass of the round window, seen edge-on; '
                  'the check knows it only as three flat openings')
        p.explain('near (-2156.89, -2457.18, 30.34)', 'False alarm: one eye of this check, 1.6 m beside the front door, stands behind '
                  'the face of the side wall of the porch, so it looks through that wall from its back. From the porch the wall is there.')
        problems = p.check(EYES, DOORS)
        print('\n'.join(problems) or 'every check passed')
    print(folder, 'zone:', p.zone_numbers.replace('\n', ' '))
    things = p.things()

    def shot(eye, target, size=(800, 500), fov=75, **keywords):
        return scene.picture(things, p.world(eye)[0], p.world(target)[0], size, fov, **keywords)

    def view(eye, target, **keywords):
        return shot(uv(*eye), uv(*target), **keywords)

    top = p.building.position[2]
    views = [
        shot((13, -17, 3.2), (0, -5, 1.4)), shot((-17, -12, 3.0), (-5, -2, 1.4)),
        shot((5, 15, 3.0), (-2, 4, 1.2)), shot((6.5, -6.2, 1.7), (2.6, -6.2, 1.2)),
        view((374.0, -10.2, 1.7), (366, -7.0, 1.1)), view((364.6, -7.2, 1.7), (374, -9.6, 1.1)),
        view((368.6, -9.0, 1.7), (369.0, -3, 1.3)), view((373.4, -6.3, 1.7), (381, -8.0, 1.1)),
        view((372.3, -3.9, 1.7), (366.5, -4.4, 1.0)), view((364.9, -4.9, 1.7), (364.9, -1, 1.2)),
        view((374.6, -5.0, 1.8), (369.0, 0.0, 1.0)), view((365.6, -2.4, 1.8), (363.6, 0.1, 0.6)),
        shot((0, -1.7, 24), (0, -1.6, 0), (800, 500), 55, cut=top + 2.7),
        shot((0, -1.7, 24), (0, -1.6, 0), (800, 500), 55, cut=top + 1.3, collision=True),
        shot((14, -14, 14), (0, -1, 1), (800, 500), 60), view((373.2, -9.9, 1.6), (376, -10.3, 1.2)),
        shot((-4.5, -13.5, 1.8), (-5.0, -7.8, 1.5)), shot((-15.5, -3.5, 1.8), (-9.2, -3.2, 1.5)),
        shot((-13.0, -12.0, 1.8), (-8.4, -7.0, 1.4)), view((366.0, -8.6, 1.7), (365.6, -12, 1.4)),
        view((367.0, -8.0, 1.7), (362, -7.0, 1.4)), view((366.0, -7.5, 1.7), (362.5, -11.8, 1.3))]
    sheet = Image.new('RGB', (1600, 500 * (len(views) // 2)))
    for i, v in enumerate(views):
        sheet.paste(v, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(folder, 'views.png'))

    progress = Image.new('RGB', (1600, 900))
    progress.paste(shot((0, -1.7, 23), (0, -1.6, 0), (800, 450), 50, cut=top + 2.7), (0, 0))
    progress.paste(view((374.0, -10.2, 1.7), (366, -6.6, 1.1), size=(800, 450)), (800, 0))
    progress.paste(view((368.6, -9.3, 1.7), (369.3, -3, 1.3), size=(800, 450)), (0, 450))
    progress.paste(shot((-12.5, -12.5, 2.2), (-6, -5.5, 1.4), (800, 450)), (800, 450))
    progress.save(os.path.join(folder, 'progress_new.png'))
    os.replace(os.path.join(folder, 'progress_new.png'), os.path.join(folder, 'progress.png'))
