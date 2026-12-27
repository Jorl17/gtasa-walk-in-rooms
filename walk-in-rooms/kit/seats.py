"""Seats, tills and computers that look the wrong way.

We find the seats in the triangles of the room, so that chairs in a merged model count as well. A seat is a flat surface at the height of
a seat, with a back that rises above it on one side. Its front is the direction away from the back. Stools have no front.

    python kit/seats.py <model number> ...      prints the front of each seat, till and screen in models of the game"""
import functools
import math
import re
import sys

import numpy as np

import assets
import txd

CELL = 0.03              # metres, the size of the cells in which we look at a model from above
LOW, HIGH = 0.28, 0.66   # metres over the floor, the height of a seat
BAR = 0.85               # a bar stool with a back is up to this high, and small
WALL = 1.3               # metres. A single face that is higher belongs to a wall.
WALL_LENGTH = 5          # metres. The same for the length, unless the seat is longer.
TOP = 0.95               # metres above the seat. In a model of a whole room, a higher back is a wall or a cupboard.
ALONE = 1.4              # the same for one piece of furniture
TABLE = 0.58, 1.2        # metres over the floor, the height of a table, a desk or a counter
TABLE_AREA = 0.25        # square metres. A smaller one only holds a lamp or an ashtray.
REACH = 0.5              # metres between a seat and a table that belong together
TURNED = 35              # degrees that a seat may be turned away
GAP = 0.45               # metres between the front of a cushion and its table. The edge of the seat itself is up to 0.1 m closer.
KNEES = 0.13, 0.25       # metres before the front edge of a seat, where the legs are. A cushion can be shorter than its bench.
VIEW = 0.8               # metres that must be free of everything before a seat without a table
FREE = 1.5               # metres that must be free of bare walls before it
EYES = 0.75              # metres above the seat, so that a person looks through a window with its sill up to 1.2 m over the floor
ARMCHAIR = 0.76          # metres. A wider seat is an armchair, which can stand anywhere near a table.
ATTACHED = 2             # cells between the flat part of a seat and its back
BENCH = 1.4              # metres. A wider seat is a bench or a sofa.
NO_SEAT = re.compile(r'toilet|bed|bath|sink|unit|cook|fryer|aircon|fridge|shelf|vend')

SEATED = re.compile(r'sit|seat|LOU_', re.I)  # animations of people who sit
KEYS = re.compile(r'^(gen_till|till1|cj_till[12]|bbar_till1)$')
SCREEN = re.compile(r'^(gen_monitor|of_monitor_256)$')
SCREEN_GLASS = 'cj_tv_screen'  # the glass of some computers, and of televisions
WORKER = re.compile(r'^(?!at |in front|before |paying).*(?:behind|clerk|cashier|vendor)')
GLASS = 0.57, 0.49        # the glass is left of and below this point of the textures of SCREEN
NEAR_TILL = 2.2          # metres from a till to the person who works there


class Seat:
    """at: the middle of the seat in the world. front: where a person on it looks, seen from above. width: across, depth: along the front.
    back: points (x, y) of its back."""

    def __init__(self, at, front, width, depth, height, back=np.zeros((0, 2))):
        self.back = back
        self.at, self.front, self.width, self.depth, self.height = np.asarray(at, float), np.asarray(front, float), width, depth, height
        self.side = np.array([-self.front[1], self.front[0]])

    def seen(self, points):
        """Points in the world as (to the left, ahead) of the middle of the seat."""
        d = np.asarray(points)[..., :2] - self.at[:2]
        return np.stack([d @ self.side, d @ self.front], -1)

    def away(self, points):
        """The distance from the outline of the seat, seen from above."""
        d = np.maximum(abs(self.seen(points)) - (self.width / 2, self.depth / 2), 0)
        return np.linalg.norm(d, axis=-1)


def _part_in(tri, low, high, most=0.5):
    """Triangles in a box. Large ones are cut into pieces, so that few of their points are outside."""
    out = []
    while len(tri):
        tri = tri[(tri.max(1) > low).all(1) & (tri.min(1) < high).all(1)]
        large = np.ptp(tri, axis=1).max(1) > most
        out.append(tri[~large])
        a, b, c = tri[large].transpose(1, 0, 2)
        ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
        tri = np.concatenate([np.stack(t, 1) for t in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
    return np.concatenate(out) if out else tri


def _points(tri, step=0.025):
    """Points on triangles, close to each other."""
    if not len(tri):
        return np.zeros((0, 3))
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    longest = np.maximum(np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1)), np.linalg.norm(c - b, axis=1))
    # A few steps in each group of sizes, so that we handle many triangles at once.
    count = np.clip(np.ceil(longest / step), 1, 500).astype(int)
    count = np.where(count < 12, count, (np.ceil(count / 8) * 8).astype(int))
    out = []
    for n in np.unique(count):
        t = count == n
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing='ij')
        ok = i + j <= n
        i, j = i[ok] / n, j[ok] / n
        out.append((a[t, None] + (b - a)[t, None] * i[None, :, None] + (c - a)[t, None] * j[None, :, None]).reshape(-1, 3))
    return np.vstack(out)


def _normals(tri):
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    size = np.linalg.norm(n, axis=1)
    return n / np.maximum(size, 1e-12)[:, None], size / 2


def _patches(height):
    """Groups of neighbouring cells with nearly the same height. height: a grid with NaN where nothing is."""
    width = height.shape[1]
    left = {a * width + b: h for (a, b), h in zip(np.argwhere(~np.isnan(height)).tolist(), height[~np.isnan(height)].tolist())}
    groups = []
    while left:
        first, h = left.popitem()
        stack, group = [(first, h)], []
        while stack:
            k, h = stack.pop()
            group.append(k)
            for m in (k + 1, k - 1, k + width, k - width):
                other = left.get(m)
                if other is not None and abs(other - h) < 0.045:
                    del left[m]
                    stack.append((m, other))
        k = np.array(group)
        groups.append(np.stack([k // width, k % width], 1))
    return groups


def _grid(points, base):
    """The highest point in each cell, with an empty cell at each border."""
    k = np.floor((points[:, :2] - base) / CELL).astype(int)
    grid = np.full(k.max(0) + 2, -1e9)
    np.maximum.at(grid, (k[:, 0], k[:, 1]), points[:, 2])
    grid[grid < -1e8] = np.nan
    return grid


def _spread(cells, times):
    for _ in range(times):
        cells = cells.copy()
        cells[1:-1, 1:-1] |= cells[:-2, 1:-1] | cells[2:, 1:-1] | cells[1:-1, :-2] | cells[1:-1, 2:]
    return cells


def _outline(q):
    """The smallest rectangle around points in a plane: its area, its axes, and low and high along them."""
    best = None
    for degrees in range(0, 90, 3):
        a = math.radians(degrees)
        m = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
        r = q @ m.T
        low, high = r.min(0), r.max(0)
        size = np.prod(high - low + CELL)
        if best is None or size < best[0] * 0.985:
            best = size, m, low, high
    return best


def find(tri, floor, tall=TOP):
    """The seats with a back in the triangles (n,3,3) of an upright model. floor: from points (n,3) to the height of the floor below them.
    tall: the height above a seat from which something is a wall and not a back."""
    out = []
    n, size = _normals(tri)
    tri, n = tri[size > 1e-9], n[size > 1e-9]
    if not len(tri):
        return out
    middle = tri.mean(1)
    up = middle[:, 2] - floor(middle)
    flat = tri[(n[:, 2] > 0.75) & (up > LOW - 0.1) & (up < BAR + 0.1)]
    if not len(flat):
        return out
    q = _points(flat)
    base = q[:, :2].min(0) - 12 * CELL
    shape = tuple(np.floor((q[:, :2].max(0) - base) / CELL).astype(int) + 13)
    tables = _broad(tri[(n[:, 2] > 0.95) & (up > TABLE[0]) & (up < TABLE[1])], base, shape)
    low, high = tri.min(1), tri.max(1)
    single = high[:, 2] - low[:, 2] < WALL
    tri = tri[single]
    z = q[:, 2] - floor(q)
    for bottom, top in ((LOW, HIGH), (HIGH, BAR)):
        r = q[(z >= bottom) & (z < top)]
        if not len(r):
            continue
        grid = _grid(r, base)
        for g in _patches(grid):
            if 0.07 < len(g) * CELL * CELL < 6:
                seat = _seat(g, grid, tables, base, tri, floor, bottom > LOW, tall)
                if seat:
                    out.append(seat)
    return out


def _broad(tri, base, shape):
    """The heights of flat tops that are at least 0.4 m wide, such as tables, in the cells of a grid. Other cells are NaN."""
    grid = np.full(shape, np.nan)
    q = _points(tri)
    k = np.floor((q[:, :2] - base) / CELL).astype(int)
    ok = ((k >= 0) & (k < shape)).all(1)
    if ok.any():
        some = _grid(q[ok], base)[:shape[0], :shape[1]]
        grid[:some.shape[0], :some.shape[1]] = some
    solid = ~np.isnan(grid)
    grid[~(_spread(~_spread(~solid, 6), 6) & solid)] = np.nan
    return grid


def _seat(g, grid, tables, base, tri, floor, bar, tall):
    """The Seat of a flat patch, or None. g: its cells in `grid`."""
    xy = base + (g + 0.5) * CELL
    z = float(np.median(grid[g[:, 0], g[:, 1]]))
    box, m, a, b = _outline(xy)
    size = b - a + CELL
    long = size.max() > 1.2 and size.min() < 0.37  # a shelf or a window sill
    if long or size.min() < 0.24 or size.min() > 0.95 or bar and (size.max() > 0.65 or size.min() < 0.32) or len(g) * CELL * CELL / box < 0.5:
        return None
    border = 8
    # A face that is much longer than the seat belongs to a wall, for example below a window.
    tri = tri[np.ptp(tri, axis=1)[:, :2].max(1) < max(WALL_LENGTH, size.max() + 1)]
    p = _points(_part_in(tri, (*(xy.min(0) - 0.25), z + 0.08), (*(xy.max(0) + 0.25), z + tall + 0.25)))
    start = g.min(0) - border
    k, h = np.floor((p[:, :2] - base) / CELL).astype(int) - start, p[:, 2] - z
    inside = np.zeros(g.max(0) - start + border + 1, bool)
    inside[tuple((g - start).T)] = True
    ok = ((k >= 0) & (k < inside.shape)).all(1)
    k, h = k[ok], h[ok]
    over = np.zeros(inside.shape, bool)
    over[tuple(k[(h > 0.2) & (h < 0.75)].T)] = True
    if (over & inside).sum() > 0.55 * inside.sum():
        return None
    # Which heights above the seat have a face, in steps of 5 cm for each cell. A back can lean, so we look at the cells around as well.
    steps = np.zeros(inside.shape + (8,), bool)
    s = np.floor((h - 0.08) / 0.05).astype(int)
    keep = (s >= 0) & (s < 8)
    steps[k[keep, 0], k[keep, 1], s[keep]] = True
    around = steps.copy()
    for axis in (0, 1):
        for by in (-2, -1, 1, 2):
            around |= np.roll(steps, by, axis)
    # The back begins at the seat. A wall or a cupboard stands a little away from it.
    begins = steps[:, :, :2].any(2) & _spread(inside, ATTACHED)
    wide = _spread(inside, 6)
    back = wide & steps.any(2) & (around.sum(2) >= 3) & _spread(begins, 10) & around[:, :, 4:].any(2)
    # A table beside the seat is not its back, and a wall is not one either. A back can go through a table, and then it is higher.
    a0 = np.maximum(start, 0)
    beside = tables[a0[0]:start[0] + inside.shape[0], a0[1]:start[1] + inside.shape[1]] - z
    table = np.zeros(inside.shape)
    table[a0[0] - start[0]:, a0[1] - start[1]:][:beside.shape[0], :beside.shape[1]] = np.where((beside > 0.1) & (beside < tall), beside, 0)
    highest = np.zeros(inside.shape)
    np.maximum.at(highest, tuple(k.T), h)
    back &= (~_spread(table > 0, 2) | (highest > max(table.max(), 0.1) + 0.25)) & (highest < tall)
    if back.sum() < 4:
        return None
    where = base + (np.argwhere(back) + start + 0.5) * CELL
    d = xy.mean(0) - where.mean(0)
    if np.linalg.norm(d) < 0.15:
        # The arms of an armchair can be as high as its back, so look for the one side that is open.
        r, free = where @ m.T, []
        for i in (0, 1):
            for sign, edge in ((-1, a[i]), (1, b[i])):
                beside = r[abs(r[:, i] - edge) < 0.2][:, 1 - i]
                # Without the corners, which belong to the other sides.
                beside = beside[(beside > a[1 - i] + 0.1) & (beside < b[1 - i] - 0.1)]
                if len(np.unique(np.floor(beside / CELL))) * CELL < 0.45 * (size[1 - i] - 0.2):
                    free.append(m[i] * sign)
        if len(free) != 1:
            return None
        d = free[0]
    along = m @ d
    turn = np.degrees(np.arctan2(*np.sort(abs(along))))
    if size.max() > 1.25 * size.min() or turn < 20:
        i = int(np.argmax(abs(along)))
        across = int(np.argmin(size))
        if size.max() > 1.5 * size.min() and abs(along[across]) > 0.08:
            i = across  # a bench can have a wall at its end as well
        front = m[i] * np.sign(along[i])
    else:
        front = d / np.linalg.norm(d)
    side = np.array([-front[1], front[0]])
    t, u = xy @ side, xy @ front
    # Behind a seat, the back is in the middle. Behind a box, there can be another box anywhere.
    behind = where[(where @ front < u.mean())] @ side
    width = np.ptp(t) + CELL
    if not len(behind) or len(np.unique(np.floor(behind / CELL))) * CELL < 0.4 * width or abs((behind.min() + behind.max() - t.min() - t.max()) / 2) > 0.12 * width:
        return None
    at = front * (u.min() + u.max()) / 2 + side * (t.min() + t.max()) / 2
    return Seat((*at, z), front, np.ptp(t) + CELL, np.ptp(u) + CELL, z - float(floor(np.array([[*at, z]]))[0]), where)


class _Face:
    """The triangles of one thing in the world."""

    def __init__(self, place, thing):
        self.thing, self.name = thing, getattr(thing, 'copy_name', thing.name)
        self.tri = np.vstack([thing.world(p.v)[p.t] for p in thing.parts])
        self.low, self.high = self.tri.reshape(-1, 3).min(0), self.tri.reshape(-1, 3).max(0)
        from_game = thing not in place.new or hasattr(thing, 'copy_name')
        self.alone = from_game and (self.high - self.low).max() < 3.2  # one piece of furniture, which stands on the floor


def _floors(place, faces):
    """The heights of the floors: near each goal, the height with the largest area."""
    tri = np.vstack([f.tri for f in faces])
    n, area = _normals(tri)
    z, area = tri.mean(1)[n[:, 2] > 0.98, 2], area[n[:, 2] > 0.98]
    out = set()
    for goal in place.goals.values():
        near = (z > goal[2] - 1.15) & (z < goal[2] + 0.15)
        if near.any():
            bins = np.round(z[near] / 0.05).astype(int)
            out.add(float(np.bincount(bins - bins.min(), area[near]).argmax() + bins.min()) * 0.05)
    return np.array(sorted(out) or [place.building.position[2]])


class Room:
    """Everything in a place that a seat can look at."""

    def __init__(self, place):
        self.place = place
        self.faces = [_Face(place, t) for t in place.room if t.parts and t not in place.doors]
        self.levels = _floors(place, self.faces)
        self.floor = lambda q: self.levels[np.clip(np.searchsorted(self.levels, q[:, 2] - LOW) - 1, 0, None)]
        self.seats = [(f, s) for f in self.faces if not NO_SEAT.search(f.name)
                      for s in find(f.tri, self._under(f), ALONE if f.alone else TOP)]
        self.tables = self._tables() if self.seats else []

    def _under(self, face):
        if face.alone:
            return lambda q: np.full(len(q), face.low[2])
        return self.floor

    def _tables(self):
        """The cells (x, y, z) of every flat top at the height of a table. Things on it can cut it into pieces."""
        out = []
        for level in self.levels:
            flat = []
            for f in self.faces:
                n, _ = _normals(f.tri)
                z = f.tri[:, :, 2]
                flat.append(f.tri[(n[:, 2] > 0.95) & (z.min(1) > level + TABLE[0]) & (z.max(1) < level + TABLE[1])])
            q = _points(np.vstack(flat))
            if not len(q):
                continue
            base = q[:, :2].min(0) - 2 * CELL
            grid = _grid(q, base)
            solid = ~np.isnan(grid)
            broad = _spread(~_spread(~solid, 3), 3) & solid  # without narrow things such as rails and the tops of backs
            grid[~broad] = np.nan
            for g in _patches(grid):
                if len(g) * CELL * CELL >= TABLE_AREA:
                    out.append(np.column_stack([base + (g + 0.5) * CELL, grid[g[:, 0], g[:, 1]]]))
        return out

    def around(self, seat, face, away=1.0):
        """Points on everything around a seat, from just below it to the height of a table, without the seat itself.
        face: the thing with the seat."""
        beside = np.array([1, 1, 0]) * (seat.width / 2 + away)
        low, high = seat.at - beside - (0, 0, 0.25), seat.at + beside + (0, 0, 0.7)
        others = [f.tri for f in self.faces if not (f is face and f.alone) and (f.high > low).all() and (f.low < high).all()]
        q = _points(_part_in(np.vstack(others), low, high), 0.04) if others else np.zeros((0, 3))
        own = seat.away(q) < 0.05
        if not face.alone and len(seat.back) and len(q):
            own |= _near_cells(q[:, :2], seat.back, 0.05)
        return q[~own]

    def filled(self, points, seat, start, end, bottom, top, half=0.15):
        """How much of a box before a seat has something in it, seen from the seat. start and end: metres ahead of the middle."""
        q = seat.seen(points)
        ok = (abs(q[:, 0]) < half) & (q[:, 1] > start) & (q[:, 1] < end) & (points[:, 2] > bottom) & (points[:, 2] < top)
        k = np.column_stack([(q[ok, 0] + half) / 0.05, (points[ok, 2] - bottom) / 0.05]).astype(int)
        return len(np.unique(k, axis=0)) / max(round(2 * half / 0.05) * max(round((top - bottom) / 0.05), 1), 1)


def _near_cells(points, others, size):
    """Which points in a plane are in the same square cell as one of the others, or in a cell beside it."""
    low = np.minimum(points.min(0), others.min(0)) - 2 * size
    a, b = (np.floor((v - low) / size).astype(int) for v in (points, others))
    cells = np.zeros(np.maximum(a.max(0), b.max(0)) + 2, bool)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            cells[b[:, 0] + i, b[:, 1] + j] = True
    return cells[a[:, 0], a[:, 1]]


def _angle(a, b):
    return math.degrees(math.acos(np.clip(a @ b / max(np.linalg.norm(a) * np.linalg.norm(b), 1e-9), -1, 1)))


def _toward(seat, cells):
    """The direction from a seat to a table. A long bench can have its table before any part of it."""
    q = seat.seen(cells)
    beyond = max(seat.width / 2 - 0.25, 0)
    q[:, 0] = np.sign(q[:, 0]) * np.maximum(abs(q[:, 0]) - beyond, 0)
    q = q[np.linalg.norm(q, axis=1) < max(np.linalg.norm(q, axis=1).min() + 0.35, 0.7)]
    return q.mean(0)


def _at_table(room, seat, face):
    """What is wrong with a seat at a table: None without a table, '' when all is well."""
    if ARMCHAIR < seat.width < BENCH:
        return None
    near, before, open_ones = None, [], []
    for cells in room.tables:
        z = float(np.median(cells[:, 2]))
        if not 0.1 < z - seat.at[2] < 0.75:
            continue
        cells = cells[(abs(cells[:, :2] - seat.at[:2]) < seat.width / 2 + 1.5).all(1)]
        if not len(cells) or seat.away(cells).min() > REACH:
            continue
        if near is None:
            near = room.around(seat, face)
        to = _toward(seat, cells)
        angle = _angle(to, np.array([0.0, 1.0]))
        look = Seat(seat.at, (seat.side * to[0] + seat.front * to[1]) / max(np.linalg.norm(to), 1e-6), seat.width, seat.depth, seat.height)
        q = look.seen(cells)
        edge = q[abs(q[:, 0]) < 0.15][:, 1]
        edge = max(edge.min(), 0.0) if len(edge) else 0.0
        if room.filled(near, look, edge - 0.05, edge + 0.3, seat.at[2] - 0.2, seat.at[2] + 0.05, half=0.3) < 0.5:
            open_ones.append(angle)
        elif angle > TURNED:
            continue  # a chair can stand beside a cupboard or a closed counter
        if angle <= TURNED:
            before.append((angle not in open_ones, angle, cells))
    # People sit at a table where their knees fit. Only without one, a box or a counter before the seat counts.
    if open_ones and min(open_ones) > TURNED:
        # A sofa can have a table at its end or behind it.
        return 'is turned %d degrees away from its table' % round(min(open_ones)) if seat.width < BENCH else None
    if not before:
        return None
    closed, _, cells = min(before, key=lambda b: b[:2])
    q = seat.seen(cells)
    edge = q[abs(q[:, 0]) < min(seat.width / 2, 0.25)][:, 1]
    if len(edge):
        gap = edge.min() - seat.depth / 2
        if gap > GAP:
            return None if closed else 'is %.2f m from its table' % gap
        if gap < 0.1 - seat.depth:
            return 'is under its table'
    if room.filled(near, seat, seat.depth / 2 + KNEES[0], seat.depth / 2 + KNEES[1], seat.at[2] - 0.2, seat.at[2], half=0.3) > 0.5:
        return 'has no room for knees at its table'
    return ''


def _views(room):
    """What people on a seat can look at: the walls, and the furniture. Nobody looks at glass."""
    walls, things = [], []
    for f in room.faces:
        if not getattr(f.thing, 'flags', 0) & 0x4:
            (things if f.alone else walls).append(f.tri)
    b = room.place.building
    walls += [b.world(p.v)[p.t][~np.array([_clear(b.archive, m) for m in p.materials])[p.mat]] for p in b.parts if len(p.materials)]
    return [np.vstack(v) if v else np.zeros((0, 3, 3)) for v in (walls, things)]


@functools.lru_cache(None)
def _clear_texture(archive, texture):
    return txd.see_through(archive, texture)


def _clear(archive, material):
    return material['colour'][3] < 200 or bool(material['texture']) and _clear_texture(archive, material['texture'])


def _hit(tri, eye, direction):
    """Metres from a point to the first face in a direction, at most FREE + 2, or None."""
    reach = FREE + 2
    near = (tri.min(1) < np.maximum(eye, eye + direction * reach) + 0.01).all(1) & (tri.max(1) > np.minimum(eye, eye + direction * reach) - 0.01).all(1)
    tri = tri[near]
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    h = np.cross(direction, e2)
    det = np.einsum('ij,ij->i', e1, h)
    ok = abs(det) > 1e-9
    e1, e2, h, s, f = e1[ok], e2[ok], h[ok], eye - tri[ok, 0], 1 / det[ok]
    u, q = f * np.einsum('ij,ij->i', s, h), np.cross(s, e1)
    v, t = f * (q @ direction), f * np.einsum('ij,ij->i', e2, q)
    t = t[(u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)]
    return float(t.min()) if len(t) else None


def _at_wall(room, seat, views):
    """Metres from the front edge of a seat to what blocks the view of a person on it, or None when there is something to look at.

    Nothing may be closer than VIEW, and a bare wall not closer than FREE. A mirror, or a table before the wall, is something to look at.
    A window is one when a person who sits can look through it."""
    for name, corners, _ in room.place.mirrors:
        if np.linalg.norm(corners.mean(0) - seat.at) < FREE + 1.5:
            return None
    ahead = np.array([*seat.front, 1e-4])
    # On a bench, somebody sits at every place.
    middles = [0.0] if seat.width < BENCH else np.linspace(-1, 1, 5) * (seat.width / 2 - 0.3)
    found = []
    for middle in middles:
        rays = []
        for aside in (-0.15, 0.0, 0.15):
            eye = seat.at + (*(seat.side * (middle + aside)), EYES)
            wall, thing = (_hit(tri, eye, ahead) for tri in views)
            first = min((d for d in (wall, thing) if d is not None), default=None)
            limit = VIEW if first is None or first == thing else FREE
            if first is None or first - seat.depth / 2 > limit:
                break
            rays.append(first - seat.depth / 2)
        if len(rays) < 3:
            return None
        found.append(max(rays))
    if max(found) > VIEW:
        for cells in room.tables:
            q = seat.seen(cells)
            if ((abs(q[:, 0]) < seat.width / 2) & (q[:, 1] > 0) & (q[:, 1] < seat.depth / 2 + FREE) & (abs(cells[:, 2] - seat.at[2]) < 0.75)).any():
                return None
    return max(max(found), 0.0)


def _in_row(room, seat, face):
    """Degrees between a seat and the row that it is in, or None. A row has at least two other seats like it that look the same way."""
    row = []
    for f, s in room.seats:
        if s is seat or f.name != face.name or abs(s.width - seat.width) > 0.1 or abs(s.at[2] - seat.at[2]) > 0.1:
            continue
        away = s.at[:2] - seat.at[:2]
        if np.linalg.norm(away) < 2 * (seat.width + 0.25) and abs(away @ s.front) < 0.2:
            row.append(s)
    if len(row) < 2 or any(_angle(s.front, row[0].front) > 15 for s in row):
        return None
    return _angle(row[0].front, seat.front)


def _people(place):
    """(who, point in the world, direction, animation) for people of ours who sit."""
    out = []
    for name, text in re.findall(r'^\[Crowd\.(\w+)\]\n((?:(?!\[).*\n?)*)', place.ini, re.M):
        moves = dict(re.findall(r'^Ped(\d+)Anim=(.*)$', text, re.M))
        for number, line in re.findall(r'^Ped(\d+)=(.*)$', text, re.M):
            v = [float(x) for x in line.split(',')[:5]]
            if SEATED.search(moves.get(number, '')) and 'HAIRCUTS' not in moves[number]:
                out.append(('person %s of [Crowd.%s]' % (number, name), np.array(v[1:4]), v[4]))
    if place.home:
        for name, s in place.home.spots.items():
            if s['action'] in ('sit', 'at_table', 'eat', 'lounge'):
                out.append(('the spot %s' % name, s['at'], s['heading']))
    return [(who, at, np.array([-math.sin(math.radians(h)), math.cos(math.radians(h))])) for who, at, h in out]


def _workers(place):
    """Points in the world where people work: the sellers of the zones, or else the goals behind counters."""
    people = [np.array([float(x) for x in line.split(',')[1:4]]) for line in re.findall(r'^Clerk=(.*)$', place.ini, re.M)]
    for section in re.split(r'(?m)^(?=\[)', place.ini):
        turn, anchor = re.search(r'(?m)^Rotation=([-\d.]+)', section), re.search(r'(?m)^Anchor=(.*)$', section)
        if not turn or not anchor:
            continue
        a, q = math.radians(float(turn[1])), [float(x) for x in anchor[1].split(',')]
        rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
        for line in re.findall(r'(?m)^Preview\d+=(.*)$', section):
            people.append((np.array([float(x) for x in line.split(',')[1:4]]) - q[:3]) @ rows + q[3:6])
    return people, [np.asarray(g, float) for name, g in place.goals.items() if WORKER.search(name) and 'door' not in name]


def _together(tri, away=0.12):
    """Groups of triangles that are close to each other, for example one for each till in a merged model."""
    low, high = tri.min(1) - away / 2, tri.max(1) + away / 2
    left, groups = np.ones(len(tri), bool), []
    while left.any():
        group = np.zeros(len(tri), bool)
        group[np.argmax(left)] = True
        while True:
            a, b = low[group].min(0), high[group].max(0)
            more = left & (low < b).all(1) & (high > a).all(1)
            if (more == group).all():
                break
            group = more
        left &= ~group
        groups.append(tri[group])
    return groups


def key_side(thing):
    """[(what, point, direction)] in the world: where the keys of a till and the screens of computers look."""
    out = []
    for what, texture in (('till', KEYS), ('screen', SCREEN)):
        found = []
        for p in thing.parts:
            for i, m in enumerate(p.materials):
                t = p.t[p.mat == i]
                name = m['texture'].lower()
                glass = what == 'screen' and name == SCREEN_GLASS and any(SCREEN.search(o['texture'].lower()) for q in thing.parts for o in q.materials)
                if len(t) and (glass or texture.search(name)):
                    if what == 'screen' and not glass:
                        u, v = (p.uv[t].mean(1) % 1).T
                        t = t[(u < GLASS[0]) & (v > GLASS[1])]
                    found.append(thing.world(p.v)[t])
        for tri in _together(np.vstack(found)) if sum(map(len, found)) else []:
            n, area = _normals(tri)
            # The keys are on a slope towards the person. A screen is upright.
            use = (n[:, 2] > 0.15) & (n[:, 2] < 0.97) if what == 'till' else abs(n[:, 2]) < 0.6
            d = (n[use] * area[use][:, None]).sum(0)[:2]
            if np.linalg.norm(d) > (0.06 if what == 'till' else 0.2) * area[use].sum() > 0:
                out.append((what, tri.reshape(-1, 3).mean(0), d / np.linalg.norm(d)))
    return out


def _tills(room):
    out = []
    place = room.place
    people, goals = _workers(place)
    for f in room.faces:
        for what, at, front in key_side(f.thing):
            near = lambda points: [q for q in points if np.linalg.norm((q - at)[:2]) < NEAR_TILL and abs(q[2] - at[2]) < 2]
            chairs = [s.at for _, s in room.seats if np.linalg.norm((s.at - at)[:2]) < 1.3 and abs(s.at[2] - at[2]) < 1] if what == 'screen' else []
            workers = near(chairs) or near(people) or near(goals)
            if not workers:
                eye = Seat(at, front, 0.3, 0.3, 1.0)
                blocked = _at_wall(room, eye, _views(room))
                if blocked is not None and blocked <= VIEW:
                    out.append(('%s %s' % (what, f.name), at, 'nobody can stand before it, because a wall is %.1f m away' % blocked))
                continue
            angle = min(_angle((q - at)[:2], front) for q in workers)
            if angle > 75:
                out.append(('%s %s' % (what, f.name), at, 'its %s look %d degrees away from the person who works there' % (
                    'keys' if what == 'till' else 'glass side', round(angle))))
    return out


def problems(place):
    """[(what, point in the world, what is wrong)]"""
    room = Room(place)
    out, views = [], None
    for face, seat in room.seats:
        wrong = _at_table(room, seat, face)
        if wrong is None:
            views = _views(room) if views is None else views
            row, wall = _in_row(room, seat, face), _at_wall(room, seat, views)
            if row is not None and row > TURNED:
                wrong = 'is turned %d degrees against its row' % round(row)
            elif wall is not None:
                wrong = 'looks at a wall %.1f m before it' % wall
        if wrong:
            out.append((face.name, seat.at, wrong))
    for who, at, look in _people(place):
        near = [(float(s.away(at[None])[0]), f, s) for f, s in room.seats if -0.4 < at[2] - s.at[2] < 1.1]
        if near:
            away, face, seat = min(near, key=lambda n: n[0])
            angle = _angle(look, seat.front)
            if away < 0.3 and angle > TURNED:
                out.append((face.name, seat.at, 'is turned %d degrees away from where %s looks' % (round(angle), who)))
    return out + _tills(room)


def check(place):
    """Problems in words. The positions are in the frame of the building, as in the place files."""
    return ['seats: %s at (%.2f, %.2f) %s' % (name, *place.building.local(at)[:2], wrong) for name, at, wrong in problems(place)]


def model_seats(number):
    """The seats of a model of the game, in its own coordinates."""
    import scene
    t = scene.Thing(*assets.models()[number][:2], (0, 0, 0), number=number)
    if not t.parts:
        return []
    tri = np.vstack([p.v[p.t] for p in t.parts])
    low = tri[..., 2].min()
    return find(tri, lambda q: np.full(len(q), low), ALONE)


def side_name(direction):
    """The side of a model, like '+x', that is closest to a direction."""
    i = int(np.argmax(abs(np.asarray(direction))))
    return '-+'[int(direction[i] > 0)] + 'xy'[i]


def model_fronts(number):
    """{'seat' or 'till' or 'screen': the side of a model of the game that is its front, like '-x'}. Not for a model with seats on two sides."""
    import scene
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), number=number)
    out = {what: side_name(direction) for what, _, direction in key_side(thing)}
    sides = {side_name(s.front) for s in model_seats(number)} if thing.parts and not NO_SEAT.search(name) else set()
    if len(sides) == 1:
        out['seat'] = sides.pop()
    return out


if __name__ == '__main__':
    for number in map(int, sys.argv[1:]):
        fronts = ', '.join('the front of the %s is at %s' % f for f in model_fronts(number).items())
        print('%d %s: %s' % (number, assets.models()[number][0], fronts or 'no front, or more than one'))
