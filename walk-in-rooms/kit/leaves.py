"""Find trees, bushes and other things of the map that reach through walls, floors or roofs into the rooms.

    python kit/leaves.py <mod folder> [names of places]    list what people can see of the map inside the rooms

The things are where the game has them with our mod: after the Move and Swap lines for Open San Andreas, those of the other mods and ours.
A point is inside when the nearest surfaces above, below and around it are the fronts of our ceilings, floors and walls. So a yard inside the
box of a room, a porch, the space in a wall and what people see through a window are all outside. build.py uses check()."""
import collections
import concurrent.futures
import functools
import glob
import math
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import assets
import cut
import dff
import ground

BESIDE = 0.25  # metres between the position in a Move or Swap line and that of the thing on the map, when the line has no other number
SPACING = 0.12  # metres between the points that we look at on a face
CELL = 0.15  # metres. All points of a face in one cell of this size are inside or outside together
LEAST = 0.01  # square metres of a thing in a room that we report
DIRECTIONS = 16  # horizontal directions in which a wall must be around a point
LEAST_FREE = 4  # the directions in which there must be more than NARROW metres of free space. In a corner of a room it is a quarter of them
CLOSED = 0.8  # the share of them that must end at a wall or an opening
WALL = 60  # metres. A wall farther away does not count
NARROW = 0.6  # metres. A space with walls closer than this in almost all directions is in a wall or a cornice
TOGETHER = 0.02  # metres between two surfaces that count as one, for example both sides of a pane
WITH_CHILD = 3.0  # metres between a full model and its low-detail copy that still belong together
BOTH_SIDES = 0x200000  # the flag of a model whose faces the game draws from both sides
STARTS_AT = 300  # metres of draw distance from which the game treats a model as low-detail

# The map files and the texture archives that contain only plants.
PLANT_FILES = {'vegepart.ide', 'lodvegetation.ide', 'procobj.ide'}
PLANT_ARCHIVES = {'plants', 'cj_plant_props', 'vgseflowers', 'vgsn_flowers', 'vgsn_nitree', 'plantbox'}
# Leaves on other models, for example a hedge that is a part of the pavement.
PLANT_TEXTURES = re.compile(r'hedge|ivy|leaf|leav|^elm|foliage|_fern|fuzzyplant|plant[abc]\d|hangplant|planter_plants|cj_plant|flower\d|bushe?s?\d|minipalm|palm\d'
                            r'|(new|kb)tree|pinetree|pinelo|branch\d*$|brnch|berrybush|cypress|locustbra|vinedet|vinewall|sancorn|^sw_crops')


class Thing:
    """A model on the map. original: the name of the model that a Swap line has replaced. near: whether the game draws it near the camera."""

    def __init__(self, number, name, position, quaternion, source=None):
        self.number, self.name, self.original, self.source = number, name, name, source
        self.position, self.quaternion, self.near, self.start = np.array(position, float), quaternion, True, np.array(position, float)
        self.ours = source is None

    def world(self, points):
        return np.asarray(points) @ assets.matrix(self.quaternion) + self.position


Move = collections.namedtuple('Move', 'old new quaternion beside')
Swap = collections.namedtuple('Swap', 'at number')  # at: None for all placements of the model


def edits(target):
    """The Move and Swap lines of all mods, as two dictionaries: number of a model -> its lines in their order."""
    paths = glob.glob(assets.GAME + 'modloader/OSA/OSAScripts*.ini')
    for mod in assets.mods():
        paths += glob.glob(glob.escape(mod) + '/**/OSAAddon.ini', recursive=True)
    moves, swaps = collections.defaultdict(list), collections.defaultdict(list)
    for path in paths + [target + '/OSAAddon.ini']:
        for line in open(path, encoding='latin1'):
            kind, _, rest = line.strip().partition('=')
            if kind in ('Move', 'Swap'):
                q = [float(v) for v in rest.split(';')[0].split(',')]
                if kind == 'Move':
                    moves[int(q[0])].append(Move(np.array(q[1:4]), np.array(q[4:7]), q[7:11], q[11] if len(q) > 11 else BESIDE))
                else:
                    swaps[int(q[0])].append(Swap(np.array(q[2:5]) if len(q) > 2 else None, int(q[1])))
    return moves, swaps


def _links():
    """Every placement as assets.placements() has it, with its map file, its number in that file and the number of its low-detail copy."""
    out, count = [], collections.Counter()
    for path, section, q in assets._lines('*.ipl'):
        if section == 'inst' and len(q) >= 11:
            name = os.path.basename(path).lower()[:-4]
            v = [float(x) for x in q[3:10]]
            out.append((int(q[0]), int(q[2]) & 255, v[:3], assets.shown(v[3:], int(q[2])), (name, count[name]), int(q[10])))
            count[name] += 1
    for file in assets.files().found:
        if file.endswith('.ipl'):
            b = assets.files().get(file)
            if b[:4] == b'bnry':
                first = struct.unpack_from('<I', b, 0x1C)[0]
                name = re.sub(r'_stream\d+\.ipl$', '', file)  # the low-detail copies are in the text file with this name
                for i in range(struct.unpack_from('<I', b, 4)[0]):
                    v = struct.unpack_from('<7fiii', b, first + 40 * i)
                    out.append((v[7], v[8] & 255, v[:3], assets.shown(v[3:7], v[8]), (name, None), v[9]))
    return out


class Map:
    """Everything that the game places in the outside world, with a finished mod folder of ours."""

    def __init__(self, target):
        assert not glob.glob(glob.escape(target) + '/models/gta3.img/*.ipl'), 'leaves.py reads our placements only from ar_rooms.ipl, and not from streamed map files'
        self.target = target
        read = lambda name: [[v.strip() for v in line.split(',')] for line in open(target + '/data/maps/' + name, encoding='latin1')]
        self.models = {n: (m[0], m[1], m[3], m[4].lower(), m[2]) for n, m in assets.models().items()}
        self.models.update({int(q[0]): (q[1].lower(), q[2].lower(), int(q[4]), 'ar_rooms.ide', float(q[3])) for q in read('ar_rooms.ide') if len(q) >= 5})
        self.by_name = {m[0]: m for m in self.models.values()}
        self.changed = ground.changed_buildings(target)
        self.things = self._placed(*edits(target))
        for q in read('ar_rooms.ipl'):
            if len(q) == 11:
                self.things.append(Thing(int(q[0]), q[1].lower(), [float(v) for v in q[3:6]], assets.shown([float(v) for v in q[6:10]], int(q[2]))))
        self.things = [t for t in self.things if self.radius(t.name)]
        self.middles, self.radii = np.array([t.position for t in self.things]), np.array([self.radius(t.name) for t in self.things])

    def _placed(self, moves, swaps):
        """Open San Andreas changes a placement with the first Move line that fits, and then with the first Swap line that fits the new position."""
        out, copies, children = [], {}, collections.defaultdict(list)
        for number, area, position, quaternion, (file, index), copy in _links():
            if number not in self.models:
                continue
            thing = Thing(number, self.models[number][0], position, quaternion, file)
            move = next((m for m in moves.get(number, ()) if np.abs(thing.position - m.old).max() < m.beside), None)
            if move:
                thing.position, thing.quaternion = thing.position + move.new - move.old, assets.shown(move.quaternion)
            swap = next((s for s in swaps.get(number, ()) if s.at is None or np.abs(thing.position - s.at).max() < BESIDE), None)
            if swap:
                thing.number, thing.name = swap.number, self.models[swap.number][0]
            copies[file, index] = thing
            children[file, copy].append(thing)
            if area in ground.AREAS:
                out.append(thing)
        # The game does not draw a low-detail copy in the frames in which it draws the full model of it (CRenderer::SetupBigBuildingVisibility).
        # That stops when the full model is somewhere else, because it is then out of view.
        for key, thing in copies.items():
            if key[1] is not None:
                thing.near = not any(np.linalg.norm(c.position - thing.position) < WITH_CHILD and self.radius(c.name) for c in children[key])
        return out

    @functools.lru_cache(200)
    def mesh(self, name):
        """The visible faces of a model: (m,3,3) and the textures (m)."""
        path = '%s/models/gta3.img/%s.dff' % (self.target, name)
        if os.path.exists(path):
            data = open(path, 'rb').read()
        elif name + '.dff' in assets.files().found:
            data = assets.files().get(name + '.dff')
        else:
            return np.zeros((0, 3, 3)), np.zeros(0, object)
        parts = [p for p in dff.read(data) if len(p.t)]
        if not parts:
            return np.zeros((0, 3, 3)), np.zeros(0, object)
        return np.vstack([p.v[p.t] for p in parts]), np.concatenate([np.array([str(m['texture']).lower() for m in p.materials], object)[p.mat] for p in parts])

    @functools.lru_cache(None)
    def radius(self, name):
        """How far the visible faces reach from the origin of a model, 0 when it has none."""
        tri = self.mesh(name)[0]
        return float(np.linalg.norm(tri, axis=2).max()) if len(tri) else 0.0

    def around(self, low, high):
        """The things that can reach into a box of the world."""
        away = np.maximum(0, np.maximum(low - self.middles, self.middles - high))
        return [self.things[i] for i in np.flatnonzero(np.linalg.norm(away, axis=1) < self.radii)]

    def faces(self, thing):
        """The visible faces of a thing in the world, and their textures."""
        tri, texture = self.mesh(thing.name)
        return thing.world(tri.reshape(-1, 3)).reshape(-1, 3, 3), texture

    def both_sides(self, name):
        return bool(self.by_name[name][2] & BOTH_SIDES)

    def plant(self, name):
        """Whether all of a model is a plant."""
        return self.by_name[name][3] in PLANT_FILES or self.by_name[name][1] in PLANT_ARCHIVES

    def shell(self, thing):
        """Whether a thing is a part of our rooms: what we have placed, our models and doors, and the buildings that we have changed. A tree
        of the map that a model of ours replaces is still a tree."""
        return thing.ours or not self.plant(thing.original) and (thing.name in self.changed or thing.name.startswith('ar_'))


def openings(target):
    """The doorways and windows of all places: middle (n,2), direction to the outside (n,2), and half the width."""
    rows = [[float(v) for v in l[8:].split(',')] for l in open(target + '/AppRecipes.WalkInRooms.ini', encoding='latin1') if l.startswith('Opening=')]
    a = np.array(rows).reshape(-1, 5)
    return a[:, :2], a[:, 2:4], a[:, 4]


class Inside:
    """Tells which points of the world are inside a room. shell: the faces of the room (m,3,3), and which of them have two fronts.
    below: more faces on which people can stand."""

    def __init__(self, shell, both, below, holes):
        self.shell, self.both, self.holes, self.known = shell, both, holes, {}
        self.level = np.concatenate([shell, below])
        self.level_both = np.concatenate([both, np.zeros(len(below), bool)])
        self.up = np.cross(self.level[:, 1] - self.level[:, 0], self.level[:, 2] - self.level[:, 0])[:, 2]
        self.is_shell = np.arange(len(self.level)) < len(shell)

    def __call__(self, points):
        cells, back = np.unique(np.floor(points / CELL).astype(int), axis=0, return_inverse=True)
        new = np.array([c for c in map(tuple, cells) if c not in self.known]).reshape(-1, 3)
        if len(new):
            self.known.update(zip(map(tuple, new), self._look((new + 0.5) * CELL)))
        return np.array([self.known[tuple(c)] for c in cells], bool)[back.ravel()]

    def _look(self, points):
        inside = self._between_floor_and_ceiling(points)
        for z in np.unique(points[inside, 2]):
            k = np.flatnonzero(inside & (points[:, 2] == z))
            inside[k] = self._between_walls(points[k, :2], z)
        return inside

    def _between_floor_and_ceiling(self, points):
        xy, back = np.unique(points[:, :2], axis=0, return_inverse=True)
        which, z, face = ground.columns(self.level, xy)
        order = np.argsort(which, kind='stable')
        z, face, first = z[order], face[order], np.searchsorted(which[order], np.arange(len(xy) + 1))
        out = np.zeros(len(points), bool)
        for i, column in enumerate(back.ravel()):
            h, f = z[first[column]:first[column + 1]], face[first[column]:first[column + 1]]
            above, under = (h > points[i, 2]) & self.is_shell[f], h < points[i, 2]
            if above.any() and under.any():
                ceiling, floor = f[above & (h < h[above].min() + TOGETHER)], f[under & (h > h[under].max() - TOGETHER)]
                out[i] = ((self.up[ceiling] < 0) | self.level_both[ceiling]).any() and ((self.up[floor] > 0) | self.level_both[floor]).any()
        return out

    def _between_walls(self, xy, z):
        """The walls at one height are lines in a plan, and we look from each point in all directions."""
        t = self.shell
        k = np.flatnonzero((t[:, :, 2].min(1) < z) & (t[:, :, 2].max(1) > z))
        t, both = t[k], self.both[k]
        ends = []
        for i in range(3):
            a, b = t[:, i], t[:, (i + 1) % 3]
            with np.errstate(divide='ignore', invalid='ignore'):
                s = (z - a[:, 2]) / (b[:, 2] - a[:, 2])
                ends.append(np.where(((a[:, 2] < z) != (b[:, 2] < z))[:, None], a[:, :2] + s[:, None] * (b - a)[:, :2], np.nan))
        ends = np.stack(ends, 1)  # two of the three edges of each face cross the height
        known = ~np.isnan(ends[:, :, 0])
        first, last = known.argmax(1), 2 - known[:, ::-1].argmax(1)
        rows = np.arange(len(ends))
        start, end = ends[rows, first], ends[rows, last]
        normal = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, :2]
        middle, out, half = self.holes
        along = np.stack([-out[:, 1], out[:, 0]], 1) * half[:, None]
        start, end = np.concatenate([start, middle - along]), np.concatenate([end, middle + along])
        normal, both = np.concatenate([normal, -out]), np.concatenate([both, np.zeros(len(out), bool)])
        count, free = np.zeros(len(xy)), np.zeros(len(xy))
        side = end - start
        for angle in (np.arange(DIRECTIONS) + 0.37) * 2 * math.pi / DIRECTIONS:
            d = np.array([math.cos(angle), math.sin(angle)])
            across = d[0] * side[:, 1] - d[1] * side[:, 0]
            ok = np.flatnonzero(abs(across) > 1e-9)
            for part in np.array_split(np.arange(len(xy)), len(xy) * len(ok) // 4000000 + 1):
                w = start[ok] - xy[part][:, None]
                far = (w[..., 0] * side[ok, 1] - w[..., 1] * side[ok, 0]) / across[ok]
                s = (w[..., 0] * d[1] - w[..., 1] * d[0]) / across[ok]
                far = np.where((s >= -1e-6) & (s <= 1 + 1e-6) & (far > 0), far, np.inf)
                nearest = far.min(1, initial=np.inf)
                front = (normal[ok] @ d < 0) | both[ok]
                free[part] += nearest > NARROW
                count[part] += (nearest < WALL) & ((far < nearest[:, None] + TOGETHER) & front).any(1)
        return (count >= CLOSED * DIRECTIONS) & (free >= LEAST_FREE)


Piece = collections.namedtuple('Piece', 'points area texture')  # points on the part of the faces in a box, and the square metres of each


def pieces(tri, texture, low, high):
    """The parts of faces that are in a box of the world."""
    k = np.flatnonzero((tri.max(1) > low).all(1) & (tri.min(1) < high).all(1))
    points, area, names = [np.zeros((0, 3))], [np.zeros(0)], [np.zeros(0, object)]
    for i in k:
        polygon = tri[i]
        for axis in range(3):
            for value, below in ((low[axis], False), (high[axis], True)):
                if len(polygon) >= 3:
                    polygon = cut._split(polygon, axis, value, below)[0]
        for j in range(1, len(polygon) - 1):
            a, b, c = polygon[0], polygon[j], polygon[j + 1]
            size = np.linalg.norm(np.cross(b - a, c - a)) / 2
            if size < 1e-6:
                continue
            n = max(1, math.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / SPACING))
            u, w = np.meshgrid(np.arange(n), np.arange(n))
            # The middles of the n * n equal triangles.
            uw = np.concatenate([np.stack([u, w], 2)[u + w < n] + 1 / 3, np.stack([u, w], 2)[u + w < n - 1] + 2 / 3]) / n
            points.append(a + uw[:, :1] * (b - a) + uw[:, 1:] * (c - a))
            area.append(np.full(len(uw), size / len(uw)))
            names.append(np.full(len(uw), texture[i], object))
    return Piece(np.concatenate(points), np.concatenate(area), np.concatenate(names))


Found = collections.namedtuple('Found', 'place thing plant near area textures low high')


class Place:
    """The rooms of one place, and the things of the map around them."""

    def __init__(self, map_, name, rooms):
        self.map, self.name, self.rooms = map_, name, rooms
        self.low = np.min([np.append(r.box[0][:2], r.floor) for r in rooms], 0)
        self.high = np.max([r.box[1] for r in rooms], 0)
        things = map_.around(self.low - 3, self.high + 3)
        self.others = [t for t in things if not map_.shell(t)]
        shell, both, below = [np.zeros((0, 3, 3))], [np.zeros(0, bool)], [np.zeros((0, 3, 3))]
        for t in things:
            tri = map_.faces(t)[0]
            tri = tri[((tri.max(1) > self.low - 3) & (tri.min(1) < self.high + 3)).all(1)]
            if map_.shell(t):
                shell.append(tri)
                both.append(np.full(len(tri), t.ours and map_.both_sides(t.name)))
            elif t.near and not map_.plant(t.original):
                below.append(tri)
        middle, out, half = openings(map_.target)
        close = ((middle > self.low[:2] - 3) & (middle < self.high[:2] + 3)).all(1)
        self.inside = Inside(np.concatenate(shell), np.concatenate(both), np.concatenate(below), (middle[close], out[close], half[close]))

    def seen(self, tri, texture):
        """The parts of faces that are inside the rooms of this place."""
        found = pieces(tri, texture, self.low, self.high)
        in_box = np.zeros(len(found.points), bool)
        for r in self.rooms:
            q = r.local(found.points)
            in_box |= (abs(q[:, :2]) < r.half + ground.MARGIN).all(1) & (q[:, 2] > r.floor) & (q[:, 2] < r.ceiling)
        in_box[in_box] = self.inside(found.points[in_box])
        return Piece(*(v[in_box] for v in found))

    def floor_area(self):
        """The square metres in which a point one metre over a floor is inside. A place with none cannot be checked."""
        total = 0.0
        for r in self.rooms:
            xy = r.points()[::7]
            total = max(total, max(self.inside(np.c_[xy, np.full(len(xy), z)]).mean() for z in np.arange(r.floor + 0.6, r.ceiling, 1.2)) * 4 * r.half.prod())
        return total

    def find(self, only_plants=False):
        out = []
        for t in self.others:
            tri, texture = self.map.faces(t)
            if only_plants and not self.map.plant(t.original):
                leaves = np.array([bool(PLANT_TEXTURES.search(x)) for x in texture], bool)
                tri, texture = tri[leaves], texture[leaves]
            seen = self.seen(tri, texture)
            plant = np.full(len(seen.area), self.map.plant(t.original)) | np.array([bool(PLANT_TEXTURES.search(x)) for x in seen.texture], bool)
            for kind in (True, False):
                k = plant == kind
                if seen.area[k].sum() > LEAST:
                    out.append(Found(self.name, t, kind, t.near, float(seen.area[k].sum()), sorted(set(seen.texture[k])), seen.points[k].min(0), seen.points[k].max(0)))
        return out


def _places(target):
    out = {}
    for r in ground.rooms(target):
        out.setdefault(r.name, []).append(r)
    return out


def _job(job):
    target, names, only_plants = job
    map_, rooms = Map(target), _places(target)
    out = []
    for name in names:
        place = Place(map_, name, rooms[name])
        out.append((name, place.floor_area(), place.find(only_plants)))
    return out


def find(target, names=None, only_plants=False, jobs=1):
    """[(place, square metres of floor, [Found])] for a finished mod folder. jobs: how many processes, each with up to 0.7 GB of memory. With
    more than one, the calling file needs a __main__ guard."""
    names = names or sorted(_places(target))
    parts = [(target, names[i::jobs], only_plants) for i in range(jobs) if names[i::jobs]]
    if len(parts) == 1:
        return _job(parts[0])
    with concurrent.futures.ProcessPoolExecutor(len(parts)) as pool:
        return sorted((r for part in pool.map(_job, parts) for r in part), key=lambda r: r[0])


def line(f):
    return '%s: %s%s %d at %.1f, %.1f, %.1f has %.2f m2 inside, from %s to %s (%s)' % (
        f.place, '' if f.near else 'only until the full model is there, ', f.thing.name, f.thing.number, *f.thing.position, f.area, f.low.round(1).tolist(), f.high.round(1).tolist(),
        ', '.join(f.textures)[:90])


def check(target):
    """Fail when a plant that the game draws near the camera is in a room of a finished mod folder."""
    results = find(target, only_plants=True)
    empty = [name for name, area, _ in results if area < 1]
    assert not empty, 'leaves.py finds no room in ' + ', '.join(empty)
    found = [f for _, _, some in results for f in some if f.plant]
    for f in found:
        if not f.near:
            print('note: ' + line(f))
    inside = [line(f) for f in found if f.near]
    assert not inside, 'plants of the map are in the rooms:\n' + '\n'.join(inside)


if __name__ == '__main__':
    results = find(sys.argv[1], sys.argv[2:])
    for title, plant in (('Plants in the rooms', True), ('Other things of the map in the rooms', False)):
        print(title)
        for _, _, found in results:
            for f in sorted(found, key=lambda f: -f.area):
                if f.plant == plant:
                    print('  ' + line(f))
    print('No room found: ' + (', '.join(name for name, area, _ in results if area < 1) or 'none'))
