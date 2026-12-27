"""The Well Stacked Pizza of Palomino Creek, run by a family that came from a village and shows it.

The room is our own and has the shape of the building. The counter of brick runs along the left half, with the open kitchen and
its oven behind it. Tables with checked cloths stand at the windows, the family room with the long table is to the right, and
the back wing has the restroom and the painted back door, which opens now.

Everything is in the frame of the building, which is not turned: +x is the street (east), +y is north. The counter, the seller
and the buy point have the arrangement of FDPIZA, turned by 90 degrees, so that Open San Andreas moves its shop into it.
The building is shared with the Ammu-Nation, so we continue with its building."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import ammu
import assets
import col
import cut
import dff
import pictures
import scene
import sets
import txd
from place import Place

p = Place('PizzaPalomino', 'sw_block01a', (2338, 71), 18800, shared=True, after='AmmuPalomino')
building = p.building
OUT_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'PizzaPalomino')

# ---------------------------------------------------------------------------------------------- the measures
F = 1.15                                   # floor, at the step of the back door. The porch is 3 cm lower
H = F + 3.2                                # ceiling. The low roof at the back is at 5.15
BACK, FRONT, SOUTH, NORTH = -12.35, -4.89, -3.0, 10.1      # inner faces
RECESS = -6.50                             # the inner face behind the porch of the street door
WING_BACK, WING_SOUTH = -15.43, 6.03
DOOR_Y = (2.84, 4.34)                      # the opening of the street door, as the building has it
DOOR_TOP = 3.62
SILL, HEAD = 1.94, 3.28                    # the windows of the building
BACK_DOOR = (-14.545, -13.655)             # x of its opening
BACK_TOP = F + 2.07
KITCHEN_END = 5.0                          # the wall between the kitchen and the family room, y
INNER = 6.35, 7.35                         # the doorway from the family room to the back wing, y
REST_WALL = 8.25                           # the wall of the restroom, y
REST_DOOR = (-13.53, -12.64)               # x of its opening
WAINSCOT = 1.0

# ---------------------------------------------------------------------------------------------- the shop script
# The first till of FDPIZA stands at this point. Its counter comes here, turned so that customers are towards the street.
ANCHOR_ROOM = (371.953, -117.969, 1000.477)
BX, BY = -9.75, -2.5
p.put([], 90, ANCHOR_ROOM, (BX, BY, F))


def of_room(x, y, z=1000.477):
    """Where a point of FDPIZA comes in the building."""
    return (BX - (y - ANCHOR_ROOM[1]), BY + (x - ANCHOR_ROOM[0]), F + (z - ANCHOR_ROOM[2]))


# ---------------------------------------------------------------------------------------------- textures
for name, archive in (('mp_apt1_woodpanel', 'contachou1_lae2'), ('ab_tile1', 'sweetsmain'), ('cj_wood5', 'cj_office'),
                      ('mp_gs_kitchwall', 'dr_gsnew'), ('sw_brick03', building.archive)):
    if txd.find(archive, name):
        p.texture(name, like=(archive, name))
PANEL, TILE, DARKWOOD, KITCHEN, BRICK = 'mp_apt1_woodpanel', 'ab_tile1', 'cj_wood5', 'mp_gs_kitchwall', 'sw_brick03'
WHITE, WOOD, STEEL = sets.WHITE, sets.WOOD, sets.STEEL


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def aged(picture, seed=1):
    noise = np.random.default_rng(seed).normal(0, 5, (picture.size[1], picture.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(picture, float) + noise, 0, 255).astype(np.uint8))


# Red and white checks, for the tablecloths and the half curtains.
checks = np.full((128, 128, 3), (228, 220, 205), float)
red = np.array((158, 36, 34), float)
for a in range(0, 128, 32):
    checks[a:a + 16] = (checks[a:a + 16] + red) / 2
    checks[:, a:a + 16] = (checks[:, a:a + 16] + red) / 2
p.texture('pp_check', aged(Image.fromarray(checks.astype(np.uint8))), plain=True)

# The window of the building, with glass that people can see through. The frames stay as they are.
window = np.array(Image.fromarray(txd.image(building.archive, 'newindow13')).convert('RGBA').resize((512, 512), Image.LANCZOS))
window[..., 3] = 255
for x0, x1 in ((30, 168), (190, 330), (351, 491)):
    for y0, y1 in ((21, 127), (143, 249), (267, 372), (388, 489)):
        window[y0:y1, x0:x1, 3] = 45
p.texture('pp_window', Image.fromarray(window, 'RGBA').resize((256, 256), Image.LANCZOS), plain=True)


# ---------------------------------------------------------------------------------------------- the shell
shell = sets.Set(p, 'shell', (0, 0, 0), -90, 0)
m = shell.mesh
faces_solid = []                            # (corners) of walls, for the collision


def rectangles(a1, z1, holes):
    """The parts of a wall of length a1 from F to z1 around its holes (from s, to s, from z, to z)."""
    edges = sorted({0.0, a1, *(v for h in holes for v in h[:2] if 0 < v < a1)})
    for a, b in zip(edges, edges[1:]):
        heights = sorted({F, z1, *(v for h in holes if h[0] < b - 1e-6 and h[1] > a + 1e-6 for v in h[2:] if F < v < z1)})
        for c, d in zip(heights, heights[1:]):
            if not any(h[0] <= a + 1e-6 and h[1] >= b - 1e-6 and h[2] <= c + 1e-6 and h[3] >= d - 1e-6 for h in holes):
                yield a, b, c, d


def wall(a, b, inside, holes=(), style='room'):
    """An upright wall from a to b (x, y), seen from the side of the point `inside`, with its collision.
    holes: (from, to, low, high) along the wall from a. style: 'room' has wood below and plaster above, 'tiles' is the kitchen."""
    a, b = np.array(a, float), np.array(b, float)
    length = np.linalg.norm(b - a)
    along = (b - a) / length
    normal = np.array((-along[1], along[0], 0.0))
    if normal[:2] @ (np.array(inside) - a) < 0:
        normal = -normal
    across = np.cross((0, 0, 1), normal)[:2]           # the direction to the right for someone who looks at the wall
    at = lambda s, z: (*(a + along * s), z)
    bands = ((F + WAINSCOT, 'wood'), (H, 'plaster')) if style == 'room' else ((F + 2.0, 'tiles'), (H, 'plaster'))
    for s0, s1, z0, z1 in rectangles(length, H, holes):
        under = F
        for top, kind in bands:
            low, high = max(under, z0), min(top, z1)
            under = top
            if high <= low + 1e-6:
                continue
            corners = [at(s0, low), at(s1, low), at(s1, high), at(s0, high)]
            u = [float((a + along * s) @ across) for s in (s0, s1, s1, s0)]
            zs = (low, low, high, high)
            if kind == 'wood':          # the lower half of the picture is the panelling
                uv = [(k / 2.0, 1.0 - 0.5 * (q - F) / WAINSCOT) for k, q in zip(u, zs)]
                m.face(corners, normal, PANEL, (255, 250, 240), uv=np.array(uv))
            elif kind == 'plaster':     # and the upper half is the plaster
                bottom = bands[0][0]
                uv = [(k / 3.0, 0.47 - 0.45 * (q - bottom) / (H - bottom)) for k, q in zip(u, zs)]
                m.face(corners, normal, PANEL, (255, 244, 220), uv=np.array(uv), light=1.05)
            else:
                m.face(corners, normal, KITCHEN, (240, 236, 225), 1.6)
        faces_solid.append([at(s0, z0), at(s1, z0), at(s1, z1), at(s0, z1)])


def span(y0, y1, z0=F, z1=DOOR_TOP):
    return (y0, y1, z0, z1)


# The street front, from south to north, with the porch of the door and its two angled windows.
S1, S2 = (FRONT, 1.64), (RECESS, 2.47)
N1, N2 = (RECESS, 4.69), (FRONT, 5.463)
FRONT_GLASS = [(-2.09, 1.52), (5.59, 9.20)]            # y of the two large windows


def inner_of(point, a, b):
    """How far along the line from a to b a point is that lies 0.13 m outside of it."""
    a, b = np.array(a), np.array(b)
    return float((np.array(point) - a) @ (b - a) / np.linalg.norm(b - a))


SOUTH_SPAN = sorted(inner_of(q, S1, S2) for q in ((-4.97, 1.82), (-6.16, 2.44)))
NORTH_SPAN = sorted(inner_of(q, N1, N2) for q in ((-6.15, 4.72), (-4.95, 5.30)))
inside = (-9.0, 3.6)
wall((FRONT, SOUTH), S1, inside, [(FRONT_GLASS[0][0] - SOUTH, min(FRONT_GLASS[0][1], 1.64) - SOUTH, SILL, HEAD)])
wall(S1, S2, inside, [(*SOUTH_SPAN, SILL, HEAD)])
wall(S2, (RECESS, 4.69), inside, [(DOOR_Y[0] - 2.47, DOOR_Y[1] - 2.47, F, DOOR_TOP)])
wall(N1, N2, inside, [(*NORTH_SPAN, SILL, HEAD)])
wall(N2, (FRONT, NORTH), inside, [(FRONT_GLASS[1][0] - N2[1], FRONT_GLASS[1][1] - N2[1], SILL, HEAD)])
wall((FRONT, SOUTH), (BX + 0.49, SOUTH), (-7, 0))
wall((BX + 0.49, SOUTH), (BACK, SOUTH), (-11, 0), style='tiles')
wall((BACK, SOUTH), (BACK, KITCHEN_END), (-11, 0), style='tiles')
# The wall between the kitchen and the family room.
END = BX + 0.49
wall((BACK, KITCHEN_END), (END, KITCHEN_END), (-11, 0), style='tiles')
wall((BACK, KITCHEN_END + 0.12), (END, KITCHEN_END + 0.12), (-11, 8))
wall((END, KITCHEN_END), (END, KITCHEN_END + 0.12), (-7, 5.06))
# The family room and the back wing.
wall((FRONT, NORTH), (BACK, NORTH), (-8, 8))
THIN = BACK - 0.1
wall((BACK, KITCHEN_END + 0.12), (BACK, NORTH), (-9, 8), [(INNER[0] - KITCHEN_END - 0.12, INNER[1] - KITCHEN_END - 0.12, F, BACK_TOP)])
wall((THIN, WING_SOUTH), (THIN, REST_WALL), (-14, 7), [(INNER[0] - WING_SOUTH, INNER[1] - WING_SOUTH, F, BACK_TOP)])
for y, at_ in ((INNER[0], INNER[1]), (INNER[1], INNER[0])):
    wall((THIN, y), (BACK, y), (BACK - 0.05, at_))
wall((WING_BACK, WING_SOUTH), (THIN, WING_SOUTH), (-14, 7), [(BACK_DOOR[0] - WING_BACK, BACK_DOOR[1] - WING_BACK, F, BACK_TOP)])
wall((WING_BACK, WING_SOUTH), (WING_BACK, REST_WALL), (-14, 7))
wall((WING_BACK, REST_WALL), (THIN, REST_WALL), (-14, 7), [(REST_DOOR[0] - WING_BACK, REST_DOOR[1] - WING_BACK, F, BACK_TOP)])
wall((WING_BACK, REST_WALL + 0.1), (THIN, REST_WALL + 0.1), (-14, 9), [(REST_DOOR[0] - WING_BACK, REST_DOOR[1] - WING_BACK, F, BACK_TOP)], style='tiles')
wall((WING_BACK, REST_WALL + 0.1), (WING_BACK, NORTH), (-14, 9), style='tiles')
wall((WING_BACK, NORTH), (THIN, NORTH), (-14, 9), style='tiles')
wall((THIN, REST_WALL), (THIN, NORTH), (-14, 9), style='tiles')
for x, to in ((REST_DOOR[0], REST_DOOR[1]), (REST_DOOR[1], REST_DOOR[0])):
    wall((x, REST_WALL), (x, REST_WALL + 0.1), (to, REST_WALL + 0.05))
# Wooden casings round the two doorways in the thin walls, on the side that people come from.
for y0, y1, z0, z1 in ((INNER[0] - 0.08, INNER[0], F, BACK_TOP + 0.08), (INNER[1], INNER[1] + 0.08, F, BACK_TOP + 0.08),
                       (*INNER, BACK_TOP, BACK_TOP + 0.08)):
    m.box((BACK, y0, z0), (BACK + 0.035, y1, z1), DARKWOOD, (200, 175, 155), skip='x')
for x0, x1, z0, z1 in ((REST_DOOR[0] - 0.08, REST_DOOR[0], F, BACK_TOP + 0.08), (REST_DOOR[1], REST_DOOR[1] + 0.08, F, BACK_TOP + 0.08),
                       (*REST_DOOR, BACK_TOP, BACK_TOP + 0.08)):
    m.box((x0, REST_WALL - 0.02, z0), (x1, REST_WALL, z1), DARKWOOD, (200, 175, 155), skip='Y')
# The dark wood: a rail above the panelling.
trim = dict(texture=DARKWOOD, colour=(215, 190, 170))


def rail(a, b, inside_, z=F + WAINSCOT, high=0.06, deep=0.03):
    a, b = np.array(a, float), np.array(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    n = np.array((-along[1], along[0]))
    if n @ (np.array(inside_) - a) < 0:
        n = -n
    q = [(*a, z), (*b, z), (*(b + n * deep), z), (*(a + n * deep), z)]
    q = np.array(q, float)
    m.face(q + (0, 0, high / 2), (0, 0, 1), **trim)
    m.face(q - (0, 0, high / 2), (0, 0, -1), **trim)
    m.face([(*(a + n * deep), z - high / 2), (*(b + n * deep), z - high / 2), (*(b + n * deep), z + high / 2),
            (*(a + n * deep), z + high / 2)], (*n, 0), **trim)


for a, b, i in (((FRONT, SOUTH), S1, inside), (S1, S2, inside), ((N1[0], N1[1]), N2, inside), (N2, (FRONT, NORTH), inside),
                ((FRONT, SOUTH), (END, SOUTH), (-7, 0)), ((FRONT, NORTH), (BACK, NORTH), (-8, 8)),
                ((BACK, KITCHEN_END + 0.12), (END, KITCHEN_END + 0.12), (-11, 8))):
    rail(a, b, i)

# Floor of terracotta tiles and a ceiling of plaster with dark beams.
FLOOR_PIECES = [[(BACK, SOUTH), (RECESS, SOUTH), (RECESS, NORTH), (BACK, NORTH)],
                [(RECESS, SOUTH), (FRONT, SOUTH), (FRONT, 1.64), (RECESS, 1.64)],
                [(RECESS, 1.64), (FRONT, 1.64), (RECESS, 2.47)],
                [(RECESS, N2[1]), N2, (FRONT, NORTH), (RECESS, NORTH)],
                [N1, N2, (RECESS, N2[1])],
                [(WING_BACK, WING_SOUTH), (BACK, WING_SOUTH), (BACK, NORTH), (WING_BACK, NORTH)]]
for piece in FLOOR_PIECES:
    m.face([(x, y, F) for x, y in piece], (0, 0, 1), TILE, (196, 112, 82), 1.3)
    m.face([(x, y, H) for x, y in piece], (0, 0, -1), WHITE, (250, 240, 222), 2.4, light=1.2)
    faces_solid.append([(x, y, F) for x, y in piece])
    faces_solid.append([(x, y, H) for x, y in piece])
for y in (-1.0, 1.45, 7.1, 8.8):
    for x0, x1 in ((BACK, RECESS), (RECESS, FRONT)):
        if x0 == RECESS and 1.5 < y < 5.4:
            continue
        m.box((x0, y - 0.08, H - 0.16), (x1, y + 0.08, H), DARKWOOD, (190, 160, 135), 1.2, skip='Z')
m.box((BACK, 3.95 - 0.08, H - 0.16), (RECESS, 3.95 + 0.08, H), DARKWOOD, (190, 160, 135), 1.2, skip='Z')
# The riser of the step between the porch and our floor.
m.face([(RECESS, DOOR_Y[0], 1.12), (RECESS, DOOR_Y[1], 1.12), (RECESS, DOOR_Y[1], F), (RECESS, DOOR_Y[0], F)], (1, 0, 0), STEEL)
# The casing of the street door.
SEEN = DOOR_Y[0] + 0.03, DOOR_Y[1] - 0.03, DOOR_TOP - 0.04      # the casing overlaps the door a little on three sides
for y0, y1, z0, z1 in ((DOOR_Y[0] - 0.09, SEEN[0], F, DOOR_TOP + 0.09), (SEEN[1], DOOR_Y[1] + 0.09, F, DOOR_TOP + 0.09),
                       (SEEN[0], SEEN[1], SEEN[2], DOOR_TOP + 0.09)):
    m.box((RECESS - 0.012, y0, z0), (-6.32, y1, z1), DARKWOOD, (200, 175, 155))  # proud of the wall, or the two faces flicker


def reveals(a, b, inward, depth):
    """The sides, the sill and the head of a window: from its two ends a, b (x, y) in the plane of the glass, `depth` inwards."""
    a, b, n = np.array(a, float), np.array(b, float), np.array(inward, float)
    n /= np.linalg.norm(n)
    along = (b - a) / np.linalg.norm(b - a)
    cream = dict(texture=WHITE, colour=(236, 228, 208))
    for q, way in ((a, along), (b, -along)):
        m.face([(*q, SILL), (*(q + n * depth), SILL), (*(q + n * depth), HEAD), (*q, HEAD)], (*way, 0), **cream)
    for z, up, look in ((SILL, 1, dict(texture=DARKWOOD, colour=(215, 190, 170))), (HEAD, -1, cream)):
        m.face([(*a, z), (*b, z), (*(b + n * depth), z), (*(a + n * depth), z)], (0, 0, up), **look)


GLASS = []          # (a, b, inward) of each window, in its own plane
for y0, y1 in FRONT_GLASS:
    GLASS.append(((-4.773, y0), (-4.773, y1), (-1, 0)))
GLASS += [((-4.97, 1.82), (-6.16, 2.44), (-0.46, -0.89)), ((-6.15, 4.72), (-4.95, 5.30), (-0.43, 0.90))]
def depth_of(a, n, on_wall):
    """How far our wall, through the point on_wall, is from the glass."""
    return float((np.array(on_wall) - a) @ (np.array(n) / np.linalg.norm(n)))


DEPTHS = [depth_of(a, n, on_wall) for (a, b, n), on_wall in zip(GLASS, ((FRONT, 0), (FRONT, 0), S1, N1))]
for (a, b, n), deep in zip(GLASS, DEPTHS):
    reveals(a, b, n, deep)


def curtain(a, b, inward, deep, out=0.05):
    """A half curtain of the checked cloth on a brass rod, in folds, inside of a window."""
    a, b, n = np.array(a, float), np.array(b, float), np.array(inward, float)
    n /= np.linalg.norm(n)
    length = np.linalg.norm(b - a)
    along = (b - a) / length
    base = a + n * (deep + out)
    top, bottom = SILL + 0.45, SILL - 0.04
    m.rod((*(base + along * 0.02), top), (*(base + along * (length - 0.02)), top), 0.012, STEEL, (200, 165, 90), sides=6)
    steps = max(int(length / 0.14), 4)
    for i in range(steps):
        s0, s1 = length * i / steps, length * (i + 1) / steps
        q0, q1 = base + along * s0 + n * (0.03 if i % 2 else 0), base + along * s1 + n * (0 if i % 2 else 0.03)
        corners = np.array([(*q0, bottom), (*q1, bottom), (*q1, top - 0.015), (*q0, top - 0.015)])
        uv = np.array([(s0 / 0.4, 1.0), (s1 / 0.4, 1.0), (s1 / 0.4, 0.0), (s0 / 0.4, 0.0)])
        face_normal = np.cross(corners[1] - corners[0], corners[3] - corners[0])
        for side in (face_normal, -face_normal):
            m.face(corners, side, 'pp_check', uv=uv, light=0.95)


for (a, b, n), deep in zip(GLASS, DEPTHS):
    curtain(a, b, n, deep)
# The tops of the doorways in our thin walls.
for x0, x1, y0, y1 in ((THIN, BACK, *INNER), (*REST_DOOR, REST_WALL, REST_WALL + 0.1)):
    m.face([(x0, y0, BACK_TOP), (x1, y0, BACK_TOP), (x1, y1, BACK_TOP), (x0, y1, BACK_TOP)], (0, 0, -1), DARKWOOD, (190, 165, 145))
m.make()

# ---------------------------------------------------------------------------------------------- the counter
counter = sets.Set(p, 'counter', (0, 0, 0), -90, 0)
m = counter.mesh
CB, CF = BX - 0.34, BX + 0.49              # its back, towards the seller, and its front
CS, CN = SOUTH, BY + 6.53
TOP = F + 1.04
m.face([(CF, CS, F), (CF, CN, F), (CF, CN, TOP - 0.06), (CF, CS, TOP - 0.06)], (1, 0, 0), BRICK, (255, 240, 225), 1.5)
m.face([(CB, CN, F), (CF, CN, F), (CF, CN, TOP - 0.06), (CB, CN, TOP - 0.06)], (0, 1, 0), BRICK, (255, 240, 225), 1.5)
m.face([(CB, CS, F), (CB, CN, F), (CB, CN, TOP - 0.06), (CB, CS, TOP - 0.06)], (-1, 0, 0), DARKWOOD, (210, 180, 160), 1.0)
for y in np.arange(CS + 0.7, CN - 0.5, 1.15):       # doors of the cupboards under it
    m.box((CB - 0.02, y - 0.5, F + 0.12), (CB, y + 0.5, F + 0.86), DARKWOOD, (235, 205, 180), skip='X')
    m.box((CB - 0.04, y + 0.34, F + 0.5), (CB - 0.02, y + 0.42, F + 0.53), STEEL, (200, 170, 100), skip='X')
m.box((CB - 0.05, CS, TOP - 0.06), (CF + 0.07, CN + 0.05, TOP), DARKWOOD, (230, 200, 175), 1.2)
m.box((CF, CS, F + 0.02), (CF + 0.05, CN, F + 0.14), DARKWOOD, (170, 140, 120), skip='x')
# A case of glass shelves is left out: the tills, the menu boards and the camera of the shop need the space above.
m.solid((CB, CS, F), (CF, CN, TOP))
m.make()


def from_room(number, x, y, z):
    """A model of the game where FDPIZA has it beside its counter."""
    thing = p.add(number, of_room(x, y, z))
    thing.rows = sets.turn(90) @ building.rows
    return thing


# The tills of the original counter carry the name of a burger restaurant on their screens, so ours are another till of
# the game. Its origin is elsewhere, so each point is moved to keep the middle of the till where the original one stands.
for x, y, z in ((372.98, -117.88, 1001.54), (374.98, -117.88, 1001.54), (376.69, -118.09, 1001.77)):
    was = np.array((-0.26, -0.195, 0.01) if x < 376 else (0.015, 0.015, -0.22))  # the middle of the underside of the model
    thing = from_room(2369, x, y, z)
    thing.position = thing.position + (was - (-0.205, -0.24, 0.0)) @ thing.rows
# ---------------------------------------------------------------------------------------------- models of the game that we join
joined = sets.Set(p, 'joined', (0, 0, 0), -90, 0)
game_models = {}


def stamp(number, x, y, z, yaw=0, mesh=None):
    """A small model of the game as faces of our own model, so that many of them are drawn at once. Its footprint has its
    middle at (x, y) and its lowest point at z. Returns its size."""
    if number not in game_models:
        name, archive = assets.models()[number][:2]
        game_models[number] = (archive, dff.read(assets.files().get(name + '.dff')))
    archive, parts = game_models[number]
    v = np.vstack([q.v for q in parts])
    low, high = v.min(0), v.max(0)
    middle = np.array(((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]))
    rows = sets.turn(yaw)
    for q in parts:
        points = (q.v - middle) @ rows + (x, y, z)
        for t, k in zip(q.t, q.mat):
            material = q.materials[k]
            texture = material['texture'].lower() if material['texture'] else WHITE
            if material['texture']:
                p.texture(texture, like=(archive, texture))
            c = points[t]
            n = np.cross(c[1] - c[0], c[2] - c[0])
            if np.linalg.norm(n) < 1e-9:
                continue
            (mesh or joined.mesh).face(c, n, texture, material['colour'][:3], uv=q.uv[t], light=0.85 + 0.15 * abs(n[2]) / np.linalg.norm(n))
    return high - low


m = joined.mesh
# Large things of the game would only be drawn from 50 m, so the price boards and the refrigerator are part of our model.
# The two boards hang over the counter as in the original, a little lower, on two rods each.
for x in (373.88, 378.1):
    at = of_room(x, -118.41)
    stamp(2665, at[0], at[1], F + 2.23, 90)
    for dy in (-1.0, 1.0):
        m.rod((at[0], at[1] + dy, F + 3.1), (at[0], at[1] + dy, H), 0.012, STEEL, (60, 56, 52), sides=4)
stamp(2452, BACK + 0.45, 4.1, F, 90)
sets.drinks(p, (BACK + 0.69, 4.1, F), 0, 1.3, (0.175, 0.565, 1.04, 1.545))  # the cooler of the game comes empty
m.solid((BACK, 3.3, F), (BACK + 0.9, 4.9, F + 2.45))
CHAIR, BOTTLE, MENU, SHAKER, BOXES = 1720, 1664, 2682, 2683, 2814


def chair(x, y, facing):
    """A wooden chair whose sitter looks towards `facing` (degrees, 0 is +x). (x, y) is the middle of its seat."""
    a = math.radians(facing)
    # The back of this chair of the game is on its +y side, 0.12 m behind the middle of its footprint.
    stamp(CHAIR, x - 0.1 * math.cos(a), y - 0.1 * math.sin(a), F, facing + 90)
    m.solid((x - 0.24, y - 0.24, F), (x + 0.24, y + 0.24, F + 0.95))


def table(x, y, long_x=0.8, deep=0.8, things=True):
    """A table with a checked cloth that hangs over its sides."""
    w, d, top = long_x / 2, deep / 2, F + 0.77
    m.face([(x - w, y - d, top), (x + w, y - d, top), (x + w, y + d, top), (x - w, y + d, top)], (0, 0, 1), 'pp_check',
           uv=np.array([(0, 0), (long_x / 0.45, 0), (long_x / 0.45, deep / 0.45), (0, deep / 0.45)]))
    ring = [(x - w, y - d), (x + w, y - d), (x + w, y + d), (x - w, y + d)]
    for (ax, ay), (bx, by), n in zip(ring, ring[1:] + ring[:1], ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
        length = math.hypot(bx - ax, by - ay)
        out = np.array(n[:2]) * 0.03
        hem = [(ax + out[0], ay + out[1]), (bx + out[0], by + out[1])]
        corners = [(*hem[0], top - 0.22), (*hem[1], top - 0.22), (bx, by, top), (ax, ay, top)]
        uv = np.array([(0, 0.5), (length / 0.45, 0.5), (length / 0.45, 0), (0, 0)])
        for side in (np.array(n, float), -np.array(n, float)):
            m.face(corners, side, 'pp_check', uv=uv, light=0.82)
    for dx in (-w + 0.07, w - 0.07):
        for dy in (-d + 0.07, d - 0.07):
            m.box((x + dx - 0.03, y + dy - 0.03, F), (x + dx + 0.03, y + dy + 0.03, top - 0.01), DARKWOOD, (200, 170, 150))
    m.solid((x - w, y - d, F), (x + w, y + d, top + 0.35))           # with what stands on it
    if things:
        # A wine bottle with a candle in it, the menu and a shaker.
        stamp(BOTTLE, x + 0.05, y + 0.04, top)
        m.rod((x + 0.05, y + 0.04, top + 0.31), (x + 0.05, y + 0.04, top + 0.40), 0.011, WHITE, (245, 235, 200), sides=5)
        m.rod((x + 0.05, y + 0.04, top + 0.40), (x + 0.05, y + 0.04, top + 0.445), 0.012, WHITE, (255, 170, 40), sides=4,
              end_radius=0.001)
        stamp(MENU, x - 0.14, y - 0.05, top, 90)
        stamp(SHAKER, x + 0.17, y - 0.1, top)


def plate(x, y):
    """A plate with what is left of a pizza."""
    z = F + 0.772
    m.rod((x, y, z), (x, y, z + 0.012), 0.15, WHITE, (245, 243, 235), sides=12)
    for k in range(3):
        a0, a1 = math.radians(50 * k), math.radians(50 * k + 44)
        tip = (x, y, z + 0.022)
        e0, e1 = ((x + 0.125 * math.cos(a), y + 0.125 * math.sin(a), z + 0.022) for a in (a0, a1))
        m.face([tip, e0, e1], (0, 0, 1), WHITE, (214, 140, 56))
        m.face([(x + 0.03 * math.cos((a0 + a1) / 2), y + 0.03 * math.sin((a0 + a1) / 2), z + 0.023),
                (x + 0.09 * math.cos(a0 + 0.2), y + 0.09 * math.sin(a0 + 0.2), z + 0.023),
                (x + 0.09 * math.cos(a1 - 0.2), y + 0.09 * math.sin(a1 - 0.2), z + 0.023)], (0, 0, 1), WHITE, (160, 46, 30))


# Two tables for two at the south window, one for two at each window of the family room.
SEATS = []
for x, y in ((-5.85, -1.85), (-5.85, 0.55), (-5.85, 6.55), (-5.85, 8.75)):
    table(x, y)
    for side, facing in ((-0.62, 90), (0.62, 270)):
        chair(x, y + side, facing)
        SEATS.append((x, y + side, facing))
# The long table of the family.
LONG = (-9.55, 8.45)
table(*LONG, long_x=2.4, deep=0.9, things=False)
for dx in (-0.75, 0.0, 0.75):
    chair(LONG[0] + dx, LONG[1] - 0.68, 90)
    chair(LONG[0] + dx, LONG[1] + 0.68, 270)
for dx in (-0.55, 0.55):
    stamp(BOTTLE, LONG[0] + dx, LONG[1] + 0.02, F + 0.77)
    m.rod((LONG[0] + dx, LONG[1] + 0.02, F + 1.08), (LONG[0] + dx, LONG[1] + 0.02, F + 1.19), 0.011, WHITE, (245, 235, 200), sides=5)
    m.rod((LONG[0] + dx, LONG[1] + 0.02, F + 1.19), (LONG[0] + dx, LONG[1] + 0.02, F + 1.235), 0.012, WHITE, (255, 170, 40), sides=4,
          end_radius=0.001)
for dx, dy in ((-0.75, -0.22), (0.0, 0.22), (0.75, -0.22)):
    plate(LONG[0] + dx, LONG[1] + dy)
plate(-5.85, -2.1)
plate(-5.85, 6.8)

# The kitchen: boxes to take away on the worktop, and bottles on a shelf.
for i in range(5):  # a box is 7 cm high, and the raised print on top 4 cm more
    stamp(BOXES, -11.95, -1.75, F + 0.98 + 0.072 * i, 6 * (i % 3) - 6)
m.box((BACK, -2.8, F + 1.62), (BACK + 0.26, -0.3, F + 1.66), DARKWOOD, (200, 170, 150), skip='x')
for i, y in enumerate(np.arange(-2.36, -0.7, 0.21)):
    if i % 4 != 3:
        stamp((1664, 1668, 1664)[i % 3], BACK + 0.13, y, F + 1.66)
# Sausages that dry on strings from a rail above the worktop.
m.rod((BACK + 0.1, -2.8, F + 2.3), (BACK + 0.1, -0.3, F + 2.3), 0.014, STEEL, (60, 55, 50), sides=5)
for y in (-2.6, -2.45, -2.3, -0.9, -0.73, -0.56):
    long = 0.17 + 0.06 * (int(y * 100) % 3)
    m.rod((BACK + 0.1, y, F + 2.3), (BACK + 0.1, y, F + 2.19), 0.004, WHITE, (210, 195, 160), sides=4, caps=False)
    m.rod((BACK + 0.1, y, F + 2.19), (BACK + 0.1, y, F + 2.14), 0.012, WHITE, (170, 120, 90), sides=7, end_radius=0.042, caps=False)
    m.rod((BACK + 0.1, y, F + 2.14), (BACK + 0.1, y, F + 2.14 - long), 0.042, WOOD, (170, 62, 48), sides=7, caps=False)
    m.rod((BACK + 0.1, y, F + 2.14 - long), (BACK + 0.1, y, F + 2.09 - long), 0.042, WHITE, (170, 120, 90), sides=7, end_radius=0.01)
# Round cheeses at the end of the shelf.
for dy, high in ((-2.62, 0.1), (-0.52, 0.13)):
    m.rod((BACK + 0.13, dy, F + 1.66), (BACK + 0.13, dy, F + 1.66 + high), 0.12, WHITE, (228, 176, 70), sides=12)

# The oven of bricks, with an arched mouth and the fire in it.
OY0, OY1, OX = 1.05, 3.05, BACK + 0.92
OC = (OY0 + OY1) / 2
brick = dict(texture=BRICK, colour=(255, 225, 205), tile=1.3)
m.box((BACK, OY0, F), (OX, OY1, F + 0.95), skip='xz', **brick)
m.box((BACK, OY0 - 0.05, F + 0.95), (OX + 0.06, OY1 + 0.05, F + 1.03), DARKWOOD, (150, 140, 135), skip='x')
# The vault above the slab: its front is a ring around the mouth.
R, r = 0.86, 0.42
angles = np.linspace(0, math.pi, 13)
point = lambda x, radius, a: (x, OC - radius * math.cos(a), F + 1.03 + radius * math.sin(a))
for a0, a1 in zip(angles, angles[1:]):
    middle = (a0 + a1) / 2
    m.face([point(OX - 0.04, r, a0), point(OX - 0.04, R, a0), point(OX - 0.04, R, a1), point(OX - 0.04, r, a1)], (1, 0, 0), **brick)
    m.face([point(BACK, R, a0), point(OX - 0.04, R, a0), point(OX - 0.04, R, a1), point(BACK, R, a1)],
           (0, -math.cos(middle), math.sin(middle)), **brick)
    # The arch of the mouth, of darker bricks that stand out a little.
    m.face([point(OX, r, a0), point(OX, r + 0.11, a0), point(OX, r + 0.11, a1), point(OX, r, a1)], (1, 0, 0), BRICK,
           (190, 130, 110), 0.5)
    m.face([point(OX - 0.04, r + 0.11, a0), point(OX, r + 0.11, a0), point(OX, r + 0.11, a1), point(OX - 0.04, r + 0.11, a1)],
           (0, -math.cos(middle), math.sin(middle)), BRICK, (190, 130, 110), 0.5)
    m.face([point(OX - 0.5, r, a0), point(OX, r, a0), point(OX, r, a1), point(OX - 0.5, r, a1)],
           (0, math.cos(middle), -math.sin(middle)), STEEL, (70, 40, 30))
    m.face([point(OX - 0.5, r, a0), point(OX - 0.5, r, a1), (OX - 0.5, OC, F + 1.03)], (1, 0, 0), WHITE, (60, 24, 12))
m.face([(OX - 0.5, OC - r, F + 1.032), (OX, OC - r, F + 1.032), (OX, OC + r, F + 1.032), (OX - 0.5, OC + r, F + 1.032)], (0, 0, 1),
       STEEL, (90, 70, 60))
for dy, high, colour in ((-0.24, 0.17, (255, 110, 20)), (-0.08, 0.27, (255, 170, 40)), (0.1, 0.2, (255, 130, 25)), (0.25, 0.14, (240, 90, 15))):
    # A tongue with a bent tip, and a yellow heart in front of it.
    for x, size, shade in ((OX - 0.4, 1.0, colour), (OX - 0.39, 0.55, (255, 222, 90))):
        tongue = ((-0.08, 0), (0.08, 0), (0.11 * size, 0.35), (0.02, 0.62), (0.07, 1.0), (-0.05, 0.68), (-0.11 * size, 0.3))
        m.face([(x, OC + dy + u * size, F + 1.09 + v * high * size) for u, v in tongue], (1, 0, 0), WHITE, shade, light=1.38)
for dy in (-0.2, 0.05, 0.24):
    m.rod((OX - 0.45, OC + dy - 0.15, F + 1.07), (OX - 0.2, OC + dy + 0.13, F + 1.07), 0.035, WOOD, (90, 55, 35), sides=6)
m.box((BACK, OC - 0.27, F + 1.03 + R - 0.06), (BACK + 0.5, OC + 0.27, H), skip='xZ', **brick)     # the chimney
# The opening below for the wood.
m.face([(OX + 0.002, OC - 0.5, F + 0.14), (OX + 0.002, OC + 0.5, F + 0.14), (OX + 0.002, OC + 0.5, F + 0.66),
        (OX + 0.002, OC - 0.5, F + 0.66)], (1, 0, 0), WHITE, (34, 24, 18))
for j, z in enumerate((0.22, 0.36, 0.5)):
    for k in range(6 - j):
        y = OC - 0.39 + 0.155 * k + 0.07 * j
        m.rod((OX - 0.02, y, F + z), (OX + 0.035, y, F + z), 0.07, WOOD, (175, 130, 90), sides=7)
m.solid((BACK, OY0, F), (OX + 0.06, OY1, F + 2.0))
# The paddle of the baker leans beside the oven.
m.rod((BACK + 0.5, OY0 - 0.12, F + 0.02), (BACK + 0.08, OY0 - 0.1, F + 1.62), 0.018, WOOD, (205, 170, 120), sides=6)
m.box((BACK + 0.02, OY0 - 0.26, F + 1.55), (BACK + 0.06, OY0 + 0.02, F + 1.98), WOOD, (205, 170, 120))

# A stand for coats in the corner between the photographs and the counter.
for x, y in ((-9.02, -2.76),):
    m.rod((x, y, F), (x, y, F + 0.03), 0.2, STEEL, (50, 46, 42), sides=10)
    m.rod((x, y, F + 0.03), (x, y, F + 1.75), 0.022, DARKWOOD, (170, 140, 120), sides=8)
    for k in range(5):
        a = math.radians(72 * k)
        m.rod((x, y, F + 1.62), (x + 0.14 * math.cos(a), y + 0.14 * math.sin(a), F + 1.74), 0.012, STEEL, (190, 160, 95), sides=4)
    m.solid((x - 0.2, y - 0.2, F), (x + 0.2, y + 0.2, F + 1.7))

# Things of the kitchen of the game, their backs to the back wall.
kitchen = sets.Set(p, 'kitchen', (0, 0, 0), -90, 0)


def against_back(number, y, spin=90):
    """A model of the game at the back wall of the kitchen, from y on to the north."""
    thing = p.add(number, (0, 0, F))
    v = np.vstack([q.v for q in thing.parts]) @ sets.turn(spin)
    low, high = v.min(0), v.max(0)
    thing.rows = sets.turn(spin) @ building.rows
    thing.position = p.world((BACK - low[0] + 0.01, y - low[1], F - low[2]))[0]
    size = high - low
    kitchen.occupies((BACK, y, F), (BACK + size[0], y + size[1], F + size[2]))
    m.solid((BACK, y, F), (BACK + size[0], y + size[1], F + size[2]))
    return y + size[1]


y = against_back(2419, -2.97)        # worktop with a sink
against_back(2417, y + 0.03)         # cooker
m.make()


# ---------------------------------------------------------------------------------------------- pictures and papers
def village_photo(name, eye, target):
    """An old brown photo, taken in the game once and kept, because it takes a while."""
    path = os.path.join(OUT_FOLDER, name + '.png')
    if not os.path.exists(path):
        os.makedirs(OUT_FOLDER, exist_ok=True)
        pictures.photo(eye, target, (512, 384), radius=200, fov=58, old=True).save(path)
    return Image.open(path).convert('RGB')


def framed(picture, words):
    """A photo on its cream mount, with a line written under it by hand."""
    sheet = Image.new('RGB', (512, 448), (232, 222, 196))
    sheet.paste(picture.resize((464, 348)), (24, 20))
    d = ImageDraw.Draw(sheet)
    f = font('segoepr', 34)
    assert d.textlength(words, font=f) <= 470, words
    d.text((256, 408), words, font=f, fill=(48, 34, 26), anchor='mm')
    return sheet.resize((256, 256), Image.LANCZOS)


PHOTOS = [('pp_church', (2222, -60, 30), (2257, -52, 31), 'Our church, 1949'),
          ('pp_farm', (1068, -318, 82), (1108, -296, 76), "Uncle's farm, 1951"),
          ('pp_mill', (1905, -40, 42), (1945, 10, 36), 'The road to the market'),
          ('pp_water', (2060, -175, 8), (2130, -100, 0), 'Where Papa fished'),
          ('pp_hills', (980, -120, 110), (1100, -290, 70), 'The village from the hill'),
          ('pp_street', (2300, 20, 30), (2345, 40, 28), 'Our first shop, 1968')]
for name, eye, target, words in PHOTOS:
    p.texture(name, framed(village_photo(name, eye, target), words))

# The one joke, written by hand.
note = Image.new('RGB', (256, 192), (240, 232, 204))
d = ImageDraw.Draw(note)
for i, words in enumerate(('Nonna does not', 'give out the recipe.', 'Not even to me.')):
    f = font('Inkfree', 26)
    assert d.textlength(words, font=f) <= 236, words
    d.text((128, 52 + 46 * i), words, font=f, fill=(36, 32, 62), anchor='mm')
d.ellipse((120, 6, 136, 22), fill=(150, 40, 34))
p.texture('pp_recipe', note.resize((256, 256)))

sign = Image.new('RGB', (256, 96), (64, 36, 24))
d = ImageDraw.Draw(sign)
d.rectangle((6, 6, 249, 89), outline=(214, 180, 110), width=3)
d.text((128, 49), 'RESTROOM', font=font('georgiab', 32), fill=(240, 222, 170), anchor='mm')
p.texture('pp_wc', sign.resize((256, 128)), plain=False)

posters = sets.Set(p, 'posters', (0, 0, 0), -90, 0)
m = posters.mesh


def hang(texture, axis, at, side, centre, z, width, height, frame=(92, 62, 42), out=0.022):
    """A flat picture on a wall at the coordinate `at` of `axis`, towards `side`, with its middle at `centre` along the wall."""
    normal = [0, 0, 0]
    normal[axis] = side
    front = at + side * out
    w, h = width / 2, height / 2

    def point(a, b):
        along = centre + a
        return (front, along, z + b) if axis == 0 else (along, front, z + b)
    m.face([point(-w, -h), point(w, -h), point(w, h), point(-w, h)], normal, texture, fit=True, light=1.05)
    if frame:
        for a0, a1, b0, b1 in ((-w - 0.035, w + 0.035, h, h + 0.035), (-w - 0.035, w + 0.035, -h - 0.035, -h),
                               (-w - 0.035, -w, -h, h), (w, w + 0.035, -h, h)):
            corners = np.array([point(a, b) for a in (a0, a1) for b in (b0, b1)])
            low, high = corners.min(0), corners.max(0)
            low[axis], high[axis] = sorted((at, front + side * 0.008))
            m.box(low, high, DARKWOOD, frame)


# The wall of the village at the south end.
for texture, x, z, w in (('pp_church', -5.75, 1.78, 0.62), ('pp_water', -6.62, 1.55, 0.5), ('pp_farm', -7.4, 1.92, 0.58),
                         ('pp_hills', -8.45, 1.68, 0.74)):
    hang(texture, 1, SOUTH, 1, x, F + z, w, w * 0.875)
# And above the long table.
for texture, x, z, w in (('pp_street', -7.6, 1.95, 0.6), ('pp_hills', -8.55, 1.8, 0.66), ('pp_church', -9.55, 2.05, 0.8),
                         ('pp_mill', -10.6, 1.75, 0.62), ('pp_farm', -11.45, 2.0, 0.5)):
    hang(texture, 1, NORTH, -1, x, F + z, w, w * 0.875)
hang('pp_recipe', 1, KITCHEN_END + 0.12, 1, -9.75, F + 1.5, 0.36, 0.36, frame=None, out=0.008)
hang('pp_mill', 1, KITCHEN_END + 0.12, 1, -11.0, F + 1.95, 0.62, 0.54)
hang('pp_wc', 1, REST_WALL, -1, -14.15, F + 1.62, 0.5, 0.25, frame=None, out=0.008)
m.make()

# ---------------------------------------------------------------------------------------------- the restroom, lamps
sets.bathroom(p, (-14.3, NORTH, F), 270, width=2.0, mirror='cabinet', tiles=None, towel=(150, 40, 36), seed=7)
for centre, columns, rows, spacing in (((-6.9, -0.6, F), 2, 2, (2.1, 2.4)), ((-8.0, 7.7, F), 3, 1, (2.3, 2.0)),
                                       ((-11.1, 0.6, F), 1, 2, (2.0, 2.8)), ((-13.9, 7.15, F), 1, 1, (1, 1))):
    sets.ceiling_lamps(p, centre, 270, H - F - 0.002, columns=columns, rows=rows, spacing=spacing, style='shade',
                       colour=(255, 214, 150))

# ---------------------------------------------------------------------------------------------- the glass
panes = sets.Set(p, 'glass', (0, 0, 0), -90, 0)
m = panes.mesh
original = [q for q in building.parts]
glass_triangles = []
for q in original:
    for i in range(len(q.t)):
        if q.texture(i) == 'newindow13':
            glass_triangles.append((building.local(building.world(q.v[q.t[i]])), q.uv[q.t[i]]))
assert len(glass_triangles) >= 8, 'the windows of the building'
for corners, uv in glass_triangles:
    n = np.cross(corners[1] - corners[0], corners[2] - corners[0])
    m.face(corners, n, 'pp_window', uv=uv, light=1.05)
m.make(glass=True)

# ---------------------------------------------------------------------------------------------- collision of our walls
thing, origin = p.set_models[False]
for corners in faces_solid:
    c = np.array(corners, float) - origin
    thing.collision.add_faces(c, np.array([(0, k, k + 1) for k in range(1, len(c) - 1)]), 0)
glass_thing, origin = p.set_models[True]
for corners, _ in glass_triangles:
    glass_thing.collision.add_faces(corners - origin, np.array([(0, 1, 2), (0, 2, 1)]), 45)

# ---------------------------------------------------------------------------------------------- the building
parts = []
for q in building.parts:
    points = building.local(building.world(q.v))
    ours = [bool((points[t][:, 1] > -3.13).all()) for t in q.t]
    # The painted glass, the dark space behind the street door and the painted back door are not needed any more.
    q = q.keep([i for i in range(len(q.t)) if not (ours[i] and q.texture(i) in ('newindow13', 'sjmalley', 'ws_basheddoor2'))])
    for low, high in (((BACK, SOUTH, F - 0.02), (RECESS, NORTH, H)), ((RECESS, SOUTH, F - 0.02), (FRONT, 1.64, H)),
                      ((RECESS, 5.47, F - 0.02), (FRONT, NORTH, H)), ((WING_BACK, WING_SOUTH, F - 0.02), (BACK, NORTH, H)),
                      ((BACK_DOOR[0], 5.7, F), (BACK_DOOR[1], WING_SOUTH + 0.01, BACK_TOP))):
        q = cut.part(q, low, high)
    parts.append(q)
solid = building.collision
for low, high in (((BACK - 0.02, SOUTH - 0.02, F - 0.01), (RECESS, NORTH + 0.02, H + 0.05)),
                  ((RECESS, SOUTH - 0.02, F - 0.01), (FRONT + 0.02, 1.64, H + 0.05)),
                  ((RECESS, 5.47, F - 0.01), (FRONT + 0.02, NORTH + 0.02, H + 0.05)),
                  ((WING_BACK - 0.02, WING_SOUTH, F - 0.01), (BACK, NORTH + 0.02, H + 0.05)),
                  ((RECESS - 0.02, DOOR_Y[0], F), (-6.33, DOOR_Y[1], DOOR_TOP)),
                  ((BACK_DOOR[0], 5.7, F), (BACK_DOOR[1], WING_SOUTH + 0.01, BACK_TOP))):
    solid = cut.collision(solid, low, high)
# The boxes of the porch and of the windows would stand in the porch room: our walls have their own collision.
for low, high in (((-10.2, 0.8, F), (-6.34, 2.84, 3.78)), ((-10.2, 4.34, F), (-6.34, 6.4, 3.62)), ((-4.95, -2.09, F), (-4.66, 1.82, 3.78))):
    solid = cut.collision(solid, low, high)
# The sides of the passage of the back door.
for x in BACK_DOOR:
    solid.add_faces(np.array([(x, 5.78, F), (x, WING_SOUTH, F), (x, WING_SOUTH, BACK_TOP), (x, 5.78, BACK_TOP)]),
                    [(0, 1, 2), (0, 2, 3)], 0)
solid.add_faces(np.array([(BACK_DOOR[0], 5.78, F), (BACK_DOOR[1], 5.78, F), (BACK_DOOR[1], WING_SOUTH, F), (BACK_DOOR[0], WING_SOUTH, F)]),
                [(0, 1, 2), (0, 2, 3)], 0)
p.change_building(parts, solid)
# The painted back door was larger than the new one. Strips of the same brick close the difference.
paint = (BRICK, lambda c: np.stack([c[:, 0] * 0.6, -c[:, 2] * 0.6], 1))
for x0, x1 in ((-14.6, BACK_DOOR[0]), (BACK_DOOR[1], -13.59)):
    p.close_wall(p.building, (x0, 1.13), (x1, BACK_TOP), 1, 5.93, -1, paint)
# The frame of the back door, from its face to our wall.
frame = sets.Set(p, 'frame', (0, 0, 0), -90, 0)
m = frame.mesh
dark = dict(texture=DARKWOOD, colour=(190, 165, 145))
for x, way in ((BACK_DOOR[0], 1), (BACK_DOOR[1], -1)):
    m.face([(x, 5.9, F), (x, WING_SOUTH, F), (x, WING_SOUTH, BACK_TOP), (x, 5.9, BACK_TOP)], (way, 0, 0), **dark)
m.face([(BACK_DOOR[0], 5.9, BACK_TOP), (BACK_DOOR[1], 5.9, BACK_TOP), (BACK_DOOR[1], WING_SOUTH, BACK_TOP), (BACK_DOOR[0], WING_SOUTH, BACK_TOP)],
       (0, 0, -1), **dark)
m.face([(BACK_DOOR[0], 5.8, F), (BACK_DOOR[1], 5.8, F), (BACK_DOOR[1], WING_SOUTH, F), (BACK_DOOR[0], WING_SOUTH, F)],
       (0, 0, 1), STEEL, (130, 130, 128))
m.make()

# ---------------------------------------------------------------------------------------------- doors
p.swap_door('gen_doorshop3')
p.door('steel', (BACK_DOOR[0] - 0.03, 5.9, F), 0)
p.door('panel', (REST_DOOR[1] + 0.03, REST_WALL + 0.05, F), 180)

# ---------------------------------------------------------------------------------------------- the shop script
p.remove_door('FDPIZA', 2332.75, 75.05)
p.date_door('FDPIZA')                  # the date script takes its girlfriend there, so the teleport comes back during a date
# The game does not draw what is behind an occluder, and one of them stands where the room is now.
p.map_lines.append('NoOccluder=2330.11, 69.6026, 25.414')
low, high = p.box()
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))
p.ini = '''[Zone.PizzaPalomino]
Interior=FDPIZA
Area=5
Shop=FDPIZA
Box=%s
%s
Virtual=PSHOP,JFUD,SKBRAIN,FFPNC
Aware=INTMAN,PCUSTOM,PCHAIR
; the cashier and the cook, at their places of FDPIZA
Preview1=155, 374.0,-117.141,1000.539, 180
Preview2=155, 377.3,-117.182,1000.637, 180
PreviewRadius=50

[Indoor.PizzaPalomino]
Box=%s
Name=FDPIZA
Audio=Fdpiza
Sky=4
Windows=1
''' % (box, p.zone_numbers, box)

# Customers from the street. Node 1 is on the pavement before the door.
NODES = [(-2.6, 12.6), (-2.6, 3.6), (-5.5, 3.6), (-7.6, 3.6), (-8.2, 1.4), (-8.6, 0.9), (-8.4, 4.9), (-7.7, 5.9), (-7.3, -1.0)]
LINKS = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (4, 7), (7, 8), (5, 9)]
SPOTS = [(6, (-1, 0)), (5, (-1, 0.2)), (9, (0, -1)), (8, (0, 1))]
# A mission films the yard from a point inside our back wall.
p.mission_camera((2325.3, 70.5, 26.8))
p.ini += '\n' + ammu.customers(p, (-7, 3), NODES, LINKS, SPOTS, exits=[(-11.0, 12.6), (-18.0, 12.6)])
# People who are inside when CJ arrives. The loops of FOOD have the body 0.35 m lower than the ped.
# (model, (x, y), heading in the frame of the building as a direction, animation, height of the feet)
INSIDE = [(15, (LONG[0] - 0.75, LONG[1] + 0.68), (0, -1), 'FOOD, FF_Sit_Eat1', 0.35),      # a grandfather at the long table
          (56, (LONG[0] + 0.75, LONG[1] - 0.68), (0, 1), 'FOOD, FF_Sit_Look', 0.35),       # and who he eats with
          (44, (-5.85, -1.85 + 0.62), (0, -1), 'INT_OFFICE, OFF_Sit_Drink', 0.0),          # drinking at the south window
          (13, (-10.9, 6.0), (0, 1), 'COP_AMBIENT, Coplook_think', 0.0)]                   # looking at the photographs
lines = ['[Crowd.PizzaPalomino]', 'Center=' + ammu._at(p, (-8, 3), F + 1.0), 'Radius=45']
for i, (model, xy, look, anim, up) in enumerate(INSIDE):
    lines += ['Ped%d=%d, %s, %.0f' % (i + 1, model, ammu._at(p, xy, F + up), ammu.heading(p, look)), 'Ped%dAnim=%s' % (i + 1, anim)]
p.ini += '\n' + '\n'.join(lines) + '\n'

# ---------------------------------------------------------------------------------------------- what must work
p.street = p.world((-2.6, 3.6, 1.6))[0]
p.opening((RECESS, SEEN[0], F), (-6.34, SEEN[1], SEEN[2]), 0)
p.opening((BACK_DOOR[0], 5.78, F), (BACK_DOOR[1], 5.93, BACK_TOP), 1)
for y0, y1 in FRONT_GLASS:
    p.opening((FRONT, y0, SILL), (-4.62, min(y1, 1.64) if y0 < 0 else y1, HEAD), 0)
for a, b, n in GLASS[2:]:        # the two angled windows of the porch have their own direction
    a, b, n = np.array((*a, 0.0)), np.array((*b, 0.0)), np.array((*n, 0.0)) / math.hypot(*n)
    out = -n
    along = np.cross(out, (0, 0, 1))
    rows = np.array((along, out, (0, 0, 1)))
    u = sorted(((a - n * 0) @ along, b @ along))
    p.openings.append({'low': (u[0], a @ out - 0.13, SILL), 'high': (u[1], a @ out, HEAD), 'axis': 1, 'rows': rows @ building.rows,
                       'origin': building.position})
at = lambda x, y: p.world((x, y, F + 0.5))[0]
p.goals = {'inside the street door': at(-7.6, 3.6), 'the buy point': at(-8.92, -1.55), 'behind the counter': at(-10.8, 2.0),
           'the south tables': at(-7.0, -0.6), 'the family room': at(-7.4, 7.0), 'the long table': at(-11.5, 7.6),
           'the back hall': at(-13.9, 7.2), 'the restroom': at(-13.2, 8.9), 'the yard behind the back door': p.world((-14.1, 3.8, 1.6))[0]}
EYES = [p.world((x, y, F + 1.62))[0] for x, y in ((-7.6, 3.6), (-8.9, -1.55), (-6.9, -0.6), (-11.0, 0.0), (-10.9, 4.3), (-7.4, 7.0),
                                                   (-11.6, 7.0), (-13.9, 6.8), (-13.3, 8.9), (-5.6, 0.0), (-5.6, 7.6))]


def shot(eye, target, size=(800, 500), fov=75, **options):
    return scene.picture(p.things(), p.world(eye)[0], p.world(target)[0], size, fov, **options)


def sheet(views, path, size):
    image = Image.new('RGB', (size[0] * 2, size[1] * ((len(views) + 1) // 2)))
    for i, v in enumerate(views):
        image.paste(v, (size[0] * (i % 2), size[1] * (i // 2)))
    image.save(path)


if __name__ == '__main__':
    folder = p.save()
    if '--no-check' not in sys.argv:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(map(str, problems)) or 'every check passed')
    print(folder, 'zone:', p.zone_numbers.replace('\n', ' '))
    Z = F + 1.65
    top = building.position[2]
    sheet([shot((-7.0, 3.7, Z), (-11.0, -0.5, Z - 0.6), fov=90), shot((-7.3, 3.2, Z), (-8.0, -3.0, Z - 0.5), fov=85),
           shot((3.0, 3.6, 2.8), (-6.0, 3.6, 2.6), fov=70), shot((-8.6, 4.6, Z), (-8.4, 9.6, Z - 0.7), fov=90)],
          os.path.join(folder, 'progress.png'), (800, 450))
    if '--views' in sys.argv:
        sheet([shot((5.0, -2.0, 2.8), (-5, 1, 2.4)), shot((5.0, 10.0, 2.8), (-5, 6, 2.4)),
               shot((-18.5, 0.5, 2.8), (-13.5, 6.0, 2.0)), shot((-2.6, 3.6, 2.7), (-7, 3.6, 2.2)),
               shot((-7.6, 3.6, Z), (-6.4, 3.6, Z - 0.4), fov=90), shot((-5.4, 3.5, Z), (-10, 3.7, Z - 0.4), fov=90),
               shot((-5.3, -2.6, Z), (-10.5, 2.5, Z - 0.7), fov=85), shot((-8.9, -1.55, Z), (-12, -1.0, Z - 0.4), fov=85),
               shot((-10.7, -2.0, Z), (-11.5, 3.0, Z - 0.7), fov=90), shot((-10.6, 4.4, Z), (-11.0, -2.0, Z - 0.8), fov=85),
               shot((-8.2, 1.0, Z), (-5.0, -1.0, Z - 0.6), fov=90), shot((-8.0, 0.5, Z), (-5.0, 3.0, Z - 0.3), fov=90),
               shot((-5.3, 6.0, Z), (-11.5, 8.5, Z - 0.8), fov=90), shot((-11.8, 5.6, Z), (-6.0, 9.0, Z - 0.8), fov=90),
               shot((-7.0, 6.0, Z), (-12.5, 5.8, Z - 0.4), fov=85), shot((-12.8, 8.0, Z), (-14.5, 6.0, Z - 0.6), fov=90),
               shot((-12.9, 6.4, Z), (-13.8, 8.3, Z - 0.5), fov=90), shot((-13.0, 8.6, Z), (-15.0, 10.0, Z - 0.8), fov=90),
               shot((-8.6, 3.0, 26), (-8.59, 3.0, 0), fov=45, cut=top + H - 0.3),
               shot((-8.6, 3.0, 26), (-8.59, 3.0, 0), fov=45, cut=top + F + 1.0, collision=True),
               shot((-14.0, 3.0, 1.0 + 1.65), (-14.1, 6.0, 2.2), fov=70), shot((6, 16, 8), (-9, 4, 2), fov=65)],
              os.path.join(folder, 'views.png'), (800, 500))
