"""Count the plants that the game would grow into the rooms.   python kit/test_ground.py <mod folder> [another mod folder]

The game puts plants on random points of each triangle with a surface from plants.dat, as many as its area times the density. Every plant is
one of the models in models/grass with a random size. We do the same many times, and count the plants that have a part inside a room."""
import collections
import functools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import assets
import dff
import ground

ROUNDS = 40  # how many times we grow all plants
VISIBLE = 0.02  # metres over the floor
TALL = 2.2  # metres over the floor that count as the room


@functools.lru_cache(None)
def tuft(slot, model):
    """Points on the leaves of a plant model."""
    parts = dff.read(open('%smodels/grass/grass%d_%d.dff' % (assets.GAME, slot, model + 1), 'rb').read())
    tri = np.vstack([p.v[p.t] for p in parts])
    n = 5
    weights = np.array([(i, j, n - i - j) for i in range(n + 1) for j in range(n + 1 - i)]) / n
    return np.unique(np.einsum('wk,tkx->twx', weights, tri).reshape(-1, 3).round(3), axis=0)


def grown(world, original, room, random):
    """(plants that start inside, plants that have a part inside), for one round on average. original: the world with the
    floors, which is the same for all folders. The bushes of procobj.dat count in the first."""
    reach = max(p.reach for p in ground.plants().values())
    placed = world.near(room.box[0] - reach, room.box[1] + reach)
    tri, mat, plants, _ = ground.solid(world, placed)
    tri, mat = tri[plants], mat[plants]
    q = room.local(tri)
    near = (q.max(1) > room.low - reach).all(1) & (q.min(1) < room.high + reach).all(1)
    tri, mat = tri[near], mat[near]
    xy = room.points()
    point, floor = ground.roofed_floors(original, room, xy)
    if not len(point) or not len(tri):
        return 0, 0
    # The floors by cell of the grid, to look up the floor under a point.
    size = [len(np.arange(-h + ground.STEP / 2, h, ground.STEP)) for h in room.half]
    levels = collections.defaultdict(list)
    for k, z in zip(point, floor):
        levels[k].append(z)
    most = max(map(len, levels.values()))
    table = np.full((len(xy), most), np.inf)
    for k, z in levels.items():
        table[k, :len(z)] = z

    def inside(p):
        a = np.floor((room.local(p)[:, :2] + room.half) / ground.STEP).astype(int)
        ok = ((a >= 0) & (a < size)).all(1)
        z = np.full((len(p), most), np.inf)
        z[ok] = table[a[ok, 1] * size[0] + a[ok, 0]]
        return z

    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    start = into = 0
    for surface in np.unique(mat):
        plant = ground.plants().get(ground.names()[surface])
        f = np.flatnonzero(mat == surface)
        for slot, model, wide, tall, more_wide, more_tall, density in plant.kinds if plant else [(None, 0, 0, 0, 0, 0, 0.1)]:
            count = random.poisson(area[f] * density * ROUNDS)
            t = np.repeat(f, count)
            a, b = random.random((2, len(t)))
            a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
            at = tri[t, 0] + a[:, None] * (tri[t, 1] - tri[t, 0]) + b[:, None] * (tri[t, 2] - tri[t, 0])
            z = inside(at)
            start += ((at[:, 2:] > z - ground.UNDER) & (at[:, 2:] < z + ground.OVER)).any(1).sum()
            if slot is None:
                continue
            leaves = tuft(slot, model)
            q = room.local(at)
            at = at[(abs(q[:, :2]) < room.half + reach).all(1) & (q[:, 2] > room.floor - UNDER_MOST) & (q[:, 2] < room.ceiling)]
            turn = random.random(len(at)) * 2 * np.pi
            scale = wide + more_wide * random.random(len(at)), tall + more_tall * random.random(len(at))
            for p, r, sx, sz in zip(at, turn, *scale):
                c, s = np.cos(r) * sx, np.sin(r) * sx
                leaf = leaves @ np.array([[c, s, 0], [-s, c, 0], [0, 0, sz]]) + p
                z = inside(leaf)
                into += bool(((leaf[:, 2:] > z + VISIBLE) & (leaf[:, 2:] < z + TALL)).any())
    return start / ROUNDS, into / ROUNDS


UNDER_MOST = 5.0  # metres. Plants that start deeper under the lowest floor are not high enough to come out


def compare(before, after):
    """Prove that `after` has the same solid ground as `before`, and other surfaces only where the surface grew plants. Return a line for
    each changed model."""
    import col
    old, new, out = ground.World(before), ground.World(after), []
    assert set(old.archives) == set(new.archives)
    for archive in old.archives:
        a, b = old.contents[archive][0], new.contents[archive][0]
        assert len(a) == len(b), archive
        for i in (i for i in range(len(a)) if a[i] != b[i]):
            x, y = ground.Entry(a[i]), ground.Entry(b[i])
            # The head has the name, the number and the bounds of the model. Spheres, boxes and shadows are the same bytes.
            assert a[i][8:72] == b[i][8:72] and x.boxes == y.boxes and x.kind == y.kind and getattr(x, 'kept', 0) == getattr(y, 'kept', 0), x.name
            kit = col.read(b[i])[y.name]  # the reader of the kit finds the same as ours
            assert np.array_equal(kit.t, y.t) and np.array_equal(kit.mat, y.mat) and np.allclose(kit.v[kit.t], y.points[y.t], atol=1e-6)
            faces = lambda e, keep: sorted((*e.points[t].ravel(), *look) for t, look, k in zip(e.t, e.look, keep) if k)
            grew = ground.growing()[x.mat]
            assert set(faces(x, ~grew)) <= set(faces(y, np.ones(len(y.t), bool))), x.name + ': a surface without plants has changed'
            # The same heights everywhere, looked at from above on a grid.
            v = x.points[x.t[grew]].reshape(-1, 3)
            grid = np.stack(np.meshgrid(*[np.linspace(v[:, k].min(), v[:, k].max(), 300) for k in (0, 1)]), 2).reshape(-1, 2) + 0.00137
            highest = []
            for e in (x, y):
                point, z, face = ground.columns(e.points[e.t], grid)
                top = np.full(len(grid), -np.inf)
                np.maximum.at(top, point, z)
                highest.append(top)
            both = np.isfinite(highest[0]) & np.isfinite(highest[1])
            holes = (np.isfinite(highest[0]) & ~np.isfinite(highest[1])).sum()
            apart = abs(highest[0][both] - highest[1][both])
            for g in y.groups:
                p = y.points[y.t[g[6]:g[7] + 1]].reshape(-1, 3)
                assert (p >= np.array(g[:3]) - 1e-4).all() and (p <= np.array(g[3:6]) + 1e-4).all(), y.name
            assert not y.groups or [g[6] for g in y.groups] == [0] + [g[7] + 1 for g in y.groups[:-1]] and y.groups[-1][7] == len(y.t) - 1, y.name
            size = lambda e: np.linalg.norm(np.cross(*[(e.points[e.t[:, k]] - e.points[e.t[:, 0]]) for k in (1, 2)]), axis=1) / 2
            lost = size(x)[grew].sum() - size(y)[ground.growing()[y.mat]].sum()
            out.append((archive, x.name, len(x.t), len(y.t), len(a[i]), len(b[i]), lost, abs(size(x).sum() - size(y).sum()), holes, apart.max(), np.percentile(apart, 99.9)))
    return out


def main(folders):
    results, original = {}, ground.World(folders[0])
    for folder in folders:
        world = ground.World(folder)
        for n, room in enumerate(ground.rooms(folder)):
            results.setdefault((n, room.name), []).append(grown(world, original, room, np.random.default_rng(n)))
    print('%-24s %s' % ('', '   '.join('roots / plants inside' for _ in folders)))
    for (_, name), found in results.items():
        if any(max(f) for f in found):
            print('%-24s %s' % (name, '   '.join('%9.2f %11.2f' % f for f in found)))
    print('%-24s %s' % ('%d rooms' % len(results), '   '.join('%9.2f %11.2f' % tuple(np.sum(f, 0)) for f in zip(*results.values()))))


if __name__ == '__main__':
    if len(sys.argv) == 3:
        for row in compare(*sys.argv[1:]):
            print('%-17s %-18s %4d -> %4d triangles %5d -> %5d bytes, %6.1f m2 without plants, area %.4f m2 off, %d holes, heights %.4f m off, 99.9 %% within %.4f' % row)
    main(sys.argv[1:])
