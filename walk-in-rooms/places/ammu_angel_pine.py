"""The Ammu-Nation of Angel Pine, with the room AMMUN3 of the game. This is the example for other places."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np

import cut
import dff
import scene
from place import Place, bend, lower_ceiling
import flat
import sets

p = Place('AmmuAngelPine', 'cunts_ammun', (-2100, -2469), 12100)

# 1. The room as it is in the game: interior 6, floor at 1000.5, ceiling 4 m above it.
FLOOR = 1000.5
room = p.interior(291, -108, 1001, 20, 6)

# 2. The roof of the building is 3.3 m above the street and the ceiling must be below it. Shelves and posters above 1.2 m are
#    squeezed a little. Small things on their own only move down.
lower = lower_ceiling(FLOOR, 1.2, 4.0, 3.12)
SHELL, WALLS = 'mp_ammu01', ('cj_ammun3_extra', 'mp_ammu02', 'mp_ammoambient')
for i, thing in enumerate(room):
    if thing.name == SHELL or thing.name in WALLS:
        room[i] = bend(thing, lower)
    else:
        thing.position = lower(thing.position[None])[0]


def straight_rail(thing, part):
    """The squeeze bends the rail that is painted on the wall, because large faces reach from the floor to above the knee at
    1.2 m. Cut the faces of the wall there, and give every corner the place on the picture that belongs to its height."""
    names = [m['texture'] for m in part.materials]
    if 'mp_gun_wall' not in names:
        return part
    z = (part.v @ thing.rows + thing.position)[:, 2] - FLOOR
    arrays = [a for a in (part.v, part.uv, part.normal, part.day, part.night)]
    corners, faces, mats = [[a[i] for a in arrays] + [z[i]] for i in range(len(part.v))], [], []
    for tri, m in zip(part.t, part.mat):
        if names[m] != 'mp_gun_wall':
            faces.append(list(tri))
            mats.append(m)
            continue
        for side in (-1, 1):        # the part of the triangle below the knee, then the part above it
            ring = []
            for i, j in zip(tri, np.roll(tri, -1)):
                if side * (z[i] - 1.2) >= 0:
                    ring.append(corners[i])
                if (z[i] - 1.2) * (z[j] - 1.2) < 0:
                    k = (1.2 - z[i]) / (z[j] - z[i])
                    ring.append([a + (b - a) * k for a, b in zip(map(np.float64, corners[i]), map(np.float64, corners[j]))])
            if len(ring) < 3 or max(abs(c[-1] - 1.2) for c in ring) < 1e-4:
                continue
            base = len(corners)
            for c in ring:
                c = list(c)
                height = c[-1] if c[-1] < 1.2 else 1.2 + (c[-1] - 1.2) * 2.8 / 1.92
                if abs(c[1][1] - (1 - height / 4)) < 0.2:
                    c[1] = np.array((c[1][0], 1 - height / 4))
                corners.append(c)
            for n in range(1, len(ring) - 1):
                faces.append([base, base + n, base + n + 1])
                mats.append(m)
    v, uv, normal, day, night = (np.array([c[k] for c in corners]).astype(a.dtype) for k, a in enumerate(arrays))
    return dff.Part(v, np.array(faces), np.array(mats), part.materials, uv, normal, day, night, flags=part.flags)


for thing in room:
    if thing.name == SHELL or thing.name in WALLS:
        thing.parts = [straight_rail(thing, q) for q in thing.parts]

# 3. The back wall of the room comes to the street, because the room does not fit the other way around. The street door is
#    where the wall is free, between the counter and the shelf with ammunition: x 293.75 in the room, x -2.26 in the building.
moved = p.put(room, 180, (293.75, -102.6, FLOOR), (-2.26, -7.33, 0.08))

# 4. Openings for the street door and for the back door in the alley, in the room and in the building. Everything here is in the
#    frame of the building. OPENING: (low, high) through both walls.
#    They start just above the floor of the room, or a strip of the floor would be missing.
#    What you see is 3 cm smaller on each side than the door, so that there is no line of light, also when the door hangs a little open. The door at the street is
#    from -2.998 to -1.498 and 2.523 high, the one in the alley from 2.788 to 4.288 and 2.568 high. The collision is wider, so
#    that the doors can swing.
STREET, ALLEY = ((-2.968, -7.75, 0.1), (-1.528, -7.2, 2.493)), ((2.818, 3.0, 0.1), (4.258, 4.2, 2.538))
CORNER = ((-6.112, 2.3, 0.1), (-4.672, 4.2, 2.538))  # the second exit to the alley, with a door from -6.142 to -4.642
wide = lambda o: ((o[0][0] - 0.08, o[0][1], o[0][2]), (o[1][0] + 0.08, o[1][1], o[1][2] + 0.08))
PORCH = ((-20, 3.42, -1), (20, 9, 9))  # the old entrance of the room, which would stick out at the back
shell = next(t for t in moved if t.name == SHELL)
OLD_PASSAGE = ((-6.6, 2.4, 0.1), (-4.1, 3.5, 3.1))
for low, high in (STREET, ALLEY, CORNER, OLD_PASSAGE, PORCH):
    shell.parts = [cut.part(q, low, high, **p.in_building(shell)) for q in shell.parts]
for low, high in (wide(STREET), wide(ALLEY), wide(CORNER), OLD_PASSAGE, PORCH):
    shell.collision = cut.collision(shell.collision, low, high, **p.in_building(shell))
# The room has another metal door in the corner, its old entrance. It becomes a second exit to the alley. The door moves to the outer
# wall, and a short passage leads to it, in place of the old entrance.
OLD_DOOR = 1533
p.room = moved = [t for t in moved if not (t.number == OLD_DOOR and abs(p.building.local(t.position)[0] + 6.15) < 0.3)]
# The room had a doorway of 1.5 m here already, a little wider than the new opening. Two strips of wall close the difference.
wall = p.room_wall(shell, 1, 2.36, (-6.5, 2.2), (-4.3, 2.55))
paint = ('mp_gun_wall', lambda c: np.stack([0.71 + (c[:, 0] + 6.15) * (0.22 - 0.71) / 1.5, 1.0 + (c[:, 2] - 0.1) * (0.37 - 1.0) / 2.08], 1))
for low, high in ((-6.16, CORNER[0][0]), (CORNER[1][0], -4.64)):
    p.close_wall(shell, (low, 0.08), (high, 2.2), 1, wall, -1, paint)
# The wall of the room has a hole behind the end of the shelf at the back door.
p.close_wall(shell, (4.2, 0.9), (4.75, 1.15), 1, p.room_wall(shell, 1, 3.15, (4.4, 1.3), (6.0, 2.2)), -1, paint)
# Posters and shelves must not hang in front of the doors, or stand in the way.
IN_FRONT = (((-3.1, -7.8, 0.02), (-1.42, -6.4, 2.5)), ((2.7, 2.2, 0.02), (4.38, 4.2, 2.5)))
for thing in moved:
    if thing.name in WALLS:
        for low, high in IN_FRONT:
            thing.parts = [q for q in (cut.without_pieces(q, low, high, **p.in_building(thing)) for q in thing.parts) if len(q.t)]
            thing.collision = thing.collision and cut.collision(thing.collision, low, high, **p.in_building(thing))
for thing in [t for t in moved if t.name not in WALLS and t.name != SHELL]:
    place = p.building.local(thing.position)
    if any((place > low).all() and (place < high).all() for low, high in IN_FRONT):
        p.room.remove(thing)
# The nine lamps are in the shell. They hang 12 cm below the ceiling, and their glow does not go through the roof.
for q in shell.parts:
    q.extension = dff.move_effects(q, lambda points: points - (0, 0, 0.2))
    q.extension = dff.hide_glow_behind_walls(q)
for thing in moved:
    if thing in p.room and (thing.name == SHELL or thing.name in WALLS):
        p.model(thing)

building = p.building
# The floor of that dark space runs through the floor of the room.
DARK_FLOOR = ((-3.65, -7.2, -0.05), (-0.75, -4.5, 0.2))
parts = []
for q in building.parts:
    # The dark space behind the street door and the painted back door are not needed any more.
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('black64', 'alleydoor3')])
    for low, high in (STREET, ALLEY, CORNER, DARK_FLOOR):
        q = cut.part(q, (low[0], low[1], min(low[2], 0.0)), high)
    parts.append(q)
# The frame goes from the wall of the building exactly to the wall of the room. A gap of a few centimetres is visible in the game.
SILL = 0.075  # just below the floor of the room
# Where the outer walls are at the doors, measured. The frames end exactly there, and the doors are just behind that.
OUT = {'street': p.room_wall(p.original, 1, -7.57, (-5, 0.3), (0.5, 2.4)), 'alley': p.room_wall(p.original, 1, 3.9, (1.5, 0.3), (2.7, 2.4)),
       'corner': p.room_wall(p.original, 1, 3.9, (-6.9, 0.3), (-6.2, 2.4))}
BRICKS = 0.3  # the bricks on the wall repeat 0.3 times per metre
inner = p.room_wall(shell, 1, -7.33, (-4, 0.3), (-0.5, 2.4)), p.room_wall(shell, 1, 3.2, (1.3, 0.3), (7.6, 2.4)), p.room_wall(shell, 1, 2.36, (-6.5, 0.3), (-4.3, 2.4))
parts.append(cut.frame((STREET[0][0], OUT['street'], SILL), (STREET[1][0], inner[0], STREET[1][2]), 1, 'newall10', uv=BRICKS))
parts.append(cut.frame((ALLEY[0][0], inner[1], SILL), (ALLEY[1][0], OUT['alley'], ALLEY[1][2]), 1, 'newall10', uv=BRICKS))
parts.append(cut.frame((CORNER[0][0], inner[2], SILL), (CORNER[1][0], OUT['corner'], CORNER[1][2]), 1, 'newall10', uv=BRICKS))
# The collision of a building is often solid. Take out the room as well as the doors.
solid = building.collision
for low, high in (wide(STREET), wide(ALLEY), wide(CORNER), ((-7.05, -7.4, 0.04), (7.8, 3.45, 3.2))):
    solid = cut.collision(solid, (low[0], low[1], 0.04), high)
# The sides, the top and the floor of the passages are solid too, or people step into the space between the two walls.
for (low, high), start, end in ((STREET, None, None), (ALLEY, inner[1], OUT['alley']), (CORNER, inner[2], OUT['corner'])):
    if start is not None:
        side = cut.frame((low[0] - 0.11, start, SILL), (high[0] + 0.11, end, high[2] + 0.08), 1, 'newall10')
        solid.add_faces(side.v, side.t, int(solid.mat[0]))
p.change_building(parts, solid)
p.add(1533, (2.78, OUT['alley'] - 0.10, 0.06))  # metal doors that open
p.add(1533, (-6.15, OUT['corner'] - 0.10, 0.06))

# 5. The teleport goes, and Open San Andreas runs the shop in the new room.
p.remove_door('AMMUN3', -2093.51, -2464.79)
low, high = p.box()
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))
p.ini = '''[Zone.AmmuAngelPine]
Interior=AMMUN3
Area=6
Shop=AMMUN3
Box=%s
%s
Virtual=AMUNAT
Aware=INTMAN
Preview1=179, 290.242,-111.69,1000.538, 0
Preview1Anim=WEAPONS, SHP_TRAY_POSE

[Indoor.AmmuAngelPine]
Box=%s
Name=AMMUN3
Audio=ammun3
Sky=4
''' % (box, p.zone_numbers, box)

# Boxes of cartridges on the empty shelves of the three glass cabinets at the left wall, and the two wires that hold the neon word.
for archive, name in (('cj_ammun_extra', 'cj_bulletbox2'), ('cj_ammun_extra', 'cj_bulletbox2b'), ('gen_munation', 'mp_gun_shutter')):
    p.texture(name, like=(archive, name))
stock = sets.Set(p, 'cabinet stock', (0, 0, 0), 270, 3)  # turned like this, a set has the coordinates of the building
for i, y0 in enumerate((-6.94, -5.93, -4.93)):
    for j, z in enumerate((0.32, 0.56, 0.78)):
        for k in range(2 + (i + j) % 2):
            y = y0 + 0.08 + 0.29 * k + 0.05 * ((i + k) % 2)
            stock.mesh.box((-6.78, y, z), (-6.52, y + 0.2, z + 0.09 + 0.03 * ((j + k) % 2)),
                           'cj_bulletbox2' if (i + j + k) % 3 else 'cj_bulletbox2b', fit=True, skip='z')
for y in (-2.42, -1.38):
    stock.mesh.rod((5.73, y, 2.72), (5.73, y, 2.96), 0.006, sets.STEEL, (20, 20, 20), sides=4, caps=False)
stock.mesh.make()

# The back of the roller shutter, on the wall in the alley.
shutter, y = flat.Model(p), OUT['alley']
shutter.rect(1, y + 0.03, (-3.65, 0.9), (1.21, 2.59), 1, 'mp_gun_shutter', fit=True)
for low, high in (((-3.75, 0.86), (-3.65, 2.69)), ((1.21, 0.86), (1.31, 2.69)), ((-3.65, 2.59), (1.21, 2.69)), ((-3.65, 0.86), (1.21, 0.9))):
    shutter.box((low[0], y, low[1]), (high[0], y + 0.06, high[1]), 'mp_gun_shutter', light=(110, 90), solid=False)
shutter.make('ar_ammuashut').outside = True

# 6. What must work.
p.street = p.world((-2.26, -9.5, 0.6))[0]
p.opening((STREET[0][0], OUT['street'], SILL), (STREET[1][0], inner[0], STREET[1][2]))
p.opening((ALLEY[0][0], inner[1], SILL), (ALLEY[1][0], OUT['alley'], ALLEY[1][2]))
p.opening((CORNER[0][0], inner[2], SILL), (CORNER[1][0], OUT['corner'], CORNER[1][2]))
p.goals = {'inside the street door': p.move_point((293.75, -104, 1001)), 'in front of the seller': p.move_point((290.24, -108, 1001)),
           'corner with the boots': p.move_point((285.2, -107.7, 1001)),
           'back door': p.world((3.5, 2.6, 0.6))[0], 'alley behind the back door': p.world((3.5, 5.0, 0.6))[0]}
EYES = [p.move_point(q) for q in ((291, -107.8, 1002.1), (296.5, -105, 1002.1), (286, -107.8, 1002.1), (296.5, -110.5, 1002.1), (287.9, -111.2, 1002.1), (293.75, -104.0, 1002.1), (296.6, -110.8, 1002.0))]
DOORS = ('gen_doorshop3', 'gen_doorext12')

# Customers. In the closed room of the game, Busy Pedestrians has people here. In a walk-in room, OSA sends in people from the street.
# The seller belongs to the shop script, so there is no clerk. Nodes are in the frame of the building.
NODES = [(-2.26, -8.9), (-2.26, -7.2), (-2.26, -5.95), (-4.8, -5.9), (-4.8, -2.1), (1.2, -2.1), (6.3, -2.0), (6.3, -5.9), (6.2, 0.8), (-4.6, 1.5), (2.5, -5.9), (-1.5, -2.1)]
LINKS = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 12), (12, 6), (6, 7), (8, 11), (11, 3), (7, 9), (5, 10)]
SPOTS = [(4, (-1, 0)), (5, (-1, 0)), (10, (0, 1)), (12, (0, 1)), (6, (0, 1)), (9, (1, 0)), (8, (1, 0)), (11, (0, -1))]
EXITS = [(-15, -10.2), (15, -10.2)]


def heading(d):
    return math.degrees(math.atan2(*(np.array([*d, 0]) @ p.building.rows)[:2] * (-1, 1))) % 360


def customers():
    at = lambda xy: '%.2f,%.2f,%.2f' % tuple(p.world((*xy, 1.1))[0])
    lines = ['[Shop.AmmuAngelPine]', 'Center=' + at((0, -2)), 'PickRadius=30', 'Max=3', 'Interval=12,35', 'Outside=1']
    lines += ['Exit%d=%s' % (i + 1, at(x)) for i, x in enumerate(EXITS)] + ['Node%d=%s' % (i + 1, at(x)) for i, x in enumerate(NODES)]
    lines += ['Links=' + ','.join('%d-%d' % x for x in LINKS)] + ['Spot%d=%d, %.0f' % (i + 1, n, heading(d)) for i, (n, d) in enumerate(SPOTS)]
    return '\n'.join(lines) + '\n'


p.ini += '\n' + customers()
# Two people who are inside already when CJ arrives: one looks at the boots, one thinks about the guns.
INSIDE = [(133, (6.6, -3.0), (1, 0), 'COP_AMBIENT, Coplook_think'), (161, (-1.9, -1.5), (0, 1), 'COP_AMBIENT, Coplook_loop')]
p.ini += '\n[Crowd.AmmuAngelPine]\nCenter=%.2f,%.2f,%.2f\n' % tuple(p.world((0, -2, 1.1))[0]) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *p.world((*at, 0.1))[0], heading(d), i + 1, anim) for i, (model, at, d, anim) in enumerate(INSIDE))
p.swap_door('gen_doorshop3')  # people look into the shop through a glass door

# The mission Puncture Wounds films the alley from inside this building.
p.mission_camera((-2106.0, -2465.7, 30.8))
p.explain('at -2108.0, -2464.2, 29.6', 'the same mission puts something there, on the ground just outside the back wall, which is the same as before')


if __name__ == '__main__':
    problems = p.check(EYES, DOORS)
    print('\n'.join(problems) or 'every check passed')
    print(p.save(), 'zone:', p.zone_numbers.replace('\n', ' '))
    from PIL import Image
    views = [
        scene.picture(p.things(), p.world((-6, -17, 2.2))[0], p.world((-1, -4, 1.5))[0], (800, 500)),
        scene.picture(p.things(), p.world((3.5, 13.0, 2.6))[0], p.world((-1.5, 3, 1.2))[0], (800, 500)),
        scene.picture(p.things(), p.move_point((291.5, -110.3, 1002.2)), p.move_point((293.6, -102.6, 1001.8)), (800, 500)),
        scene.picture(p.things(), p.move_point((296.5, -104.5, 1002.2)), p.move_point((288, -112, 1001.6)), (800, 500)),
        scene.picture([t for t in p.things() if t.name not in DOORS], p.world((2.2, 1.6, 1.7))[0], p.world((4.0, 3.6, 1.2))[0], (800, 500)),
        scene.picture(p.things(), p.world((-3.4, -1.0, 1.7))[0], p.world((-5.6, 3.5, 1.2))[0], (800, 500)),
        scene.picture(p.things(), p.world((0, -1.8, 24))[0], p.world((0, -1.7, 0))[0], (800, 500), 60, cut=p.building.position[2] + 2.9),
        scene.picture(p.things(), p.world((0, -1.8, 24))[0], p.world((0, -1.7, 0))[0], (800, 500), 60, cut=p.building.position[2] + 1.3, collision=True)]
    sheet = Image.new('RGB', (1600, 2000))
    for i, v in enumerate(views):
        sheet.paste(v, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(p.save(), 'views.png'))
