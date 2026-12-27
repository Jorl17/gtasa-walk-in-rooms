"""Signs beside a road, away from the building of a place: Place.roadside_sign makes them, and check() looks at the ground below them."""
import math

import numpy as np

import checks
import scene

SEEN = 250  # metres at which a sign beside a road starts to fade, so that people can read it from a car
ROAD = {1, 2, 3}  # the tarmac materials of collision files
SLOPE = 0.85  # metres between the ground at the ends of a sign and in its middle
DEEP = 0.3  # metres of a post or a wall that must be in the ground


def highest(x, y):
    """(height, collision material) of the ground at a point of the world, or None. A bridge counts, because people drive on it."""
    best = None
    for thing in scene.ground([(x, y, 0)]):
        tri = thing.solid()
        a, b, c = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
        area = b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0]
        ok = np.flatnonzero(abs(area) > 1e-6)
        dx, dy = x - a[ok, 0], y - a[ok, 1]
        u, w = (dx * c[ok, 1] - dy * c[ok, 0]) / area[ok], (dy * b[ok, 0] - dx * b[ok, 1]) / area[ok]
        materials = [*thing.collision.mat, *(int(box[6]) for box in thing.collision.boxes for _ in range(12))]
        for i in np.flatnonzero((u >= 0) & (w >= 0) & (u + w <= 1)):
            z = float(a[ok[i], 2] + u[i] * b[ok[i], 2] + w[i] * c[ok[i], 2])
            if best is None or z > best[0]:
                best = z, int(materials[ok[i]])
    return best


def turned(degrees):
    """The rows of a thing that is turned counter-clockwise. Its front, at -y, looks south at 0 and east at 90."""
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


def check(place):
    return [text for sign in place.roadside for text in _one(sign)]


def _one(sign):
    v = np.vstack([sign.world(p.v) for p in sign.parts])
    x, y, z = sign.position
    own = np.vstack([p.v for p in sign.parts])
    points = {'its middle': sign.position}
    for what, at in (('one end', own[:, 0].min()), ('the other end', own[:, 0].max())):
        points[what] = sign.world([(at, 0, 0)])[0]
    out, who = [], 'roadside: %s ' % sign.name
    for what, q in points.items():
        ground = highest(*q[:2])
        if ground is None:
            out.append(who + 'has no ground below ' + what)
        elif abs(ground[0] - z) > SLOPE:
            out.append(who + 'has the ground below %s %.2f m from the ground in its middle' % (what, abs(ground[0] - z)))
        elif ground[1] in ROAD:
            out.append(who + 'stands on the road with ' + what)
    lowest = v[:, 2].min()
    if lowest > z - DEEP:
        out.append(who + 'reaches only %.2f m into the ground, at least %.1f' % (z - lowest, DEEP))
    low, high = np.minimum(v.min(0), sign.position), v.max(0)
    low[2] = z + 0.6  # the grass and the slope below do not count
    for thing in scene.around(x, y, 60):
        tri = thing.solid()
        if len(tri) and any(checks._reaches_into(t, low, high) for t in tri[((tri.max(1) > low) & (tri.min(1) < high)).all(1)]):
            out.append(who + 'stands in %s' % thing.name)
    return out
