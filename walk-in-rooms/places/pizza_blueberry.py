"""The Well Stacked Pizza of Blueberry, with the room FDPIZA of the game, a restroom, a storeroom and a back door.

The building is not turned, so the frame of the building is used as it is: u = x to the right seen from the street, v = y from the
front to the back. The room of the game is fitted into one unit of the strip of shops: the dining room loses one row of booths, the
kitchen loses some of its wide aisle, and the dining room and the kitchen become 3 m wider."""
import copy as copy_module
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image

import assets
import col
import cut
import dff
import scene
import sets
import txd
from place import Place, lower_ceiling

p = Place('PizzaBlueberry', 'sw_block06', (203, -202), 12640)

FL = 1000.49                    # the floor of the room of the game
GROUND = 0.07                   # and where it comes in the building
HEIGHT = 3.2                    # the new ceiling above the floor. The painted windows of the building end at 2.65
OLD_HEIGHT = 3.89
SHIFT_U, SHIFT_V = 375.29, 121.14
ANCHOR = (371.953, -117.969, FL)  # the first piece of the counter, as in [Zone.PizzaIdlewood] of Open San Andreas

# The changes of the room, in its own coordinates.
BAND = (-130.0, -126.9)         # one row of booths, which goes
SQUEEZE = (-117.5, -113.5)      # the kitchen aisle, which gets shorter by
SQUEEZED = 1.2
SPLIT, WIDER = 377.6, 3.15      # the room becomes wider here
LOBBY_X, BACK_Y = 371.40, -118.52   # the small rooms behind the left of the dining room are built anew
lower = lower_ceiling(FL, 1.2, OLD_HEIGHT, HEIGHT)


def moved_y(y):
    y = np.asarray(y, float)
    y = np.where(y <= BAND[0], y + (BAND[1] - BAND[0]), y)
    return y - SQUEEZED * np.clip((y - SQUEEZE[0]) / (SQUEEZE[1] - SQUEEZE[0]), 0, 1)


def uv(x, y, z=0.0):
    """Where a point of the unchanged part of the room comes in the building. z is above the floor."""
    return (x - SHIFT_U, y + SHIFT_V, GROUND + z)


F = GROUND                      # the floor in the building
V_FRONT = float(moved_y(-133.86)) + SHIFT_V        # the walls of the new room, in the building
V_BACK = float(moved_y(-112.2)) + SHIFT_V
U_LEFT, U_RIGHT = 366.69 - SHIFT_U, 380.66 + WIDER - SHIFT_U
V_DINING = BACK_Y + SHIFT_V     # the back wall of the left part of the dining room

# 1. The room of the game.
room = p.interior(373.67, -123.2, 1001, 25, 5)
shell = next(t for t in room if t.name == 'int_pizzaplace')
room = [t for t in room if t is not shell]


# 2. The shell: walls, floor, ceiling and what is fixed on the tables.
def clip(q, low, high):
    """The part without what is in the box, or None when nothing is left."""
    try:
        new = cut.part(q, low, high)
    except (ValueError, IndexError):
        return None
    return new if len(new.t) else None


def keep(q, axis, low, high):
    """Only the slab of a part between two values on one axis."""
    for a, b in ((-1e6, low), (high, 1e6)):
        if q is None:
            break
        lo, hi = np.full(3, -1e6), np.full(3, 1e6)
        lo[axis], hi[axis] = a, b
        q = clip(q, lo, hi)
    return q


def reshape(q):
    """The pieces of one part of the shell, in the coordinates of the room, as they are in the new room."""
    boxes = [((-1e6, -1e6, -1e6), (366.75, -118.6, 1e6)), ((380.6, -1e6, -1e6), (1e6, -118.6, 1e6)),  # the side walls with their windows
             ((-1e6, -1e6, -1e6), (1e6, -133.85, 1e6)),                                                # the front wall and the porch
             ((-1e6, BACK_Y + 0.002, -1e6), (LOBBY_X, 1e6, 1e6))]                                      # the lobby behind the dining room
    for i, (low, high) in enumerate(boxes):
        # The floor and the ceiling reach to the walls.
        if i < 2 and q is not None:          # the front box takes the floor of the porch too
            for z0, z1 in ((FL + 0.02, FL + OLD_HEIGHT - 0.02),):
                q = clip(q, (low[0], low[1], z0), (high[0], high[1], z1))
        elif q is not None:
            q = clip(q, low, high)
    if q is None:
        return []
    halves = [(keep(q, 0, -1e6, SPLIT), 0.0), (keep(q, 0, SPLIT - WIDER, SPLIT), WIDER), (keep(q, 0, SPLIT, 1e6), WIDER)]
    out = []
    for half, dx in halves:
        if half is None:
            continue
        for low, high, dy in ((-1e6, BAND[0], BAND[1] - BAND[0]), (BAND[1], SQUEEZE[0], 0.0), (SQUEEZE[0], SQUEEZE[1], 0.0), (SQUEEZE[1], 1e6, 0.0)):
            piece = keep(half, 1, low, high)
            if piece is None:
                continue
            piece.v = piece.v + (dx, dy, 0)
            piece.v[:, 1] -= SQUEEZED * np.clip((piece.v[:, 1] - SQUEEZE[0]) / (SQUEEZE[1] - SQUEEZE[0]), 0, 1) if dy == 0 else 0
            out.append(piece)
    return out


def lowered(v):
    v = lower(v)
    v[:, 2] = np.minimum(v[:, 2], FL + HEIGHT)
    return v


TABLE_THINGS = ('ketchup', 'mustard', 'napkin_disp')
floor = [(q, np.unique(q.t[[i for i in range(len(q.t)) if q.texture(i) == 'dinerfloor01_128']])) for q in shell.parts]
FLOOR_DAY, FLOOR_NIGHT = [np.median(np.vstack([getattr(q, name)[used] for q, used in floor if len(used)]), axis=0).astype(np.uint8)
                          for name in ('day', 'night')]
pieces = []
for q in shell.parts:
    q.v = q.v + shell.position
    q.extension = b''
    pieces += reshape(q)
    # The second row of tables in the middle needs its bottles and napkins too.
    if any(m['texture'] in TABLE_THINGS for m in q.materials):
        # Only what stands on the tables: the floor under them must not be there twice.
        only = keep(keep(q, 0, 372.5, 375.5), 1, -123.8, -121.4)
        if only is not None:
            only = clip(only, (-1e6, -1e6, -1e6), (1e6, 1e6, FL + 0.5))
        if only is not None:
            only.v = only.v + (3.2, 0, 0)
            pieces.append(only)
for q in pieces:
    q.v = lowered(q.v)

# The collision of the shell goes through the same changes.
source = shell.collision
faces = dff.Part(source.v[source.t].reshape(-1, 3) + shell.position, np.arange(3 * len(source.t)).reshape(-1, 3), source.mat,
                 [dff.material('x')] * (int(source.mat.max()) + 1), np.zeros((3 * len(source.t), 2)), None, None, None)
solid_shell = col.Collision(shell.name, shell.number)
for q in reshape(faces):
    solid_shell.add(lowered(q.v) - shell.position, q.t, q.mat)
for q in pieces:
    q.v = q.v - shell.position
# The floor was darker where the porch of the room was. It has one light now.
for q in pieces:
    ours_ = np.unique(q.t[[i for i in range(len(q.t)) if q.texture(i) == 'dinerfloor01_128']])
    if len(ours_):
        q.day[ours_], q.night[ours_] = FLOOR_DAY, FLOOR_NIGHT
shell.parts, shell.collision = pieces, solid_shell


# 3. The loose things of the game.
def world_box(t):
    v = np.vstack([t.world(q.v) for q in t.parts])
    return v.min(0), v.max(0)


def middle_table(t):
    x, y = t.position[:2]
    return t.name in ('cj_pizza_table', 'cj_pizza_chair', 'pizza_menu', 'pizza_s_p') and 372.5 < x < 375.5 and y < -121


new_room = []
for t in room:
    x, y, z = t.position
    if t.name in ('gen_doorext05', 'gen_doorext10') or y < -133.4 or (BAND[0] < y <= BAND[1]):
        continue
    if middle_table(t) and y < -128:
        continue
    if x < LOBBY_X and y > BACK_Y + 0.1:      # what was in the lobby
        continue
    if t.name == 'proc_rubbish_3' and not (367.9 < x < 376.0 and -126.0 < y):   # litter: less of it, and none through a wall
        continue
    new_room.append(t)


def shifted(t, dx=0.0):
    """Move a loose thing as the walls around it move."""
    x, y, z = t.position
    if x > SPLIT and (y < -117.6 or x > 379.3) and t.name != 'cj_ff_conter_3':
        x += WIDER
    z_new = float(lowered(np.array([(x, y, z)], float))[0][2])
    if z > FL + 1.2 and t.parts:
        above = world_box(t)[1][2] - z
        z_new = min(z_new, FL + HEIGHT - 0.02 - above)
    t.position = np.array((x + dx, float(moved_y(y)), z_new))


def copy(t):
    new = scene.Thing(t.name, t.archive, t.position.copy(), t.rows, t.parts, t.collision, t.number, t.quaternion)
    return new


counter = next(t for t in new_room if t.name == 'cj_ff_conter_3')
boards = next(t for t in new_room if t.name == 'cj_ff_list04')
second = [copy(t) for t in new_room if middle_table(t) and -123.8 < t.position[1] < -121.4]
for t in new_room:
    shifted(t)
for t in second:
    shifted(t, 3.2)
new_room += second
for x in (381.96,):                              # the counter leaves a way into the kitchen beside the right wall
    t = copy(counter)
    t.position = np.array((x, counter.position[1], counter.position[2]))
    new_room.append(t)
board = copy(boards)                             # a third board of the menu fills the wider counter
board.position = np.array((377.55, boards.position[1], boards.position[2]))
new_room.append(board)

# Our walls have the light of the pink walls of the shell, one for all corners: a light for each corner made patches.
pink = [(q, np.unique(q.t[[i for i in range(len(q.t)) if q.texture(i) == 'cj_pizza_wall']])) for q in shell.parts]
pink = [(q, used[q.day[used, :3].mean(1) > 130]) for q, used in pink if len(used)]      # without the dark doorway
WALL_DAY, WALL_NIGHT = [np.median(np.vstack([getattr(q, name)[used] for q, used in pink]), axis=0).astype(np.uint8)
                        for name in ('day', 'night')]
FLAGS, RENDER = shell.parts[0].flags, shell.parts[0].render

moved = p.put(new_room + [shell], 0, ANCHOR, uv(*ANCHOR[:2]))
our_shell = next(t for t in moved if t.name == shell.name)
p.model(our_shell)


# 4. Our walls. Coordinates of the building.
def face(corners, facing, texture, uvs, day=None, night=None):
    c = np.array(corners, float)
    uvs = np.array(uvs, float)
    if np.cross(c[1] - c[0], c[2] - c[0]) @ facing < 0:
        c, uvs = c[::-1], uvs[::-1]
    t = [(0, i, i + 1) for i in range(1, len(c) - 1)]
    if day is None:
        day, night = np.tile(WALL_DAY, (len(c), 1)), np.tile(WALL_NIGHT, (len(c), 1))
    else:
        day = np.tile(np.array((day, day, day, 255), np.uint8), (len(c), 1))
        night = np.tile(np.array((night, night, night, 255), np.uint8), (len(c), 1))
    normal = np.tile(np.asarray(facing, float) / np.linalg.norm(facing), (len(c), 1))
    part = dff.Part(c, t, np.zeros(len(t), int), [dff.material(texture)], uvs, normal, day, night, flags=FLAGS)
    part.render = RENDER
    return part


TEXTURES = {n: p.texture(n, like=(shell.archive, n)) for n in ('cj_greenwood2', 'cj_pizza_wall', 'ceilingtile1_128', 'bow_sub_walltiles')}
# The floor of the game is a little see-through, for a reflection that our room does not have: the ground would shine through it.
FLOOR_PICTURE = Image.fromarray(np.asarray(txd.image(shell.archive, 'dinerfloor01_128'), np.uint8)[..., :3])
TEXTURES['dinerfloor01_128'] = p.texture('pz_floor', FLOOR_PICTURE, plain=True)
WAINSCOT = 0.99


def wall(a, b, facing, holes=(), height=HEIGHT, tiles=False):
    """A wall from a to b (u, v) as the room of the game has them: green boards below and pink paper above, or white tiles.
    holes: (from, to, low, high) along the wall."""
    length = math.dist(a, b)
    at = lambda s: (a[0] + (b[0] - a[0]) * s / length, a[1] + (b[1] - a[1]) * s / length)
    edges = sorted({0.0, length} | {s for h in holes for s in h[:2] if 0 < s < length})
    out = []
    for s0, s1 in zip(edges, edges[1:]):
        closed = [(h[2], h[3]) for h in holes if h[0] <= s0 + 1e-6 and h[1] >= s1 - 1e-6]
        spans, z = [], 0.0
        for low, high in sorted(closed):
            if low > z + 0.005:
                spans.append((z, low))
            z = max(z, high)
        if height > z + 0.005:
            spans.append((z, height))
        for z0, z1 in spans:
            levels = [z0] + ([WAINSCOT] if z0 < WAINSCOT < z1 and not tiles else []) + [z1]
            for low, high in zip(levels, levels[1:]):
                c = [(*at(s0), F + low), (*at(s1), F + low), (*at(s1), F + high), (*at(s0), F + high)]
                if tiles:
                    name, t = 'bow_sub_walltiles', [(s0, -low), (s1, -low), (s1, -high), (s0, -high)]
                elif high <= WAINSCOT + 1e-6:
                    name, k = 'cj_greenwood2', lambda h: -h / WAINSCOT
                    t = [(s0 * 0.62, k(low)), (s1 * 0.62, k(low)), (s1 * 0.62, k(high)), (s0 * 0.62, k(high))]
                else:
                    name, k = 'cj_pizza_wall', lambda h: -(h - WAINSCOT) / (HEIGHT - WAINSCOT)
                    t = [(s0 * 0.31, k(low)), (s1 * 0.31, k(low)), (s1 * 0.31, k(high)), (s0 * 0.31, k(high))]
                out.append(face(c, facing, TEXTURES[name], t))
    return out


def flat(u0, v0, u1, v1, z, up, texture, scale=0.5):
    c = [(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)]
    return face(c, (0, 0, up), texture, [(q[0] * scale, q[1] * scale) for q in c])


# The front: the windows and the two doors stand where the building has them.
SILL_Z, HEAD_Z = 0.756, 2.654
E = 0.004                # a little more than the painted glass, so that no face of the brick is left in our frames
WINDOWS = [(-8.43 - E, -5.86 + E), (-2.86 - E, -0.30 + E), (0.30 - E, 2.87), (5.87, 8.44 + E)]     # u
DOOR1 = (-5.83, -2.89, 2.48)                     # the double door of the building: u, u, top
DOOR2 = (3.93, 5.80, 2.13)                       # where the building has its second glass door
PANEL = (2.87, 3.87, 0.09, 2.13)                 # the fixed pane beside it
TRANSOM = (2.87, 5.87, 2.18, HEAD_Z)             # and the window above both
TRANSOM1 = (-5.86, -2.86, 2.55, HEAD_Z)          # the strip of glass above the double door
front_holes = [(a, b, SILL_Z - F, HEAD_Z - F) for a, b in WINDOWS]
front_holes += [(DOOR1[0], DOOR1[1], 0, DOOR1[2] - F), (DOOR2[0], DOOR2[1], 0, DOOR2[2] - F),
                (PANEL[0], PANEL[1], PANEL[2] - F, PANEL[3] - F), (TRANSOM[0], TRANSOM[1], TRANSOM[2] - F, TRANSOM[3] - F),
                (TRANSOM1[0], TRANSOM1[1], TRANSOM1[2] - F, TRANSOM1[3] - F)]
walls = []
walls += wall((U_LEFT, V_FRONT), (U_RIGHT, V_FRONT), (0, 1, 0), [(a - U_LEFT, b - U_LEFT, lo, hi) for a, b, lo, hi in front_holes])
walls += wall((U_LEFT, V_FRONT), (U_LEFT, V_DINING), (1, 0, 0))
walls += wall((U_RIGHT, V_FRONT), (U_RIGHT, V_DINING), (-1, 0, 0))

# Behind the left part of the dining room: a restroom with its door there, and a storeroom with its door to the kitchen.
PART, SIDE = -5.35, -3.87                        # the middle of the two thin walls
RESTROOM_DOOR = (-6.76, -5.87)                   # u
STORE_DOOR = (4.30, 5.19)                        # v
TOP = 2.07
# The wide doorway of the game, which we close around our door. Its exact edges, from the mesh of the room: u, u, v and height.
LOBBY, LOBBY_V, LOBBY_TOP = (-7.0244, -5.5244), V_DINING + 0.002, 2.1682
walls += wall((LOBBY[0], LOBBY_V), (LOBBY[1], LOBBY_V), (0, -1, 0), [(RESTROOM_DOOR[0] - LOBBY[0], RESTROOM_DOOR[1] - LOBBY[0], 0, TOP)],
              height=LOBBY_TOP)
# The same wall again 2 cm behind, wider and higher, so that the edges of the closed doorway never show as lines.
BEHIND = (LOBBY[0] - 0.06, LOBBY[1] + 0.06)
walls += wall((BEHIND[0], LOBBY_V + 0.02), (BEHIND[1], LOBBY_V + 0.02), (0, -1, 0),
              [(RESTROOM_DOOR[0] - BEHIND[0], RESTROOM_DOOR[1] - BEHIND[0], 0, TOP)], height=LOBBY_TOP + 0.06)
RV = V_DINING + 0.12
R_BACK = 5.55                      # the restroom is shorter than the storeroom
walls += wall((U_LEFT, RV), (PART - 0.05, RV), (0, 1, 0), [(RESTROOM_DOOR[0] - U_LEFT, RESTROOM_DOOR[1] - U_LEFT, 0, TOP)], tiles=True)
walls += wall((U_LEFT, RV), (U_LEFT, R_BACK), (1, 0, 0), tiles=True)
walls += wall((U_LEFT, R_BACK), (PART - 0.05, R_BACK), (0, -1, 0), tiles=True)
walls += wall((PART - 0.05, RV), (PART - 0.05, R_BACK), (-1, 0, 0), tiles=True)
walls += wall((PART + 0.05, RV), (PART + 0.05, V_BACK), (1, 0, 0), tiles=True)
walls += wall((PART + 0.05, RV), (SIDE - 0.05, RV), (0, 1, 0), tiles=True)
walls += wall((PART + 0.05, V_BACK), (SIDE - 0.05, V_BACK), (0, -1, 0), tiles=True)
store_holes = [(STORE_DOOR[0] - V_DINING, STORE_DOOR[1] - V_DINING, 0, TOP)]
for du, way in ((-0.05, -1), (0.05, 1)):
    walls += wall((SIDE + du, V_DINING), (SIDE + du, V_BACK), (way, 0, 0), store_holes, tiles=True)
walls += wall((SIDE - 0.05, V_DINING), (SIDE + 0.05, V_DINING), (0, -1, 0))
# The sides and tops of the two doorways.
for u, way in zip(RESTROOM_DOOR, (1, -1)):
    walls += wall((u, V_DINING), (u, RV), (way, 0, 0), height=TOP)
for v, way in zip(STORE_DOOR, (1, -1)):
    walls += wall((SIDE - 0.05, v), (SIDE + 0.05, v), (0, way, 0), height=TOP, tiles=True)
walls.append(flat(RESTROOM_DOOR[0], V_DINING, RESTROOM_DOOR[1], RV, F + TOP, -1, TEXTURES['bow_sub_walltiles'], 1.0))
# A frame of dark boards around the restroom door, on both sides of the wall.
CASING, PROUD = 0.075, 0.015
for v_wall, way in ((LOBBY_V, -1), (RV, 1)):
    v_face = v_wall + way * PROUD
    u0, u1 = RESTROOM_DOOR
    for a, b, low, high in ((u0 - CASING, u0, 0, TOP + CASING), (u1, u1 + CASING, 0, TOP + CASING), (u0, u1, TOP, TOP + CASING)):
        board = lambda corners, facing: face(corners, facing, TEXTURES['cj_greenwood2'], [(0.02, 0), (0.09, 0), (0.09, 0.9), (0.02, 0.9)])
        walls.append(board([(a, v_face, F + low), (b, v_face, F + low), (b, v_face, F + high), (a, v_face, F + high)], (0, way, 0)))
        for u, side in ((a, -1), (b, 1)):
            walls.append(board([(u, v_wall, F + low), (u, v_face, F + low), (u, v_face, F + high), (u, v_wall, F + high)], (side, 0, 0)))
        for z, up in ((low, -1), (high, 1)):
            if z:
                walls.append(board([(a, v_wall, F + z), (b, v_wall, F + z), (b, v_face, F + z), (a, v_face, F + z)], (0, 0, up)))
walls.append(flat(SIDE - 0.05, STORE_DOOR[0], SIDE + 0.05, STORE_DOOR[1], F + TOP, -1, TEXTURES['bow_sub_walltiles'], 1.0))
walls.append(flat(U_LEFT, V_DINING, SIDE + 0.05, V_BACK, F, 1, TEXTURES['dinerfloor01_128'], 1.0))
walls.append(flat(U_LEFT, V_DINING, SIDE + 0.05, V_BACK, F + HEIGHT, -1, TEXTURES['ceilingtile1_128']))
# The floor and the ceiling in the thickness of the front wall, and where the two halves of the shell meet.
walls.append(flat(U_LEFT, V_FRONT - 0.02, U_RIGHT, V_FRONT + 0.05, F + HEIGHT, -1, TEXTURES['ceilingtile1_128']))
walls.append(flat(U_LEFT, V_FRONT - 0.02, U_RIGHT, V_FRONT + 0.05, F - 0.002, 1, TEXTURES['dinerfloor01_128']))
# The back wall of the kitchen, with the door to the alley.
EXIT = (4.95, 5.84)


def material_merge(parts):
    return dff.merge(parts) if len(parts) > 1 else parts[0]


def ours(parts, solid=True, name=None):
    """A model of ours from parts in the coordinates of the building."""
    mesh = material_merge(parts)
    mesh.flags, mesh.render = FLAGS, RENDER
    origin = (mesh.v.min(0) + mesh.v.max(0)) / 2
    mesh.v = mesh.v - origin
    collision = col.Collision('new', 0)
    if solid:
        collision.add_faces(mesh.v, mesh.t, 0)
    return p.make([mesh], origin, collision, name=name)


ours(walls)

# The back wall of the kitchen is in the shell: it gets the hole for the alley door.
kitchen_shell = our_shell
frame_args = p.in_building(kitchen_shell)
kitchen_shell.parts = [q for q in (cut.part(q, (EXIT[0], V_BACK - 0.15, F + 0.02), (EXIT[1], V_BACK + 0.15, F + TOP), **frame_args)
                                   for q in kitchen_shell.parts) if len(q.t)]
kitchen_shell.collision = cut.collision(kitchen_shell.collision, (EXIT[0], V_BACK - 0.15, F + 0.02), (EXIT[1], V_BACK + 0.15, F + TOP), **frame_args)


# 5. Our own things and things of the game.
def plain(name, colour, grain=8):
    a = np.random.default_rng(len(name)).normal(0, grain, (64, 64, 1)) + np.array(colour, float)
    return p.texture(name, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), plain=True)


def put_game(number, u, v, z, turn=0.0):
    t = p.add(number, (u, v, F + z))
    a = math.radians(turn)
    t.rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    return t


# The logo of the chain, framed, where the game has its painted windows: two on each side wall, between the booths.
logo_image = txd.image(shell.archive, 'wellstackedpizza_256')
assert logo_image is not None
logo = dict(image=logo_image if isinstance(logo_image, Image.Image) else Image.fromarray(np.asarray(logo_image)).convert('RGB'),
            name='pz_logo', width=1.4, height=1.32, z=1.98, frame=(225, 214, 190))
for v in (-7.2, -5.72, -2.9, -1.42):
    sets.picture(p, (U_LEFT, v, F), 0, **logo)
    sets.picture(p, (U_RIGHT, v, F), 180, **logo)

# The restroom and the storeroom.
# The walls of the room are tiled already. 2 cm into the wall, where the set expects its tiles.
sets.bathroom(p, ((U_LEFT + PART - 0.05) / 2, R_BACK + 0.02, F), 270, width=2.6, mirror='real', tiles=None, seed=3)
sets.shelves(p, (PART + 0.05, 5.6, F), 0, units=3, levels=4, goods=('tins', 'jars', 'sauces'), seed=5)
for u, v, z in ((-4.3, 7.3, 0.0), (-4.35, 7.28, 0.33), (-4.8, 7.35, 0.0)):
    put_game(1230, u, v, z + 0.35, 8 * z * 10)

# The kitchen right of the ovens: the cold drinks, the freezer and the boxes for the pizzas.
put_game(2452, U_RIGHT - 0.5, V_BACK - 0.6, 0, -90)   # drinks cooler with Sprunk
sets.drinks(p, (U_RIGHT - 0.8, V_BACK - 0.9, F), 180, 1.3, (1.047, 1.555), rows=1)  # the cooler of the game comes empty
put_game(2361, 7.0, V_BACK - 0.75, 0, 0)            # chest freezer
for i in range(3):
    put_game(2814, 6.6 + 0.02 * (i % 2), V_BACK - 0.75, 0.93 + 0.055 * i, 7 * (i % 3) - 6)     # pizza boxes
put_game(1778, 3.9, V_BACK - 0.35, 0, 90)           # mop and pail beside the back door
put_game(2690, SIDE + 0.2, 6.2, 0.45, 90)           # fire extinguisher
put_game(2714, -1.55, V_FRONT + 0.12, 2.25, 0)      # the neon sign in a front window
# A second letter face just behind the first, turned, so that it also reads right from the tables. Only the letters: a second
# frame would be in the same place as the first.
back = put_game(2714, -1.519, V_FRONT + 0.156, 2.25, 180)
letters = []
for q in back.parts:
    one = copy_module.copy(q)
    keep_ = np.array([q.materials[m]['texture'] == 'cj_open' for m in q.mat])
    one.t, one.mat = q.t[keep_], q.mat[keep_]
    letters.append(one)
back.parts, back.collision = letters, col.Collision('new', 0)

# 6. Doors.
FRONT_DOOR_V = -9.68
# The front doors open into the room only: outward, their leaves would go into the posts of the building.
p.swap_door('gen_doorshop3')      # the leaf to the left of its hinge
p.swap_door('gen_doorshop3')
p.door('shop_narrow', (DOOR2[0] - 0.03, FRONT_DOOR_V, F), 0)
p.door('shop_narrow', (DOOR2[1] + 0.03, FRONT_DOOR_V, F), 180)
p.door('steel', (EXIT[0] - 0.03, 7.86, F), 0)
p.door('kitchen', (RESTROOM_DOOR[0] - 0.03, V_DINING + 0.06, F), 0)
p.door('steel', (SIDE, STORE_DOOR[0] - 0.03, F), 90)

# 7. The building: the windows and doors are cut out, and the room is hollow.
building = p.building
SILL = F - 0.02
V_OUT, V_PANE = -9.99, -9.72
V_CUT = -9.985          # the front faces of the brick stay
cuts = [((a, V_CUT, SILL_Z), (b, -9.45, HEAD_Z)) for a, b in WINDOWS]
cuts += [((DOOR1[0], V_CUT, SILL), (DOOR1[1], -9.45, DOOR1[2])),
         ((DOOR2[0], V_CUT, SILL), (DOOR2[1], -9.45, DOOR2[2]))]
cuts += [((a, V_CUT, z0), (b, -9.45, z1)) for a, b, z0, z1 in (PANEL, TRANSOM, TRANSOM1)]
cuts += [
         ((EXIT[0], 7.6, SILL), (EXIT[1], 8.2, F + TOP))]
parts = []
for q in building.parts:
    frame = dict(rows=np.eye(3), origin=np.zeros(3))
    for low, high in cuts:
        q = cut.part(q, low, high, **frame)
    # Nothing of the building may stand in the room, like the back of the second glass door.
    q = cut.part(q, (U_LEFT, -9.66, F - 0.03), (U_RIGHT, V_BACK - 0.01, F + HEIGHT), **frame)
    parts.append(q)
solid = building.collision
keywords = dict(rows=np.eye(3), origin=np.zeros(3))
# The front of the building is solid 5 mm before V_CUT, so the doorways are cut through all of it.
through = [((a, V_OUT - 0.1, SILL), (b, -9.45, z)) for a, b, z in (DOOR1, DOOR2)]
for low, high in [((U_LEFT + 0.02, V_FRONT, 0.02), (U_RIGHT - 0.02, V_BACK, F + HEIGHT + 0.03))] + cuts + through:
    solid = cut.collision(solid, low, high, **keywords)

FRAME = plain('pz_frame', (150, 154, 160), 5)
sets.glass(p)
reveals, panes = [], []
# The two doorways of the front and the one to the alley.
for low, high, v0, v1 in (((DOOR1[0], DOOR1[2]), (DOOR1[1], 0), V_OUT, V_FRONT), ((DOOR2[0], DOOR2[2]), (DOOR2[1], 0), V_OUT, V_FRONT),
                          ((EXIT[0], F + TOP), (EXIT[1], 0), V_BACK, 8.01)):
    # Metal at the front, and the plaster of the back of the building at the alley door.
    if v0 == V_OUT:      # our metal is a texture of our own, which the building does not have
        reveals.append(cut.frame((low[0], v0, SILL), (high[0], v1, low[1]), 1, FRAME, uv=0.5))
    else:
        parts.append(cut.frame((low[0], v0, SILL), (high[0], v1, low[1]), 1, 'washapartwall1_256', uv=0.5))
    side = cut.frame((low[0], v0, SILL), (high[0], v1, low[1]), 1, 'x')
    solid.add_faces(side.v, side.t, int(solid.mat[0]))
    floor = np.array([(low[0], v0, SILL), (high[0], v0, SILL), (high[0], v1, SILL), (low[0], v1, SILL)])
    solid.add_faces(floor, [(0, 1, 2), (0, 2, 3)], int(solid.mat[0]))
# Each window: a metal frame from the pane to the wall of the room, and a pane of glass with collision.
for a, b, z0, z1 in [(a, b, SILL_Z, HEAD_Z) for a, b in WINDOWS] + [PANEL, TRANSOM, TRANSOM1]:
    for z, up in ((z0, 1), (z1, -1)):
        reveals.append(face([(a, V_OUT, z), (b, V_OUT, z), (b, V_FRONT, z), (a, V_FRONT, z)], (0, 0, up), FRAME,
                            [(0, 0), (b - a, 0), (b - a, 0.2), (0, 0.2)], 165, 70))
    for u, way in ((a, 1), (b, -1)):
        reveals.append(face([(u, V_OUT, z0), (u, V_FRONT, z0), (u, V_FRONT, z1), (u, V_OUT, z1)], (way, 0, 0), FRAME,
                            [(0, 0), (0.2, 0), (0.2, 1.5), (0, 1.5)], 150, 60))
    panes.append(face([(a, V_PANE, z0), (b, V_PANE, z0), (b, V_PANE, z1), (a, V_PANE, z1)], (0, 1, 0), 'a51_glass',
                      [(0, 1), (1, 1), (1, 0), (0, 0)], 200, 105))
for q in panes:
    solid.add_faces(q.v, q.t, int(solid.mat[0]))
    solid.add_faces(q.v, q.t[:, ::-1], int(solid.mat[0]))
p.change_building(parts, solid)


def placed(parts, name):
    for q in parts:
        q.flags = FLAGS
    mesh = material_merge(parts)
    mesh.render = RENDER
    thing = p.make([mesh], (0, 0, 0), col.Collision('new', 0), rows=np.eye(3), name=name)
    thing.position = p.building.position
    return thing


placed(reveals, 'ar_pzframes')
glass = placed(panes, 'ar_pzglass')
glass.flags = 0x200004

# The loose things and our own parts become a few models, so that the game has few things to draw. The faces stay where they
# are. Faces that people never see, on the floor and turned down, go. What has see-through parts is a model of its own.
def texture_in_ours(thing, name):
    """The name of a texture of a thing in the archive of this place."""
    if name.lower() == 'dinerfloor01_128':
        return 'pz_floor'
    if thing.archive == p.archive:
        return name
    entry = txd.find(thing.archive, name)
    assert entry, (thing.name, name)
    new, i = name.lower(), 1
    while new in txd.own[p.archive] and txd.own[p.archive][new] != txd.ready(new, entry):
        new, i = '%s_%d' % (name.lower()[:28], i), i + 1
    if new not in txd.own[p.archive]:
        p.texture(new, like=(thing.archive, name))
    return new


def join(things, name, flags=None):
    parts, materials, numbers, lights, solid = [], [], {}, [], col.Collision('new', 0)
    for t in things:
        for q in t.parts:
            v = t.world(q.v) - p.building.position
            normal = np.tile((0.0, 0, 1), (len(v), 1)) if q.normal is None else q.normal @ t.rows
            corners = v[q.t]
            n = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
            unseen = (n[:, 2] < -0.99 * np.linalg.norm(n, axis=1)) & (corners[:, :, 2].max(1) < F + 0.03)
            index = np.zeros(len(q.materials), int)          # the number of each material in the joined model
            for i, m in enumerate(q.materials):
                m = dict(m, texture=texture_in_ours(t, m['texture']) if m['texture'] else m['texture'])
                key = m['texture'], m['mask'], tuple(m['colour'])
                if key not in numbers:
                    numbers[key] = len(materials)
                    materials.append(m)
                index[i] = numbers[key]
            day, night = (np.tile(np.array(c, np.uint8), (len(v), 1)) if a is None else a
                          for a, c in ((q.day, (185, 178, 168, 255)), (q.night, (160, 152, 140, 255))))
            parts.append((v, q.t[~unseen], index[q.mat[~unseen]], q.uv, normal, day, night))
            # The lamps and glows of the models move with them.
            for offset, kind in dff.effects(q.extension or b''):
                if kind == 0:
                    size = 20 + int.from_bytes(q.extension[offset + 16:offset + 20], 'little')
                    at = t.world(np.frombuffer(q.extension, '<f4', 3, offset))[0:] - p.building.position
                    lights.append(np.asarray(at, '<f4').reshape(3).tobytes() + q.extension[offset + 12:offset + size])
        c = t.collision
        if c is None:
            continue
        if t.name == 'cj_pizza_chair':
            points = t.world(np.vstack([q.v for q in t.parts])) - p.building.position
            solid.boxes.append((*points.min(0), *points.max(0), 0, 0, 187, 0))
            continue
        for box in c.boxes:
            points = t.world(np.array([[box[i], box[j], box[k]] for i in (0, 3) for j in (1, 4) for k in (2, 5)])) - p.building.position
            if np.abs(t.rows - np.round(t.rows)).max() < 1e-3:
                solid.boxes.append((*points.min(0), *points.max(0), *box[6:]))
            else:
                sides = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
                solid.add_faces(points, [f for a, b, cc, d in sides for f in ((a, b, cc), (a, cc, d))], box[6])
        if len(c.t):
            solid.add(t.world(c.v) - p.building.position, c.t, c.mat, c.light)
    v, t, mat, uvs, normal, day, night = [list(a) for a in zip(*parts)]
    start = np.cumsum([0] + [len(a) for a in v])
    used = sorted(set(np.concatenate(mat).tolist()))
    mesh = dff.Part(np.vstack(v), np.vstack([a + s for a, s in zip(t, start)]), np.searchsorted(used, np.concatenate(mat)),
                    [materials[i] for i in used], np.vstack(uvs), np.vstack(normal), np.vstack(day), np.vstack(night), flags=FLAGS)
    mesh.render = RENDER
    if lights:
        body = len(lights).to_bytes(4, 'little') + b''.join(lights)
        mesh.extension = dff.EFFECTS.to_bytes(4, 'little') + len(body).to_bytes(4, 'little') + dff.VERSION.to_bytes(4, 'little') + body
    thing = p.make([mesh], (0, 0, 0), solid, rows=np.eye(3), name=name)
    thing.position = p.building.position
    if flags is not None:
        thing.flags = flags
    return thing


def has_holes(t):
    return any(m['texture'] and m['texture'] not in ('dinerfloor01_128', 'pz_floor') and txd.see_through(t.archive, m['texture'])
               for q in t.parts for m in q.materials)


loose = [t for t in p.room if t not in p.doors and t is not glass]
holed = [t for t in loose if has_holes(t)]
p.room = [t for t in p.room if t not in loose]
p.new = [t for t in p.new if t not in loose]
joined = join([t for t in loose if t not in holed], 'ar_pzroom')
# The game's pile of cartons stood against a wall and has no far sides. It shows from both sides here.
for q in joined.parts:
    corners = q.v[q.t]
    n = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    # The place has room for 16 triangles more: the largest faces that are not tops.
    cartons = [i for i in range(len(q.t)) if q.texture(i) == 'cardboxes_128' and n[i, 2] < 0.7 * np.linalg.norm(n[i])]
    cartons = sorted(cartons, key=lambda i: -np.linalg.norm(n[i]))[:16]
    q.t, q.mat = np.vstack([q.t, q.t[cartons][:, ::-1]]), np.concatenate([q.mat, q.mat[cartons]])
join(holed, 'ar_pzparts', 4)
p.used = 0
for t in list(p.new):
    t.number = p.numbers + p.used
    if t.collision is not None:
        t.collision.model = t.number
    p.used += 1

# 8. The teleport goes, and Open San Andreas runs the shop in the new room.
# The game does not draw what is behind an occluder, and one of them stands where the room is now.
p.map_lines.append('NoOccluder=208.399, -189.386, -0.68824')
p.remove_door('FDPIZA', 203.33, -202.53)
p.date_door('FDPIZA')
low, high = p.box()
box_text = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))
p.ini = '''[Zone.PizzaBlueberry]
Interior=FDPIZA
Area=5
Shop=FDPIZA
Box=%s
%s
Virtual=PSHOP,JFUD,SKBRAIN,FFPNC
Aware=INTMAN,PCUSTOM,PCHAIR
; JFUD cashier (WMYPIZZ) and the FOODBRAINS cook at the second till
Preview1=155, 374.0,-117.141,1000.539, 180
Preview2=155, 377.3,-117.182,1000.637, 180
PreviewRadius=80

[Indoor.PizzaBlueberry]
Box=%s
Name=FDPIZA
Audio=Fdpiza
Sky=4
Windows=1
''' % (box_text, p.zone_numbers, box_text)


# The people: a pizza maker at the ovens and guests who eat. Points are (u, v, height of the feet). The loops of FOOD have the
# body 0.35 m lower than the ped.
def at(u, v, z):
    return '%.2f,%.2f,%.2f' % tuple(p.world((u, v, F + z))[0])


def seat_of(x, y):
    """A seat of the room of the game, in the building."""
    return (x + (WIDER if x > SPLIT else 0.0)) - SHIFT_U, float(moved_y(y)) + SHIFT_V


PEOPLE = [(155, (1.45, 5.95), 0.0, 0, 'INT_SHOP, shop_loop'),                  # making pizza, at the ovens
          (15, seat_of(372.95, -123.15), 0.35, 270, 'FOOD, FF_Sit_Eat1'),       # two who eat at a table in the middle
          (56, seat_of(374.96, -123.15), 0.35, 90, 'FOOD, FF_Sit_Look'),
          (44, (-7.84, -3.35), 0.35, 180, 'INT_OFFICE, OFF_Sit_Drink'),  # in a booth by the left wall
          (13, (7.81, -6.4), 0.35, 180, 'FOOD, FF_Sit_Eat2'),  # in a booth by the right wall
          (7, (6.6, 1.95), 0.0, 0, 'INT_SHOP, shop_lookA')]                     # reading the boards at the end of the counter
people = ['[Crowd.PizzaBlueberry]', 'Center=' + at(0.0, -3.0, 1.0), 'Radius=80']
for i, (model, (u, v), z, heading, move) in enumerate(PEOPLE):
    people += ['Ped%d=%d, %s, %.0f' % (i + 1, model, at(u, v, z), heading), 'Ped%dAnim=%s' % (i + 1, move)]
p.ini += '\n' + '\n'.join(people) + '\n'

# 9. What must work.
p.street = p.world((-4.4, -11.6, 0.6))[0]
V_GLASS = -9.79          # where the building has its painted glass
for a, b in WINDOWS:
    p.opening((a, V_GLASS, SILL_Z), (b, V_FRONT, HEAD_Z))
p.opening((DOOR1[0], V_OUT, SILL), (DOOR1[1], V_FRONT, DOOR1[2]))
p.opening((DOOR2[0], V_OUT, SILL), (DOOR2[1], V_FRONT, DOOR2[2]))
p.opening((PANEL[0], V_GLASS, PANEL[2]), (PANEL[1], V_FRONT, PANEL[3]))
p.opening((TRANSOM[0], V_GLASS, TRANSOM[2]), (TRANSOM[1], V_FRONT, TRANSOM[3]))
p.opening((TRANSOM1[0], V_GLASS, TRANSOM1[2]), (TRANSOM1[1], V_FRONT, TRANSOM1[3]))
p.opening((EXIT[0], V_BACK, SILL), (EXIT[1], 8.01, F + TOP))
g = lambda u, v: p.world((u, v, 0.65))[0]
p.goals = {'inside the double door': g(-4.4, -8.6), 'inside the second door': g(4.9, -8.6), 'in front of the till': g(-2.3, 1.6),
           'behind the counter': g(0.0, 4.6), 'the back of the kitchen': g(5.4, 6.9), 'restroom': g(-6.6, 4.0),
           'storeroom': g(-4.45, 4.7), 'right booths': g(4.6, -3.0), 'alley behind the back door': p.world((5.4, 10.6, 0.6))[0]}
e = lambda u, v: p.world((u, v, F + 1.6))[0]
EYES = [e(u, v) for u, v in ((-4.4, -8.4), (4.9, -8.4), (-4.4, 0.5), (4.2, 0.5), (1.0, -5.0), (0.5, 5.0), (5.4, 6.5), (-6.9, 4.4), (-4.4, 4.7))]

for spot in ('(201.94, -197.49, 2.25)', '(204.58, -196.15, 2.13)', '(202.31, -196.15, 2.13)'):
    p.explain('near ' + spot, 'the eye of this picture is 4.3 m high, above the soffit of the front and inside the hollow sloped '
              'roof, where nobody can be. From there one looks down over the brick into the room')
p.explain('ar_pzroom has 1.1 m2 without a texture', 'faces of the things of the room of the game that have one plain colour')
p.explain('ar_pzparts has 1.4 m2 without a texture', 'faces of the things of the room of the game that have one plain colour')
p.explain('the floor and the ceiling both have the texture bow_sub_walltiles', 'the kitchen of the room of the game has the same '
          'white tiles on its floor and above, and the doorway tops of the storeroom use them too')

if __name__ == '__main__':
    folder = p.save()
    if '--no-check' not in sys.argv:
        problems = p.check(EYES)
        problems += sets.clashes(p)
        print('\n'.join(map(str, problems)) or 'every check passed')
    print(folder, 'zone:', p.zone_numbers.replace('\n', ' '))
    things = p.things()

    def shot(eye, target, size=(800, 450), fov=75, **keywords):
        return scene.picture(things, p.world(eye)[0], p.world(target)[0], size, fov, **keywords)

    def view(eye, target, **keywords):
        return shot((eye[0], eye[1], F + eye[2]), (target[0], target[1], F + target[2]), **keywords)

    def sheet_of(pictures, path):
        sheet = Image.new('RGB', (1600, 450 * ((len(pictures) + 1) // 2)))
        for i, image in enumerate(pictures):
            sheet.paste(image, (800 * (i % 2), 450 * (i // 2)))
        sheet.save(path + '.new.png')
        os.replace(path + '.new.png', path)

    top = p.building.position[2]
    sheet_of([shot((0, -0.8, 30), (0, -0.7, 0), fov=50, cut=top + 2.9), view((-4.4, -8.6, 1.7), (0, 3, 1.0)),
              view((-1.5, -5.5, 1.7), (1.5, 6, 1.2)), shot((-10, -22, 2.5), (0, -10, 1.6))], os.path.join(folder, 'progress.png'))

    # The room of the game beside ours, from the same points of view.
    original = scene.around(373.67, -123.2, 25, 5, 1001)

    def old(eye, target):
        return scene.picture(original, (eye[0], eye[1], FL + eye[2]), (target[0], target[1], FL + target[2]), (800, 450), 75)

    def new(eye, target):
        a, b = (eye[0] - SHIFT_U + (WIDER if eye[0] > SPLIT else 0), float(moved_y(eye[1])) + SHIFT_V), \
            (target[0] - SHIFT_U + (WIDER if target[0] > SPLIT else 0), float(moved_y(target[1])) + SHIFT_V)
        return view((*a, eye[2]), (*b, target[2]))

    pairs = [((372.4, -132.8, 1.7), (374, -118, 1.2)), ((373, -121, 1.7), (376, -113, 1.2)), ((368, -119, 1.7), (379, -128, 1.0)),
             ((379.8, -119, 1.8), (368, -126, 1.0)), ((373.5, -126, 1.7), (374, -117, 1.9))]
    sheet_of([image for eye, target in pairs for image in (old(eye, target), new(eye, target))], os.path.join(folder, 'compare.png'))
    sheet_of([shot((-4.4, -14.5, 1.7), (-4.4, -9, 1.5)), shot((5.0, -14.5, 1.7), (4.6, -9, 1.4)),
              shot((-11, -12.5, 1.7), (-5, -9.5, 1.4)), shot((11, -12.5, 1.7), (5, -9.5, 1.4)),
              view((-4.4, -7.0, 1.6), (-4.4, -11, 1.2)), view((4.9, -6.8, 1.6), (4.9, -11, 1.2)),
              view((2.0, -6.0, 1.7), (-8, -10, 1.0)), view((-2.0, -6.0, 1.7), (8, -10, 1.0)),
              view((-6.3, -0.4, 1.6), (-6.3, 4, 1.25)), view((-6.6, 5.2, 1.6), (-6.3, 2, 1.25)),
              view((-2.5, 5.0, 1.7), (-5.0, 4.6, 1.0)), view((-4.4, 3.1, 1.8), (-4.8, 7.0, 0.8)),
              view((2.0, 4.0, 1.7), (7.5, 7.5, 0.8)), view((7.5, 3.8, 1.8), (0, 6.5, 0.8)),
              shot((5.4, 12.5, 1.7), (5.2, 7.8, 1.2)), view((5.4, 5.5, 1.6), (5.4, 8, 1.1)),
              shot((0, -0.8, 30), (0, -0.7, 0), fov=50, cut=top + 1.3, collision=True), shot((-14, -26, 12), (0, -5, 2), fov=60)],
             os.path.join(folder, 'views.png'))
