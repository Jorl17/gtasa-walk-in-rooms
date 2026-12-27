"""The sheriff's office of Angel Pine, with the room barbara-cop of the game.

In the frame of the building: the room lies along the front, turned by 90 degrees, cells to the left. The double barred gate in the
middle leads to a new lobby with the front desk. The gate in the corner leads to a new booking room next to the cells."""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import people as people_
import pictures
from PIL import ImageOps
import scene
from place import Place

p = Place('SheriffAngelPine', 'wtown_bits2_05', (-2150, -2360), 12200, shared=True)

FLOOR = -3.41  # just above the pavement
TOP = FLOOR + 4.0  # the ceiling of the room of the game


def yawed(degrees):
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


# 1. The room as it is in the game: interior 5, floor at 998.15, ceiling 4 m above it.
INTERIOR_FLOOR = 998.15
room = p.interior(322.4, 310, 1000, 14, 5)
# Turned by 90 degrees: the south wall with its door looks to the right, the cells are on the left. The south wall (y 301.9 inside)
# comes to x -6.65.
SOUTH = -6.65
moved = p.put(room, 90, (322.2, 301.9, INTERIOR_FLOOR), (SOUTH, 18.79, FLOOR))
shell = next(t for t in moved if t.name == 'barbara-cop')
# The door of the game has shop stickers. An office door with wired glass comes in its place below.
p.room = moved = [t for t in moved if t.name != 'gen_doorshop3']


# 2. Where the openings are. All in the frame of the building.
# A: the double gate in the middle. B: the single gate in the corner. I: from the lobby to the office. C: from booking to the cells.
A_WALL, A_PLANE = 24.22, 24.37  # inner face of the new front wall, and the plane of the painted gate
B_WALL, B_PLANE = 24.08, 24.23
A_HOLE, B_HOLE = (-6.46, -3.54), (-21.975, -20.54)
A_GATE, B_GATE = (-6.62, -3.44, -0.72), (-22.17, -20.36, -0.72)  # the painted gates: left, right, top
HEAD = FLOOR + 2.47
I_Y = (18.36, 19.25)  # the inner door, of a real size
I_HEAD = FLOOR + 2.07
LOBBY = (-6.54, -0.40, 16.60, A_WALL)  # x from, x to, y from, y to
BOOKING = (-22.90, -19.90, 20.16, B_WALL)

# 3. Openings in the room of the game: the doorway to the lobby and the doorway from booking to the cells.
CUTS = (((-6.85, 18.03, FLOOR - 0.001), (-6.55, 19.55, FLOOR + 2.51)), ((B_HOLE[0], 19.9, FLOOR - 0.001), (B_HOLE[1], 20.2, HEAD)))
for low, high in CUTS:
    shell.parts = [cut.part(q, (low[0], low[1], low[2] + 0.02), high, **p.in_building(shell)) for q in shell.parts]
    shell.collision = cut.collision(shell.collision, (low[0], low[1], low[2] + 0.04), high, **p.in_building(shell))
for q in shell.parts:
    q.extension = dff.hide_glow_behind_walls(q)
# Two pipes of the room run down where booking opens to the cells.
pipes = next(t for t in moved if t.name == 'barb-pipes')
pipes.parts = [cut.without_pieces(q, (B_HOLE[0] - 0.05, 19.4, FLOOR), (B_HOLE[1] + 0.05, 20.2, HEAD), **p.in_building(pipes)) for q in pipes.parts]
p.model(pipes)


# 4. Our own textures.
def font(size, name='arialbd.ttf'):
    return ImageFont.truetype('C:/Windows/Fonts/' + name, size)


def paper(size, ground=(214, 201, 168), seed=1):
    """Old paper: a flat colour with stains and grain."""
    rng = np.random.default_rng(seed)
    small = Image.fromarray((rng.random((8, 8)) * 40).astype(np.uint8)).resize(size, Image.BICUBIC)
    grain = rng.random(size[::-1]) * 14
    a = np.array(ground, float) - np.asarray(small, float)[..., None] * 0.7 - grain[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def lines(d, rows, width=256, ink=(45, 35, 28)):
    """Centred rows of (y, size, text), smaller when a row is too long. A margin of 6 % stays at each side."""
    for y, size, text in rows:
        while d.textlength(text, font=font(size)) > width * 0.88:
            size -= 1
        d.text((width / 2, y), text, font=font(size), fill=ink, anchor='mm')


def wanted():
    """A wanted poster with the face of a pedestrian of the game. The texture of a ped holds one half of the face."""
    half = pictures.crop('wmycr', 'wmycr', (0.64, 0.56, 1.0, 1.0), (72, 128)).convert('RGB')
    im = paper((256, 256), seed=1)
    im.paste(half, (56, 50))
    im.paste(ImageOps.mirror(half), (128, 50))
    d = ImageDraw.Draw(im)
    d.rectangle((55, 49, 200, 178), outline=(45, 35, 28), width=3)
    lines(d, ((26, 36, 'WANTED'), (194, 22, 'CAR THEFT'), (217, 17, 'Seen near Angel Pine'), (239, 20, 'REWARD $500')))
    return im


def county_map():
    """The south west of the state, from the map of the game."""
    low, high, size = (-3000, -3000), (0, -1500), (1024, 512)
    im = pictures.state_map(low, high, size).convert('RGB')
    d = ImageDraw.Draw(im)
    for name, x, y in (('ANGEL PINE', -2160, -2310), ('MOUNT CHILIAD', -2320, -1620), ('FLINT COUNTY', -800, -1960)):
        d.text(pictures.on_map(x, y, low, high, size), name, font=font(34), fill=(255, 255, 255), anchor='mm', stroke_width=3, stroke_fill=(20, 16, 12))
    d.rectangle((0, 0, 1023, 511), outline=(226, 218, 196), width=14)
    d.rectangle((262, 444, 762, 498), fill=(226, 218, 196))
    d.text((512, 470), 'WHETSTONE COUNTY', font=font(40), fill=(30, 22, 16), anchor='mm')
    return im


def notice(rows, ground=(222, 216, 196), size=(256, 256), seed=3, ink=(45, 35, 28)):
    im = paper(size, ground, seed)
    d = ImageDraw.Draw(im)
    d.rectangle((5, 5, size[0] - 6, size[1] - 6), outline=ink, width=3)
    lines(d, rows, size[0], ink)
    return im


def height_chart():
    """From 1.0 m to 2.2 m above the floor."""
    im = paper((128, 512), (212, 208, 196), 8)
    d = ImageDraw.Draw(im)
    for cm in range(100, 221, 5):
        y = int((220 - cm) / 120 * 511)
        long = cm % 10 == 0
        d.line((0, y, 127 if long else 40, y), fill=(30, 28, 26), width=4 if long else 2)
        if long and cm < 220:
            d.text((120, y - 2), '%d\'%d"' % divmod(round(cm / 2.54), 12), font=font(24), fill=(30, 28, 26), anchor='rd')
    return im


def wood():
    rng = np.random.default_rng(11)
    rows = np.asarray(Image.fromarray((rng.random((64, 1)) * 255).astype(np.uint8)).resize((128, 128), Image.BICUBIC), float)
    rows = np.asarray(Image.fromarray((rng.random((1, 24)) * 255).astype(np.uint8)).resize((128, 128), Image.BICUBIC), float)
    a = np.array((96, 62, 38), float) + (rows - 128)[..., None] * (0.11, 0.08, 0.05) + rng.random((128, 128))[..., None] * 10
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def floor_tiles():
    """Vinyl tiles of 30 cm in two tones, with speckles. The picture is 1.2 m."""
    rng = np.random.default_rng(21)
    y, x = np.mgrid[0:256, 0:256]
    a = np.where(((x // 64 + y // 64) % 2)[..., None], (150, 140, 114), (132, 128, 110)).astype(float)
    a += rng.normal(0, 7, (256, 256))[..., None]
    a[rng.random((256, 256)) < 0.03] -= 30
    a[(x % 64 < 1) | (y % 64 < 1)] -= 28
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def ceiling_tiles():
    """Ceiling tiles of 60 cm in a metal grid. The picture is 1.2 m."""
    rng = np.random.default_rng(22)
    y, x = np.mgrid[0:256, 0:256]
    a = np.full((256, 256, 3), (204, 200, 186), float) + rng.normal(0, 5, (256, 256))[..., None]
    a[rng.random((256, 256)) < 0.06] -= 38
    a[(x % 128 < 5) | (y % 128 < 5)] = (160, 160, 158)
    a[(x % 128 == 5) | (y % 128 == 5)] -= 45
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


TILES = p.texture('ar_floor', floor_tiles(), plain=True)
CEILING = p.texture('ar_ceiling', ceiling_tiles(), plain=True)
TILE = 1.2  # metres that one picture of both covers
# The room of the game has one dirty texture on its floor and ceiling. They get the same tiles as the new rooms. A model has one
# texture archive, so the other textures of the room come along into ours.
for name in ('mp_jail_wall', 'mp_diner_sawdust', 'alumox64', 'cj_canvas2'):
    p.texture(name, like=('gf5', name))
for q in shell.parts:
    place = p.building.local(shell.world(q.v))
    normal = np.cross(place[q.t[:, 1]] - place[q.t[:, 0]], place[q.t[:, 2]] - place[q.t[:, 0]])
    up = normal[:, 2] / (np.linalg.norm(normal, axis=1) + 1e-12)
    q.materials = q.materials + [dict(q.materials[0], texture=TILES), dict(q.materials[0], texture=CEILING)]
    for faces, material, level in ((up > 0.9, len(q.materials) - 2, FLOOR), (up < -0.9, len(q.materials) - 1, TOP)):
        faces = np.flatnonzero(faces & (np.abs(place[q.t][:, :, 2] - level).max(1) < 0.05) &
                               np.array([q.texture(i) == 'mp_diner_sawdust' for i in range(len(q.t))]))
        points = q.t[faces].reshape(-1)
        q.t[faces] = np.arange(len(q.v), len(q.v) + len(points)).reshape(-1, 3)
        q.mat[faces] = material
        q.uv = np.vstack([q.uv, place[points][:, :2] / TILE])
        q.v = np.vstack([q.v, q.v[points]])
        q.normal, q.day, q.night = [None if a is None else np.vstack([a, a[points]]) for a in (q.normal, q.day, q.night)]
        place = np.vstack([place, place[points]])
shell.archive = p.archive
p.model(shell)

WALL = p.texture('mp_jail_wall', like=('gf5', 'mp_jail_wall'))
SILL = p.texture('wall256hi', like=('w_towncs_t', 'wall256hi'))
GATE = p.texture('husdr', like=('w_towncs_t', 'husdr'))
BADGE = p.texture('mp_pinesheriff', like=('w_towncs_t', 'mp_pinesheriff'))
WOOD = p.texture('ar_wood', wood(), plain=True)
IRON = p.texture('ar_iron', Image.new('RGB', (16, 16), (34, 33, 36)), plain=True)
RIFLE = p.texture('countryside_rifle', like=('cuntgun', 'countryside_rifle'))
SHOTGUN = p.texture('gun_chrome_shot2', like=('chromegun', 'gun_chrome_shot2'))
# Ordinary papers of a sheriff's office.
PAPERS = {
    'wanted': wanted(),
    'missing': notice(((40, 40, 'MISSING'), (90, 30, 'HIKER'), (138, 22, 'Last seen on'), (168, 22, 'Mount Chiliad'),
                       (218, 22, 'Call the front desk'))),
    'county': county_map(),
    'hours': notice(((52, 34, 'VISITING'), (92, 34, 'HOURS'), (150, 26, 'Mon - Fri'), (188, 26, '10 to 4')), seed=4),
    'firearms': notice(((52, 40, 'NO'), (102, 40, 'FIREARMS'), (170, 22, 'beyond this point'), (222, 20, 'Sheriff\'s Office')), seed=6),
    'dance': notice(((40, 24, 'WHETSTONE COUNTY'), (84, 38, 'DEPUTIES\''), (126, 38, 'BAKE SALE'), (178, 22, 'Proceeds to a second'),
                     (212, 22, 'patrol car')), (206, 190, 120), seed=7),
    'booking': notice(((40, 56, 'BOOKING'), (96, 28, 'Stand still. Face front.')), size=(512, 128), seed=9),
    'desk': notice(((38, 48, 'FRONT DESK'), (92, 26, 'Please wait here')), (58, 40, 28), (512, 128), 10, (232, 214, 160)),
    'roster': notice(((34, 34, 'DUTY ROSTER'), (82, 24, 'MON  Earl'), (112, 24, 'TUE  Ray'), (142, 24, 'WED  Duane'), (172, 24, 'THU  Earl'),
                      (202, 24, 'FRI  Ray'), (232, 20, 'SAT - SUN  on call')), (232, 232, 228), (512, 256), 12),
    'chart': height_chart(),
}
PAPER = {name: p.texture('ar_' + name[:12], picture) for name, picture in PAPERS.items()}

# 5. Faces. Every face has day and night colours: brighter close to a lamp.
LAMPS = [(-3.4, 19.6), (-3.4, 22.6), (-21.4, 22.1), (-12.0, 18.0), (-18.0, 18.0)]


def shade(v):
    near = np.min([np.hypot(v[:, 0] - x, v[:, 1] - y) for x, y in LAMPS], axis=0)
    light = np.clip(168 - 17 * near - 9 * np.abs(v[:, 2] - FLOOR - 2.3), 78, 160)
    day = np.stack([light, light, light * 0.97, np.full(len(v), 255)], 1).astype(np.uint8)
    night = np.stack([light * 0.86, light * 0.83, light * 0.76, np.full(len(v), 255)], 1).astype(np.uint8)
    return day, night


class Mesh:
    """Faces in metres of the building. Each face is visible from the side that `facing` points to."""

    def __init__(self):
        self.v, self.t, self.mat, self.uv, self.names = [], [], [], [], []

    def quad(self, corners, facing, texture, uv):
        c, uv = np.array(corners, float), np.array(uv, float)
        if np.cross(c[1] - c[0], c[2] - c[0]) @ np.array(facing, float) < 0:
            c, uv = c[::-1], uv[::-1]
        if texture not in self.names:
            self.names.append(texture)
        base = len(self.v)
        self.v += list(c)
        self.uv += list(uv)
        self.t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        self.mat += [self.names.index(texture)] * 2

    def rect(self, axis, at, facing, a, b, texture, uv=None, size=1.0):
        """A rectangle in the plane `axis` = at, from a to b on the other two axes, cut into pieces of at most `size` metres so that the
        light can change over it. uv: a function (first, second) -> texture point, by default the scale of the room of the game."""
        others = [i for i in range(3) if i != axis]
        if uv is None:
            uv = (lambda s, h: (s / 4, (TOP - h) / 4)) if axis < 2 else (lambda x, y: (x / 4, y / 4))
        n = [max(1, int(math.ceil((b[i] - a[i]) / size - 1e-6))) for i in (0, 1)]
        for i in range(n[0]):
            for j in range(n[1]):
                corners, points = [], []
                for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = [0, 0, 0]
                    q[axis] = at
                    q[others[0]] = a[0] + (b[0] - a[0]) * (i + di) / n[0]
                    q[others[1]] = a[1] + (b[1] - a[1]) * (j + dj) / n[1]
                    corners.append(q)
                    points.append(uv(q[others[0]], q[others[1]]))
                normal = [0, 0, 0]
                normal[axis] = facing
                self.quad(corners, normal, texture, points)

    def box(self, low, high, texture, scale=1.0, size=4.0):
        for axis in range(3):
            o = [i for i in range(3) if i != axis]
            for at, facing in ((low[axis], -1), (high[axis], 1)):
                self.rect(axis, at, facing, (low[o[0]], low[o[1]]), (high[o[0]], high[o[1]]), texture, lambda s, h: (s * scale, -h * scale), size)

    def part(self, origin=(0, 0, 0), colours=None):
        v = np.array(self.v)
        t = np.array(self.t)
        normal = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        normal /= np.linalg.norm(normal, axis=1)[:, None]
        day, night = (colours or shade)(v)
        return dff.Part(v - origin, t, self.mat, [dff.material(n) for n in self.names], self.uv, np.repeat(normal[::2], 4, 0), day, night)


def make(mesh, origin, solid=True):
    """A model of ours, with its own origin and, when solid, a collision from the same faces."""
    q = mesh.part(np.array(origin, float))
    c = col.Collision('new', 0)
    if solid:
        c.add_faces(q.v, q.t, 1 if isinstance(solid, bool) else solid)
    return p.make([q], origin, c)


# 6. The new walls: lobby, booking room, and the inside of the four openings.
walls = Mesh()


def floor_and_ceiling(x0, x1, y0, y1):
    tiled = lambda x, y: (x / TILE, y / TILE)
    walls.rect(2, FLOOR, 1, (x0, y0), (x1, y1), TILES, tiled)
    walls.rect(2, TOP, -1, (x0, y0), (x1, y1), CEILING, tiled)


def front_wall(x0, x1, y, hole):
    """A wall across x with a door hole, seen from the inside (towards -y)."""
    for a, b, low in ((x0, hole[0], FLOOR), (hole[1], x1, FLOOR), (hole[0], hole[1], HEAD)):
        walls.rect(1, y, -1, (a, low), (b, TOP), WALL)


x0, x1, y0, y1 = LOBBY
floor_and_ceiling(x0, x1, y0, y1)
# The end walls go on to the wall of the office, so that there is no way into the space between the two walls.
front_wall(-6.76, x1, y1, A_HOLE)
walls.rect(1, y0, 1, (-6.76, FLOOR), (x1, TOP), WALL)
walls.rect(0, x1, -1, (y0, FLOOR), (y1, TOP), WALL)
for a, b, low in ((y0, I_Y[0], FLOOR), (I_Y[1], y1, FLOOR), (I_Y[0], I_Y[1], I_HEAD)):
    walls.rect(0, x0, 1, (a, low), (b, TOP), WALL)
x0, x1, y0, y1 = BOOKING
floor_and_ceiling(x0, x1, y0, y1)
front_wall(x0, x1, y1, B_HOLE)
walls.rect(0, x0, 1, (20.04, FLOOR), (y1, TOP), WALL)
walls.rect(0, x1, -1, (20.04, FLOOR), (y1, TOP), WALL)
for a, b, low in ((x0, B_HOLE[0], FLOOR), (B_HOLE[1], x1, FLOOR), (B_HOLE[0], B_HOLE[1], HEAD)):
    walls.rect(1, y0, 1, (a, low), (b, TOP), WALL)


def passage(axis, start, end, low, high, floor=FLOOR, head=HEAD):
    """The four inner faces of an opening that goes along `axis` from start to end. low and high: across the opening."""
    side = 1 - axis
    across = (lambda a, h: (a / 4, (TOP - h) / 4))
    walls.rect(side, low, 1, (start, floor), (end, head), WALL, across)
    walls.rect(side, high, -1, (start, floor), (end, head), WALL, across)
    for h, facing, texture in ((head, -1, WALL), (floor, 1, TILES)):
        a, b = [0, 0], [0, 0]
        a[side], a[axis], b[side], b[axis] = low, start, high, end
        walls.rect(2, h, facing, a, b, texture)


passage(1, A_WALL, A_PLANE, *A_HOLE)
passage(1, B_WALL, B_PLANE, *B_HOLE)
passage(0, -6.772, LOBBY[0], *I_Y, head=I_HEAD)
# The opening in the wall of the room is larger than our door: close it around the new opening, just in front of that wall.
for a, b, low in ((18.02, I_Y[0], FLOOR), (I_Y[1], 19.56, FLOOR), (I_Y[0], I_Y[1], I_HEAD)):
    walls.rect(0, -6.772, -1, (a, low), (b, FLOOR + 2.53), WALL)
passage(1, 20.04, BOOKING[2], *B_HOLE)
# What is left of the painted gates: the bars beside and above the real doors, and a sill in the recess.
for gate, hole, plane, bottom, mouth in ((A_GATE, A_HOLE, A_PLANE, -3.23, (-6.73, -3.34, 25.40, 25.46)), (B_GATE, B_HOLE, B_PLANE, -3.52, (-22.25, -20.27, 25.36, 25.36))):
    left, right, top = gate
    # The same part of the picture as before on each strip. The gate is seen from the street, so left and right of the picture swap.
    bars = lambda x, h, left=left, right=right, top=top, bottom=bottom: ((right - x) / (right - left), (top - h) / (top - bottom))
    for a, b, low in ((left - 0.02, hole[0], FLOOR), (hole[1], right + 0.02, FLOOR), (hole[0], hole[1], HEAD)):
        walls.rect(1, plane, 1, (a, low), (b, top), GATE, bars)
    # The sill of the recess is wider at the street than at the door.
    far_left, far_right, edge_left, edge_right = mouth
    walls.quad(((left, plane, FLOOR), (right, plane, FLOOR), (far_right, edge_right, FLOOR), (far_left, edge_left, FLOOR)), (0, 0, 1), SILL,
               ((0, 0), (1.6, 0), (1.6, 0.5), (0, 0.5)))
    walls.quad(((far_left, edge_left, -3.62), (far_right, edge_right, -3.62), (far_right, edge_right, FLOOR), (far_left, edge_left, FLOOR)), (0, 1, 0), SILL,
               ((0, 0.2), (1.6, 0.2), (1.6, 0), (0, 0)))
    walls.rect(2, top, -1, (left, plane), (right, plane + 0.02), WALL)
# The side walls of the middle recess end on the old ramp, above our level sill. Close the two wedges under them, just behind them.
for x, facing in ((A_GATE[0] - 0.02, 1), (A_GATE[1] + 0.03, -1)):
    walls.rect(0, x, facing, (A_PLANE, FLOOR - 0.01), (25.38, -3.18), SILL, lambda y, h: (y, -h))
    walls.rect(2, FLOOR, 1, (min(x, x + 0.05 * facing), A_PLANE), (max(x, x + 0.05 * facing), 25.38), SILL, lambda x, y: (x, y))
make(walls, (-10, 20, FLOOR))

# 7. The building: the painted gates and their ramps go, and the space of the rooms is taken out of the collision.
parts = []
for q in p.building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) != 'husdr'])
    # The concrete ramps of the recesses, with their lips at the street. Our level sills come in their place.
    ramps = [q.texture(i) == 'wall256hi' and any((q.v[f] > (left - 0.2, 24.0, -3.7)).all() and (q.v[f] < (right + 0.2, 25.55, -3.15)).all()
                                                for left, right, _ in (A_GATE, B_GATE)) for i, f in enumerate(q.t)]
    q = q.keep([i for i, ramp in enumerate(ramps) if not ramp])
    parts.append(q)
solid = p.building.collision
for low, high in (((-23.05, 13.15), (-14.80, 24.0)), ((-14.80, 13.15), (SOUTH + 0.05, 24.85)), ((SOUTH, 16.5), (-0.30, 24.20))):
    solid = cut.collision(solid, (*low, FLOOR + 0.005), (*high, TOP + 0.02))
for gate, plane in ((A_GATE, A_PLANE), (B_GATE, B_PLANE)):
    solid = cut.collision(solid, (gate[0] + 0.01, plane - 0.45, -3.60), (gate[1] - 0.01, 25.55, gate[2] - 0.01))
p.change_building(parts, solid)


# 8. Doors.
def thing(number, x, y, z=None, yaw=0, lift=0.0, centre=True):
    """A model of the game, turned by yaw in the frame of the building. x, y: the middle of the space that it takes, or the origin of
    the model without `centre`. Without z its lowest point stands on the floor."""
    name, archive = assets.models()[number][:2]
    t = scene.Thing(name, archive, (0, 0, 0), yawed(yaw) @ p.building.rows, number=number)
    v = np.vstack([q.v for q in t.parts]) @ yawed(yaw)
    if centre:
        x, y = np.array((x, y)) - (v.min(0) + v.max(0))[:2] / 2
    if z is None:
        z = FLOOR - v[:, 2].min() + lift
    t.position = p.world((x, y, z))[0]
    p.room.append(t)
    return t


def door(number, x, y, yaw=0):
    """A door starts at its hinge."""
    thing(number, x, y, FLOOR, yaw, centre=False)


door(1500, -6.51, A_PLANE + 0.02)
door(1500, -3.49, A_PLANE + 0.19, 180)
door(1500, -22.025, B_PLANE + 0.02)
p.door('office', (-6.69, I_Y[0] - 0.03, FLOOR), 90)

# 9. The front desk and the rest of the lobby. Game models: (number, x, y).
thing(2604, -2.45, 19.45)  # the desk, open towards the deputy
thing(2356, -3.3, 18.45, yaw=0)
thing(2356, -1.4, 18.35, yaw=-20)
thing(2197, -6.17, 17.16, yaw=180)  # filing cabinets in the corner behind the desk
thing(2197, -5.43, 17.16, yaw=180)
thing(2500, -5.43, 17.11, FLOOR + 1.70, 180)  # the coffee maker on top
thing(1808, -6.25, 20.3, yaw=90)
thing(1368, -0.85, 21.55, yaw=-90)  # waiting bench
thing(1209, -1.85, A_WALL - 0.36)  # Sprunk machines
thing(2613, -3.35, A_WALL - 0.22)
thing(2614, LOBBY[1] - 0.08, 17.85, FLOOR + 2.65, -90)
thing(1736, LOBBY[1] - 0.30, 19.9, FLOOR + 2.65, -90)  # the stag
thing(2611, -4.95, LOBBY[2] + 0.07, FLOOR + 1.95, 180)
for x, y in ((-3.4, 19.6), (-3.9, 22.6), (-21.4, 22.1)):
    thing(1893, x, y, TOP - 0.06)
thing(3785, BOOKING[1] - 0.12, 23.3, FLOOR + 2.9, 180)
# A toilet and a basin against the back wall of each cell, in the two corners beside the bed. The west cell has the steel
# toilet of the room of the game.
for left, right in ((-22.96, -18.96), (-18.84, -14.96)):
    thing(2523, right - 0.45, 13.77, yaw=180)
thing(2525, -18.84 + 0.45, 13.75, yaw=180)
# Booking: the cabinet for the property of the prisoners.
thing(2197, -22.34, 20.5, yaw=90)  # along the wall, so that the street door has room

# Own furniture: a locked cabinet with the long guns, behind the desk.
rack = Mesh()
RX, RY = -0.93, LOBBY[2]  # right end and back
rack.box((RX - 1.5, RY, FLOOR), (RX, RY + 0.40, FLOOR + 0.75), WOOD)  # cupboard for the shells
rack.box((RX - 1.5, RY, FLOOR + 0.75), (RX, RY + 0.04, FLOOR + 2.05), WOOD)
for a in (RX - 1.5, RX - 0.05):
    rack.box((a, RY + 0.04, FLOOR + 0.75), (a + 0.05, RY + 0.36, FLOOR + 2.05), WOOD)
rack.box((RX - 1.53, RY, FLOOR + 2.05), (RX + 0.03, RY + 0.43, FLOOR + 2.15), WOOD)
rack.box((RX - 1.45, RY + 0.04, FLOOR + 1.45), (RX - 0.05, RY + 0.12, FLOOR + 1.50), WOOD)  # rest for the barrels
rack.box((RX - 1.45, RY + 0.32, FLOOR + 1.20), (RX - 0.05, RY + 0.35, FLOOR + 1.23), IRON)  # the locking bar
rack.box((RX - 0.79, RY + 0.35, FLOOR + 1.17), (RX - 0.71, RY + 0.39, FLOOR + 1.27), IRON)  # padlock
for a in (RX - 1.0, RX - 0.5):
    rack.box((a - 0.012, RY + 0.40, FLOOR + 0.08), (a + 0.012, RY + 0.415, FLOOR + 0.68), IRON)
# The long guns of the game, standing in the cabinet with the barrel up.
gun_parts = {n: dff.read(assets.files().get(n + '.dff'))[-1] for n in ('chromegun', 'cuntgun')}
guns = []
for i, model in enumerate(('cuntgun', 'chromegun', 'cuntgun', 'chromegun', 'cuntgun')):
    q = gun_parts[model]
    # length x -> up, height z -> to the right, thickness stays
    v = np.stack([q.v[:, 2], q.v[:, 1], q.v[:, 0]], 1) + (RX - 1.33 + 0.27 * i, RY + 0.22, FLOOR + 0.79 - q.v[:, 0].min())
    day, night = shade(v)
    guns.append(dff.Part(v - (RX - 0.75, RY, FLOOR), q.t[:, ::-1], q.mat, [dff.material(m['texture']) for m in q.materials], q.uv, None, day, night))
solid_rack = col.Collision('new', 0)
body = rack.part((RX - 0.75, RY, FLOOR))
solid_rack.add_faces(body.v, body.t, 1)
p.make([body] + guns, (RX - 0.75, RY, FLOOR), solid_rack)

# Own furniture: the booking bench, a low table by the waiting bench, the counter bell and a nameplate.
bench = Mesh()
bx = BOOKING[1]
bench.box((bx - 0.46, 20.6, FLOOR + 0.42), (bx - 0.02, 22.6, FLOOR + 0.49), WOOD)
for y in (20.72, 21.56, 22.40):
    bench.box((bx - 0.40, y, FLOOR), (bx - 0.34, y + 0.08, FLOOR + 0.42), IRON)
    bench.box((bx - 0.10, y, FLOOR), (bx - 0.04, y + 0.08, FLOOR + 0.42), IRON)
bench.box((bx - 0.06, 21.0, FLOOR + 0.95), (bx - 0.02, 22.2, FLOOR + 1.00), IRON)  # rail for handcuffs
make(bench, (bx - 0.25, 21.6, FLOOR))


# 10. Signs and papers on the walls, 1.5 cm in front of them.
def sheet(mesh, axis, at, facing, centre, height, width, tall, texture, v=(0, 1)):
    """A flat paper on a wall. centre is along the wall, height above the floor. Reads the right way for someone in front of it."""
    # Someone who looks at the face has this direction on the right.
    right = -facing if axis == 1 else facing
    u = lambda s: 0.5 + right * (s - centre) / width
    low, high = FLOOR + height - tall / 2, FLOOR + height + tall / 2
    mesh.rect(axis, at + 0.015 * facing, facing, (centre - width / 2, low), (centre + width / 2, high), texture,
              lambda s, h: (u(s), v[0] + (v[1] - v[0]) * (high - h) / tall), 4.0)


signs = Mesh()
back, left, right = LOBBY[2], LOBBY[0], LOBBY[1]
sheet(signs, 1, back, 1, -2.1, 3.55, 3.2, 0.8, BADGE, (0, 0.5))  # SHERIFF, ANGEL PINE
sheet(signs, 1, back, 1, -3.9, 1.85, 1.6, 0.8, PAPER['county'])
sheet(signs, 0, left, 1, 21.1, 1.75, 0.68, 0.68, PAPER['wanted'])
sheet(signs, 0, left, 1, 22.35, 1.78, 0.62, 0.62, PAPER['missing'])
sheet(signs, 0, right, -1, 20.35, 1.75, 0.6, 0.6, PAPER['hours'])
sheet(signs, 0, right, -1, 21.5, 1.85, 0.75, 0.75, PAPER['dance'])
sheet(signs, 0, left, 1, 23.55, 1.80, 0.65, 0.65, PAPER['firearms'])
desk_sign = Mesh()
desk_front = 19.45 + 0.54
sheet(signs, 1, desk_front, 1, -3.3, 0.62, 1.2, 0.30, PAPER['desk'])
sheet(signs, 0, BOOKING[0], 1, 21.6, 1.60, 0.62, 1.20, PAPER['chart'])
sheet(signs, 0, BOOKING[0], 1, 21.6, 2.55, 1.4, 0.35, PAPER['booking'])
sheet(signs, 0, BOOKING[1], -1, 21.6, 1.95, 0.7, 0.7, PAPER['firearms'])
# The empty white board in the office.
board_x, board_y, _ = p.building.local(p.move_point((325.75, 302.135, 1000.4)))
sheet(signs, 0, board_x, -1, board_y, 2.25, 1.3, 0.95, PAPER['roster'])
make(signs, (-10, 20, FLOOR), False)

# The lamps of the game shine through walls and roofs, as they never had a roof above them outside. We use our own copy of the lamp
# that hides its glow behind walls, also for the two lamps of the room of the game.
hanging = [t for t in p.room if t.name == 'shoplight1']
lamp = hanging[0]
lamp.parts = dff.read(assets.files().get('shoplight1.dff'))
for q in lamp.parts:
    q.extension = dff.hide_glow_behind_walls(q)
p.model(lamp)
for t in hanging[1:]:
    t.parts = lamp.parts
    p.model(t)

# Bars, cell walls, the toilet and the Sprunk machines had no collision, or only for a part: people walked through them.
for t in [t for t in p.room if t.name in ('prison-gates', 'police_cell_toilet', 'vendmach') or t is shell]:
    old = t.collision
    t.collision = col.Collision(t.name, 0)
    if old is not None:
        t.collision.boxes, t.collision.spheres = list(old.boxes), list(old.spheres)
        t.collision.add(old.v, old.t, old.mat, old.light)
    for q in t.parts:
        t.collision.add_faces(q.v, q.t, 1)
    if t is shell:
        t.collision.name, t.collision.model = t.name, t.number
    else:
        bars = t.name == 'prison-gates'
        p.model(t)
        if bars:
            t.flags |= 0x200000  # drawn from both sides: people see the bars from in front and from behind

p.explain('prison-gates at [-2145', 'the bars of the cells are set into the walls, as in the room of the game')
p.explain('open near (-2148.', 'the door in the corner has a pane of wire glass, and people look through it into the booking room')

# 11. The teleport goes. No shop script runs here: only the room itself needs to be told to the game. The doors have see-through glass,
# so that the street keeps its own sky (Windows=1).
p.remove_door('E_GF5', -2161.581, -2385.251)
low, high = p.box()
p.ini = '''[Indoor.SheriffAngelPine]
Box=%.1f,%.1f,%.1f, %.1f,%.1f,%.1f
Name=E_GF5
Sky=4
Windows=1
''' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))

# The people of the sheriff's office. Busy Pedestrians puts them into the room of the game with its script
# "Interior Police.qa", which only runs inside interior 5. Open San Andreas puts them here instead: the same places in the
# room, headings and animations. Each row: model, ped type (6 cop, 4 civil), x, y in the room of the game, heading,
# animation of the mod. The script draws the man in the cell at random, a crowd needs one model.
OFFICERS = [(283, 6, 323.9973, 309.0836, 352.9268, 'liquor_ped1'),
            (283, 6, 326.6728, 303.6126, 270.4578, 'liquor_cas'),
            (283, 6, 321.6599, 311.3738, 96.3745, 'crime_c2'),
            (78, 4, 319.7694, 311.6374, 258.9961, 'Grf_idle')]
turned = float(p.zone_numbers.split('=')[1].split()[0])
people = ''
for n, (model, kind, x, y, heading, anim) in enumerate(OFFICERS, 1):
    spot = p.move_point((x, y, INTERIOR_FLOOR + 0.03))
    people += 'Ped%d=%d, %.3f,%.3f,%.3f, %.1f\nPed%dType=%d\nPed%dAnim=PedEventsMod, %s\n' % (
        n, model, *spot, (heading + turned) % 360, n, kind, n, anim)
# They are the ones of Busy Pedestrians, with everything that they do there. OFFICERS above only shows their places.
p.script('AR Sheriff', people_.police(p, [(p.world((x, 19.0, FLOOR + 1))[0], 5.6) for x in (-17.4, -13.0, -8.6, -6.0)], p.world((-11, 19, FLOOR + 1))[0]))


# Two more in the lobby, which the original room did not have: a deputy behind the front desk, and a man who has something to tell him.
def _lobby(n, model, kind, x, y, towards, anim):
    d = p.world((*towards, 0))[0] - p.world((x, y, 0))[0]
    heading = math.degrees(math.atan2(-d[0], d[1])) % 360
    return 'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dType=%d\nPed%dAnim=%s\n' % (n, model, *p.world((x, y, FLOOR + 0.03))[0], heading, n, kind, n, anim)


DESK, VISITOR = (-2.2, 18.2), (-4.4, 20.9)
p.ini += '\n[Crowd.SheriffAngelPineLobby]\nCenter=%.1f,%.1f,%.1f\n' % tuple(p.world((-4, 20, FLOOR + 1))[0]) + _lobby(
    1, 283, 6, *DESK, VISITOR, 'COP_AMBIENT, Coplook_loop') + _lobby(2, 161, 4, *VISITOR, DESK, 'ped, IDLE_chat')

# 12. What must work.
at = lambda x, y, z=FLOOR + 0.6: p.world((x, y, z))[0]
p.street = at(-5.0, 27.5, -3.0)
p.opening((A_HOLE[0], A_WALL, FLOOR), (A_HOLE[1], 25.40, HEAD))
p.opening((B_HOLE[0], B_WALL, FLOOR), (B_HOLE[1], 25.30, HEAD))
p.opening((-6.772, I_Y[0], FLOOR), (LOBBY[0], I_Y[1], I_HEAD), axis=0)
p.goals = {'lobby': at(-4.8, 22.5), 'behind the front desk': at(-2.2, 18.2), 'office': p.move_point((322.6, 304.5, 998.8)),
           'corridor of the cells': p.move_point((322.2, 312.5, 998.8)), 'in the first cell': p.move_point((319.5, 312.3, 998.8)),
           'in the second cell': p.move_point((319.5, 316.3, 998.8)), 'booking': at(-21.3, 22.0), 'before the corner gate': at(-21.3, 27.0, -3.0)}
EYES = [at(x, y, FLOOR + 1.7) for x, y in ((-5.0, 23.0), (-2.5, 21.0), (-5.6, 18.8), (-21.3, 22.9))]
EYES += [p.move_point(q) for q in ((322.6, 305, 999.9), (322.2, 303.0, 999.9), (322.2, 312.5, 999.9), (322.2, 316.5, 999.9))]
DOORS = ('gen_doorext05', 'ar_door_office')
# The police icon of the game at the middle gate, so that people find the office.
p.icon(30, p.world(((A_HOLE[0] + A_HOLE[1]) / 2, A_WALL, FLOOR + 1))[0])

if __name__ == '__main__':
    problems = p.check(EYES, DOORS)
    print('\n'.join(problems) or 'every check passed')
    folder = p.save()
    print(folder, 'models used', p.used)

    W = lambda x, y, h: at(x, y, FLOOR + h)
    M = p.move_point
    things, level = p.things(), p.building.position[2] + FLOOR
    above = (things, W(-11, 19.1, 30), W(-11, 19.2, 0), (800, 500), 58)
    views = [
        (things, W(-14, 46, 4.0), W(-10, 24, 2.0)), (things, W(-5, 29.5, 1.6), W(-5, 24, 1.4)),
        (things, W(-21.3, 29, 1.6), W(-21.3, 24, 1.3)), (things, W(-34, -2, 9), W(-12, 18, 1)),
        (things, W(-5.2, 23.6, 1.8), W(-2.2, 17, 1.3), (800, 500), 90), (things, W(-4.0, 17.0, 2.0), W(-0.6, 23.9, 1.0), (800, 500), 80),
        (things, W(-2.6, 23.0, 1.9), W(-6.4, 20.0, 0.9), (800, 500), 80), (things, M((321.5, 303, 1000)), M((327.5, 309, 999)), (800, 500), 95),
        (things, M((322.2, 309, 999.9)), M((322.2, 316, 999.2)), (800, 500), 80), (things, M((320.0, 310.7, 999.9)), M((317, 313.8, 998.6)), (800, 500), 95),
        (things, W(-20.6, 23.6, 1.8), W(-22.6, 20.5, 1.1), (800, 500), 90), (things, W(-21.5, 20.5, 1.8), W(-20.6, 24, 1.0), (800, 500), 90),
        above + (False, level + 3.0), above + (True, level + 1.3)]
    # Three processes, so that the whole run stays short.
    with ProcessPoolExecutor(3) as pool:
        defaults = (None, None, None, (800, 500), 75, False, None)  # the arguments of scene.picture
        pictures = list(pool.map(scene.picture, *zip(*[v + defaults[len(v):] for v in views])))
    sheet_ = Image.new('RGB', (1600, 500 * (len(views) // 2)))
    for i, picture in enumerate(pictures):
        sheet_.paste(picture, (800 * (i % 2), 500 * (i // 2)))
    sheet_.save(os.path.join(folder, 'views.png'))
