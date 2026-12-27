"""The long site cabin at the foot of Mount Chiliad, beside the finish of the bike race, as the hut of the mountain rescue.

Three rooms in a row. The trail room with the big map, a model of the mountain, hot chocolate and the lost and found. The radio
room of the person on duty. The warm room with the stove under its own pipe, a cot and the rescue gear.
The door of the building is on the east side and its windows look west, at the mountain. The painted windows on the door side
face into the building, so nobody sees them from the street: that wall stays closed."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import life
import people
import pictures
import scene
import sets
import txd
from place import Place

p = Place('ChiliadRescue', 'cuntw_shed3_01', (-2412.5, -2183.5), 19380)
building = p.building
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'ChiliadRescue')

# All positions are in the frame of the building. -x is world east (the door), +x is world west (the windows), +y is world south.
F = 0.77                                     # our floor, 1 cm over the landing of the stairs
XW, XE, YS, YN = -2.24, 2.40, -8.9, 8.1      # the inner faces of our walls
H = 2.36                                     # the ceiling over the floor. The eave is 2.39 over it.
A_B, B_C, THICK = 0.65, -3.35, 0.10          # the walls between the rooms, from their lower face
DOOR = (5.955, 6.845)                        # the opening of the front door
DOOR_PLANE = -2.30
DOOR_TOP = 2.07
AB_HOLE, BC_HOLE = (0.55, 1.65), (0.745, 1.635)
WINDOWS = ((-6.39, -5.58), (-1.83, -1.02), (2.25, 3.07), (3.21, 4.02))  # along y, on the +x wall
SILL, HEAD, GLASS_X = 1.23, 2.68, 2.53

WOOD, STEEL, WHITE, DARK = sets.WOOD, sets.STEEL, sets.WHITE, sets.DARK
PANEL, FLOORING = 'mp_apt1_woodpanel', 'ws_stationfloor'
PINE = (215, 178, 132)
DARKWOOD = (130, 98, 70)
PAINT = (196, 205, 186)                      # the upper walls, a pale green
ORANGE = (232, 106, 30)


def font(size, name='arialbd'):
    return ImageFont.truetype(name + '.ttf', size)


def grain(image, seed, amount):
    noise = np.random.default_rng(seed).normal(0, amount, (image.height, image.width))
    a = np.asarray(image.convert('RGB'), float) + noise[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ---- the map of the game around the mountain, for the wall and for the model on the table
LOW, HIGH = (-2900, -2300), (-1900, -1300)


def wall_map():
    image = pictures.state_map(LOW, HIGH, (1024, 1024))
    d = ImageDraw.Draw(image)

    def mark(x, y, text, size=34, colour=(20, 20, 20), side=1):
        u, v = pictures.on_map(x, y, LOW, HIGH, (1024, 1024))
        d.ellipse((u - 9, v - 9, u + 9, v + 9), fill=(196, 34, 30), outline=(250, 245, 235), width=3)
        d.text((u + 16 * side, v), text, font=font(size), fill=colour, anchor='lm' if side > 0 else 'rm', stroke_width=4,
               stroke_fill=(244, 238, 220))
    mark(-2320, -1640, 'SUMMIT', 40, side=-1)
    mark(-2413, -2184, 'YOU ARE HERE', 38, (170, 25, 20))
    mark(-2815, -1524, 'CABIN', 30)
    d.text((512, 40), 'MOUNT CHILIAD', font=font(62, 'georgiab'), fill=(30, 30, 30), anchor='mm', stroke_width=6, stroke_fill=(244, 238, 220))
    d.text((868, 984), 'ANGEL PINE', font=font(32), fill=(20, 20, 20), anchor='mm', stroke_width=5, stroke_fill=(244, 238, 220))
    d.rectangle((0, 0, 1023, 1023), outline=(226, 218, 196), width=14)
    return grain(image, 3, 5)


p.texture('ar_chmap', wall_map())

# ---- one sheet with everything that has writing on it
SHEET = 1024


def signs():
    image = Image.new('RGB', (SHEET, SHEET), (222, 214, 192))
    d = ImageDraw.Draw(image)

    def centred(text, box, size, colour, name='arialbd', y=None):
        x0, y0, x1, y1 = box
        while d.textlength(text, font=font(size, name)) > (x1 - x0) * 0.9:
            size -= 2
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 if y is None else y), text, font=font(size, name), fill=colour, anchor='mm')
    # the board outside (0, 0, 768, 256)
    d.rectangle((0, 0, 767, 255), fill=(44, 82, 62))
    d.rectangle((10, 10, 757, 245), outline=(232, 222, 190), width=6)
    centred('WHETSTONE COUNTY', (0, 18, 768, 76), 44, (232, 222, 190))
    centred('MOUNTAIN RESCUE', (0, 82, 768, 172), 80, (248, 196, 60))
    centred('Sign the trail book before you go up', (0, 180, 768, 236), 38, (232, 222, 190), 'arial')
    # the chalkboard (0, 256, 512, 640)
    d.rectangle((0, 256, 511, 639), fill=(38, 58, 48))
    centred('TRAIL REPORT', (0, 262, 512, 318), 46, (232, 232, 220), 'segoeprb')
    for i, (a, b) in enumerate((('Summit', 'wind 45 mph, 28°F'), ('North face', 'ICE. Stay off'), ('Bike trail', 'muddy'),
                                 ('Sunset', '5:12'), ('Snow', 'Thursday?'))):
        d.text((24, 334 + 56 * i), a, font=font(30, 'segoepr'), fill=(232, 232, 220))
        d.text((220, 334 + 56 * i), b, font=font(30, 'segoepr'), fill=(250, 214, 120))
    d.line((20, 326, 490, 322), fill=(200, 200, 190), width=3)
    # hot chocolate, a card (512, 256, 1024, 448)
    d.rectangle((512, 256, 1023, 447), fill=(236, 224, 196))
    centred('HOT CHOCOLATE  50¢', (512, 264, 1024, 352), 52, (102, 46, 22), 'segoeprb')
    centred('Money in the tin. We trust you.', (512, 354, 1024, 436), 34, (40, 44, 80), 'segoepr')
    # lost and found (512, 448, 1024, 576)
    d.rectangle((512, 448, 1023, 575), fill=(214, 190, 138))
    centred('LOST & FOUND', (512, 448, 1024, 576), 64, (50, 36, 26))
    # the card beside the plaster cast, the one joke (0, 640, 512, 832)
    d.rectangle((0, 640, 511, 831), fill=(240, 234, 214))
    for i, line in enumerate(('North side, above the tree line.', 'Size 19. No boots, no socks.', 'Owner please collect.')):
        centred(line, (0, 652 + 56 * i, 512, 708 + 56 * i), 32, (30, 40, 96), 'segoepr')
    # radio call signs (512, 576, 768, 896)
    d.rectangle((512, 576, 767, 895), fill=(238, 236, 226))
    centred('RADIO', (512, 582, 768, 624), 34, (20, 20, 20))
    for i, (a, b) in enumerate((('Base', 'CHILIAD 1'), ('Summit', 'CHILIAD 2'), ('Truck', 'CHILIAD 3'), ('Sheriff', 'CH. 9'),
                                 ('Hospital', 'CH. 4'), ('Weather', 'CH. 1'))):
        d.text((524, 640 + 40 * i), a, font=font(24, 'arial'), fill=(30, 30, 30))
        d.text((640, 640 + 40 * i), b, font=font(22), fill=(150, 30, 30))
    d.line((524, 634, 756, 634), fill=(20, 20, 20), width=2)
    # first aid: a white cross on green (768, 576, 896, 704)
    d.rectangle((768, 576, 895, 703), fill=(36, 130, 76))
    d.rectangle((816, 592, 847, 687), fill=(240, 240, 235))
    d.rectangle((784, 624, 879, 655), fill=(240, 240, 235))
    # a handwritten roster (768, 704, 1024, 1024)
    d.rectangle((768, 704, 1023, 1023), fill=(240, 234, 170))
    centred('ON CALL', (768, 712, 1024, 760), 34, (30, 30, 30), 'segoeprb')
    for i, line in enumerate(('Mon  Earl', 'Tue  Earl', 'Wed  Joanne', 'Thu  Earl', 'Fri  Hank', 'w/e  EVERYBODY')):
        d.text((780, 772 + 38 * i), line, font=font(23, 'segoepr'), fill=(30, 40, 92))
    # the frequency dial of the radios (0, 832, 256, 896)
    d.rectangle((0, 832, 255, 895), fill=(236, 214, 150))
    for i in range(0, 25):
        d.line((12 + i * 10, 842, 12 + i * 10, 842 + (22 if i % 5 == 0 else 12)), fill=(40, 30, 20), width=2)
    d.line((150, 836, 150, 892), fill=(200, 30, 20), width=4)
    return grain(image, 9, 4)


p.texture('ar_rsigns', signs())
BOARD, CHALK, COCOA, LOST, CAST = (0, 0, 768, 256), (0, 256, 512, 640), (512, 256, 1024, 448), (512, 448, 1024, 576), (0, 640, 512, 832)
CALLS, CROSS, ROSTER, DIAL = (512, 576, 768, 896), (768, 576, 896, 704), (768, 704, 1024, 1024), (0, 832, 256, 896)


def photos():
    """Four pictures of the county for the postcards and the wall: the mountain, the summit, the forest and the village."""
    atlas = Image.new('RGB', (1024, 1024), (240, 236, 224))
    shots = (((-2900, -2500, 160), (-2350, -1650, 260)), ((-2200, -1760, 500), (-2250, -1715, 474)),
             ((-2430, -2230, 36), (-2340, -2120, 55)), ((-2250, -2420, 75), (-2120, -2330, 30)))
    for i, (eye, target) in enumerate(shots):
        atlas.paste(pictures.photo(eye, target, (512, 384), radius=600 if i == 0 else 250, lod=i == 0), (512 * (i % 2), 384 * (i // 2)))
    return atlas


p.texture('ar_chphotos', photos(), plain=True)

glass_art = np.array(txd.image(building.archive, 'des_hooswin2', 256))[..., :4].astype(np.uint8)
glass_art = np.array(Image.fromarray(glass_art, 'RGBA').resize((256, 256)))
keep = np.zeros((256, 256), bool)            # the frame, the rail and the white bars. The rest is glass.
keep[:6], keep[-10:], keep[:, :9], keep[:, -10:], keep[76:87] = True, True, True, True, True
keep[:, 125:132] = True
glass_art[..., :3] = np.where(keep[..., None], glass_art[..., :3], (176, 204, 212))
glass_art[..., 3] = np.where(keep, 255, 38)
p.texture('ar_chglass', Image.fromarray(glass_art, 'RGBA'), plain=True)

# ---------------------------------------------------------------- the room. x and y are those of the building, z is over the floor.
things = sets.Set(p, 'room', (0, 0, F), -90, 3)
m = things.mesh


def box(low, high, texture=WOOD, colour=PINE, **more):
    m.box(low, high, texture, colour, **more)


def around(c, half_x, half_y, z0, z1, texture=WOOD, colour=PINE, **more):
    box((c[0] - half_x, c[1] - half_y, z0), (c[0] + half_x, c[1] + half_y, z1), texture, colour, **more)


def rod(a, b, radius, colour=(255, 255, 255), texture=STEEL, sides=6, **more):
    m.rod(a, b, radius, texture, colour, sides=sides, **more)


def card(centre, normal, width, part, texture='ar_rsigns', size=(SHEET, SHEET), light=1.1, height=None):
    """A part of a sheet on a rectangle that faces `normal`, which can lean."""
    n = np.asarray(normal, float) / np.linalg.norm(normal)
    across = np.cross((0, 0, 1), n) if abs(n[2]) < 0.99 else np.array((1.0, 0, 0))
    across /= np.linalg.norm(across)
    up = np.cross(n, across)
    x0, y0, x1, y1 = part
    height = height or width * (y1 - y0) / (x1 - x0)
    c = [np.asarray(centre, float) + across * width / 2 * i + up * height / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    w, h = size
    m.face(c, n, texture, uv=[(x0 / w, y1 / h), (x1 / w, y1 / h), (x1 / w, y0 / h), (x0 / w, y0 / h)], light=light)


def frame(centre, normal, width, height, colour=DARKWOOD, edge=0.035, deep=0.02):
    """A frame around a flat thing on a wall that faces along an axis."""
    n = np.asarray(normal, float)
    across = np.cross((0, 0, 1), n)
    c = np.asarray(centre, float)
    for du, dv, w, h in ((0, height / 2 + edge / 2, width / 2 + edge, edge / 2), (0, -height / 2 - edge / 2, width / 2 + edge, edge / 2),
                         (width / 2 + edge / 2, 0, edge / 2, height / 2), (-width / 2 - edge / 2, 0, edge / 2, height / 2)):
        q = c + across * du + (0, 0, dv)
        a, b = q - across * w - (0, 0, h), q + across * w + (0, 0, h) + n * deep
        box(np.minimum(a, b), np.maximum(a, b), WOOD, colour)


def wall(axis, at, facing, start, end, holes=()):
    """A wall face at `at` on the axis: boards below, paint above. holes: (from, to, low, high)."""
    point = lambda s, z: (at, s, z) if axis == 0 else (s, at, z)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    stops = sorted({start, end} | {x for h in holes for x in h[:2] if start < x < end})
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for low, high in [(0, H)] if not hole else [(0, hole[2]), (hole[3], H)]:
            for a, b, texture, colour, tile in ((0, 0.98, PANEL, (255, 232, 205), 1.5), (0.98, H, WHITE, PAINT, 2.0)):
                a, b = max(a, low), min(b, high)
                if b - a > 0.004:
                    m.face([point(s, a), point(e, a), point(e, b), point(s, b)], normal, texture, colour, tile=tile)
            if high - low > 0.004:
                q, r = np.array(point(s, low), float), np.array(point(e, high), float)
                r[axis] -= facing * 0.05
                m.solid(np.minimum(q, r), np.maximum(q, r))
            if low == 0 and high > 1.0:  # the strip on top of the boards
                q, r = np.array(point(s, 0.97), float), np.array(point(e, 1.01), float)
                r[axis] += facing * 0.015
                box(np.minimum(q, r), np.maximum(q, r), WOOD, DARKWOOD)


window_hole = lambda s: (s[0], s[1], SILL - F, HEAD - F)
for y0, y1 in ((YS, B_C), (B_C + THICK, A_B), (A_B + THICK, YN)):
    wall(0, XW, 1, y0, y1, [(*DOOR, 0, DOOR_TOP)])
    wall(0, XE, -1, y0, y1, [window_hole(w) for w in WINDOWS])
wall(1, YS, 1, XW, XE)
wall(1, YN, -1, XW, XE)
for at, gap in ((A_B, AB_HOLE), (B_C, BC_HOLE)):
    wall(1, at, -1, XW, XE, [(*gap, 0, DOOR_TOP)])
    wall(1, at + THICK, 1, XW, XE, [(*gap, 0, DOOR_TOP)])
    for x, facing in ((gap[0], 1), (gap[1], -1)):
        m.face([(x, at, 0), (x, at + THICK, 0), (x, at + THICK, DOOR_TOP), (x, at, DOOR_TOP)], (facing, 0, 0), WOOD, DARKWOOD)
    m.face([(gap[0], at, DOOR_TOP), (gap[1], at, DOOR_TOP), (gap[1], at + THICK, DOOR_TOP), (gap[0], at + THICK, DOOR_TOP)], (0, 0, -1), WOOD, DARKWOOD)
    for side, y in ((-1, at), (1, at + THICK)):  # the casing
        for x0, x1, z0, z1 in ((gap[0] - 0.06, gap[0], 0, DOOR_TOP + 0.06), (gap[1], gap[1] + 0.06, 0, DOOR_TOP + 0.06), (gap[0], gap[1], DOOR_TOP, DOOR_TOP + 0.06)):
            box((x0, min(y, y + side * 0.02), z0), (x1, max(y, y + side * 0.02), z1), WOOD, DARKWOOD)

# floor and ceiling
m.face([(XW, YS, 0), (XE, YS, 0), (XE, YN, 0), (XW, YN, 0)], (0, 0, 1), FLOORING, (188, 170, 146), tile=1.8)
m.solid((XW - 0.08, YS - 0.08, -0.12), (XE + 0.08, YN + 0.08, 0.0))
m.face([(XW, YS, H), (XE, YS, H), (XE, YN, H), (XW, YN, H)], (0, 0, -1), WHITE, (222, 214, 192), tile=2.0, light=0.92)
things.mesh.collision.add_faces(np.array([things.point(*q) for q in ((XW, YS, H), (XE, YS, H), (XE, YN, H), (XW, YN, H))]) - things.at,
                                [(0, 1, 2), (0, 2, 3)], 45)

# ---- the front door: the sides of the hole in our thick wall, and the metal frame that the leaf closes against
top = DOOR_TOP
for y, facing in ((DOOR[0], 1), (DOOR[1], -1)):
    m.face([(XW, y, 0), (DOOR_PLANE - 0.025, y, 0), (DOOR_PLANE - 0.025, y, top), (XW, y, top)], (0, facing, 0), WOOD, DARKWOOD)
m.face([(XW, DOOR[0], top), (DOOR_PLANE - 0.025, DOOR[0], top), (DOOR_PLANE - 0.025, DOOR[1], top), (XW, DOOR[1], top)], (0, 0, -1), WOOD, DARKWOOD)
for y0, y1, z0, z1 in ((5.88, DOOR[0], -0.01, top + 0.1), (DOOR[1], 6.92, -0.01, top + 0.1), (DOOR[0], DOOR[1], top, top + 0.1)):
    box((DOOR_PLANE - 0.05, y0, z0), (DOOR_PLANE - 0.025, y1, z1), STEEL, (150, 152, 156))
m.face([(DOOR_PLANE - 0.05, DOOR[0], 0), (DOOR_PLANE + 0.02, DOOR[0], 0), (DOOR_PLANE + 0.02, DOOR[1], 0), (DOOR_PLANE - 0.05, DOOR[1], 0)],
       (0, 0, 1), STEEL, (130, 130, 132))
m.solid((-2.5, DOOR[0], -0.12), (XW, DOOR[1], 0.0))
for y0, y1 in ((5.89, DOOR[0]), (DOOR[1], 6.91)):
    m.solid((-2.5, y0, 0), (DOOR_PLANE - 0.025, y1, top))
m.solid((-2.5, DOOR[0], top), (DOOR_PLANE - 0.025, DOOR[1], top + 0.1))

# ---- the windows from inside: the sides of the hole up to the glass, a frame and a sill
z0, z1 = SILL - F, HEAD - F
for s, e in WINDOWS:
    for y, facing in ((s, 1), (e, -1)):
        m.face([(XE, y, z0), (GLASS_X, y, z0), (GLASS_X, y, z1), (XE, y, z1)], (0, facing, 0), WHITE, (232, 230, 218))
    for z, facing in ((z0, 1), (z1, -1)):
        m.face([(XE, s, z), (GLASS_X, s, z), (GLASS_X, e, z), (XE, e, z)], (0, 0, facing), WHITE, (232, 230, 218))
for s, e in ((WINDOWS[0]), (WINDOWS[1]), (WINDOWS[2][0], WINDOWS[3][1])):
    for y0, y1, a, b in ((s - 0.06, s, z0, z1 + 0.06), (e, e + 0.06, z0, z1 + 0.06), (s, e, z1, z1 + 0.06)):
        box((XE - 0.02, y0, a), (XE, y1, b), WHITE, (232, 230, 218))
    box((XE - 0.08, s - 0.08, z0 - 0.045), (XE, e + 0.08, z0), WOOD, DARKWOOD)
box((XE - 0.02, WINDOWS[2][1], z0), (XE, WINDOWS[3][0], z1), WHITE, (232, 230, 218))

# ================================================================ the trail room
# ---- the model of the mountain on its table
TABLE = np.array((-0.2, 2.9))
HALF, TOP = 0.66, 0.78
N = 30


def mountain():
    """The height of the land on a grid over the part of the map that the wall map shows."""
    xs, ys = np.linspace(LOW[0], HIGH[0], N + 1), np.linspace(LOW[1], HIGH[1], N + 1)
    points = [(x, y) for y in ys for x in xs]
    z = np.zeros(len(points))
    for number, pos, q, _ in assets.near((LOW[0] + HIGH[0]) / 2, (LOW[1] + HIGH[1]) / 2, 900):
        if assets.models()[number][0].startswith(('cs_landbit', 'cs_mountplat')):
            for i, height in scene.heights(scene.place(number, pos, q), points):
                z[i] = max(z[i], height)
    return z.reshape(N + 1, N + 1)


relief = mountain()


def model_point(i, j):
    """A point of the model. South of the map is towards +y of the building, so the model lies as the land does."""
    u, v = i / N, j / N
    return (TABLE[0] + HALF - 2 * HALF * u, TABLE[1] + HALF - 2 * HALF * v, TOP + 0.012 + relief[j, i] / 500 * 0.46)


for j in range(N):
    for i in range(N):
        for tri in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))):
            q = [model_point(*c) for c in tri]
            n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
            if n[2] < 0:
                n = -n
            light = 0.55 + 0.55 * max(0.0, float(n @ (0.45, -0.35, 0.82)) / np.linalg.norm(n))
            m.face(q, n, 'ar_chmap', uv=[(c[0] / N, 1 - c[1] / N) for c in tri], light=light)
# its edges, and the little red hut where we are
for k in range(N):
    for a, b, out in (((k, 0), (k + 1, 0), (0, 1, 0)), ((k, N), (k + 1, N), (0, -1, 0)), ((0, k), (0, k + 1), (1, 0, 0)), ((N, k), (N, k + 1), (-1, 0, 0))):
        qa, qb = model_point(*a), model_point(*b)
        m.face([(qa[0], qa[1], TOP), (qb[0], qb[1], TOP), qb, qa], out, WOOD, DARKWOOD)
here = model_point(round((-2413 - LOW[0]) / 1000 * N), round((-2184 - LOW[1]) / 1000 * N))
around(here, 0.012, 0.022, here[2], here[2] + 0.022, WHITE, (210, 40, 30))
peak = np.unravel_index(np.argmax(relief), relief.shape)
tip = model_point(peak[1], peak[0])
rod(tip, (tip[0], tip[1], tip[2] + 0.07), 0.003, sides=4)
m.face([(tip[0], tip[1], tip[2] + 0.07), (tip[0] + 0.04, tip[1], tip[2] + 0.057), (tip[0], tip[1], tip[2] + 0.045)], (0, -1, 0), WHITE, (210, 40, 30))
m.face([(tip[0], tip[1], tip[2] + 0.07), (tip[0] + 0.04, tip[1], tip[2] + 0.057), (tip[0], tip[1], tip[2] + 0.045)], (0, 1, 0), WHITE, (210, 40, 30))
around(TABLE, HALF + 0.05, HALF + 0.05, TOP - 0.06, TOP, WOOD, (170, 125, 85))
for dx in (-0.6, 0.6):
    for dy in (-0.6, 0.6):
        around(TABLE + (dx, dy), 0.035, 0.035, 0, TOP - 0.06, WOOD, DARKWOOD)
around(TABLE, 0.6, 0.6, 0.16, 0.19, WOOD, DARKWOOD)
m.solid((TABLE[0] - 0.71, TABLE[1] - 0.71, 0), (TABLE[0] + 0.71, TABLE[1] + 0.71, 1.0))

# ---- the bench under the double window: low enough to leave the glass free
BENCH = (1.93, 2.36, 2.3, 4.0)
box((BENCH[0], BENCH[2], 0.39), (BENCH[1], BENCH[3], 0.45), WOOD, (198, 152, 100))
for y in (BENCH[2] + 0.08, (BENCH[2] + BENCH[3]) / 2, BENCH[3] - 0.08):
    box((BENCH[0] + 0.05, y - 0.03, 0), (BENCH[1] - 0.05, y + 0.03, 0.39), STEEL, (90, 92, 96))
m.solid((BENCH[0], BENCH[2], 0), (BENCH[1], BENCH[3], 0.45))

# ---- the wall map, and beside it the pictures of the county
card((XW + 0.022, 2.95, 1.33), (1, 0, 0), 1.84, (0, 0, 1024, 1024), 'ar_chmap', (1024, 1024))
frame((XW, 2.95, 1.33), (1, 0, 0), 1.84, 1.84, deep=0.034)
for y, z, cell in ((4.45, 1.68, 0), (5.2, 1.68, 1), (4.45, 1.16, 2), (5.2, 1.16, 3)):
    part = (512 * (cell % 2), 384 * (cell // 2), 512 * (cell % 2) + 512, 384 * (cell // 2) + 384)
    card((XW + 0.022, y, z), (1, 0, 0), 0.58, part, 'ar_chphotos', (1024, 1024))
    frame((XW, y, z), (1, 0, 0), 0.58, 0.435, edge=0.025, deep=0.034)

# ---- the trail report, and the rack with walking sticks
card((XE - 0.008, 6.0, 1.45), (-1, 0, 0), 1.2, CHALK)
frame((XE, 6.0, 1.45), (-1, 0, 0), 1.2, 0.9, edge=0.045)
box((XE - 0.07, 5.45, 0.94), (XE, 6.55, 0.965), WOOD, DARKWOOD)
for y in (5.7, 5.82):
    rod((XE - 0.04, y, 0.978), (XE - 0.04, y + 0.07, 0.978), 0.011, (240, 240, 235), WHITE)
box((XE - 0.14, 7.05, 0.02), (XE, 7.7, 0.1), WOOD, DARKWOOD)
box((XE - 0.14, 7.05, 0.82), (XE, 7.7, 0.86), WOOD, DARKWOOD)
for i, y in enumerate((7.13, 7.26, 7.39, 7.52, 7.63)):
    rod((XE - 0.07, y, 0.1), (XE - 0.07 - 0.015 * (i % 2), y + 0.02, 1.18 + 0.05 * (i % 3)), 0.014, (190, 140, 90) if i % 2 else (150, 100, 60), WOOD)
m.solid((XE - 0.16, 7.05, 0), (XE, 7.7, 0.9))

# ---- lost and found: a small table with a box, the plaster cast and its card. The camera floats over it (below).
LOSTAT = np.array((0.35, 5.2))
around(LOSTAT, 0.42, 0.3, 0.70, 0.74)
for dx in (-0.37, 0.37):
    for dy in (-0.25, 0.25):
        around(LOSTAT + (dx, dy), 0.024, 0.024, 0, 0.70, WOOD, DARKWOOD)
card((LOSTAT[0], LOSTAT[1] + 0.302, 0.66), (0, 1, 0), 0.56, LOST)
card((LOSTAT[0], LOSTAT[1] - 0.302, 0.66), (0, -1, 0), 0.56, LOST)
m.solid((LOSTAT[0] - 0.42, LOSTAT[1] - 0.3, 0), (LOSTAT[0] + 0.42, LOSTAT[1] + 0.3, 0.9))


def oval(cx, cy, z, rx, ry, colour, lean=0.0, sides=10):
    ring = [(cx + rx * math.cos(a) + lean * ry * math.sin(a), cy + ry * math.sin(a), z) for a in np.arange(sides) * 2 * math.pi / sides]
    m.face(ring, (0, 0, 1), WHITE, colour)


# the cast: a slab of plaster with the hollow of a very large bare foot, toes towards -y
cx, cy = LOSTAT[0] + 0.19, LOSTAT[1]
around((cx, cy), 0.14, 0.23, 0.74, 0.775, WHITE, (232, 228, 214))
oval(cx, cy + 0.075, 0.7762, 0.052, 0.085, (150, 138, 118))
oval(cx - 0.012, cy - 0.03, 0.7764, 0.078, 0.065, (140, 128, 108), 0.15)
for i, (dx, dy, r) in enumerate(((-0.072, -0.128, 0.027), (-0.022, -0.145, 0.021), (0.02, -0.142, 0.019), (0.056, -0.13, 0.017), (0.087, -0.11, 0.015))):
    oval(cx + dx, cy + dy, 0.7766, r * 0.85, r * 1.2, (135, 122, 104), sides=8)
card((cx - 0.02, cy + 0.265, 0.79), (0, 1, 0.7), 0.26, CAST)
# a cardboard box with a glove and a cap in it
bx, by = LOSTAT[0] - 0.2, LOSTAT[1]
for low, high in (((-0.15, -0.18, 0.74), (0.15, -0.165, 0.88)), ((-0.15, 0.165, 0.74), (0.15, 0.18, 0.88)), ((-0.15, -0.165, 0.74), (-0.135, 0.165, 0.88)),
                  ((0.135, -0.165, 0.74), (0.15, 0.165, 0.88))):
    box((bx + low[0], by + low[1], low[2]), (bx + high[0], by + high[1], high[2]), 'chipboard_256128', (230, 205, 165))
around((bx - 0.03, by - 0.04), 0.09, 0.07, 0.75, 0.86, WHITE, (60, 90, 150))
rod((bx + 0.05, by + 0.07, 0.76), (bx + 0.05, by + 0.07, 0.9), 0.07, (170, 48, 40), WHITE, sides=10, end_radius=0.03)

# ---- walking sticks and snow poles to borrow, in a rack in the middle of the floor
RACK_AT = (-0.45, 4.2)
around(RACK_AT, 0.5, 0.2, 0, 0.07, WOOD, DARKWOOD)
for dx in (-0.47, 0.47):
    around((RACK_AT[0] + dx, RACK_AT[1]), 0.025, 0.04, 0.07, 0.88, WOOD, DARKWOOD)
for dy in (-0.06, 0.06):
    around((RACK_AT[0], RACK_AT[1] + dy), 0.47, 0.012, 0.82, 0.88, WOOD, DARKWOOD)
for i in range(8):
    x = RACK_AT[0] - 0.385 + 0.11 * i
    if i < 4:  # snow poles, orange with a black grip and a basket near the point
        rod((x, RACK_AT[1], 0.07), (x, RACK_AT[1], 1.2), 0.011, ORANGE, WHITE)
        rod((x, RACK_AT[1], 1.2), (x, RACK_AT[1], 1.34), 0.019, (40, 40, 44))
        rod((x, RACK_AT[1], 0.2), (x, RACK_AT[1], 0.215), 0.045, (40, 40, 44), sides=10)
    else:
        rod((x, RACK_AT[1], 0.07), (x + 0.015, RACK_AT[1], 1.16 + 0.05 * (i % 3)), 0.015, (190, 140, 90) if i % 2 else (150, 100, 60), WOOD)
m.solid((RACK_AT[0] - 0.5, RACK_AT[1] - 0.2, 0), (RACK_AT[0] + 0.5, RACK_AT[1] + 0.2, 1.0))

# ---- hot chocolate on the end wall
box((-1.15, YN - 0.55, 0), (1.15, YN, 0.91), PANEL, (250, 220, 190), skip='Y')
box((-1.2, YN - 0.6, 0.91), (1.2, YN, 0.95), WOOD, (188, 140, 95))
m.solid((-1.2, YN - 0.6, 0), (1.2, YN, 0.95))
urn = (-0.65, YN - 0.3)
rod((*urn, 0.95), (*urn, 1.33), 0.15, (205, 208, 212), sides=14)
rod((*urn, 1.33), (*urn, 1.37), 0.155, (60, 60, 64), sides=14)
rod((*urn, 1.37), (*urn, 1.41), 0.03, DARK, sides=8)
rod((urn[0], urn[1] - 0.15, 1.03), (urn[0], urn[1] - 0.22, 1.03), 0.014, (60, 60, 64))
rod((urn[0], urn[1] - 0.21, 1.03), (urn[0], urn[1] - 0.21, 1.08), 0.008, (200, 40, 30))
rng = random.Random(5)
for i, x in enumerate((-0.22, -0.08, 0.06, -0.15, -0.01)):
    y, z = (YN - 0.36, 0.95) if i < 3 else (YN - 0.18, 0.95)
    colour = ((214, 66, 52), (240, 236, 222), (48, 96, 150), (240, 236, 222), (80, 130, 80))[i]
    rod((x, y, z), (x, y, z + 0.09), 0.04, colour, WHITE, sides=9, caps=False, inside=True)
    rod((x, y, z + 0.004), (x, y, z + 0.006), 0.038, colour, WHITE, sides=9)
    for a, b in (((0.038, 0.074), (0.064, 0.068)), ((0.064, 0.068), (0.064, 0.032)), ((0.064, 0.032), (0.038, 0.022))):  # the handle
        rod((x + a[0], y, z + a[1]), (x + b[0], y, z + b[1]), 0.007, colour, WHITE, sides=4, caps=False)
rod((0.33, YN - 0.3, 0.95), (0.33, YN - 0.3, 1.12), 0.07, (232, 236, 236), WHITE, sides=10)  # marshmallows
rod((0.33, YN - 0.3, 1.12), (0.33, YN - 0.3, 1.14), 0.072, (190, 40, 35), WHITE, sides=10)
rod((0.62, YN - 0.35, 0.95), (0.62, YN - 0.35, 1.04), 0.055, (120, 130, 60), STEEL, sides=10)  # the money tin
card((0.0, YN - 0.006, 1.55), (0, -1, 0), 0.9, COCOA)
frame((0.0, YN, 1.55), (0, -1, 0), 0.9, 0.3375, edge=0.025)
# the trail book with its pen on a string
for x0, x1 in ((0.78, 0.94), (0.945, 1.1)):
    m.face([(x0, YN - 0.46, 0.956), (x1, YN - 0.46, 0.956), (x1, YN - 0.22, 0.956), (x0, YN - 0.22, 0.956)], (0, 0, 1), WHITE, (240, 236, 220))
    for k in range(5):
        y = YN - 0.42 + 0.038 * k
        m.face([(x0 + 0.015, y, 0.9568), (x1 - 0.015 - 0.02 * ((k * 3) % 4), y, 0.9568), (x1 - 0.015 - 0.02 * ((k * 3) % 4), y + 0.006, 0.9568),
                (x0 + 0.015, y + 0.006, 0.9568)], (0, 0, 1), WHITE, (70, 80, 130))
rod((0.9, YN - 0.5, 0.96), (1.05, YN - 0.48, 0.96), 0.006, (30, 40, 120), STEEL, sides=4)
# ---- postcards on a turning rack
RACK = (1.82, YN - 0.55)
rod((*RACK, 0), (*RACK, 1.62), 0.018, (60, 62, 66))
rod((*RACK, 0), (*RACK, 0.04), 0.24, (60, 62, 66), sides=12)
for level, z in enumerate((0.82, 1.14, 1.46)):
    for k in range(4):
        a = k * math.pi / 2 + 0.4 * level
        n = np.array((math.cos(a), math.sin(a), 0.0))
        cell = (k + level) % 4
        part = (512 * (cell % 2), 384 * (cell // 2), 512 * (cell % 2) + 512, 384 * (cell // 2) + 384)
        centre = np.array((*RACK, z)) + n * 0.13
        card(centre, n, 0.2, part, 'ar_chphotos', (1024, 1024))
        rod((*RACK, z - 0.085), centre - (0, 0, 0.085), 0.006, (60, 62, 66), sides=3, caps=False)
        card(centre - n * 0.004, -n, 0.2, (0, 0, 1, 1), WHITE, (1, 1), light=0.9, height=0.15)  # the blank side
m.solid((RACK[0] - 0.24, RACK[1] - 0.24, 0), (RACK[0] + 0.24, RACK[1] + 0.24, 1.6))


# ---- orange parkas and a helmet on hooks, inside the door
def cloth_on_wall(corners, colour, depth, x=XW):
    """A flat piece of cloth on the east wall, `depth` in front of it, with its edges. corners: (y, z)."""
    middle = np.mean(corners, axis=0)
    m.face([(x + depth, y, z) for y, z in corners], (1, 0, 0), WHITE, colour)
    for (a, b), (c, d) in zip(corners, corners[1:] + corners[:1]):
        out = np.array((0, d - b, a - c))
        if out @ (0, (a + c) / 2 - middle[0], (b + d) / 2 - middle[1]) < 0:
            out = -out
        m.face([(x + depth, a, b), (x + depth, c, d), (x, c, d), (x, a, b)], out, WHITE, colour)


def parka(y, colour):
    shade = tuple(int(c * 0.82) for c in colour)
    cloth_on_wall([(y - 0.22, 0.86), (y + 0.22, 0.86), (y + 0.19, 1.55), (y + 0.07, 1.66), (y - 0.07, 1.66), (y - 0.19, 1.55)], colour, 0.1)
    for s in (-1, 1):
        cloth_on_wall([(y + s * 0.18, 1.56), (y + s * 0.27, 1.45), (y + s * 0.3, 0.96), (y + s * 0.21, 0.95)], shade, 0.12)
    cloth_on_wall([(y - 0.1, 1.58), (y + 0.1, 1.58), (y + 0.07, 1.74), (y - 0.07, 1.74)], shade, 0.13)  # the hood
    cloth_on_wall([(y - 0.012, 0.88), (y + 0.012, 0.88), (y + 0.012, 1.56), (y - 0.012, 1.56)], (50, 50, 52), 0.104)
    cloth_on_wall([(y - 0.2, 1.2), (y + 0.2, 1.2), (y + 0.2, 1.26), (y - 0.2, 1.26)], (215, 218, 205), 0.103)


box((XW, 7.1, 1.66), (XW + 0.035, 8.05, 1.75), WOOD, DARKWOOD)
parka(7.35, ORANGE)
parka(7.85, (214, 180, 36))
box((XW, 7.1, 0), (XW + 0.34, 8.05, 0.05), WOOD, DARKWOOD)
for y in (7.25, 7.43, 7.75, 7.93):  # boots under them
    rod((XW + 0.17, y, 0.08), (XW + 0.14, y, 0.3), 0.066, (96, 68, 42), WHITE, sides=9, caps=False, inside=True)
    rod((XW + 0.14, y, 0.285), (XW + 0.137, y, 0.31), 0.072, (60, 44, 32), WHITE, sides=9, caps=False)  # the collar
    rod((XW + 0.17, y, 0.075), (XW + 0.31, y, 0.08), 0.064, (96, 68, 42), WHITE, sides=9, end_radius=0.045)
    around((XW + 0.22, y), 0.13, 0.068, 0.05, 0.072, WHITE, (45, 40, 34))

# ================================================================ the radio room
DESK = (XW, XW + 0.66, -2.15, -0.45)
box((DESK[0], DESK[2], 0.71), (DESK[1], DESK[3], 0.75), WOOD, (178, 135, 92))
for y in (DESK[2] + 0.02,):  # one set of drawers, at the end away from the chair
    box((DESK[0] + 0.02, y, 0.02), (DESK[1] - 0.04, y + 0.42, 0.71), STEEL, (112, 128, 120))
for x in (DESK[0] + 0.05, DESK[1] - 0.07):
    rod((x, DESK[3] - 0.05, 0), (x, DESK[3] - 0.05, 0.71), 0.022, (112, 128, 120))
for y in (DESK[2] + 0.23,):
    for z in (0.25, 0.5):
        box((DESK[1] - 0.04, y - 0.07, z), (DESK[1] - 0.025, y + 0.07, z + 0.025), STEEL, (210, 210, 214))
m.solid((DESK[0], DESK[2], 0), (DESK[1], DESK[3], 0.75))


def radio(y0, y1, z0, z1, colour):
    x1 = XW + 0.34
    box((XW + 0.02, y0, z0), (x1, y1, z1), STEEL, colour)
    w = y1 - y0
    card((x1 + 0.002, y0 + w * 0.36, z1 - 0.06), (1, 0, 0), w * 0.55, DIAL, light=1.35)
    for k in range(4):
        y = y0 + w * (0.14 + 0.16 * k)
        rod((x1, y, z0 + 0.06), (x1 + 0.025, y, z0 + 0.06), 0.022, (40, 40, 44), sides=8)
    rod((x1, y1 - w * 0.14, z1 - 0.08), (x1 + 0.03, y1 - w * 0.14, z1 - 0.08), 0.042, (40, 40, 44), sides=12)
    rod((x1, y1 - w * 0.14, z0 + 0.05), (x1 + 0.006, y1 - w * 0.14, z0 + 0.05), 0.014, (90, 220, 90), WHITE, sides=6)


radio(-1.62, -1.02, 0.75, 1.0, (120, 126, 112))
radio(-1.58, -1.06, 1.0, 1.17, (84, 88, 96))
radio(-0.98, -0.66, 0.75, 0.93, (70, 72, 80))
m.solid((XW, -2.1, 0.75), (XW + 0.36, -0.62, 1.2))
# the microphone, the telephone with its cord, the log and a mug
rod((XW + 0.52, -1.35, 0.75), (XW + 0.52, -1.35, 0.765), 0.07, DARK, sides=10)
rod((XW + 0.52, -1.35, 0.765), (XW + 0.5, -1.35, 0.94), 0.01, (190, 190, 195))
rod((XW + 0.49, -1.35, 0.94), (XW + 0.56, -1.35, 0.97), 0.028, (50, 50, 54), sides=9)
box((XW + 0.34, -0.66, 0.75), (XW + 0.58, -0.44, 0.815), STEEL, (180, 60, 44))
for a, b in (((XW + 0.39, -0.63, 0.85), (XW + 0.39, -0.47, 0.85)),):
    rod(a, b, 0.022, (180, 60, 44))
    for q in (a, b):
        rod((q[0], q[1], 0.815), (q[0], q[1], 0.85), 0.026, (180, 60, 44))
for k in range(8):
    a, b = (XW + 0.34 - 0.012 * (k % 2), -0.63 + 0.0 * k, 0.83 - 0.011 * k), (XW + 0.34 - 0.012 * ((k + 1) % 2), -0.63, 0.819 - 0.011 * k)
    rod(a, b, 0.006, DARK, sides=3, caps=False)
m.face([(XW + 0.4, -0.98, 0.752), (XW + 0.62, -0.98, 0.752), (XW + 0.62, -0.68, 0.752), (XW + 0.4, -0.68, 0.752)], (0, 0, 1), WHITE, (236, 232, 214))
rod((XW + 0.46, -0.93, 0.758), (XW + 0.58, -0.8, 0.758), 0.006, (30, 40, 120), sides=4)
rod((XW + 0.55, -1.9, 0.75), (XW + 0.55, -1.9, 0.84), 0.04, (240, 236, 222), WHITE, sides=9)
# a desk lamp
rod((XW + 0.14, -2.0, 0.75), (XW + 0.14, -2.0, 0.775), 0.08, (40, 70, 60), sides=10)
rod((XW + 0.14, -2.0, 0.775), (XW + 0.2, -1.93, 1.13), 0.012, (40, 70, 60))
rod((XW + 0.2, -1.93, 1.16), (XW + 0.3, -1.84, 1.07), 0.04, (40, 70, 60), sides=10, end_radius=0.09, caps=False, inside=True)
# above the desk: the call signs, the clock and the roster
card((XW + 0.006, -0.72, 1.6), (1, 0, 0), 0.34, CALLS)
card((XW + 0.006, -2.35, 1.52), (1, 0, 0), 0.34, ROSTER)
rod((XW, -1.3, 1.85), (XW + 0.035, -1.3, 1.85), 0.17, DARK, sides=18)
rod((XW + 0.035, -1.3, 1.85), (XW + 0.037, -1.3, 1.85), 0.15, (242, 240, 230), WHITE, sides=18)
for a, length, thick in ((math.radians(120), 0.085, 0.008), (math.radians(12), 0.125, 0.005)):
    rod((XW + 0.042, -1.3, 1.85), (XW + 0.042, -1.3 + math.cos(a) * length, 1.85 + math.sin(a) * length), thick, DARK, sides=4)


def folding_chair(x, y, look, colour=(60, 110, 122)):
    """A steel chair with a painted seat. The sitter looks in the direction `look`, in degrees, and the back is behind them."""
    a = math.radians(look)
    ahead, across = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    at = lambda f, s, z: np.array((x, y, z)) + ahead * f + across * s
    for s in (-0.19, 0.19):
        rod(at(0.2, s, 0), at(-0.2, s, 0.9), 0.014, (170, 175, 182))
        rod(at(-0.2, s, 0), at(0.16, s, 0.43), 0.014, (170, 175, 182))
    for k, (f0, f1) in enumerate(((-0.19, -0.06), (-0.055, 0.075), (0.08, 0.2))):
        m.face([at(f0, -0.2, 0.455), at(f1, -0.2, 0.455), at(f1, 0.2, 0.455), at(f0, 0.2, 0.455)], (0, 0, 1), WHITE, colour)
        m.face([at(f0, -0.2, 0.43), at(f1, -0.2, 0.43), at(f1, 0.2, 0.43), at(f0, 0.2, 0.43)], (0, 0, -1), WHITE, colour)
    back = [at(-0.166, -0.21, 0.72), at(-0.166, 0.21, 0.72), at(-0.197, 0.21, 0.9), at(-0.197, -0.21, 0.9)]
    m.face(back, ahead, WHITE, colour)
    m.face(back, -ahead, WHITE, tuple(int(c * 0.8) for c in colour))
    for low, high in ((at(-0.2, -0.21, 0), at(0.2, 0.21, 0.455)), (at(-0.21, -0.21, 0.455), at(-0.15, 0.21, 0.9))):
        m.solid(np.minimum(low, high), np.maximum(low, high))


CHAIR = (-1.27, -0.92)
folding_chair(*CHAIR, 180)
m.face([(-1.0, -2.3, 0.004), (0.55, -2.3, 0.004), (0.55, -0.6, 0.004), (-1.0, -0.6, 0.004)], (0, 0, 1), WHITE, (128, 62, 52))
m.face([(-0.9, -2.2, 0.006), (0.45, -2.2, 0.006), (0.45, -0.7, 0.006), (-0.9, -0.7, 0.006)], (0, 0, 1), WHITE, (96, 74, 62))
for x in (-0.3, 0.02):  # the lockers, on the wall to the warm room, away from the window
    front = B_C + THICK + 0.42
    box((x, B_C + THICK, 0), (x + 0.3, front, 1.82), STEEL, (96, 112, 130))
    for z in (1.55, 1.6, 1.65):
        box((x + 0.08, front, z), (x + 0.22, front + 0.008, z + 0.015), STEEL, (40, 44, 50))
    box((x + 0.23, front, 0.95), (x + 0.26, front + 0.02, 1.08), STEEL, (210, 212, 216))
m.solid((-0.3, B_C + THICK, 0), (0.32, B_C + THICK + 0.44, 1.82))
# ---- the small table where lunch is eaten, on the window side and clear of the window
LUNCH = (2.09, -0.1)
around(LUNCH, 0.31, 0.45, 0.70, 0.74, WHITE, (206, 196, 160))
for dx in (-0.25, 0.25):
    for dy in (-0.4, 0.4):
        rod((LUNCH[0] + dx, LUNCH[1] + dy, 0), (LUNCH[0] + dx, LUNCH[1] + dy, 0.70), 0.018, (150, 154, 160))
m.solid((LUNCH[0] - 0.31, LUNCH[1] - 0.45, 0), (LUNCH[0] + 0.31, LUNCH[1] + 0.45, 0.74))
rod((1.82, -0.1, 0.74), (1.82, -0.1, 0.755), 0.12, (240, 238, 228), WHITE, sides=14)
around((1.82, -0.1), 0.055, 0.05, 0.755, 0.8, WHITE, (196, 140, 80))  # a sandwich
rod((1.93, 0.13, 0.74), (1.93, 0.13, 0.83), 0.04, (214, 66, 52), WHITE, sides=9)
rod((2.14, -0.27, 0.74), (2.14, -0.27, 1.05), 0.045, (60, 110, 80), STEEL, sides=10)  # a flask
rod((2.14, -0.27, 1.05), (2.14, -0.27, 1.1), 0.03, (190, 192, 196), STEEL, sides=10)
m.solid((2.08, -0.33, 0.74), (2.2, -0.21, 1.1))
folding_chair(1.4, -0.1, 0, (156, 74, 50))
# ---- a filing cabinet and binoculars beside the window
box((1.86, B_C + THICK, 0), (XE, -2.62, 1.32), STEEL, (130, 140, 128))
for k in range(4):
    z = 0.06 + 0.31 * k
    box((1.845, B_C + THICK + 0.03, z), (1.86, -2.65, z + 0.27), STEEL, (142, 152, 140))
    box((1.825, -3.05, z + 0.17), (1.845, -2.87, z + 0.2), STEEL, (210, 212, 216))
m.solid((1.86, B_C + THICK, 0), (XE, -2.62, 1.32))
for y in (-3.02, -2.9):
    rod((2.05, y, 1.32), (2.05, y, 1.42), 0.045, DARK, sides=9)
    rod((2.05, y, 1.42), (2.05, y, 1.48), 0.03, DARK, sides=9)
around((2.05, -2.96), 0.025, 0.05, 1.37, 1.41, STEEL, DARK)
# two handsets in their charger on a shelf, on the wall to the trail room
box((-1.5, A_B - 0.2, 1.12), (-0.5, A_B, 1.15), WOOD, DARKWOOD)
box((-1.35, A_B - 0.15, 1.15), (-0.85, A_B - 0.02, 1.21), STEEL, (70, 72, 78))
for x in (-1.25, -1.1, -0.95):
    box((x - 0.04, A_B - 0.12, 1.19), (x + 0.04, A_B - 0.05, 1.38), STEEL, (36, 36, 40))
    rod((x + 0.02, A_B - 0.085, 1.38), (x + 0.02, A_B - 0.085, 1.5), 0.008, DARK, sides=4)
# on the other wall, a large photo of the mountain
card((-1.2, B_C + THICK + 0.022, 1.45), (0, 1, 0), 1.1, (0, 0, 512, 384), 'ar_chphotos', (1024, 1024))
frame((-1.2, B_C + THICK, 1.45), (0, 1, 0), 1.1, 0.825, edge=0.025, deep=0.034)

# ================================================================ the warm room
STOVE = np.array((1.42, -6.7))             # right under the pipe on the roof
around(STOVE, 0.48, 0.48, 0, 0.02, STEEL, (70, 70, 74))
for a in np.arange(4) * math.pi / 2 + math.pi / 4:
    rod((STOVE[0] + 0.2 * math.cos(a), STOVE[1] + 0.2 * math.sin(a), 0.02), (STOVE[0] + 0.17 * math.cos(a), STOVE[1] + 0.17 * math.sin(a), 0.16), 0.025, DARK)
rod((*STOVE, 0.15), (*STOVE, 0.34), 0.21, (48, 46, 46), sides=14, end_radius=0.28)
rod((*STOVE, 0.34), (*STOVE, 0.62), 0.28, (48, 46, 46), sides=14, caps=False)
rod((*STOVE, 0.62), (*STOVE, 0.74), 0.28, (48, 46, 46), sides=14, end_radius=0.17, caps=False)
rod((*STOVE, 0.74), (*STOVE, 0.76), 0.2, (60, 58, 58), sides=14)
rod((*STOVE, 0.76), (*STOVE, H), 0.075, (52, 50, 50), sides=10, caps=False)
rod((*STOVE, H - 0.04), (*STOVE, H), 0.13, (90, 90, 94), sides=12)
rod((*STOVE, 1.5), (*STOVE, 1.53), 0.09, (30, 30, 30), sides=10)
# the door with the fire behind its bars, towards the chairs
x = STOVE[0] - 0.285
box((x - 0.012, STOVE[1] - 0.13, 0.34), (x + 0.02, STOVE[1] + 0.13, 0.6), STEEL, (32, 30, 30))
m.face([(x - 0.014, STOVE[1] - 0.09, 0.38), (x - 0.014, STOVE[1] + 0.09, 0.38), (x - 0.014, STOVE[1] + 0.09, 0.55), (x - 0.014, STOVE[1] - 0.09, 0.55)],
       (-1, 0, 0), WHITE, (255, 140, 40), light=1.5)
for dy in (-0.05, 0.0, 0.05):
    box((x - 0.022, STOVE[1] + dy - 0.008, 0.37), (x - 0.014, STOVE[1] + dy + 0.008, 0.56), STEEL, DARK)
rod((STOVE[0] - 0.05, STOVE[1] + 0.16, 0.76), (STOVE[0] - 0.05, STOVE[1] + 0.16, 0.9), 0.08, (70, 110, 160), sides=10, end_radius=0.06)  # kettle
rod((STOVE[0] - 0.05, STOVE[1] + 0.16, 0.9), (STOVE[0] - 0.05, STOVE[1] + 0.16, 0.93), 0.02, DARK)
rod((STOVE[0] - 0.12, STOVE[1] + 0.16, 0.83), (STOVE[0] - 0.2, STOVE[1] + 0.16, 0.89), 0.014, (70, 110, 160), sides=5)
m.solid((STOVE[0] - 0.31, STOVE[1] - 0.31, 0), (STOVE[0] + 0.31, STOVE[1] + 0.31, 1.0))
m.solid((STOVE[0] - 0.09, STOVE[1] - 0.09, 1.0), (STOVE[0] + 0.09, STOVE[1] + 0.09, H))
# split wood in a crate against the window wall
for low, high in (((1.9, -7.95, 0), (XE, -7.92, 0.4)), ((1.9, -7.28, 0), (XE, -7.25, 0.4)), ((1.9, -7.92, 0), (1.93, -7.28, 0.4))):
    box(low, high, WOOD, DARKWOOD)
for row in range(4):
    for k in range(5 - row % 2):
        y = -7.85 + 0.125 * k + 0.06 * (row % 2)
        rod((1.95, y, 0.07 + 0.1 * row), (2.36, y, 0.07 + 0.1 * row), 0.057, (222, 180, 128), WOOD, sides=7)
m.solid((1.9, -7.95, 0), (XE, -7.25, 0.45))

# ---- the cot, its head at the end wall
COT = (XW + 0.02, XW + 0.88, YS + 0.06, YS + 2.11)
for x in (COT[0] + 0.03, COT[1] - 0.03):
    rod((x, COT[2], 0.42), (x, COT[3], 0.42), 0.022, (110, 116, 100))
    for y in (COT[2] + 0.04, (COT[2] + COT[3]) / 2, COT[3] - 0.04):
        rod((x, y, 0), (x, y, 0.42), 0.02, (110, 116, 100))
box((COT[0], COT[2], 0.40), (COT[1], COT[3], 0.50), WHITE, (150, 156, 122))
box((COT[0] - 0.005, COT[2] + 0.62, 0.34), (COT[1] + 0.012, COT[3] - 0.04, 0.53), WHITE, (148, 62, 52))
for y in (COT[2] + 0.9, COT[2] + 1.02):
    box((COT[0] - 0.008, y, 0.34), (COT[1] + 0.016, y + 0.05, 0.533), WHITE, (214, 200, 170))
box((COT[0] + 0.14, COT[2] + 0.1, 0.50), (COT[1] - 0.14, COT[2] + 0.46, 0.6), WHITE, (232, 228, 216))
m.solid((COT[0], COT[2], 0), (COT[1], COT[3], 0.55))

# ---- the rack with two stretchers
RY = (-6.35, -4.35)
for y in (RY[0] + 0.25, RY[1] - 0.25):
    box((XW, y - 0.025, 0.1), (XW + 0.04, y + 0.025, 1.75), STEEL, (90, 92, 96))
    for z in (0.45, 1.2):
        box((XW + 0.04, y - 0.025, z), (XW + 0.56, y + 0.025, z + 0.035), STEEL, (90, 92, 96))
for z in (0.45, 1.2):
    for x in (XW + 0.08, XW + 0.54):
        rod((x, RY[0] - 0.1, z + 0.065), (x, RY[1] + 0.1, z + 0.065), 0.024, (185, 190, 196))
    box((XW + 0.1, RY[0] + 0.1, z + 0.04), (XW + 0.52, RY[1] - 0.1, z + 0.075), WHITE, ORANGE)
    for y in (-5.85, -5.35, -4.85):
        box((XW + 0.095, y, z + 0.036), (XW + 0.525, y + 0.07, z + 0.082), WHITE, (44, 44, 48))
    rod((XW + 0.1, RY[0] + 0.28, z + 0.17), (XW + 0.52, RY[0] + 0.28, z + 0.17), 0.1, (150, 40, 36), WHITE, sides=11)
m.solid((XW, RY[0] - 0.12, 0), (XW + 0.58, RY[1] + 0.12, 1.3))


# ---- ropes on pegs
def coil(y, z, colour, radius=0.2, x=XW):
    for turn_, (r, out) in enumerate(((radius, 0.04), (radius - 0.03, 0.05), (radius - 0.055, 0.065), (radius - 0.012, 0.08), (radius - 0.04, 0.095), (radius + 0.008, 0.07))):
        ring = [(x + out + 0.004 * (k % 2), y + r * 0.8 * math.cos(k * math.pi / 7), z + r * math.sin(k * math.pi / 7)) for k in range(15)]
        for a, b in zip(ring, ring[1:]):
            rod(a, b, 0.016, colour, WHITE, sides=4, caps=False)
    rod((x, y, z + radius - 0.02), (x + 0.14, y, z + radius - 0.02), 0.018, DARKWOOD, WOOD)
    box((x + 0.04, y - 0.035, z - radius - 0.01), (x + 0.11, y + 0.035, z - radius + 0.05), WHITE, (44, 44, 48))


coil(-3.95, 1.5, (212, 62, 40))
coil(-3.95, 0.9, (60, 120, 70))
coil(-6.85, 1.5, (50, 90, 170))
# ---- helmets and lamps on a shelf over the cot, the first aid cabinet and snowshoes on the end wall
box((XW, -8.4, 1.62), (XW + 0.34, -7.2, 1.65), WOOD, DARKWOOD)
for y, colour in ((-8.2, (230, 230, 225)), (-7.8, ORANGE), (-7.4, (230, 230, 225))):
    rod((XW + 0.17, y, 1.65), (XW + 0.17, y, 1.72), 0.135, colour, WHITE, sides=12, end_radius=0.115, caps=False)
    rod((XW + 0.17, y, 1.72), (XW + 0.17, y, 1.79), 0.115, colour, WHITE, sides=12, end_radius=0.04)
    rod((XW + 0.29, y, 1.69), (XW + 0.33, y, 1.69), 0.03, DARK, sides=8)
box((-0.45, YS, 1.15), (0.25, YS + 0.2, 1.85), WHITE, (232, 232, 228))
card((-0.1, YS + 0.202, 1.55), (0, 1, 0), 0.34, CROSS)
box((0.14, YS + 0.2, 1.42), (0.17, YS + 0.22, 1.55), STEEL)


def snowshoe(x, z, lean):
    y = YS + 0.035
    ring = [(x + 0.14 * math.sin(a) + lean * 0.42 * math.cos(a), y, z + 0.42 * math.cos(a)) for a in np.arange(15) * math.pi / 7]
    for a, b in zip(ring, ring[1:]):
        rod(a, b, 0.017, (190, 140, 90), WOOD, sides=4, caps=False)
    for dz in (-0.24, -0.08, 0.08, 0.24):
        rod((x - 0.125 + lean * dz, y, z + dz), (x + 0.125 + lean * dz, y, z + dz), 0.008, (150, 110, 70), WOOD, sides=3, caps=False)
    for dx in (-0.05, 0.05):
        rod((x + dx - lean * 0.3, y, z - 0.3), (x + dx + lean * 0.3, y, z + 0.3), 0.005, (150, 110, 70), WOOD, sides=3, caps=False)


snowshoe(-1.5, 1.45, 0.12)
snowshoe(-1.15, 1.45, -0.12)
for x in (0.75, 1.05):  # ice axes
    rod((x, YS + 0.04, 0.85), (x, YS + 0.04, 1.55), 0.018, (196, 150, 96), WOOD)
    rod((x - 0.12, YS + 0.04, 1.55), (x + 0.09, YS + 0.04, 1.57), 0.018, (170, 175, 182))
    rod((x - 0.12, YS + 0.04, 1.55), (x - 0.17, YS + 0.04, 1.49), 0.012, (170, 175, 182), sides=4)
    rod((x, YS + 0.04, 0.85), (x, YS + 0.04, 0.78), 0.012, (170, 175, 182), sides=4)
box((0.65, YS, 1.38), (1.18, YS + 0.035, 1.43), WOOD, DARKWOOD)
box((XE - 0.04, -8.3, 1.3), (XE, -6.95, 1.38), WOOD, DARKWOOD)  # a rail with wet socks over the wood
for y, colour in ((-8.15, (170, 60, 50)), (-7.9, (70, 100, 140)), (-7.45, (190, 180, 160)), (-7.2, (190, 180, 160))):
    box((XE - 0.075, y, 0.97), (XE - 0.045, y + 0.13, 1.34), WHITE, colour)
    box((XE - 0.08, y + 0.08, 0.97), (XE - 0.04, y + 0.2, 1.06), WHITE, colour)


def turn(degrees):
    a = math.radians(degrees)
    return np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))


def stand(number, x, y, degrees=0, z=0.0):
    """A model of the game, turned counter-clockwise, with the middle of its outline at (x, y) and its underside z over the floor."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), turn(degrees), number=number)
    v = np.vstack([q.v for q in thing.parts]) @ turn(degrees)
    thing.position = p.world(np.array((x, y, F + z)) - (*((v.min(0) + v.max(0))[:2] / 2), v.min(0)[2]))[0]
    thing.rows = turn(degrees) @ building.rows
    p.room.append(thing)
    return thing


def high_end(number):
    """The direction, seen from the middle of a model, of its highest part: the back of a chair."""
    name, archive = assets.models()[number][:2]
    v = np.vstack([q.v for q in scene.Thing(name, archive, (0, 0, 0), np.eye(3), number=number).parts])
    top_ = v[v[:, 2] > v[:, 2].max() - 0.12]
    d = (top_.mean(0) - (v.min(0) + v.max(0)) / 2)[:2]
    return math.degrees(math.atan2(d[1], d[0]))


def armchair(number, at):
    """An armchair of the game that looks at the stove."""
    look = math.degrees(math.atan2(STOVE[1] - at[1], STOVE[0] - at[0]))
    stand(number, *at, look + 180 - high_end(number))
    m.solid((at[0] - 0.35, at[1] - 0.35, 0), (at[0] + 0.35, at[1] + 0.35, 0.5))
    return (math.cos(math.radians(look)), math.sin(math.radians(look)))


SEAT_A, SEAT_B = (0.42, -5.65), (0.42, -7.75)
LOOK_A = armchair(1759, SEAT_A)
LOOK_B = armchair(1735, SEAT_B)
# a small stool between them with two mugs
rod((0.35, -6.7, 0.42), (0.35, -6.7, 0.46), 0.19, (200, 160, 110), WOOD, sides=12)
for a in np.arange(3) * 2 * math.pi / 3:
    rod((0.35 + 0.15 * math.cos(a), -6.7 + 0.15 * math.sin(a), 0), (0.35 + 0.08 * math.cos(a), -6.7 + 0.08 * math.sin(a), 0.42), 0.022, DARKWOOD, WOOD)
for dx, colour in ((-0.06, (240, 236, 222)), (0.08, (48, 96, 150))):
    rod((0.35 + dx, -6.68, 0.46), (0.35 + dx, -6.68, 0.55), 0.04, colour, WHITE, sides=9)
m.solid((0.16, -6.89, 0), (0.54, -6.51, 0.46))
m.make()

sets.shelves(p, (XE - 0.01, -4.45, F), 180, units=2, levels=4, goods=('soup', 'preserves', 'parcels'), colour=(150, 155, 160), seed=4)
for y, columns in ((4.4, 1), (1.9, 1), (-1.35, 1), (-6.1, 1)):
    sets.ceiling_lamps(p, (0.0, y, F), 90, H, rows=1, columns=1, style='panel', colour=(255, 244, 214))

# ---- the door to the warm room, and the front door
inner = p.door('office', (1.665, B_C + THICK / 2, F), 180, (-92, 92))
door = p.door('steel', (DOOR_PLANE, 6.875, F), -90, (-95, 95))

# ---- the sign outside, beside the stairs
outside = sets.Set(p, 'sign', (0, 0, F), -90, 4)
m = outside.mesh
box((-2.53, 1.7, 0.66), (-2.48, 4.1, 1.5), WOOD, DARKWOOD)
card((-2.533, 2.9, 1.08), (-1, 0, 0), 2.3, BOARD)
p.wall_sign([m.part()], (0, 0, F), name='ar_rescue_sign')

# ---- the glass in the holes of the windows
v, t, uv, normal, panes = [], [], [], [], col.Collision('new', 0)
for s, e in WINDOWS:
    corners = np.array([(GLASS_X, s, SILL), (GLASS_X, e, SILL), (GLASS_X, e, HEAD), (GLASS_X, s, HEAD)])
    coords = [(0, 1), (1, 1), (1, 0), (0, 0)]
    for order, facing in (((0, 1, 2, 3), (1, 0, 0)), ((1, 0, 3, 2), (-1, 0, 0))):
        base = len(v)
        v += list(corners[list(order)])
        uv += [coords[i] for i in order]  # the same picture from both sides
        normal += [facing] * 4
        t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    panes.add_faces(corners, [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], 45)
day = np.tile(np.array((205, 205, 205, 255), np.uint8), (len(v), 1))
night = np.tile(np.array((115, 110, 100, 255), np.uint8), (len(v), 1))
pane = p.make([dff.Part(np.array(v), t, [0] * len(t), [dff.material('ar_chglass')], np.array(uv, float), np.array(normal, float), day, night, 'glass')],
              (0, 0, 0), panes, name='ar_rescue_glass')
pane.flags = 0x4  # drawn last

# ---- the building: the painted windows and door go, and everything inside the room
CUTS = [((XW + 0.001, YS - 0.001, 0.02), (XE - 0.001, YN + 0.001, F + H + 0.02)),
        ((-2.335, 5.9, F - 0.02), (XW + 0.05, 6.9, F + 2.09))] + [((XE - 0.02, s, SILL), (GLASS_X + 0.03, e, HEAD)) for s, e in WINDOWS]
# The painted windows go completely. Those of the door side face inwards, so nobody could ever see them from the street.
parts = [q.keep([i for i in range(len(q.t)) if q.texture(i) != 'des_hooswin2']) for q in building.parts]
solid = building.collision
for low, high in CUTS:
    parts = [cut.part(q, low, high) for q in parts]
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

p.opening((-2.5, DOOR[0], F), (XW, DOOR[1], F + DOOR_TOP), 0)
for s, e in WINDOWS:
    p.opening((XE, s, SILL), (2.52, e, HEAD), 0)  # the face of the wall. The pane is 1 cm before it

# ---- Open San Andreas, and what must work
low, high = p.world((XW, YS, F - 0.2))[0], p.world((XE, YN, F + H))[0]
low, high = np.minimum(low, high), np.maximum(low, high)
p.ini = '''[Indoor.ChiliadRescue]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=Mountain Rescue
Sky=12
Windows=1
''' % (*low, *high)
p.street = p.world((-3.3, 2.6, 0.1))[0]
spot = lambda x, y: p.world((x, y, F + 0.2))[0]
p.goals = {'inside the door': spot(-1.4, 6.4), 'at the hot chocolate': spot(0.0, 7.05), 'at the map': spot(-1.6, 3.0),
           'at the bench': spot(1.4, 3.1), 'at the radio desk': spot(-0.6, -1.2), 'at the lunch table': spot(0.8, -0.1),
           'by the stove': spot(1.0, -6.0), 'at the cot': spot(-1.0, -7.4), 'at the stretchers': spot(-1.2, -5.0),
           'at the shelves': spot(1.4, -4.4), 'at the end wall': spot(-0.7, -8.4)}

# ---- the camera that somebody lost, on the table of lost things. The game keeps its own camera 500 m from here.
CAMERA = p.world((LOSTAT[0] - 0.12, LOSTAT[1], F + 1.22))[0]
p.script('AR ChiliadRescue', people.pickups(b'ARCHIL', tuple(p.world((0, 4, F + 1.0))[0]), [(367, 36, tuple(CAMERA))]))

# ---- the person on duty, and a hiker now and then
h = life.Home(p)
for name, x, y, z in (('street', -3.3, 2.6, 0.01), ('landing', -3.2, 5.6, 0.76), ('porch', -3.1, 6.4, 0.76), ('door', -1.4, 6.4, F),
                      ('counter', 0.0, 7.0, F), ('entry', 1.2, 6.0, F), ('trail', 1.25, 4.4, F), ('bench', 1.3, 3.1, F),
                      ('lower', 1.2, 1.5, F), ('mapview', -1.5, 1.7, F), ('through', 1.1, 0.7, F), ('radio', 0.3, -1.0, F),
                      ('desk', -1.2, -0.3, F), ('lunch', 0.9, -1.4, F), ('passage', 1.2, -2.6, F), ('mid', 0.5, -0.4, F), ('warm', 1.2, -4.2, F),
                      ('chairs', 1.5, -5.8, F), ('cot', -0.9, -7.0, F), ('between', -0.95, -4.6, F)):
    h.point(name, x, y, z)
h.link('street', 'landing', 'porch', 'door', 'entry', 'counter')
h.link('entry', 'trail', 'bench', 'lower', 'mapview')
h.link('lower', 'through', 'radio', 'desk')
h.link('through', 'mid', 'passage', 'warm', 'chairs')
h.link('passage', 'lunch')
h.link('warm', 'between', 'cot')
h.spot('desk', 'desk', CHAIR, (-1, 0), 'at_table', F, up=0.085)
h.spot('lunch', 'lunch', (1.42, -0.1), (1, 0), 'eat', F, up=0.085)
h.spot('counter', 'counter', (0.0, 7.1), (0, 1), 'stand', F)
h.spot('map', 'mapview', (-1.65, 2.9), (-1, 0), 'look', F)
h.spot('bench', 'bench', (2.05, 3.1), (-1, 0), 'sit', F, up=0.075)
h.spot('armchair', 'chairs', SEAT_A, LOOK_A, 'sit', F, up=0.1)
h.spot('cot', 'cot', (XW + 0.45, YS + 1.08), (1, 0), 'sleep_left', F, up=-0.2)
h.away(-3.6, -14.0, 0.01)
h.away(-14.0, 2.6, 0.01)
h.away_during('MTBIKER')
h.person(161, 'man', {0: 'cot', 6: 'counter', 7: 'desk', 12: 'lunch', 13: 'map', 14: 'desk', 18: 'armchair', 20: 'desk', 23: 'cot'})
h.person(26, 'man', {0: 'out', 9: 'bench', 10: 'map', 11: 'counter', 12: 'out', 15: 'armchair', 17: 'bench', 18: 'out'})

eye = lambda x, y: p.world((x, y, F + 1.65))[0]
EYES = [eye(*q) for q in ((-1.5, 6.4), (1.2, 6.6), (0.6, 4.3), (1.2, 2.2), (-1.5, 1.8), (1.2, 0.9), (0.4, -1.4), (1.3, -2.7), (1.1, -4.4),
                          (0.9, -6.7), (-0.9, -8.0), (-1.2, -4.6))]

# x, y and z of the views are those of the building.
VIEWS = {'entry': ((1.9, 7.3, F + 1.75), (-0.9, 3.4, F + 0.7), 95), 'end': ((0.6, 4.6, F + 1.75), (0.0, 8.1, F + 0.9), 85),
         'mapwall': ((1.6, 4.6, F + 1.7), (-2.3, 3.4, F + 1.1), 80), 'bench': ((-1.9, 1.4, F + 1.7), (1.9, 3.8, F + 0.6), 80),
         'model': ((0.9, 1.3, F + 1.75), (-0.3, 3.1, F + 0.8), 65), 'lost': ((-0.1, 3.8, F + 1.8), (0.45, 5.25, F + 0.75), 60),
         'hooks': ((0.2, 6.6, F + 1.6), (-2.3, 7.7, F + 0.9), 75), 'radio': ((1.6, 0.4, F + 1.75), (-1.9, -1.8, F + 0.8), 80),
         'lunch': ((-1.0, -2.8, F + 1.75), (1.9, -0.2, F + 0.7), 85), 'desk': ((-0.1, -0.1, F + 1.6), (-2.2, -1.4, F + 0.85), 65),
         'warm': ((1.2, -3.6, F + 1.75), (-0.1, -7.4, F + 0.7), 90), 'stove': ((-1.4, -5.2, F + 1.7), (1.5, -7.0, F + 0.7), 75),
         'gear': ((0.9, -7.9, F + 1.75), (-2.0, -5.2, F + 0.9), 75), 'cot': ((1.2, -5.8, F + 1.75), (-1.4, -8.6, F + 0.8), 80),
         'door_in': ((0.3, 5.0, F + 1.6), (-2.3, 6.5, F + 1.0), 70), 'inner_door': ((0.0, -0.9, F + 1.6), (1.3, -3.4, F + 1.0), 70),
         'road': ((-13.0, 12.0, 3.2), (-1.0, 2.0, 1.6), 60), 'front': ((-7.5, 8.5, 2.4), (-2.3, 4.0, 1.5), 60),
         'back': ((12.0, -3.0, 3.0), (2.4, -1.0, 1.7), 65), 'look_in': ((4.6, 4.4, 2.3), (1.0, 2.6, 1.4), 60),
         'look_out': ((0.6, 3.1, F + 1.4), (6.0, 3.1, F + 1.3), 75)}
PLANS = {'plan_a': ((0.0, 4.4, 10.0), (0.0, 4.401, 0.0), 45), 'plan_b': ((0.0, -1.35, 7.5), (0.0, -1.349, 0.0), 45),
         'plan_c': ((0.0, -6.1, 8.5), (0.0, -6.099, 0.0), 45)}


def shot(name, size=(1600, 1000), swings=None):
    plan = name in PLANS
    e, target, fov = PLANS[name] if plan else VIEWS[name]
    return scene.picture(p.things(), p.world(e)[0], p.world(target)[0], size, fov, swings=swings,
                         cut=building.position[2] + F + 2.0 if plan else None)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'tmp'), exist_ok=True)
    if 'views' in sys.argv:
        for name in sys.argv[sys.argv.index('views') + 1:] or list(VIEWS) + list(PLANS):
            shot(name, swings=p if name in PLANS else None).save(os.path.join(OUT, 'tmp', name + '.png'))
    elif 'progress' in sys.argv:
        image = Image.new('RGB', (1600, 900), (30, 30, 30))
        for i, name in enumerate(('front', 'entry', 'mapwall', 'radio', 'warm', 'gear')):
            image.paste(shot(name, (533, 450)), (533 * (i % 3), 450 * (i // 3)))
        image.save(os.path.join(OUT, 'progress.png'))
    else:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
