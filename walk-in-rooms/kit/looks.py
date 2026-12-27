"""Checks for the mistakes that people see at once in a picture. Every function returns a list of problems.

Each line starts with the name of its check, for Place.explain."""
import copy
import math
import re

import numpy as np

import scene
import txd
from checks import CELL, Space, _hits, outer_end

def _frame(o, point):
    """A world point in the frame of an opening, which can have another direction than the building."""
    return (np.asarray(point) - o['origin']) @ o['rows'].T


class _Visible:
    """The visible faces of a thing, for Space, which asks for solid ones."""

    def __init__(self, thing):
        self.tri = np.vstack([thing.world(p.v)[p.t] for p in thing.parts if len(p.t)] or [np.zeros((0, 3, 3))])

    def solid(self):
        return self.tri


class Inside:
    """The cells between the walls of the room, found by filling the plan of the room from a goal. The openings count as walls."""

    def __init__(self, place, doors):
        self.low, self.high = place.box(1.5)
        self.low[2] -= 1.5
        self.solid = Space([t for t in place.things() if t.name not in doors], self.low, self.high)
        self.leaks = None
        # Goals behind a back door are outside, without a roof above them.
        roof = place.original.solid()
        goals = [self.solid.floor(g) for g in place.goals.values() if _hits(roof, g, (0, 0, 1))]
        goals = [g for g in goals if g is not None]
        self.cells = np.zeros(self.solid.shape[:2], bool)
        self.floor = int(np.median([g[2] for g in goals])) if goals else 15
        i, j = np.meshgrid(*(np.arange(n) + 0.5 for n in self.solid.shape[:2]), indexing='ij')
        self.points = np.stack([i, j, np.full_like(i, self.floor + 5)], -1) * CELL + self.low
        self.openings = np.zeros_like(self.cells)
        for o in place.openings:
            self.openings |= self.within(o, 0.05)
        wall = self.solid.full[:, :, self.floor + 9:self.floor + 16].any(2)
        free = ~(wall | self.openings)
        stack = [g[:2] for g in goals if free[g[:2]]]
        while stack:
            a, b = stack.pop()
            if self.cells[a, b] or not free[a, b]:
                continue
            self.cells[a, b] = True
            if not (0 < a < free.shape[0] - 1 and 0 < b < free.shape[1] - 1):
                self.leaks = self.points[a, b]
                continue
            stack += [(a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)]

    def within(self, o, margin, outwards=0.0, outer=None):
        """The points of the plan in an opening, and `outwards` metres before its outer end, which is at `outer` along its axis."""
        q = _frame(o, self.points)
        low, high, axis = np.array(o['low'], float), np.array(o['high'], float), o['axis']
        if outwards:
            if outer == max(low[axis], high[axis]):
                high[axis] = outer + outwards
            else:
                low[axis] = outer - outwards
        return ((q[..., :2] > low[:2] - margin) & (q[..., :2] < high[:2] + margin)).all(-1)

    def groups(self, cells, least):
        """Connected groups of at least this many cells: (number of cells, middle in the world)."""
        left, out = cells.copy(), []
        for start in zip(*np.nonzero(cells)):
            stack, group = [start], []
            while stack:
                a, b = stack.pop()
                if 0 <= a < left.shape[0] and 0 <= b < left.shape[1] and left[a, b]:
                    left[a, b] = False
                    group.append((a, b))
                    stack += [(a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)]
            if len(group) >= least:
                x = np.array(group)
                out.append((len(group), self.points[x[:, 0], x[:, 1]].mean(0).round(1)[:2]))
        return out


def _levels(place):
    """The heights of the floors, from the goals. Goals on a step or a stage belong to the floor below."""
    heights = sorted(float(g[2]) for g in place.goals.values())
    return [h for i, h in enumerate(heights) if i == 0 or h - heights[i - 1] > 1.8]


def _one_floor(place, bottom, top):
    """The place as someone sees it who looks only at the floor between two heights in the world."""
    out = copy.copy(place)
    out.goals = {n: g for n, g in place.goals.items() if bottom <= g[2] < top}
    out.openings = [o for o in place.openings if bottom - 0.5 < o['low'][2] + o['origin'][2] < top - 0.5]
    height = {id(t): t.world(np.vstack([p.v for p in t.parts]))[:, 2] for t in place.room if t.parts}
    out.room = [t for t in place.room if id(t) in height and height[id(t)].max() > bottom + 0.1 and height[id(t)].min() < top - 0.3]
    return out


def on_each_floor(place, doors):
    """The checks that look at one plan, for each floor of the place."""
    levels, out = _levels(place), []
    for i, level in enumerate(levels):
        bottom, top = level - 0.6 if i else -1e9, levels[i + 1] - 0.6 if i + 1 < len(levels) else 1e9
        one = _one_floor(place, bottom, top) if len(levels) > 1 else place
        # People see the other floors through the opening of a stair, so the checks that look around get the whole place.
        seen = copy.copy(place)
        seen.goals = one.goals
        found = plan(one, doors) + slits_inside(seen, doors) + backwards(one, doors) + one_sided(seen, doors) + clipping(one, doors)
        out += found if len(levels) == 1 else ['%s (floor %d)' % (problem, i + 1) for problem in found]
    return out


def _beside(place, points, a, b, away):
    """Which points are at most `away` metres from the straight line between two local points, seen from above."""
    a, b = place.world(a)[0][:2], place.world(b)[0][:2]
    t = np.clip((points[..., :2] - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(points[..., :2] - a - t[..., None] * (b - a), axis=-1) < away


def _is_window(place, o, ground, doors):
    """Whether an opening that begins close to the floor is a window: it has a sill of 0.15 m or more, and solid glass over its whole width."""
    low, high, axis = np.minimum(o['low'], o['high']).astype(float), np.maximum(o['low'], o['high']).astype(float), o['axis']
    if low[2] + o['origin'][2] < ground + 0.15:
        return False
    solid = [t.solid() for t in place.room if t.name not in doors and len(t.solid())]
    through = np.zeros(3)
    through[axis] = 1
    for part in (0.15, 0.5, 0.85):
        for up in (0.2, 0.5):
            q = low + (high - low) * part
            q[axis], q[2] = low[axis] - 0.1, low[2] + (high[2] - low[2]) * up
            if not any(_hits(tri, q @ o['rows'] + o['origin'], through @ o['rows'], high[axis] - low[axis] + 0.2) for tri in solid):
                return False
    return True


def _clusters(cells, near=4):
    """The cells in groups, as (rows, columns). Cells that are at most `near` cells apart are in the same group."""
    left = set(zip(*(x.tolist() for x in np.nonzero(cells))))
    steps = [(i, j) for i in range(-near, near + 1) for j in range(-near, near + 1)]
    while left:
        stack = [left.pop()]
        group = []
        while stack:
            a, b = stack.pop()
            group.append((a, b))
            for i, j in steps:
                if (a + i, b + j) in left:
                    left.remove((a + i, b + j))
                    stack.append((a + i, b + j))
        x = np.array(group)
        yield x[:, 0], x[:, 1]


def plan(place, doors):
    """Holes in the floor, things that people walk through, and things from outside that stand in the room."""
    r, out = Inside(place, doors), []
    if r.leaks is not None:
        return ['closed: the room has no wall somewhere near %s, or an opening there is not in p.opening' % r.leaks.round(1)[:2]]
    f, near = r.floor, slice(max(r.floor - 8, 0), r.floor + 14)
    for foot, top, width, _ in getattr(place, 'stairs', []):  # the opening above a stair
        if place.world(top)[0][2] < r.low[2] + f * CELL + 0.5:
            r.cells &= ~_beside(place, r.points, foot, top, width / 2 + 0.15)
    seen = Space([_Visible(t) for t in place.things() if t.name not in doors], r.low, r.high).full[:, :, near].any(2)
    for n, at in r.groups(r.cells & ~seen, 3):
        out.append('floor: a hole of %.2f m2 without a visible floor at %s' % (n * CELL ** 2, at))
    for n, at in r.groups(r.cells & ~r.solid.full[:, :, near].any(2), 3):
        out.append('floor: people fall through a hole of %.2f m2 at %s' % (n * CELL ** 2, at))
    middle = r.points[r.cells].mean(0) if r.cells.any() else (r.low + r.high) / 2
    ground = r.low[2] + f * CELL
    for o in place.openings:
        if o['low'][2] + o['origin'][2] < ground + 0.4 and not _is_window(place, o, ground, doors):
            for n, at in r.groups(r.within(o, -0.08, 0.5, outer_end(place, o)) & ~seen, 2):
                out.append('sill: no floor or ground is visible in or before the door opening at %s' % at)
    # What is within 0.2 m of something solid cannot be walked through.
    solid = r.solid.full
    for axis in range(3):
        solid = solid | np.roll(solid, 1, axis) | np.roll(solid, -1, axis) | np.roll(solid, 2, axis) | np.roll(solid, -2, axis)
    band = slice(f + 4, f + 13)
    for t in place.room:
        if t.name in doors:
            continue
        soft = (Space([_Visible(t)], r.low, r.high).full & ~solid)[:, :, band]
        soft &= r.cells[:, :, None]
        # A model can have many small pieces in all rooms, so each group of pieces counts for itself.
        for a, b in _clusters(soft.any(2)):
            size = np.ptp(a) + 1, np.ptp(b) + 1
            if soft[a, b].sum() > 25 and max(size) >= 5:
                out.append('solid: people walk through %s, %.1f x %.1f m, near %s' % (
                    t.name, size[0] * CELL, size[1] * CELL, r.points[a, b].mean(0).round(1)[:2]))
    for t in place.context:
        if t is place.building or t.name in doors:
            continue
        v = _Visible(t).tri.reshape(-1, 3)
        if not len(v) or (v.max(0) < r.low).any() or (v.min(0) > r.high).any():
            continue
        n = int((Space([_Visible(t)], r.low, r.high).full[:, :, f + 2:f + 20].any(2) & r.cells).sum())
        if n > 2:
            out.append('outside: %s from outside is in the room, over %.2f m2' % (t.name, n * CELL ** 2))
    return out


def _turn(thing, part):
    """For each face: its area, and whether its texture reads normally (-1) or mirrored (1) from its front."""
    v, uv = thing.world(part.v)[part.t], part.uv[part.t]
    area = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) / 2
    a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    return area, np.sign(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])


def mirrored(place):
    """Signs and papers must be readable from their front."""
    out, reference = [], {}
    for p in place.original.parts:
        area, turn = _turn(place.original, p)
        for m, material in enumerate(p.materials):
            ours = (p.mat == m) & (area > 0.02)
            reference.setdefault(material['texture'], []).append((area[ours & (turn < 0)].sum(), area[ours & (turn > 0)].sum()))
    for t in {id(t): t for t in place.new + list(place.changed.values())}.values():
        for p in t.parts:
            area, turn = _turn(t, p)
            for m, material in enumerate(p.materials):
                name, ours = material['texture'], (p.mat == m) & (area > 0.005)
                normal, wrong = area[ours & (turn < 0)].sum(), area[ours & (turn > 0)].sum()
                if name in place.signs:
                    if wrong > 0.005:
                        out.append('mirrored: %s on %s reads mirrored from its front' % (name, t.name))
                elif name in reference and t.name != place.original.name:
                    a, b = np.sum(reference[name], 0)
                    if a > 20 * b and wrong > normal and wrong > 0.05:
                        out.append('mirrored: %s on %s is mirrored compared with the outside of the building' % (name, t.name))
    return out


def unfinished(place):
    """Large plain faces without a texture, and one texture for both floor and ceiling. A room of the game with the same
    texture on both keeps it."""
    out, up, down = [], {}, {}
    low, high = place.box()
    for t in place.new:
        for p in t.parts:
            v = t.world(p.v)[p.t]
            n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]) / 2
            area = np.linalg.norm(n, axis=1)
            for m, material in enumerate(p.materials):
                ours = p.mat == m
                if not material['texture'] and area[ours].sum() > 0.5 and material['colour'][3] > 200:
                    out.append('plain: %s has %.1f m2 without a texture' % (t.name, area[ours].sum()))
                if t.archive != place.archive:
                    continue
                for side, where in ((1, up), (-1, down)):
                    # Only the floor and the ceiling themselves, and not the tops and bottoms of furniture.
                    height = v[:, :, 2].mean(1)
                    level = height < low[2] + 0.4 if side > 0 else height > high[2] - 0.6
                    flat = ours & (side * n[:, 2] > 0.95 * area) & (area > 0) & level
                    where[material['texture']] = where.get(material['texture'], 0) + area[flat].sum()
    for name in up:
        if name and up[name] > 5 and down.get(name, 0) > 5:
            out.append('plain: the floor and the ceiling both have the texture %s' % name)
    return out


def painted_windows(place, doors):
    """Windows of the building that still have opaque painted glass, next to the room."""
    out, found = [], {}
    low, high = place.box(0.8)
    b = place.building
    for p in b.parts:
        v = b.world(p.v)[p.t]
        n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]) / 2
        area, middle = np.linalg.norm(n, axis=1), v.mean(1)
        here = (abs(n[:, 2]) < 0.3 * area) & ((middle > low) & (middle < high)).all(1)
        for m, material in enumerate(p.materials):
            name, ours = material['texture'] or '', here & (p.mat == m)
            if not re.search(r'win|glass|glaz', name) or area[ours].sum() < 0.3:
                continue
            image = txd.image(b.archive, name)
            if material['colour'][3] > 220 and (image is None or image.shape[2] < 4 or image[..., 3].mean() > 200):
                found[name] = (found.get(name, (0, 0))[0] + area[ours].sum(), middle[ours].mean(0).round(1))
    for name, (size, at) in found.items():
        out.append('window: %s is still painted glass, %.1f m2 near %s. Make it real, or explain it' % (name, size, at))
    return out


def game_points(place):
    """Pickups, cameras and other points of the scripts of the game inside the building, which the room could block or remove."""
    import contents
    solid, out = place.original.solid(), []
    low, high = solid.reshape(-1, 3).min(0), solid.reshape(-1, 3).max(0)
    room_low, room_high = place.box(0.3)
    for name, what, x, y, z in contents.all_points():
        p = np.array([x, y, z])
        if what == 'map icon' or (p < np.maximum(low, room_low) - (0, 0, 1)).any() or (p > np.minimum(high, room_high)).any() or any(np.linalg.norm(p - c) < 0.5 for c in place.cameras):
            continue
        eye = np.array([x, y, max(z, low[2]) + 0.6])
        if _hits(solid, eye, (0, 0, 1)) and sum(_hits(solid, eye, d, 12) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))) >= 3:
            out.append('game: %s %s at %.1f, %.1f, %.1f, inside the building' % (name, what, x, y, z))
    return out


def outside_same(place):
    """From outside, the building must be as closed as the original, except through the openings. This finds slits around doors, windows
    and signs, and missing pieces of wall."""
    from concurrent.futures import ThreadPoolExecutor
    jobs, ends = [], {id(o): outer_end(place, o) for o in place.openings}
    for o in place.openings:
        axis, side = o['axis'], 1 - o['axis']
        low, high = np.array(o['low'], float), np.array(o['high'], float)
        out_end = ends[id(o)]
        away = 1 if out_end == max(low[axis], high[axis]) else -1
        target = (low + high) / 2
        target[axis] = out_end
        for aside, up, far in ((-1.6, 1.7, 1.6), (1.6, 1.7, 1.6), (0.1, 0.5, 2.2)):
            eye = target.copy()
            eye[axis] += away * far
            eye[side] += aside
            eye[2] = low[2] + up
            a, b = eye @ o['rows'] + o['origin'], target @ o['rows'] + o['origin']
            near = [_opaque(t) for t in place.context if t is not place.building and len(_Visible(t).tri) and np.linalg.norm(
                np.maximum(0, np.maximum(_Visible(t).tri.reshape(-1, 3).min(0) - b, b - _Visible(t).tri.reshape(-1, 3).max(0)))) < 1.5]
            jobs.append(([place.original] + near, [place.building] + near + [_opaque(t) for t in place.room], a, b, place.openings, ends,
                         [place.building] + near + [_opaque(t) for t in place.doors]))
    found = []
    if jobs:
        with ThreadPoolExecutor(5) as pool:
            found = [x for part in pool.map(_compare, jobs) for x in part]
    out = {}
    for n, at in found:
        key = tuple((at / 0.7).round())
        out[key] = max(out.get(key, (0, None)), (n, tuple(at.round(2).tolist())), key=lambda x: x[0])
    return ['slit: the wall is open near %s, %d pixels in a picture from close by' % (at, n) for n, at in out.values()]


def _opaque(thing):
    """A glass door as a solid one. Looking through it is not a gap in the wall."""
    if not getattr(thing, 'door', None):
        return thing
    new = copy.copy(thing)
    new.parts = [copy.copy(p) for p in thing.parts]
    for p in new.parts:
        p.materials = [dict(m, colour=(*m['colour'][:3], 255)) for m in p.materials]
    return new


def _compare(job):
    before, after, eye, target, openings, ends, outside = job
    size, fov = (480, 300), 80
    d0, d1 = (scene.view(things, eye, target, size, fov)[1] for things in (before, after))
    open_ = (d0 < 30) & (d1 > d0 + 0.25)
    if open_.sum() < 12:
        return []
    # Where a bush or a sign is gone, people see the wall or the ground behind it, and that is not a gap.
    open_ &= scene.view(outside, eye, target, size, fov)[1] > d0 + 1.5
    ys, xs = np.nonzero(open_)
    if len(ys) < 12:
        return []
    forward = (target - eye) / np.linalg.norm(target - eye)
    right = np.cross(forward, (0, 0, 1))
    right /= np.linalg.norm(right)
    above = np.cross(right, forward)
    focal = size[0] / 2 / math.tan(math.radians(fov / 2))
    ray = forward + ((xs + .5 - size[0] / 2) / focal)[:, None] * right + ((size[1] / 2 - ys - .5) / focal)[:, None] * above
    free = np.zeros(len(ray), bool)
    for o in openings:
        axis = o['axis']
        e, r = (eye - o['origin']) @ o['rows'].T, ray @ o['rows'].T
        end = ends[id(o)]
        with np.errstate(divide='ignore', invalid='ignore'):
            t = (end - e[axis]) / r[:, axis]
            hit = e + t[:, None] * r
        through = t > 0
        for other in {0, 1, 2} - {axis}:
            through &= (hit[:, other] > o['low'][other] - 0.05) & (hit[:, other] < o['high'][other] + 0.05)
        free |= through
    if (~free).sum() < 12:
        return []
    at = eye + ray[~free] * d0[ys[~free], xs[~free]][:, None]
    return [(int((~free).sum()), np.median(at, 0))]


# What people walk up to and use, with the side that they use. Many models of the game have their front at -y, but not
# chairs and tills (see seats.py).
MACHINES = {955, 956, 1209, 1302, 1775, 1776, 1977, 2778, 2779, 2872, 2942, 1216, 1346, 1363, 1240, 2229}


def use(place, doors):
    """Machines that nobody can stand in front of, doors that block the way when they are open, and people who do the same thing."""
    r, out = Inside(place, doors), []
    space, start = r.solid, r.solid.floor(place.street)
    if start is None:
        return []
    reached = space.walk(start)
    flat = reached[:, :, max(r.floor - 4, 0):r.floor + 6].any(2)
    cell = lambda q: tuple(((np.asarray(q) - r.low)[:2] / CELL).astype(int))
    ok = lambda c: 0 <= c[0] < flat.shape[0] and 0 <= c[1] < flat.shape[1] and flat[c]
    for t in place.room:
        number = getattr(t, 'copy_of', t.number)
        if number not in MACHINES:
            continue
        v = np.vstack([p.v for p in t.parts])
        front = np.array([(v[:, 0].min() + v[:, 0].max()) / 2, v[:, 1].min(), 0])
        spots = [t.world(front - (0, d, 0)) for d in (0.45, 0.6, 0.75)]
        if not any(ok(cell(q)) for q in spots):
            out.append('use: nobody can stand in front of %s at %s' % (t.name, t.position.round(1)[:2].tolist()))
    goals = [g for g in (space.floor(g) for g in place.goals.values()) if g is not None and reached[g]]
    middle = (r.low + r.high) / 2
    for t in place.things():
        if t.name not in doors or t in place.swapped or (abs(t.position - middle) > (r.high - r.low) / 2).any():
            continue
        v = np.vstack([p.v for p in t.parts])
        long = v[np.argmax(abs(v[:, 0]))][0]  # the hinge is at the origin of the model
        for turn in (1, -1):
            open_ = Space.__new__(Space)
            open_.__dict__.update(space.__dict__)
            open_.full = space.full.copy()
            for s in np.arange(0.15, abs(long), 0.05):
                q = t.world((0, turn * s, 0))
                i, j = cell(q)
                if not (0 <= i < flat.shape[0] and 0 <= j < flat.shape[1]):
                    break
                if space.full[i, j, r.floor + 6:r.floor + 14].any():
                    break  # the door stops at a wall or at furniture
                open_.full[i, j, r.floor + 3:r.floor + 18] = True
            else:
                s = abs(long)
            open_._stand()
            now = open_.walk(start)
            lost = [n for n, g in place.goals.items() if (c := space.floor(g)) is not None and reached[c] and not _near(now, c)]
            # A door that closes off its own room when it is open is a mistake too.
            if lost:
                out.append('use: with %s at %s open to one side, nobody can get to %s' % (t.name, t.position.round(1)[:2].tolist(), ', '.join(lost)))
    for name, lines in re.findall(r'^\[Crowd\.(\w+)\]\n((?:(?!\[).*\n?)*)', place.ini, re.M):
        moves = re.findall(r'^Ped\d+Anim=(.+)$', lines, re.M)
        for m in sorted({m for m in moves if moves.count(m) > 1}):
            out.append('use: %d people of %s do the same animation, %s' % (moves.count(m), name, m))
    return out


def _near(reached, c):
    i, j, k = c
    return reached[max(i - 4, 0):i + 5, max(j - 4, 0):j + 5, max(k - 4, 0):k + 5].any()


def slits_inside(place, doors):
    """Thin gaps between walls, seen from many places where people stand."""
    from concurrent.futures import ThreadPoolExecutor
    r = Inside(place, doors)
    where = np.argwhere(r.cells & r.solid.stand[:, :, max(r.floor - 3, 0):r.floor + 5].any(2))
    if not len(where):
        return []
    eyes = []
    for a, b in where[np.random.default_rng(1).permutation(len(where))]:
        if all((a - x) ** 2 + (b - y) ** 2 > (1.7 / CELL) ** 2 for x, y in eyes):
            eyes.append((a, b))
    eyes = [np.array([*r.points[a, b, :2], r.low[2] + r.floor * CELL + 1.5]) for a, b in eyes[:24]]
    things = [place.building] + place.room
    out = {}
    with ThreadPoolExecutor(5) as pool:
        for part in pool.map(_thin, [(things, e, place.openings) for e in eyes]):
            for n, at in part:
                key = tuple((at / 0.8).round())
                out[key] = max(out.get(key, (0, None)), (n, tuple(at.round(2).tolist())), key=lambda x: x[0])
    return ['gap: one sees outside through a gap near %s, %d pixels' % (at, n) for n, at in out.values()]


def _thin(job):
    things, eye, openings = job
    size, fov, out = (480, 300), 75, []
    focal = size[0] / 2 / math.tan(math.radians(fov / 2))
    # Straight ahead, up at the ceiling and down at the floor.
    for angle, tilt in [(a, 0.0) for a in range(0, 360, 60)] + [(a + 30, t) for a in range(0, 360, 90) for t in (0.85, -0.85)]:
        a = math.radians(angle)
        forward = np.array([math.cos(a), math.sin(a), tilt])
        forward /= np.linalg.norm(forward)
        depth = scene.view(things, eye, eye + forward, size, fov)[1]
        sky = depth > 1e8
        ys, xs = np.nonzero(sky)
        if not len(ys):
            continue
        right = np.cross(forward, (0, 0, 1))
        right /= np.linalg.norm(right)
        above = np.cross(right, forward)
        ray = forward + ((xs + .5 - size[0] / 2) / focal)[:, None] * right + ((size[1] / 2 - ys - .5) / focal)[:, None] * above
        free = np.zeros(len(ray), bool)
        for o in openings:
            axis = o['axis']
            e, d = _frame(o, eye), ray @ o['rows'].T
            for end in (o['low'][axis], o['high'][axis]):
                with np.errstate(divide='ignore', invalid='ignore'):
                    t = (end - e[axis]) / d[:, axis]
                    hit = e + t[:, None] * d
                through = t > 0
                for other in {0, 1, 2} - {axis}:
                    through &= (hit[:, other] > o['low'][other] - 0.04) & (hit[:, other] < o['high'][other] + 0.04)
                free |= through
        ys, xs, ray = ys[~free], xs[~free], ray[~free]
        # A line of at least 10 pixels in any direction, and not single pixels where two triangles meet.
        group = _largest(xs, ys)
        for _ in (0,):
            if len(group) >= 10:
                picked = group
                k = picked[len(picked) // 2]
                y, x = int(ys[k]), int(xs[k])
                around = depth[max(y - 6, 0):y + 7, max(x - 6, 0):x + 7]
                d = around[around < 1e8]
                direction = ray[k]
                out.append((len(picked), eye + direction * (np.median(d) if len(d) else 5)))
                break
    return out


# Things with a front, for models that are too rare in the rooms of the game to learn from. These have their back at +y.
# Chairs and tills do not, so seats.py checks them.
FRONT = re.compile(r'sink|toilet|basin|urinal|bath|shower|fridge|freez|cooler|cook|oven|microw|tv|monitor|cabinet|cupboard|wardrobe|shelf|shelv|'
                   r'desk|worktop|unit|sofa|couch|hi_?fi|console|coin_op|vend|sprunk|jukebox|phone|safe|locker|filing|file')


def backwards(place, doors):
    """Things that stand with their front against a wall and their back to the room."""
    import assets
    import fronts
    things = [(t, getattr(t, 'copy_of', t.number), getattr(t, 'copy_name', t.name)) for t in place.room if t.parts and t.name not in doors]
    things = [(t, n, name) for t, n, name in things if n in assets.models() and not re.search(r'door|chair|stool|sign|window|lamp|light', name)]
    learned = fronts.backs(sorted({n for _, n, _ in things}))
    solids = [(t, t.solid()) for t in place.things() if t.name not in doors]
    out, opposite = [], {'-y': '+y', '+y': '-y', '-x': '+x', '+x': '-x'}
    for t, n, name in things:
        v = np.vstack([p.v for p in t.parts])
        size = np.ptp(v, axis=0)
        back = learned.get(n) or ('+y' if FRONT.search(name) else None)
        if back is None or size.max() < 0.3 or size.max() > 4:
            continue
        near = [s for o, s in solids if o is not t and len(s) and np.linalg.norm(o.position - t.position) > 0.01
                and (s.reshape(-1, 3).min(0) < t.position + 5).all() and (s.reshape(-1, 3).max(0) > t.position - 5).all()]
        wall, free = fronts.touching(t, np.vstack(near))
        if opposite[back] in wall and back in free:
            out.append('backwards: the front of %s at %s is against the wall' % (name, t.position.round(1)[:2].tolist()))
    return out


def _largest(xs, ys):
    """The indexes of the largest group of pixels that touch each other, along the line."""
    left, best = {(x, y): i for i, (x, y) in enumerate(zip(xs.tolist(), ys.tolist()))}, []
    while left:
        stack, group = [next(iter(left))], []
        while stack:
            q = stack.pop()
            if q in left:
                group.append(left.pop(q))
                stack += [(q[0] + a, q[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        if len(group) > len(best):
            best = group
    return sorted(best)


def one_sided(place, doors):
    """Walls and things of ours that people see from behind, where the game draws nothing."""
    from concurrent.futures import ThreadPoolExecutor
    r = Inside(place, doors)
    where = np.argwhere(r.cells & r.solid.stand[:, :, max(r.floor - 3, 0):r.floor + 5].any(2))
    eyes = []
    for a, b in where[np.random.default_rng(2).permutation(len(where))]:
        if all((a - x) ** 2 + (b - y) ** 2 > (2.2 / CELL) ** 2 for x, y in eyes):
            eyes.append((a, b))
    eyes = [np.array([*r.points[a, b, :2], r.low[2] + r.floor * CELL + 1.5]) for a, b in eyes[:14]]
    ours = [t for t in place.new if t.parts and not getattr(t, 'flags', 0) & 0x200000]
    out = {}
    with ThreadPoolExecutor(5) as pool:
        for part in pool.map(_behind, [([place.building] + place.room, ours, e) for e in eyes]):
            for n, at in part:
                key = tuple((at / 1.0).round())
                out[key] = max(out.get(key, (0, None)), (n, tuple(at.round(2).tolist())), key=lambda x: x[0])
    return ['one-sided: a surface near %s is only there from its other side, %d pixels' % (at, n) for n, at in out.values()]


# Where people stand before an opening: metres away from the wall, and to the side
BEFORE = ((1.2, 0.0), (1.2, 1.2), (1.2, -1.2), (3.0, 2.2), (3.0, -2.2), (6.0, 0.0), (6.0, 4.0), (6.0, -4.0))
BACKS, STRIP = 150, 5  # pixels of a picture of 480 x 300 that must show a back, without strips of less than twice STRIP


def backs_from_outside(place):
    """Walls and things of ours that people outside see from behind, through a window, a door or a gap beside them. The game draws nothing
    there, so one looks through an inner wall into the next room."""
    from concurrent.futures import ThreadPoolExecutor
    import visible
    ours, others = [], [t for t in place.context if t is not place.building and t not in place.swapped]
    for t in place.new:
        if t.parts and not getattr(t, 'flags', 0) & 0x200000 and not getattr(t, 'outside', False):
            t = copy.copy(t)
            t.parts = [p.keep(np.flatnonzero([p.materials[m]['colour'][3] == 255 for m in p.mat])) for p in t.parts if len(p.t)]
            t.parts = [p for p in t.parts if len(p.t)]
            ours.append(t)
    doors = place.doors + place.swapped
    solid = [t.solid() for t in place.things() if t not in doors]
    solid = np.vstack([tri for tri in solid if len(tri)] or [np.zeros((0, 3, 3))])
    free, jobs = lambda a, b: not _hits(solid, a, b - a, 1.0), []
    for o, low, high, side, edge in visible._ends(place):
        axis = o['axis']
        if edge != outer_end(place, o):
            continue
        target = (low + high) / 2
        target[axis] = edge
        for away, aside in BEFORE:
            eye = target.copy()
            eye[axis] += side * away
            eye[1 - axis] += aside
            eye[2] = max(low[2] + 0.2, min(high[2], low[2] + 1.6))
            # The person walks straight away from the opening and then to the side, and nothing solid is in the way.
            near, ahead = target.copy(), eye.copy()
            near[axis] += side * 0.2
            near[2] = ahead[2] = eye[2]
            ahead[1 - axis] = target[1 - axis]
            a, b, near, ahead = (q @ o['rows'] + o['origin'] for q in (eye, target, near, ahead))
            if free(near, ahead) and free(ahead, a):
                jobs.append(([place.building, *others, *place.room], ours, a, b))
    found = {}
    with ThreadPoolExecutor(5) as pool:
        for n, at, eye in filter(None, pool.map(_back_before, jobs)):
            key = tuple(at.round())
            found[key] = max(found.get(key, (0, None, None)), (n, at.round(2).tolist(), eye.round(1).tolist()), key=lambda x: x[0])
    worst = sorted(found.values(), key=lambda x: -x[0])[:5]  # one wall can be found from many points
    return ['backs: from outside, at %s, one sees through the back of a surface near %s, %d pixels' % (eye, at, n) for n, at, eye in worst]


def _back_before(job):
    things, ours, eye, target = job
    size, fov = (480, 300), 70
    front = scene.view(things, eye, target, size, fov)[1]
    both = scene.view(ours, eye, target, size, fov, culling=False)[1]
    back = both < front - 0.35  # the back of a thin wall is fine when its front is just behind it
    for axis in (0, 1):  # a narrow strip beside a frame looks like a part of it
        back = np.logical_and.reduce([np.roll(back, i, axis) for i in range(-STRIP, STRIP + 1)])
    ys, xs = np.nonzero(back)
    k = _largest(xs, ys) if len(ys) >= BACKS else []
    if len(k) < BACKS:
        return None
    forward = (target - eye) / np.linalg.norm(target - eye)
    right = np.cross(forward, (0, 0, 1))
    right /= np.linalg.norm(right)
    focal, n = size[0] / 2 / math.tan(math.radians(fov / 2)), k[len(k) // 2]
    ray = forward + (xs[n] + .5 - size[0] / 2) / focal * right + (size[1] / 2 - ys[n] - .5) / focal * np.cross(right, forward)
    return len(k), eye + ray * both[ys[n], xs[n]], eye


def _behind(job):
    things, ours, eye = job
    size, fov, out = (320, 200), 75, []
    focal = size[0] / 2 / math.tan(math.radians(fov / 2))
    for angle, tilt in [(a, 0.0) for a in range(0, 360, 60)] + [(a + 30, t) for a in range(0, 360, 90) for t in (0.85, -0.85)]:
        a = math.radians(angle)
        forward = np.array([math.cos(a), math.sin(a), tilt])
        forward /= np.linalg.norm(forward)
        front = scene.view(things, eye, eye + forward, size, fov)[1]
        both = scene.view(ours, eye, eye + forward, size, fov, culling=False)[1]
        # The back of a thin wall is fine when its front is just behind it.
        ys, xs = np.nonzero(both < front - 0.35)
        if len(ys) < 250:
            continue
        k = _largest(xs, ys)
        if len(k) < 250:
            continue
        k = k[len(k) // 2]
        right = np.cross(forward, (0, 0, 1))
        right /= np.linalg.norm(right)
        ray = forward + (xs[k] + .5 - size[0] / 2) / focal * right + (size[1] / 2 - ys[k] - .5) / focal * np.cross(right, forward)
        out.append((len(ys), eye + ray * both[ys[k], xs[k]]))
    return out


def clipping(place, doors):
    """Things that stick through a wall: a part of them is behind it, and the rest is in the room."""
    r = Inside(place, doors)
    out = []
    cells = r.cells
    walls = [_Visible(o).tri for o in [place.building] + place.room if o.parts and o.name not in doors
             and np.ptp(np.vstack([p.v for p in o.parts])[:, :2], axis=0).max() > 5]
    # Upright faces that reach at least 1.8 m high: not tables, counters or steps.
    walls = [w[(np.ptp(w[:, :, 2], axis=1) > 0.9) & (abs(np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])[:, 2]) < 0.1)] for w in walls if len(w)]
    for t in place.room:
        if not t.parts or t.name in doors or not hasattr(t, 'copy_of') and t in place.new:
            continue
        v = np.vstack([t.world(p.v) for p in t.parts])
        size = np.ptp(v, axis=0)
        if size.max() > 6 or size.max() < 0.25:
            continue
        k = ((v - r.low) / CELL).astype(int)
        ok = ((k[:, :2] >= 0) & (k[:, :2] < cells.shape)).all(1)
        if ok.sum() < 3:
            continue
        k, q = k[ok], v[ok]
        # In the room, or within one cell of it, which is the wall itself.
        near = cells | np.roll(cells, 1, 0) | np.roll(cells, -1, 0) | np.roll(cells, 1, 1) | np.roll(cells, -1, 1)
        near |= np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
        inside_, behind = near[k[:, 0], k[:, 1]], ~near[k[:, 0], k[:, 1]] & ~r.openings[k[:, 0], k[:, 1]]
        if not (inside_.any() and behind.any()):
            continue
        # A thing that stands on the floor of the room makes its own cells solid, so test the wall itself: a ray from a point in the room.
        middle = q[inside_].mean(0)
        # Walls only: the building, and the rooms, which are larger than any furniture.
        solid = [x for x in walls if x is not None]
        solid = np.vstack([s for s in solid if s.size and (s.reshape(-1, 3).min(0) < middle + 4).all() and (s.reshape(-1, 3).max(0) > middle - 4).all()] or [np.zeros((0, 3, 3))])
        far = q[behind]
        far = far[np.argsort(-np.linalg.norm(far - middle, axis=1))[:6]]
        through = 0
        for w in far:
            d = w - middle
            length = np.linalg.norm(d)
            if length > 0.1 and len(solid) and _hits(solid, middle, d / length, length - 0.08):
                through += 1
        if through >= 2:
            out.append('clips: %s at %s sticks through a wall' % (getattr(t, 'copy_name', t.name), t.position.round(1)[:2].tolist()))
    return out
