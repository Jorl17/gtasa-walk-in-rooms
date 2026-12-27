"""The Cluckin' Bell of Fort Carson: the room FDCHICK of the game, with a restroom, a staff room and a storeroom.

The building is a square box, 15 m deep and 18.2 m wide. Everything here is in its frame: +x is the street, +y is to the left
of someone who comes in. The room of the game is turned by 90 degrees, so that its front windows face the street and its
front door is on the door of the building. Nothing of the dining room is squeezed in height: 3.86 m fit under this roof.
Points of the room are written in the room's own coordinates and go through uv()."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import life
import pictures
import scene
import sets
import txd
from place import Place, bend

p = Place('CluckinBellDesert', 'cluckinbell1_cn2', (187.4, 1188.4), 19000)

FLOOR = 1000.85                        # the floor in the room's coordinates
F, GROUND = -5.93, -5.99               # the floor and the ground in the building
H = 3.86                               # the ceiling above the floor, as in the game
SX, SY = 5.17, 370.64                  # building x = SX - room y, building y = room x - SY
# The inner faces of the outer walls, and the outer faces, in the building.
FRONT_IN, FRONT_OUT = 16.92, 17.12
LEFT_IN, LEFT_OUT = 10.41, 10.55       # the +y end
RIGHT_IN, RIGHT_OUT = -7.48, -7.66     # the -y end
BACK_IN, BACK_OUT = 2.40, 2.12         # the back window of the building lies 0.2 m inside its wall
DOOR_Y, DOOR_TOP = (-6.868, -3.936), 2.30
HOLE_TOP = 2.49                        # the top of the hole that the building has for its doors
INNER_TOP = 2.07                       # a door inside the house
ROOM_AXES = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)     # room axes in the building


def uv(x, y, z=0.0):
    return (SX - y, x - SY, F + z)


def rx(by):
    return by + SY


def ry(bx):
    return SX - bx


# ------------------------------------------------------------------------------------------------ 1. the room of the game
room = p.interior(368, -6, 1001, 25, 9)
SHELL, DUCT = 'int_chick_main', 'cj_aircon2'


def squash(v):
    """The far end of the dining room is 0.7 m too long for the building."""
    v = np.array(v, float)
    v[:, 0] -= np.clip((v[:, 0] - 376.0) / 0.9, 0, 1) * 0.7
    return v


def squash_booths(v):
    """The row of booths at the windows gives up the 0.7 m evenly, so that each table still fits between its benches."""
    v = np.array(v, float)
    v[:, 0] -= np.clip((v[:, 0] - 371.5) / 9.5, 0, 1) * 0.7
    return v


# The old front doors, the blinds of the painted windows, and the poster that would hang in a window.
poster_board = next(t for t in room if t.name == 'cj_cb_list2')
poster_board.position = poster_board.position + (0, 3.0, 0)
room = [t for t in room if t.number not in (1533, 1537) and t.name not in ('donut_blinds', 'donut_blinds2')]
for i, t in enumerate(room):
    if t.name == SHELL:
        room[i] = bend(t, squash)
    elif t.position[1] < -9:
        t.position = squash_booths(t.position[None])[0]
    elif t.position[0] > 376:
        t.position = squash(t.position[None])[0]
shell = next(t for t in room if t.name == SHELL)


def box(x0, y0, x1, y1, z0=-2.0, z1=8.0):
    return np.array((x0, y0, FLOOR + z0)), np.array((x1, y1, FLOOR + z1))


def cut_room(low, high):
    keywords = dict(rows=shell.rows.T, origin=-shell.position @ shell.rows.T)
    shell.parts = [q for q in (cut.part(q, low, high, **keywords) for q in shell.parts) if len(q.t)]
    shell.collision = cut.collision(shell.collision, low, high, **keywords)


RESTROOM_DOOR, KITCHEN_DOOR = (364.465, 365.355), (-4.53, -3.64)
cut_room(*box(355, -25, rx(DOOR_Y[1]) + 0.2, -11.7501))                              # the porch
cut_room(*box(362.9, -12.5, 381.8, -11.6, 0.012, H - 0.005))                         # the front wall with painted windows
cut_room(*box(362.9, -11.75, 363.43, -8.75, 0.012, H - 0.005))                       # the right end near the door
cut_room(*box(380.85, -11.75, 381.6, -5.76, 0.012, H - 0.005))                       # the left end
cut_room(*box(364.157, -2.89, 365.655, -2.85, 0.012, 2.505))                              # the painted door of the restroom
# The cut leaves slivers of that painted door, 1 mm wide, which show as white lines. Nothing else there has its texture.
for i, q in enumerate(shell.parts):
    at_ = shell.world(q.v)[q.t].mean(1)
    door = [q.texture(k) == 'cj_pizza_door' and 364.0 < at_[k][0] < 366.0 and abs(at_[k][1] + 2.87) < 0.05 for k in range(len(q.t))]
    if any(door):
        shell.parts[i] = q.keep([k for k in range(len(q.t)) if not door[k]])
cut_room(*box(372.7, -4.8, 372.99, -3.37, 0.012, 2.46))                              # the painted door of the kitchen

# A low counter at the far end leaves no way past it now that the end of the room is closer. It goes, with what lay on it.
DIVIDER = (376.3, -8.65, 379.0, -5.8)
cut_room(*box(*DIVIDER, 0.03, 1.3))
for t in [t for t in room if t.name != SHELL and t.parts]:
    v = np.vstack([t.world(q.v) for q in t.parts])
    if (v.min(0)[:2] > DIVIDER[:2]).all() and v.max(0)[0] < DIVIDER[2] and v.max(0)[2] - FLOOR < 1.3:
        room.remove(t)
# Fewer trays, litter and bins: a tray costs as many triangles as three chairs, and a whole place has 14,000.
for name, every in (('cj_cb_tray', 2), ('proc_rubbish_3', 2), ('proc_rubbish_1', 2)):
    for t in [t for t in room if t.name == name][::every]:
        room.remove(t)
for t in [t for t in room if t.name == 'cj_cb_bin' and t.position[0] > 372]:  # the two at the far end
    room.remove(t)
# The food that lay about in the room of the game makes way for our own, which costs less.
for name, gone in (('proc_rubbish_2', 2), ('cj_cb_burg', 4), ('cj_cj_burg2', 4), ('pizza_s_p', 2), ('cj_cb_tray', 1), ('cj_cb_bin', 1)):
    for t in [t for t in room if t.name == name][:gone]:
        room.remove(t)
shell = next(t for t in room if t.name == SHELL)

# The high table at the front window ends in the swing of the right front door. We make that end 45 cm shorter.
TABLE = np.array(((SY - 4.3, SX - 16.85, FLOOR - 0.15), (SY - 1.4, SX - 15.7, FLOOR + 1.1)))
TABLE_END = SY - 3.3


def table_corners(v, triangles):
    """The corners of the end of the table in v (room of the game). Only faces that are completely in TABLE and off the floor belong to it."""
    f = np.asarray(v)[triangles]
    inside = ((f > TABLE[0]) & (f < TABLE[1])).all((1, 2)) & (f[..., 2].max(1) > FLOOR + 0.3)
    corners = np.unique(np.asarray(triangles)[inside])
    return corners[np.asarray(v)[corners, 0] < TABLE_END]


moved = 0
for q in [*shell.parts, shell.collision]:
    v = np.array(shell.world(q.v), float)
    corners = table_corners(v, q.t)
    v[corners, 0] += 0.45
    q.v = shell.local(v)
    moved += len(corners) > 0
assert moved >= 2, 'the high table is not where we expect it'

# ------------------------------------------------------------------------------------------------ 2. walls in the shell
light = [(shell.world(q.v), q.day, q.night) for q in shell.parts]
LIGHT_V = np.vstack([a for a, _, _ in light])
LIGHT_DAY, LIGHT_NIGHT = np.vstack([a for _, a, _ in light]), np.vstack([a for _, _, a in light])


def face(corners, facing, texture, uvs, day=None, night=None):
    """A flat polygon that is seen from the side of `facing`. Without day and night it takes the light of the room around it."""
    c, uvs = np.array(corners, float), np.array(uvs, float)
    if np.cross(c[1] - c[0], c[2] - c[0]) @ facing < 0:
        c, uvs = c[::-1], uvs[::-1]
    t = [(0, i, i + 1) for i in range(1, len(c) - 1)]
    if day is None:
        near = [int(np.argmin(np.linalg.norm(LIGHT_V - q, axis=1))) for q in c]
        day, night = LIGHT_DAY[near], LIGHT_NIGHT[near]
    else:
        day, night = (np.tile(np.array((k, k, k, 255), np.uint8), (len(c), 1)) for k in (day, night))
    normal = np.tile(np.asarray(facing, float) / np.linalg.norm(facing), (len(c), 1))
    return dff.Part(c, t, np.zeros(len(t), int), [dff.material(texture)], uvs, normal, day, night, flags=shell.parts[0].flags)


def wall(a, b, facing, texture, z0=0.0, z1=H, hole=None, top=INNER_TOP, tile=None, day=None, night=None):
    """An upright wall from a to b (x, y) with a doorway from hole[0] to hole[1] metres along it. tile=None: the panelling of the
    dining room, whose texture stands on the floor."""
    length = np.hypot(b[0] - a[0], b[1] - a[1])
    at = lambda s: (a[0] + (b[0] - a[0]) * s / length, a[1] + (b[1] - a[1]) * s / length)
    spans = [(0, length, z0, z1)] if hole is None else [(0, hole[0], z0, z1), (hole[1], length, z0, z1), (hole[0], hole[1], top, z1)]
    out = []
    for s0, s1, low, high in spans:
        if s1 - s0 < 0.005 or high - low < 0.005:
            continue
        c = [(*at(s0), FLOOR + low), (*at(s1), FLOOR + low), (*at(s1), FLOOR + high), (*at(s0), FLOOR + high)]
        if tile:
            t = [(s0 / tile, -low / tile), (s1 / tile, -low / tile), (s1 / tile, -high / tile), (s0 / tile, -high / tile)]
        else:
            t = [(s0 * 0.31, 1 - low * 0.3885), (s1 * 0.31, 1 - low * 0.3885), (s1 * 0.31, 1 - high * 0.3885), (s0 * 0.31, 1 - high * 0.3885)]
        out.append(face(c, facing, texture, t, day, night))
    return out


PANEL = 'diner_wall5'
new_walls = []
# The front, with the hole of the street door.
new_walls += wall((363.16, -11.75), (381.05, -11.75), (0, 1, 0), PANEL, hole=(rx(DOOR_Y[0]) - 363.16, rx(DOOR_Y[1]) - 363.16), top=DOOR_TOP)
new_walls += wall((363.16, -11.75), (363.16, -8.735), (1, 0, 0), PANEL)
# The long wall of the far part has a thin slot, through which one would see into the storeroom.
new_walls += wall((376.0, -5.735), (381.05, -5.735), (0, -1, 0), PANEL)
new_walls += wall((381.05, -11.75), (381.05, -5.75), (-1, 0, 0), PANEL)
# The end of the niche, with the door of the restroom.
new_walls += wall((364.153, -2.87), (365.659, -2.87), (0, -1, 0), PANEL, z1=2.51,
                  hole=(RESTROOM_DOOR[0] - 364.153, RESTROOM_DOOR[1] - 364.153))
# The end wall of the kitchen, with the door to the storeroom.
new_walls += wall((372.83, -4.8), (372.83, -3.37), (-1, 0, 0), 'swimpoolbtm1_128', z1=2.46,
                  hole=(KITCHEN_DOOR[0] + 4.8, KITCHEN_DOOR[1] + 4.8), tile=1.0)
# The floor stops short of the new walls in places, and the end of the shelf at the right end is open.
for x0, y0, x1, y1 in ((366.4, -11.75, 381.05, -11.55), (380.8, -11.75, 381.05, -5.75)):
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    new_walls.append(face([(*q, FLOOR - 0.001) for q in c], (0, 0, 1), 'cj_tile1', [(x * 0.5, y * 0.5) for x, y in c]))
new_walls.append(face([(x, -8.75, FLOOR + z) for x, z in ((363.16, 0.93), (363.41, 0.93), (363.41, 1.05), (363.16, 1.05))], (0, -1, 0),
                      'cj_wood1', [(0, 0), (0.25, 0), (0.25, 0.12), (0, 0.12)]))
for q in new_walls:
    q.v = q.v - shell.position
    shell.parts.append(q)
    shell.collision.add_faces(q.v, q.t, int(shell.collision.mat[0]))

# ------------------------------------------------------------------------------------------------ 3. the back rooms
TILE, FLOOR_TILE, CEILING = [p.texture(n, like=(shell.archive, n)) for n in ('swimpoolbtm1_128', 'cj_tile1', 'ceilingtile1_128')]
WOOD_WALL = p.texture('mp_diner_woodwall', like=('rybath', 'mp_diner_woodwall'))
CONCRETE = p.texture('ws_stationfloor', like=('genintint711_1', 'ws_stationfloor'))
back = []


def floor_and_ceiling(x0, y0, x1, y1, floor):
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    back.append(face([(*q, FLOOR) for q in c], (0, 0, 1), floor, [(x * 0.5, y * 0.5) for x, y in c], 125, 45))
    back.append(face([(*q, FLOOR + H) for q in c], (0, 0, -1), CEILING, [(x * 0.5, y * 0.5) for x, y in c], 140, 60))


def plain_wall(a, b, facing, texture, hole=None, day=112, night=42, z0=0.0, z1=H):
    back.extend(wall(a, b, facing, texture, z0, z1, hole, INNER_TOP, 1.6, day, night))


# The restroom, behind the niche.
R = (363.25, 366.05, -2.75, 0.15)
floor_and_ceiling(R[0], R[2], R[1], R[3], FLOOR_TILE)
plain_wall((R[0], R[3]), (R[1], R[3]), (0, -1, 0), TILE)
plain_wall((R[0], R[2]), (R[0], R[3]), (1, 0, 0), TILE)
plain_wall((R[1], R[2]), (R[1], R[3]), (-1, 0, 0), TILE)
plain_wall((R[0], R[2]), (R[1], R[2]), (0, 1, 0), TILE, (RESTROOM_DOOR[0] - R[0], RESTROOM_DOOR[1] - R[0]))
JAMB = p.texture('cj_wood1', like=(shell.archive, 'cj_wood1'))     # the wood of the dining room around the door
for x, way in zip(RESTROOM_DOOR, (1, -1)):
    plain_wall((x, -2.87), (x, -2.75), (way, 0, 0), JAMB, day=60, night=25, z1=INNER_TOP)
# The storeroom, 4 x 5 m, behind the long wall of the dining room, and the staff corner, at the back window of the building.
# A short passage behind the kitchen joins them. Nobody can see the rest of the box, so walls close it off.
S = (373.01, 377.0, -5.62, -0.62)
STAFF = (366.14, 369.14, -1.83, ry(BACK_IN))
PASSAGE = -0.73                        # the far wall of the passage
STAFF_DOOR = (-1.73, -0.84)
floor_and_ceiling(S[0], S[2], S[1], S[3], CONCRETE)
plain_wall((S[0], S[2]), (S[1], S[2]), (0, 1, 0), TILE)
plain_wall((S[1], S[2]), (S[1], S[3]), (-1, 0, 0), TILE)
plain_wall((S[0], S[3]), (S[1], S[3]), (0, -1, 0), TILE)
plain_wall((S[0], S[2]), (S[0], -2.6), (1, 0, 0), TILE, (KITCHEN_DOOR[0] - S[2], KITCHEN_DOOR[1] - S[2]))
plain_wall((S[0], -2.6), (S[0], S[3]), (1, 0, 0), TILE, (STAFF_DOOR[0] + 2.6, STAFF_DOOR[1] + 2.6))
for y, way in zip(KITCHEN_DOOR, (1, -1)):
    plain_wall((372.83, y), (S[0], y), (0, way, 0), TILE, z1=INNER_TOP)
for y, way in zip(STAFF_DOOR, (1, -1)):
    plain_wall((372.79, y), (S[0], y), (0, way, 0), WOOD_WALL, z1=INNER_TOP)
floor_and_ceiling(STAFF[0], STAFF[2], STAFF[1], STAFF[3], FLOOR_TILE)
floor_and_ceiling(STAFF[1], STAFF[2], 372.79, PASSAGE, FLOOR_TILE)
plain_wall((STAFF[0], STAFF[2]), (STAFF[0], STAFF[3]), (1, 0, 0), WOOD_WALL)
plain_wall((STAFF[0], STAFF[2]), (372.79, STAFF[2]), (0, 1, 0), WOOD_WALL)
plain_wall((STAFF[0], STAFF[3]), (STAFF[1], STAFF[3]), (0, -1, 0), WOOD_WALL)
plain_wall((STAFF[1], PASSAGE), (STAFF[1], STAFF[3]), (-1, 0, 0), WOOD_WALL)
plain_wall((STAFF[1], PASSAGE), (372.79, PASSAGE), (0, -1, 0), WOOD_WALL)
plain_wall((372.79, STAFF[2]), (372.79, PASSAGE), (-1, 0, 0), WOOD_WALL, (STAFF_DOOR[0] - STAFF[2], STAFF_DOOR[1] - STAFF[2]))
# The sides of the doorways: a little floor under each door.
for x0, x1, y0, y1 in ((RESTROOM_DOOR[0], RESTROOM_DOOR[1], -2.87, -2.75), (372.83, S[0], *KITCHEN_DOOR), (372.79, S[0], *STAFF_DOOR)):
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    back.append(face([(*q, FLOOR) for q in c], (0, 0, 1), FLOOR_TILE, [(x * 0.5, y * 0.5) for x, y in c], 125, 45))
    back.append(face([(*q, FLOOR + INNER_TOP) for q in c], (0, 0, -1), JAMB if y0 == -2.87 else TILE, [(x * 0.5, y * 0.5) for x, y in c], 125, 45))

# ------------------------------------------------------------------------------------------------ 4. everything into the building
ANCHOR = (368.37, -4.99, FLOOR)        # the till, as in the zones of Open San Andreas
moved = p.put(room, 90, ANCHOR, uv(*ANCHOR[:2]))
ROTATION = float(p.zone_numbers.split('=')[1].split('\n')[0])
for t in moved:
    if t.name == SHELL:
        for q in t.parts:
            q.extension = dff.hide_glow_behind_walls(q)
        p.model(t)


def of_game(archive, name, size=(256, 256)):
    return txd.decode(txd.find(archive, name)).convert('RGB').resize(size, Image.LANCZOS)


# The tills and the cup dispenser of the room of the game carry the name of BURGER SHOT, the competitor. They get copies of
# their models with our own screen and cups.
screen = of_game('cj_ff_acc1', 'cj_till2')
d = ImageDraw.Draw(screen)
for box_, lines in (((0, 0, 160, 40), (("CLUCKIN' BELL", 12),)), ((0, 112, 160, 166), (("CLUCKIN' LITTLE", 120), ('FRIES', 140)))):
    d.rectangle(box_, fill=screen.getpixel((200, 140)))
    for text, y in lines:
        d.text((12, y), text, font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 17), fill=(38, 46, 44))
cups = Image.new('RGB', (256, 256), (244, 242, 236))
d = ImageDraw.Draw(cups)
for y0, y1 in ((0, 40), (214, 256)):
    d.rectangle((0, y0, 255, y1), fill=(196, 40, 30))
cups.paste(of_game('cb_details', 'cluckbell02_law', (124, 150)), (30, 52))
for t in moved:
    if t.name in ('cj_ff_till', 'cj_ff_till_que', 'cj_ff_cup_disp'):
        for q in t.parts:
            materials = []
            for material in q.materials:
                old = material['texture']
                new = {'cj_till2': 'cbd_screen', 'cj_bs_cup': 'cbd_cup'}.get(old, old)
                if new == old:
                    p.texture(old, like=(t.archive, old))
                else:
                    p.texture(new, screen if new == 'cbd_screen' else cups)
                materials.append(dict(material, texture=new))
            q.materials = materials
        p.model(t)
        t.archive = p.archive


def ours(parts, solid=True, name=None):
    """A model of ours from parts in the room's coordinates."""
    origin = np.array((372.0, -4.0, FLOOR))
    for q in parts:
        q.v = q.v - origin
        q.flags = shell.parts[0].flags
    mesh = dff.merge(parts) if len(parts) > 1 else parts[0]
    mesh.render = shell.parts[0].render
    collision = col.Collision('new', 0)
    if solid:
        collision.add_faces(mesh.v, mesh.t, 0)
    return p.make([mesh], uv(origin[0], origin[1]), collision, rows=ROOM_AXES @ p.building.rows, name=name)


back_rooms = ours(back)

# ------------------------------------------------------------------------------------------------ 5. the building
building = p.building
parts = []
for q in building.parts:
    corners = q.v[q.t]
    # The dark box behind the front doors, which the room replaces.
    dark = [i for i in range(len(q.t)) if q.texture(i) == 'fastfood1_lae' and (corners[i] > (11.3, -7.25, -6.1)).all()
            and (corners[i] < (17.13, -3.4, -3.4)).all()]
    parts.append(q.keep([i for i in range(len(q.t)) if i not in dark]) if dark else q)
parts = [cut.part(q, (16.5, DOOR_Y[0], F - 0.04), (17.3, DOOR_Y[1], F + DOOR_TOP)) for q in parts]
parts.append(cut.frame((FRONT_IN, DOOR_Y[0], F - 0.02), (FRONT_OUT, DOOR_Y[1], F + DOOR_TOP), 0, 'comptwall10', uv=0.25))
# The hole for the doors is higher than our doors. A strip of the wall of the building closes the rest.
OVER = FRONT_OUT - 0.004               # just behind the wall, where the strips overlap it
c = [(OVER, DOOR_Y[0] - 0.05, F + DOOR_TOP), (OVER, DOOR_Y[1] + 0.1, F + DOOR_TOP), (OVER, DOOR_Y[1] + 0.1, F + HOLE_TOP),
     (OVER, DOOR_Y[0] - 0.05, F + HOLE_TOP)]
like = next(q for q in building.parts if any(q.texture(i) == 'comptwall10' for i in range(len(q.t))))
used = like.t[[i for i in range(len(like.t)) if like.texture(i) == 'comptwall10']]
strip = dff.Part(np.array(c), [(0, 1, 2), (0, 2, 3)], [0, 0], [dff.material('comptwall10')], np.tile(like.uv[used[0]].mean(0), (4, 1)),
                 np.tile((1.0, 0, 0), (4, 1)), np.tile(like.day[used].reshape(-1, 4).mean(0).astype(np.uint8), (4, 1)),
                 np.tile(like.night[used].reshape(-1, 4).mean(0).astype(np.uint8), (4, 1)), flags=like.flags)
parts.append(strip)
# The same hole is 5 cm wider than the left door.
beside = strip.keep([0, 1])
beside.v = np.array([(OVER, y, z) for y, z in ((DOOR_Y[1], F - 0.02), (DOOR_Y[1] + 0.1, F - 0.02), (DOOR_Y[1] + 0.1, F + DOOR_TOP),
                                                    (DOOR_Y[1], F + DOOR_TOP))])
parts.append(beside)
# What is left of the painted windows are the sides of their recesses. Our frames take their place.
parts = [q.keep([i for i in range(len(q.t)) if q.texture(i) != 'newindow11128']) for q in parts]
solid = cut.collision(building.collision, (BACK_IN - 0.08, RIGHT_IN - 0.08, F - 0.04), (FRONT_OUT - 0.1, LEFT_IN + 0.04, F + H + 0.03))
solid = cut.collision(solid, (16.5, DOOR_Y[0], F - 0.04), (17.3, DOOR_Y[1], F + DOOR_TOP))
side = cut.frame((FRONT_IN - 0.1, DOOR_Y[0], F - 0.02), (FRONT_OUT, DOOR_Y[1], F + DOOR_TOP), 0, 'x')
solid.add_faces(side.v, side.t, int(solid.mat[0]))
floor = np.array([(x, y, F) for x, y in ((FRONT_IN - 0.2, DOOR_Y[0]), (FRONT_OUT, DOOR_Y[0]), (FRONT_OUT, DOOR_Y[1]), (FRONT_IN - 0.2, DOOR_Y[1]))])
solid.add_faces(floor, [(0, 1, 2), (0, 2, 3)], int(solid.mat[0]))
p.change_building(parts, solid)

# ------------------------------------------------------------------------------------------------ 6. windows
BLEACHED = (226, 214, 188)             # frames that the sun has taken the white from
p.texture('cbd_glass', Image.new('RGBA', (16, 16), (170, 200, 205, 45)), plain=True)


def window(at, facing, width, depth, thing, sill=0.99, height=1.87, panes=2, blind=None, seed=0):
    sets.window(p, (*at, F), facing, width=width, sill=sill, height=height, wall=depth, panes=panes, frame=BLEACHED,
                drapes=blind, seed=seed, glass=False)
    cut.window(p, thing)
    # The pane, where sets.window() would have put its own.
    s = sets.Set(p, 'pane', (*at, F), facing, seed)
    pane = sets.Mesh(s)
    a, c, d, y = width / 2 - 0.085, sill + 0.085, sill + height - 0.085, depth * 0.55 + 0.0225
    pane.face([(-a, y, c), (a, y, c), (a, y, d), (-a, y, d)], (0, -1, 0), 'cbd_glass', fit=True)
    pane.make(glass=True)


shell = next(t for t in moved if getattr(t, 'copy_name', None) == SHELL)
for i, y in enumerate((-0.06, 2.94, 5.94, 8.94)):
    window((FRONT_IN, y), 180, 2.5, FRONT_OUT - FRONT_IN, shell, blind='blind', seed=i + 1)
for i, x in enumerate((12.5, 15.5)):
    window((x, LEFT_IN), 270, 2.5, LEFT_OUT - LEFT_IN, shell, seed=i + 7)
window((15.25, RIGHT_IN), 90, 2.5, RIGHT_IN - RIGHT_OUT, shell, seed=11)
window((BACK_IN, -3.105), 0, 2.39, BACK_IN - BACK_OUT, back_rooms, sill=1.11, height=1.66, seed=13)


# ------------------------------------------------------------------------------------------------ 7. signs, faded by the sun
def font(size, name='arialbd.ttf'):
    return ImageFont.truetype(name, size)


def bleach(image, amount=0.45):
    """What years of desert sun do to a print: pale, with little colour, and worse towards the top."""
    a = np.asarray(image.convert('RGB'), float)
    grey = a.mean(2, keepdims=True)
    k = amount * np.linspace(1.15, 0.75, a.shape[0])[:, None, None]
    a = (a * (1 - k) + grey * k) * (1 - k) + np.array((236, 224, 194)) * k
    a += np.random.default_rng(int(a.sum()) % 9973).normal(0, 6, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def sheet(name, size, back_colour, lines, typeface='arialbd.ttf', amount=0.45):
    """A sheet with centred lines of (text, points, colour, height as a part of the sheet)."""
    image = Image.new('RGB', size, back_colour)
    d = ImageDraw.Draw(image)
    d.rectangle((3, 3, size[0] - 4, size[1] - 4), outline=(120, 40, 30), width=4)
    for text, points, colour, y in lines:
        while d.textlength(text, font=font(points, typeface)) > size[0] * 0.88:
            points -= 1
        d.text((size[0] / 2, size[1] * y), text, font=font(points, typeface), fill=colour, anchor='mm')
    return p.texture(name, bleach(image, amount))


INK, RED, PAPER = (40, 30, 26), (168, 24, 20), (240, 226, 188)
sheet('cbd_restroom', (256, 128), (44, 66, 120), [('RESTROOM', 42, (245, 240, 225), 0.38), ('Customers only', 24, (245, 240, 225), 0.73)])
sheet('cbd_staff', (256, 128), (150, 36, 30), [('STAFF ONLY', 42, (245, 240, 225), 0.38), ('No customers', 23, (245, 240, 225), 0.73)])
sheet('cbd_hiring', (256, 256), PAPER, [('NOW HIRING', 38, RED, 0.17), ('COOKS', 36, INK, 0.40), ('NIGHT SHIFT', 30, INK, 0.57),
                                        ('Ask at the counter', 20, INK, 0.80)])
sheet('cbd_water', (256, 256), PAPER, [('STAY COOL', 44, (28, 90, 150), 0.20), ('Ice cold soda', 28, INK, 0.45),
                                       ('with every meal', 28, INK, 0.60), ("CLUCKIN' BELL", 24, RED, 0.83)], amount=0.55)
sheet('cbd_note', (256, 256), (236, 232, 214), [('AIR IS BROKE', 38, (30, 40, 110), 0.25), ('Yes, still.', 34, (30, 40, 110), 0.50),
                                                ('- the management', 24, (30, 40, 110), 0.76)], 'comic.ttf', 0.12)
# The rota of the week on the wall of the staff corner.
rota = Image.new('RGB', (256, 192), (236, 232, 214))
d = ImageDraw.Draw(rota)
d.text((128, 18), 'ROTA - THIS WEEK', font=font(20), fill=INK, anchor='mm')
for i, day in enumerate(('MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU')):
    d.text((76 + 26 * i, 46), day, font=font(13), fill=INK, anchor='mm')
for j, (who, shifts) in enumerate((('DOT', 'DDD-DD-'), ('RAY', 'NN-NNNN'), ('LUIS', '-DDDNN-'), ('PEG', 'D-N-DDD'))):
    d.text((34, 72 + 30 * j), who, font=font(15), fill=INK, anchor='mm')
    for i, shift in enumerate(shifts):
        d.text((76 + 26 * i, 72 + 30 * j), shift, font=font(18, 'comic.ttf'), fill=(30, 40, 110) if shift != '-' else (150, 40, 30), anchor='mm')
for y in range(58, 180, 30):
    d.line((8, y, 248, y), fill=(120, 110, 100))
for x in range(63, 250, 26):
    d.line((x, 34, x, 178), fill=(120, 110, 100))
p.texture('cbd_rota', bleach(rota, 0.15).resize((256, 256)))
# The picture of the meal from the board of the game, pale after years in the window light.
p.texture('cbd_meal', bleach(pictures.crop(poster_board.archive, poster_board.parts[0].materials[0]['texture']).resize((256, 256)), 0.5))


def poster(name, centre, facing, width, height, tilt=0.0):
    """A sheet 8 mm before a wall. centre: (x, y, height) in the room, facing: the direction out of the wall."""
    n = np.array((facing[0], facing[1], 0), float)
    right = np.cross((0, 0, 1), n)
    up = np.array((0, 0, 1)) * np.cos(tilt) + right * np.sin(tilt)
    across = np.cross(up, n)
    c = np.array((centre[0], centre[1], FLOOR + centre[2])) + 0.008 * n
    corners = [c + across * sx * width / 2 + up * sy * height / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return face(corners, n, name, [(0, 1), (1, 1), (1, 0), (0, 0)])


ours([poster('cbd_restroom', (364.91, -2.87, 2.29), (0, -1), 0.7, 0.3),
      poster('cbd_staff', (366.66 - 0.75, -4.0, 2.75), (-1, 0), 0.6, 0.3),
      poster('cbd_hiring', (363.91, -5.5, 1.6), (1, 0), 0.42, 0.55, 0.03),
      poster('cbd_water', (363.16, -6.6, 1.95), (1, 0), 0.75, 0.9, -0.02),
      poster('cbd_meal', (375.3, -5.75, 2.55), (0, -1), 0.62, 0.62, 0.04),
      poster('cbd_note', (372.83, -3.0, 1.6), (-1, 0), 0.34, 0.34, -0.07),
      poster('cbd_rota', (STAFF[0], 0.0, 1.62), (1, 0), 0.9, 0.68, 0.01),
      poster('cbd_staff', (S[0], -1.28, 2.45), (1, 0), 0.6, 0.3)], solid=False)

# The menu with its prices, between the two pictures of each board of the game.
menu = Image.new('RGB', (690, 505), (44, 30, 24))
d = ImageDraw.Draw(menu)
d.rectangle((6, 6, 683, 498), outline=(232, 190, 80), width=5)
d.text((345, 52), "CLUCKIN' MENU", font=font(56, 'impact.ttf'), fill=(252, 200, 60), anchor='mm')
for i, (dish, price) in enumerate((("Cluckin' Little Meal", '$2'), ("Cluckin' Big Meal", '$5'), ("Cluckin' Huge Meal", '$10'),
                                   ('Salad Meal', '$6'), ('Fries', '$1'), ('Soda', '$1'))):
    d.text((34, 130 + 62 * i), dish, font=font(42), fill=(246, 236, 212), anchor='lm')
    d.text((656, 130 + 62 * i), price, font=font(42), fill=(252, 200, 60), anchor='rm')
p.texture('cbd_menu', menu.resize((512, 512), Image.LANCZOS))
menus = sets.Set(p, 'menus', (0, 0, 0), 270, 8)
menu_mesh = sets.Mesh(menus)
for y0, y1, z0, z1 in ((-1.53, -0.15, -3.23, -2.22), (5.74, 7.12, -4.05, -3.04)):
    menu_mesh.face([(11.065, y0, z0), (11.065, y1, z0), (11.065, y1, z1), (11.065, y0, z1)], (1, 0, 0), 'cbd_menu',
                   uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.2)
menu_mesh.make()

# A board outside, between the door and the first window, that has seen many summers.
sheet('cbd_cold', (256, 256), (236, 214, 150), [('ICE COLD', 50, RED, 0.20), ('DRINKS', 56, (28, 90, 150), 0.44),
                                               ('Sit inside', 30, INK, 0.69), ("CLUCKIN' BELL", 24, RED, 0.86)], amount=0.55)
board = face([(FRONT_OUT + 0.05, y, GROUND + z) for y, z in ((-3.1, 0.9), (-2.1, 0.9), (-2.1, 1.9), (-3.1, 1.9))], (1, 0, 0), 'cbd_cold',
             [(0, 1), (1, 1), (1, 0), (0, 0)], 170, 60)
board.flags = shell.parts[0].flags
p.wall_sign([board], (0, 0, 0), name='ar_cbdboard')

# Sand that blows in at the door and lies along the front wall.
ripple = np.asarray(pictures.crop('des_cen', 'des_ripplsand').convert('RGB').resize((256, 256)), float)
rng = np.random.default_rng(19000)
y_, x_ = np.mgrid[0:256, 0:256]
far = np.hypot((x_ - 128) / 124, (y_ - 128) / 124)
lumps = np.asarray(Image.fromarray((rng.random((16, 16)) * 255).astype(np.uint8)).resize((256, 256), Image.BICUBIC), float) / 255
cover = (1.08 - far) + (lumps - 0.5) * 0.9 + (rng.random((256, 256)) - 0.5) * 0.55
alpha = np.where(cover > 0.42, 255, 0).astype(np.uint8)
p.texture('cbd_sand', Image.fromarray(np.dstack([np.clip(ripple * 1.08, 0, 255).astype(np.uint8), alpha])), plain=True)


def drift(x0, y0, x1, y1, z, turn_=False):
    """A patch of sand in the coordinates of the building."""
    c = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    t = [(0, 0), (1, 0), (1, 1), (0, 1)]
    part = face(c, (0, 0, 1), 'cbd_sand', t if not turn_ else t[1:] + t[:1], 190, 70)
    return part


def placed(parts, name, outside=False):
    for q in parts:
        q.flags = shell.parts[0].flags
        q.v = q.v - (0, 0, 0)
    mesh = dff.merge(parts) if len(parts) > 1 else parts[0]
    mesh.render = shell.parts[0].render
    make = p.wall_sign if outside else p.make
    thing = make([mesh], (0, 0, 0), name=name)
    thing.flags = 0x4
    return thing


placed([drift(15.0, -6.9, 16.9, -4.6, F + 0.006), drift(14.0, -5.9, 15.6, -4.9, F + 0.009, True),
        drift(16.1, -4.4, 16.9, -2.2, F + 0.012, True)], 'ar_cbdsand')
placed([drift(17.12, -7.9, 18.6, -5.6, GROUND + 0.02), drift(17.12, -3.6, 18.2, 0.4, GROUND + 0.025, True),
        drift(17.12, 4.0, 18.0, 9.0, GROUND + 0.03)], 'ar_cbdsandout', outside=True)


# ------------------------------------------------------------------------------------------------ 8. things
def game(number, x, y, z=0.0, turn=0.0):
    """A model of the game at a point of the room, turned counter-clockwise from the room's own axes."""
    t = p.add(number, uv(x, y, z))
    t.rows = sets.turn(turn + 90) @ p.building.rows
    return t


game(1808, 366.5, -1.45, 0, 90)                  # water cooler of the staff
game(1764, 366.65, 2.2)                          # the sofa of the staff, under the back window
for x, y in ((364.7, -1.3), (374.9, -3.1), (370.9, -1.28), (367.6, 0.4)):
    game(2740, x, y, H - 0.165)                  # lamps
# The storeroom: racks up to the ceiling along the far wall, the freezer, and a mop corner.
sets.shelves(p, (SX + 3.25, S[1] - SY, F), 270, units=4, levels=4, height=2.3, goods=('paper', 'preserves'), empty=0.09, seed=3)
sets.shelves(p, (SX - S[3], 375.1 - SY, F), 0, units=2, levels=4, height=2.3, goods=('paper',), empty=0.09, seed=5)
game(1778, 373.45, -5.2)                         # the mop corner
for x, y, z, turn in ((375.5, -5.2, 1.35, -6), (375.1, -2.15, 0.4, -8), (375.15, -2.15, 1.2, 14)):
    game(1230, x, y, z, turn)                    # cartons

# Our own solid things of the back rooms and of the tables, in one model. Its frame is that of the building.
G = sets.Set(p, 'things', (0, 0, 0), -90, 7)
m = G.mesh


def bb(x0, y0, x1, y1, z0, z1, texture=sets.WHITE, colour=(255, 255, 255), solid=False, skip=''):
    """A box given in the coordinates of the room."""
    low, high = (SX - y1, x0 - SY, F + z0), (SX - y0, x1 - SY, F + z1)
    m.box(low, high, texture, colour, skip=skip)
    if solid:
        m.solid(low, high)


def solid(x0, y0, x1, y1, z1):
    """Collision from the floor to z1 over a rectangle of the room."""
    m.solid((SX - y1, x0 - SY, F), (SX - y0, x1 - SY, F + z1))


def rod(x, y, z0, z1, radius, colour, sides=10, end=None, caps=True):
    m.rod(uv(x, y, z0), uv(x, y, z1), radius, sets.WHITE, colour, sides=sides, end_radius=end, caps=caps)


sheet('cbd_flour', (256, 128), (222, 208, 172), [('FLOUR', 52, RED, 0.40), ('50 LB', 34, INK, 0.76)], amount=0.2)
sheet('cbd_oil', (256, 128), (232, 200, 90), [('FRYING OIL', 44, RED, 0.40), ('55 GALLONS', 30, INK, 0.76)], amount=0.2)


def sack(x, y, z, turned=False, colour=(214, 198, 164), named=False):
    """A full paper sack that lies flat, 0.62 x 0.42 x 0.17 m."""
    a, b = (0.21, 0.31) if turned else (0.31, 0.21)
    rings = [[uv(x + sx * a * k, y + sy * b * k, z + h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
             for k, h in ((0.84, 0.0), (1.0, 0.085), (0.84, 0.17))]
    middle = np.array(uv(x, y, z + 0.085))
    for low, high in zip(rings, rings[1:]):
        for i in range(4):
            f = [low[i], low[(i + 1) % 4], high[(i + 1) % 4], high[i]]
            m.face(f, np.mean(f, 0) - middle, sets.WHITE, colour)
    m.face(rings[2], (0, 0, 1), sets.WHITE, colour)
    if named:
        top = [uv(x + sx * 0.14, y + sy * 0.08, z + 0.173) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        m.face(top, (0, 0, 1), 'cbd_flour', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])


def pallet(x0, y0, x1, y1):
    for y in np.linspace(y0, y1 - 0.14, 4):
        bb(x0, y, x1, y + 0.14, 0.08, 0.11, sets.WOOD)
    for x in (x0, (x0 + x1) / 2 - 0.05, x1 - 0.1):
        bb(x, y0, x + 0.1, y1, 0.0, 0.08, sets.WOOD, (150, 130, 110), skip='z')


# The chest freezer.
bb(374.5, -5.58, 376.0, -4.85, 0.06, 0.86, colour=(225, 230, 232))
bb(374.47, -5.6, 376.03, -4.82, 0.86, 0.95, colour=(200, 208, 214))
bb(375.05, -4.83, 375.45, -4.8, 0.87, 0.91, sets.STEEL)
bb(374.55, -5.55, 375.95, -4.9, 0.0, 0.06, sets.STEEL, skip='z')
solid(374.47, -5.6, 376.03, -4.82, 0.95)
# A pallet of flour in the middle, and one of sugar and breading against the near wall.
pallet(374.55, -4.3, 375.65, -2.7)
for level in range(6):
    for i, y in enumerate((-3.95, -3.3)):
        if level < 5 or i == 0:
            sack(374.84 + 0.02 * (level % 2), y + 0.015 * (level % 3), 0.11 + 0.17 * level, True, named=level in (4, 5))
            sack(375.33 - 0.02 * (level % 3), y - 0.01 * (level % 2), 0.11 + 0.17 * level, True, (204, 188, 154), named=level == 4)
solid(374.55, -4.3, 375.65, -2.7, 1.13)
# Drums of frying oil beside the freezer and in the corner.
for x, y, colour in ((374.2, -5.28, (110, 130, 80)), (376.69, -0.93, (150, 60, 40))):
    rod(x, y, 0.0, 0.92, 0.29, colour)
    for z in (0.02, 0.31, 0.6, 0.89):
        rod(x, y, z, z + 0.035, 0.305, (70, 72, 70), caps=False)
    n = (0, 1) if y < -4 else (0, -1)
    c = [uv(x + n[0] * 0.31 + n[1] * sx * 0.2, y + n[1] * 0.31 - n[0] * sx * 0.2, z) for sx, z in ((1, 0.36), (-1, 0.36), (-1, 0.58), (1, 0.58))]
    m.face(c, np.array(uv(x + n[0], y + n[1], 0)) - uv(x, y, 0), 'cbd_oil', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    solid(x - 0.29, y - 0.29, x + 0.29, y + 0.29, 0.92)

# The staff corner: three lockers, and a table with two chairs that face it, an ashtray, a paper and a cup.
for i in range(3):
    y = -0.45 + 0.41 * i
    bb(368.7, y, STAFF[1], y + 0.39, 0.0, 1.8, colour=(112, 128, 122))
    for z in (1.5, 1.56, 1.62):
        bb(368.694, y + 0.09, 368.7, y + 0.30, z, z + 0.022, colour=(40, 46, 44), skip='z')
    bb(368.68, y + 0.29, 368.7, y + 0.33, 0.95, 1.08, sets.STEEL, skip='z')
solid(368.68, -0.45, STAFF[1], 0.76, 1.8)
TX, TY = 366.95, 0.05
bb(TX - 0.4, TY - 0.4, TX + 0.4, TY + 0.4, 0.72, 0.76, sets.WOOD, (190, 160, 130))
for dx in (-0.34, 0.3):
    for dy in (-0.34, 0.3):
        bb(TX + dx, TY + dy, TX + dx + 0.04, TY + dy + 0.04, 0.0, 0.72, sets.STEEL)
solid(TX - 0.4, TY - 0.4, TX + 0.4, TY + 0.4, 0.76)
for side in (-1, 1):                             # each chair has its back away from the table
    cy = TY + side * 0.62
    bb(TX - 0.21, cy - 0.2, TX + 0.21, cy + 0.2, 0.43, 0.47, colour=(170, 60, 45))
    back_y = cy + side * 0.17
    bb(TX - 0.21, back_y - 0.02, TX + 0.21, back_y + 0.02, 0.66, 0.9, colour=(170, 60, 45))
    for dx in (-0.2, 0.17):
        bb(TX + dx, back_y - 0.015, TX + dx + 0.03, back_y + 0.015, 0.47, 0.66, sets.STEEL)
        for dy in (-0.19, 0.16):
            bb(TX + dx, cy + dy, TX + dx + 0.03, cy + dy + 0.03, 0.0, 0.43, sets.STEEL)
    solid(TX - 0.21, cy - 0.2, TX + 0.21, cy + 0.2, 0.9)
game(1665, TX - 0.05, TY + 0.1, 0.76)            # the ashtray
bb(TX - 0.02, TY - 0.3, TX + 0.3, TY - 0.08, 0.76, 0.768, colour=(214, 210, 198), skip='z')     # a newspaper


def cup(x, y, z):
    """A paper cup with a red band and a straw."""
    rod(x, y, z, z + 0.13, 0.032, (236, 232, 222), 6, 0.045, caps=False)
    rod(x, y, z + 0.05, z + 0.09, 0.0385, (180, 40, 30), 6, 0.043, caps=False)
    m.face([uv(x + 0.047 * np.cos(k), y + 0.047 * np.sin(k), z + 0.13) for k in np.arange(6) * np.pi / 3], (0, 0, 1), sets.WHITE, (240, 240, 240))
    m.rod(uv(x, y, z + 0.13), uv(x + 0.02, y + 0.01, z + 0.22), 0.004, sets.WHITE, (190, 40, 40), sides=3, caps=False)


def fries(x, y, z):
    bb(x - 0.05, y - 0.025, x + 0.05, y + 0.025, z, z + 0.08, colour=(182, 40, 30), skip='z')
    for i in range(3):
        fx = x - 0.035 + 0.03 * i
        bb(fx, y - 0.008, fx + 0.012, y + 0.004, z + 0.08, z + 0.11 + 0.014 * (i % 2), colour=(236, 196, 80), skip='zX')


def burger_box(x, y, z):
    """A closed box of card, as the counter hands them over."""
    bb(x - 0.08, y - 0.08, x + 0.08, y + 0.08, z, z + 0.07, colour=(214, 170, 90), skip='z')
    bb(x - 0.05, y - 0.05, x + 0.05, y + 0.05, z + 0.07, z + 0.09, colour=(182, 40, 30), skip='z')


def bottle(x, y, z, colour):
    rod(x, y, z, z + 0.14, 0.03, colour, 6, caps=False)
    rod(x, y, z + 0.14, z + 0.19, 0.03, colour, 6, 0.006, caps=False)


# What people have on their tables. TOP: the booth tables, BAR: the high table by the door.
TOP, BAR = 0.84, 0.93
cup(TX + 0.2, TY + 0.2, 0.76)
for x, y in ((369.3, -10.3), (377.29, -10.75), (374.45, -6.95)):    # in front of the three who sit at a table
    cup(x + 0.12, y - 0.22, 0.86)
    fries(x + 0.14, y + 0.2, 0.86)
    burger_box(x, y, 0.85)
for x, y in ((372.05, -10.6), (379.46, -10.3), (367.85, -10.2)):      # left behind by the last guests
    z = BAR if x < 368 else TOP
    cup(x - 0.1, y - 0.25, z)
    burger_box(x + 0.05, y + 0.15, z + 0.01)
for x, y in ((369.5, -11.3), (374.65, -11.3), (379.56, -11.3), (375.25, -7.45)):
    bottle(x - 0.06, y, TOP, (176, 30, 22))      # ketchup and mustard
    bottle(x + 0.06, y, TOP, (214, 164, 30))
m.make()
# The restroom.
sets.bathroom(p, (SX - R[3], (R[0] + R[1]) / 2 - SY, F), 0, width=2.6, tiles=None, towel=(150, 140, 110), seed=2)

# Doors that open. The front doors are those of the map.
p.swap_door('gen_doorshop3')
p.swap_door('gen_doorshop3')
p.door('panel', uv(RESTROOM_DOOR[0] - 0.03, -2.81), 90)
p.door('kitchen', uv(372.92, KITCHEN_DOOR[0] - 0.03), 180)
p.door('worn', uv(372.9, STAFF_DOOR[0] - 0.03), 180)

# ------------------------------------------------------------------------------------------------ 9. the shop and its people
p.remove_door('FDCHICK', 172.73, 1176.68)
p.date_door('FDCHICK')


def at(x, y, z=0.0):
    return '%.2f,%.2f,%.2f' % tuple(p.world((x, y, z))[0])


def room_at(x, y, z):
    return at(*uv(x, y, z))


low, high = p.box()
box_text = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))
p.ini = '''[Zone.CluckinBellDesert]
Interior=FDCHICK
Area=9
Shop=FDCHICK
Box=%s
%s
Virtual=PSHOP,JFUD,SKBRAIN,FFPNC
Aware=INTMAN,PCUSTOM,PCHAIR
Preview1=167, 368.789,-4.357,1000.839, 180
Preview2=167, 371.5365,-4.4935,1000.859, 180

[Indoor.CluckinBellDesert]
Box=%s
Name=FDCHICK
Audio=Fdchick
Sky=4
Windows=1
''' % (box_text, p.zone_numbers, box_text)

# Model, point of the room, height of the feet, heading in the room, animation, what the person does. FOOD loops sit 0.35 m low.
PEOPLE = [(167, 370.17, -3.38, 0.0, 180, 'INT_SHOP, shop_loop', 'the cook at the line'),
          (133, 368.75, -10.45, 0.35, 270, 'FOOD, FF_Sit_Eat2', 'an old man eating in the first booth'),
          (201, 377.75, -10.55, 0.35, 90, 'FOOD, FF_Sit_Look', 'a woman in a booth at the window'),
          (161, 374.6, -6.3, 0.0, 180, 'PED, SEAT_idle', 'a farm hand resting by the counter'),
          (168, 372.3, -8.95, 0.0, 180, 'BD_FIRE, wash_up', 'staff wiping the end of a table, with the mop beside'),
          (167, 367.65, 2.3, 0.0, 180, 'INT_OFFICE, OFF_Sit_Bored_Loop', 'a cook on a break, slumped on the sofa')]
people = ['[Crowd.CluckinBellDesert]', 'Center=' + room_at(371.0, -6.0, 1.0), 'Radius=45']
for i, (model, x, y, z, heading, move, _) in enumerate(PEOPLE):
    people += ['Ped%d=%d, %s, %.0f' % (i + 1, model, room_at(x, y, z), (heading + ROTATION) % 360), 'Ped%dAnim=%s' % (i + 1, move)]
p.ini += '\n' + '\n'.join(people) + '\n'

game(1778, 373.0, -9.0)                          # the mop and pail of the cleaner

# Customers from the street: they come around the right corner of the building, go to the counter, and leave the same way.
NODES = [(19.6, -10.5), (19.0, -5.4), (15.8, -5.4), (14.0, -5.0), (12.6, -4.4), (11.5, -2.5), (11.6, -0.6), (12.9, -0.6)]
LINKS = '1-2,2-3,3-4,4-5,5-6,5-7,7-8,5-8'
EXITS = [(0.0, -13.0), (-3.0, -11.5)]
p_heading = lambda dx, dy: life.heading(p, (dx, dy))
p.ini += '''
[Shop.CluckinBellDesert]
Center=%s
Radius=40
PickRadius=30
Max=2
Interval=25,55
Outside=1
%s
%s
Links=%s
Spot1=7, %d
Spot2=8, %d
Pay=6, %d
''' % (at(12.0, -2.0, F + 1), '\n'.join('Exit%d=%s' % (i + 1, at(*q, GROUND + 1)) for i, q in enumerate(EXITS)),
       '\n'.join('Node%d=%s' % (i + 1, at(*q, F + 1 if q[0] < 17 and q[1] > -9 else GROUND + 1)) for i, q in enumerate(NODES)), LINKS,
       p_heading(-1, 0), p_heading(-1, -0.4), p_heading(-1, 0))

# ------------------------------------------------------------------------------------------------ 10. what must work
p.street = p.world((20.5, -5.4, GROUND + 0.6))[0]
p.explain('cbd_sand is see-through', 'the sand is a thin layer 6 mm over a solid floor or over the ground, not the floor itself')
p.explain('cj_chick_table at [185.8', 'a table of the room of the game, which stands against the window wall there too')
p.explain('cj_food_post4 at', 'its back is 1 cm behind the tiles of the kitchen, inside the 14 cm wall before the staff room')
p.explain('cj_ff_microw at', 'its back is 1 cm behind the tiles of the kitchen, inside the 14 cm wall before the staff room')
p.opening((FRONT_IN, DOOR_Y[0], F - 0.02), (FRONT_OUT, DOOR_Y[1], F + DOOR_TOP), axis=0)
W = lambda x, y: p.world((x, y, F + 0.6))[0]
p.goals = {'inside the front door': W(15.8, -5.4), 'in front of the till': W(11.6, -2.5), 'behind the counter': W(*uv(368.4, -4.1)[:2]),
           'the far booths': W(*uv(377.9, -8.0)[:2]), 'the booth end by the door': W(*uv(364.6, -7.3)[:2]),
           'restroom': W(*uv(364.8, -1.6)[:2]), 'kitchen': W(*uv(370.0, -3.8)[:2]), 'storeroom': W(*uv(374.0, -2.3)[:2]),
           'staff room': W(*uv(368.2, 1.2)[:2])}
EYES = [p.world(uv(x, y, 1.6))[0] for x, y in ((368.4, -7.6), (365.0, -10.6), (364.6, -7.0), (378.5, -8.4), (369.5, -3.6), (364.9, -4.2),
                                              (364.7, -1.2), (374.0, -2.2), (374.0, -4.6), (368.2, 1.1), (370.8, -1.28), (373.5, -7.2))]

if __name__ == '__main__':
    folder = p.save()
    if '--no-check' not in sys.argv:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    print(folder, 'zone:', p.zone_numbers.replace('\n', ' '))
    things = p.things()

    def view(eye, target, size=(800, 500), fov=75, **keywords):
        return scene.picture(keywords.pop('things', things), p.world(eye)[0], p.world(target)[0], size, fov, **keywords)

    def inside(eye, target, **keywords):
        return view(uv(*eye), uv(*target), **keywords)

    def sheet_of(pictures_, name):
        out = Image.new('RGB', (1600, 500 * ((len(pictures_) + 1) // 2)))
        for i, v in enumerate(pictures_):
            out.paste(v, (800 * (i % 2), 500 * (i // 2)))
        out.save(os.path.join(folder, name))

    top = p.building.position[2]
    views = [inside((364.0, -10.8, 1.7), (372, -7.5, 1.0)), inside((368.6, -9.3, 1.7), (369.3, -3, 1.3)),
             inside((379.5, -7.0, 1.7), (368, -10.0, 1.0)), inside((372.0, -6.4, 1.7), (381, -10.0, 1.1)),
             inside((369.0, -7.5, 1.7), (362, -8.0, 1.3)), inside((364.9, -6.6, 1.7), (364.9, -2.8, 1.3)),
             inside((366.2, -4.0, 1.7), (372.5, -3.4, 1.0)), inside((373.3, -4.9, 1.8), (376.5, -1.4, 0.8), fov=90),
             inside((376.1, -1.5, 1.9), (373.6, -4.6, 0.6), fov=90), inside((368.8, -1.55, 1.8), (366.8, 1.6, 0.7), fov=90),
             inside((365.9, -2.6, 1.7), (363.9, 0.0, 0.8), fov=85), inside((366.6, 2.3, 1.9), (368.8, -0.8, 0.7), fov=90),
             view((31, -5, -2.5), (17, 1, -3.5)), view((21, -6.5, -4.3), (16, -4.8, -5.0)),
             view((28, -20, -1), (12, -3, -4)), view((27, 22, -1), (12, 4, -4)),
             view((-13, -12, -1), (4, -2, -4)), view((19.0, 3.0, -4.3), (12, 1.0, -4.8)),
             view((10, 1.5, 24), (10, 1.45, -5), fov=50, cut=top - 2.2), view((10, 1.5, 24), (10, 1.45, -5), fov=50, cut=top - 4.6, collision=True)]
    sheet_of(views, 'views.png')

    def night(t):
        u = scene.Thing(t.name, t.archive, t.position, t.rows, [], t.collision, t.number, t.quaternion)
        for q in t.parts:
            n = dff.Part(q.v, q.t, q.mat, q.materials, q.uv, q.normal, q.night if q.night is not None else q.day, q.night, q.name, q.extension, q.flags)
            u.parts.append(n)
        return u

    dark = [night(t) for t in things]
    sheet_of([inside((364.0, -10.8, 1.7), (372, -7.5, 1.0), things=dark), inside((368.6, -9.3, 1.7), (369.3, -3, 1.3), things=dark),
              view((31, -5, -2.5), (17, 1, -3.5), things=dark), view((28, -20, -1), (12, -3, -4), things=dark)], 'night.png')

    # Next to the room of the game: the same points of view in both. Left the original, right ours.
    original = scene.around(368, -6, 25, 9, 1001)
    pairs = []
    for eye, target in (((365.6, -11.0, 1.7), (374, -7.0, 1.0)), ((368.6, -9.6, 1.7), (369.6, -3, 1.3)),
                        ((379.4, -7.2, 1.7), (368, -10.0, 1.0)), ((364.9, -6.8, 1.7), (364.9, -2.8, 1.3))):
        squashed = lambda q: (float(squash(np.array([[q[0], q[1], 0]]))[0][0]), q[1], q[2])
        pairs.append(scene.picture(original, np.array((eye[0], eye[1], FLOOR + eye[2])), np.array((target[0], target[1], FLOOR + target[2])), (800, 500), 75))
        pairs.append(inside(squashed(eye), squashed(target)))
    sheet_of(pairs, 'compare.png')

    progress = Image.new('RGB', (1600, 900))
    progress.paste(view((10, 1.5, 22), (10, 1.45, -5), (800, 450), 48, cut=top - 2.2), (0, 0))
    progress.paste(inside((364.0, -10.8, 1.7), (372, -7.3, 1.0), size=(800, 450), fov=80), (800, 0))
    progress.paste(inside((368.6, -9.6, 1.7), (369.6, -3, 1.3), size=(800, 450)), (0, 450))
    progress.paste(view((30, -12, -2.0), (16, 0, -3.8), (800, 450)), (800, 450))
    progress.save(os.path.join(folder, 'progress.png'))
