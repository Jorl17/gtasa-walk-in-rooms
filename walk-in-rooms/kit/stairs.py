"""Stairs inside a room: Place.stairs has them, and check() looks at their steps, their width and the space above."""
import numpy as np

import checks

STEP, WIDE, HEAD = 0.18, 1.0, 2.0  # metres: the highest step, the least width and the least height above a step


def add(place, foot, top, width, steps):
    """Tell the checks about a stair. foot, top: local points in the middle of its first and last edge, on the floors that it connects.
    steps: how many steps it has. The ends of a stair also belong into place.goals, so that the checks walk there."""
    if not hasattr(place, 'stairs'):
        place.stairs = []
    place.stairs.append((np.asarray(foot, float), np.asarray(top, float), float(width), int(steps)))


def check(place):
    out = []
    doors = place.doors + place.swapped
    if not getattr(place, 'stairs', None):
        return out
    solid = np.vstack([t.solid() for t in place.things() if t not in doors])
    for foot, top, width, steps in place.stairs:
        rise, along = (top[2] - foot[2]) / steps, (top - foot)[:2]
        length = np.linalg.norm(along)
        side = np.array([-along[1], along[0]]) / length
        if rise > STEP:
            out.append('stair: a step is %.3f m high, at most %.2f' % (rise, STEP))
        if width < WIDE:
            out.append('stair: it is %.2f m wide, at least %.2f' % (width, WIDE))
        low = None
        for t in np.arange(0, 1.001, 0.1 / length):
            for s in (-0.4, 0, 0.4):
                q = np.append(foot[:2] + along * t + side * s * width, foot[2] + (top[2] - foot[2]) * t + rise)
                if checks._hits(solid, place.world(q)[0] + (0, 0, 0.05), (0, 0, 1), HEAD - 0.05):
                    low = low or 'stair: less than %.1f m above the step at %s' % (HEAD, q.round(1).tolist())
        out += [low] if low else []
        out += _open_edge(place, solid, foot, top, width, side)
    return out


def _open_edge(place, solid, foot, top, width, side):
    """Where someone can walk over the edge of the opening in the upper floor. A rail or a wall must be there."""
    for t in np.arange(0.1, 0.9, 0.1):
        q = foot + (top - foot) * t
        if top[2] - q[2] < 0.6:
            continue
        for s in (-1, 1):
            edge = np.append(q[:2] + side * s * (width / 2 - 0.1), top[2] + 0.5)
            a, out = place.world(edge)[0], place.world(np.append(edge[:2] + side * s, edge[2]))[0]
            floor = checks._hits(solid, out, (0, 0, -1), 0.7)
            if floor and not checks._hits(solid, a, out - a, 1.0):
                return ['stair: no rail at the opening in the upper floor, near %s' % edge.round(1).tolist()]
    return []
