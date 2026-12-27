"""Read and write collision (.col), as version 3 without shadow meshes."""
import struct

import numpy as np


class Collision:
    """boxes: (min x3, max x3, material, flags, brightness, light). spheres: (centre x3, radius, material, flags, brightness, light).
    v (n,3) and t (m,3) with mat (m) and light (m) are the triangles.
    cover (n,3): points that must be inside the bounds. The game decides with the bounds whether the model is in view, so they must
    cover the whole visible model, also the parts without collision."""

    def __init__(self, name, model=0):
        self.name, self.model, self.boxes, self.spheres = name, model, [], []
        self.cover = np.zeros((0, 3))
        self.v, self.t, self.mat, self.light = np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros(0, int), np.zeros(0, int)

    def add(self, v, t, mat, light=0):
        t = np.asarray(t, int).reshape(-1, 3)
        self.t = np.vstack([self.t, t + len(self.v)])
        self.v = np.vstack([self.v, v])
        self.mat = np.append(self.mat, np.broadcast_to(mat, len(t)))
        self.light = np.append(self.light, np.broadcast_to(light, len(t)))

    def triangles_as_stored(self):
        """The triangles as (m,3,3), and the boxes as triangles with the front outside, all in the direction of a collision file."""
        out = [self.v[self.t]] if len(self.t) else []
        for b in self.boxes:
            one = Collision('')
            one.boxes = [b]
            middle = (np.array(b[:3]) + b[3:6]) / 2
            out.append(np.array([x if np.cross(x[1] - x[0], x[2] - x[0]) @ (x[0] - middle) < 0 else x[::-1] for x in one.triangles()]))
        return np.vstack(out)

    def add_faces(self, part_v, part_t, mat, light=0):
        """Add faces of a model. The points of a face go the other way around in a collision file than in a model."""
        self.add(part_v, np.asarray(part_t, int).reshape(-1, 3)[:, ::-1], mat, light)

    def triangles(self):
        """All triangles, with the boxes as triangles, as (m,3,3)."""
        out = [self.v[self.t]] if len(self.t) else []
        for b in self.boxes:
            c = np.array([[b[0 if a & 1 else 3], b[1 if a & 2 else 4], b[2 if a & 4 else 5]] for a in range(8)])
            faces = ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))
            out.append(np.array([[c[q[0]], c[q[i]], c[q[i + 1]]] for q in faces for i in (1, 2)]))
        return np.vstack(out) if out else np.zeros((0, 3, 3))


def read(b):
    """name -> Collision for every model in the file."""
    out, o = {}, 0
    while o + 32 <= len(b) and b[o:o + 3] == b'COL':
        kind, size = b[o:o + 4], struct.unpack_from('<I', b, o + 4)[0]
        name = b[o + 8:o + 30].split(b'\0')[0].decode('latin1').lower()
        c = Collision(name, struct.unpack_from('<H', b, o + 30)[0])
        first = struct.unpack_from('<10f', b, o + 32)
        c.cover = np.array([first[4:7], first[7:10]] if kind == b'COLL' else [first[0:3], first[3:6]])
        s = o + 32 + 40
        if kind == b'COLL':
            n = struct.unpack_from('<I', b, s)[0]
            c.spheres = [struct.unpack_from('<3f', b, s + 8 + 20 * i) + struct.unpack_from('<f', b, s + 4 + 20 * i) + tuple(b[s + 20 + 20 * i:s + 24 + 20 * i]) for i in range(n)]
            s += 4 + 20 * n
            s += 4 + 0 * struct.unpack_from('<I', b, s)[0]
            n = struct.unpack_from('<I', b, s)[0]
            c.boxes = [struct.unpack_from('<6f4B', b, s + 4 + 28 * i) for i in range(n)]
            s += 4 + 28 * n
            n = struct.unpack_from('<I', b, s)[0]
            v = np.frombuffer(b, '<f4', 3 * n, s + 4).reshape(-1, 3).astype(float)
            s += 4 + 12 * n
            n = struct.unpack_from('<I', b, s)[0]
            f = [struct.unpack_from('<3I4B', b, s + 4 + 16 * i) for i in range(n)]
            if f:
                c.add(v, [x[:3] for x in f], [x[3] for x in f], [x[6] for x in f])
        else:
            spheres, boxes, faces, _, _, _, ps, pb, _, pv, pf = struct.unpack_from('<3H2BI5I', b, s)
            at = o + 4
            c.spheres = [struct.unpack_from('<4f4B', b, at + ps + 20 * i) for i in range(spheres)]
            c.boxes = [struct.unpack_from('<6f4B', b, at + pb + 28 * i) for i in range(boxes)]
            if faces:
                f = np.frombuffer(b, np.dtype([('t', '<u2', 3), ('m', 'u1'), ('l', 'u1')]), faces, at + pf)
                v = np.frombuffer(b, '<i2', 3 * (int(f['t'].max()) + 1), at + pv).reshape(-1, 3) / 128
                c.add(v, f['t'].astype(int), f['m'].astype(int), f['l'].astype(int))
        out[name] = c
        o += 8 + size
    return out


def write(collision):
    """The bytes for one model. Points are stored in steps of 1/128 m and must be within 255 m of the origin."""
    c = collision
    v, index = np.unique(np.round(np.asarray(c.v) * 128).astype(int), axis=0, return_inverse=True) if len(c.v) else (np.zeros((0, 3), int), np.zeros(0, int))
    t = index.reshape(-1)[c.t] if len(c.t) else np.zeros((0, 3), int)
    good = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]) if len(t) else np.zeros(0, bool)
    t, mat, light = t[good], c.mat[good], c.light[good]
    assert len(v) < 65536 and (not len(v) or abs(v).max() < 32768), 'too many points, or too far from the origin'
    # The game tests triangles faster when they are in groups with a box around each. Faces close to each other go together.
    groups = b''
    if len(t) > 64:
        centre = v[t].mean(1)
        cell = np.floor((centre - centre.min(0)) / (8 * 128)).astype(int)
        order = np.lexsort((cell[:, 2], cell[:, 1], cell[:, 0]))
        t, mat, light = t[order], mat[order], light[order]
        parts = [(i, min(i + 50, len(t)) - 1) for i in range(0, len(t), 50)]
        for i, j in parts:
            p = v[t[i:j + 1]].reshape(-1, 3) / 128
            groups += struct.pack('<6f2H', *p.min(0), *p.max(0), i, j)
        groups += struct.pack('<I', len(parts))
    spheres = b''.join(struct.pack('<4f4B', *s) for s in c.spheres)
    boxes = b''.join(struct.pack('<6f4B', *x) for x in c.boxes)
    points = v.astype('<i2').tobytes()
    points += b'\0' * (-len(points) % 4)
    f = np.empty(len(t), np.dtype([('t', '<u2', 3), ('m', 'u1'), ('l', 'u1')]))
    f['t'], f['m'], f['l'] = t, mat, light
    head = 28 + 40 + 36 + 12
    ps, pb = head, head + len(spheres)
    pv = pb + len(boxes)
    pf = pv + len(points) + len(groups)
    everything = [v / 128] if len(v) else []
    everything += [np.asarray(c.cover)] if len(c.cover) else []
    everything += [np.array([x[:3], x[3:6]]) for x in c.boxes] + [np.array([np.subtract(s[:3], s[3]), np.add(s[:3], s[3])]) for s in c.spheres]
    a = np.vstack(everything) if everything else np.zeros((1, 3))
    low, high = a.min(0), a.max(0)
    centre = (low + high) / 2
    bounds = struct.pack('<10f', *low, *high, *centre, float(np.linalg.norm(high - centre)))
    flags = 2 | (8 if groups else 0)
    header = struct.pack('<3H2BI5I', len(c.spheres), len(c.boxes), len(t), 0, 0, flags, ps, pb, 0, pv, pf) + struct.pack('<4I', 0, 0, 0, 0)
    # The offsets count from the byte after the four letters. bounds is 40 bytes, the header 36, and 12 more for shadows.
    body = c.name.encode('latin1')[:21].ljust(22, b'\0') + struct.pack('<H', c.model & 0xFFFF) + bounds + header
    body += spheres + boxes + points + groups + f.tobytes()
    assert 4 + len(body) - len(f.tobytes()) == pf, (4 + len(body) - len(f.tobytes()), pf)
    return b'COL3' + struct.pack('<I', len(body)) + body


def find(name):
    """The collision of a model as the game uses it."""
    return _all().get(name.lower())


_cache = {}


def _all():
    import assets
    if not _cache:
        f = assets.files()
        for file in f.found:
            if file.endswith('.col') and file != 'peds.col':  # people, in another layout
                for k, c in read(f.get(file)).items():
                    if k not in _cache or 'modloader' in f.where(file):
                        _cache[k] = c
    return _cache
