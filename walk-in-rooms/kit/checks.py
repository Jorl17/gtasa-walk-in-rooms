"""Checks of a finished place. Every function returns a list of problems, which is empty when all is well."""
import ctypes
import functools
import math
import os

import numpy as np

STEP, HEIGHT, RADIUS, CELL, FINE = 0.35, 1.75, 0.3, 0.1, 0.04


@functools.lru_cache(None)
def _fast():
    """The compiled loops of Space, kit/fast/space.c."""
    out = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fast', 'space.dll'))
    p, i, d = ctypes.c_void_p, ctypes.c_int, ctypes.c_double
    for name, kinds in (('fill', [p, p, p, i, p, p, d]), ('standing', [p, p, p, i, i, d]), ('walk', [p, p, p, p, i, i, i])):
        getattr(out, name).argtypes, getattr(out, name).restype = kinds, None
    return out


def _at(array):
    return array.ctypes.data


class Space:
    """The solid parts of a place in cells, to walk through it."""

    def __init__(self, things, low, high, cell=CELL):
        self.cell, self.passages = cell, []
        self.low, self.high = np.asarray(low, float), np.asarray(high, float)
        self.shape = tuple(np.ceil((self.high - self.low) / self.cell).astype(int))
        self.full = np.zeros(self.shape, bool)
        for thing in things:
            tri = np.ascontiguousarray(thing.solid(), float)
            if len(tri):
                _fast().fill(_at(self.full), self._size(), _at(tri), len(tri), _at(self.low), _at(self.high), self.cell)
        self._stand()

    def _size(self):
        return (ctypes.c_int * 3)(*map(int, self.shape))

    def _stand(self):
        """Where people can stand, from what is solid."""
        self.stand = np.zeros(self.shape, bool)
        steps, tall = int(round(STEP / self.cell)), int(round(HEIGHT / self.cell))
        _fast().standing(_at(self.full), _at(self.stand), self._size(), steps, tall, RADIUS / self.cell)

    def floor(self, point, reach=1.2):
        """The cell to stand on closest below or at a point, or None."""
        i, j, k = np.floor((np.asarray(point) - self.low) / self.cell).astype(int)
        best = None
        for di in range(-3, 4):
            for dj in range(-3, 4):
                if 0 <= i + di < self.shape[0] and 0 <= j + dj < self.shape[1]:
                    for z in np.flatnonzero(self.stand[i + di, j + dj]):
                        d = abs(z - k) + abs(di) + abs(dj)
                        if abs(z - k) * self.cell <= reach and (best is None or d < best[0]):
                            best = (d, (i + di, j + dj, int(z)))
        return best and best[1]

    def walk(self, start):
        """Every cell that someone can reach on foot from a cell."""
        up, down = int(round(STEP / self.cell)), int(round(1.0 / self.cell))
        reached, new = np.zeros(self.shape, bool), [start]
        while new:
            starts = np.array(new, np.int32)
            _fast().walk(_at(self.stand), _at(reached), self._size(), _at(starts), len(starts), up, down)
            new = [c for cells in self.passages if any(reached[c] for c in cells) for c in cells if not reached[c]]
        return reached

    def look_closer(self, things, doorways):
        """Find the ways through narrow doorways. In cells of 0.1 m, a doorway of 0.89 m in a turned building can look closed for a body of
        0.6 m, so we look at the surroundings of each one, a point on its floor, in finer cells."""
        solids = [_Solid(t.solid()) for t in things]
        for at in doorways:
            low, high = np.asarray(at) - (1.3, 1.3, 1.2), np.asarray(at) + (1.3, 1.3, 2.3)
            fine = Space([t for t in solids if t.reaches(low, high)], low, high, FINE)
            first = np.maximum(((np.asarray(at) - (1.1, 1.1, 0.6) - self.low) / self.cell).astype(int), 0)
            last = np.maximum(((np.asarray(at) + (1.1, 1.1, 0.6) - self.low) / self.cell).astype(int) + 2, 0)
            cells = np.argwhere(self.stand[tuple(slice(a, b) for a, b in zip(first, last))]) + first
            away = abs(cells * self.cell + self.low - at)
            coarse = [tuple(c) for c in cells[(away < (1.1, 1.1, 0.6)).all(1)]]
            place_of = {c: fine.floor(np.array(c) * self.cell + self.low + self.cell / 2, 0.3) for c in coarse}
            left = {c for c, f in place_of.items() if f is not None}
            while left:
                reached = fine.walk(place_of[next(iter(left))])
                together = {c for c in left if reached[place_of[c]]} or {next(iter(left))}
                left -= together
                if len(together) > 1:
                    self.passages.append(together)


class _Solid:
    """The collision triangles of a thing, for many small spaces."""

    def __init__(self, triangles):
        self.triangles = triangles
        self.low, self.high = (triangles.min((0, 1)), triangles.max((0, 1))) if len(triangles) else (np.full(3, np.inf), np.full(3, -np.inf))

    def solid(self):
        return self.triangles

    def reaches(self, low, high):
        return bool((self.high > low).all() and (self.low < high).all())


def _reaches(thing, low, high):
    v = thing.solid().reshape(-1, 3)
    return bool(len(v)) and (v.max(0) > low).all() and (v.min(0) < high).all()


def walk(things, street, goals, low, high, doorways=()):
    """Can someone walk from the street to every goal? goals: name -> point. doorways: a point on the floor of each one."""
    space = Space(things, low, high)
    start = space.floor(street)
    if start is None:
        return ['there is no place to stand at the street point %s' % (tuple(street),)]
    reached = space.walk(start)
    cells = [space.floor(goal) for goal in goals.values()]
    if doorways and any(c is not None and not reached[c] for c in cells):  # this takes long, so only when a way seems closed
        space.look_closer(things, doorways)
        reached = space.walk(start)
    out = []
    for name, goal in goals.items():
        cell = space.floor(goal)
        if cell is None:
            out.append('there is no place to stand at "%s"' % name)
        elif not reached[cell]:
            out.append('nobody can walk from the street to "%s"' % name)
    return out


def _in(opening, point, margin=0.3):
    q = (point - opening['origin']) @ opening['rows'].T
    return bool((q > np.asarray(opening['low']) - margin).all() and (q < np.asarray(opening['high']) + margin).all())


FLUSH = 0.05  # metres
SLAB = 1.0  # metres. At most this much is between the ceiling of a cellar and the floor above it.


def inside(room, building, openings=(), cellars=(), axes=np.eye(3)):
    """No point of the room may stick out of the building, except in an opening or a cellar. Tested with rays up and to four sides, which end
    beyond the other side of the building. The four sides are along its walls or between them, because a ray along a wall can leave
    through a door. From outside, both crosses of rays miss. axes: its x, y and z in the world. cellar() below checks the cellars."""
    solid = np.vstack([t.solid() for t in building])
    beyond = float(np.linalg.norm(np.ptp(solid.reshape(-1, 3), axis=0))) + 1
    x, y, up = np.asarray(axes, float)
    crosses = [(a, -a, b, -b) for a, b in ((x, y), ((x + y) / math.sqrt(2), (y - x) / math.sqrt(2)))]
    within = lambda q: _hits(solid, q, up, beyond) and any(sum(_hits(solid, q, d, beyond) for d in cross) >= 3 for cross in crosses)
    out = []
    # The opening of the stair goes from the ceiling of the cellar through the floor above it.
    cellars = list(cellars) + [{**c, 'low': (*c['stair'][:2], c['high'][2]), 'high': (*c['stair'][2:], c['high'][2] + SLAB)} for c in cellars if c['stair']]
    for thing in room:
        points = np.vstack([thing.world(p.v[p.t].mean(1)) for p in thing.parts] + [thing.world(p.v) for p in thing.parts])
        points = points[np.unique(np.round(points, 1), axis=0, return_index=True)[1]]  # one of those that are close together
        points = np.array([q for q in points if not any(_in(o, q) for o in openings) and not any(_in(c, q, 0.05) for c in cellars)]).reshape(-1, 3)
        # The frame of a door can stand a little before the outer wall, and the collision of a wall can end just above the floor or below
        # the ceiling. So a point that is this close to the inside is fine.
        bad = [q for q in points if not within(q) and not any(within(q + FLUSH * d) for d in (x, -x, y, -y, up, -up))]
        if bad:
            b = np.array(bad)
            out.append('%s: %d of %d points are outside the building, from %s to %s' % (thing.name, len(b), len(points), b.min(0).round(1), b.max(0).round(1)))
    return out


def cellar(place, box):
    """A cellar must be below the ground, with nothing else of the map and no water in its box, and closed except for the stair. The box is
    one of place.cellars."""
    import scene
    low, high = np.asarray(box['low'], float), np.asarray(box['high'], float)
    world = lambda q: np.asarray(q) @ box['rows'] + box['origin']
    local = lambda q: (np.asarray(q) - box['origin']) @ box['rows'].T
    x, y = [np.linspace(low[i] + 0.05, high[i] - 0.05, max(3, round(high[i] - low[i]) + 1)) for i in (0, 1)]
    plan = world([(a, b, high[2]) for a in x for b in y])
    others = [t for t in place.context if t is not place.building and t not in place.swapped]
    out = []

    street = [z for t in others for _, z in scene.heights(t, [place.street]) if z < place.street[2] + 0.3]
    if not street or plan[0, 2] > max(street):
        out.append('cellar: its ceiling, at %.2f, is not below the street' % plan[0, 2])
    covered = {i for t in others + [place.in_game] for i, z in scene.heights(t, plan) if z >= plan[0, 2]}
    if len(covered) < len(plan):
        out.append('cellar: no ground and no building above it at %s' % plan[min(set(range(len(plan))) - covered)].round(1))

    for t in others + [place.building]:
        tri = np.vstack([t.solid()] + [t.world(p.v)[p.t] for p in t.parts])
        q = local(tri.reshape(-1, 3)).reshape(-1, 3, 3)
        near = q[((q.max(1) > low + 0.02) & (q.min(1) < high - 0.02)).all(1)]
        if any(_reaches_into(corners, low + 0.02, high - 0.02) for corners in near):
            out.append('cellar: %s reaches into it' % t.name)

    corners = plan[:, :2]
    for area, level in _water():
        if (corners.max(0) > area.min(0)).all() and (corners.min(0) < area.max(0)).all() and level > box['origin'][2] + low[2]:
            out.append('cellar: there is water above it, at %.1f' % level)
            break
    return out + _open_sides(place, box, low, high, world, local)


def _reaches_into(corners, low, high):
    """Whether a triangle has a part inside a box. We cut off what is outside of each side."""
    points = list(corners)
    for axis in range(3):
        for side, limit in ((1, low[axis]), (-1, high[axis])):
            away = [side * (p[axis] - limit) for p in points]
            kept = []
            for i, p in enumerate(points):
                q, a, b = points[i - 1], away[i], away[i - 1]
                if (a > 0) != (b > 0):
                    kept.append(p + (q - p) * a / (a - b))
                if a > 0:
                    kept.append(p)
            points = kept
            if not points:
                return False
    return True


def _water():
    """(corners in x and y, highest level) of each area of water of the game."""
    import assets
    for line in open(assets.GAME + 'data/water.dat', encoding='latin1'):
        v = line.split()
        if len(v) >= 21:
            corner = np.array([[float(n) for n in v[k:k + 3]] for k in range(0, len(v) // 7 * 7, 7)])
            yield corner[:, :2], corner[:, 2].max()


def _open_sides(place, box, low, high, world, local):
    """Look in all directions from points in the cellar. People may see out of it only through the opening of the stair and into another
    cellar of the place that begins there, and no line may pass between solid parts anywhere else."""
    n = 400
    up, turn = 1 - 2 * (np.arange(n) + 0.5) / n, math.pi * (1 + 5 ** 0.5) * np.arange(n)
    directions = np.stack([np.cos(turn) * np.sqrt(1 - up ** 2), np.sin(turn) * np.sqrt(1 - up ** 2), up], 1)
    eyes = [(a, b, low[2] + 1.6) for a in np.arange(low[0] + 1, high[0] - 0.5, 2.5) for b in np.arange(low[1] + 1, high[1] - 0.5, 2.5)]
    ours = [t for t in place.room if t not in place.doors]
    whole = local(np.vstack([t.world(p.v)[p.t] for t in ours for p in t.parts]).reshape(-1, 3)).reshape(-1, 3, 3)
    solid = local(np.vstack([t.solid() for t in ours]).reshape(-1, 3)).reshape(-1, 3, 3)
    x0, y0, x1, y1 = box['stair'] or (0, 0, 0, 0)
    others, out = [c for c in place.cellars if c is not box], []
    for what, tri, culled in (('people see out of it', whole, True), ('it is not solid', solid, False)):
        tri = tri[((tri.max(1) > low - 0.5) & (tri.min(1) < high + 0.5)).all(1)]
        e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
        for eye in map(np.array, eyes):
            for d in directions:
                leave = min(((high if d[i] > 0 else low)[i] - eye[i]) / d[i] for i in range(3) if abs(d[i]) > 1e-9)
                at = eye + d * leave
                if any(_in(c, world(at), 0.05) for c in others):
                    continue
                if box['stair'] and at[2] > high[2] - 0.01 and x0 - 0.05 < at[0] < x1 + 0.05 and y0 - 0.05 < at[1] < y1 + 0.05:
                    continue
                h = np.cross(d, e2)
                det = np.einsum('ij,ij->i', e1, h)
                ok = det > 1e-9 if culled else abs(det) > 1e-9
                f = 1 / np.where(ok, det, 1)
                s = eye - tri[:, 0]
                u, q = f * np.einsum('ij,ij->i', s, h), np.cross(s, e1)
                v, t = f * (q @ d), f * np.einsum('ij,ij->i', e2, q)
                if not (ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0) & (t < leave + 0.3)).any():
                    out.append('cellar: %s at %s, from %s' % (what, world(at).round(1), world(eye).round(1)))
                    break
            if out and out[-1].startswith('cellar: ' + what):
                break
    return out


def _floor(building, things):
    """The floor of a room as (i, j) -> height, in cells of 0.1 m in the frame of the building."""
    out = {}
    for thing in things:
        for p in thing.parts:
            tri = building.local(thing.world(p.v))[p.t]
            up = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            for a, b, c in tri[up[:, 2] > 0.9 * np.linalg.norm(up, axis=1) + 1e-9]:
                (x0, y0), (x1, y1) = np.minimum(np.minimum(a, b), c)[:2], np.maximum(np.maximum(a, b), c)[:2]
                i, j = np.meshgrid(np.arange(math.ceil(x0 / CELL - 0.5), math.floor(x1 / CELL - 0.5) + 1), np.arange(math.ceil(y0 / CELL - 0.5), math.floor(y1 / CELL - 0.5) + 1))
                x, y = (i.ravel() + 0.5) * CELL - a[0], (j.ravel() + 0.5) * CELL - a[1]
                area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                u, w = (x * (c[1] - a[1]) - y * (c[0] - a[0])) / area, (y * (b[0] - a[0]) - x * (b[1] - a[1])) / area
                for cell in zip(i.ravel()[(u >= 0) & (w >= 0) & (u + w <= 1)].tolist(), j.ravel()[(u >= 0) & (w >= 0) & (u + w <= 1)].tolist()):
                    out[cell] = min(out.get(cell, 1e9), a[2])
    return out


def neighbours(place, others, share=0.2):
    """No room may reach into the room of another place in the same building. others: name -> its placed models. share: square metres that
    may overlap, for the floor in a doorway."""
    ours, out = _floor(place.building, place.new), []
    for name, things in others.items():
        theirs = _floor(place.building, things)
        cells = [c for c in ours.keys() & theirs.keys() if abs(ours[c] - theirs[c]) < 2]
        if len(cells) * CELL * CELL > share:
            low, high = np.min(cells, 0) * CELL, (np.max(cells, 0) + 1) * CELL
            out.append('the room reaches into the room of %s: %.1f square metres, from %s to %s in the building' % (name, len(cells) * CELL * CELL, low.round(1), high.round(1)))
    return out


def _hits(tri, origin, direction, away=60):
    d = np.asarray(direction, float) + (1e-4, 2e-4, 3e-4)
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    h = np.cross(d, e2)
    det = np.einsum('ij,ij->i', e1, h)
    ok = abs(det) > 1e-9
    f = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = np.asarray(origin) - tri[:, 0]
    u = f * np.einsum('ij,ij->i', s, h)
    q = np.cross(s, e1)
    v = f * (q @ d)
    t = f * np.einsum('ij,ij->i', e2, q)
    return bool((ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > -0.05) & (t < away)).any())


def holes(things, eyes, openings=(), share=0.002, size=(320, 200)):
    """Look around from points in the room. The sky may only be visible through the openings. An opening is a dictionary with low and high in
    the frame of the building, its rows and origin, and the axis (0 or 1) that goes through the wall. A view counts as through the opening
    only when it passes both ends, so a gap between the frame and the wall of the room is found."""
    from concurrent.futures import ThreadPoolExecutor
    # Threads are enough, because the drawing is compiled and runs outside of Python. Processes would each need all the models.
    with ThreadPoolExecutor(min(4, len(eyes))) as pool:
        return [line for part in pool.map(_holes, [(things, eye, openings, share, size) for eye in eyes]) for line in part]


def _holes(job):
    import scene
    things, eye, openings, share, size = job
    out = []
    sky = np.array((150, 185, 215))
    for eye in [eye]:
        eye = np.asarray(eye, float)
        for angle in range(0, 360, 60):
            for tilt in (-0.7, 0, 0.7):
                a = math.radians(angle)
                target = eye + (math.cos(a), math.sin(a), tilt)
                image = np.asarray(scene.picture(things, eye, target, size, 80)).astype(int)
                ys, xs = np.nonzero((abs(image - sky) <= 2).all(2))
                if not len(ys):
                    continue
                forward = (target - eye) / np.linalg.norm(target - eye)
                right = np.cross(forward, (0, 0, 1))
                right /= np.linalg.norm(right)
                above = np.cross(right, forward)
                focal = size[0] / 2 / math.tan(math.radians(40))
                ray = forward + ((xs + .5 - size[0] / 2) / focal)[:, None] * right + ((size[1] / 2 - ys - .5) / focal)[:, None] * above
                free = np.zeros(len(ray), bool)
                for o in openings:
                    e, r, through = (eye - o['origin']) @ o['rows'].T, ray @ o['rows'].T, np.ones(len(ray), bool)
                    for end in (o['low'][o['axis']], o['high'][o['axis']]):
                        with np.errstate(divide='ignore', invalid='ignore'):
                            t = (end - e[o['axis']]) / r[:, o['axis']]
                            hit = e + t[:, None] * r
                        for axis in {0, 1, 2} - {o['axis']}:
                            through &= (hit[:, axis] > o['low'][axis] - 0.01) & (hit[:, axis] < o['high'][axis] + 0.01)
                        through &= t > 0
                    free |= through
                n = int((~free).sum())
                if n > share * size[0] * size[1]:
                    out.append('hole: %d pixels of sky from %s towards %d degrees, tilt %.1f' % (n, eye.round(1), angle, tilt))
    return out


def _common(a, b, normal, gap):
    """The area that two triangles in nearly the same plane have in common, as far as they are closer than `gap` to each other."""
    across = np.cross(b[1] - b[0], b[2] - b[0])
    across /= np.linalg.norm(across)
    side = (a[1] - a[0]) / np.linalg.norm(a[1] - a[0])
    flat = np.stack([side, np.cross(normal, side)], 1)
    poly, other = (b - a[0]) @ flat, (a - a[0]) @ flat
    for k in range(3):
        p, d = other[k], other[(k + 1) % 3] - other[k]
        inward = np.array([-d[1], d[0]])
        depth = (poly - p) @ inward
        out = []
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            if depth[i] >= 0:
                out.append(poly[i])
            if depth[i] * depth[j] < 0:
                out.append(poly[i] + (poly[j] - poly[i]) * depth[i] / (depth[i] - depth[j]))
        if len(out) < 3:
            return 0.0
        poly = np.array(out)
    # The distance from a point of the first plane to the second one, along the normal of the first
    apart = lambda q: ((b[0] - a[0] - q @ flat.T) @ across) / (normal @ across)
    for sign in (1, -1):
        depth, out = np.array([gap - sign * apart(q) for q in poly]), []
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            if depth[i] >= 0:
                out.append(poly[i])
            if depth[i] * depth[j] < 0:
                out.append(poly[i] + (poly[j] - poly[i]) * depth[i] / (depth[i] - depth[j]))
        if len(out) < 3:
            return 0.0
        poly = np.array(out)
    x, y = poly.T
    return abs(x @ np.roll(y, -1) - y @ np.roll(x, -1)) / 2


def flicker(room, building, gap=0.015):
    """Faces of the room and of the building, or of the ground, in the same plane, that would flicker."""
    around = np.vstack([thing.world(p.v) for thing in room for p in thing.parts])
    first, last = around.min(0), around.max(0)

    def planes(things):
        rows = []
        for thing in things:
            for p in thing.parts:
                t = thing.world(p.v)[p.t]
                t = t[((t.max(1) > first - gap) & (t.min(1) < last + gap)).all(1)]
                n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
                size = np.linalg.norm(n, axis=1)
                ok = size > 0.2
                n = n[ok] / size[ok][:, None]
                rows += [(thing.name, a, b) for a, b in zip(n, t[ok])]
        return rows
    out, where, other = {}, {}, planes(building)
    if not other:
        return []
    normals, points = np.array([x[1] for x in other]), np.array([x[2] for x in other])
    low, high = points.min(1), points.max(1)
    for name, n, t in planes(room):
        # A large triangle of the land is not exactly parallel, so we measure at all points of our face and not at one of the land.
        away = np.einsum('ikj,ij->ik', t[None] - points[:, :1], normals)
        same = (normals @ n > 0.999) & (away.min(1) < gap) & (away.max(1) > -gap)
        same &= (np.sort(np.minimum(high, t.max(0)) - np.maximum(low, t.min(0)), 1)[:, 1:] > 0.1).all(1)
        for i in np.flatnonzero(same):
            if _common(t, points[i], n, gap) < 0.01:
                continue
            key = (name, other[i][0])
            out[key] = out.get(key, 0) + 1
            where[key] = t.mean(0).round(1)
    return ['%s and %s have %d pairs of faces in the same plane, one at %s' % (*k, n, where[k]) for k, n in out.items()]


def door_gaps(doors, openings, overlap=0.025):
    """A closed door must cover the edge of its opening, or there is a bright line around it."""
    out = []
    for o in openings:
        side, middle = 1 - o['axis'], (np.asarray(o['low']) + o['high']) / 2
        boxes = []
        for t in doors:
            v = (np.vstack([t.world(p.v) for p in t.parts]) - o['origin']) @ o['rows'].T
            if abs((v.min(0) + v.max(0))[side] / 2 - middle[side]) < 2 and abs((v.min(0) + v.max(0))[o['axis']] / 2 - middle[o['axis']]) < 1 \
                    and abs(o['low'][2] - v[:, 2].min()) < 0.4 and v.min(0)[side] < o['high'][side] and v.max(0)[side] > o['low'][side]:  # not a window
                # The handle may stick out. The edge of the door shows where the leaf is.
                leaf = v[(v[:, side] < v[:, side].min() + 0.02) | (v[:, side] > v[:, side].max() - 0.02)]
                low, high = v.min(0), v.max(0)
                low[o['axis']], high[o['axis']] = leaf[:, o['axis']].min(), leaf[:, o['axis']].max()
                boxes.append((t.name, low, high))
        if not boxes:
            continue
        low, high = np.min([b[1] for b in boxes], 0), np.max([b[2] for b in boxes], 0)
        depth = o['axis']
        out_by = max(o['low'][depth] - low[depth], high[depth] - o['high'][depth])
        if out_by > 0.02:
            out.append('%s sticks %.1f cm out of its opening, so people can look in behind it from the side' % (boxes[0][0], 100 * out_by))
        for what, gap in (('left', low[side] - o['low'][side]), ('right', o['high'][side] - high[side]), ('top', o['high'][2] - high[2])):
            if gap > -overlap:
                out.append('%s: the door covers the edge of the opening by %.1f cm on one side (%s), it needs %.1f' % (boxes[0][0], -100 * gap, what, 100 * overlap))
    return out


def doors_lead_somewhere(things, doors, street, low, high):
    """Every door that opens needs a place to walk on both sides that people can reach from the street."""
    space = Space([t for t in things if t not in doors], low, high)
    start = space.floor(street)
    if start is None:
        return ['there is no place to stand at the street']
    reached, out = space.walk(start), []
    for t in doors:
        v = np.vstack([t.world(p.v) for p in t.parts])
        middle, across = (v.min(0) + v.max(0)) / 2, t.rows[1]
        middle[2] = v[:, 2].min() + 0.5
        for side in (1, -1):
            cells = [space.floor(middle + across * side * away, 0.8) for away in (0.9, 1.2)]
            if not any(c is not None and reached[c] for c in cells):
                out.append('%s at %s is a door to nowhere: nobody can stand on one side of it' % (t.name, middle.round(1)))
                break
    return out


def inside_out(thing, original):
    """The surfaces that people stand on must face up. Someone who looks down on the building from above must not see more surfaces from
    behind than in the original. Mods for jumping and climbing do not see a floor that faces down."""
    def share(t):
        tri = t.collision.triangles_as_stored()
        low, high = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
        wrong = seen = 0
        for x in np.linspace(low[0] + 0.3, high[0] - 0.3, 24):
            for y in np.linspace(low[1] + 0.3, high[1] - 0.3, 24):
                a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
                d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
                ok = abs(d) > 1e-9
                e = np.where(ok, d, 1)
                u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / e
                v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / e
                hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1)
                if hit.any():
                    z = np.where(hit, u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2], -1e9)
                    seen += 1
                    wrong += d[int(np.argmax(z))] > 0  # counter-clockwise from above: the front is below
        return wrong / max(seen, 1)
    ours, theirs = share(thing), share(original)
    return ['%s: %d%% of the surfaces that are visible from above face down, %d%% in the original' % (thing.name, 100 * ours, 100 * theirs)] if ours > theirs + 0.02 else []


def lamps(room, building, eyes):
    """The glow of a lamp must be visible in the room, and hidden from the roof and from outside. The game tests the line from the camera
    to the lamp against buildings."""
    import dff
    out = []
    solid = np.vstack([t.solid() for t in building] + [t.solid() for t in room if t.solid().size])
    top = np.vstack([t.solid() for t in building]).reshape(-1, 3)[:, 2].max()

    def clear(a, b):
        d = np.asarray(b, float) - a
        return not _hits(solid, a, d / np.linalg.norm(d), np.linalg.norm(d) - 0.02)
    for t in room:
        for p in t.parts:
            for point, size, hidden in dff.glows(p):
                q = t.world(point[None])[0]
                if size <= 0:
                    continue
                if not hidden:
                    out.append('%s: the glow of the lamp at %s shines through walls. Use dff.hide_glow_behind_walls' % (t.name, q.round(1)))
                elif any(clear(q, (q[0] + x, q[1] + y, top + 1.6)) for x in (-3, 0.01, 3) for y in (-3, 0.01, 3)):
                    out.append('%s: the lamp at %s is visible from the roof' % (t.name, q.round(1)))
                elif not any(clear(q, e) for e in eyes):
                    out.append('%s: the lamp at %s is not visible from anywhere in the room' % (t.name, q.round(1)))
    return out


def middle(place):
    """The middle of the rooms above the ground, in the world: it says which end of an opening is outside. A cellar can reach past
    the front wall, so it does not count."""
    things = [t for t in place.room if not (place.cellars and hasattr(t, 'part'))]
    v = np.vstack([t.world(p.v) for t in things for p in t.parts])
    return (v.min(0) + v.max(0)) / 2


def outer_end(place, o):
    """The end of an opening that is outside, along its axis. Outside there is no floor of the building, nothing above a person, and fewer
    walls around them. When none of these tells the two sides apart, as at a porch, or when they do not agree, it is the end that is
    farther from the middle of the rooms."""
    axis, ends = o['axis'], sorted((float(o['low'][o['axis']]), float(o['high'][o['axis']])))
    ours = [t.solid() for t in place.new if t is not place.building]
    solid = np.vstack([place.building.solid(), place.in_game.solid(), *(tri for tri in ours if len(tri))])
    around = [(math.cos(a), math.sin(a), 0) for a in np.arange(16) * math.pi / 8]
    floor, roof, walls = [], [], []
    for end, side in zip(ends, (-1, 1)):
        q = (np.asarray(o['low'], float) + o['high']) / 2
        q[axis] = end + side
        q = q @ o['rows'] + o['origin']
        floor.append(_hits(solid, q, (0, 0, -1), 3))
        roof.append(_hits(solid, q, (0, 0, 1), 12))
        walls.append(sum(_hits(solid, q, d, 12) for d in around))
    votes = {seen[1] for seen in (floor, roof) if seen[0] != seen[1]}  # True: the second end is inside
    if not votes and abs(walls[0] - walls[1]) >= 4:
        votes = {walls[1] > walls[0]}
    if len(votes) == 1:
        return ends[0] if votes.pop() else ends[1]
    inside = ((middle(place) - o['origin']) @ o['rows'].T)[axis]
    return max(ends, key=lambda v: abs(v - inside))


def _on_leaning(faces, o, end, tolerance):
    """Whether the end of an opening is on a face that leans by 1 to 30 degrees: between the depths that it has at the height of the opening."""
    axis = o['axis']
    normal = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
    normal /= np.linalg.norm(normal, axis=1)[:, None] + 1e-12
    lean = (abs(normal[:, axis]) > 0.87) & (abs(normal[:, axis]) < 0.9998) & (abs(normal[:, 1 - axis]) < 0.05)
    for tri, n in zip(faces[lean], normal[lean]):
        depth = [tri[0, axis] - n[2] * (z - tri[0, 2]) / n[axis] for z in np.clip((o['low'][2], o['high'][2]), tri[:, 2].min(), tri[:, 2].max())]
        if min(depth) - tolerance <= end <= max(depth) + tolerance:
            return True
    return False


def frame_ends(place, openings, tolerance=0.05):
    """An opening must end exactly at the outer wall of the building. A face of the original building must be in that plane, next to the
    opening or in it. A wall that leans must have the end between its nearest and its farthest point at the opening."""
    out = []
    b = place.original
    faces = np.vstack([place.building.local(b.world(p.v))[p.t] for p in b.parts])
    for o in openings:
        if abs(o['rows'] - place.building.rows).max() > 0.01:
            continue  # it has its own direction, and the check for slits covers it
        axis, side = o['axis'], 1 - o['axis']
        end = outer_end(place, o)
        low, high = faces.min(1), faces.max(1)
        near = (high[:, side] > o['low'][side] - 0.4) & (low[:, side] < o['high'][side] + 0.4) & (high[:, 2] > o['low'][2] + 0.1) & (low[:, 2] < o['high'][2] - 0.1)
        flat = near & (high[:, axis] - low[:, axis] < 0.02)
        away = abs(faces[flat][:, :, axis].mean(1) - end)
        if len(away) and tolerance < away.min() < 0.4 and not _on_leaning(faces[near], o, end, tolerance):
            out.append('the opening at %.1f ends %.1f cm from the outer wall' % (o['low'][side], 100 * away.min()))
    return out
