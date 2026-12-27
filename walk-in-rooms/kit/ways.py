"""The ways of visitors from their places in a room to the street, in a finished package.   python kit/ways.py <mod folder> [names of places]

guests.py asks for them. The add-on lets visitors leave on them, and other people come in on them."""
import collections
import glob
import heapq
import math
import os
import re
import sys

import numpy as np

import assets
import checks
import col
import scene

OUTSIDE = 14             # metres around the room that we look at
FAR_OUT = 7, 13          # metres from the door where a way ends
MOST_POINTS = 14
CLOSE_TO_WALL = 3        # cells. A way keeps away from walls where it can.


class _Placed:
    def __init__(self, triangles):
        self.triangles = triangles

    def solid(self):
        return self.triangles


class Town:
    """The solid world with our models in it."""

    def __init__(self, folder):
        self.collision = {}
        for path in [*glob.glob(folder + '/models/gta3.img/*.col'), folder + '/models/coll/ar_rooms.col']:
            self.collision.update({k.lower(): c for k, c in col.read(open(path, 'rb').read()).items()})
        text = open(folder + '/OSAAddon.ini', encoding='latin1').read()
        # Doors that people push open, and buildings that Open San Andreas takes away because a copy of ours stands there.
        self.doors = [(int(q[0]), np.array([float(v) for v in q[1:4]])) for q in (line.split(',') for line in re.findall(r'(?m)^Door\d+=(.*)$', text)) if len(q) >= 4]
        self.swapped = {int(n) for n in re.findall(r'(?m)^Swap\w*=\s*(\d+)', text)}
        self.ours = []
        for line in open(folder + '/data/maps/ar_rooms.ipl'):
            q = [v.strip() for v in line.split(',')]
            if len(q) == 11 and q[0].isdigit():
                self.ours.append((int(q[0]), q[1].lower(), np.array([float(v) for v in q[3:6]]), assets.matrix([float(v) for v in q[6:10]])))

    def is_door(self, number, at):
        return any(n == number and np.linalg.norm(at - q) < 0.3 for n, q in self.doors)

    def around(self, middle, reach):
        out = []
        for number, name, at, rows in self.ours:
            c = self.collision.get(name) or col.find(name)
            if c and np.linalg.norm(at[:2] - middle[:2]) < reach + 60 and not self.is_door(number, at):
                out.append((c.triangles().reshape(-1, 3) @ rows + at).reshape(-1, 3, 3))
        for t in scene.around(middle[0], middle[1], reach + 60):
            c = self.collision.get(t.name.lower()) or t.collision
            if c and not self.is_door(t.number, t.position) and t.number not in self.swapped:
                out.append(t.world(c.triangles().reshape(-1, 3)).reshape(-1, 3, 3))
        return out


class Ways:
    def __init__(self, town, space, windows):
        """space, windows: Room and the Openings from the settings of the add-on."""
        x, y, turned, wide, deep, self.low, self.high = space
        self.room, self.windows = space, windows
        reach = math.hypot(wide, deep) + OUTSIDE
        low, high = np.array([x - reach, y - reach, self.low - 1.5]), np.array([x + reach, y + reach, self.high + 1])
        near = [t[((t.min(1) < high) & (t.max(1) > low)).all(1)] for t in town.around(np.array([x, y, self.low]), reach)]
        self.space = checks.Space([_Placed(t) for t in near if len(t)], low, high)
        self.stand = self.space.stand

    def inside(self, q, margin=0.0):
        x, y, turned, wide, deep, low, high = self.room
        a = math.radians(turned)
        dx, dy = q[0] - x, q[1] - y
        return abs(dx * math.cos(a) + dy * math.sin(a)) < wide + margin and abs(dy * math.cos(a) - dx * math.sin(a)) < deep + margin

    def _point(self, cell):
        return self.space.low + (np.array(cell) + 0.5) * self.space.cell

    def _next(self, cell):
        i, j, k = cell
        for di, dj, far in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.41), (1, -1, 1.41), (-1, 1, 1.41), (-1, -1, 1.41)):
            a, b = i + di, j + dj
            if 0 <= a < self.stand.shape[0] and 0 <= b < self.stand.shape[1]:
                for c in range(max(k - 3, 0), min(k + 3, self.stand.shape[2] - 1) + 1):
                    if self.stand[a, b, c]:
                        yield (a, b, c), far
                        break

    def _tight(self, cell):
        i, j, k = cell
        n = CLOSE_TO_WALL
        part = self.stand[max(i - n, 0):i + n + 1, max(j - n, 0):j + n + 1, max(k - 2, 0):k + 3].any(2)
        return 1 - part.mean()

    def out(self, at):
        """The points from a place (at the height of the middle of a person) to the street, or None."""
        start = self.space.floor(np.asarray(at) - (0, 0, 0.9), 0.6)
        if start is None:
            return None
        best, before, todo, tight = {start: 0.0}, {}, [(0.0, start)], {}
        goal, left_at = None, {}
        while todo:
            d, cell = heapq.heappop(todo)
            if d > best[cell]:
                continue
            q = self._point(cell)
            if not self.inside(q, 0.4):
                came = before.get(cell)
                left_at[cell] = left_at.get(came, q)
                if FAR_OUT[0] < np.linalg.norm((q - left_at[cell])[:2]):
                    goal = cell
                    break
            for other, far in self._next(cell):
                if other not in tight:
                    tight[other] = self._tight(other)
                new = d + far * (1 + 4 * tight[other])
                if new < best.get(other, 1e9):
                    best[other], before[other] = new, cell
                    heapq.heappush(todo, (new, other))
            if len(best) > 60000:
                break
        if goal is None:
            return None
        cells = [goal]
        while cells[-1] in before:
            cells.append(before[cells[-1]])
        cells = cells[::-1]
        points, i = [], 0
        while i < len(cells) - 1:
            j = len(cells) - 1
            while j > i + 1 and not self._straight(cells[i], cells[j]):
                j -= max(1, (j - i) // 8)
            i = max(j, i + 1)
            points.append(self._point(cells[i]) + (0, 0, 1.0 - 0.05))
        kept = [p for n, p in enumerate(points) if n == len(points) - 1 or not n or np.linalg.norm((p - points[n - 1])[:2]) > 0.25]
        return kept if len(kept) <= MOST_POINTS else None

    def _straight(self, a, b):
        """Whether the straight line stays on floor where people can stand, also half a step beside it."""
        a, b = np.array(a, float), np.array(b, float)
        n = int(max(abs(b - a)[:2].max() * 2, 1))
        k = a[2]
        side = np.array([-(b - a)[1], (b - a)[0]]) / max(np.linalg.norm((b - a)[:2]), 1e-6)
        for s in range(1, n + 1):
            q = a + (b - a) * s / n
            for w in (0, 1, -1):
                i, j = int(round(q[0] + side[0] * w)), int(round(q[1] + side[1] * w))
                if not (0 <= i < self.stand.shape[0] and 0 <= j < self.stand.shape[1]):
                    return False
                column = np.flatnonzero(self.stand[i, j, max(int(k) - 3, 0):int(k) + 4])
                if not len(column):
                    return False
                if w == 0:
                    k = max(int(k) - 3, 0) + column[0]
        return True


if __name__ == '__main__':
    folder, names = sys.argv[1].rstrip('/'), sys.argv[2:]
    town = Town(folder)
    for section in re.split(r'(?m)^(?=\[)', open(folder + '/AppRecipes.RoomLife.ini').read()):
        name = re.search(r'(?m)^Name=(\w+)', section)
        if not section.startswith('[Place') or not name or names and name[1] not in names:
            continue
        numbers = lambda text: [float(v) for v in text.split(',')]
        ways = Ways(town, numbers(re.search(r'(?m)^Room=(.*)$', section)[1]), [numbers(o) for o in re.findall(r'(?m)^Opening\d+=(.*)$', section)])
        for line in re.findall(r'(?m)^Guest\d+=(.*)$', section):
            q = [v.strip() for v in line.split(',')]
            points = ways.out([float(v) for v in q[3:6]])
            print(name[1], q[0], q[8] if len(q) > 8 else 'stands', len(points) if points else 'NO WAY', [p.round(1).tolist() for p in points or []])
