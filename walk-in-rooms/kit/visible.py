"""When each thing of a room is drawn. The game cannot know that a wall hides a room, so we tell it, with two means:

- The draw distance in the map files, for our own models (ide_distance).
- The add-on (room-addon), which hides things while the camera cannot look into the room. It needs the openings of the room, and for each
  thing one of the groups below.

What closes a hole in the building, like glass, frames and doors, is never hidden while someone can see it."""
import enum
import glob
import math

import numpy as np

import assets

# The game multiplies the distances of map files by the draw distance setting (1.8 is its largest value) and Project2DFX by 3 (SALodLights.ini).
IDE_FACTOR = 5.4
WITH_FAR_PANE = 120  # metres, for the glass and the room of a place that has a dark pane for farther away
FAR = 100  # the number for what must stay visible as long as the building
SMALL, MEDIUM, LARGE = 0.5, 1.5, 3.0  # radius in metres
OWN_METRES = ((SMALL, 25), (MEDIUM, 45), (LARGE, 70))  # radius -> distance at which a model starts to fade. It is gone 20 m later.
EARLY = 4.0  # metres. The add-on shows a room this far before the camera can look through an opening. room_addon.c has the same number.
AROUND = 2.0  # metres around the room in which it is always drawn. room_addon.c has the same number.


class Group(enum.IntEnum):
    """What the add-on does with a thing. The numbers and the distances are also in room_addon.c."""
    ALWAYS = 0  # only hidden for the camera of a mission
    SMALL = 1  # drawn while an opening faces the camera within 45 m
    INSIDE = 2  # the same within 80 m
    SHELL = 3  # drawn while an opening faces the camera, at any distance


def radius(thing):
    v = np.vstack([p.v for p in thing.parts])
    return float(np.linalg.norm(np.ptp(v, axis=0)) / 2)


def in_frame(opening, points):
    """Points of the world in the frame of an opening. That is the frame of the building, or its own for a door across a corner."""
    return (np.asarray(points) - opening['origin']) @ opening['rows'].T


def _to_world(opening, points):
    return np.asarray(points) @ opening['rows'] + opening['origin']


def _at_opening(place, boxes, deep=0.005):
    """Whether one of the groups of points in the world (n, points, 3) reaches into an opening, by at least `deep` metres."""
    for o in place.openings:
        v = in_frame(o, boxes)
        if (np.minimum(v.max(1), o['high']) - np.maximum(v.min(1), o['low']) > deep).all(1).any():
            return True
    return False


def _closes_opening(place, thing):
    """Whether the thing has glass in an opening."""
    import txd
    for p in thing.parts:
        clear = [i for i, m in enumerate(p.materials) if m['colour'][3] < 255 or txd.see_through(thing.archive, m['texture'])]
        tri = thing.world(p.v)[p.t[np.isin(p.mat, clear)]]
        if len(tri) and _at_opening(place, tri, -0.01):  # a pane can be flat
            return True
    return False


def movable():
    """Names of the models that the game turns into objects near CJ. The add-on must leave their visibility to the game."""
    names = set()
    for path in [assets.GAME + 'data/object.dat'] + glob.glob(assets.GAME + 'modloader/**/object.dat', recursive=True):
        for line in open(path, encoding='latin1'):
            words = line.split(';')[0].replace(',', ' ').split()
            if len(words) > 5 and words[0][0] != '*':
                names.add(words[0].lower())
    return names


def groups(place):
    """The Group of each thing in place.room."""
    names, out = movable(), []
    for t in place.room:
        size = radius(t)
        if hasattr(t, 'group'):  # furniture that pack.py has joined, or a sign on an outer wall
            out.append(t.group)
        elif t in place.doors or t.name in names:
            out.append(Group.ALWAYS)
        elif _closes_opening(place, t):
            out.append(Group.ALWAYS)
        elif size >= LARGE or _at_opening(place, t.world(np.vstack([p.v for p in t.parts]))[None]):
            out.append(Group.SHELL)
        else:
            out.append(Group.SMALL if size < SMALL else Group.INSIDE)
    return out


def ide_distance(thing, group):
    """The number for the map file of one of our models."""
    if group in (Group.ALWAYS, Group.SHELL) and not getattr(thing, 'outside', False):
        return FAR
    if hasattr(thing, 'seen'):  # a sign beside a road
        return round(thing.seen / IDE_FACTOR, 1)
    metres = next((metres for size, metres in OWN_METRES if radius(thing) < size), OWN_METRES[-1][1])
    return round(metres / IDE_FACTOR, 1)


def _heights(place, thing, point):
    """The heights of the flat faces of a thing that are exactly above or below a local point, and whether each one looks up."""
    tri = np.vstack([place.building.local(thing.world(p.v))[p.t] for p in thing.parts])
    a, ab, ac = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    up = np.cross(ab, ac)
    flat = abs(up[:, 2]) > np.maximum(0.3 * np.linalg.norm(up, axis=1), 1e-9)
    a, ab, ac, up = a[flat], ab[flat], ac[flat], up[flat, 2]
    x, y = point[0] - a[:, 0], point[1] - a[:, 1]
    u, w = (x * ac[:, 1] - y * ac[:, 0]) / up, (y * ab[:, 0] - x * ab[:, 1]) / up
    hit = (u >= 0) & (w >= 0) & (u + w <= 1)
    return (a[:, 2] + u * ab[:, 2] + w * ac[:, 2])[hit], up[hit] > 0


def _has_floor(place, point):
    """Whether our room has a floor below a point in the world."""
    point = place.building.local(point)
    for t in place.new:
        z, looks_up = _heights(place, t, point)
        if (looks_up & (z < point[2]) & (z > point[2] - 3)).any():
            return True
    return False


def _in_a_room(place, point):
    """Whether a point in the world has a floor of ours below it, and a ceiling or a roof above it. A terrace has only the floor."""
    if not _has_floor(place, point):
        return False
    local = place.building.local(point)
    return any((_heights(place, t, local)[0] > local[2]).any() for t in [place.building, *place.new])


def _outside(place, point):
    """Whether the camera can be at a point in the world: not below a roof of the building."""
    point = place.building.local(point)
    return not (_heights(place, place.building, point)[0] > point[2]).any()


def _ends(place):
    """(opening, low, high, side, edge) for each end of an opening that is outside. side is -1 or 1 along the axis through the wall, and
    edge the coordinate of that end. An opening between two rooms has none. When we cannot tell which end is outside, there are two."""
    for o in place.openings:
        low, high, axis = np.minimum(o['low'], o['high']).astype(float), np.maximum(o['low'], o['high']).astype(float), o['axis']
        for side, edge in ((-1, low[axis]), (1, high[axis])):
            beyond = (low + high) / 2
            beyond[axis] = edge + side
            if not _in_a_room(place, _to_world(o, beyond)):
                yield o, low, high, side, edge


def street(place):
    """The openings between the room and the street."""
    out = []
    for o, *_ in _ends(place):
        if o not in out:
            out.append(o)
    return out


def outward(place):
    """The openings to the street: (x, y, direction x, direction y, half of the width), in the world, at the outer end of each opening."""
    out = []
    for o, low, high, side, edge in _ends(place):
        at, direction = (low + high) / 2, np.zeros(3)
        at[o['axis']], direction[o['axis']] = edge, side
        x, y, _ = _to_world(o, at)
        dx, dy, _ = direction @ o['rows']
        out.append((float(x), float(y), float(dx), float(dy), float(high[1 - o['axis']] - low[1 - o['axis']]) / 2))
    return out


def windows(place):
    """Every opening of the place as [x, y, direction x, direction y, half of the width, depth], in the world, at the end that is farther
    from the middle of the room. outward() leaves out a door with a step or a porch of ours before it. This list has it too, so that Room
    Life knows every way to look into the room."""
    space, out = place.space(), []
    for o in place.openings:
        low, high, axis = np.minimum(o['low'], o['high']).astype(float), np.maximum(o['low'], o['high']).astype(float), o['axis']
        ends = []
        for side, edge in ((-1, low[axis]), (1, high[axis])):
            at, direction = (low + high) / 2, np.zeros(3)
            at[axis], direction[axis] = edge, side
            ends.append((_to_world(o, at)[:2], (direction @ o['rows'])[:2]))
        at, direction = max(ends, key=lambda end: math.hypot(end[0][0] - space[0], end[0][1] - space[1]))
        out.append([float(v) for v in (*at, *direction, (high[1 - axis] - low[1 - axis]) / 2, high[axis] - low[axis])])
    return out


def looks_in(openings, space, camera):
    """Whether the add-on draws a room for this camera, without the distances. The same rule is in room_addon.c."""
    x, y = camera[0] - space[0], camera[1] - space[1]
    c, s = math.cos(math.radians(space[2])), math.sin(math.radians(space[2]))
    if abs(x * c + y * s) < space[3] + AROUND and abs(y * c - x * s) < space[4] + AROUND and space[5] - AROUND < camera[2] < space[6] + AROUND:
        return True
    return any((camera[0] - o[0]) * o[2] + (camera[1] - o[1]) * o[3] > -EARLY for o in openings)


def missing(place, openings, space, kinds):
    """Look at the building from all sides, with every door open. Return the first point from which someone sees a thing that the add-on
    would hide, or None."""
    from concurrent.futures import ThreadPoolExecutor
    import scene
    room = [(t, g) for t, g in zip(place.room, kinds) if t not in place.doors and not t.name.startswith('gen_door')]
    # The other rooms of a shared building hide ours behind their own windows. Glass has flag 4.
    around = [place.building] + [t for things in place._before().values() for t in things if not t.flags & 4]
    whole, kept = around + [t for t, _ in room], around + [t for t, g in room if g == Group.ALWAYS]
    centre = np.array([space[0], space[1], (space[5] + space[6]) / 2])
    eyes = [centre + (math.cos(a) * r, math.sin(a) * r, h) for r, h, turn in ((9, 0, 0), (16, 0.5, 0.13), (16, 12, 0.13), (45, 2, 0.26))
            for a in np.arange(0, 2 * math.pi, math.pi / 12) + turn]
    eyes = [e for e in eyes if not looks_in(openings, space, e) and _outside(place, e)]

    def differs(eye, others=()):
        size, fov = (480, 300), min(80, 2 * math.degrees(math.atan2(14, np.linalg.norm(eye - centre))))
        with_room, without = [scene.view(things + list(others), eye, centre, size, fov)[0] for things in (whole, kept)]
        return int((abs(with_room - without).max(2) > 12).sum()) > 12
    with ThreadPoolExecutor(4) as pool:
        seen = [e for e, bad in zip(eyes, pool.map(differs, eyes)) if bad]
        if not seen:
            return None
        # Reading the buildings around takes time, so only a point from which somebody seems to see the room gets them.
        others = _neighbours(place, centre)
        shells = _shells([place.building] + others)
        seen = [_above_ground(shells, e) for e in seen if not _within(shells, e)]
        return next((e.round(1).tolist() for e, bad in zip(seen, pool.map(lambda e: differs(e, others), seen)) if bad), None)


def _neighbours(place, centre, reach=50):
    """The other buildings of the map around a room, which hide it from some sides. Trees, glass and things that move do not count."""
    import col
    import scene
    out, moving = [], movable()
    for number, position, quaternion, _ in assets.near(centre[0], centre[1], 400):
        name, _, distance, flags = assets.models()[number][:4]
        shape = col.find(name)
        if shape is None or name + '.dff' not in assets.files().found or 'lod' in name and distance >= 300 or name in moving or flags & (4 | 8 | 8192 | 16384):
            continue
        wide = np.linalg.norm(np.abs(shape.cover).max(0)[:2])
        if wide < LARGE or math.hypot(position[0] - centre[0], position[1] - centre[1]) > wide + reach or number == place.building.number:
            continue
        out.append(scene.place(number, position, quaternion))
    return [t for t in out if t.parts]


def _shells(things):
    """The faces of buildings that the game draws from one side only."""
    one_sided = [t for t in things if not (t.number in assets.models() and assets.models()[t.number][3] & 0x200000)]
    return np.vstack([np.zeros((0, 3, 3))] + [t.world(p.v)[p.t] for t in one_sided for p in t.parts if len(p.t)])


CAMERA = 0.5  # metres. The camera of the game is at least this far above the ground.


def _above_ground(tri, eye):
    """The point, or one above it when the ground is too close below it for the camera."""
    a, b, c = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    up = b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0]
    ok = up > 1e-6
    a, b, c, up = a[ok], b[ok], c[ok], up[ok]
    x, y = eye[0] - a[:, 0], eye[1] - a[:, 1]
    u, w = (x * c[:, 1] - y * c[:, 0]) / up, (y * b[:, 0] - x * b[:, 1]) / up
    z = (a[:, 2] + u * b[:, 2] + w * c[:, 2])[(u >= 0) & (w >= 0) & (u + w <= 1)]
    z = z[z <= eye[2] + 0.01]
    return np.array([*eye[:2], max(eye[2], z.max() + CAMERA)]) if len(z) else eye


def _within(tri, eye):
    """Whether a point is inside a building or below the land. Inside, the next faces above and to three sides show their backs. Below the
    land there is neither ground nor water under the point, or the back of the land is less than 2 m above it. Nobody can be there, and because the game does not draw backs, a picture from
    there would show what is behind them."""
    import checks
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    normal, backs, near = np.cross(e1, e2), [], []
    for d in np.array(((0.003, 0.002, 1), (1, 0.003, 0.002), (-1, 0.003, 0.002), (0.003, 1, 0.002), (0.003, -1, 0.002), (0.003, 0.002, -1))):
        h = np.cross(d, e2)
        det = np.einsum('ij,ij->i', e1, h)
        ok = abs(det) > 1e-9
        f = np.where(ok, 1 / np.where(ok, det, 1), 0)
        s = eye - tri[:, 0]
        q = np.cross(s, e1)
        u, v, t = f * np.einsum('ij,ij->i', s, h), f * (q @ d), f * np.einsum('ij,ij->i', e2, q)
        hit = np.flatnonzero(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0))
        backs.append(len(hit) > 0 and normal[hit[np.argmin(t[hit])]] @ d > 0)
        near.append(t[hit].min() if len(hit) else np.inf)
    # The last direction is down, and there every face that shows its front is ground to stand on.
    ground = bool(len(hit)) and (normal[hit] @ d < 0).any()
    if not ground and not any((corners.min(0) < eye[:2]).all() and (corners.max(0) > eye[:2]).all() and level < eye[2] for corners, level in checks._water()):
        return True
    return backs[0] and (near[0] < 2 or sum(backs[1:5]) >= 3)


def far_pane(place):
    """One model with a dark pane in every opening to the street, in the frame of the building. The game can draw it from far away in the
    place of the glass, so that the room behind does not have to be drawn. None when the place has no opening."""
    import dff
    v, normals = [], []
    for o, low, high, side, edge in _ends(place):
        axis = o['axis']
        inner = high[axis] if side < 0 else low[axis]
        c = np.empty((4, 3))
        c[:, axis] = inner + 0.02 * side
        left, right, bottom, top = low[1 - axis] - 0.06, high[1 - axis] + 0.06, low[2] - 0.06, high[2] + 0.06  # the edges are inside the wall
        c[:, 1 - axis] = [left, right, right, left]
        c[:, 2] = [bottom, bottom, top, top]
        if np.cross(c[1] - c[0], c[2] - c[0])[axis] * side < 0:
            c = c[::-1]
        v.append((_to_world(o, c) - place.building.position) @ place.building.rows.T)
        normals.append(np.tile(np.eye(3)[axis] * side @ o['rows'] @ place.building.rows.T, (4, 1)))
    if not v:
        return None
    v = np.vstack(v)
    t = [(i + a, i + b, i + c) for i in range(0, len(v), 4) for a, b, c in ((0, 1, 2), (0, 2, 3))]
    light = np.tile(np.array([[150, 150, 150, 255]], np.uint8), (len(v), 1))
    return dff.Part(v, t, np.zeros(len(t), int), [dff.material('', (46, 52, 56, 255))], None, np.vstack(normals), light, (light * [0.25, 0.25, 0.3, 1]).astype(np.uint8))
