"""J & J's, the diner of Angel Pine, with the room DINER2 of the game. No shop script: a restaurant to walk into."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import music
import people as people_
import pictures
import scene
from place import Place, bend, lower_ceiling

p = Place('RestaurantAngelPine', 'cuntw_restrnt1', (-2101, -2338), 12160)

# 1. The room as it is in the game: interior 5, 19 x 8 m, floor at 998.55, windows and a door on its south side.
FLOOR = 998.55
ROOM = p.interior(459.35, -108, 999, 18, 5)

# 2. The south side of the room comes to the windows of the building (its west wall). The room is 19 m long and the building
#    13 m, so the far end of the room is left out. Everything below is in the frame of the building.
SOUTH, NORTH = -6.42, 6.45  # the end walls
SOUTH_WALL = -6.40  # the floor of the room ends here, 2 cm short of its own end wall
FRONT, BACK = -4.90, 3.10  # the window wall and the kitchen wall
Z = 0.08  # the floor
LEDGE = 2.38  # the canopy of the building starts at 2.41. Above it the walls are further in, like the upper floor outside.
moved = p.put(ROOM, -90, (461.0, -111.59, FLOOR), (FRONT, SOUTH, Z))


def room_point(q):
    """Building frame -> coordinates of the room of the game."""
    q = np.atleast_2d(q)
    return np.stack([461.0 - (q[:, 1] - SOUTH), -111.59 + (q[:, 0] - FRONT), q[:, 2] - Z + FLOOR], 1)


def local(*q):
    return p.world(q)[0]


# The corner of the building with the door is cut off at 45 degrees. A frame for that corner: along the wall, into the building, up.
R = np.array([[1, -1, 0], [1, 1, 0], [0, 0, np.sqrt(2)]]) / np.sqrt(2)
CORNER = np.array((-4.39844, -5.86719, 0.0))  # the middle of the corner wall outside
INNER = 0.28  # the inner face of the corner wall, behind the door
# Above the ledge the walls stay under the flat roof, inside the low wall around it.
UPPER_INNER = (-8.74 + 10.2656) / np.sqrt(2)  # the same for the corner of the upper floor
UP_FRONT, UP_SOUTH, UP_NORTH = -4.06, -5.57, 5.78


def corner_point(along, inward, z):
    return CORNER + np.array([along, inward, 0]) @ R + (0, 0, z)


# 3. The ceiling ridge is 4.2 m above the floor and the roof of the building 4.2 m above the ground: the top is squeezed a little.
lower = lower_ceiling(local(0, 0, Z)[2], 3.2, 4.25, 4.0)
ORIGINAL_OF = {id(m): o for o, m in zip(ROOM, moved)}


def take_out(thing):
    moved.remove(thing)
    p.room.remove(thing)


def named(name):
    return [t for t in moved if t.name == name]


# The beer taps of the room hang under the edge of the counter on the seller's side, where nobody can tell what they are.
for tap in named('cj_beer_taps_2'):
    take_out(tap)


def replace(old, new):
    ORIGINAL_OF[id(new)] = ORIGINAL_OF[id(old)]
    moved[moved.index(old)] = new
    p.room[p.room.index(old)] = new
    return new


def shift(thing, by):
    """Move a thing by a step in the frame of the building."""
    thing.position = thing.position + local(*by) - local(0, 0, 0)


# Blinds and their light beams would cover the real windows.
for thing in named('barber_blinds03') + named('light_shard_07'):
    take_out(thing)
# Things of the part of the room that is left out. Models that hold many things are cut further down.
LARGE = ('mp_dinersmall', 'big_seats', 'tables', 'condiments07', 'cj_rubbish01', 'b_lights', 'proc_rubbish_3')
for thing in list(moved):
    x = ORIGINAL_OF[id(thing)].position[0]
    if thing.name == 'cj_sex_tv':
        shift(thing, (0, -1.0, 0))
    elif thing.name not in LARGE and x < 448.3 or thing.name == 'proc_rubbish_3' and x < 447:
        take_out(thing)
for name in ('mp_dinersmall', 'big_seats', 'b_lights'):
    replace(named(name)[0], bend(named(name)[0], lower))
shell, = named('mp_dinersmall')
shell_original = ORIGINAL_OF[id(shell)]
fan, = named('fannyfan')
shift(fan, (0, 0, -0.45))
# The flat shadow of the blades under the fan would come down to knee height with it.
fan.parts = [q.keep([i for i in range(len(q.t)) if q.texture(i) != 'mp_diner_fan']) for q in fan.parts]
shift(named('frame_clip_3')[0], (1.9, 0, 0))  # it crossed the corner

# 4. Cut the room to the shape of the building.
COUNTER_GAP = ((-0.32, 5.35, 0.085), (0.82, 8.0, 1.3))  # the way behind the counter, at the north end
BOXES = [((-30, NORTH, -1), (30, 30, 9)), ((-30, -30, -1), (30, SOUTH, 9)), ((-30, -30, -1), (FRONT - 0.02, 30, 9)),
         ((-30, -30, LEDGE), (UP_FRONT, 30, 9)), ((-30, -30, LEDGE), (30, UP_SOUTH, 9)), ((-30, UP_NORTH, LEDGE), (30, 30, 9))]
# Boxes in the frame of the corner: everything outside the corner wall.
SLANTS = [((-30, -30, -1), (30, INNER - 0.02, 9)), ((-30, -30, LEDGE), (30, UPPER_INNER - 0.02, 9))]


def trim(thing, extra=()):
    corner = dict(rows=R @ p.building.rows @ thing.rows.T, origin=thing.local(local(*CORNER)))
    parts = thing.parts
    for frame, boxes in ((p.in_building(thing), BOXES + list(extra)), (corner, SLANTS)):
        for low, high in boxes:
            parts = [cut.part(q, low, high, **frame) if len(q.t) else q for q in parts]
            if thing.collision is not None:
                thing.collision = cut.collision(thing.collision, low, high, **frame)
    thing.parts = [q for q in parts if len(q.t)]


# The original walls of the front and of both ends go. They are built again below.
q = shell.parts[0]
o = shell_original.parts[0]
ov = shell_original.world(o.v)[o.t]
assert len(q.t) == len(o.t)
keep = ~((ov[:, :, 1].max(1) < -111.5) | (ov[:, :, 0].min(1) > 460.9) | (ov[:, :, 0].max(1) < 442.1))
shell.parts = [q.keep(np.flatnonzero(keep))]
for name in LARGE[:-1]:
    trim(named(name)[0], [COUNTER_GAP] if name == 'mp_dinersmall' else [])

# The ceiling profile across the room, from the model: height for each x.
q = shell.parts[0]
v = p.building.local(shell.world(q.v))
top = v[q.t][:, :, 2]
slope = q.t[(top.min(1) > 3.3) & (np.ptp(top, axis=1) > 0.01)]
pairs = sorted({(round(float(a[0]), 2), round(float(a[2]), 3)) for a in v[slope.ravel()]})
CEIL_X, CEIL_Z = np.array([a for a, _ in pairs]), np.array([b for _, b in pairs])
ceiling = lambda x: float(np.interp(x, CEIL_X, CEIL_Z))

# 5. New walls. Texture points and light come from the original walls.
original = shell_original.parts[0]
original_at = shell_original.world(original.v)


def mapping(texture, faces, axis):
    """u from the room coordinate `axis`, v from the height, as on the original wall."""
    m = next(i for i, mat in enumerate(original.materials) if mat['texture'] == texture)
    index = np.unique(original.t[(original.mat == m) & faces].ravel())
    a = original_at[index]
    u = np.linalg.lstsq(np.stack([a[:, axis], np.ones(len(a))], 1), original.uv[index, 0], rcond=None)[0]
    w = np.linalg.lstsq(np.stack([a[:, 2], np.ones(len(a))], 1), original.uv[index, 1], rcond=None)[0]
    return lambda pts: np.stack([room_point(pts)[:, axis] * u[0] + u[1], room_point(pts)[:, 2] * w[0] + w[1]], 1)


faces = original_at[original.t]
end_uv = mapping('mp_diner_woodwall', faces[:, :, 0].min(1) > 460.9, 1)
# The window wall gets the same planks as the end walls, at the same size.
front_uv = lambda pts: end_uv(np.stack([FRONT + (pts[:, 1] - SOUTH), pts[:, 0], pts[:, 2]], 1))
flat_uv = lambda pts: pts[:, :2] * 0.35
along_uv = lambda pts: np.stack([pts[:, 1] * 0.3, -pts[:, 2] * 0.3], 1)


class Walls:
    """Collects flat faces with their texture, and adds them to a placed thing."""

    def __init__(self, thing):
        self.thing, self.faces = thing, {}

    def face(self, points, facing, texture, uv):
        """A convex face from its corners in order, seen from the side that `facing` points to."""
        points = np.asarray(points, float)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if np.dot(n, facing) < 0:
            points = points[::-1]
        self.faces.setdefault(texture, []).append((points, np.asarray(facing, float) / np.linalg.norm(facing), uv))

    def rect(self, axis, at, low, high, facing, texture, uv):
        """An upright or flat rectangle at the coordinate `at` of `axis`."""
        a, b = [i for i in range(3) if i != axis]
        c = np.full((4, 3), at, float)
        c[:, a] = [low[0], high[0], high[0], low[0]]
        c[:, b] = [low[1], low[1], high[1], high[1]]
        f = np.zeros(3)
        f[axis] = facing
        self.face(c, f, texture, uv)

    def box(self, low, high, texture, uv):
        for axis in range(3):
            a, b = [i for i in range(3) if i != axis]
            for value, sign in ((low[axis], -1), (high[axis], 1)):
                self.rect(axis, value, (low[a], low[b]), (high[a], high[b]), sign, texture, uv)

    def done(self):
        for texture, group in self.faces.items():
            v, t, uvs, normals = [], [], [], []
            for points, facing, uv in group:
                base = len(v)
                v += list(points)
                uvs += list(uv(points))
                normals += [facing] * len(points)
                t += [(base, base + k, base + k + 1) for k in range(1, len(points) - 1)]
            v = np.array(v)
            m = next(i for i, mat in enumerate(original.materials) if mat['texture'] == texture)
            index = np.unique(original.t[original.mat == m].ravel())
            near = [index[np.argmin(np.linalg.norm(original_at[index] - a, axis=1))] for a in room_point(v)]
            points = self.thing.local(p.world(v))
            new = dff.Part(points, t, np.zeros(len(t), int), [original.materials[m]], uvs,
                           np.array(normals) @ p.building.rows @ self.thing.rows.T, original.day[near], original.night[near],
                           flags=original.flags)
            new.render = original.render
            self.thing.parts.append(new)
            self.thing.collision.add_faces(points, np.array(t), int(self.thing.collision.mat[0]))


walls = Walls(shell)
# The window wall. The holes are the windows of the building, inside their metal frames.
BUILDING_WINDOWS = ((-4.57812, -2.67969), (-2.46094, -0.5625), (1.14844, 3.05469), (3.23438, 5.13281))
HOLES = [(a + 0.07, b - 0.07) for a, b in BUILDING_WINDOWS]
SILL, HEAD = 0.93, 2.05
S0 = INNER * np.sqrt(2) - 10.2656 - FRONT  # where the corner wall meets the window wall
ys = [S0] + [y for hole in HOLES for y in hole] + [NORTH]
for i in range(len(ys) - 1):
    spans = ((Z, SILL), (HEAD, LEDGE)) if i % 2 else ((Z, LEDGE),)  # below and above a window
    for z0, z1 in spans:
        walls.rect(0, FRONT, (ys[i], z0), (ys[i + 1], z1), 1, 'mp_diner_woodwall', front_uv)
# The corner wall with the door.
DOOR = 0.72
SILL_DOOR = 0.06  # 2 cm under the floor of the room, or the two would flicker
DOOR_TOP = 2.36  # 2 cm under the ledge, so that the doorway and the ledge are not in one plane
walls.face([corner_point(-DOOR, INNER, DOOR_TOP), corner_point(DOOR, INNER, DOOR_TOP), corner_point(DOOR, INNER, LEDGE), corner_point(-DOOR, INNER, LEDGE)],
           R[1], 'mp_diner_woodwall', lambda c: front_uv(np.stack([c[:, 0], c[:, 0] - c[:, 1], c[:, 2]], 1)))
WEST = (np.array([FRONT, S0, 0]) - corner_point(0, INNER, 0)) @ R[0]
C0 = INNER * np.sqrt(2) - 10.2656 - SOUTH_WALL  # where the corner wall meets the south wall
EAST = (np.array([C0, SOUTH_WALL, 0]) - corner_point(0, INNER, 0)) @ R[0]
for a0, a1 in ((WEST, -DOOR), (DOOR, EAST)):
    walls.face([corner_point(a0, INNER, Z), corner_point(a1, INNER, Z), corner_point(a1, INNER, LEDGE), corner_point(a0, INNER, LEDGE)],
               R[1], 'mp_diner_woodwall', lambda c: front_uv(np.stack([c[:, 0], c[:, 0] - c[:, 1], c[:, 2]], 1)))

# The end walls, below and above the ledge.
for y, facing, west in ((SOUTH_WALL, 1, C0), (NORTH, -1, FRONT)):
    walls.rect(1, y, (west, Z), (BACK, LEDGE), facing, 'mp_diner_woodwall', end_uv)
UX = UPPER_INNER * np.sqrt(2) - 10.2656  # x + y on the upper corner wall
upper = [(UP_FRONT, UX - UP_FRONT), (UX - UP_SOUTH, UP_SOUTH), (BACK, UP_SOUTH), (BACK, UP_NORTH), (UP_FRONT, UP_NORTH)]
for y, facing, west in ((UP_SOUTH, 1, upper[1][0]), (UP_NORTH, -1, UP_FRONT)):
    xs = [west] + [x for x in CEIL_X if west < x < BACK] + [BACK]
    walls.face([(west, y, LEDGE), (BACK, y, LEDGE)] + [(x, y, ceiling(x)) for x in xs[::-1]], (0, facing, 0), 'mp_diner_woodwall', end_uv)
walls.rect(0, UP_FRONT, (upper[0][1], LEDGE), (UP_NORTH, ceiling(UP_FRONT)), 1, 'mp_diner_woodwall', along_uv)
a, b = upper[0], upper[1]
walls.face([(*a, LEDGE), (*b, LEDGE), (*b, ceiling(b[0])), (*a, ceiling(a[0]))], R[1], 'mp_diner_woodwall', along_uv)
# The ledge between the walls below and above.
lower_line = [(FRONT, S0), (C0, SOUTH_WALL), (BACK, SOUTH_WALL), (BACK, NORTH), (FRONT, NORTH)]
for i in (0, 1, 3, 4):
    j = (i + 1) % 5
    walls.face([(*lower_line[i], LEDGE), (*lower_line[j], LEDGE), (*upper[j], LEDGE), (*upper[i], LEDGE)], (0, 0, -1), 'mp_diner_woodwall', flat_uv)
# Wooden boards around each window, and a window sill.
wood = lambda pts: np.stack([pts[:, 1] * 0.5 + pts[:, 0], pts[:, 2] * 0.5 + pts[:, 0]], 1)
for y0, y1 in HOLES:
    walls.box((FRONT, y0 - 0.08, HEAD), (FRONT + 0.035, y1 + 0.08, HEAD + 0.08), 'mp_diner_table', wood)
    walls.box((FRONT, y0 - 0.1, SILL - 0.05), (FRONT + 0.11, y1 + 0.1, SILL), 'mp_diner_table', wood)
    for a0, a1 in ((y0 - 0.08, y0), (y1, y1 + 0.08)):
        walls.box((FRONT, a0, SILL), (FRONT + 0.03, a1, HEAD), 'mp_diner_table', wood)
# The inner sides of the window openings, in the same wood as the boards. They start at the painted frames.
PANE = -5.03906
for y0, y1 in HOLES:
    for y, facing in ((y0, 1), (y1, -1)):
        walls.rect(1, y, (PANE, SILL), (FRONT, HEAD), facing, 'mp_diner_table', wood)
    for z, facing in ((SILL, 1), (HEAD, -1)):
        walls.rect(2, z, (PANE, y0), (FRONT, y1), facing, 'mp_diner_table', wood)
# The floor of the room has a hole under the counter, which shows in the gap.
walls.rect(2, Z, (COUNTER_GAP[0][0] - 0.05, COUNTER_GAP[0][1] - 0.05), (COUNTER_GAP[1][0] + 0.05, NORTH), 1, 'mp_diner_floordirt', flat_uv)
# Under the footrest the counter is open, and people would look into it.
walls.rect(0, 0.13, (SOUTH_WALL, Z), (COUNTER_GAP[0][1], 0.27), -1, 'mp_diner_count', lambda c: np.stack([c[:, 1] * 1.2, -c[:, 2] * 1.2], 1))
# The end of the counter at the gap: its body and, above it, the wider top. Both have all their sides.
counter_uv = lambda c: np.stack([c[:, 0] * 1.2 + c[:, 1], -c[:, 2] * 1.2], 1)
END = COUNTER_GAP[0][1]
walls.box((0.13, END - 0.04, Z), (0.78, END, 1.05), 'mp_diner_count', counter_uv)
walls.box((-0.28, END - 0.04, Z), (0.13, END, 0.27), 'mp_diner_table', counter_uv)  # the end of the footrest
walls.box((0.03, END - 0.04, 1.05), (0.78, END, 1.14), 'mp_diner_count', counter_uv)
walls.done()

# 6. The building: openings for the four windows and the door.
building = p.building
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) != 'shopdoor02_law'])
    # The wall and the painted pane go inside each window. The metal frame of the window stays where it is, in front of the wall.
    for y0, y1 in HOLES:
        q = cut.part(q, (-5.2, y0, SILL), (-4.8, y1, HEAD))
    q = cut.part(q, (-DOOR + 0.002, -0.15, SILL_DOOR), (DOOR - 0.002, 0.45, DOOR_TOP - 0.002), R @ np.eye(3), CORNER)
    parts.append(q)
# The sides of the doorway, made in the frame of the corner and then turned into the building.
doorway = cut.frame((-DOOR, 0.0, SILL_DOOR), (DOOR, INNER, DOOR_TOP), 1, 'compcouwall1', uv=0.3)
doorway.v = doorway.v @ R + CORNER
doorway.normal = doorway.normal @ R
parts.append(doorway)

# The collision of the building: the inside of the room and the doorway are free. The windows stay solid.
solid = building.collision
solid = cut.collision(solid, (FRONT, -5.0, 0.04), (BACK, NORTH, 4.1))
solid = cut.collision(solid, (-3.5, SOUTH, 0.04), (BACK, -4.99, 4.1))
solid = cut.collision(solid, (-DOOR - 0.05, -0.15, 0.04), (DOOR + 0.05, 1.2, LEDGE + 0.05), R @ np.eye(3), CORNER)
side = cut.frame((-DOOR - 0.11, 0.0, 0.075), (DOOR + 0.11, INNER, LEDGE + 0.08), 1, 'compcouwall1')
solid.add_faces(side.v @ R + CORNER, side.t, int(solid.mat[0]) if len(solid.mat) else 0)
# The wall stays up to the ground in front of the door, where there is nothing under the floor.
step = [corner_point(a, 0.02, z) for a, z in ((-DOOR, -0.5), (DOOR, -0.5), (DOOR, SILL_DOOR), (-DOOR, SILL_DOOR))]
parts_step = dff.Part(np.array(step), [(0, 1, 2), (0, 2, 3)], [0, 0], [dff.material('compcouwall1')], [(0, 0.45), (0.45, 0.45), (0.45, 0.27), (0, 0.27)],
                      np.tile(-R[1], (4, 1)), np.tile((150, 150, 150, 255), (4, 1)).astype(np.uint8), np.tile((75, 75, 75, 255), (4, 1)).astype(np.uint8))
parts.append(parts_step)
for y0, y1 in HOLES:
    c = np.array([(-4.98, y0, SILL), (-4.98, y1, SILL), (-4.98, y1, HEAD), (-4.98, y0, HEAD)])
    solid.add_faces(c, np.array([(0, 2, 1), (0, 3, 2)]), int(solid.mat[0]) if len(solid.mat) else 0)
p.change_building(parts, solid)

# 7. Our own models and textures: the glass of the windows, and the things on the walls.
DAY, NIGHT = (170, 170, 170, 255), (128, 113, 102, 255)


def part(quads, texture, day=DAY, night=NIGHT):
    """quads: lists of (corner, (u, v)) pairs, counter-clockwise as seen from the front."""
    v = np.array([c for quad in quads for c, _ in quad], float)
    uv = [t for quad in quads for _, t in quad]
    t = [f for k in range(len(quads)) for f in ((4 * k, 4 * k + 1, 4 * k + 2), (4 * k, 4 * k + 2, 4 * k + 3))]
    normal = np.cross(v[1::4] - v[0::4], v[2::4] - v[0::4])
    normal = np.repeat(normal / np.linalg.norm(normal, axis=1)[:, None], 4, 0)
    return dff.Part(v, t, np.zeros(len(t), int), [dff.material(texture)], uv, normal,
                    np.tile(day, (len(v), 1)).astype(np.uint8), np.tile(night, (len(v), 1)).astype(np.uint8))


def glass_picture():
    """Clean window glass: nearly clear, with one soft band of reflected sky."""
    y, x = np.mgrid[0:64, 0:64] / 63.0
    band = np.exp(-((x + y - 0.8) / 0.22) ** 2)
    a = np.zeros((64, 64, 4))
    a[..., :3] = (170, 196, 208)
    a[..., 3] = 34 + 17 * band
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


p.texture('dn_glass', glass_picture())
panes = [[((-4.98, y1, SILL), (0, 1)), ((-4.98, y0, SILL), (1, 1)), ((-4.98, y0, HEAD), (1, 0)), ((-4.98, y1, HEAD), (0, 0))] for y0, y1 in HOLES]
glass = p.make([part(panes, 'dn_glass', (200, 200, 200, 255), (110, 105, 100, 255))], (0, 0, 0), name='ar_dinerglass')
glass.flags = 0x200004  # seen from both sides, and drawn last


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(picture, seed):
    """Grain and stains, like the textures of the game."""
    rng = np.random.default_rng(seed)
    a = np.asarray(picture.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (9, 9), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a * (0.86 + 0.14 * stains[..., None] / 255) + rng.normal(0, 6, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def lines(draw, width, y, text, size, colour, face='arialbd'):
    f = font(size, face)
    draw.text(((width - draw.textlength(text, font=f)) / 2, y), text, font=f, fill=colour)
    return y + size + 5


def menu_picture():
    im = Image.new('RGB', (512, 256), (28, 44, 36))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, 507, 251), outline=(120, 82, 44), width=9)
    lines(d, 512, 16, "J & J's  -  TODAY", 34, (240, 226, 160), 'georgiab')
    items = (("Lumberjack Breakfast", "3.95"), ("Meatloaf & Mash", "4.50"), ("Chili (no roadkill)", "2.75"), ("Cherry Pie, slice", "1.25"),
             ("Coffee, bottomless", ".60"), ("Ice Cold Sprunk", ".75"))
    f = font(23, 'comicbd')
    for i, (what, price) in enumerate(items):
        y = 62 + 29 * i
        d.text((34, y), what, font=f, fill=(232, 236, 226))
        d.text((478 - d.textlength(price, font=f), y), price, font=f, fill=(232, 236, 226))
    return worn(im, 1)


def photo(name, *args, **kw):
    """pictures.photo, kept in a file: a wide view takes many seconds to draw."""
    path = os.path.join(os.path.dirname(__file__), '..', 'out', p.name, 'photo_%s.png' % name)
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pictures.photo(*args, **kw).save(path)
    return Image.open(path).convert('RGB')


def photo_picture():
    """A framed photograph of the diner in earlier days, taken in the game."""
    im = Image.new('RGB', (640, 520), (86, 56, 32))
    d = ImageDraw.Draw(im)
    d.rectangle((22, 22, 617, 497), fill=(226, 214, 186))
    im.paste(photo('diner', (-2122, -2352, 33), (-2098, -2338, 32), (544, 368), radius=70, old=True), (48, 46))
    lines(d, 640, 430, "J & J's  -  June 1967", 38, (56, 40, 28), 'georgiab')
    return worn(im, 2).resize((512, 512), Image.LANCZOS)


def rules_picture():
    im = Image.new('RGB', (256, 256), (222, 210, 172))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 249, 249), outline=(130, 30, 24), width=6)
    y = lines(d, 256, 26, "NOTICE", 40, (130, 30, 24))
    for text, size in (("NO SHIRT", 28), ("NO SHOES", 28), ("NO SERVICE", 28), ("and NO gang colors,", 19), ("that means you, city boy", 17)):
        y = lines(d, 256, y + 3, text, size, (44, 34, 26))
    return worn(im, 3)


def calendar_picture():
    im = Image.new('RGB', (256, 256), (228, 224, 208))
    d = ImageDraw.Draw(im)
    im.paste(photo('chiliad', (-2040, -2250, 60), (-2300, -1650, 330), (256, 93), radius=900, fov=62, lod=True), (0, 0))
    lines(d, 256, 2, "MOUNT CHILIAD", 24, (250, 244, 220), 'georgiab')
    lines(d, 256, 98, "MAY 1992", 30, (150, 28, 24))
    f = font(17)
    for i in range(31):
        x, y = 16 + 33 * ((i + 5) % 7), 136 + 19 * ((i + 5) // 7)
        d.text((x, y), str(i + 1), font=f, fill=(40, 36, 32))
    d.ellipse((12 + 33 * 3, 172, 40 + 33 * 3, 194), outline=(170, 30, 24), width=2)
    return worn(im, 4)


# Where each thing hangs: the texture, the wall (axis and coordinate), the way it faces, the middle along the wall and up, the size
# and how thick it is.
HANGING = [('dn_menu', menu_picture, 0, BACK, -1, 1.0, 2.2, 2.0, 1.0, 0.04),
           ('dn_calendar', calendar_picture, 0, BACK, -1, 3.45, 1.75, 0.45, 0.55, 0.01),
           ('dn_photo', photo_picture, 1, NORTH, -1, -3.1, 1.75, 0.8, 0.65, 0.04),
           ('dn_notice', rules_picture, 1, SOUTH, 1, 0.9, 1.7, 0.6, 0.6, 0.01)]
p.texture('dn_wood', like=(shell_original.archive, 'mp_diner_table'))
parts, edges = [], []
for name, draw, axis, wall, facing, along, height, width, tall, deep in HANGING:
    p.texture(name, draw())
    other = 1 - axis
    # Seen from the front, "right" is along this direction of the other axis.
    right = facing if axis == 0 else -facing

    def at(u, w, d):
        q = np.zeros(3)
        q[axis], q[other], q[2] = wall + facing * d, along + right * u, height + w
        return q

    x, y = width / 2, tall / 2
    front = [(at(-x, -y, deep), (0, 1)), (at(x, -y, deep), (1, 1)), (at(x, y, deep), (1, 0)), (at(-x, y, deep), (0, 0))]
    parts.append(part([front], name))
    for a, b in (((-x, -y), (x, -y)), ((x, -y), (x, y)), ((x, y), (-x, y)), ((-x, y), (-x, -y))):
        edges.append([(at(*a, 0), (0, 0)), (at(*b, 0), (0.3, 0)), (at(*b, deep), (0.3, 0.05)), (at(*a, deep), (0, 0.05))])
parts.append(part(edges, 'dn_wood'))
p.make(parts, (0, 0, 0), name='ar_dinerwalls')

# 8. The door, and the things that make it a diner.
# 1.50 m wide in a hole of 1.44 m: a see-through shop door, like the windows. The hinge is at the left seen from outside.
door = p.door('shop', corner_point(-0.75, 0.21, 0.06), -45)


def stand(number, centre, bottom, turn=0):
    """A model of the game, turned counter-clockwise, with its middle over `centre` (x, y) and its lowest point at `bottom`."""
    thing = p.add(number, (0, 0, 0))
    thing.rows = scene.move([thing], turn, thing.position, thing.position)[0].rows
    v = p.building.local(np.vstack([thing.world(q.v) for q in thing.parts]))
    move = np.array([centre[0], centre[1], bottom]) - ((v.min(0) + v.max(0)) / 2 * (1, 1, 0) + (0, 0, v[:, 2].min()))
    thing.position = local(*(p.building.local(thing.position) + move))
    return thing


COUNTER, TABLE, WORKTOP = 1.14, 0.86, 1.25
for y in (-3.6, -2.75, -1.95, -0.75, 0.05, 0.9, 2.6, 3.5, 4.4):  # wider at -1.35, where guests pay
    stand(2350, (-0.45, y), Z)  # stools at the counter
stand(2369, (0.38, -1.7), COUNTER, -90)  # the till, where the mod of the old room puts one; the keys face the waitress
stand(2342, (0.38, -4.3), COUNTER, 90)  # donuts under a lid, near the door
stand(2500, (2.75, 0.1), WORKTOP, -90)  # coffee machines on the kitchen side
stand(2500, (2.75, -0.45), WORKTOP, -90)
stand(1732, (-1.55, NORTH - 0.3), Z)  # the jukebox
music.add(p, 'jukebox', (-1.55, NORTH - 0.58, Z + 1.0), 'Master Sounds 98.3', hours=(9, 23), volume=0.5, reach=13)
stand(1736, (-1.55, UP_NORTH - 0.34), 2.45)  # a stag's head over it, above the ledge
stand(2690, (FRONT + 0.14, -4.76), 0.95, 90)  # a fire extinguisher by the door
for x, y in ((-3.85, -1.45), (-3.95, 1.65)):
    stand(2829, (x, y), TABLE)  # plates that nobody has cleared yet
# A pay phone by the jukebox: one of the four phones of the kiosk of the game, without its post, on the wall.
phone = p.add(1363, (0, 0, 0))
for low, high in (((-9, -0.195, -9), (9, 9, 9)), ((-9, -9, -9), (-0.22, 9, 9)), ((0.22, -9, -9), (9, 9, 9)), ((-9, -9, -9), (9, 9, 0.02))):
    phone.parts = [cut.part(q, low, high) if len(q.t) else q for q in phone.parts]
    phone.collision = cut.collision(phone.collision, low, high)
phone.parts = [q for q in phone.parts if len(q.t)]
p.model(phone)
phone.flags |= 0x200000  # a thin hood: its sides are seen from inside as well
v = p.building.local(np.vstack([phone.world(q.v) for q in phone.parts]))
phone.position = local(*(p.building.local(phone.position) + (-0.5 - (v[:, 0].min() + v[:, 0].max()) / 2, NORTH - v[:, 1].max(), 1.05 - v[:, 2].min())))
second = scene.Thing(fan.name, fan.archive, fan.position, fan.rows, fan.parts, fan.collision, fan.number)
shift(second, (0, 5.6, 0))
p.room.append(second)
sign, = named('cj_open_sign_2')  # it now hangs in a window, and reads from the street
sv = p.building.local(np.vstack([sign.world(q.v) for q in sign.parts]))
shift(sign, np.array((-4.97, -1.51, 1.55)) - (sv.min(0) + sv.max(0)) / 2)

# People walked through the tables: they have no collision of their own.
tables, = named('tables')
tables.collision = col.Collision(tables.name, tables.number)
for q in tables.parts:
    tables.collision.add_faces(q.v, q.t, int(solid.mat[0]) if len(solid.mat) else 0)
p.model(fan)
p.model(second)  # a copy of the model: kit/audit.py cannot read two placements of one new model

# The changed models of the room get their own numbers.
for name in LARGE[:-1]:
    p.model(named(name)[0])

# Large things that the game shows only from close by would appear late behind the windows. A number of our own gives them 100 m.
for thing in named('cj_kitch1_sink') + named('cj_kitch1_l') + named('proc_rubbish_3'):
    trim(thing)  # litter and units must not reach past the walls
    p.model(thing)

# 9. The teleport goes. No script of the game runs a shop here: [Indoor] switches the rain off and has the sound of a diner.
p.remove_door('DINER2', -2103.958, -2342.111)
p.date_door('DINER2')
low, high = p.box()
centre = local(-0.9, 0.03, 0)
half = np.array(((BACK - FRONT) / 2 + 0.1, (NORTH - SOUTH) / 2 + 0.05))
box = '%.2f,%.2f,%.1f, %.2f,%.2f,%.1f' % (*(centre[:2] - half), low[2] - 0.5, *(centre[:2] + half), high[2] + 0.5)
angle = np.degrees(np.arctan2(p.building.rows[0, 1], p.building.rows[0, 0]))
p.ini = '''[Indoor.RestaurantAngelPine]
Box=%s
Rotation=%.1f
Name=DINER2
Sky=4
Windows=1
''' % (box, angle)

# The people. In the old room the mod Busy Pedestrians has a waitress behind the counter and guests on the benches. Its script only
# runs inside that interior, so OSA puts them here: [Crowd] without a script holds the same people at the same places with the same
# animations of the mod, and [Shop] without a clerk sends in guests from the street.
def ped(x, y, z=None):
    """A point for OSA: the pavement or the floor, or the given height."""
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, 0.0)[:2].tolist() + [GROUND + 1.0 if z is None else z])


def heading(dx, dy):
    """The way a person looks in the game, for a direction in the building."""
    x, y = local(dx, dy, 0)[:2] - local(0, 0, 0)[:2]
    return round(float(np.degrees(np.arctan2(-x, y)))) % 360


def seat(model, x, y, old_heading, animation):
    """A person of the old room: a point and a heading of its script, moved like the room."""
    at = local(FRONT + (y + 111.59), SOUTH + (461.0 - x), Z)
    turn = np.radians(old_heading - 90)
    return (model, at, heading(-np.sin(turn), np.cos(turn)), animation)


GROUND = 29.63  # the pavement around the building
PEOPLE = [seat(93, 455.5807, -105.5627, 180, 'liquor_cas'),  # the waitress
          seat(161, 448.6017, -109.7617, 260, 'restql_seat'),  # the script takes any pedestrians for the guests
          seat(157, 451.9683, -111.0385, 260, 'restql_seat'),
          seat(159, 454.9194, -109.3795, 260, 'restql_seat'),
          seat(131, 450.6718, -109.6265, 90, 'restql_seat')]
# The people of Busy Pedestrians, by day and by night, and the snack at the counter. Three of its seats are in the part of the room that we
# cut off, so those guests take free seats here. PEOPLE above only shows the places of the day.
p.script('AR Restaurant', people_.diner(p, local(0, 0, Z + 1), {
    (447.5, -109.7): (451.9683, -111.0385, 260), (454.9, -109.4): (454.9194, -109.3795, 260), (450.7, -109.6): (454.9194, -109.3795, 260),
    (442.6, -110.7): (450.6718, -109.6265, 90), (444.5, -111.1): (450.6718, -109.6265, 90)}, (449.6, -107.8091, 260)))
NODES = [tuple(corner_point(a, b, 0)[:2]) for a, b in ((0, -1.3), (0, 1.0))] + [
    (-1.5, -3.6), (-1.5, -1.35), (-1.5, 0.3), (-1.5, 1.7), (-1.5, 3.5), (-1.5, 5.3), (-1.0, -1.35)]
LINKS = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (4, 9)]
SPOTS = [(6, (-1, 0)), (3, (1, 0)), (5, (1, 0)), (7, (1, 0)), (8, (0, 1))]  # a free booth, the counter, the jukebox
EXITS = [(-6.2, 13.2), tuple(corner_point(5.0, -2.5, 0)[:2])]  # nobody in the restaurant sees these points
p.ini += '''
[Shop.RestaurantAngelPine]
Center=%s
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
''' % (ped(-0.9, 0.0), ped(*EXITS[0]), ped(*EXITS[1]), '\n'.join('Node%d=%s' % (i + 1, ped(*n)) for i, n in enumerate(NODES)),
       ','.join('%d-%d' % l for l in LINKS), '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)),
       heading(1, 0))

# 10. What must work.
p.explain('slit: the wall is open near (-2103.21, -2342.54', 'the painted door stood 3 cm in front of the wall, so seen along the wall it '
          'reached past the corner of the building. Those lines of sight pass the corner in open air, there is no gap in the wall')
p.explain('des_metalwinwee is still painted glass', 'only the 7 cm metal frame of each window is left of it, the pane is cut out and is real glass')
p.street = local(*corner_point(0, -1.6, 0.6))
p.opening((-DOOR, 0.0, SILL_DOOR), (DOOR, INNER, DOOR_TOP))
p.openings[-1].update(rows=R @ p.building.rows, origin=local(*CORNER))
for y0, y1 in HOLES:
    p.opening((-5.0, y0, SILL), (FRONT, y1, HEAD), axis=0)
p.goals = {'inside the door': local(*corner_point(0, 1.0, 0.6)), 'middle of the aisle': local(-1.6, 0, 0.6), 'by the jukebox': local(-1.4, 5.3, 0.6),
           'behind the counter': local(1.6, -1.0, 0.6), 'far end behind the counter': local(1.6, -5.0, 0.6), 'beside the first booth': local(-2.0, -1.5, 0.6)}
EYES = [local(-1.6, -4.0, 1.75), local(-1.6, 1.0, 1.75), local(-1.6, 5.0, 1.75), local(1.6, 0.0, 1.75), local(*corner_point(0.3, 1.2, 1.75)),
        local(-3.7, -3.6, 1.6), local(-3.7, -1.5, 1.6), local(-3.7, 2.1, 1.6), local(-3.7, 4.2, 1.6)]
DOORS = (door.name,)


def look(eye, target, size=(800, 500), fov=75, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def progress():
    path = os.path.join(p.save(), 'progress.png')
    look((-13.5, -9.0, 2.4), (-4.0, -1.8, 1.6), (1600, 900), 60).save(path + '.new.png')
    os.replace(path + '.new.png', path)


if __name__ == '__main__':
    print(p.save(), 'zone box:', box)
    # The checks and the sheet of views take more than a minute together: `python restaurant_angel_pine.py views` draws the sheet.
    if 'views' not in sys.argv:
        progress()
        problems = p.check(EYES, DOORS)
        print('\n'.join(problems) or 'every check passed')
        sys.exit()
    views = [
        look((-19, -13, 3.0), (-3, -1, 2.0)), look((-9, -9.5, 1.8), (-4, -4.5, 1.3), fov=65),
        look((-2.3, -5.4, 2.1), (-2.0, 4.0, 1.0), fov=90), look((-1.3, 5.3, 2.1), (-2.6, -4.0, 1.0), fov=90),
        look((1.5, 1.0, 1.9), (-5.0, -1.0, 1.1), fov=95), look((-3.6, 0.0, 2.0), (3.0, 0.5, 1.3), fov=95),
        look((2.0, 4.0, 2.2), (-3.5, -5.5, 1.0), fov=90), look((-1.0, -3.0, 1.9), (-1.6, 6.4, 1.5)),
        look((-7.5, -1.5, 1.7), (-4.0, -1.5, 1.3)), look((0, -0.1, 24), (0, 0, 0), fov=45, cut=p.building.position[2] + 2.3),
        look((0, -0.1, 24), (0, 0, 0), fov=45, cut=p.building.position[2] + 1.3, collision=True), look((-9, -14, 14), (0, 0, 2.0), fov=60),
        look((16, 16, 5), (0, 0, 2.0), fov=60), look((-4.0, 3.0, 2.2), (1.0, -5.0, 2.9), fov=100)]
    sheet = Image.new('RGB', (1600, 500 * ((len(views) + 1) // 2)))
    for i, view in enumerate(views):
        sheet.paste(view, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(p.save(), 'views.png'))
