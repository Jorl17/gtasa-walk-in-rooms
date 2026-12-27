"""Finds small things of ours that people look into and see nothing, because the game draws a face only from its front.

- An open body: a cup without an inner side, a kettle with a hole in its lid. Its faces end at a ring of edges, and somebody in the room
  sees the backs of its faces through that ring.
- A loose disc: a filling or the skin of a drum that does not reach the wall of the round body around it, or that reaches through it.

An opening that nobody can look into is fine: the bottom of a box on the floor, or the back of a thing against a wall. Flat things and
sheets, such as cards, cloth and leaves, are not bodies.

    python kit/open_round.py <place file without .py>    every finding, with the part of the view that it covers, in square radians"""
import dataclasses
import importlib
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import assets
import checks
import scene
import txd

WELD = 2e-5  # metres. Corners that are closer than this on each axis are one point.
LARGEST = 1.6  # metres. A body that is longer than this is a wall or a large piece of furniture, and looks.one_sided covers those.
NARROWEST = 0.025  # metres, the width of the smallest opening that counts
SHEET = 1.6  # A body has more than this many times the area of its opening. A bent leaf or a piece of cloth has less.
DEEP = 0.15  # how far a body reaches behind its opening, as a share of the width of the opening
EYE = 1.7  # metres above the floor
NEAR, FAR, BEST = 0.35, 3.0, 0.7  # metres from an eye to a body on the plan: the least, the most, and the one that we prefer
SECTORS, PIXELS = 8, 96  # directions from which we look at each body, and the width of each picture
BEHIND = 0.003  # metres. A back this close to a front of the same body belongs to a thin wall with two sides.
SEEN, SHARE = 2e-4, 0.08  # square metres of missing surface that somebody must see, and the same as a share of the opening. Less is a slit.
THIN = 0.006  # metres. A line of missing surface that is not wider is a slit between two faces.
ANGLE = 3e-4  # square radians. What covers less of the view is not reported.
CORNERS, UNEVEN = 6, 1.35  # a disc has at least this many corners, and no step between two of them is this many times the usual one
LOOSE, LOOSE_SHARE = 0.003, 0.025  # the gap around a disc that counts, in metres and as a share of its radius
OUT, OUT_SHARE = 0.005, 0.08  # the same for a disc that comes out of its body. The corners of a disc reach out a little when it has other corners than the body.
MOST_LINES = 12  # of one run of the checks
BACKED = 0.02  # metres. A disc with a closed face this close behind it is a label or a lid.


@dataclasses.dataclass
class Opening:
    at: np.ndarray
    out: np.ndarray  # the direction out of the body
    width: float


@dataclasses.dataclass
class Body:
    """Faces of one model that hang together by their edges. rows: their numbers in _Faces."""
    rows: np.ndarray
    openings: list

    def __post_init__(self):
        self.low = self.high = self.middle = None

    def measure(self, tri):
        self.low, self.high = tri.min((0, 1)), tri.max((0, 1))
        self.middle, self.radius = (self.low + self.high) / 2, float(np.linalg.norm(self.high - self.low)) / 2


@dataclasses.dataclass
class Finding:
    text: str  # what is wrong, without the position
    where: str  # the position in the frame of the building
    name: str  # the model, its texture and its colour
    at: np.ndarray  # in the world
    angle: float  # the part of the view that shows the mistake, in square radians
    eye: np.ndarray  # where somebody sees most of it, in the world
    size: float  # the radius of the thing in metres
    faces: np.ndarray  # the triangles of the thing in the world, for a picture


class _Faces:
    """All opaque faces of a place in the world. `both`: the game draws this face from both sides."""

    def __init__(self, things):
        tri, both, self.source, self.colour = [], [], [], []
        for thing in things:
            for p in thing.parts:
                clear = [m['colour'][3] < 230 or txd.see_through(thing.archive, m['texture']) for m in p.materials]
                keep = np.flatnonzero(~np.array(clear, bool)[p.mat]) if len(p.t) else np.zeros(0, int)
                tri.append(thing.world(p.v)[p.t[keep]])
                both.append(np.full(len(keep), bool(_flags(thing) & 0x200000)))
                self.source += [(thing, p, k) for k in keep]
        self.tri, self.both = np.vstack(tri), np.concatenate(both)
        self.low, self.high = self.tri.min(1), self.tri.max(1)
        self.normal = np.cross(self.tri[:, 1] - self.tri[:, 0], self.tri[:, 2] - self.tri[:, 0])
        self.area = np.linalg.norm(self.normal, axis=1) / 2

    def around(self, low, high):
        return np.flatnonzero((self.high > low).all(1) & (self.low < high).all(1))


def _flags(thing):
    return assets.models()[thing.number][3] if thing.number in assets.models() else getattr(thing, 'flags', 0)


def _is_ours(thing):
    """Whether we built this model. A changed copy of a model of the game is not ours."""
    return getattr(thing, 'copy_of', None) not in assets.models() and not _flags(thing) & 0x200000


def _groups(member, group, count):
    """A number for each of `count` members, equal for those that share a group, directly or through others. member and group: pairs."""
    label = np.arange(count)
    while True:
        least = np.full(group.max() + 1, count)
        np.minimum.at(least, group, label[member])
        new = label.copy()
        np.minimum.at(new, member, least[group])
        new = new[new]
        if (new == label).all():
            return label
        label = new


def _points(tri):
    """The number of the point at each corner of the triangles. Corners in the same position have the same number."""
    v, ids = tri.reshape(-1, 3), []
    for axis in range(3):
        order = np.argsort(v[:, axis], kind='stable')
        step = np.concatenate([[0], np.diff(v[order, axis]) > WELD]).cumsum()
        number = np.empty(len(v), int)
        number[order] = step
        ids.append(number)
    wide = [i.max() + 1 for i in ids]
    return np.unique((ids[0] * wide[1] + ids[1]) * wide[2] + ids[2], return_inverse=True)[1].reshape(-1, 3)


def _bodies(faces, rows):
    """(bodies with an opening, flat things) of one model. A flat thing is an array of rows."""
    if not len(rows):
        return [], []
    tri = faces.tri[rows]
    corner = _points(tri)
    whole = (corner[:, 0] != corner[:, 1]) & (corner[:, 1] != corner[:, 2]) & (corner[:, 2] != corner[:, 0])
    rows, tri, corner = rows[whole], tri[whole], corner[whole]
    if not len(rows):
        return [], []
    n = len(rows)
    start, end = corner.T.ravel(), np.roll(corner, -1, axis=1).T.ravel()
    where = np.concatenate([tri[:, k] for k in range(3)]), np.concatenate([tri[:, (k + 1) % 3] for k in range(3)])
    face = np.tile(np.arange(n), 3)
    edge = np.unique(np.minimum(start, end) * (corner.max() + 1) + np.maximum(start, end), return_inverse=True)[1]
    label = _groups(face, edge, n)
    # Two neighbours pass their common edge in opposite directions, so the sum is 0. At an opening it is not.
    left = np.zeros(edge.max() + 1, int)
    np.add.at(left, edge, np.where(start < end, 1, -1))
    open_ = np.flatnonzero((left[edge] != 0) & (np.where(start < end, 1, -1) == np.sign(left[edge])))
    ring = _groups(np.concatenate([start[open_], end[open_]]), np.tile(np.arange(len(open_)), 2), corner.max() + 1)[start[open_]] if len(open_) else np.zeros(0, int)
    bodies, flat = [], []
    order = np.argsort(label, kind='stable')
    for part in np.split(order, np.flatnonzero(np.diff(label[order])) + 1):
        v = tri[part]
        size = np.ptp(v.reshape(-1, 3), axis=0)
        if size.max() > LARGEST or size.max() < 0.02:
            continue
        biggest = part[np.argmax(faces.area[rows[part]])]
        normal = faces.normal[rows[biggest]] / (2 * faces.area[rows[biggest]] + 1e-15)
        if np.ptp(v.reshape(-1, 3) @ normal) < 1e-3:
            flat.append(rows[part])
            continue
        mine = open_[label[face[open_]] == label[part[0]]]
        area, openings = faces.area[rows[part]].sum(), []
        for r in np.unique(ring[np.isin(open_, mine)]) if len(mine) else ():
            e = mine[ring[np.searchsorted(open_, mine)] == r]
            a, b = where[0][e], where[1][e]
            middle = a.mean(0)
            missing = -np.cross(a - middle, b - middle).sum(0) / 2  # the face that would close the ring
            hole = np.linalg.norm(missing)
            width = 2 * math.sqrt(hole / math.pi)
            if width < NARROWEST or area < SHEET * hole:
                continue
            out = missing / hole
            if ((middle - v.reshape(-1, 3)) @ out).max() > DEEP * width:
                openings.append(Opening(middle, out, width))
        if openings:
            body = Body(rows[part], openings)
            body.measure(v)
            bodies.append(body)
    return bodies, flat


class _Eyes:
    """Where the eyes of somebody in the room can be."""

    def __init__(self, place, doors):
        low, high = place.box(1.0)
        low[2] -= 1.0
        space = checks.Space([t for t in place.things() if t.name not in doors], low, high)
        reached = np.zeros(space.shape, bool)
        for point in [place.street, *place.goals.values()]:
            cell = space.floor(point) if point is not None else None
            if cell is not None and not reached[cell]:
                reached |= space.walk(cell)
        self.at = np.argwhere(reached) * space.cell + space.low + space.cell / 2 + (0, 0, EYE)

    def around(self, body):
        """One eye in each direction from which people can look at a body."""
        away = self.at - body.middle
        flat = np.hypot(away[:, 0], away[:, 1])
        reach = max(BEST, body.radius + NEAR)
        ok = np.flatnonzero((flat > body.radius * 0.7 + NEAR) & (flat < FAR) & (abs(away[:, 2]) < 2.3))
        sector = ((np.arctan2(away[ok, 1], away[ok, 0]) / math.pi + 1) * SECTORS / 2).astype(int) % SECTORS
        for s in range(SECTORS):
            here = ok[sector == s]
            if len(here):
                yield self.at[here[np.argmin(abs(flat[here] - reach) + 0.3 * abs(away[here, 2] - 0.8))]]


def _distance(tri, eye, camera, focal):
    depth = np.full((PIXELS, PIXELS), 1e9)
    if len(tri):
        scene._draw(tri, None, np.zeros((len(tri), 3)), None, None, eye, camera, focal, depth, np.zeros((PIXELS, PIXELS, 3), np.float32), False, None)
    return depth


def _wide(seen, pixels):
    """The parts of a picture that are more than this many pixels away from their edge."""
    for _ in range(pixels):
        inner = np.zeros_like(seen)
        inner[1:-1, 1:-1] = seen[1:-1, 1:-1] & seen[:-2, 1:-1] & seen[2:, 1:-1] & seen[1:-1, :-2] & seen[1:-1, 2:]
        seen = inner
    return seen


def _seen(faces, body, eye, wrong, through):
    """How much of the faces `wrong` somebody sees: (square metres, square radians). through: the fronts of these faces hide something,
    and their backs do not. The faces of other things hide from both sides, because the eye is never behind them."""
    away = body.middle - eye
    far = float(np.linalg.norm(away))
    forward = away / far
    right = np.cross(forward, (0, 0, 1) if abs(forward[2]) < 0.99 else (1, 0, 0))
    right /= np.linalg.norm(right)
    camera = np.stack([right, np.cross(right, forward), forward], 1)
    focal = PIXELS / 2 / math.tan(min(math.asin(min(body.radius / far, 0.95)) * 1.05, 1.2))
    near = faces.around(np.minimum(body.low, eye), np.maximum(body.high, eye))
    front = np.einsum('ij,ij->i', faces.normal[near], eye - faces.tri[near, 0]) > 0
    hides = near[front | faces.both[near] | ~np.isin(near, through)]
    shown = _distance(faces.tri[wrong], eye, camera, focal)
    seen = shown < _distance(faces.tri[hides], eye, camera, focal) - BEHIND
    if not _wide(seen, max(1, round(THIN / 2 * focal / far))).any():
        return 0.0, 0.0
    return float(((shown[seen] / focal) ** 2).sum()), float(seen.sum()) / focal ** 2


def _open(faces, body, eyes):
    """(angle, square metres, eye, opening) for the eye that sees most of the backs of a body, or None."""
    best = None
    for eye in eyes.around(body):
        facing = [o for o in body.openings if (eye - o.at) @ o.out > 0]
        if not facing:
            continue
        backs = body.rows[np.einsum('ij,ij->i', faces.normal[body.rows], eye - faces.tri[body.rows, 0]) < 0]
        size, angle = _seen(faces, body, eye, backs, body.rows)
        o = max(facing, key=lambda o: o.width ** 2 * ((eye - o.at) @ o.out) / np.linalg.norm(eye - o.at))
        if size > max(SEEN, SHARE * o.width ** 2 * math.pi / 4) and angle > ANGLE and (best is None or angle > best[0]):
            best = angle, size, eye, o
    return best


def _hit(tri, start, direction, away):
    """For each ray: the distance to the nearest and to the farthest face within `away`, and whether a face there shows its front."""
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    h = np.cross(direction[:, None], e2[None])
    det = np.einsum('ijk,jk->ij', h, e1)
    ok = abs(det) > 1e-12
    f = 1 / np.where(ok, det, 1)
    s = start[:, None] - tri[None, :, 0]
    u, q = f * np.einsum('ijk,ijk->ij', s, h), np.cross(s, e1[None])
    v, t = f * np.einsum('ijk,ik->ij', q, direction), f * np.einsum('ijk,jk->ij', q, e2)
    t = np.where(ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0) & (t < away), t, np.inf)
    first = t.min(1)
    front = np.isfinite(t) & (det > 0) & (t < first[:, None] + 1e-3)  # a wall with two sides has two faces in one place
    return first, np.where(np.isfinite(t), t, -np.inf).max(1), front.any(1)


def _loose(faces, rows):
    """(gap in metres, radius of the disc, its middle, its normal) when a flat thing is a disc in a round body and does not meet its wall. The gap is
    less than 0 when the disc comes out of the body."""
    v = np.unique(faces.tri[rows].reshape(-1, 3).round(5), axis=0)
    middle = (v.min(0) + v.max(0)) / 2
    away = np.linalg.norm(v - middle, axis=1)
    rim = v[away > 0.7 * away.max()]
    radius = np.linalg.norm(rim - middle, axis=1)
    if len(rim) < CORNERS or np.ptp(radius) > 0.12 * radius.mean() or radius.mean() < 0.012:
        return None
    middle, radius = rim.mean(0), float(np.linalg.norm(rim - rim.mean(0), axis=1).mean())
    normal = faces.normal[rows[0]] / np.linalg.norm(faces.normal[rows[0]])
    side = np.cross(normal, rim[0] - middle)
    angles = np.sort(np.arctan2((rim - middle) @ side, (rim - middle) @ (rim[0] - middle) * np.linalg.norm(side) / radius))
    if np.diff(angles, append=angles[0] + 2 * math.pi).max() > UNEVEN * 2 * math.pi / len(rim):
        return None
    near = np.setdiff1d(faces.around(middle - 1.8 * radius, middle + 1.8 * radius), rows)
    if not len(near):
        return None
    tri, out = faces.tri[near], (rim - middle) / np.linalg.norm(rim - middle, axis=1)[:, None]
    for beside in (-0.006, 0.006, -0.015):
        first, last, lined = _hit(tri, middle + normal * beside + out * radius * 0.6, out, radius)
        first, last = first + 0.6 * radius, last + 0.6 * radius
        if not np.isfinite(first).all() or np.ptp(first) > 0.15 * radius or first.mean() < 0.8 * radius:
            continue
        if normal[2] < -0.7 and lined.mean() > 0.5:
            return None  # the bright disc under a lamp shade that has an inner side
        gap, limit = float(np.median(first)) - radius, max(LOOSE, LOOSE_SHARE * radius)
        if gap > limit:
            edge = middle + normal * 0.002 + out * (radius + gap / 2)
            below, _, front = _hit(tri, edge, np.tile(-normal, (len(edge), 1)), 5.0)
            if np.mean((below < BACKED) & front) > 0.3:
                return None
            return gap, radius, middle, normal
        if radius - float(np.median(last)) > max(OUT, OUT_SHARE * radius) and beside < 0:
            above, _, _ = _hit(tri, middle + normal * 0.006 + out * radius * 0.6, out, radius)
            if np.isfinite(above).all():  # the wall goes on above the disc, so this is not a lid
                return float(np.median(last)) - radius, radius, middle, normal
        return None
    return None


def _name(faces, row):
    """The model of a face, its texture, and its colour in words."""
    thing, part, k = faces.source[row]
    material = part.materials[part.mat[k]]
    colour = np.array(material['colour'][:3], float)
    if part.day is not None:
        colour = colour * part.day[part.t[k]][:, :3].mean(0) / 185
    image = txd.image(thing.archive, material['texture']) if material['texture'] else None
    if image is not None:
        side = np.array(image.shape[1::-1])
        x, y = ((part.uv[part.t[k]].mean(0) % 1) * side).astype(int) % side
        colour = colour * image[y, x, :3] / 255
    return '%s, %s, %s' % (thing.name, material['texture'] or 'no texture', _colour(colour))


COLOURS = {'black': (25, 25, 25), 'dark grey': (75, 75, 78), 'grey': (130, 130, 132), 'light grey': (185, 185, 188), 'white': (240, 240, 235), 'red': (180, 40, 35),
           'brown': (110, 70, 42), 'tan': (190, 155, 110), 'yellow': (225, 190, 60), 'orange': (225, 130, 45), 'green': (60, 125, 65), 'blue': (50, 85, 160),
           'light blue': (120, 180, 220), 'pink': (225, 140, 160), 'violet': (120, 70, 140)}


def _colour(rgb):
    return min(COLOURS, key=lambda n: np.linalg.norm(np.clip(rgb, 0, 255) - COLOURS[n]))


def find(place, doors=()):
    """Every open body and every loose disc that people see in a place, the most visible one first."""
    doors = tuple(doors) + tuple(t.name for t in place.doors + place.swapped)
    room = [t for t in place.room if t.parts and t.name not in doors]
    faces = _Faces([place.building] + room)
    ours, owner = {id(t) for t in place.new if _is_ours(t)}, np.array([id(s[0]) for s in faces.source])
    bodies, flat = [], []
    for t in room:
        if id(t) in ours:
            some, other = _bodies(faces, np.flatnonzero(owner == id(t)))
            bodies, flat = bodies + some, flat + other
    eyes = _Eyes(place, doors)
    if not len(eyes.at):
        return []
    local = lambda q: ', '.join('%.2f' % (round(v, 2) + 0.0) for v in place.building.local(q))
    found = []

    def look(body):
        seen = _open(faces, body, eyes)
        if seen:
            angle, size, eye, o = seen
            wide, deep, high = 100 * (body.high - body.low)
            found.append(Finding('open: people look into a body of %.0f x %.0f x %.0f cm through an opening of %.0f cm and see nothing behind it' % (
                *sorted((wide, deep), reverse=True), high, 100 * o.width), local(o.at), _name(faces, body.rows[0]), o.at, angle, eye, body.radius, faces.tri[body.rows]))

    def look_at_disc(rows):
        loose = _loose(faces, rows)
        if not loose:
            return
        gap, radius, middle, normal = loose
        disc = Body(rows, [])
        disc.measure(faces.tri[rows])
        seen = max(((*_seen(faces, disc, eye, rows, rows), eye) for eye in eyes.around(disc) if (eye - middle) @ normal > 0), key=lambda s: s[1], default=(0, 0, None))
        if seen[0] > SEEN and seen[1] > ANGLE:
            how = 'ends %.1f cm before the wall of the round body around it' % (100 * gap) if gap > 0 else 'comes %.1f cm out of the round body around it' % (-100 * gap)
            found.append(Finding('loose: a disc of %.0f cm %s' % (200 * radius, how), local(middle), _name(faces, rows[0]), middle, seen[1], seen[2], radius, faces.tri[rows]))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(look, bodies))
        list(pool.map(look_at_disc, flat))
    return sorted(found, key=lambda f: -f.angle)


def lines(found):
    """(angle of the most visible one, text) for each kind of mistake, with equal things in one line. found: sorted, from find()."""
    groups = {}
    for f in found:
        groups.setdefault((f.text, f.name.rsplit(',', 1)[0]), []).append(f)
    out = []
    for (text, _), same in groups.items():
        times = '' if len(same) == 1 else '%d times, ' % len(same)
        out.append((same[0].angle, '%s, %sat %s%s (%s)' % (text, times, '; '.join(f.where for f in same[:3]), '; ...' if len(same) > 3 else '', same[0].name)))
    return out


def check(place, doors=()):
    """One line for each kind of mistake, the most visible one first. Place.explain accepts a line."""
    problems = [text for _, text in lines(find(place, doors)) if not any(words in text for words, _ in place.reasons)]
    more = len(problems) - MOST_LINES
    return problems[:MOST_LINES] + (['open: %d more lines like these. python kit/open_round.py <place file without .py> lists all' % more] if more > 0 else [])


if __name__ == '__main__':
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'places'))
    for view, line in lines(find(importlib.import_module(sys.argv[1]).p)):
        print('%.4f  %s' % (view, line))
