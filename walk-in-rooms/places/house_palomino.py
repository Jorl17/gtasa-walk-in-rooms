"""The house that the player can buy in Palomino Creek, as a house that people walk into.

A parlour behind the front door, one long room for eating and cooking in the wing at the back, a bedroom with the wardrobe, and a
bathroom. The windows and doors are those of the outside of the building. A door in the parlour leads down some steps into the garage of
the game, where the player keeps his cars."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import checks
import col
import cut
import dff
import looks
import pictures
import saving
import scene
import sets
import stairs
import txd
from place import Place

HERE = os.path.dirname(os.path.abspath(__file__))
p = Place('HousePalomino', 'sw_bigburbsave', (2234, 170), 18140)
building = p.building

# All positions are in the frame of the building, which is not turned: x is east, y is north.
FLOOR, CEILING = -1.66, 1.04
H = CEILING - FLOOR
# Inner faces of the outer walls, 0.12 m inside the outside of the building.
SOUTH, EAST, NORTH, WEST = -1.61, 5.92, 15.15, -6.68
WING_EAST = 1.19
GARAGE_SKIN, GARAGE_WALL = 0.73, 0.85  # the wall to the garage: its face in the garage and its face in the parlour
BACK_OF_GARAGE = 5.98  # the wing side of the wall behind the garage
# The parlour and the wing meet only at a corner, so the passage between them takes the back right corner of the garage, 1.08 x 2.1 m.
# It is 1.5 m wide at its narrowest. Two cars of 2.6 x 6 m still fit in the garage beside each other.
NOTCH_X, NOTCH_Y = -0.35, 3.75  # the faces of the notch that the passage sees
NOOK = 1.29  # the wall of the wing is this thin beside the passage
PARLOUR_NORTH = 5.26
BEDROOM_EAST = (-2.46, -2.36)  # the wall between the bedroom and the long room
BATH_SOUTH, BATH_EAST = (10.5, 10.6), (-5.17, -5.07)
GARAGE_DOOR, BEDROOM_DOOR, BATH_DOOR = (1.6, 2.49), (6.2, 8.04), (-6.52, -5.63)
DOOR_HIGH = 2.07

# ---- textures of the game, from its other rooms
for archive, names in {
        'contachou1_lae2': ('mp_apt1_woodpanel', 'ah_whtcorn', 'wallpaper_int_smoke_1'),
        'genintint711_1': ('cj_white_wall2',), 'svcunthoose': ('ah_fitlhskirting',), 'savesfmid': ('ah_pnwainscot',),
        'sfhsmedium1': ('ah_wpaper1',), 'labigsave': ('ah_flroortile2',),
        'ab_mafiasuitea': ('wood02s', 'wallpapkb2'), 'estate2': ('man_parquet', 'mp_bobbie_carpet'),
        'bigsfsave': ('ah_flroortile9', 'ah_wpaper7'), 'osa_ec_rooms': ('ah_bigwoodthing',), 'lahss2aint2': ('hs2_curt3',),
        'cuntcuts': ('ah_pinkcurtain',), 'kit3hghg': ('ah_greencurtain',), 'carls_kit2': ('curtain_sinkb',),
        'cj_furniture': ('cj_wood5',), 'dr_gsnew': ('mp_gs_kitchwall',)}.items():
    for name in names:
        p.texture(name, like=(archive, name))

# The window texture of the building, with the glass made see-through. The frames stay as they are.
image = np.array(txd.image(building.archive, 'sw_wind10', 512))
image[..., 3] = 255
for x0, x1 in ((27, 84), (96, 153), (164, 221), (289, 346), (357, 414), (426, 483)):
    for y0, y1 in ((58, 175), (195, 315), (334, 455)):
        image[y0:y1, x0:x1, 3] = 55
p.texture('ar_palwind', Image.fromarray(image, 'RGBA'), plain=True)


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def aged(picture, seed=1):
    noise = np.random.default_rng(seed).normal(0, 6, (picture.size[1], picture.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(picture) + noise, 0, 255).astype(np.uint8))


def photo(name, eye, target, size, radius, old):
    """A photo taken in the game, drawn once and kept, because it takes a while."""
    path = os.path.join(HERE, '..', 'out', 'HousePalomino', name + '.png')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pictures.photo(eye, target, size, radius=radius, fov=62, old=old).save(path)
    return Image.open(path).convert('RGB')


def clock_face():
    face = Image.new('RGB', (128, 128), (60, 36, 22))
    d = ImageDraw.Draw(face)
    d.ellipse((6, 6, 121, 121), fill=(232, 222, 192), outline=(150, 120, 60), width=5)
    for hour, text in ((12, 'XII'), (3, 'III'), (6, 'VI'), (9, 'IX')):
        a = math.radians(hour * 30)
        d.text((64 + 42 * math.sin(a), 64 - 42 * math.cos(a)), text, font=font('timesbd', 17), fill=(40, 28, 16), anchor='mm')
    for hour in (1, 2, 4, 5, 7, 8, 10, 11):
        a = math.radians(hour * 30)
        x, y = 64 + 44 * math.sin(a), 64 - 44 * math.cos(a)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(40, 28, 16))
    d.line((64, 64, 38, 49), fill=(20, 14, 8), width=5)
    d.line((64, 64, 88, 36), fill=(20, 14, 8), width=3)
    d.ellipse((59, 59, 69, 69), fill=(150, 120, 60))
    return face


p.texture('ar_pclock', clock_face())

# ---- walls, floors and ceilings: one set whose frame is that of the building, with z from the floor
shell = sets.Set(p, 'shell', (0, 0, FLOOR), -90, 1)
mesh = shell.mesh

# room -> (wainscot, wallpaper, size of one repeat of the wallpaper in metres)
STYLES = {'parlour': ('ah_pnwainscot', 'wallpaper_int_smoke_1', 0.8), 'dining': ('ah_pnwainscot', 'ah_wpaper1', 1.0),
          'bedroom': (None, 'ah_wpaper7', 1.1), 'bath': (None, 'wallpapkb2', 1.2)}


def strip(axis, at, facing, a, b, z0, z1, texture, tile, v_low, v_high):
    """One rectangle of a wall that is thin along `axis`, from a to b along the other axis."""
    if b - a < 0.005 or z1 - z0 < 0.005:
        return
    q = [(a, z0), (b, z0), (b, z1), (a, z1)]
    points = [(at, s, z) if axis == 0 else (s, at, z) for s, z in q]
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    # to the right of someone who looks at the face
    right = -facing if axis == 1 else facing
    uv = [(right * s / tile, v_low if z == z0 else v_high) for s, z in q]
    mesh.face(points, normal, texture, uv=np.array(uv, float))


def side(axis, at, facing, a, b, room, holes):
    """The face of a wall that one room sees: skirting, wainscot, wallpaper and the board under the ceiling."""
    wainscot, paper, size = STYLES[room]
    layers = [(0.0, 0.1, 'ah_fitlhskirting', 0.6, 1.0, 0.0)]
    low = 0.1
    if wainscot:
        layers.append((0.1, 0.74, wainscot, 0.62, 1.0, 0.0))
        low = 0.74
    if room == 'bath':
        layers.append((0.1, 1.2, 'ah_flroortile2', 0.6, 1.2 / 0.6, 0.1 / 0.6))
        low = 1.2
    layers.append((low, H - 0.1, paper, size, -low / size, -(H - 0.1) / size))
    layers.append((H - 0.1, H, 'ah_whtcorn', 0.6, 1.0, 0.0))
    stops = sorted({a, b} | {x for h in holes for x in h[:2] if a < x < b})
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for z0, z1, texture, tile, v0, v1 in layers:
            v = lambda z, z0=z0, z1=z1, v0=v0, v1=v1: v0 + (v1 - v0) * (z - z0) / (z1 - z0)
            for c, d in ([(z0, z1)] if not hole else [(z0, min(z1, hole[2])), (max(z0, hole[3]), z1)]):
                strip(axis, at, facing, s, e, c, d, texture, tile, v(c), v(d))


def wall(axis, c0, c1, a, b, low_room=None, high_room=None, holes=(), doorways=()):
    """A wall that is thin along `axis`, from c0 to c1, and runs from a to b along the other axis. low_room is the room on the c0
    side and high_room on the c1 side. holes: (from, to, from z, to z) for windows and outer doors, which have their own frames.
    doorways: (from, to, height) between two rooms, which get wooden jambs."""
    cuts = list(holes) + [(s, e, 0.0, top) for s, e, top in doorways]
    if low_room:
        side(axis, c0, -1, a, b, low_room, cuts)
    if high_room:
        side(axis, c1, 1, a, b, high_room, cuts)

    def box(s, e, z0, z1):
        if e - s > 0.005 and z1 - z0 > 0.005:
            mesh.solid((c0, s, z0) if axis == 0 else (s, c0, z0), (c1, e, z1) if axis == 0 else (e, c1, z1))
    stops = sorted({a, b} | {x for h in cuts for x in h[:2] if a < x < b})
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in cuts if h[0] < (s + e) / 2 < h[1]), None)
        if hole:
            box(s, e, 0, hole[2])
            box(s, e, hole[3], H)
        else:
            box(s, e, 0, H)
    for s, e, top in doorways:
        for value, facing in ((s, 1), (e, -1)):
            strip(1 - axis, value, facing, c0, c1, 0, top, 'cj_wood5', 0.6, 0, top / 0.6)
        head = [(c0, s, top), (c1, s, top), (c1, e, top), (c0, e, top)]
        mesh.face([q if axis == 0 else (q[1], q[0], q[2]) for q in head], (0, 0, -1), 'cj_wood5')
        # a wooden casing on both sides
        for out0, out1 in ((c0 - 0.015, c0), (c1, c1 + 0.015)):
            for s0, s1, z0, z1 in ((s - 0.06, s, 0, top + 0.06), (e, e + 0.06, 0, top + 0.06), (s, e, top, top + 0.06)):
                low = (out0, s0, z0) if axis == 0 else (s0, out0, z0)
                high = (out1, s1, z1) if axis == 0 else (s1, out1, z1)
                mesh.box(low, high, 'cj_wood5')


WINDOW_Z = (0.74, 1.97)  # the sill and the top of every window over the floor
window_hole = lambda s, e: (s, e, *WINDOW_Z)
FRONT_DOOR, BACK_DOOR = (1.825, 3.27), (11.115, 12.005)
FRONT_TOP, BACK_TOP = 2.44, DOOR_HIGH

# parlour
wall(1, SOUTH - 0.12, SOUTH, GARAGE_WALL, EAST, high_room='parlour',
     holes=[(*FRONT_DOOR, 0, FRONT_TOP), window_hole(3.6, 5.48)])
wall(0, EAST, EAST + 0.12, SOUTH, PARLOUR_NORTH, 'parlour', holes=[window_hole(0.79, 2.77)])
wall(1, PARLOUR_NORTH, 5.27, NOOK, EAST, 'parlour')
wall(0, GARAGE_SKIN, GARAGE_WALL, SOUTH, NOTCH_Y, high_room='parlour', doorways=[(*GARAGE_DOOR, DOOR_HIGH)])
# the passage
wall(1, NOTCH_Y - 0.01, NOTCH_Y, NOTCH_X - 0.01, GARAGE_WALL, high_room='parlour')
wall(0, NOTCH_X - 0.01, NOTCH_X, NOTCH_Y, BACK_OF_GARAGE, high_room='parlour')
wall(0, NOOK, NOOK + 0.02, PARLOUR_NORTH, BACK_OF_GARAGE, 'parlour')
side(1, BACK_OF_GARAGE, -1, WING_EAST, NOOK, 'parlour', [])
# the long room in the wing
wall(1, BACK_OF_GARAGE - 0.12, BACK_OF_GARAGE, BEDROOM_EAST[1], NOTCH_X, high_room='dining')
wall(0, WING_EAST, WING_EAST + 0.12, BACK_OF_GARAGE, NORTH, 'dining',
     holes=[window_hole(6.87, 8.85), (*BACK_DOOR, 0, BACK_TOP), window_hole(12.56, 14.44)])
wall(1, NORTH, NORTH + 0.12, BEDROOM_EAST[1], WING_EAST, 'dining', holes=[window_hole(-2.21, -1.36)])
wall(0, *BEDROOM_EAST, BACK_OF_GARAGE, NORTH, 'bedroom', 'dining', doorways=[(*BEDROOM_DOOR, DOOR_HIGH)])
# the bedroom, with the wardrobe at its north end
wall(1, BACK_OF_GARAGE - 0.12, BACK_OF_GARAGE, WEST, BEDROOM_EAST[0], high_room='bedroom')
wall(0, WEST - 0.12, WEST, BACK_OF_GARAGE, BATH_SOUTH[0], high_room='bedroom', holes=[window_hole(8.36, 9.23)])
wall(1, NORTH, NORTH + 0.12, BATH_EAST[1], BEDROOM_EAST[0], 'bedroom', holes=[window_hole(-4.25, -3.4)])
# the bathroom
wall(1, *BATH_SOUTH, WEST, BATH_EAST[1], 'bedroom', 'bath', doorways=[(*BATH_DOOR, DOOR_HIGH)])
wall(0, *BATH_EAST, BATH_SOUTH[1], NORTH, 'bath', 'bedroom')
side(0, BATH_EAST[1], 1, *BATH_SOUTH, 'bedroom', [])
wall(0, WEST - 0.12, WEST, BATH_SOUTH[1], NORTH, high_room='bath', holes=[window_hole(11.69, 13.67)])
wall(1, NORTH, NORTH + 0.12, WEST, BATH_EAST[0], 'bath')

KITCHEN = 9.3  # where the parquet ends and the tiles begin
FLOORS = (('wood02s', 1.2, (GARAGE_WALL, SOUTH, EAST, PARLOUR_NORTH)), ('wood02s', 1.2, (NOTCH_X, NOTCH_Y, GARAGE_WALL, PARLOUR_NORTH)),
          ('wood02s', 1.2, (NOTCH_X, PARLOUR_NORTH, NOOK, BACK_OF_GARAGE)),
          ('man_parquet', 1.0, (BEDROOM_EAST[1], BACK_OF_GARAGE, WING_EAST, KITCHEN)),
          ('ah_flroortile9', 0.6, (BEDROOM_EAST[1], KITCHEN, WING_EAST, NORTH)),
          ('mp_bobbie_carpet', 1.0, (WEST, BACK_OF_GARAGE, BEDROOM_EAST[0], BATH_SOUTH[0])),
          ('mp_bobbie_carpet', 1.0, (BATH_EAST[1], BATH_SOUTH[0], BEDROOM_EAST[0], NORTH)),
          ('ah_flroortile9', 0.6, (WEST, BATH_SOUTH[1], BATH_EAST[0], NORTH)))
# the floor in the doorways, in the thickness of the walls
SILLS = ((BEDROOM_EAST[0], BEDROOM_DOOR[0], BEDROOM_EAST[1], BEDROOM_DOOR[1]), (BATH_DOOR[0], BATH_SOUTH[0], BATH_DOOR[1], BATH_SOUTH[1]),
         (GARAGE_SKIN, GARAGE_DOOR[0], GARAGE_WALL, GARAGE_DOOR[1]))


def flat(x0, y0, x1, y1, z, texture, tile, up):
    nx, ny = max(1, round((x1 - x0) / 1.8)), max(1, round((y1 - y0) / 1.8))
    for i in range(nx):
        for j in range(ny):
            a, b = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            c, d = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
            mesh.face([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], (0, 0, up), texture, tile=tile)


for texture, tile, area in FLOORS:
    flat(*area, 0.0, texture, tile, 1)
    flat(*area, H, 'cj_white_wall2', 2.0, -1)
    mesh.solid((area[0], area[1], -0.1), (area[2], area[3], 0.0))
    mesh.solid((area[0], area[1], H), (area[2], area[3], H + 0.04))
for area in SILLS:
    flat(*area, 0.0, 'cj_wood5', 0.6, 1)
    mesh.solid((area[0], area[1], -0.1), (area[2], area[3], 0.0))

# the floor in the thickness of the outer walls, under the doors to the outside
mesh.solid((1.79, -1.75, -0.1), (3.31, SOUTH, 0.0))
mesh.solid((WING_EAST, 11.02, -0.1), (1.33, 12.10, 0.0))


# What the garage gets: the back of the passage and the wooden steps to the parlour, in the light of the garage walls.
GARAGE_FLOOR, GARAGE_TOP = -2.34 - FLOOR, 0.97 - FLOOR
low_x, low_y, high_y = NOTCH_X - 0.01, NOTCH_Y - 0.01, BACK_OF_GARAGE - 0.12
p.texture('conc_wall2_128h', like=(building.archive, 'conc_wall2_128h'))
skin = building.parts[0]
garage = np.array([(skin.v[i], skin.day[i][:3]) for k in range(len(skin.t)) if skin.texture(k) == 'conc_wall2_128h' for i in skin.t[k]
                   if (skin.v[i] < (0.75, 5.9, 1.0)).all() and skin.v[i][0] > -6.5 and skin.v[i][1] > -1.6], float)


def in_garage(corners, normal, texture='conc_wall2_128h', tile=2.0, bright=1.0):
    mesh.face(corners, normal, texture, tile=tile)
    for n in range(-4, 0):
        away = np.linalg.norm(garage[:, 0] - np.add(mesh.v[n], (0, 0, FLOOR)), axis=1)
        weight = 1 / (away + 0.05) ** 2
        mesh.light[n] = bright * (weight @ garage[:, 1]) / weight.sum() / 255


for corners, normal in ((((low_x, low_y), (low_x, high_y)), (-1, 0, 0)), (((low_x, low_y), (GARAGE_SKIN, low_y)), (0, -1, 0))):
    a, b = corners
    in_garage([(*a, GARAGE_FLOOR), (*b, GARAGE_FLOOR), (*b, GARAGE_TOP), (*a, GARAGE_TOP)], normal)

# Three steps, and the threshold of the door is the fourth. They are close to the wall, so that two cars fit beside them.
STEPS, TREAD, RISE = 4, 0.25, -GARAGE_FLOOR / 4
STEP_Y = (GARAGE_DOOR[0] - 0.15, GARAGE_DOOR[1] + 0.15)
for i in range(1, STEPS):
    x0, x1, high = GARAGE_SKIN - TREAD * i, GARAGE_SKIN - TREAD * (i - 1), -RISE * i
    y0, y1 = STEP_Y
    in_garage([(x0, y0, high), (x1, y0, high), (x1, y1, high), (x0, y1, high)], (0, 0, 1), 'cj_wood5', 0.6, 2.2)
    in_garage([(x0, y0, high - RISE), (x0, y1, high - RISE), (x0, y1, high), (x0, y0, high)], (-1, 0, 0), 'cj_wood5', 0.6, 1.5)
    for y, facing in ((y0, -1), (y1, 1)):
        in_garage([(x0, y, GARAGE_FLOOR), (x1, y, GARAGE_FLOOR), (x1, y, high), (x0, y, high)], (0, facing, 0), 'cj_wood5', 0.6, 1.5)
    mesh.solid((x0, y0, GARAGE_FLOOR), (x1, y1, high))
stairs.add(p, (GARAGE_SKIN - TREAD * (STEPS - 1), sum(STEP_Y) / 2, FLOOR + GARAGE_FLOOR), (GARAGE_SKIN, sum(STEP_Y) / 2, FLOOR),
           STEP_Y[1] - STEP_Y[0], STEPS)
# solid below the floor of the house as well, where the walls above do not reach
mesh.solid((low_x, low_y, GARAGE_FLOOR), (GARAGE_SKIN, NOTCH_Y, -0.1))
mesh.solid((low_x, NOTCH_Y, GARAGE_FLOOR), (NOTCH_X, high_y, -0.1))

# The doors of the building were painted a little larger than ours. Siding closes what is left of them.
p.texture('tanboard1', like=(building.archive, 'tanboard1'))
outside = [(q, k) for k in range(len(skin.t)) if skin.texture(k) == 'tanboard1' for q in [skin.v[skin.t[k]]]]


def siding(axis, at, a, b, z0, z1, u, v):
    """A rectangle of siding on an outer face of the building, with the boards and the baked light of the wall around it.
    u, v: how the building lays its texture on that face, as (scale, shift) along the face and upwards."""
    if b - a < 0.005:
        return
    corners = [(a, z0), (b, z0), (b, z1), (a, z1)]
    points = [(at, c, z) if axis == 0 else (c, at, z) for c, z in corners]
    normal = (1, 0, 0) if axis == 0 else (0, -1, 0)
    mesh.face(points, normal, 'tanboard1', uv=np.array([(u[0] * c + u[1], v[0] * (z + FLOOR) + v[1]) for c, z in corners]))
    near = np.array([(skin.v[i], skin.day[i][:3]) for q, k in outside for i in skin.t[k]
                     if np.ptp(q[:, axis]) < 0.01 and abs(q[0, axis] - at) < 0.01], float)
    for n in range(-4, 0):
        x, y, z = mesh.v[n]
        away = np.linalg.norm(near[:, 0] - (x, y, z + FLOOR), axis=1)
        weight = 1 / (away + 0.05) ** 2
        mesh.light[n] = weight @ near[:, 1] / weight.sum() / 255


for x0, x1, z0 in ((1.79, FRONT_DOOR[0], 0), (FRONT_DOOR[1], 3.31, 0), (*FRONT_DOOR, FRONT_TOP)):
    siding(1, -1.73, x0, x1, z0, 2.51, (0.211, -0.276), (-0.354, -3.588))
for y0, y1 in ((11.02, BACK_DOOR[0]), (BACK_DOOR[1], 12.10)):
    siding(0, 1.31, y0, y1, 0, BACK_TOP, (0.294, 0.511), (-0.444, -3.817))
mesh.make()

# ---- windows with drapes. Their glass is that of the building, below.
for at, facing, width, drapes, cloth in (
        ((4.54, SOUTH), 90, 1.88, 'open', 'hs2_curt3'), ((EAST, 1.78), 180, 1.98, 'open', 'hs2_curt3'),
        ((WING_EAST, 7.86), 180, 1.98, 'open', 'ah_greencurtain'), ((WING_EAST, 13.5), 180, 1.88, 'open', 'curtain_sinkb'),
        ((-3.825, NORTH), 270, 0.85, 'blind', None), ((-1.785, NORTH), 270, 0.85, 'blind', None),
        ((WEST, 12.68), 0, 1.98, 'blind', None), ((WEST, 8.795), 0, 0.87, 'open', 'ah_pinkcurtain')):
    sets.window(p, (*at, FLOOR), facing, width=width, sill=WINDOW_Z[0], height=WINDOW_Z[1] - WINDOW_Z[0], wall=0.12, panes=1,
                glass=False, drapes=drapes, cloth=cloth or 'ah_curtains1', seed=int(at[1] * 7))


# ---- furniture of the game
def turn(degrees):
    a = math.radians(degrees)
    return np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))


def stand(number, x, y, degrees=0, z=0.0, middle=True):
    """A model of the game, turned counter-clockwise. (x, y) is the middle of its outline and z its underside over the floor.
    Sofas have their front at -y, but not all chairs: see SETS.md."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), turn(degrees) @ building.rows, number=number)
    at = np.array((x, y, FLOOR + z), float)
    if middle:
        v = np.vstack([q.v for q in thing.parts]) @ turn(degrees)
        at -= (*((v.min(0) + v.max(0))[:2] / 2), v.min(0)[2])
    thing.position = p.world(at)[0]
    p.room.append(thing)
    return thing


# parlour
stand(1760, 4.25, 4.73, 0)                  # floral couch against the north wall
stand(1735, 5.28, 3.45, -72)                # her wing chair
stand(2096, 5.05, -0.7, -135)               # rocking chair by the front window
stand(2023, 2.75, 4.85)                      # standing lamp
stand(2253, 5.55, -1.22)                    # flowers in the corner
stand(1429, 5.52, 0.2, -110, 0.5)           # old television on its own stand
# the long room: a sideboard at the west wall, a chair by the south window, and the table by the north window
for y in (9.2, 9.98):
    stand(2328, BEDROOM_EAST[1] + 0.42, y, 90)
stand(14705, BEDROOM_EAST[1] + 0.35, 9.1, 0, 0.75)
stand(2249, BEDROOM_EAST[1] + 0.35, 10.05, 90, 0.75)
stand(1735, 0.62, 9.75, -60)
stand(2116, 0.6, 13.45, 90)
for x, y, degrees in ((-0.15, 12.95, 180), (-0.15, 13.95, 180), (0.6, 14.72, 90)):  # the front of this chair is at its -x
    stand(2079, x, y, degrees)
stand(2822, 0.6, 13.3, 0, 0.79)
# bedroom
stand(1700, -5.62, BACK_OF_GARAGE + 1.27, 180)
stand(2328, -4.2, BACK_OF_GARAGE + 0.42, 180)
# bathroom
stand(2526, -6.12, 14.05, -90)               # bath tub along the west wall

# ---- kitchen and bathroom
sets.kitchen(p, (BEDROOM_EAST[1], 12.8, FLOOR), 0, units=('sink',), style='green', splash='mp_gs_kitchwall', wall_shelf=False,
             things=0, seed=5)
sets.bathroom(p, (BATH_EAST[0], 12.4, FLOOR), 180, width=1.8, mirror='cabinet', tiles=None, towel=(215, 140, 150), seed=2)
middle = (BATH_EAST[1] + BEDROOM_EAST[0]) / 2
corner = sets.changing_corner(p, (middle, NORTH, FLOOR), 270, width=BEDROOM_EAST[0] - BATH_EAST[1], height=H, wall='mp_apt1_woodpanel',
                              floor=(-1.3, 1.3, 3.2), seed=3)

# ---- small things of our own
things = sets.Set(p, 'small things', (0, 0, FLOOR), -90, 4)
m = things.mesh
DARK_WOOD = (150, 105, 80)


def table(x0, y0, x1, y1, high):
    m.box((x0, y0, high - 0.05), (x1, y1, high), 'cj_wood5')
    for x in (x0 + 0.05, x1 - 0.11):
        for y in (y0 + 0.05, y1 - 0.11):
            m.box((x, y, 0), (x + 0.06, y + 0.06, high - 0.05), 'cj_wood5', skip='zZ')
    m.solid((x0, y0, 0), (x1, y1, high))


def rug(x0, y0, x1, y1, z=0.012):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1), 'ah_bigwoodthing', fit=True)


m.rod((-4.2, 6.4, 0.75), (-4.2, 6.4, 0.78), 0.08, colour=(190, 150, 80))
m.rod((-4.2, 6.4, 0.78), (-4.2, 6.4, 1.02), 0.012, colour=(190, 150, 80))
m.rod((-4.2, 6.4, 0.98), (-4.2, 6.4, 1.18), 0.15, 'kb_lightshade', (245, 190, 190), sides=10, caps=False, end_radius=0.09, inside=True)
# her white fridge and cooker, against the west wall of the kitchen, with x from that wall
BACK = BEDROOM_EAST[1]
ENAMEL, CHROME, BLACK = (244, 243, 236), (185, 188, 192), (38, 38, 42)


def white(low, high, colour=ENAMEL, solid=False):
    m.box(np.add(low, (BACK, 0, 0)), np.add(high, (BACK, 0, 0)), 'cj_white_wall2', colour=colour, tile=3.0, solid=solid)


# the fridge: a body with a rounded top, one door and a long handle
white((0.02, 11.27, 0.05), (0.62, 12.05, 1.55), solid=True)
white((0.02, 11.31, 1.55), (0.6, 12.01, 1.62))
white((0.62, 11.28, 0.14), (0.67, 12.04, 1.53))
white((0.67, 11.93, 0.85), (0.705, 11.97, 1.3), CHROME)
white((0.669, 11.5, 1.38), (0.675, 11.82, 1.42), CHROME)
for y in (11.3, 11.96):
    white((0.58, y, 0.0), (0.64, y + 0.06, 0.06), BLACK)
# the cooker: four plates, a rail on the oven door with its window, knobs and a raised back
white((0.02, 13.52, 0.05), (0.64, 14.2, 0.9), solid=True)
white((0, 13.51, 0.9), (0.66, 14.21, 0.93))
white((0, 13.51, 0.93), (0.08, 14.21, 1.14))
for x in (0.22, 0.5):
    for y in (13.69, 14.03):
        m.face([(BACK + x + 0.1 * math.cos(k), y + 0.1 * math.sin(k), 0.932) for k in np.arange(12) * math.pi / 6], (0, 0, 1),
               'cj_white_wall2', colour=BLACK, tile=0.5)
white((0.64, 13.56, 0.16), (0.665, 14.16, 0.68))
white((0.664, 13.66, 0.28), (0.67, 14.06, 0.55), BLACK)
m.rod((BACK + 0.71, 13.62, 0.7), (BACK + 0.71, 14.1, 0.7), 0.014, colour=CHROME, sides=8)
for y in (13.64, 14.08):
    m.rod((BACK + 0.66, y, 0.7), (BACK + 0.71, y, 0.7), 0.01, colour=CHROME, sides=6)
for y in (13.62, 13.76, 13.96, 14.1):
    m.rod((BACK + 0.64, y, 0.81), (BACK + 0.675, y, 0.81), 0.028, colour=BLACK, sides=10)
rug(2.3, 1.7, 5.0, 4.2)
rug(-4.5, 11.1, -2.8, 12.3)
table(3.55, 2.85, 4.75, 3.45, 0.46)          # coffee table
table(5.3, -0.12, 5.82, 0.52, 0.5)           # under the television
# her chest of drawers on the east wall of the bedroom, with panelled sides, and two frames on it
X0, X1, Y0, Y1 = BEDROOM_EAST[0] - 0.46, BEDROOM_EAST[0] - 0.01, 9.2, 10.3
m.box((X0 + 0.02, Y0 + 0.02, 0.08), (X1, Y1 - 0.02, 0.92), 'cj_wood5', solid=True)
m.box((X0 - 0.01, Y0 - 0.01, 0.92), (X1, Y1 + 0.01, 0.96), 'cj_wood5', colour=(170, 130, 100))
for y in (Y0 + 0.02, Y1 - 0.08):
    m.box((X0, y, 0.0), (X0 + 0.06, y + 0.06, 0.92), 'cj_wood5', colour=(150, 110, 85))
    m.box((X1 - 0.06, y, 0.0), (X1, y + 0.06, 0.92), 'cj_wood5', colour=(150, 110, 85))
for y in (Y0 + 0.012, Y1 - 0.028):  # the raised panel on each side
    m.box((X0 + 0.11, y, 0.18), (X1 - 0.11, y + 0.016, 0.82), 'cj_wood5', colour=(215, 185, 150))
for z0, z1, halves in ((0.14, 0.37, 1), (0.41, 0.64, 1), (0.68, 0.87, 2)):
    wide = (Y1 - Y0 - 0.16) / halves
    for k in range(halves):
        a = Y0 + 0.08 + k * wide + 0.01
        m.box((X0, a, z0), (X0 + 0.03, a + wide - 0.02, z1), 'cj_wood5', colour=(215, 185, 150))
        for y in ((a + wide / 2 - 0.01,) if halves == 2 else (a + wide * 0.22, a + wide * 0.76)):
            m.rod((X0 - 0.025, y, (z0 + z1) / 2), (X0, y, (z0 + z1) / 2), 0.018, colour=(200, 165, 90), sides=8)
for y, high in ((9.5, 0.22), (10.0, 0.28)):
    m.box((X0 + 0.26, y - 0.09, 0.96), (X0 + 0.29, y + 0.09, 0.96 + high), 'cj_wood5', colour=(200, 165, 90))
    m.face([(X0 + 0.259, y - 0.07, 0.98), (X0 + 0.259, y + 0.07, 0.98), (X0 + 0.259, y + 0.07, 0.94 + high), (X0 + 0.259, y - 0.07, 0.94 + high)],
           (-1, 0, 0), 'ar_pcreek' if y < 9.7 else 'ar_pchurch', fit=True, light=1.0)

# the hall stand by the front door: a board with hooks and her cardigan, and a mat
m.box((GARAGE_WALL, -1.35, 1.6), (GARAGE_WALL + 0.035, -0.35, 1.74), 'cj_wood5')
for y in (-1.2, -0.85, -0.5):
    m.rod((GARAGE_WALL + 0.035, y, 1.66), (GARAGE_WALL + 0.11, y, 1.68), 0.012, colour=(60, 50, 40), sides=6)
rug(1.95, -1.45, 3.15, -0.85)
m.make()
sets.telephone(p, (BEDROOM_EAST[1], 10.85, FLOOR), 0, colour=(235, 222, 190))

# the grandfather clock between the front door and the door to the garage
clock = sets.Set(p, 'clock', (GARAGE_WALL, 0.62, FLOOR), 0, 6)
c = clock.mesh
c.box((-0.27, -0.3, 0), (0.27, -0.01, 0.42), 'cj_wood5', solid=True)
c.box((-0.19, -0.24, 0.42), (0.19, -0.01, 1.45), 'cj_wood5', solid=True)
c.box((-0.27, -0.3, 1.45), (0.27, -0.01, 2.02), 'cj_wood5', solid=True)
c.box((-0.3, -0.33, 2.02), (0.3, -0.01, 2.09), 'cj_wood5')
c.face([(-0.2, -0.303, 1.54), (0.2, -0.303, 1.54), (0.2, -0.303, 1.94), (-0.2, -0.303, 1.94)], (0, -1, 0), 'ar_pclock', fit=True, light=1.0)
c.box((-0.09, -0.245, 0.62), (0.09, -0.24, 1.3), 'cj_wood5', colour=(60, 45, 35), skip='Y')
c.rod((0.0, -0.25, 1.28), (0.0, -0.25, 0.8), 0.006, colour=(190, 150, 70), sides=4)
c.rod((0.0, -0.258, 0.74), (0.0, -0.246, 0.74), 0.06, colour=(190, 150, 70), sides=10)
clock.occupies((-0.3, -0.33, 0), (0.3, 0, 2.09))
c.make()

# ---- pictures: old photos of the county and her embroidery of flowers
creek = photo('creek', (2330, 40, 62), (2300, 140, 28), (440, 320), 230, True)
church = photo('church', (2200, -80, 55), (2260, 60, 30), (320, 400), 230, True)
sets.picture(p, (4.25, PARLOUR_NORTH, FLOOR), 270, image=creek, name='ar_pcreek', width=1.1, height=0.75, z=1.72, mount=0.07,
             frame=(110, 75, 50), seed=1)
sets.picture(p, (GARAGE_WALL, 3.2, FLOOR), 0, image=church, name='ar_pchurch', width=0.45, height=0.56, z=1.6, mount=0.05,
             frame=(150, 120, 60), seed=2)
sets.picture(p, (-5.62, BACK_OF_GARAGE, FLOOR), 90, image=creek, name='ar_pcreek2', width=0.8, height=0.55, z=1.75, mount=0.06, seed=3)
sets.picture(p, (BEDROOM_EAST[1], 9.6, FLOOR), 0, image=church, name='ar_pchurch2', width=0.5, height=0.62, z=1.75, mount=0.06, seed=4)

sets.ceiling_lamps(p, (3.4, 1.8, FLOOR), 270, H, columns=1, rows=2, spacing=(2.4, 2.6), style='shade', colour=(255, 232, 190), seed=1)
for n, (x, y) in enumerate(((-0.5, 7.9), (-0.6, 12.4), (-4.4, 8.0), (-3.65, 12.0), (-5.9, 12.4))):
    sets.ceiling_lamps(p, (x, y, FLOOR), 270, H, columns=1, style='shade',
                       colour=(255, 232, 190) if n != 2 else (245, 190, 190), seed=n + 2)

# ---- doors
old_front = next(t for t in p.context if t.number == 1498 and np.linalg.norm(building.local(t.position)[:2] - (1.79, -1.69)) < 0.3)
front_door = p.swap_door(old_front.name, 'front')
moved = old_front.position + p.world((0, 0.008, 0))[0] - p.world((0, 0, 0))[0]
quaternion = ','.join('%.5f' % v for v in old_front.quaternion)
p.map_lines[-1:] = ['Move=%d, %.4f,%.4f,%.4f, %.4f,%.4f,%.4f, %s' % (old_front.number, *old_front.position, *moved, quaternion),
                    'Swap=%d, %d, %.3f, %.3f, %.3f' % (old_front.number, front_door.number, *moved)]
front_door.position = moved
back_door = p.door('panel', (WING_EAST + 0.04, BACK_DOOR[0] - 0.03, FLOOR), 90)
garage_door = p.door('office', ((GARAGE_SKIN + GARAGE_WALL) / 2, GARAGE_DOOR[0] - 0.03, FLOOR), 90)
x = sum(BEDROOM_EAST) / 2
p.door('panel', (x, BEDROOM_DOOR[0] - 0.03, FLOOR), 90)
p.door('panel', (x, BEDROOM_DOOR[1] + 0.03, FLOOR), 270)
p.door('panel', (BATH_DOOR[0] - 0.03, sum(BATH_SOUTH) / 2, FLOOR), 0)

# Large furniture of the game is only drawn from 30 to 50 m, and people would see it appear behind the windows.
for i, t in enumerate(p.room):
    size = np.ptp(np.vstack([t.world(q.v) for q in t.parts]), axis=0).max()
    if t not in p.new and t not in p.doors and t is not front_door and size > 1.9 and assets.models()[t.number][2] < 60:
        archive = t.archive
        t.collision = copy.copy(t.collision)
        p.model(t, 'ar_palo_far%d' % i)
        t.archive = archive

# ---- the building: its doorways and windows, the space inside, and the glass of its windows
glass_faces = building.parts[0].keep([i for i in range(len(building.parts[0].t)) if building.parts[0].texture(i) == 'sw_wind10'])
n = len(glass_faces.v)
twice = lambda a: np.vstack([a, a])
pane = dff.Part(twice(glass_faces.v), np.vstack([glass_faces.t, glass_faces.t[:, ::-1] + n]), np.zeros(2 * len(glass_faces.t), int),
                [dff.material('ar_palwind')], twice(glass_faces.uv), np.vstack([glass_faces.normal, -glass_faces.normal]),
                np.full((2 * n, 4), (200, 200, 200, 255), np.uint8), np.full((2 * n, 4), (105, 100, 90, 255), np.uint8))
pane_solid = col.Collision('new', 0)
pane_solid.add_faces(pane.v, pane.t, 45)
glass = p.make([pane], (0, 0, 0), pane_solid, name='ar_palo_glass')
glass.flags = 0x4  # drawn last

OUT_SOUTH, OUT_EAST = -1.73, 1.31
SILL = FLOOR - 0.03
INSIDE = [((GARAGE_WALL - 0.005, SOUTH - 0.01, SILL), (EAST + 0.01, PARLOUR_NORTH + 0.005, CEILING)),
          ((NOTCH_X - 0.01, NOTCH_Y - 0.01, SILL), (NOOK + 0.005, BACK_OF_GARAGE + 0.01, CEILING)),
          ((WEST - 0.01, BACK_OF_GARAGE - 0.01, SILL), (WING_EAST + 0.01, NORTH + 0.01, CEILING))]
STREET = ((1.79, OUT_SOUTH - 0.004, SILL), (3.31, 0.3, FLOOR + 2.51))
GARAGE_WAY = ((GARAGE_SKIN - 0.02, GARAGE_DOOR[0], FLOOR), (GARAGE_WALL, GARAGE_DOOR[1], FLOOR + DOOR_HIGH))
DECK = ((WING_EAST - 0.02, 11.02, SILL), (OUT_EAST + 0.004, 12.10, FLOOR + BACK_TOP))
HOLES = []
for axis, outer, inner, s, e in ((1, -1.73, SOUTH, 3.6, 5.48), (0, 6.04, EAST, 0.79, 2.77), (0, 1.31, WING_EAST, 6.87, 8.85),
                                 (0, 1.31, WING_EAST, 12.56, 14.44), (1, 15.27, NORTH, -4.25, -3.4),
                                 (1, 15.27, NORTH, -2.21, -1.36), (0, -6.8, WEST, 11.69, 13.67), (0, -6.8, WEST, 8.36, 9.23)):
    low, high = sorted((inner - 0.02 if outer > inner else inner + 0.02, outer + (0.05 if outer > inner else -0.05)))
    z0, z1 = FLOOR + WINDOW_Z[0], FLOOR + WINDOW_Z[1]
    HOLES.append(((low, s, z0), (high, e, z1)) if axis == 0 else ((s, low, z0), (e, high, z1)))
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('black_128', 'sw_door13', 'sw_wind10')])
    for low, high in INSIDE + HOLES + [STREET, DECK, GARAGE_WAY]:
        q = cut.part(q, low, high)
    parts.append(q)
parts.append(cut.frame((FRONT_DOOR[0], OUT_SOUTH, SILL), (FRONT_DOOR[1], SOUTH, FLOOR + FRONT_TOP), 1, 'tanboard1'))
parts.append(cut.frame((WING_EAST, BACK_DOOR[0], SILL), (OUT_EAST, BACK_DOOR[1], FLOOR + BACK_TOP), 0, 'tanboard1'))
solid = building.collision
for low, high in INSIDE + HOLES + [((FRONT_DOOR[0] - 0.08, OUT_SOUTH - 0.06, SILL), (FRONT_DOOR[1] + 0.08, 0.3, FLOOR + FRONT_TOP)),
                                   ((WING_EAST - 0.02, BACK_DOOR[0] - 0.08, SILL), (OUT_EAST + 0.06, BACK_DOOR[1] + 0.08, FLOOR + BACK_TOP)),
                                   ((GARAGE_SKIN - 0.1, GARAGE_DOOR[0], FLOOR), (GARAGE_WALL + 0.02, GARAGE_DOOR[1], FLOOR + DOOR_HIGH))]:
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

elm = next(t for t in p.context if t.name == 'elmsparse_hism' and math.hypot(t.position[0] - 2244.41, t.position[1] - 172.39) < 1)
trunk = building.local(elm.position)
rows = building.rows @ elm.rows.T  # from the frame of the elm to that of the building
parts = elm.parts
for low, high in INSIDE:
    # with the thickness of the walls
    low, high = np.add(low, (-0.16, -0.16, 0)), np.add(high, (0.16, 0.16, 0.14))
    parts = [cut.part(q, low, high, rows, -trunk @ rows) for q in parts]
short_elm = scene.Thing(elm.name, elm.archive, elm.position, elm.rows, parts, copy.copy(elm.collision), elm.number, elm.quaternion)
p.model(short_elm, 'ar_palo_elm')
short_elm.archive = elm.archive
p.context[p.context.index(elm)] = short_elm
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (elm.number, short_elm.number, *elm.position))


def rooms_only(space=p.space):
    """The box of the rooms for the add-on, without the crown of the elm."""
    p.new.remove(short_elm)
    try:
        return space()
    finally:
        p.new.append(short_elm)


p.space = rooms_only

# ---- Open San Andreas: the teleport goes, the save point, the locks and the garage come
p.remove_door('SVCUNT', 2236.53, 167.997)
xyz = lambda q: '%.3f,%.3f,%.3f' % tuple(q)
at = lambda x, y, z: xyz(p.world((x, y, z))[0])


def upright(x0, y0, x1, y1, z0=FLOOR - 0.3, z1=CEILING + 0.3):
    a, b = p.world((x0, y0, z0))[0], p.world((x1, y1, z1))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (*a, *b)


# The save point of the room SVCUNT, which this house shared, is slot 5 of the save script.
SAVE_PICKUP, SAVE_POINT = (-4.45, 8.8, FLOOR + 0.9), (-3.4, 11.3, FLOOR + 0.02)
# The faces of the bedroom walls that CJ can stand before from elsewhere: the yard, the garage, the bathroom and the long room.
bedroom_walls = [((WEST - 0.12, BACK_OF_GARAGE), (WEST - 0.12, NORTH)), ((WEST, BACK_OF_GARAGE - 0.12), (BEDROOM_EAST[0], BACK_OF_GARAGE - 0.12)),
                 ((WEST, BATH_SOUTH[1]), (BATH_EAST[0], BATH_SOUTH[1])), ((BATH_EAST[0], BATH_SOUTH[1]), (BATH_EAST[0], NORTH)),
                 ((BEDROOM_EAST[1], BACK_OF_GARAGE), (BEDROOM_EAST[1], NORTH))]
door_corners = [(v.min(0), v.max(0)) for v in (np.vstack([building.local(t.world(q.v)) for q in t.parts])
                                               for t in p.doors + [front_door])]
saving.check(SAVE_PICKUP, SAVE_POINT, bedroom_walls, door_corners)
away = np.subtract(SAVE_POINT[:2], SAVE_PICKUP[:2])
HEADING = math.degrees(math.atan2(-away[0], away[1])) % 360  # CJ looks away from the icon
DOOR_LINES = ['Door%d=%d, %s' % (i + 1, t.number, xyz(t.position)) for i, t in enumerate((front_door, back_door, garage_door))]
p.ini += '''
[Indoor.HousePalomino]
Box=%(front)s
Rotation=0
Name=SVCUNT
Audio=svcunt
Sky=12
Windows=1

[Indoor.HousePalominoPassage]
Box=%(passage)s
Rotation=0
Name=SVCUNT
Audio=svcunt
Sky=12
Windows=1

[Indoor.HousePalominoWing]
Box=%(wing)s
Rotation=0
Name=SVCUNT
Audio=svcunt
Sky=12
Windows=1

[SavePoint.HousePalomino]
Slot=5
Pickup=%(pickup)s
Point=%(point)s,%(heading).1f
Vanilla=2342.873,-1063.939,1048.523,2339.254,-1063.86,1048.023,90.773
Radius=60

; shut until the house is bought (property 8: $Property_Bought_Flags[8] = 1, at byte 2912 + 4 * 8)
[LockedDoors.HousePalomino]
Bit=2944,0
%(doors)s

[SwingDoors.HousePalomino]
%(swing)s
''' % {'front': upright(GARAGE_WALL - 0.1, SOUTH, EAST, PARLOUR_NORTH),
       'passage': upright(NOTCH_X, NOTCH_Y, NOOK, BACK_OF_GARAGE), 'wing': upright(WEST, BACK_OF_GARAGE, WING_EAST, NORTH),
       'pickup': at(*SAVE_PICKUP), 'point': at(*SAVE_POINT), 'heading': HEADING, 'doors': '\n'.join(DOOR_LINES),
       'swing': DOOR_LINES[0] + ', -88,88'}
# In the parlour CJ counts as standing at his garage, so it is open with his cars in it before he comes through the door. In the wing he
# counts as far away, because the game would open the garage for him through the wall. The boxes meet at the back of the parlour.
p.ini += '''
[Garage.HousePalomino]
Name=burbdoo
Box=%s

[Garage.HousePalominoPassage]
Name=burbdoo
Mode=Away
Box=%s

[Garage.HousePalominoWing]
Name=burbdoo
Mode=Away
Box=%s
''' % (upright(GARAGE_SKIN, -1.75, 6.0, PARLOUR_NORTH), upright(NOTCH_X, PARLOUR_NORTH, 6.0, 5.9), upright(-6.75, 5.9, 1.35, 15.3))

# ---- what must work
p.street = p.world((2.55, -3.6, FLOOR + 0.05))[0]  # on the porch, above its steps
p.opening((FRONT_DOOR[0], OUT_SOUTH, SILL), (FRONT_DOOR[1], SOUTH, FLOOR + FRONT_TOP))
p.opening((WING_EAST, BACK_DOOR[0], SILL), (OUT_EAST, BACK_DOOR[1], FLOOR + BACK_TOP), 0)
p.opening((GARAGE_SKIN, GARAGE_DOOR[0], FLOOR), (GARAGE_WALL, GARAGE_DOOR[1], FLOOR + DOOR_HIGH), 0)
garage_way = p.openings[-1]


def outer_end(place, opening, find=checks.outer_end):
    """The end of an opening that is outside. The garage has a floor, a roof and walls like a room, so we name its end here."""
    return GARAGE_SKIN if opening is garage_way else find(place, opening)


checks.outer_end = looks.outer_end = outer_end
spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'passage': spot(0.5, 5.3), 'inside the front door': spot(2.5, -0.6), 'parlour': spot(2.6, 1.6), 'long room': spot(-0.5, 8.3),
           'kitchen': spot(-0.9, 12.4), 'behind the changing wall': spot(-3.7, 14.6), 'wardrobe': p.world(corner.spot)[0],
           'bathroom': spot(-6.0, 11.6), 'bedroom': spot(-3.6, 9.0), 'save point': spot(*SAVE_POINT[:2]), 'save icon': spot(*SAVE_PICKUP[:2]),
           'deck outside the back door': spot(2.6, 11.5), 'garage': p.world((-3.0, 2.0, FLOOR + GARAGE_FLOOR + 0.2))[0]}
p.climb('garage', garage_door, 'three steps lead down from this door, and the check looks for a floor at most 0.3 m below it. The goal '
        '"garage" is on the garage floor, and the check of the ways reaches it only through this door')
for where in ('(2229.15, 169.39', '(2233.18, 167.52', '(2234.59, 168.85'):
    p.explain('gap: one sees outside through a gap near ' + where, 'this is the view from the garage through its own large door, which '
              'this check does not have in its picture, and through its own window')
p.explain('garage: the room is in or beside the garage burbdoo', 'this is the garage of the house, and the door in the parlour leads into it')
eye = lambda x, y: p.world((x, y, FLOOR + 1.65))[0]

EYES = [eye(*q) for q in ((2.5, -0.5), (2.6, 2.0), (0.7, 5.4), (-0.6, 8.0), (-0.6, 11.6), (-3.4, 9.0), (-5.9, 11.8), (-3.5, 12.0))]


def shot(eye_at, target, fov=85, size=(800, 450), cut_at=None):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov,
                         cut=None if cut_at is None else building.position[2] + cut_at)


def sheet(shots, size=(800, 450)):
    out = Image.new('RGB', (2 * size[0], (len(shots) + 1) // 2 * size[1]))
    for i, s in enumerate(shots):
        out.paste(shot(s[0], s[1], s[2] if len(s) > 2 else 85, size, *s[3:]), (size[0] * (i % 2), size[1] * (i // 2)))
    return out


z = lambda h: FLOOR + h
GARAGE_EYE = FLOOR + GARAGE_FLOOR + 1.65
VIEWS = {
    'progress': (((2.5, -0.9, z(1.65)), (1.0, 4.0, z(0.8)), 95), ((0.6, 4.6, z(1.75)), (-2.3, 9.5, z(0.8)), 95),
                 ((-0.2, 6.3, z(1.75)), (-4.6, 8.4, z(0.7)), 85), ((-4.5, 1.2, z(1.1)), (0.7, 2.1, z(0.4)), 80)),
    'rooms': (((-2.7, 6.3, z(1.75)), (-5.6, 10.0, z(0.6)), 95), ((-6.3, 9.8, z(1.75)), (-3.3, 6.8, z(0.8)), 95),
              ((-3.3, 9.2, z(1.75)), (-3.8, 13.8, z(0.9)), 85), ((-3.9, 12.5, z(1.75)), (-4.4, 6.5, z(0.7)), 95),
              ((-6.3, 11.0, z(1.75)), (-5.6, 14.6, z(0.5)), 95), ((-5.4, 14.6, z(1.75)), (-6.2, 11.0, z(0.6)), 95),
              ((0.7, 6.4, z(1.75)), (-1.9, 12.0, z(0.8)), 90), ((0.9, 14.9, z(1.75)), (-1.9, 10.6, z(0.7)), 95),
              ((-1.9, 14.9, z(1.75)), (0.8, 10.5, z(0.8)), 95), ((5.3, 4.0, z(1.65)), (0.8, 1.5, z(0.8)), 95)),
    'garage': (((-5.8, -1.2, GARAGE_EYE), (0.6, 3.0, z(0.2)), 80), ((-3.0, 5.4, GARAGE_EYE), (0.7, 1.6, z(0.0)), 75),
               ((3.2, 2.05, z(1.65)), (-1.0, 2.05, z(0.3)), 70), ((-0.9, 2.05, GARAGE_EYE), (0.8, 2.05, z(0.4)), 85)),
    'outside': (((2.0, -12.0, 1.0), (1.5, 0.0, -0.4), 65), ((13.0, 1.8, 0.2), (4.0, 2.0, -0.6), 65),
                ((10.0, 14.0, 1.0), (0.0, 11.0, -0.8), 75), ((-16.0, 11.0, 0.8), (-6.0, 11.0, -0.5), 65),
                ((-4.0, 22.0, 0.5), (-2.5, 15.0, -0.5), 65), ((-2.9, -5.5, -0.4), (-2.0, 3.0, -1.2), 80),
                ((2.55, -4.0, z(1.6)), (2.6, 0.0, z(1.2)), 80), ((3.6, 11.0, z(1.6)), (0.0, 11.7, z(1.1)), 80),),
    'plan': (((-0.3, 6.7, 24.0), (-0.3, 6.75, -2.0), 55, CEILING - 0.05),),
}

if __name__ == '__main__':
    # With the name of a sheet we only draw it, so that each run stays short.
    wanted = [a for a in sys.argv[1:] if a in VIEWS]
    if wanted:
        for name in wanted:
            picture = sheet(VIEWS[name]) if name != 'plan' else shot(*VIEWS[name][0][:3], (1100, 1300), VIEWS[name][0][3])
            picture.save(os.path.join(p.save(), name + '.png'))
    else:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
