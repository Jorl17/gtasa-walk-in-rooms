"""Cut openings into models and collision, so that a doorway or window goes through a wall."""
import numpy as np

import col
import dff


def _split(poly, axis, value, keep_below):
    """Cut a convex polygon (rows of attributes, position first) with a plane. Return (inside, outside)."""
    d = (value - poly[:, axis]) if keep_below else (poly[:, axis] - value)
    if (abs(d) <= 1e-9).all():
        return [poly, np.zeros((0, poly.shape[1]))]
    inside, outside = [], []
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        # A corner on the plane belongs to both pieces.
        if d[i] >= -1e-9:
            inside.append(poly[i])
        if d[i] <= 1e-9:
            outside.append(poly[i])
        if (d[i] > 1e-9 and d[j] < -1e-9) or (d[i] < -1e-9 and d[j] > 1e-9):
            middle = poly[i] + (poly[j] - poly[i]) * d[i] / (d[i] - d[j])
            inside.append(middle)
            outside.append(middle)
    return [np.array(x) for x in (inside, outside)]


def outside_box(polygons, low, high):
    """Yield (index, polygon) for the pieces of convex polygons that are outside a box."""
    for index, poly in enumerate(polygons):
        if (poly[:, :3].max(0) <= low).any() or (poly[:, :3].min(0) >= high).any():
            yield index, poly
            continue
        rest = poly
        for axis in range(3):
            for value, below in ((low[axis], False), (high[axis], True)):
                if len(rest) < 3:
                    break
                rest, out = _split(rest, axis, value, below)
                if len(out) >= 3:
                    yield index, out


def window(place, wall, opening=None, more=0.02):
    """Cut the hole of a window through the building and through `wall`, the thing of ours that is the wall of the room. The hole has the
    numbers that sets.window() has given to place.opening(), so the window fits. Call this after sets.window(). more: how far the cut goes
    beyond both faces of the wall."""
    o = opening or place.openings[-1]
    low, high = np.array(o['low'], float), np.array(o['high'], float)
    low[o['axis']] -= more
    high[o['axis']] += more
    for thing in (wall, place.building):
        frame = dict(rows=o['rows'] @ thing.rows.T, origin=thing.local(o['origin']))
        parts, solid = [part(p, low, high, **frame) for p in thing.parts], collision(thing.collision, low, high, **frame)
        if thing is place.building:
            place.change_building(parts, solid)
        else:
            thing.parts, thing.collision = parts, solid


def part(p, low, high, rows=None, origin=None, only=None):
    """A copy of a model part without what is inside the box. `low` and `high` are in the coordinates of the model, or, with
    rows and origin, in a frame with those axes: frame = (model - origin) @ rows.T. only(face) selects the faces to cut."""
    rows, origin = np.eye(3) if rows is None else np.asarray(rows, float), np.zeros(3) if origin is None else np.asarray(origin, float)
    columns = [(p.v - origin) @ rows.T, p.uv]
    for extra in (p.normal, p.day, p.night):
        if extra is not None:
            columns.append(np.asarray(extra, float))
    table = np.hstack(columns)
    v, t, mat = [], [], []
    for i, poly in outside_box([table[f] for f in p.t], np.asarray(low, float), np.asarray(high, float)) if only is None else _some(p, table, low, high, only):
        base = len(v)
        v.extend(poly)
        for k in range(1, len(poly) - 1):
            t.append((base, base + k, base + k + 1))
            mat.append(p.mat[i])
    v, index = np.unique(np.round(np.array(v), 5), axis=0, return_inverse=True)
    t = index.reshape(-1)[np.array(t)]
    area = np.linalg.norm(np.cross(v[t[:, 1], :3] - v[t[:, 0], :3], v[t[:, 2], :3] - v[t[:, 0], :3]), axis=1)
    t, mat = t[area > 1e-6], np.array(mat)[area > 1e-6]
    o, out = 5, []
    for extra, width in ((p.normal, 3), (p.day, 4), (p.night, 4)):
        out.append(None if extra is None else v[:, o:o + width])
        o += width * (extra is not None)
    byte = lambda a: None if a is None else np.clip(np.round(a), 0, 255).astype(np.uint8)
    # The 2D effects stay. Other data of the extension is for the old points, so it is left out.
    new = dff.Part(v[:, :3] @ rows + origin, t, mat, p.materials, v[:, 3:5], out[0], byte(out[1]), byte(out[2]), p.name, _effects(p.extension), p.flags)
    new.render = p.render
    return new


def _some(p, table, low, high, only):
    for i, f in enumerate(p.t):
        if only(i):
            for _, poly in outside_box([table[f]], np.asarray(low, float), np.asarray(high, float)):
                yield i, poly
        else:
            yield i, table[f]


def _effects(extension):
    from assets import chunks
    return b''.join(extension[s - 12:e] for k, s, e, _ in chunks(extension, 0, len(extension)) if k == 0x253F2F8)


def collision(c, low, high, rows=None, origin=None, flush=''):
    """A copy of a collision without what is inside the box. Boxes that the opening touches become triangles.
    A wall exactly in the plane of a side of the box stays, because the box often ends at a wall that must stay. flush: the sides where such
    a wall goes too, x and y for the low ones, X and Y for the high ones. A note names the sides with a wall that stays."""
    rows, origin = np.eye(3) if rows is None else np.asarray(rows, float), np.zeros(3) if origin is None else np.asarray(origin, float)
    low, high = np.asarray(low, float), np.asarray(high, float)
    out = col.Collision(c.name, c.model)
    out.spheres = list(c.spheres)
    source = [(c.v[f], m, l) for f, m, l in zip(c.t, c.mat, c.light)]
    for box in c.boxes:
        one = col.Collision('')
        one.boxes = [box]
        t = one.triangles()
        f = (t.reshape(-1, 3) - origin) @ rows.T
        if (f.max(0) <= low).any() or (f.min(0) >= high).any():
            out.boxes.append(box)
        else:
            source += [(x, box[6], box[9]) for x in _outwards(t, box)]
    inside, stays = [], set()
    for x, material, light in source:
        x = (x - origin) @ rows.T
        side = _side_of(x, low, high)
        if side and side in flush:
            other = 1 - 'xy'.index(side.lower())
            a, b = low.copy(), high.copy()
            a[1 - other] -= 1
            b[1 - other] += 1
            pieces = [p for _, p in outside_box([x], a, b)]
        else:
            stays |= {side} if side else set()
            pieces = [x]
        inside += [(p, material, light) for p in pieces]
    if stays:
        print('note: cut.collision leaves a wall of %s in the plane of its side %s. flush= takes it away' % (c.name, ', '.join(sorted(stays))))
    source = inside
    for i, poly in outside_box([x[0] for x in source], low, high):
        k = len(poly)
        out.add(poly @ rows + origin, [(0, j, j + 1) for j in range(1, k - 1)], source[i][1], source[i][2])
    return out


def _side_of(poly, low, high, least=0.3):
    """The side of a box, x, y, X or Y, that has a wall in its plane, or None. The two must have at least `least` metres in common."""
    common = np.minimum(high, poly[:, :3].max(0)) - np.maximum(low, poly[:, :3].min(0))
    for axis in (0, 1):
        if common[1 - axis] > least and common[2] > least:
            for value, name in ((low[axis], 'xy'[axis]), (high[axis], 'XY'[axis])):
                if (abs(poly[:, axis] - value) < 1e-4).all():
                    return name
    return None


def _outwards(t, box):
    # In a collision file the front of a triangle is the side from which its points go clockwise, the opposite of a model.
    middle = (np.array(box[:3]) + box[3:6]) / 2
    for x in t:
        n = np.cross(x[1] - x[0], x[2] - x[0])
        yield x if n @ (x[0] - middle) < 0 else x[::-1]


def frame(low, high, depth_axis, texture, thickness=0.12, uv=1.0):
    """The faces inside an opening: both sides, the top and the bottom. The opening goes through the wall along depth_axis (0 or 1)."""
    low, high = np.asarray(low, float), np.asarray(high, float)
    side = 1 - depth_axis
    v, t, uvs = [], [], []
    for axis, value, sign in ((side, low[side], 1), (side, high[side], -1), (2, high[2], -1), (2, low[2], 1)):
        others = [a for a in range(3) if a != axis]
        c = []
        for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
            q = np.empty(3)
            q[axis] = value
            q[others[0]], q[others[1]] = (low, high)[a][others[0]], (low, high)[b][others[1]]
            c.append(q)
        n = np.cross(c[1] - c[0], c[2] - c[0])
        order = c if n[axis] * sign > 0 else c[::-1]
        base = len(v)
        v += order
        uvs += [(q[others[0]] * uv, q[others[1]] * uv) for q in order]
        t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    v = np.array(v)
    grey = np.full((len(v), 4), (150, 150, 150, 255), np.uint8)
    normal = np.repeat([np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]]) for f in t[::2]], 4, 0)
    return dff.Part(v, t, np.zeros(len(t), int), [dff.material(texture)], uvs, normal / np.linalg.norm(normal, axis=1)[:, None], grey, grey // 2, 'frame')


def without_pieces(p, low, high, rows=None, origin=None):
    """A copy of a model part without the whole pieces, such as posters or boxes, that reach into the box."""
    rows, origin = np.eye(3) if rows is None else np.asarray(rows, float), np.zeros(3) if origin is None else np.asarray(origin, float)
    _, same = np.unique(np.round(p.v, 3), axis=0, return_inverse=True)
    parent = list(range(same.max() + 1))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    points = same.reshape(-1)[p.t]
    for a, b, c in points:
        parent[root(a)] = root(b)
        parent[root(b)] = root(c)
    piece = np.array([root(a) for a in points[:, 0]])
    v = (p.v - origin) @ rows.T
    gone = [k for k in np.unique(piece) if (v[p.t[piece == k]].reshape(-1, 3).max(0) > low).all() and (v[p.t[piece == k]].reshape(-1, 3).min(0) < high).all()]
    return p.keep(np.flatnonzero(~np.isin(piece, gone)))
