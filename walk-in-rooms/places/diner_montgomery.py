"""The restaurant of Montgomery on its street corner, with the look of the room DINER1 of the game: a checkered cafeteria with tables,
chairs, square pillars and a red counter with glass cases. No shop script."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import pictures
import scene
import sets
from place import Place, bend, lower_ceiling

p = Place('DinerMontgomery', 'ce_wtownblok1', (1294, 236), 12700, shared=True)

# Everything is in the frame of the building model. x runs along the street with the windows, y towards it.
GROUND = -4.30
FL = -4.22  # the floor of the room
LEDGE = -1.93  # the tiled canopy starts at -1.91. Above it the walls are further in, like the upper floor outside.
CZ = -1.07  # the ceiling, 3.15 m above the floor, under the flat roof at -0.1
XW, XE, YS, YN = -32.20, -19.75, 1.10, 10.60  # the inner faces of the lower walls
XW2, XE2, YS2, YN2 = -31.54, -20.36, 1.62, 9.80
# The corner with the door is cut off at 45 degrees: the inner faces there are the lines y - x = K and y - x = K2.
K, K2 = 41.72, 40.45


def wall_y(x):
    """The outer face of the window wall, which is not quite straight."""
    return 10.79 + (x + 31.29) * 0.05 / 11.8

# The frame of the corner wall: along it (from the window side to the west side), into the building, up.
R = np.array([[-1, -1, 0], [1, -1, 0], [0, 0, np.sqrt(2)]]) / np.sqrt(2)
CORNER = np.array((-31.885, 10.19, 0.0))  # the middle of the corner wall outside
INNER = 0.25
DOOR_AT = 0.13  # how far the door is inside the outer wall
DOOR_HALF, SILL_DOOR, DOOR_TOP = 0.445, FL - 0.02, FL + 2.07
SILL, HEAD = -3.42, -2.20  # the windows of the building
WINDOWS = ((-30.59, -28.70), (-28.48, -26.58), (-24.87, -22.97), (-22.78, -20.88))


def corner(along, inward, z):
    return CORNER + np.array([along, inward, 0]) @ R + (0, 0, z)


def at(x, y, z):
    """A point of the building frame in the world."""
    return p.world((x, y, z))[0]


# ---------------------------------------------------------------------------------------------- textures
for name in ('mp_diner_wall', 'dinerfloor01_128', 'gun_ceiling1128', 'gun_ceiling3', 'mp_cj_cardboard128', 'mp_cj_sheetmetal'):
    p.texture(name, like=('mp_diner1', name))
p.texture('dm_paint', Image.new('RGB', (8, 8), (255, 255, 255)), plain=True)


class Shell:
    """Flat faces, gathered by texture into one model with collision."""

    def __init__(self, origin):
        self.origin, self.faces, self.collision = np.array(origin, float), {}, col.Collision('new', 0)

    def face(self, points, facing, texture, uv, day=150, night=122, solid=True):
        """A convex face from its corners in order, seen from the side that `facing` points to. uv: one pair for each corner.
        day, night: a brightness or a colour."""
        points, uv = np.asarray(points, float), np.asarray(uv, float)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if np.dot(n, facing) < 0:
            points, uv = points[::-1], uv[::-1]
        colour = lambda c: np.array([*np.broadcast_to(c, 3), 255], np.uint8)
        self.faces.setdefault(texture, []).append((points, uv, np.asarray(facing, float) / np.linalg.norm(facing), colour(day), colour(night)))
        if solid:
            base = points - self.origin
            self.collision.add_faces(base, np.array([(0, k, k + 1) for k in range(1, len(base) - 1)]), 0)

    def box(self, low, high, texture='dm_paint', colour=150, scale=1.0, skip='', solid=True):
        """A box. skip: faces to leave out, of 'xXyYzZ'. colour: a brightness or a colour. The sides are a little darker than the top."""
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
            light = np.broadcast_to(colour, 3) * (1.0, 0.86, 0.72)[0 if letter == 'Z' else 1 if axis == 1 else 2]
            self.face(c, facing, texture, c[:, [a, b]] * scale, light, light * 0.82, solid)

    def parts(self):
        out = []
        for texture, group in self.faces.items():
            v, t, uv, normal, day, night = [], [], [], [], [], []
            for points, uvs, facing, d, n in group:
                base = len(v)
                v += list(points - self.origin)
                uv += list(uvs)
                normal += [facing] * len(points)
                day += [d] * len(points)
                night += [n] * len(points)
                t += [(base, base + k, base + k + 1) for k in range(1, len(points) - 1)]
            out.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [dff.material(texture)], np.array(uv), np.array(normal),
                                np.array(day), np.array(night)))
        return out


shell = Shell((-26.0, 5.8, GROUND))

# The wall of the game: cream below, a brown rail, grey above. Heights over the floor and the v of the texture there.
BAND = ((0.0, 1.0), (2.10, 0.48), (2.24, 0.44), (4.0, -0.04))


def wall(a, b, low, high, facing, holes=(), tint=150):
    """An upright wall from the point a to b (x, y). holes: (from, to, z0, z1) in metres from a."""
    a, b = np.array(a, float), np.array(b, float)
    length = np.linalg.norm(b - a)
    cuts = sorted({0.0, length, *[s for h in holes for s in h[:2]]})
    levels = sorted({low, high, *[FL + h for h, _ in BAND if low < FL + h < high], *[z for h in holes for z in h[2:] if low < z < high]})
    for s0, s1 in zip(cuts, cuts[1:]):
        for z0, z1 in zip(levels, levels[1:]):
            if any(h[0] <= s0 and s1 <= h[1] and h[2] <= z0 and z1 <= h[3] for h in holes):
                continue
            corners, uv = [], []
            for s, z in ((s0, z0), (s1, z0), (s1, z1), (s0, z1)):
                q = a + (b - a) * s / length
                corners.append((q[0], q[1], z))
                uv.append((s * 0.36, np.interp(z - FL, *zip(*BAND))))
            shell.face(corners, facing, 'mp_diner_wall', uv, tint, tint * 0.84)


def flat(polygon, z, up, texture, tile, day, night, solid=True):
    """A floor or ceiling from a polygon of (x, y), with one repeat of the texture every `tile` metres."""
    shell.face([(x, y, z) for x, y in polygon], (0, 0, 1 if up else -1), texture, [(x / tile, y / tile) for x, y in polygon], day, night, solid)


LOWER = [(XW, YS), (XE, YS), (XE, YN), (YN - K, YN), (XW, XW + K)]
UPPER = [(XW2, YS2), (XE2, YS2), (XE2, YN2), (YN2 - K2, YN2), (XW2, XW2 + K2)]
# The floor goes a little under the walls, so that no line of light shows at their foot.
flat([(XW - 0.02, YS - 0.02), (XE + 0.02, YS - 0.02), (XE + 0.02, YN + 0.02), (YN - K - 0.02, YN + 0.02), (XW - 0.02, XW + K + 0.02)],
     FL, True, 'dinerfloor01_128', 2.2, 150, 138)
flat(UPPER, CZ, False, 'gun_ceiling1128', 1.2, 158, 128)

wall((XW, YS), (XE, YS), FL, LEDGE, (0, 1, 0))
wall((XE, YS), (XE, YN), FL, LEDGE, (-1, 0, 0), tint=140)
first = YN - K  # where the window wall meets the corner wall
wall((first, YN), (XE, YN), FL, LEDGE, (0, -1, 0), [(a - first, b - first, SILL, HEAD) for a, b in WINDOWS])
wall((XW, YS), (XW, XW + K), FL, LEDGE, (1, 0, 0), tint=140)
a, b = (XW, XW + K), (first, YN)
middle = float((np.array(corner(0, INNER, 0))[:2] - a) @ (np.subtract(b, a) / np.linalg.norm(np.subtract(b, a))))
wall(a, b, FL, LEDGE, (1, -1, 0), [(middle - DOOR_HALF, middle + DOOR_HALF, FL, DOOR_TOP)])
# The ledge between the walls below and above, and its wooden edge.
for i in range(5):
    j = (i + 1) % 5
    ring = [LOWER[i], LOWER[j], UPPER[j], UPPER[i]]
    shell.face([(x, y, LEDGE) for x, y in ring], (0, 0, -1), 'gun_ceiling1128', [(x / 1.2, y / 1.2) for x, y in ring], 140, 112)
for i, facing in enumerate([(0, 1, 0), (-1, 0, 0), (0, -1, 0), (1, -1, 0), (1, 0, 0)]):
    wall(UPPER[i], UPPER[(i + 1) % 5], LEDGE, CZ, facing, tint=140 if facing[1] == 0 else 150)
    (x0, y0), (x1, y1) = UPPER[i], UPPER[(i + 1) % 5]
    out = np.array(facing[:2], float) / np.linalg.norm(facing[:2]) * 0.03
    q = [(x0 + out[0], y0 + out[1]), (x1 + out[0], y1 + out[1])]
    shell.face([(*q[0], LEDGE - 0.002), (*q[1], LEDGE - 0.002), (*q[1], LEDGE + 0.07), (*q[0], LEDGE + 0.07)], facing,
               'mp_cj_cardboard128', [(0, 0), (6, 0), (6, 0.1), (0, 0.1)], 105, 90, False)
    shell.face([(x0, y0, LEDGE - 0.002), (x1, y1, LEDGE - 0.002), (*q[1], LEDGE - 0.002), (*q[0], LEDGE - 0.002)], (0, 0, -1),
               'mp_cj_cardboard128', [(0, 0), (6, 0), (6, 0.1), (0, 0.1)], 90, 76, False)

# The flat lamps of the game in the ceiling.
for x in (-29.3, -26.0, -22.6):
    for y in (3.6, 7.8):
        shell.face([(x - 0.6, y - 0.45, CZ - 0.015), (x + 0.6, y - 0.45, CZ - 0.015), (x + 0.6, y + 0.45, CZ - 0.015),
                    (x - 0.6, y + 0.45, CZ - 0.015)], (0, 0, -1), 'gun_ceiling3', [(0, 0), (1, 0), (1, 1), (0, 1)], 245, 235, False)

# ---- the kitchen at the back: a small room for washing up, in the corner behind the counter.
PX, PY = -22.20, 3.92  # its west and north faces
KDOOR = (1.95, 2.84)  # the doorway along y
wall((PX, YS), (PX, PY), FL, LEDGE, (-1, 0, 0), [(KDOOR[0] - YS, KDOOR[1] - YS, FL, DOOR_TOP)], tint=140)
wall((PX + 0.1, YS), (PX + 0.1, PY - 0.1), FL, LEDGE, (1, 0, 0), [(KDOOR[0] - YS, KDOOR[1] - YS, FL, DOOR_TOP)], tint=140)
wall((PX, YS2), (PX, PY), LEDGE, CZ, (-1, 0, 0), tint=140)
wall((PX + 0.1, YS2), (PX + 0.1, PY - 0.1), LEDGE, CZ, (1, 0, 0), tint=140)
wall((PX, PY), (XE, PY), FL, LEDGE, (0, 1, 0))
wall((PX + 0.1, PY - 0.1), (XE, PY - 0.1), FL, LEDGE, (0, -1, 0))
wall((PX, PY), (XE2, PY), LEDGE, CZ, (0, 1, 0))
wall((PX + 0.1, PY - 0.1), (XE2, PY - 0.1), LEDGE, CZ, (0, -1, 0))
for y, facing in ((KDOOR[0], 1), (KDOOR[1], -1)):
    shell.face([(PX, y, FL), (PX + 0.1, y, FL), (PX + 0.1, y, DOOR_TOP), (PX, y, DOOR_TOP)], (0, facing, 0), 'mp_cj_cardboard128',
               [(0, 0), (0.1, 0), (0.1, 2), (0, 2)], 100, 85)
shell.face([(PX, KDOOR[0], DOOR_TOP), (PX + 0.1, KDOOR[0], DOOR_TOP), (PX + 0.1, KDOOR[1], DOOR_TOP), (PX, KDOOR[1], DOOR_TOP)],
           (0, 0, -1), 'mp_cj_cardboard128', [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], 100, 85)

# ---- the square pillars of the original room, with a wooden band.
PILLARS = (-27.55, -22.20)
TABLE_Y = 5.92  # the middle row of tables
for x in PILLARS:
    for (ax, ay), (bx, by), facing in (((-1, -1), (1, -1), (0, -1, 0)), ((1, -1), (1, 1), (1, 0, 0)), ((1, 1), (-1, 1), (0, 1, 0)),
                                       ((-1, 1), (-1, -1), (-1, 0, 0))):
        wall((x + ax * 0.17, TABLE_Y + ay * 0.17), (x + bx * 0.17, TABLE_Y + by * 0.17), FL, CZ, facing,
             tint=150 if facing[0] == 0 else 135)
    shell.box((x - 0.19, TABLE_Y - 0.19, CZ - 0.09), (x + 0.19, TABLE_Y + 0.19, CZ - 0.01), 'mp_cj_cardboard128', 100)

# ---- tables: the wood and the metal foot of the game.
TABLE_TOP = FL + 0.76


def table(x, y, wide, deep):
    shell.box((x - wide / 2, y - deep / 2, TABLE_TOP - 0.05), (x + wide / 2, y + deep / 2, TABLE_TOP), 'mp_cj_cardboard128',
              (132, 126, 112), 0.8, solid=False)
    shell.box((x - 0.06, y - 0.06, FL + 0.04), (x + 0.06, y + 0.06, TABLE_TOP - 0.05), 'mp_cj_sheetmetal', 110, solid=False)
    shell.box((x - 0.24, y - 0.24, FL), (x + 0.24, y + 0.24, FL + 0.04), 'mp_cj_sheetmetal', 90, solid=False)
    # One solid block, a little smaller than the top, so that chairs stand beside it.
    shell.collision.boxes.append((*(np.array((x - wide / 2 + 0.05, y - deep / 2 + 0.05, FL)) - shell.origin),
                                  *(np.array((x + wide / 2 - 0.05, y + deep / 2 - 0.05, TABLE_TOP)) - shell.origin), 0, 0, 187, 0))


MIDDLE = (-28.90, -26.20, -23.50, -20.90)
for x in MIDDLE:
    table(x, TABLE_Y, 1.30, 0.80)
WINDOW_TABLES = [(a + b) / 2 for a, b in WINDOWS]
for x in WINDOW_TABLES:
    table(x, 9.93, 0.72, 1.22)

# ---- behind the counter: a work top with a steel front, a hood over the cookers, and a shelf.
shell.box((-24.45, YS, FL), (-22.35, 1.72, FL + 0.86), 'mp_cj_sheetmetal', 120, 0.7)
shell.box((-24.48, YS, FL + 0.86), (-22.32, 1.76, FL + 0.91), 'mp_cj_sheetmetal', 165, 0.7)
shell.box((-28.10, YS, FL + 1.78), (-25.10, 1.95, FL + 1.96), 'mp_cj_sheetmetal', 150, 0.7)
shell.box((-27.90, YS, FL + 1.96), (-25.30, 1.55, LEDGE), 'mp_cj_sheetmetal', 125, 0.7, skip='Z')

# The floor of the game is checkered up to the door sill.
for q0, q1 in ((0.0, INNER + 0.02),):
    c = [corner(-DOOR_HALF, q0, FL), corner(DOOR_HALF, q0, FL), corner(DOOR_HALF, q1, FL), corner(-DOOR_HALF, q1, FL)]
    shell.face(c, (0, 0, 1), 'mp_cj_sheetmetal', [(0, 0), (1, 0), (1, 0.3), (0, 0.3)], 105, 95)

# Inside the door the sides of the doorway are painted like the window frames. Outside it is the stone of the building.
for q0, q1, facing in (((-DOOR_HALF, DOOR_AT, FL), (-DOOR_HALF, INNER, DOOR_TOP), R[0]), ((DOOR_HALF, DOOR_AT, FL), (DOOR_HALF, INNER, DOOR_TOP), -R[0])):
    c = [corner(q0[0], q0[1], q0[2]), corner(q1[0], q1[1], q0[2]), corner(q1[0], q1[1], q1[2]), corner(q0[0], q0[1], q1[2])]
    shell.face(c, facing, 'dm_paint', [(0, 0), (1, 0), (1, 1), (0, 1)], (130, 124, 108), (104, 100, 86))
c = [corner(-DOOR_HALF, DOOR_AT, DOOR_TOP), corner(DOOR_HALF, DOOR_AT, DOOR_TOP), corner(DOOR_HALF, INNER, DOOR_TOP), corner(-DOOR_HALF, INNER, DOOR_TOP)]
shell.face(c, (0, 0, -1), 'dm_paint', [(0, 0), (1, 0), (1, 1), (0, 1)], (116, 110, 96), (92, 88, 76))

# ---- the windows: cream frames with two panes, as in the painted ones.
CREAM = (138, 132, 116)
for x0, x1 in WINDOWS:
    for y, facing in ((x0, 1), (x1, -1)):
        shell.face([(y, YN, SILL), (y, wall_y(y), SILL), (y, wall_y(y), HEAD), (y, YN, HEAD)], (facing, 0, 0), 'dm_paint',
                   [(0, 0), (1, 0), (1, 1), (0, 1)], CREAM, (110, 105, 92))
    for z, facing in ((SILL, 1), (HEAD, -1)):
        shell.face([(x0, YN, z), (x1, YN, z), (x1, wall_y(x1), z), (x0, wall_y(x0), z)], (0, 0, facing), 'dm_paint',
                   [(0, 0), (1, 0), (1, 1), (0, 1)], CREAM, (110, 105, 92))
    # Boards on the inside, and a sill.
    shell.box((x0 - 0.07, YN - 0.025, HEAD), (x1 + 0.07, YN, HEAD + 0.06), 'mp_cj_cardboard128', 105, solid=False)
    shell.box((x0 - 0.09, YN - 0.07, SILL - 0.05), (x1 + 0.09, YN, SILL), 'mp_cj_cardboard128', 115, solid=False)
    for bx0, bx1 in ((x0 - 0.06, x0), (x1, x1 + 0.06)):
        shell.box((bx0, YN - 0.025, SILL), (bx1, YN, HEAD), 'mp_cj_cardboard128', 105, solid=False)
    # The metal frame at the outer face, with the post in the middle.
    m = (x0 + x1) / 2
    front = wall_y(x1) + 0.045  # the painted window was 4 cm before the wall, and the frame takes its place
    for low, high in (((x0, SILL), (x0 + 0.06, HEAD)), ((x1 - 0.06, SILL), (x1, HEAD)), ((m - 0.035, SILL + 0.06), (m + 0.035, HEAD - 0.06)),
                      ((x0 + 0.06, SILL), (x1 - 0.06, SILL + 0.06)), ((x0 + 0.06, HEAD - 0.06), (x1 - 0.06, HEAD))):
        y = wall_y((low[0] + high[0]) / 2)
        shell.box((low[0], y - 0.035, low[1]), (high[0], front, high[1]), 'dm_paint', (128, 122, 106), solid=False)


# ---------------------------------------------------------------------------------------------- pictures on the walls
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(picture, seed):
    """Grain and stains, like the textures of the game."""
    rng = np.random.default_rng(seed)
    a = np.asarray(picture.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (9, 9), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a * (0.87 + 0.13 * stains[..., None] / 255) + rng.normal(0, 5, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def middle_text(d, width, y, text, size, colour, face='arialbd'):
    f = font(size, face)
    long = d.textlength(text, font=f)
    assert long < width * 0.9, text
    d.text(((width - long) / 2, y), text, font=f, fill=colour)


def menu_picture():
    """A black letter board with two columns."""
    im = Image.new('RGB', (1024, 512), (24, 24, 26))
    d = ImageDraw.Draw(im)
    for y in range(92, 500, 13):
        d.line((14, y, 1010, y), fill=(38, 38, 40), width=2)
    d.rectangle((0, 0, 1023, 511), outline=(122, 30, 20), width=14)
    middle_text(d, 1024, 22, 'MONTGOMERY  HOME  COOKING', 52, (232, 190, 80))
    columns = ((('BREAKFAST', None), ('Eggs & Grits', '2.25'), ('Short Stack', '1.95'), ('Biscuits & Gravy', '1.75'), ('Ham Steak', '3.40'),
                ('Coffee', '.55')),
               (('FROM THE COUNTER', None), ('Fried Chicken', '4.25'), ('Meatloaf', '3.95'), ('Pot Roast', '4.75'), ('Mac & Cheese', '1.50'),
                ('Peach Cobbler', '1.35')))
    for k, column in enumerate(columns):
        left = 52 + 496 * k
        for i, (what, price) in enumerate(column):
            y = 106 + 64 * i
            if price is None:
                d.text((left, y), what, font=font(36), fill=(232, 110, 90))
                continue
            d.text((left, y), what.upper(), font=font(33), fill=(232, 232, 224))
            f = font(33)
            d.text((left + 426 - d.textlength(price, font=f), y), price, font=f, fill=(232, 232, 224))
    return worn(im, 11)


def photo(name, *args, **kw):
    """pictures.photo, kept in a file: a wide view takes many seconds to draw."""
    path = os.path.join(os.path.dirname(__file__), '..', 'out', p.name, 'photo_%s.png' % name)
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pictures.photo(*args, **kw).save(path)
    return Image.open(path).convert('RGB')


def framed(view, words, seed):
    """An old photograph with its caption, on a light mount."""
    im = Image.new('RGB', (512, 400), (214, 204, 180))
    d = ImageDraw.Draw(im)
    im.paste(view.resize((460, 312), Image.LANCZOS), (26, 22))
    middle_text(d, 512, 346, words, 30, (56, 42, 30), 'georgiab')
    return worn(im, seed).resize((512, 512), Image.LANCZOS)


def order_picture():
    im = Image.new('RGB', (512, 256), (222, 212, 180))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 501, 245), outline=(130, 34, 24), width=10)
    middle_text(d, 512, 40, 'PLEASE ORDER', 54, (130, 34, 24))
    middle_text(d, 512, 108, 'AT THE COUNTER', 46, (130, 34, 24))
    middle_text(d, 512, 180, 'We bring it to your table', 32, (44, 36, 28), 'georgia')
    return worn(im, 12)


def note_picture():
    """The one joke: a note by hand beside the till."""
    im = Image.new('RGB', (256, 256), (236, 226, 140))
    d = ImageDraw.Draw(im)
    for i, text in enumerate(('NO TABS!', 'Not even', 'for family.', 'ESPECIALLY', 'for family.')):
        middle_text(d, 256, 16 + 45 * i, text, 36, (40, 40, 90), 'comicbd')
    return worn(im, 13)


def clock_picture():
    im = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 251, 251), fill=(130, 34, 24, 255))
    d.ellipse((22, 22, 233, 233), fill=(232, 228, 214, 255))
    for i in range(1, 13):
        a = np.radians(i * 30)
        text = str(i)
        d.text((128 + 82 * np.sin(a) - d.textlength(text, font=font(26)) / 2, 128 - 82 * np.cos(a) - 15), text, font=font(26), fill=(30, 28, 26))
    d.line((128, 128, 128 + 55, 128 + 4), fill=(20, 20, 20), width=9)
    d.line((128, 128, 128 - 24, 128 - 82), fill=(20, 20, 20), width=6)
    d.ellipse((119, 119, 137, 137), fill=(130, 34, 24))
    return im


def hang(name, picture, centre, facing, width, height, deep=0.025, edge=(92, 62, 40)):
    """A flat thing on a wall. centre: on the wall face. facing: the direction into the room."""
    p.texture(name, picture)
    n = np.array((*facing, 0.0))
    right = np.cross((0, 0, 1), n)  # to the right for somebody who looks at it
    c = np.array(centre, float)
    q = lambda u, v, w: c + right * u * width / 2 + (0, 0, v * height / 2) + n * w
    shell.face([q(-1, -1, deep), q(1, -1, deep), q(1, 1, deep), q(-1, 1, deep)], n, name, [(0, 1), (1, 1), (1, 0), (0, 0)], 170, 140, False)
    if edge is None:
        return
    for a, b, out in (((-1, -1), (1, -1), (0, 0, -1)), ((1, -1), (1, 1), right), ((1, 1), (-1, 1), (0, 0, 1)), ((-1, 1), (-1, -1), -right)):
        shell.face([q(*a, 0), q(*b, 0), q(*b, deep), q(*a, deep)], out, 'dm_paint', [(0, 0), (1, 0), (1, 1), (0, 1)], edge, edge, False)


hang('dm_menu', menu_picture(), (-23.40, YS, FL + 1.82), (0, 1), 1.80, 0.90)
hang('dm_order', order_picture(), (XW, 6.0, FL + 1.55), (1, 0), 0.90, 0.45)
hang('dm_town', framed(photo('town', (1250, 300, 45), (1320, 240, 20), (552, 374), radius=170, old=True), 'Montgomery, 1958', 21),
     (XE, 7.1, FL + 1.52), (-1, 0), 0.92, 0.80, 0.035)
hang('dm_works', framed(photo('works', (1300, 300, 35), (1340, 270, 26), (552, 374), radius=130, old=True), 'The Sprunk works', 22),
     (XE, 5.2, FL + 1.55), (-1, 0), 0.70, 0.58, 0.035)
hang('dm_clock', clock_picture(), (XW, 3.95, FL + 1.93), (1, 0), 0.42, 0.42, 0.04, None)
hang('dm_note', note_picture(), (-23.20, 3.94, FL + 0.74), (0, 1), 0.27, 0.27, 0.006, None)  # on the counter, under the till


# ---------------------------------------------------------------------------------------------- glass
def glass_picture():
    """Clean window glass: nearly clear, with one soft band of reflected sky."""
    y, x = np.mgrid[0:64, 0:64] / 63.0
    band = np.exp(-((x + y - 0.8) / 0.22) ** 2)
    a = np.zeros((64, 64, 4))
    a[..., :3] = (170, 196, 208)
    a[..., 3] = 34 + 17 * band
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


p.texture('dm_glass', glass_picture(), plain=True)
panes = Shell((-26.0, wall_y(-26.0), GROUND))
for x0, x1 in WINDOWS:
    y0, y1 = wall_y(x0) - 0.018, wall_y(x1) - 0.018
    panes.face([(x0, y0, SILL), (x1, y1, SILL), (x1, y1, HEAD), (x0, y0, HEAD)], (0, 1, 0), 'dm_glass',
               [(0, 1), (1, 1), (1, 0), (0, 0)], 200, 110)
glass = p.make(panes.parts(), panes.origin, panes.collision, name='ar_dmontglass')
glass.flags = 0x200004  # seen from both sides, and drawn last

# ---------------------------------------------------------------------------------------------- the building
building = p.building
parts = []
for q in building.parts:
    v = q.v[q.t]
    here = (v[:, :, 0].max(1) < -19) & (v[:, :, 0].min(1) > -33.5) & (v[:, :, 1].min(1) > 0) & (v[:, :, 1].max(1) < 12)
    painted = [i for i in np.flatnonzero(here) if q.texture(i) in ('sw_storewin01', 'sw_door18')]
    if painted:
        q = q.keep(np.setdiff1d(np.arange(len(q.t)), painted))
    for x0, x1 in WINDOWS:
        q = cut.part(q, (x0, 10.3, SILL), (x1, 10.95, HEAD))
    q = cut.part(q, (-DOOR_HALF, -0.15, SILL_DOOR), (DOOR_HALF, 0.45, DOOR_TOP), R, CORNER)
    parts.append(q)
doorway = cut.frame((-DOOR_HALF, 0.0, SILL_DOOR), (DOOR_HALF, DOOR_AT, DOOR_TOP), 1, 'sw_wall03', uv=0.35)
doorway.v = doorway.v @ R + CORNER
doorway.normal = doorway.normal @ R
# The same light as the wall around it.
doorway.day = np.tile((70, 66, 62, 255), (len(doorway.v), 1)).astype(np.uint8)
doorway.night = np.tile((34, 28, 20, 255), (len(doorway.v), 1)).astype(np.uint8)
parts.append(doorway)

solid = building.collision
solid = cut.collision(solid, (XW, YS, FL - 0.02), (XE, 9.30, CZ))
solid = cut.collision(solid, (-30.90, 9.30, FL - 0.02), (XE, YN, CZ))
solid = cut.collision(solid, (-0.85, INNER - 0.01, FL - 0.02), (0.85, 1.6, CZ), R, CORNER)
solid = cut.collision(solid, (-DOOR_HALF - 0.05, -0.15, FL - 0.02), (DOOR_HALF + 0.05, 0.40, DOOR_TOP), R, CORNER)
for x0, x1 in WINDOWS:
    solid = cut.collision(solid, (x0, 10.3, SILL), (x1, 10.95, HEAD))
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------- furniture of the game


def stand(number, centre, bottom, turn=0):
    """A model of the game, turned counter-clockwise, with its middle over `centre` (x, y) and its lowest point at `bottom`."""
    thing = p.add(number, (0, 0, 0))
    thing.rows = scene.move([thing], turn, thing.position, thing.position)[0].rows @ np.eye(3)
    thing.rows = sets.turn(turn) @ p.building.rows
    v = p.building.local(np.vstack([thing.world(q.v) for q in thing.parts]))
    move = np.array([centre[0], centre[1], bottom]) - ((v.min(0) + v.max(0)) / 2 * (1, 1, 0) + (0, 0, v[:, 2].min()))
    thing.position = p.world(p.building.local(thing.position) + move)[0]
    return thing


COUNTER_Y, COUNTER_TOP = 3.57, FL + 1.05
# Two glass cases and two plain ends with tills, from west to east. The clerks stand south of them.
for x in (-27.83, -25.42):
    # A number of our own gives it 100 m: the game shows its cases only from 50 m, and people would see them appear in the windows.
    p.model(stand(2448, (x, COUNTER_Y - 0.01), FL, 180))
for x in (-23.72, -22.72):
    stand(2446, (x, COUNTER_Y), FL, 180)
stand(2369, (-23.65, COUNTER_Y - 0.1), COUNTER_TOP, 180)  # the till: its keys face the waitress
for x in (-27.6, -26.6):
    stand(2417, (x, YS + 0.47), FL, 180)  # cookers
stand(2415, (-25.6, YS + 0.55), FL, 180)  # the fryer
stand(2421, (-22.75, YS + 0.3), FL + 0.91, 180)  # a microwave
stand(2500, (-23.45, YS + 0.3), FL + 0.91, 180)  # coffee machines
stand(2500, (-24.0, YS + 0.3), FL + 0.91, 180)
# The fridge with the cans, squeezed under the ledge.
fridge = stand(2452, (XW + 0.45, 2.25), FL, 90)
squeezed = bend(fridge, lower_ceiling(at(0, 0, FL)[2], 1.2, 2.45, 2.18))
p.room[p.room.index(fridge)] = squeezed
p.model(squeezed, 'ar_dmontfridge')
sets.drinks(p, (-31.52, 2.25, FL), 0, 1.36, (0.175, 0.565, 1.04, 1.475))  # its shelves are empty in the game

# The chair of the original room has 240 triangles, and we need 32 chairs. This is its shape with 54, with its own two textures.
for name in ('cj_wood5', 'cj_chrome2'):
    p.texture(name, like=('cj_tables', name))


def block(x, y, half, high):
    """Collision for a thing that has none of its own."""
    shell.collision.boxes.append((*(np.array((x - half, y - half, FL)) - shell.origin), *(np.array((x + half, y + half, FL + high)) - shell.origin), 0, 0, 187, 0))


def chair(x, y, looks):
    """looks: the direction in which the person on the chair looks, in degrees in the building."""
    block(x, y, 0.22, 1.0)
    spin = np.radians(looks - 180)  # the shape below looks to -x, like the model of the game
    turn = np.array([[np.cos(spin), np.sin(spin), 0], [-np.sin(spin), np.cos(spin), 0], [0, 0, 1]])
    base = np.array((x, y, FL + 0.50))  # the chair of the game has its origin half a metre over the floor

    def add(points, facing, texture, uv):
        shell.face(np.array(points) @ turn + base, np.array(facing, float) @ turn, texture, uv, 215, 168, False)

    seat = [(-0.28, -0.19), (-0.20, -0.27), (0.19, -0.23), (0.19, 0.23), (-0.20, 0.275), (-0.28, 0.20)]
    for z, up in ((-0.004, 1), (-0.045, -1)):
        add([(u, v, z) for u, v in seat], (0, 0, up), 'cj_wood5', [(0.5 + v, 0.3 + u) for u, v in seat])
    for (u0, v0), (u1, v1) in zip(seat, seat[1:] + seat[:1]):
        add([(u0, v0, -0.045), (u1, v1, -0.045), (u1, v1, -0.004), (u0, v0, -0.004)], (v1 - v0, u0 - u1, 0), 'cj_wood5',
            [(0, 0.6), (0.3, 0.6), (0.3, 0.65), (0, 0.65)])
    # The curved back, seen from both sides, with the hole above the seat: (height, how far back, half width, half width of the hole).
    rows = ((-0.02, 0.19, 0.225, 0.10), (0.128, 0.234, 0.252, 0.07), (0.351, 0.283, 0.246, 0), (0.463, 0.293, 0.20, 0), (0.515, 0.305, 0.03, 0))
    for i, (low, high) in enumerate(zip(rows, rows[1:])):
        for left, right in (((-1, 0), (0, -1)), ((0, 1), (1, 0))) if i == 0 else (((-1, 0), (1, 0)),):
            quad = [(low[1], left[0] * low[2] + left[1] * low[3], low[0]), (low[1], right[0] * low[2] + right[1] * low[3], low[0]),
                    (high[1], right[0] * high[2] + right[1] * high[3], high[0]), (high[1], left[0] * high[2] + left[1] * high[3], high[0])]
            uv = [(0.5 + v / 0.6, 0.55 - (w + 0.02)) for _, v, w in quad]
            for facing in (-1, 1):
                add(quad, (facing, 0, -facing * 0.3), 'cj_wood5', uv)
    # Four legs with three sides each.
    for u, v in ((-0.20, -0.22), (-0.20, 0.22), (0.16, -0.20), (0.16, 0.20)):
        top, foot = np.array((u, v, -0.045)), np.array((u * 1.25, v * 1.1, -0.50))
        ring = [np.array((np.cos(a), np.sin(a), 0)) for a in np.radians((0, 120, 240, 360))]
        for q0, q1 in zip(ring, ring[1:]):
            add([foot + q0 * 0.016, foot + q1 * 0.016, top + q1 * 0.016, top + q0 * 0.016], (q0 + q1) / 2, 'cj_chrome2',
                [(0.1, 1), (0.4, 1), (0.4, 0.55), (0.1, 0.55)])


# Middle row: two chairs on each long side. A few were left a little turned.
SKEW = {(0, 1): 12, (1, 2): -16, (2, 0): 8, (3, 3): -10}
for i, x in enumerate(MIDDLE):
    for k, (dx, dy, looks) in enumerate(((-0.33, -0.68, 90), (0.33, -0.68, 90), (-0.33, 0.68, 270), (0.33, 0.68, 270))):
        chair(x + dx, TABLE_Y + dy, looks + SKEW.get((i, k), 0))
for i, x in enumerate(WINDOW_TABLES):
    for k, (dx, y, looks) in enumerate(((-0.60, 9.62, 0), (-0.60, 10.22, 0), (0.60, 9.62, 180), (0.60, 10.22, 180))):
        chair(x + dx, y - 0.02, looks + (9 if (i + k) % 5 == 0 else 0))

def plate_of_game(number, name):
    """The top of a plate of the game, as a picture for a plate of our own. Returns the radius of the plate."""
    thing = scene.Thing(*assets.models()[number][:2], (0, 0, 0), number=number)
    v = np.vstack([q.v for q in thing.parts])
    middle, size = (v.min(0) + v.max(0)) / 2, float(np.ptp(v, axis=0)[:2].max())
    far = size / 2 / np.tan(np.radians(5))
    colour, depth = scene.view([thing], middle + (0, 0, far), middle, (256, 256), 10, culling=False, up=(0, 1, 0))
    colour = np.clip(colour, 0, 255)
    colour[depth > 1e8] = (222, 222, 216)  # white china where the model is not round
    p.texture(name, Image.fromarray(colour.astype(np.uint8)), plain=True)
    return size / 2


PLATE_SIZE = {name: plate_of_game(number, name) for name, number in (('dm_plate1', 2829), ('dm_plate2', 2830))}


def food_picture():
    """One picture for all food and table things: pictures of the game, 4 in a row."""
    cakes = lambda x, y, x1, y1: ('bistro', 'cakes', (x / 256, y / 256, x1 / 256, y1 / 256))
    cells = [cakes(56, 6, 98, 48), cakes(146, 3, 190, 47), cakes(80, 76, 128, 124), cakes(196, 154, 244, 202),
             cakes(139, 119, 183, 163), ('gb_foodwrap01', 'cj_napkin', None),
             ('donut_tray', 'donut2_rb', None), ('donut_tray', 'donut3_rb', None), ('cscastray', 'cj_bread_1', (0.06, 0.06, 0.94, 0.94)),
             ('burger_tray', 'salad', (0.25, 0.25, 0.75, 0.75)), ('ab_trukstpb', 'ketchup', None), ('ab_trukstpb', 'mustard', None),
             ('ab_trukstpb', 'napkin_disp', None), ('osa_lspd_kdec', 'cj_bread', None)]
    sheet = Image.new('RGBA', (512, 512))
    for i, (archive, texture, box) in enumerate(cells):
        sheet.paste(pictures.crop(archive, texture, box, (128, 128)), (i % 4 * 128, i // 4 * 128))
    return sheet.convert('RGB')


p.texture('dm_food', food_picture())
(TART, PIE, CHERRY, CHOCOLATE, ORANGE, CLOTH,
 SUGAR_DONUT, DONUT, BREAD, SALAD, KETCHUP, MUSTARD, NAPKINS, CRUST) = range(14)


def cell(number, u, v):
    """The place in 'dm_food' of the point (u, v) of one of its pictures. v runs down."""
    return ((number % 4 + 0.02 + 0.96 * u) / 4, (number // 4 + 0.02 + 0.96 * v) / 4)


def piece(corners, facing, number, uvs=((0, 1), (1, 1), (1, 0), (0, 0)), light=(178, 178, 178)):
    shell.face(corners, facing, 'dm_food', [cell(number, u, v) for u, v in uvs], light, tuple(int(c * 0.85) for c in light), False)


def circle(sides, turn=0.0):
    return [np.array((np.cos(a), np.sin(a), 0)) for a in turn + np.linspace(0, 2 * np.pi, sides + 1)]


def tub(x, y, z, low, high, height, side, top=None, sides=8, light=(178, 178, 178), turn=np.pi / 8):
    """A round thing: radius `low` at its foot and `high` at its top. side, top: pictures of 'dm_food'."""
    centre, ring = np.array((x, y, z)), circle(sides, turn)
    up = np.array((0, 0, height))
    for q0, q1 in zip(ring, ring[1:]):
        piece([centre + q0 * low, centre + q1 * low, centre + q1 * high + up, centre + q0 * high + up], q0 + q1, side, light=light)
    if top is not None:
        piece([centre + q * high + up for q in ring[:-1]], (0, 0, 1), top,
              [(0.5 + 0.48 * q[0], 0.5 - 0.48 * q[1]) for q in ring[:-1]])


def donut(x, y, z, number):
    centre, ring = np.array((x, y, z)), circle(8)
    inner, outer, up = 0.026, 0.078, np.array((0, 0, 0.045))
    flat = lambda q, radius: (0.5 + 0.48 * q[0] * radius / outer, 0.5 - 0.48 * q[1] * radius / outer)
    for q0, q1 in zip(ring, ring[1:]):
        piece([centre + q0 * inner + up, centre + q0 * outer + up * 0.5, centre + q1 * outer + up * 0.5, centre + q1 * inner + up],
              (0, 0, 1), number, [flat(q0, inner), flat(q0, outer), flat(q1, outer), flat(q1, inner)])
        piece([centre + q0 * outer * 0.8, centre + q1 * outer * 0.8, centre + q1 * outer + up * 0.5, centre + q0 * outer + up * 0.5],
              q0 + q1, CRUST)


def sandwich(x, y, z):
    """Half a sandwich on its long side, with the cut towards the customers in the north."""
    half, deep, high = 0.085, 0.07, 0.13
    back = [np.array((x - half, y - deep / 2, z)), np.array((x + half, y - deep / 2, z)), np.array((x, y - deep / 2, z + high))]
    front = [c + (0, deep, 0) for c in back]
    triangle = ((0, 1), (1, 1), (0.5, 0))
    piece(front, (0, 1, 0), BREAD, ((1, 1), (0, 1), (0.5, 0)))
    piece(back, (0, -1, 0), BREAD, triangle)
    for i, facing in ((0, (-high, 0, half)), (1, (high, 0, half))):
        # Bread, salad and bread again, from the back to the front.
        for k, (from_, to, number) in enumerate(((0, 0.25, BREAD), (0.25, 0.75, SALAD), (0.75, 1, BREAD))):
            low, top = back[i] + (0, deep * from_, 0), back[2] + (0, deep * from_, 0)
            uvs = ((1, 1), (0, 1), (0, 0), (1, 0)) if i == 0 else ((0, 1), (1, 1), (1, 0), (0, 0))
            piece([low, low + (0, deep * (to - from_), 0), top + (0, deep * (to - from_), 0), top], facing, number, uvs)


def bottle(x, y, z, sauce):
    """A squeeze bottle. The ketchup one has its label on the two sides that the guests see."""
    centre, ring, up = np.array((x, y, z)), circle(6), np.array((0, 0, 0.15))
    for q0, q1 in zip(ring, ring[1:]):
        middle = q0 + q1
        labelled = sauce == KETCHUP and abs(middle[0]) < 0.1
        uvs = ((0, 1), (1, 1), (1, 0), (0, 0)) if labelled or sauce == MUSTARD else ((0.05, 0.3), (0.15, 0.3), (0.15, 0.15), (0.05, 0.15))
        # The ring runs counter-clockwise, so q0 is at the left for somebody who looks at this side.
        corners = [centre + q0 * 0.033, centre + q1 * 0.033, centre + q1 * 0.033 + up, centre + q0 * 0.033 + up]
        piece(corners, middle, sauce, uvs)
        neck = centre + up
        piece([neck + q0 * 0.033, neck + q1 * 0.033, neck + (0, 0, 0.065)], middle + (0, 0, 1), sauce,
              ((0.05, 0.3), (0.15, 0.3), (0.1, 0.15)))


def napkin_holder(x, y, z):
    w, d, h = 0.055, 0.03, 0.11
    for side in (-1, 1):
        a, b = np.array((x + side * w, y + side * d, z)), np.array((x - side * w, y + side * d, z))
        piece([a, b, b + (0, 0, h), a + (0, 0, h)], (0, side, 0), NAPKINS)
        a, b = np.array((x + side * w, y - side * d, z)), np.array((x + side * w, y + side * d, z))
        piece([a, b, b + (0, 0, h), a + (0, 0, h)], (side, 0, 0), NAPKINS, ((0, 0.2), (0.15, 0.2), (0.15, 0.05), (0, 0.05)))
    piece([(x - w, y - d, z + h), (x + w, y - d, z + h), (x + w, y + d, z + h), (x - w, y + d, z + h)], (0, 0, 1), CLOTH)


# On every table, what a diner has there.
for i, x in enumerate(MIDDLE + tuple(WINDOW_TABLES)):
    y = TABLE_Y if i < 4 else 10.33
    napkin_holder(x, y, TABLE_TOP)
    bottle(x - 0.10, y + 0.02, TABLE_TOP, KETCHUP)
    bottle(x + 0.10, y + 0.02, TABLE_TOP, MUSTARD)

# The glass cases have shelves at these heights: cakes at the top, pies and sandwiches below them, donuts at the bottom.
SHELVES = (FL + 0.753, FL + 0.973, FL + 1.263)
for case, x in enumerate((-27.83, -25.42)):
    cakes = (CHERRY, CHOCOLATE, ORANGE, CHERRY, TART)
    for k in range(5):
        kind = cakes[(k + case * 2) % 5]
        dark = kind in (CHERRY, CHOCOLATE, TART)
        spot = (x - 0.84 + k * 0.42, 3.55)
        tub(*spot, SHELVES[2], 0.135, 0.135, 0.085, CRUST, light=(112, 68, 48) if dark else (222, 190, 140))
        # A band of cream under the top.
        tub(*spot, SHELVES[2] + 0.085, 0.135, 0.135, 0.025, CLOTH, kind, light=(214, 204, 186))
    side = -1 if case else 1
    for k in range(3):
        tub(x - side * (0.82 - k * 0.34), 3.55, SHELVES[1], 0.11, 0.155, 0.06, CRUST, PIE if k != 1 else TART)
    for k in range(5):
        sandwich(x + side * (0.18 + k * 0.18), 3.56 + 0.03 * (k % 2), SHELVES[1])
    for k in range(7):
        donut(x - 0.78 + k * 0.26, 3.56 + 0.05 * (k % 2), SHELVES[0], (DONUT, SUGAR_DONUT)[(k + case) % 2])


def round_thing(x, y, z, radius, height, top, sides=12, rim=0.0, side_colour=(196, 196, 190)):
    """A plate, a stack of plates or a cup: a top with a picture, and its side. rim: how much wider the top is than the foot."""
    angles = np.linspace(0, 2 * np.pi, sides + 1)
    ring = [np.array((np.cos(a), np.sin(a), 0)) for a in angles]
    centre = np.array((x, y, z))
    lid = [centre + q * radius + (0, 0, height) for q in ring[:-1]]
    shell.face(lid, (0, 0, 1), top, [(0.5 + 0.47 * q[0], 0.5 - 0.47 * q[1]) for q in ring[:-1]], 175, 140, False)
    for q0, q1 in zip(ring, ring[1:]):
        shell.face([centre + q0 * (radius - rim), centre + q1 * (radius - rim), centre + q1 * radius + (0, 0, height),
                    centre + q0 * radius + (0, 0, height)], q0 + q1, 'dm_paint', [(0, 0), (1, 0), (1, 1), (0, 1)],
                   side_colour, tuple(int(c * 0.8) for c in side_colour), False)


for x, y, name in ((-28.60, 5.74, 'dm_plate1'), (-29.22, 6.10, 'dm_plate2'), (-23.82, 6.11, 'dm_plate2'),
                   (WINDOW_TABLES[2] - 0.12, 9.62, 'dm_plate1')):
    round_thing(x, y, TABLE_TOP, PLATE_SIZE[name] * 0.62, 0.018, name, rim=0.04)
round_thing(-23.55, 6.20, TABLE_TOP, 0.042, 0.095, 'mp_cj_cardboard128', 8, side_colour=(150, 146, 138))  # a coffee cup
# The washing-up room: clean plates beside the sink, a crate of spare bottles and an apron on its hook.
# The drainer is north of the two basins, 1.05 above the floor. The floor of the south basin is 0.92 above it.
for y, z, count in ((1.92, 0.92, 5), (2.42, 1.052, 12), (2.76, 1.052, 8)):
    for k in range(count):
        round_thing(-20.16, y, FL + z + k * 0.018, 0.13, 0.018, 'dm_plate2', 8, rim=0.035, side_colour=(214, 214, 206))
CRATE_X, CRATE_Y = -21.68, 1.40
p.texture('dm_slats', like=('crates_n_stuffext', 'cj_slatedwood'))
for dx in (-0.27, 0.25):
    for dy in (-0.19, 0.17):
        shell.box((CRATE_X + dx, CRATE_Y + dy, FL), (CRATE_X + dx + 0.02, CRATE_Y + dy + 0.02, FL + 0.32), 'dm_slats', 150, solid=False)
for level in (0.02, 0.13, 0.24):
    for y in (CRATE_Y - 0.205, CRATE_Y + 0.19):
        shell.box((CRATE_X - 0.29, y, FL + level), (CRATE_X + 0.29, y + 0.015, FL + level + 0.07), 'dm_slats', 165, 2.0, solid=False)
    for x in (CRATE_X - 0.29, CRATE_X + 0.275):
        shell.box((x, CRATE_Y - 0.19, FL + level), (x + 0.015, CRATE_Y + 0.19, FL + level + 0.07), 'dm_slats', 165, 2.0, solid=False)
shell.box((CRATE_X - 0.28, CRATE_Y - 0.19, FL + 0.02), (CRATE_X + 0.28, CRATE_Y + 0.19, FL + 0.11), 'dm_slats', 120, skip='z', solid=False)
for i in range(3):
    for j in range(2):
        bottle(CRATE_X - 0.17 + i * 0.17, CRATE_Y - 0.08 + j * 0.16, FL + 0.11, (KETCHUP, MUSTARD)[j])
block(CRATE_X, CRATE_Y, 0.29, 0.6)
APRON_X = -20.85
shell.box((APRON_X - 0.015, YS, FL + 1.66), (APRON_X + 0.015, YS + 0.05, FL + 1.69), 'dm_paint', 80, skip='y', solid=False)
apron = lambda dx, z, out=0.035: (APRON_X - dx, YS + out, FL + z)
for corners in (((-0.19, 0.72), (0.19, 0.72), (0.17, 1.22), (-0.17, 1.22)), ((-0.10, 1.22), (0.10, 1.22), (0.08, 1.48), (-0.08, 1.48))):
    piece([apron(*c) for c in corners], (0, 1, 0), CLOTH, light=(190, 188, 180))
for side in (-1, 1):  # the two ends of the neck strap meet at the hook
    piece([apron(side * 0.08, 1.48), apron(side * 0.055, 1.48), apron(0, 1.66), apron(side * 0.02, 1.68)], (0, 1, 0), CLOTH,
          light=(160, 156, 146))
piece([apron(dx, z, 0.042) for dx, z in ((-0.11, 0.86), (0.11, 0.86), (0.11, 1.03), (-0.11, 1.03))], (0, 1, 0), CLOTH, light=(160, 158, 152))
for x, y in ((XW + 0.50, 7.75), (XE - 0.50, 10.08)):
    stand(2001, (x, y), FL)  # a plant
    block(x, y, 0.3, 1.2)
stand(2690, (XW + 0.14, 4.6), FL + 0.85, 90)  # a fire extinguisher

walls = p.make(shell.parts(), shell.origin, shell.collision, name='ar_dmontshell')

# ---- the washing-up room.
sets.kitchen(p, (XE, 2.2, FL), 180, units=('sink',), wall_shelf=False, things=False, splash=None)
sets.shelves(p, (-21.25, PY - 0.1, FL), 270, units=1, levels=4, height=1.9, goods=('tins', 'jars'), seed=4)

# ---------------------------------------------------------------------------------------------- doors
hinge = corner(DOOR_HALF + 0.03, DOOR_AT, FL)
door = p.door('shop_narrow', hinge, 45)
kitchen_door = p.door('kitchen', (PX + 0.05, KDOOR[0] - 0.03, FL), 90)

# ---------------------------------------------------------------------------------------------- the zone and the people
p.remove_door('DINER1', 1294.688, 235.702)
p.date_door('DINER1')
# An occluder of the game fills this building and would hide the room.
p.map_lines.append('NoOccluder=1298.77, 228.363, 18.1811')
low, high = p.box()
centre = at((XW + XE) / 2, (YS + YN) / 2, 0)
angle = np.degrees(np.arctan2(p.building.rows[0, 1], p.building.rows[0, 0]))
half = ((XE - XW) / 2 + 0.2, (YN - YS) / 2 + 0.2)
box = '%.2f,%.2f,%.1f, %.2f,%.2f,%.1f' % (centre[0] - half[0], centre[1] - half[1], low[2] - 0.3, centre[0] + half[0], centre[1] + half[1], high[2] + 0.3)
p.ini = '''[Indoor.DinerMontgomery]
Box=%s
Rotation=%.1f
Name=DINER1
Audio=diner1
Sky=4
Windows=1
''' % (box, angle)


def ped(x, y, z=FL + 1.0):
    return '%.2f,%.2f,%.2f' % tuple(at(x, y, z))


def heading(dx, dy):
    """The way a person looks in the game, for a direction in the building."""
    x, y = at(dx, dy, 0)[:2] - at(0, 0, 0)[:2]
    return round(float(np.degrees(np.arctan2(-x, y)))) % 360


# (model, x, y, height over a standing person, direction, animation, what they do). The loops of FOOD have the body 35 cm low.
CROWD = [(168, -27.10, 2.45, 0.0, (0, -1), 'INT_SHOP, shop_loop', 'the cook, at the cookers'),
         (93, -23.75, 2.68, 0.0, (0, 1), 'BAR, Barserve_loop', 'the waitress, at the till'),
         (161, -28.57, 5.24, 0.35, (0, 1), 'FOOD, FF_Sit_Eat1', 'eats at the first table'),
         (157, -28.57, 6.60, 0.35, (0, -1), 'FOOD, FF_Sit_Look', 'sits across from that guest'),
         (159, WINDOW_TABLES[2] - 0.60, 9.60, 0.35, (1, 0), 'FOOD, FF_Sit_Eat2', 'eats at the third window'),
         (131, -23.17, 6.60, 0.0, (0, -1), 'INT_OFFICE, OFF_Sit_Drink', 'drinks coffee at the third table'),
         (15, -26.60, 4.15, 0.0, (0, -1), 'INT_SHOP, shop_lookA', 'looks into the glass case, waiting to order')]
p.ini += '\n[Crowd.DinerMontgomery]\nCenter=%s\nRadius=45\n' % ped((XW + XE) / 2, 6.0) + ''.join(
    'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, c[0], ped(c[1], c[2], FL + 1 + c[3]), heading(*c[4]), i + 1, c[5])
    for i, c in enumerate(CROWD))

# Guests from the street: in at the corner door, down the aisle between the two rows of tables.
NODES = [tuple(corner(0, -1.3, 0)[:2]), tuple(corner(0, 0.9, 0)[:2]), (-30.7, 8.2), (-28.0, 8.0), (-25.5, 8.0), (-22.2, 8.0),
         (-30.7, 4.75), (-28.0, 4.75), (-24.6, 4.75)]
LINKS = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (3, 7), (7, 8), (8, 9)]
SPOTS = [(9, (0, -1)), (8, (0, -1)), (6, (0, 1)), (4, (0, -1))]  # the till, the glass case, a free window, a table
EXITS = [(-33.9, 1.0), (-42.0, 11.0)]  # south along the west pavement, and west over the side street; nobody in the room sees either
p.ini += '''
[Shop.DinerMontgomery]
Center=%s
Radius=40
PickRadius=30
Max=2
Interval=20,50
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=9, %d
''' % (ped(-26.0, 6.0), *[ped(x, y, GROUND + 1.0) for x, y in EXITS],
       '\n'.join('Node%d=%s' % (i + 1, ped(x, y, FL + 1.0 if i else GROUND + 1.0)) for i, (x, y) in enumerate(NODES)),
       ','.join('%d-%d' % q for q in LINKS), '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)),
       heading(0, -1))

# ---------------------------------------------------------------------------------------------- what must work
p.explain('plain: ar_dmontfridge', 'the fridge of the game, squeezed under the ledge. Its untextured faces are so in the game')
p.street = at(*corner(0, -1.6, GROUND + 0.6))
p.opening((-DOOR_HALF, -0.03, SILL_DOOR), (DOOR_HALF, INNER, DOOR_TOP))
p.openings[-1].update(rows=R @ p.building.rows, origin=at(*CORNER))
for x0, x1 in WINDOWS:
    p.opening((x0, YN, SILL), (x1, wall_y(x1) + 0.05, HEAD))  # the painted windows were 4 cm before the wall
floor = FL + 0.6
p.goals = {'inside the door': at(*corner(0, 1.0, floor)), 'the aisle': at(-25.0, 8.0, floor), 'the till': at(-23.7, 4.4, floor),
           'the glass cases': at(-27.0, 4.4, floor), 'behind the counter': at(-24.8, 2.55, floor), 'the washing-up room': at(-21.3, 2.4, floor),
           'the east end': at(-20.3, 8.0, floor)}
EYES = [at(x, y, FL + 1.65) for x, y in ((-30.8, 8.6), (-31.0, 9.2), (-28.6, 8.0), (-24.5, 8.0), (-20.4, 8.0), (-29.5, 4.4),
                                          (-23.6, 4.4), (-26.0, 2.5), (-30.0, 2.5), (-21.3, 2.3), (-20.3, 5.0), (-27.5, 9.6))]


def look(eye, target, size=(800, 500), fov=75, **kw):
    return scene.picture(p.things(), at(*eye), at(*target), size, fov, **kw)


def progress():
    path = os.path.join(p.save(), 'progress.png')
    look((-36.5, 16.0, -1.8), (-28.0, 7.0, -3.2), (1600, 900), 62).save(path + '.new.png')
    os.replace(path + '.new.png', path)


def sheet():
    f = FL
    views = [
        look((-39, 16, -1.5), (-28, 8, -2.0)), look((-25.5, 19, -2.2), (-25.8, 8, -2.8)),
        look((-31.3, 9.0, f + 1.8), (-22.0, 3.5, f + 0.6), fov=90), look((-20.2, 8.4, f + 1.9), (-30.0, 3.0, f + 0.6), fov=90),
        look((-25.8, 8.0, f + 1.7), (-25.8, 2.0, f + 1.0), fov=90), look((-25.5, 4.6, f + 1.8), (-26.5, 10.6, f + 0.9), fov=95),
        look((-30.6, 2.6, f + 1.8), (-22.0, 2.2, f + 0.8), fov=85), look((-22.6, 2.3, f + 1.7), (-31.0, 2.6, f + 0.8), fov=85),
        look((-22.05, 2.4, f + 1.75), (-19.8, 2.2, f + 0.5), fov=100), look((-24.0, 5.0, f + 1.6), (-19.8, 6.5, f + 1.2), fov=80),
        look((-28.0, 7.6, f + 1.6), (-32.2, 5.0, f + 1.2), fov=85), look((-27.0, 7.8, f + 1.6), (-31.9, 10.2, f + 1.0), fov=70),
        look((-26.0, 5.8, 14), (-26.0, 5.9, -4), fov=50, cut=at(0, 0, f + 1.9)[2]),
        look((-26.0, 5.8, 14), (-26.0, 5.9, -4), fov=50, cut=at(0, 0, f + 1.0)[2], collision=True),
        look((-31, 25, 6), (-27, 6, -2), fov=55), look((-8, -12, 6), (-26, 6, -2), fov=55)]
    out = Image.new('RGB', (1600, 500 * ((len(views) + 1) // 2)))
    for i, view in enumerate(views):
        out.paste(view, (800 * (i % 2), 500 * (i // 2)))
    out.save(os.path.join(p.save(), 'views.png'))


if __name__ == '__main__':
    print(p.save(), 'zone box:', box)
    # The checks and the sheet of views take long together: `python places/diner_montgomery.py views` draws the sheet.
    if 'views' in sys.argv:
        sheet()
    else:
        progress()
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
