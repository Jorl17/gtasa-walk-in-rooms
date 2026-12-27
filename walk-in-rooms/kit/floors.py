"""Checks that nothing of the map or of the old building is at the height of our floor, where it flickers from far away or stands in the room.

ground.py finds the same in the finished mod folder. Here the author of a place finds it, and reads how high the floor has to be."""
import numpy as np

import ground
import scene

STEP = 0.2  # metres between the points where we look
CLOSE = 0.022  # metres under our floor. Two faces this close flicker from far away
FAR = 220  # metres to the middle of a piece of ground
OVER = 0.25  # metres over our floor. What is higher is a thing, not ground
FREE = 0.04  # metres that a floor should be over the ground
LEAST = 2  # points. One or two are the edge of a wall or a door
SMALLEST = 0.4  # square metres of a floor of ours, for example the floor of a doorway


def _up(things):
    """The faces that look up, in the world, and the name of the thing for each."""
    faces, names = [np.zeros((0, 3, 3))], []
    for thing in things:
        for part in thing.parts:
            if len(part.t):
                tri = thing.world(part.v)[part.t]
                cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
                ok = cross[:, 2] > 0.9 * np.maximum(np.linalg.norm(cross, axis=1), 1e-9)
                faces.append(tri[ok])
                names += [thing.name] * int(ok.sum())
    return np.concatenate(faces), np.array(names, object)


def check(place):
    """The problems, each with the height that the floor needs."""
    ours, _ = _up(place.room)
    area = np.linalg.norm(np.cross(ours[:, 1] - ours[:, 0], ours[:, 2] - ours[:, 0]), axis=1) / 2
    out = []
    heights, which = np.unique(ours[:, :, 2].mean(1).round(2), return_inverse=True)
    sizes = np.bincount(which, area)
    replaced = [place.building] + [t for t in place.swapped if getattr(t, 'parts', None)]
    around = [t for t in place.context if t is not place.building]
    # A big piece of ground can have its middle far away, and then it is not in the context.
    low, high = place.box()
    known = {t.name for t in around + replaced} | {place.building.name}
    for t in scene.around(*((low[:2] + high[:2]) / 2), FAR, lod=False):
        if t.name not in known and t.parts and t.name not in {r.name for r in place.room}:
            v = np.vstack([t.world(p.v) for p in t.parts])
            if (v.min(0)[:2] < high[:2]).all() and (v.max(0)[:2] > low[:2]).all():
                around.append(t)
    others, names = _up(around + replaced)
    for k in np.nonzero(sizes > SMALLEST)[0]:
        floor = ours[which == k]
        low, high = floor.reshape(-1, 3).min(0), floor.reshape(-1, 3).max(0)
        xy = np.stack(np.meshgrid(np.arange(low[0] + 0.1, high[0], STEP), np.arange(low[1] + 0.1, high[1], STEP)), -1).reshape(-1, 2)
        if not len(xy):  # a strip narrower than the first step
            continue
        point, z, _ = ground.columns(floor, xy)
        level = np.full(len(xy), np.nan)
        level[point] = z
        near = (others[:, :, :2].max(1) > low[:2]).all(1) & (others[:, :, :2].min(1) < high[:2]).all(1)
        point, z, face = ground.columns(others[near], xy)
        over = z - level[point]
        bad = (over > -CLOSE) & (over < OVER)
        for name in np.unique(names[near][face[bad]].astype(str)):
            mine = bad & (names[near][face].astype(str) == name)
            if len(np.unique(point[mine])) >= LEAST:
                at = xy[point[mine]].mean(0)
                out.append('floor: %s comes up to %.3f m over our floor on %.1f m2 near %.1f %.1f. Raise the floor by %.2f m, or cut that face away'
                           % (name, over[mine].max(), len(np.unique(point[mine])) * STEP ** 2, *at, over[mine].max() + FREE))
    return out
