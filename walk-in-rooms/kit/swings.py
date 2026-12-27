"""How the doors of a place swing in the game: pictures of it, and checks.

    scene.picture(p.things(), eye, target, swings=p)     draws it into any picture
    python kit/swings.py <place file without .py>        writes a plan of every floor to out/_swings/ and prints what is wrong

Everything comes from what the game gets: the place and the direction of each door in the map file, its model with the hinge at the origin, and
the angles in the [SwingDoors.] sections. A door without such a line opens as far as the game lets it, GAME_LIMIT to both sides."""
import math
import os
import re
import sys

import numpy as np

import checks
import col
import dff
import scene

GAME_LIMIT = 108  # degrees, from the notes of Open San Andreas
LEAST_OPEN = 80
HANDLE_LOW, HANDLE_HIGH = 0.85, 1.15  # metres over the lower edge of the leaf
HIDDEN = 0.08  # metres. The posts of an opening hide the edges of the leaf, so it is always in them by this much.
FIRST = 4  # degrees, the first angle that we look at
PASSAGE = 0.8
PUSHED = 60  # degrees. CJ pushes doors and cannot pull them, so a door that opens less than this to one side is closed for them from the other.
PAINTED = 'ar_door_front'  # the handle is in the texture, on both sides at the edge away from the hinge
MOST_GAP = 0.04  # metres between a closed leaf and what is beside or above it, and of floor above its lower edge on both sides
MOST_STEP = 0.10  # metres of floor above the lower edge on one side only. The leaf ends at the pavement, and the floor of the room is a step higher.
THROUGH = 1.0  # metres on each side of the leaf in which we look for a wall or a frame
CLOSE = 4  # degrees. A leaf that touches a wall this shortly before its limit looks right.
LEFT, RIGHT = (40, 130, 255, 105), (255, 120, 20, 105)  # counter-clockwise from closed, and clockwise
HINGE, HANDLE, CLOSED, OPEN = (255, 0, 200, 255), (255, 230, 0, 255), (20, 20, 20, 255), (0, 170, 60, 255)


class Door:
    def __init__(self, thing, limits, listed):
        self.thing, self.name, self.listed = thing, thing.name, listed
        self.v = np.vstack([p.v for p in thing.parts])
        x = self.v[:, 0]
        self.side = 1 if x.max() > -x.min() else -1  # the leaf goes from the origin to +x or to -x
        self.length = float(max(x.max(), -x.min()))
        self.behind = float(-min(x.min() * self.side, x.max() * self.side))  # how far the leaf goes beyond its hinge
        edge = self.v[(self.v[:, 0] * self.side < 0.01) | (self.v[:, 0] * self.side > self.length - 0.01)][:, 1]
        self.faces = float(edge.min()), float(edge.max())
        self.low, self.high = float(self.v[:, 2].min()), float(self.v[:, 2].max())
        self.limits = limits
        self.hinge = thing.position + (0, 0, self.low)

    def at(self, degrees, out, up=0.0, across=0.0):
        """A point of the leaf in the world, `out` metres from the hinge, when the door is open by this angle (counter-clockwise)."""
        a = math.radians(degrees)
        x, y = out * self.side, across
        return self.thing.world([[x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), self.low + up]])[0]

    def handles(self):
        """For the two sides of the leaf: (distance from the hinge, height, width) of what stands out from it, or None."""
        out = []
        for ours in (self.v[:, 1] < self.faces[0] - 0.003, self.v[:, 1] > self.faces[1] + 0.003):
            v = self.v[ours & (self.v[:, 2] > self.low + 0.5) & (self.v[:, 2] < self.low + 1.5)]
            x = v[:, 0] * self.side
            out.append((float(x.min() + x.max()) / 2, float(v[:, 2].min() + v[:, 2].max()) / 2 - self.low, float(np.ptp(x))) if len(v) else None)
        return out


def of(place):
    """Every door that swings in the room or at its openings."""
    given = []
    for section in re.findall(r'^\[SwingDoors\.\w+\]\n((?:(?!\[).*\n?)*)', place.zone_text(), re.M):
        for line in re.findall(r'^Door\d+=(.*)$', section, re.M):
            q = [float(v) for v in line.split(',')]
            given.append((int(q[0]), np.array(q[1:4]), (q[4], q[5])))
    ours = place.doors + place.swapped
    low, high = place.box(1.0)
    ours += [t for t in place.things() if t.name.startswith('gen_door') and t not in ours and ((t.position > low) & (t.position < high)).all()]
    out = []
    for t in ours:
        limits = next((l for n, at, l in given if n == t.number and np.linalg.norm(at - t.position) < 0.1), None)
        out.append(Door(t, limits or (-GAME_LIMIT, GAME_LIMIT), limits is not None))
    return out


# ---- pictures

def _thing(name, parts):
    return scene.Thing(name, '', (0, 0, 0), None, parts, col.Collision(name))


def _bar(a, b, size, colour):
    """A thin bar between two points of the world."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, (0, 0, 1) if abs(along[2]) < 0.9 else (1, 0, 0))
    side *= size / 2 / np.linalg.norm(side)
    up = np.cross(side, along)
    v = [p + s * side + u * up for p in (a, b) for s, u in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    t = [(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7), (0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
    t += [q[::-1] for q in t]
    return dff.Part(np.array(v), t, [0] * len(t), [dff.material('', colour)])


def marks(place):
    """The swings of all doors as things for a picture: a sector on the floor for each direction, a line at the hinge, a dot at the handle on
    both sides, and the outline of the leaf when it is closed and at both limits."""
    out = []
    for d in of(place):
        solid, clear = [], []
        for end, colour in ((d.limits[1], LEFT), (d.limits[0], RIGHT)):
            if abs(end) < 1:
                continue
            steps = max(2, int(abs(end) / 5) + 1)
            rim = [d.at(a, d.length, 0.12) for a in np.linspace(0, end, steps)]  # the floor of a room can be higher than the sill
            v = np.array([d.at(0, 0, 0.12), *rim])
            t = [(0, i, i + 1) for i in range(1, steps)]
            clear.append(dff.Part(v, t + [q[::-1] for q in t], [0] * (2 * len(t)), [dff.material('', colour)]))
        solid.append(_bar(d.hinge, d.hinge + (0, 0, d.high - d.low + 0.25), 0.03, HINGE))
        for angle, colour in ((0, CLOSED), (d.limits[0], OPEN), (d.limits[1], OPEN)):
            c = [d.at(angle, x, z) for x, z in ((0, 0.02), (d.length, 0.02), (d.length, d.high - d.low), (0, d.high - d.low))]
            solid += [_bar(a, b, 0.018, colour) for a, b in zip(c, c[1:] + c[:1])]
        for handle, face, away in zip(d.handles(), d.faces, (-1, 1)):
            if handle:
                q = d.at(0, handle[0], handle[1], face + away * 0.09)
                solid.append(_bar(q - (0, 0, 0.045), q + (0, 0, 0.045), 0.09, HANDLE))
        out += [_thing('swing of ' + d.name, solid), _thing('sector of ' + d.name, clear)]
    return out


def plan(place):
    """[(floor, picture)]: the room from above with the swings, one picture for each floor."""
    from PIL import ImageDraw, ImageFont
    import looks
    out, (low, high) = [], place.box(0.8)
    levels = looks._levels(place) or [low[2]]
    size = 1000
    for n, floor in enumerate(levels):
        middle, wide = (low + high) / 2, max((high - low)[:2]) + 0.6
        far, top = 60.0, floor + 1.9
        eye = np.array([middle[0], middle[1], floor + far])
        fov = 2 * math.degrees(math.atan2(wide / 2, far - 0.5))
        things = [t for t in place.things() if t not in place.doors + place.swapped]
        near = marks(place)
        picture = scene.picture(things + near, eye, eye - (0, 0, 1), (size, size), fov, cut=top, up=(0, 1, 0))
        draw, font = ImageDraw.Draw(picture), ImageFont.truetype('arial.ttf', 17)
        for i, d in enumerate(of(place)):
            if abs(d.hinge[2] - floor) < 1.5:
                q = (d.at(sum(d.limits) / 2 or 45, d.length * 0.5)[:2] - middle[:2]) / wide * size
                draw.text((size / 2 + q[0], size / 2 - q[1]), str(i + 1), font=font, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0), anchor='mm')
        out.append((n + 1, picture))
    return out


# ---- checks

def _people(place):
    """(name, point) of everyone who stands or sits in the place."""
    out = []
    for name, text in re.findall(r'^\[(?:Crowd|Shop)\.(\w+)\]\n((?:(?!\[).*\n?)*)', place.ini, re.M):
        for key, line in re.findall(r'^(Ped\d+|Clerk)=(.*)$', text, re.M):
            out.append(('%s of %s' % (key, name), np.array([float(v) for v in line.split(',')[1:4]])))
    if getattr(place, 'home', None):
        out += [('the spot ' + n, s['at']) for n, s in place.home.spots.items()]
    return out


def check(place):
    """Problems of the doors, each with the number of the door in the plan."""
    return leaves(place) + fits(place) + turns(place) + list(_pulled(place))


def _free(d, hits):
    """How far the leaf turns before it hits something, counter-clockwise and clockwise."""
    return [min([abs(a) for a, _ in hits if a * s > 0], default=max(0, d.limits[i] * s)) for s, i in ((1, 1), (-1, 0))]


def leaves(place):
    """Problems of the leaves themselves: handles, hinges, people in the way, doors that hit each other, and narrow openings."""
    out, every = [], of(place)
    doors = [d.thing for d in every]
    solid = [t for t in place.things() if t not in doors]
    people = _people(place)
    for i, d in enumerate(every):
        who = 'door %d: %s at %s ' % (i + 1, d.name, d.hinge.round(1).tolist())
        out += [who + text for text in _leaf(d)]
        out += [who + 'hits %s' % name for name, q in people if _in_sector(d, q, 0.2)]
        for k, e in enumerate(every[i + 1:], i + 1):
            if abs(e.hinge[2] - d.hinge[2]) < 1 and np.linalg.norm((e.hinge - d.hinge)[:2]) < d.length + e.length and _cross(d, e):
                out.append(who + 'and door %d (%s) hit each other' % (k + 1, e.name))
        out += [who + text for text in _opening(place, d, max(_free(d, _in_the_way(d, solid))))]
    return out


def fits(place):
    """Problems of the leaves in their openings, see fit()."""
    out, things = [], place.things()
    for i, d in enumerate(of(place)):
        out += ['door %d: %s at %s %s' % (i + 1, d.name, d.hinge.round(1).tolist(), text) for text in fit(d, [t for t in things if t is not d.thing])]
    return out


def turns(place):
    """What a leaf hits on its way to its limits."""
    out, every = [], of(place)
    doors = [d.thing for d in every]
    solid = [t for t in place.things() if t not in doors]
    for i, d in enumerate(every):
        who = 'door %d: %s at %s ' % (i + 1, d.name, d.hinge.round(1).tolist())
        if max(abs(v) for v in d.limits) < LEAST_OPEN:
            out.append(who + 'opens only %d degrees' % max(abs(v) for v in d.limits))
        hits = _in_the_way(d, solid)
        for angle, thing in hits:
            limit = d.limits[1 if angle > 0 else 0]
            if abs(limit) - abs(angle) <= CLOSE:
                continue
            out.append(who + 'goes into %s at %d degrees, and it can open to %d%s' % (
                thing, angle, limit, '' if d.listed else ', because it has no line in [SwingDoors.]'))
        if max(_free(d, hits)) < LEAST_OPEN <= max(abs(v) for v in d.limits):
            out.append(who + 'cannot open more than %d degrees' % max(_free(d, hits)))
    return out


def ways(place):
    """(what a place can explain, what it cannot) about doors that people need to get through from both sides. In the game nobody can pull a
    door: from the side to which it opens, CJ only pushes it shut (room-addon/test_push.c runs the code of the game for that)."""
    every, open_to, stop = of(place), [], []
    doors = [d.thing for d in every]
    solid = [t for t in place.things() if t not in doors]
    one_way = False
    for i, d in enumerate(every):
        who = 'door %d: %s at %s ' % (i + 1, d.name, d.hinge.round(1).tolist())
        hits = _in_the_way(d, solid)
        for s, limit in ((-1, d.limits[0]), (1, d.limits[1])):
            limit = max(0, limit * s)
            angle, thing = min(((abs(a), n) for a, n in hits if a * s > 0), default=(limit, ''))
            free = angle if limit - angle > CLOSE else limit
            if free < LEAST_OPEN:
                one_way = True
                open_to.append(who + 'opens only %d degrees to one side%s. Nobody gets through from the other one' % (free, ', because of ' + thing if free < limit else ''))
        blocks = {t.name for t in solid for up in (0.3, 1.0, 1.7) for part in (0.3, 0.5, 0.7) if _between(t, d, d.length * part, up)}
        if blocks:
            open_to.append(who + 'has %s in its way: nobody can walk through' % ', '.join(sorted(blocks)))
    if one_way:
        stop = [text for text in _pulled(place) if 'locked in' in text]
    return open_to, stop


def _between(thing, d, out, up, away=0.6):
    """Whether a thing is solid on the line through the closed door at this place."""
    a, b = d.at(0, out, up, -away), d.at(0, out, up, away)
    tri = thing.solid()
    if len(tri):
        low, high = np.minimum(a, b) - 0.1, np.maximum(a, b) + 0.1
        tri = tri[((tri.max(1) > low) & (tri.min(1) < high)).all(1)]
    return bool(len(tri)) and _crossed(tri, a[None], b - a)


class Side:
    """One side of a door: whether someone who stands there can push the door open, and which part of the place it is in."""

    def __init__(self, door, up, space):
        self.up = up  # 1: the side to which the leaf turns counter-clockwise, -1: the other one
        self.push = door.limits[0 if up > 0 else 1] * -up >= PUSHED
        cells = (space.floor(door.at(0, door.length / 2, 0.3, up * door.side * away)) for away in (0.6, 0.8, 1.0, 0.45))
        self.cell = next((c for c in cells if c is not None), None)
        self.part = None


def sides(place):
    """[(door, side, side)], with the parts of the place that the closed doors separate. Part 0 is the street, and None is a side where
    nobody can stand."""
    solid = place.things()
    low, high = place.box(3.0)
    points = np.array([place.street, *place.goals.values()])
    low, high = np.minimum(low, points.min(0) - 1.5), np.maximum(high, points.max(0) + 2.5)
    space = checks.Space(solid, low, high)
    space.look_closer(solid, place.doorways())
    out = [(d, Side(d, 1, space), Side(d, -1, space)) for d in of(place)]
    parts = [space.walk(c) for c in [space.floor(place.street)] if c is not None]
    if not parts:
        return []
    for _, *both in out:
        for s in both:
            if s.cell is not None:
                s.part = next((i for i, cells in enumerate(parts) if cells[s.cell]), None)
                if s.part is None:
                    s.part = len(parts)
                    parts.append(space.walk(s.cell))
    return out


def only_pulled(place):
    """[(door, side, whether the door leads to the street, whether someone there gets to the street by pushing other doors)] for every door
    that someone on that side cannot push open."""
    every = sides(place)
    out = []
    for d, *both in every:
        for s in both:
            if s.push:
                continue
            seen, before = {s.part}, 0
            while len(seen) > before:
                before = len(seen)
                seen |= {b.part for _, *two in every for a, b in (two, two[::-1]) if a.part in seen and a.push and b.part is not None}
            out.append((d, s, 0 in [q.part for q in both], None if s.part is None else 0 in seen))
    return out


def _pulled(place):
    every = of(place)
    for d, s, street, way in only_pulled(place):
        number = next(i for i, e in enumerate(every) if e.thing is d.thing) + 1
        where = 'the street' if s.part == 0 else 'a side where nobody can stand' if s.part is None else 'inside'
        yield 'door %d: %s at %s can only be pulled from %s%s' % (
            number, d.name, d.hinge.round(1).tolist(), where, ', and there is no other way out: CJ is locked in' if way is False else '')


def one_sided(place):
    """The same as lines for a table: place, door, model number, hinge, limits, where it is, the side that must pull, other way out."""
    words = {True: 'yes', False: 'NO', None: 'unknown'}
    return ['%s | %s %d | %.2f, %.2f, %.2f | %d to %d | %s | cannot push from: %s | other way out: %s' % (
        place.name, d.name, d.thing.number, *d.hinge, *d.limits, 'leads to the street' if street else 'inside',
        'the street' if s.part == 0 else 'nobody stands there' if s.part is None else 'inside', words[way])
        for d, s, street, way in only_pulled(place)]


def _leaf(d):
    out = []
    if d.behind > 0.06:
        out.append('has its hinge %.0f cm inside the leaf' % (100 * d.behind))
    for handle, side in zip(d.handles(), ('one side', 'the other side')):
        if handle is None:
            if d.name.startswith('ar_') and not d.name.startswith(PAINTED):
                out.append('has no handle on ' + side)  # doors of the game have painted ones
        elif handle[2] < 0.5 * d.length:  # a bar over the whole door is fine
            if handle[0] < 0.6 * d.length:
                out.append('has the handle on %s at the hinge, %.2f m from it' % (side, handle[0]))
            if not HANDLE_LOW <= handle[1] <= HANDLE_HIGH:
                out.append('has the handle on %s at a height of %.2f m' % (side, handle[1]))
    return out


def fit(d, things):
    """Problems of a closed leaf in its opening: a gap beside or above it through which people can see, and a leaf that is in the floor.
    things: everything else around the door, as the game places it."""
    x, up = d.v[:, 0], d.high - d.low
    ends, middle = (float(x.min()), float(x.max())), sum(d.faces) / 2
    point = lambda along, across, height: d.thing.world([[along, middle + across, d.low + height]])[0]
    origin = point(0, 0, 0)
    reach = max(np.abs(ends)) + 1.5
    seen = [np.zeros((0, 3, 3))]
    for t in things:
        for p in t.parts:
            if len(p.t):
                tri = t.world(p.v)[p.t]
                seen.append(tri[((tri.max(1) > origin - (reach, reach, 1.5)) & (tri.min(1) < origin + (reach, reach, up + 1))).all(1)])
    tri = np.vstack(seen)
    across = point(0, THROUGH, 0) - point(0, -THROUGH, 0)

    def open_at(points):
        """Whether at least 3 of these (along, height) points have nothing before or behind them."""
        return sum(not _crossed(tri, point(a, -THROUGH, h)[None], across) for a, h in points) >= 3

    out = []
    heights = np.arange(0.15, up - 0.1, 0.1)
    for side, end, away in (('on one side', ends[0], -1), ('on the other side', ends[1], 1)):
        line = lambda gap: [(end + away * gap, h) for h in heights]
        if open_at(line(MOST_GAP + 0.005)):
            out.append('has a gap of %s %s of it' % (_width(lambda gap: open_at(line(gap))), side))
    line = lambda gap: [(a, up + gap) for a in np.arange(ends[0] + 0.08, ends[1] - 0.05, 0.08)]
    if open_at(line(MOST_GAP + 0.005)):
        out.append('has a gap of %s above it' % _width(lambda gap: open_at(line(gap))))
    # On each side, the floor next to the leaf, and the lowest one within its reach. A doorsill is higher than the ground behind it.
    next_to, lowest = [], []
    for face, way in ((d.faces[0] - middle, -1), (d.faces[1] - middle, 1)):
        rows = [_floor_over(tri, point, np.linspace(*ends, 5)[1:-1], face + way * away) for away in (0.12, 0.3, 0.6)]
        next_to.append(rows[0])
        lowest.append(min(rows))
    if min(lowest) > MOST_GAP or max(next_to) > MOST_STEP:
        out.append('goes %.0f cm into the floor' % (100 * max(next_to)))
    return out


def _floor_over(tri, point, alongs, across):
    """How far the floor is above the lower edge of a leaf, at the highest of several places along it, or 0 when it is not above it."""
    out = 0.0
    for along in alongs:
        floor = _highest(tri, point(along, across, 0.5))
        if floor is not None:
            out = max(out, floor - point(along, across, 0)[2])
    return out


def _width(is_open):
    gap = MOST_GAP
    while gap < 0.5 and is_open(gap + 0.01):
        gap += 0.01
    return 'over 50 cm' if gap >= 0.5 else '%.0f cm' % (100 * gap)


def _highest(tri, start):
    """The height of the highest flat face below a point, or None."""
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    normal = np.cross(b - a, c - a)
    flat = abs(normal[:, 2]) > 0.7 * np.maximum(np.linalg.norm(normal, axis=1), 1e-9)
    a, b, c, normal = a[flat], b[flat], c[flat], normal[flat]
    side = lambda p, q: (q[:, 0] - p[:, 0]) * (start[1] - p[:, 1]) - (q[:, 1] - p[:, 1]) * (start[0] - p[:, 0])
    u, v, w = side(a, b), side(b, c), side(c, a)
    inside = ((u >= 0) & (v >= 0) & (w >= 0)) | ((u <= 0) & (v <= 0) & (w <= 0))
    a, normal = a[inside], normal[inside]
    z = a[:, 2] - (normal[:, :2] * (start[:2] - a[:, :2])).sum(1) / normal[:, 2]
    z = z[z <= start[2]]
    return float(z.max()) if len(z) else None


def _in_the_way(d, solid):
    """[(angle, name)]: the first angle in each direction at which the leaf is in something solid, and what that is."""
    reach = d.length + 0.1
    low, high = d.hinge - (reach, reach, 0.05), d.hinge + (reach, reach, d.high - d.low)
    near = []
    for t in solid:
        tri = t.solid()
        tri = tri[((tri.max(1) > low) & (tri.min(1) < high)).all(1)] if len(tri) else tri
        if len(tri):
            near.append((t.name, tri))
    out = []
    ups = np.arange(0.2, d.high - d.low - 0.1, 0.12)
    inwards = d.at(0, HIDDEN) - d.at(0, 0)
    for end in d.limits:
        for angle in np.arange(FIRST, abs(end) + 0.1, 2) * np.sign(end):
            starts = np.array([d.at(angle, 0.12, z) for z in ups]) + inwards
            along = d.at(angle, d.length - HIDDEN) - d.at(angle, 0.12) - inwards
            hit = next((name for name, tri in near if _crossed(tri, starts, along)), None)
            if hit:
                out.append((int(angle), hit))
                break
    return out


def _crossed(tri, starts, along):
    """Whether any of the lines from `starts`, all with the same direction and length, goes through a triangle."""
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    h = np.cross(along, e2)
    det = np.einsum('ij,ij->i', e1, h)
    ok = abs(det) > 1e-9
    f = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = starts[:, None] - tri[None, :, 0]
    u = f * np.einsum('kij,ij->ki', s, h)
    q = np.cross(s, e1)
    v = f * (q @ along)
    w = f * np.einsum('ij,kij->ki', e2, q)
    return bool((ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (w >= 0) & (w <= 1)).any())


def _in_sector(d, q, more=0.0):
    """Whether a standing person at q is in the way of the leaf."""
    if not -0.5 < q[2] - d.hinge[2] < 1.7:
        return False
    away = np.linalg.norm(q[:2] - d.hinge[:2])
    x, y = (d.thing.rows @ np.append(q[:2] - d.hinge[:2], 0))[:2] * d.side
    angle = math.degrees(math.atan2(y, x))
    more_degrees = math.degrees(math.asin(min(1, more / max(away, more))))
    return away < d.length + more and d.limits[0] - more_degrees < angle < d.limits[1] + more_degrees


def _cross(d, e):
    """Whether two leaves can be at the same place, from every pair of angles."""
    lines = [[(o.at(a, 0.05)[:2], o.at(a, o.length - HIDDEN / 2)[:2]) for a in np.arange(o.limits[0], o.limits[1] + 1, 6)] for o in (d, e)]
    turn = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return any(turn(a, b, p) * turn(a, b, q) < 0 and turn(p, q, a) * turn(p, q, b) < 0 for a, b in lines[0] for p, q in lines[1])


def _opening(place, d, free):
    """The opening that belongs to a door: its hinge must be at one side, and enough space must stay when it is open."""
    for o in place.openings:
        low, high, side = np.minimum(o['low'], o['high']), np.maximum(o['low'], o['high']), 1 - o['axis']
        q = (np.array([d.hinge, d.at(0, d.length)]) - o['origin']) @ o['rows'].T
        middle = q.mean(0)
        if not (low[side] - 0.3 < middle[side] < high[side] + 0.3 and low[o['axis']] - 0.3 < middle[o['axis']] < high[o['axis']] + 0.3 and abs(q[0][2] - low[2]) < 0.4):
            continue
        out, wide = [], high[side] - low[side]
        at_side = min(abs(q[0][side] - low[side]), abs(q[0][side] - high[side]))
        if at_side > 0.15:
            out.append('has its hinge %.2f m from the side of its opening' % at_side)
        left = wide - max(0.05, d.length * math.cos(math.radians(min(free, 90))))
        if left < PASSAGE - 0.02 and wide < 1.3:
            out.append('leaves only %.2f m to walk through when it is open' % left)
        return out
    return []


def main(name):
    import importlib
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path[:0] = [here, os.path.join(here, '..', 'places')]
    os.chdir(os.path.join(here, '..', 'places'))
    sys.argv = [name]
    place = importlib.import_module(name).p
    folder = os.path.join(here, '..', 'out', '_swings')
    os.makedirs(folder, exist_ok=True)
    for floor, picture in plan(place):
        picture.save(os.path.join(folder, '%s_%d.png' % (place.name, floor)))
    print('doors of', place.name)
    for i, d in enumerate(of(place)):
        print('  %d %s, %d to %d degrees%s' % (i + 1, d.name, *d.limits, '' if d.listed else ', the limits of the game'))
    print('\n'.join(check(place)) or 'every door is fine')
    print('\n'.join('one-sided | ' + line for line in one_sided(place)))


if __name__ == '__main__':
    main(sys.argv[1])
