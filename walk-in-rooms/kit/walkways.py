"""Whether people can walk through a place: between every two doors of a floor, and from each door to the save point and the wardrobe,
there must be a way that is 0.9 m wide and not much longer than the way through the empty room.

The room from above, in cells. Walls are what is solid at the height of the legs and above the doors. Everything else that is solid at the
height of the body is furniture, and the empty room is the room without it. People stay under a ceiling or a roof."""
import heapq
import math
import re

import numpy as np
from PIL import Image, ImageDraw

CELL = 0.05
FURNITURE = 0.42  # metres that the middle of the body keeps from it. With the width of a cell, a way of 0.9 m is open.
DOORWAY = 0.38  # the same from a wall next to a door, and everywhere in the empty room, so that a doorway of 0.89 m is open
NEAR_DOOR = 0.6
LONGER = 1.3
SLACK = 0.15  # metres that the rounding to cells can add to a way
LEGS, WAIST, BODY, ABOVE = (0.3, 0.6), 1.6, (0.3, 1.6), (2.2, 2.35)
CEILING = 8.0


def targets(ini):
    """[(what, point)] that people must reach: the save point and the wardrobe."""
    out = []
    for name, text in re.findall(r'^\[(\w+)\.\w+\]\n((?:(?!\[).*\n?)*)', ini, re.M):
        if name == 'SavePoint':
            out += [('the save point', np.array([float(v) for v in m.split(',')[:3]])) for m in re.findall(r'^Pickup=(.*)$', text, re.M)]
        if re.search(r'^Virtual=WARROBE', text, re.M):
            anchor = (re.findall(r'^Sub1Anchor=(.*)$', text, re.M) or re.findall(r'^Anchor=(.*)$', text, re.M))[0]
            out.append(('the wardrobe', np.array([float(v) for v in anchor.split(',')[3:6]])))
    return out


class Grid:
    def __init__(self, low, high):
        self.low = np.asarray(low, float)[:2]
        self.shape = tuple(int(v) for v in np.ceil((np.asarray(high)[:2] - self.low) / CELL))

    def draw(self, triangles, z0, z1):
        """The cells under the parts of triangles between two heights."""
        picture = Image.new('1', self.shape[::-1])
        pen = ImageDraw.Draw(picture)
        inside = triangles[(triangles[:, :, 2].max(1) >= z0) & (triangles[:, :, 2].min(1) <= z1)]
        for t in inside:
            polygon = _clip(_clip(list(t), z0, 1), z1, -1)
            if polygon:
                q = [(float(y), float(x)) for x, y in (np.array(polygon)[:, :2] - self.low) / CELL - 0.5]
                if len(q) > 2:
                    pen.polygon(q, fill=1, outline=1)
                else:
                    pen.line(q, fill=1)
        return np.array(picture, bool)

    def cell(self, point):
        return tuple(int(v) for v in np.floor((np.asarray(point)[:2] - self.low) / CELL))

    def nearest(self, free, point, reach):
        i, j = self.cell(point)
        r = int(reach / CELL)
        cells = [(math.hypot(a - i, b - j), a, b) for a in range(max(i - r, 0), min(i + r + 1, self.shape[0]))
                 for b in range(max(j - r, 0), min(j + r + 1, self.shape[1])) if free[a, b]]
        best = min(cells, default=None)
        return None if best is None or best[0] > r else best[1:]


def _clip(polygon, z, side):
    out = []
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        ina, inb = (a[2] - z) * side >= 0, (b[2] - z) * side >= 0
        if ina:
            out.append(a)
        if ina != inb:
            out.append(a + (b - a) * (z - a[2]) / (b[2] - a[2]))
    return out


def _grown(mask, radius):
    r = int(radius / CELL)
    out = mask.copy()
    wide = np.pad(mask, r)
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            if i * i + j * j <= (radius / CELL) ** 2:
                out |= wide[r + i:r + i + mask.shape[0], r + j:r + j + mask.shape[1]]
    return out


def _distances(free, start):
    """The length of the shortest way in metres from a cell to every other one."""
    rows, columns = free.shape
    open_ = bytearray(np.pad(free, 1).tobytes())
    wide = columns + 2
    found = [math.inf] * len(open_)
    first = (start[0] + 1) * wide + start[1] + 1
    found[first] = 0.0
    queue = [(0.0, first)]
    steps = [(1, 1.0), (-1, 1.0), (wide, 1.0), (-wide, 1.0), (wide + 1, 1.4142), (wide - 1, 1.4142), (-wide + 1, 1.4142), (-wide - 1, 1.4142)]
    while queue:
        d, at = heapq.heappop(queue)
        if d > found[at]:
            continue
        for step, length in steps:
            to = at + step
            if open_[to] and d + length < found[to]:
                found[to] = d + length
                heapq.heappush(queue, (d + length, to))
    return np.array(found).reshape(rows + 2, wide)[1:-1, 1:-1] * CELL


def problems(things, doors, goals, maps=None):
    """doors: swings.Door of every door that swings. goals: see targets(). maps: a list that gets the cells of each floor, for picture()."""
    out = []
    leaves = [d.thing for d in doors]
    floors = []
    for d in sorted(doors, key=lambda d: d.hinge[2]):
        if not floors or d.hinge[2] - floors[-1][-1].hinge[2] > 0.6:
            floors.append([])
        floors[-1].append(d)
    for floor in floors:
        z = float(np.median([d.hinge[2] for d in floor]))
        mine = [(what, p) for what, p in goals if z - 0.6 < p[2] < z + 2.2]
        middles = [d.at(0, d.length / 2) for d in floor]
        points = np.array(middles + [p for _, p in mine])
        grid = Grid(points.min(0) - 7, points.max(0) + 7)
        near = lambda t: (t[:, :, :2].max(1) > grid.low).all(1) & (t[:, :, :2].min(1) < grid.low + np.array(grid.shape) * CELL).all(1) \
            & (t[:, :, 2].max(1) > z) & (t[:, :, 2].min(1) < z + CEILING)
        solid, seen = [np.zeros((0, 3, 3))], [np.zeros((0, 3, 3))]
        for thing in things:
            if thing in leaves:
                continue
            tri = np.asarray(thing.solid(), float).reshape(-1, 3, 3)
            solid.append(tri[near(tri)])
            for p in thing.parts:
                if len(p.t):
                    tri = thing.world(p.v)[p.t]
                    seen.append(tri[near(tri)])
        solid, seen = np.vstack(solid), np.vstack(seen)
        walls = (grid.draw(solid, z + LEGS[0], z + LEGS[1]) | grid.draw(seen, z + LEGS[0], z + LEGS[1])) \
            & _grown(grid.draw(solid, z + ABOVE[0], z + ABOVE[1]) | grid.draw(seen, z + ABOVE[0], z + ABOVE[1]), 2 * CELL)
        furniture = grid.draw(solid, z + BODY[0], z + BODY[1]) & ~_grown(walls, 2 * CELL)
        inside = grid.draw(seen, z + ABOVE[0], z + CEILING)
        X, Y = np.meshgrid(grid.low[0] + (np.arange(grid.shape[0]) + 0.5) * CELL, grid.low[1] + (np.arange(grid.shape[1]) + 0.5) * CELL, indexing='ij')
        at_door = np.zeros(grid.shape, bool)
        for m in middles:
            at_door |= np.hypot(X - m[0], Y - m[1]) < NEAR_DOOR
        narrow = _grown(walls, DOORWAY)
        empty = inside & ~narrow
        full = inside & ~_grown(furniture, FURNITURE) & ~np.where(at_door, narrow, _grown(walls, FURNITURE))
        sides = []  # (name, point) of each side of a door that is inside
        for d, m in zip(floor, middles):
            across = d.at(0, d.length / 2, 0, 1) - m
            for side, way in (('a', 1), ('b', -1)):
                p = m + across * 0.55 * way
                i, j = grid.cell(p)
                if inside[i, j]:
                    sides.append((d, 'the door at %.1f, %.1f (side %s)' % (m[0], m[1], side), p))
        ends = []
        for d, what, p in sides:
            cell = grid.nearest(empty, p, 0.3)
            if cell:
                ends.append((d, what, p, cell, 0.5))
        for what, p in mine:
            cell = grid.nearest(empty, p, 0.9)
            if cell:
                ends.append((None, what, p, cell, 0.9))
            else:
                out.append('%s at %.1f, %.1f cannot be judged: it is not inside a room' % (what, p[0], p[1]))
        if maps is not None:
            maps.append((grid, inside, walls, furniture, empty, full, ends, at_door, narrow))
        bad = []
        for n, (d, what, p, cell, reach) in enumerate(ends):
            if d is None:
                continue
            without = _distances(empty, cell)
            start = grid.nearest(full, p, 0.45)
            furnished = _distances(full, start) if start else None
            for k, (e, other, q, goal, far) in enumerate(ends):
                if e is d or e is not None and k < n:
                    continue
                shortest = without[goal]
                if not math.isfinite(shortest):
                    continue
                to = grid.nearest(full, q, far)
                way = furnished[to] if start and to else math.inf
                if way > LONGER * shortest + SLACK:
                    bad.append((shortest, what, other, way))
        for shortest, what, other, way in sorted(bad):
            out.append('from %s to %s there is %s' % (what, other, 'no way of 0.9 m' if not math.isfinite(way)
                                                      else 'a way of %.1f m instead of %.1f m' % (way, shortest)))
    return out


def picture(grid, inside, walls, furniture, empty, full, ends, *_):
    """A floor from above, north up: walls black, furniture brown, where the body fits white, where it fits only without furniture pink."""
    colours = np.full(grid.shape + (3,), 90, np.uint8)
    colours[inside] = (190, 190, 190)
    colours[empty] = (250, 170, 170)
    colours[full] = (255, 255, 255)
    colours[furniture] = (140, 90, 40)
    colours[walls] = (0, 0, 0)
    out = Image.fromarray(colours.transpose(1, 0, 2)[::-1])
    out = out.resize((out.width * 3, out.height * 3), Image.NEAREST)
    pen = ImageDraw.Draw(out)
    for _, what, p, _, _ in ends:
        x, y = (np.asarray(p)[:2] - grid.low) / CELL * 3
        y = out.height - y
        pen.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(0, 90, 255))
        pen.text((x + 6, y - 6), what.replace('the door at ', ''), fill=(0, 0, 160))
    return out
