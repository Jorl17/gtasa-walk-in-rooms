"""Keep grass, wild plants and the ground of the map out of the rooms.

The game grows its plants on collision triangles, by the surface of each triangle, wherever they are: also under the floor of a room, and then
the grass comes up through it. So we cut the triangles that grow plants along the outline of every room, and the piece inside gets a surface
that feels and sounds the same and grows nothing. Outside of the outline every surface stays as it is.

    python kit/ground.py <mod folder> [--whole-plants]    change the collision in a finished mod folder, and check it
    python kit/ground.py <mod folder> check               only check it

build.py uses finish()."""
import collections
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

MARGIN = 0.3  # metres around a room. The leaves of many plants reach further, see whole_plants in clear()
UNDER = 4.0  # metres under the floor
# place.space() of a place is this much larger than its room: to each side and up, and down. The box of a part is exact.
SPACE_SIDE, SPACE_DOWN = 0.4, 1.4
STEP = 0.25  # metres between the points where we look at a floor
AREAS = (0, 13)  # the outside world, and what the game shows in every area
OUR_COLLISION = 'ar_rooms.col'


# The surfaces

# The columns of a line in surfinfo.dat after the name.
GROUP, GRIP, PLANTS, LAST = 0, slice(1, 3), (31, 32), 35
# What changes how the game treats a surface: soft landing, see through, shoot through, sand, water, shallow water, beach, steep, glass,
# stairs, and whether people can climb it.
NATURE = (*range(5, 15), 33)
# These are for things, and ground does not get them.
THINGS = ('CARDBOARDBOX', 'PED', 'RUBBER', 'PLASTIC', 'GORE', 'BIN_BAG', 'HAY_BALE', 'HEDGE', 'TRANSPARENT_CLOTH')


@functools.lru_cache(None)
def _tables():
    """The surfaces by number, as (name, the words of its line in surfinfo.dat, its sound in surfaud.dat), and the names of those that grow
    something. The mark for plants in surfinfo.dat alone grows nothing, because the game takes the plants from the two lists. A surface in
    the list of any mod counts."""
    def lines(name, last=True):
        paths = [assets.GAME + 'data/' + name] + [p for m in assets.mods() for p in glob.glob(glob.escape(m) + '/**/' + name, recursive=True)]
        for path in paths[-1:] if last else paths:
            for line in open(path, encoding='latin1'):
                words = line.replace(',', ' ').split()
                if len(words) > 5 and words[0][0] not in '#;':
                    yield words
    sounds = {w[0]: tuple(w[1:10]) for w in lines('surfaud.dat')}
    surfaces = [(w[0], w[1:], sounds.get(w[0])) for w in lines('surfinfo.dat')]
    return surfaces, {w[0] for name in ('plants.dat', 'procobj.dat') for w in lines(name, last=False)}


def names():
    return [name for name, _, _ in _tables()[0]]


@functools.lru_cache(None)
def growing():
    """Surface number -> whether plants or bushes grow on it, as an array for all 256 numbers."""
    out = np.zeros(256, bool)
    out[[i for i, name in enumerate(names()) if name in _tables()[1]]] = True
    return out


@functools.lru_cache(None)
def barren(surface):
    """The surface that grows nothing and is most like this one. The friction group always stays. Then the most important are what the game
    does with the surface, its sound, no mark for plants, and the grip."""
    surfaces, _ = _tables()
    _, words, sound = surfaces[surface]
    scores = []
    for i, (name, other, other_sound) in enumerate(surfaces):
        if not growing()[i] and other[GROUP] == words[GROUP] and name not in THINGS:
            differs = lambda columns: sum(words[k] != other[k] for k in columns)
            marked = any(other[k] != '0' for k in PLANTS)
            grip = sum(abs(float(a) - float(b)) for a, b in zip(words[GRIP], other[GRIP]))
            scores.append((differs(NATURE), sound != other_sound, marked, grip, differs(set(range(3, LAST)) - set(PLANTS)), i))
    assert scores, 'no surface without plants has the friction of ' + surfaces[surface][0]
    return min(scores)[-1]


Plant = collections.namedtuple('Plant', 'kinds reach height')


@functools.lru_cache(None)
def plants():
    """Surface name -> its plants. kinds: (slot and number of the model, size, height, most that is added to each, how many on a square metre).
    reach: how far a leaf is from the root at most, in metres, and height: how high."""
    kinds = {}
    paths = [assets.GAME + 'data/plants.dat'] + [p for m in assets.mods() for p in glob.glob(glob.escape(m) + '/**/plants.dat', recursive=True)]
    for line in open(paths[-1], encoding='latin1'):
        w = line.split()
        if len(w) >= 18 and w[0][0] not in ';#' and float(w[17]) > 0:
            kinds.setdefault(w[0], []).append((int(w[2]), int(w[3]), *map(float, w[11:15]), float(w[17])))
    out = {}
    for name, rows in kinds.items():
        size = []
        for slot, model, wide, tall, more_wide, more_tall, _ in rows:
            v = np.vstack([p.v for p in dff.read(open('%smodels/grass/grass%d_%d.dff' % (assets.GAME, slot, model + 1), 'rb').read())])
            size.append((np.linalg.norm(v[:, :2], axis=1).max() * (wide + more_wide), v[:, 2].max() * (tall + more_tall)))
        out[name] = Plant(rows, *np.max(size, 0))
    return out


# The collision files

class Entry:
    """One model of a collision file. We change only its triangles. Everything else stays as the bytes of the file: the bounds, spheres,
    boxes, and the mesh for shadows."""

    def __init__(self, data):
        self.data = data
        self.kind = data[:4]
        self.name = data[8:30].split(b'\0')[0].decode('latin1').lower()
        first = struct.unpack_from('<10f', data, 32)
        self.low, self.high = np.array([first[4:7], first[7:10]] if self.kind == b'COLL' else [first[0:3], first[3:6]])
        self.groups = []
        (self._read_old if self.kind == b'COLL' else self._read_new)()

    def _read_old(self):
        b, at = self.data, 72
        at += 4 + 20 * struct.unpack_from('<I', b, at)[0]
        at += 4 + 24 * struct.unpack_from('<I', b, at)[0]
        n = struct.unpack_from('<I', b, at)[0]
        self.boxes = [struct.unpack_from('<6f4B', b, at + 4 + 28 * i) for i in range(n)]
        self.start = at = at + 4 + 28 * n
        n = struct.unpack_from('<I', b, at)[0]
        self.points = np.frombuffer(b, '<f4', 3 * n, at + 4).reshape(-1, 3).astype(float)
        at += 4 + 12 * n
        n = struct.unpack_from('<I', b, at)[0]
        f = np.frombuffer(b, np.dtype([('t', '<u4', 3), ('m', 'u1', 4)]), n, at + 4)
        self.t, self.look = f['t'].astype(int), f['m'].copy()
        self.rest = b[at + 4 + 16 * n:]
        self.mat = self.look[:, 0].astype(int)

    HEADER = '<3H2BI6I'

    def _read_new(self):
        b = self.data
        spheres, boxes, faces, lines, _, flags, *offsets = struct.unpack_from(self.HEADER, b, 72)
        self.flags, self.header = flags, 72 + struct.calcsize(self.HEADER) + {b'COL2': 0, b'COL3': 12, b'COL4': 16}[self.kind]
        shadow = struct.unpack_from('<3I', b, 108) if self.kind != b'COL2' else (0, 0, 0)
        ps, pb, pl, pv, pf, pp = [o + 4 for o in offsets]
        self.boxes = [struct.unpack_from('<6f4B', b, pb + 28 * i) for i in range(boxes)]
        f = np.frombuffer(b, np.dtype([('t', '<u2', 3), ('m', 'u1', 2)]), faces, pf) if faces else np.zeros(0, np.dtype([('t', '<u2', 3), ('m', 'u1', 2)]))
        self.t, self.look = f['t'].astype(int), f['m'].copy()
        self.mat = self.look[:, 0].astype(int)
        n = int(self.t.max()) + 1 if faces else 0
        self.points = np.frombuffer(b, '<i2', 3 * n, pv).reshape(-1, 3) / 128 if n else np.zeros((0, 3))
        if flags & 8 and faces:
            n = struct.unpack_from('<I', b, pf - 4)[0]
            self.groups = [list(struct.unpack_from('<6f2H', b, pf - 4 - 28 * (n - i))) for i in range(n)]
        # The pieces that stay as they are, with the place in the header that has the offset of each.
        self.kept = []
        for count, offset, size, field in ((spheres, ps, 20, 0), (boxes, pb, 28, 1), (lines, pl, 16 if self.kind == b'COL2' else 32, 2)):
            if count:
                self.kept.append((field, b[offset:offset + size * count]))
        assert not lines, '%s has lines in its collision, which we do not copy' % self.name
        if shadow[0]:
            t = np.frombuffer(b, np.dtype([('t', '<u2', 3), ('m', 'u1', 2)]), shadow[0], shadow[2] + 4)
            self.kept.append((7, b[shadow[1] + 4:shadow[1] + 4 + 6 * (int(t['t'].max()) + 1)]))
            self.kept.append((8, b[shadow[2] + 4:shadow[2] + 4 + 8 * shadow[0]]))

    def solid(self):
        """All faces with their surfaces, with the boxes as triangles: (m,3,3) and (m)."""
        out, mat = [self.points[self.t]], [self.mat]
        for b in self.boxes:
            c = np.array([[b[0 if a & 1 else 3], b[1 if a & 2 else 4], b[2 if a & 4 else 5]] for a in range(8)])
            q = ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))
            out.append(np.array([[c[f[0]], c[f[i]], c[f[i + 1]]] for f in q for i in (1, 2)]))
            mat.append(np.full(12, b[6]))
        return np.vstack(out), np.concatenate(mat)

    def replace(self, pieces):
        """pieces: number of a triangle -> [(polygon, surface)]. They come in the place of the triangle, so the groups still fit."""
        points = [tuple(p) for p in np.round(self.points * 128).astype(int)] if self.kind != b'COLL' else [tuple(p) for p in self.points]
        index = {p: i for i, p in reversed(list(enumerate(points)))}
        t, look, first = [], [], []
        for i in range(len(self.t)):
            first.append(len(t))
            if i not in pieces:
                t.append(self.t[i])
                look.append(self.look[i])
                continue
            for polygon, surface in pieces[i]:
                corners = []
                for p in polygon:
                    p = tuple(np.round(p * 128).astype(int)) if self.kind != b'COLL' else tuple(np.float32(p).astype(float))
                    if p not in index:
                        index[p] = len(points)
                        points.append(p)
                    if index[p] not in corners:
                        corners.append(index[p])
                for k in range(1, len(corners) - 1):
                    f = [corners[0], corners[k], corners[k + 1]]
                    a, b, c = np.array([points[j] for j in f], float)
                    if np.linalg.norm(np.cross(b - a, c - a)) > 0:
                        t.append(f)
                        look.append(np.concatenate([[surface], self.look[i][1:]]))
        first.append(len(t))
        self.t, self.look = np.array(t, int), np.array(look, np.uint8)
        self.mat = self.look[:, 0].astype(int)
        self.points = np.array(points, float) / (128 if self.kind != b'COLL' else 1)
        for g in self.groups:
            g[6], g[7] = first[g[6]], first[g[7] + 1] - 1
            p = self.points[self.t[g[6]:g[7] + 1]].reshape(-1, 3)
            g[:3], g[3:6] = np.minimum(g[:3], p.min(0)), np.maximum(g[3:6], p.max(0))

    def write(self):
        most = 65535
        assert len(self.t) <= most and len(self.points) <= most, '%s has too many triangles or points' % self.name
        if self.kind == b'COLL':
            f = np.empty(len(self.t), np.dtype([('t', '<u4', 3), ('m', 'u1', 4)]))
            f['t'], f['m'] = self.t, self.look
            out = self.data[:self.start] + struct.pack('<I', len(self.points)) + self.points.astype('<f4').tobytes()
            out += struct.pack('<I', len(f)) + f.tobytes() + self.rest
        else:
            whole = np.round(self.points * 128).astype(int)
            assert abs(whole).max() < 32768, '%s has points too far from its origin' % self.name
            f = np.empty(len(self.t), np.dtype([('t', '<u2', 3), ('m', 'u1', 2)]))
            f['t'], f['m'] = self.t, self.look
            out, offsets = bytearray(self.data[:self.header]), {}
            for field, data in self.kept + [(3, whole.astype('<i2').tobytes())]:
                offsets[field] = len(out) - 4
                out += data + b'\0' * (-len(data) % 4)
            for g in self.groups:
                out += struct.pack('<6f2H', *g)
            out += struct.pack('<I', len(self.groups)) if self.groups else b''
            offsets[4] = len(out) - 4
            out += f.tobytes()
            struct.pack_into('<H', out, 76, len(f))
            for field, offset in offsets.items():
                struct.pack_into('<I', out, 84 + 4 * field, offset)
        return bytes(out[:4]) + struct.pack('<I', len(out) - 8) + bytes(out[8:])


def entries(b):
    """The models of a collision file, as bytes, and the bytes after the last one."""
    o, out = 0, []
    while o + 32 <= len(b) and b[o:o + 3] == b'COL':
        size = 8 + struct.unpack_from('<I', b, o + 4)[0]
        out.append(b[o:o + size])
        o += size
    return out, b[o:]


# The world with our mod

Placed = collections.namedtuple('Placed', 'name rows position low high ours swapped')  # low, high: its box in the world. swapped: a building that we have in a model of our own


class World:
    """Everything that the game places around our rooms, with the files of a finished mod folder over those of the game."""

    def __init__(self, target):
        self.target, self.files = target, assets.files()
        self.archives = {f: None for f in self.files.found if f.endswith('.col') and f != 'peds.col'}
        for path in glob.glob(glob.escape(target) + '/models/**/*.col', recursive=True):
            self.archives[os.path.basename(path).lower()] = path
        self.where = {}  # model -> [(archive, number in it)]
        self.contents, self._entries = {}, {}
        for archive in self.archives:
            self.contents[archive] = entries(self.archive(archive))
            for i, data in enumerate(self.contents[archive][0]):
                self.where.setdefault(data[8:30].split(b'\0')[0].decode('latin1').lower(), []).append((archive, i))
        self.placed = self._placed()

    def archive(self, name):
        if self.archives[name]:
            with open(self.archives[name], 'rb') as f:
                return f.read()
        return self.files.get(name)

    def _placed(self):
        read = lambda name: open(self.target + '/' + name, encoding='latin1').read().split('\n')
        number_name = {n: m[0] for n, m in assets.models().items()}
        number_name.update({int(q[0]): q[1].strip().lower() for q in (l.split(',') for l in read('data/maps/ar_rooms.ide')) if q[0].strip().isdigit()})
        # We draw a model of our own for one of several placements of a model. The number of the new one is in OSAAddon.ini.
        swaps = [[float(v) for v in l[5:].split(',')] for l in read('OSAAddon.ini') if l.startswith('Swap=')]
        found, out = set(), []
        for number, area, position, quaternion, _ in assets.placements():
            if area not in AREAS:
                continue
            swap = next((k for k, s in enumerate(swaps) if s[0] == number and np.abs(np.subtract(position, s[2:5])).max() < 0.05), None)
            if swap is not None:
                number = int(swaps[swap][1])
                found.add(swap)
            out.append((number_name.get(number), position, quaternion, swap is not None))
        for k, s in enumerate(swaps):
            if k not in found:
                print('note: ground.py finds no model %d at %s, which OSAAddon.ini swaps' % (s[0], s[2:5]))
        count = len(out)
        for q in (l.split(',') for l in read('data/maps/ar_rooms.ipl')):
            if len(q) == 11:
                out.append((q[1].strip().lower(), [float(v) for v in q[3:6]], assets.shown([float(v) for v in q[6:10]], int(q[2])), False))
        placed = []
        for i, (name, position, quaternion, swapped) in enumerate(out):
            if name not in self.where:
                continue
            boxes = [struct.unpack_from('<10f', self.contents[a][0][k], 32) for a, k in self.where[name]]
            boxes = [b[4:10] if self.contents[a][0][k][:4] == b'COLL' else b[:6] for b, (a, k) in zip(boxes, self.where[name])]
            low, high = np.min([b[:3] for b in boxes], 0), np.max([b[3:] for b in boxes], 0)
            rows = assets.matrix(quaternion)
            corners = np.array([[(low, high)[a >> k & 1][k] for k in range(3)] for a in range(8)]) @ rows + position
            placed.append(Placed(name, rows, np.array(position), corners.min(0), corners.max(0), i >= count, swapped))
        self.lows, self.highs = np.array([p.low for p in placed]), np.array([p.high for p in placed])
        return placed

    def near(self, low, high):
        """What has its box in a box of the world."""
        hit = (self.lows < high).all(1) & (self.highs > low).all(1)
        return [self.placed[i] for i in np.flatnonzero(hit)]

    def copies(self, name):
        """The collision of a model in every archive that has it."""
        for key in self.where[name]:
            if key not in self._entries:
                self._entries[key] = Entry(self.contents[key[0]][0][key[1]])
            yield key, self._entries[key]

    @functools.lru_cache(None)
    def mesh(self, name):
        """The visible faces of a model: (m,3,3) and the textures (m)."""
        path = '%s/models/gta3.img/%s.dff' % (self.target, name)
        if not os.path.exists(path) and name + '.dff' not in self.files.found:
            return np.zeros((0, 3, 3)), np.zeros(0, object)
        parts = [p for p in dff.read(open(path, 'rb').read() if os.path.exists(path) else self.files.get(name + '.dff')) if len(p.t)]
        if not parts:
            return np.zeros((0, 3, 3)), np.zeros(0, object)
        return np.vstack([p.v[p.t] for p in parts]), np.concatenate([np.array([str(m['texture']) for m in p.materials], object)[p.mat] for p in parts])


# The rooms

class Room:
    """The outline of a room: a box that is turned around the vertical axis. half: half its sizes, without MARGIN."""

    def __init__(self, name, space, part):
        self.name = name
        x, y, degrees, a, b, low, high = space
        side, down = (0, 0) if part else (SPACE_SIDE, SPACE_DOWN)
        self.half = np.array([a - side, b - side])
        self.floor, self.ceiling = low + down, high - side
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        self.rows, self.middle = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]), np.array([x, y, 0])
        self.low, self.high = np.array([*-self.half - MARGIN, self.floor - UNDER]), np.array([*self.half + MARGIN, self.ceiling])
        reach = np.abs(self.rows[:2, :2]).T @ self.high[:2]
        self.box = np.array([*self.middle[:2] - reach, self.low[2]]), np.array([*self.middle[:2] + reach, self.high[2]])

    def local(self, points):
        return (points - self.middle) @ self.rows.T

    def world(self, points):
        return np.asarray(points) @ self.rows + self.middle

    def points(self, more=0.0):
        """The points of a grid over the room, in the world, as (n,2)."""
        a, b = [np.arange(-h - more + STEP / 2, h + more, STEP) for h in self.half]
        a, b = np.meshgrid(a, b)
        return self.world(np.stack([a.ravel(), b.ravel(), 0 * a.ravel()], 1))[:, :2]


def rooms(target):
    """The rooms and parts from the settings of the add-on. The line before a room has its name, and the parts come after all rooms."""
    out, name = [], None
    for line in open(target + '/AppRecipes.WalkInRooms.ini', encoding='latin1'):
        if line.startswith('; '):
            name = line[2:].strip()
        elif line.startswith('Space='):
            space = [float(v) for v in line[6:].split(',')]
            if name is None:
                around = min((r for r in out if not r.part), key=lambda r: np.linalg.norm(r.middle[:2] - space[:2]))
                out.append(Room(around.name, space, True))
            else:
                out.append(Room(name, space, False))
            out[-1].part = name is None
            name = None
    return out


# The yards

# The box around a room can have a yard in it, for example beside a building with the plan of an L, and its grass stays. We leave out only
# rectangles of at least LEAST_YARD square metres that have the sky above the ground everywhere, also MARGIN around them.
LEAST_YARD, MOST_YARDS = 3.0, 6
COVER = 0.3  # metres over the ground. A roof or a floor is higher, a second layer of ground is lower


def boxes(world, room, surfaces=None, reach=MARGIN, height=0.0):
    """The outline of a room in its own coordinates, as [(low, high)], without its yards. surfaces: only the ground with these numbers.

    reach, height: how far and how high the leaves of a plant go from its root. With a reach over MARGIN, the outline also has the ground
    around the room from which a leaf can come through the wall and over a floor."""
    more = np.array([reach - MARGIN, reach - MARGIN, 0])
    low, high = room.low - more, room.high + more
    near = world.near(room.box[0] - reach, room.box[1] + reach)
    tri, mat, plants, _ = solid(world, near)
    ground = tri[plants if surfaces is None else plants & np.isin(mat, surfaces)]
    ground = ground[_touches(room.local(ground), low, high)]
    if not len(ground):
        return []
    size = np.ceil((high - low)[:2] / STEP).astype(int)
    cell = (high - low)[:2] / size
    at = np.stack(np.meshgrid(*[np.arange(n) + 0.5 for n in size], indexing='ij'), 2).reshape(-1, 2) * cell + low[:2]
    xy = room.world(np.c_[at, 0 * at[:, 0]])[:, :2]
    point, z, _ = columns(ground, xy)
    ok = (z > low[2]) & (z < high[2])
    point, z = point[ok], z[ok]
    yard = np.zeros(len(xy), bool)
    yard[point] = True

    # Ground under a roof or over a floor is inside, with MARGIN around it.
    seen = [(world.mesh(p.name)[0].reshape(-1, 3) @ p.rows + p.position).reshape(-1, 3, 3) for p in near]
    highest, lowest = np.full(len(xy), -np.inf), np.full(len(xy), np.inf)
    over, h, _ = columns(np.vstack([tri, *seen]), xy)
    np.maximum.at(highest, over, h)
    under, h = floors(world, room, xy, growing_too=False)
    np.minimum.at(lowest, under, h)
    outline = (abs(at) < room.half + MARGIN).all(1)
    inside = np.zeros(len(xy), bool)
    inside[point[(highest[point] > z + COVER) | (lowest[point] < z)]] = True
    taken = _around((inside & outline).reshape(size), MARGIN / cell)

    if reach > MARGIN:
        # A leaf comes into the room when the ground beside the wall is high enough.
        top = np.full(len(xy), -np.inf)
        np.maximum.at(top, point, z)
        under, h = roofed_floors(world, room, xy)
        within = (abs(at[under]) < room.half).all(1)
        for floor in np.unique(np.floor(h[within] / STEP)):
            here = np.zeros(len(xy), bool)
            here[under[within][np.floor(h[within] / STEP) == floor]] = True
            taken |= _around(here.reshape(size), reach / cell) & (top + height > floor * STEP).reshape(size)

    whole, yard = [(low, high)], yard.reshape(size)
    # A cell without ground that grows can be in a yard or not. The ring around the outline has much land to leave as it is.
    for _ in range(MOST_YARDS if reach <= MARGIN else 2 * MOST_YARDS):
        gain, first, last = _largest(yard & ~taken, taken)
        if gain * cell.prod() < LEAST_YARD:
            break
        yard[first[0]:last[0], first[1]:last[1]] = False
        a, b = np.array([*low[:2] + first * cell, -np.inf]), np.array([*low[:2] + last * cell, np.inf])
        whole = [piece for box in whole for piece in _without(box, a, b)]
    return whole


def _around(cells, reach):
    """The cells within a distance of a true cell. reach: the distance in cells of each direction."""
    a, b = [int(np.ceil(r)) for r in reach]
    wide, out = np.pad(cells, ((a, a), (b, b))), np.zeros(cells.shape, bool)
    for i in range(-a, a + 1):
        # The nearest edges of two cells are one cell closer than their middles.
        far = 1 - (max(abs(i) - 1, 0) / reach[0]) ** 2
        k = min(int(np.sqrt(max(far, 0)) * reach[1]) + 1, b)
        row = np.cumsum(np.pad(wide, ((0, 0), (1, 0))), 1)[a + i:a + i + cells.shape[0]]
        n = cells.shape[1]
        out |= row[:, b + k + 1:b + k + 1 + n] > row[:, b - k:b - k + n]
    return out


def _touches(tri, low, high):
    return (tri.max(1) > low).all(1) & (tri.min(1) < high).all(1)


def _largest(good, bad):
    """The rectangle of cells without a bad one that has the most good ones: (how many, first cell, cell after the last)."""
    if good.shape[1] < good.shape[0]:
        gain, first, last = _largest(good.T, bad.T)
        return gain, first[::-1], last[::-1]
    best = 0, np.zeros(2, int), np.zeros(2, int)
    for top in range(len(good)):
        count, blocked = np.zeros(good.shape[1], int), np.zeros(good.shape[1], bool)
        for bottom in range(top, len(good)):
            count, blocked = count + good[bottom], blocked | bad[bottom]
            edges = np.flatnonzero(np.concatenate([[True], blocked, [True]]))
            total = np.concatenate([[0], np.cumsum(count)])
            gains = total[edges[1:] - 1] - total[edges[:-1]]
            k = int(np.argmax(gains))
            if gains[k] > best[0]:
                best = int(gains[k]), np.array([top, edges[k]]), np.array([bottom + 1, edges[k + 1] - 1])
    return best


def _without(box, low, high):
    """The parts of a box outside of a rectangle, as boxes."""
    a, b = [np.array(v, float) for v in box]
    if (np.minimum(b, high)[:2] - np.maximum(a, low)[:2] <= 1e-9).any():
        return [box]
    out = []
    for axis in (0, 1):
        for value, below in ((low[axis], True), (high[axis], False)):
            if a[axis] < value < b[axis]:
                c, d = a.copy(), b.copy()
                (d if below else c)[axis] = (a if below else b)[axis] = value
                out.append((c, d))
    return out


# The change

def _pieces(triangle, surface, outlines):
    """Cut one triangle, in the coordinates of its model, along the outlines [(rows, origin, low, high)]. None when all of it is outside."""
    outside, inside = [triangle], []
    for rows, origin, low, high in outlines:
        left = []
        for polygon in outside:
            q = (polygon - origin) @ rows.T
            rest, out = q, []
            for axis in range(3):
                for value, below in ((low[axis], False), (high[axis], True)):
                    if len(rest) >= 3:
                        rest, other = cut._split(rest, axis, value, below)
                        if len(other) >= 3:
                            out.append(other)
            if len(rest) >= 3 and _area(rest) > LEAST and (rest.max(0) > low + EDGE).all() and (rest.min(0) < high - EDGE).all():
                inside.append(rest @ rows + origin)
                left += [p @ rows + origin for p in out]
            else:
                left.append(polygon)
        outside = left
    return [(p, surface) for p in outside] + [(p, barren(surface)) for p in inside] if inside else None


LEAST = 1e-3  # square metres. A smaller piece inside a room grows no plant
EDGE = 0.015  # metres. The files have points in steps of 1/128 m, so a cut can be this much beside the outline


def _area(polygon):
    return np.linalg.norm(sum(np.cross(polygon[k] - polygon[0], polygon[k + 1] - polygon[0]) for k in range(1, len(polygon) - 1))) / 2


def clear(target, whole_plants=False):
    """Change the collision in a finished mod folder. Return [(archive, model, triangles before, after, bytes before, after)].

    whole_plants: also take the plants from the ground around a room whose leaves would come through the wall. This leaves a strip without
    grass along those walls."""
    world = World(target)
    assert not glob.glob(glob.escape(target) + '/models/gta3.img/*.ipl'), 'ground.py reads our placements only from ar_rooms.ipl, and not from streamed map files'
    outlines = {}  # model -> [(rows, origin, low, high, surfaces)], the box in its own coordinates
    for room in rooms(target):
        kinds = [(None, MARGIN, 0.0)]
        if whole_plants:
            most = max(p.reach for p in plants().values())
            around = solid(world, world.near(room.box[0] - most, room.box[1] + most))
            for surface in np.unique(around[1][around[2]]):
                plant = plants().get(names()[surface])
                if plant and plant.reach > MARGIN:
                    kinds.append(([surface], plant.reach, plant.height))
        for surfaces, reach, height in kinds:
            frames = [(p.name, room.rows @ p.rows.T, (room.middle - p.position) @ p.rows.T) for p in world.near(room.box[0] - reach, room.box[1] + reach)]
            for low, high in boxes(world, room, surfaces, reach, height):
                for name, rows, origin in frames:
                    outlines.setdefault(name, []).append((rows, origin, low, high, surfaces))
    changed, report = {}, []
    for name, cuts in outlines.items():
        for key, entry in world.copies(name):
            pieces = {}
            for i in np.flatnonzero(growing()[entry.mat]):
                corners = entry.points[entry.t[i]]
                near = [b[:4] for b in cuts if (b[4] is None or entry.mat[i] in b[4]) and ((q := (corners - b[1]) @ b[0].T).max(0) > b[2]).all() and (q.min(0) < b[3]).all()]
                new = near and _pieces(corners, int(entry.mat[i]), near)
                if new:
                    pieces[int(i)] = new
            if pieces:
                before = len(entry.t), len(entry.data)
                entry.replace(pieces)
                changed.setdefault(key[0], {})[key[1]] = data = entry.write()
                report.append((key[0], name, before[0], len(entry.t), before[1], len(data)))
    count = collections.Counter(p.name for p in world.placed)
    for name in sorted({r[1] for r in report}):
        if count[name] > 1:
            print('note: %s is on the map %d times, and all of them get the changed ground' % (name, count[name]))
    for archive, new in changed.items():
        models, end = world.contents[archive]
        path = world.archives[archive] or '%s/models/gta3.img/%s' % (target, archive)
        data = b''.join(new.get(i, m) for i, m in enumerate(models))
        # Files from an archive of the game end with zeros up to a full sector.
        open(path, 'wb').write(data + (end if len(end) < 4 else b''))
    return report


# Check A: no surface that grows plants is at the floor of a room

LEVEL = 0.9  # the upward part of the direction of a floor
OVER = 1.0  # metres over a floor
HEAD = 1.0  # metres of free space over a floor, up to the ceiling


def columns(tri, xy):
    """Where vertical lines go through triangles: (number of the line, height, number of the triangle), three arrays."""
    if not len(tri):
        return np.zeros(0, int), np.zeros(0), np.zeros(0, int)
    a, b, c = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    area = b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0]
    # The lines are sorted into square cells, so that each triangle meets only the lines of the cells under it.
    start, wide = xy.min(0), 2 * STEP
    cells = np.floor((xy - start) / wide).astype(int)
    size = cells.max(0) + 1
    order = np.lexsort((cells[:, 1], cells[:, 0]))
    first = np.searchsorted((cells[:, 0] * size[1] + cells[:, 1])[order], np.arange(size[0] * size[1] + 1))
    low = np.floor((tri[:, :, :2].min(1) - start) / wide).astype(int)
    high = np.floor((tri[:, :, :2].max(1) - start) / wide).astype(int)
    use = np.flatnonzero((abs(area) > 1e-6) & (high >= 0).all(1) & (low < size).all(1))
    low, high = np.maximum(low[use], 0), np.minimum(high[use], size - 1)
    out = [], [], []
    for part in np.array_split(np.arange(len(use)), len(use) // 2000 + 1):
        n = (high - low + 1)[part]
        f, k = _expand(n.prod(1))
        cell = (low[part[f], 0] + k // n[f, 1]) * size[1] + low[part[f], 1] + k % n[f, 1]
        g, k = _expand(first[cell + 1] - first[cell])
        point, t = order[first[cell[g]] + k], use[part[f[g]]]
        x, y = (xy[point] - a[t, :2]).T
        u, w = (x * c[t, 1] - y * c[t, 0]) / area[t], (y * b[t, 0] - x * b[t, 1]) / area[t]
        hit = (u >= 0) & (w >= 0) & (u + w <= 1)
        point, t, u, w = point[hit], t[hit], u[hit], w[hit]
        for list_, values in zip(out, (point, a[t, 2] + u * b[t, 2] + w * c[t, 2], t)):
            list_.append(values)
    return tuple(np.concatenate(x) for x in out)


def _expand(counts):
    """For counts (2, 3): the arrays (0, 0, 1, 1, 1) and (0, 1, 0, 1, 2)."""
    which = np.repeat(np.arange(len(counts)), counts)
    return which, np.arange(len(which)) - np.repeat(np.cumsum(counts) - counts, counts)


def solid(world, placed):
    """The solid faces of placed models in the world, their surfaces, whether plants can grow on them, and the number of the model."""
    tri, mat, plants, which = [np.zeros((0, 3, 3))], [np.zeros(0, int)], [np.zeros(0, bool)], [np.zeros(0, int)]
    for n, p in enumerate(placed):
        for _, entry in world.copies(p.name):
            t, m = entry.solid()
            tri.append((t.reshape(-1, 3) @ p.rows + p.position).reshape(-1, 3, 3))
            mat.append(m)
            plants.append(growing()[m] & (np.arange(len(m)) < len(entry.t)))  # nothing grows on boxes
            which.append(np.full(len(m), n))
    return [np.concatenate(x) for x in (tri, mat, plants, which)]


def level(tri):
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    return abs(n[:, 2]) > LEVEL * np.linalg.norm(n, axis=1)


def changed_buildings(target):
    """The names of the models of the game that our mod has in a changed form."""
    return {n for n in (os.path.basename(f)[:-4].lower() for f in glob.glob(glob.escape(target) + '/models/gta3.img/*.dff')) if n + '.dff' in assets.files().found}


def floors(world, room, xy, more=0.0, growing_too=True):
    """The floors of a room at points: (number of the point, height). Made of triangles or boxes, of our models or of the changed building.
    A table top counts too, which does no harm. growing_too: also floors on which plants grow."""
    changed = changed_buildings(world.target)
    ours = [p for p in world.near(room.box[0] - more, room.box[1] + more) if p.ours or p.name in changed or p.name.startswith('ar_')]
    tri, _, plants, _ = solid(world, ours)
    point, z, _ = columns(tri[level(tri) & (growing_too | ~plants)], xy)
    ok = (z > room.floor - 0.3) & (z < room.ceiling - HEAD)
    return point[ok], z[ok]


def roofed_floors(world, room, xy):
    """The floors of a room at points, as in floors(). A floor on which plants grow counts only under a roof, because in the open it is the
    land around the room."""
    point, z = floors(world, room, xy, growing_too=False)
    i, h = floors(world, room, xy)
    above, height, _ = columns(solid(world, world.near(*room.box))[0], xy)
    roof = np.full(len(xy), -np.inf)
    np.maximum.at(roof, above, height)
    under = roof[i] > h + COVER
    return np.append(point, i[under]), np.append(z, h[under])


def check_collision(target, world=None):
    """[(place, model, surface, square metres, lowest and highest height over the floor)] of what still grows in a room."""
    world, out = world or World(target), []
    for room in rooms(target):
        xy = room.points()
        point, z = roofed_floors(world, room, xy)
        placed = world.near(room.box[0], room.box[1] + (0, 0, OVER))
        tri, mat, plants, which = solid(world, placed)
        if not len(point):
            print('note: ground.py finds no floor in ' + room.name)
            continue
        tri, mat, which = tri[plants], mat[plants], which[plants]
        found = {}
        for i, h, f in zip(*columns(tri, xy)):
            over = h - z[point == i]
            over = over[(over > -UNDER) & (over < OVER)]
            if len(over):
                found.setdefault((placed[which[f]].name, names()[mat[f]]), {})[i] = over[np.argmin(abs(over))]
        for (name, surface), spots in found.items():
            h = list(spots.values())
            out.append((room.name + (' (part)' if room.part else ''), name, surface, len(spots) * STEP ** 2, min(h), max(h)))
    return out


# Check B: nothing of the map comes through a floor that people see

FLICKER = 0.02  # metres under a floor. Two faces this close flicker from far away
HIGHEST = 0.25  # metres over a floor. Ground that rises more also passes these heights, and the rest are things
BURIED = 0.6  # metres under one of our faces. Ground this close under a floor of ours is not visible
SLOPE = 0.5  # the upward part of the direction of ground


def _seen_from_above(world, placed):
    """The visible faces that look up: the triangles in the world, the number of the model, and the texture."""
    tri, which, texture = [np.zeros((0, 3, 3))], [np.zeros(0, int)], [np.zeros(0, object)]
    for n, p in enumerate(placed):
        t, name = world.mesh(p.name)
        t = (t.reshape(-1, 3) @ p.rows + p.position).reshape(-1, 3, 3)
        up = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        ok = up[:, 2] > SLOPE * np.linalg.norm(up, axis=1)
        tri.append(t[ok])
        which.append(np.full(ok.sum(), n))
        texture.append(name[ok])
    return [np.concatenate(x) for x in (tri, which, texture)]


def check_visible(target, world=None):
    """[(place, model, texture, square metres, lowest and highest height over the floor, x, y)] of visible ground in the floors of the rooms.
    A place in which the building itself has the floor is checked against the ground only."""
    world, out = world or World(target), []
    far = {m[0] for m in assets.models().values() if 'lod' in m[0] and m[2] >= 300}
    changed = changed_buildings(target)
    for room in rooms(target):
        xy = room.points(-EDGE_OF_ROOM)
        placed = [p for p in world.near(*room.box) if p.name not in far]
        building = np.array([p.swapped or p.name in changed for p in placed])
        ours = np.array([p.ours or p.name.startswith('ar_') and not p.swapped for p in placed]) & ~building
        tri, which, texture = _seen_from_above(world, placed)
        # A floor is a visible level face of ours, or of the building, on which people stand under a roof.
        stand, height = floors(world, room, xy)
        point, z, face = columns(tri, xy)
        roof = np.full(len(xy), -np.inf)
        for faces in (tri, solid(world, placed)[0]):
            above, h, _ = columns(faces, xy)
            np.maximum.at(roof, above, h)
        of = which[face]
        is_level = level(tri)[face]
        solid_at = collections.defaultdict(list)
        for i, h in zip(stand, height):
            solid_at[i].append(h)
        found = {}
        on_floor = np.array([bool(l and (o or b)) and roof[i] > h + HEAD and any(abs(h - k) < 0.03 for k in solid_at[i])
                             for i, h, l, o, b in zip(point, z, is_level, ours[of], building[of])], bool)
        order = np.argsort(point, kind='stable')
        starts = np.searchsorted(point[order], np.arange(len(xy) + 1))
        for i in range(len(xy)):
            k = order[starts[i]:starts[i + 1]]
            for f in k[on_floor[k]]:
                others = k[~ours[of[k]] & (of[k] != of[f]) & (~building[of[k]] | ours[of[f]])]
                over = z[others] - z[f]
                for g, h in zip(others, over):
                    if -FLICKER < h < HIGHEST:
                        # Something of ours on top of it, for example a higher floor, hides it.
                        if not (ours[of[k]] & (z[k] > z[g] + FLICKER) & (z[k] < z[g] + BURIED)).any():
                            found.setdefault((placed[of[g]].name, texture[face[g]]), {})[i] = h
        for (name, image), spots in found.items():
            # The spot in the middle of what we found.
            h, at = list(spots.values()), xy[list(spots)]
            at = at[np.argmin(np.linalg.norm(at - at.mean(0), axis=1))]
            out.append((room.name, name, image, len(spots) * STEP ** 2, min(h), max(h), *at))
    return out


EDGE_OF_ROOM = 0.05


# What check B finds that is right as it is: (place, model) -> why.
UNDER_FLOOR = 'the old floor or pavement is at least 7 mm under our whole floor, and nobody sees it through the floor'
SILL = 'a narrow strip in a window sill or door step, where the building and our frame meet'
OUTSIDE = 'the game has it like this outside of the room'
EXPLAINED = {
    ('BarnDance', 'sjmoldbarn04'): UNDER_FLOOR,
    ('CostumeHouseLS', 'fredblock_lawn'): UNDER_FLOOR,
    ('Moonshiner', 'logcabinn01'): UNDER_FLOOR,
    ('ObservatoryLS', 'griffithoblas'): UNDER_FLOOR,
    ('OldStripBarLV', 'vegasnroadsp08203'): UNDER_FLOOR,
    ('ScarecrowBarn', 'cuntwland47b'): UNDER_FLOOR,
    ('TruckStopShop', 'cw_tsblock'): UNDER_FLOOR,
    ('QuickWeddingLV', 'wddngchpl02_lvs'): SILL,  # the high window over the canopy
    ('TaxiFlatLS', 'indusland2_las2'): OUTSIDE,  # the grass at the porch
    ('ForestCabin', 'logcabinnlogs'): SILL,  # a log of the outer wall before a window
    ('AdobeBarrancas', 'des_adobech'): SILL,  # the high window over the altar
    ('DesertRocks', 'ar_rk_shack'): SILL,
    ('DinerBlueberry', 'cuntyeland04'): SILL,
    ('FarmFernRidge', 'ar_farm_house'): SILL,
    ('HoneyHouse', 'cunteground21'): SILL,
    ('LastLesson', 'ar_school_house'): SILL,
    ('LilProbeInn', 'des_ufoinn'): SILL,
    ('PizzaPalomino', 'sw_block01a'): SILL,
    ('ProspectorMine', 'des_westrn7_02'): SILL,
    ('HousePalomino', 'cewirestown01'): OUTSIDE,  # the floor of the closed garage
    ('HouseTierraRobada', 'sw_bit_02'): OUTSIDE,  # the hill covers a part of the porch
    ('HouseVenturasWest', 'shabbyhouse03_lvs'): OUTSIDE,  # the lawn between two houses
    ('PlaneHome', 'ne_bit_07'): OUTSIDE,  # the desert at the lower edge of the hull
    ('PostOfficeDesert', 'n_bit_09'): OUTSIDE,  # the pavement before the door
    ('SnakeFarm', 's_bit_10'): OUTSIDE,  # the desert at the back door
    ('TaxiDepotLV', 'vegassland36'): OUTSIDE,  # the ground behind the closed gate
    ('RodeoAuction', 'sm_bevhiltreepv'): OUTSIDE,  # the grid around a tree on the pavement, 2 m before the front
    ('TrailerMontgomery', 'ar_trailmontg'): 'the wheels of the trailer, inside the cupboards over them',
    ('BottledShips', 'packing_carates2'): 'the bottom of a crate that stands in the room',
    ('HouseTierraRobada', 'ar_door_front'): 'the lower edge of a door panel',
    ('PoliceDillimore', 'gen_roofbit1'): 'a part of the roof',
    ('PoliceDillimore', 'sw_copshop'): 'a part of the roof',
}
LEAST_FOUND = 3  # points of the grid. One or two are the edge of a wall or a door


def finish(target, whole_plants=False):
    """Change the ground in a finished mod folder and run both checks. build.py calls this when all files of the folder are there."""
    report = clear(target, whole_plants)
    world = World(target)
    problems = ['%s: %s grows on %s under or over %.1f m2 of floor' % (place, surface, model, area)
                for place, model, surface, area, _, _ in check_collision(target, world)]
    problems += ['%s: %s with %s is at the floor on %.1f m2 near %.1f %.1f, from %.3f to %.3f m over it' % (place, model, image, area, x, y, low, high)
                 for place, model, image, area, low, high, x, y in check_visible(target, world)
                 if area >= LEAST_FOUND * STEP ** 2 and (place, model) not in EXPLAINED]
    assert not problems, 'the ground comes into the rooms:\n' + '\n'.join(problems)
    print('%d models with ground under %d rooms changed, the largest collision archive has %d bytes' % (
        len(report), len(rooms(target)), max((os.path.getsize(f) for f in glob.glob(glob.escape(target) + '/models/gta3.img/*.col')), default=0)))
    return report


if __name__ == '__main__':
    words = [a for a in sys.argv[1:] if a not in ('check', '--whole-plants')]
    if 'check' in sys.argv:
        for row in check_collision(words[0]):
            print('grows    %-24s %-20s %-20s %6.1f m2, %.2f to %.2f m over the floor' % row)
        for row in check_visible(words[0]):
            print('visible  %-24s %-20s %-20s %6.1f m2, %.3f to %.3f m over the floor, near %.1f %.1f%s' % (*row, '  (explained)' if row[:2] in EXPLAINED else ''))
    else:
        for row in finish(words[0], '--whole-plants' in sys.argv):
            print('%-18s %-20s %5d -> %5d triangles, %6d -> %6d bytes' % row)
