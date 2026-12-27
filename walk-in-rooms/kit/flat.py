"""Rooms and furniture from flat faces and boxes, in the frame of the building."""
import numpy as np

import col
import dff

GLASS = 'glass'  # not a texture: plain glass, as in our glass doors


class Model:
    """Flat faces in the frame of the building, gathered for one model, with their collision."""

    def __init__(self, place):
        self.place = place
        self.faces, self.solid = {}, col.Collision('new', 0)

    def face(self, points, facing, texture, uv, light=(178, 126), solid=False):
        points = np.asarray(points, float)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if np.dot(n, facing) < 0:
            points = points[::-1]
        self.faces.setdefault(texture, []).append((points, np.asarray(facing, float) / np.linalg.norm(facing), uv, light))
        if solid:
            self.collide(points)

    def collide(self, points, both=False):
        t = np.array([(0, k, k + 1) for k in range(1, len(points) - 1)])
        self.solid.add_faces(np.asarray(points, float), t, 4)
        if both:
            self.solid.add_faces(np.asarray(points, float), t[:, ::-1], 4)

    def rect(self, axis, at, low, high, facing, texture, uv=None, light=(178, 126), solid=False, fit=False):
        """An upright or flat rectangle at the coordinate `at` of `axis`. uv: repeats per metre. fit: the texture fills it once, so
        that it reads correctly from the side that it faces."""
        a, b = [i for i in range(3) if i != axis]
        c = np.full((4, 3), at, float)
        c[:, a] = [low[0], high[0], high[0], low[0]]
        c[:, b] = [low[1], low[1], high[1], high[1]]
        f = np.zeros(3)
        f[axis] = facing
        if fit:
            u = (c[:, a] - low[0]) / (high[0] - low[0])
            v = (c[:, b] - low[1]) / (high[1] - low[1])
            if axis == 2:
                v = 1 - v
            else:
                # The viewer looks against `facing`: their right is +x for a face to -y, -x to +y, +y to +x, -y to -x.
                if (axis == 1 and facing > 0) or (axis == 0 and facing < 0):
                    u = 1 - u
                v = 1 - v
            table = {tuple(q.round(4)): (s, t) for q, s, t in zip(c, u, v)}
            mapping = lambda pts, table=table: np.array([table[tuple(q.round(4))] for q in pts])
        else:
            k = uv or 0.5
            mapping = lambda pts, a=a, b=b, k=k: np.stack([pts[:, a] * k, -pts[:, b] * k], 1)
        self.face(c, f, texture, mapping, light, solid)

    def box(self, low, high, texture, uv=None, light=(178, 126), solid=True):
        for axis in range(3):
            a, b = [i for i in range(3) if i != axis]
            for value, side in ((low[axis], -1), (high[axis], 1)):
                if axis == 2 and side < 0 and value < 1.1:
                    continue        # nobody can see under what is lower than the waist
                self.rect(axis, value, (low[a], low[b]), (high[a], high[b]), side, texture, uv, light, solid)

    def wall(self, axis, at, span, height, facing, texture, holes=(), uv=None, v=None, base=0.0, solid=True, light=(178, 126)):
        """A wall along the other horizontal axis at `at`, with holes (from, to, z from, z to). v: (bottom, top) height of one
        repeat of the texture, for wall textures with a skirting."""
        along = sorted({span[0], span[1]} | {min(max(h[i], span[0]), span[1]) for h in holes for i in (0, 1)})
        up = sorted({base, height} | {min(max(h[i], base), height) for h in holes for i in (2, 3)})
        for s0, s1 in zip(along, along[1:]):
            for z0, z1 in zip(up, up[1:]):
                if any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                    continue
                side = 1 - axis
                c = np.full((4, 3), at, float)
                c[:, side] = [s0, s1, s1, s0]
                c[:, 2] = [z0, z0, z1, z1]
                f = np.zeros(3)
                f[axis] = facing
                k = uv or 0.5
                if v:
                    mapping = lambda pts, s=side, k=k: np.stack([pts[:, s] * k, (v[1] - pts[:, 2]) / (v[1] - v[0])], 1)
                else:
                    mapping = lambda pts, s=side, k=k: np.stack([pts[:, s] * k, -pts[:, 2] * k], 1)
                self.face(c, f, texture, mapping, light)
                if solid:
                    self.collide(c, both=True)

    def reveal(self, axis, hole, from_, to, texture, floor=None, solid=True):
        """The four sides of a hole (from, to, z from, z to) through a wall, between two coordinates of `axis`."""
        side = 1 - axis
        s0, s1, z0, z1 = hole
        for s, f in ((s0, 1), (s1, -1)):
            lo, hi = (from_, z0), (to, z1)
            self.rect(side, s, lo, hi, f, texture, 1.0, solid=solid)
        for z, f, t in ((z0, 1, floor or texture), (z1, -1, texture)):
            lo, hi = ((s0, from_), (s1, to)) if axis == 1 else ((from_, s0), (to, s1))
            self.rect(2, z, lo, hi, f, t, 1.0, solid=solid or f > 0)

    def partition(self, axis, at, span, height, textures, holes=(), thick=0.12, v=(None, None), jamb='des_ghotwood1'):
        """A wall between two rooms, from `at` to `at + thick`. textures: (side at `at`, the other side)."""
        self.wall(axis, at, span, height, -1, textures[0], holes, v=v[0])
        self.wall(axis, at + thick, span, height, 1, textures[1], holes, v=v[1])
        side = 1 - axis
        for s0, s1, z0, z1 in holes:
            for s, f in ((s0, 1), (s1, -1)):
                c = np.zeros((4, 3))
                c[:, axis] = [at, at + thick, at + thick, at]
                c[:, side] = s
                c[:, 2] = [z0, z0, z1, z1]
                n = np.zeros(3)
                n[side] = f
                self.face(c, n, jamb, lambda pts: np.stack([pts[:, axis] * 2, -pts[:, 2] * 0.5], 1))
                self.collide(c, both=True)
            if z1 < height:
                c = np.zeros((4, 3))
                c[:, axis] = [at, at, at + thick, at + thick]
                c[:, side] = [s0, s1, s1, s0]
                c[:, 2] = z1
                self.face(c, (0, 0, -1), jamb, lambda pts: np.stack([pts[:, side] * 0.5, pts[:, axis] * 2], 1))

    def parts(self):
        out = []
        for texture, group in self.faces.items():
            v, t, uvs, normals, day, night = [], [], [], [], [], []
            for points, facing, uv, light in group:
                base = len(v)
                v += list(points)
                uvs += list(uv(points))
                normals += [facing] * len(points)
                day += [(light[0], light[0], light[0] - 4, 255)] * len(points)
                night += [(light[1], light[1] - 6, light[1] - 16, 255)] * len(points)
                t += [(base, base + k, base + k + 1) for k in range(1, len(points) - 1)]
            material = dff.material('', (150, 175, 175, 60)) if texture == GLASS else dff.material(texture)
            out.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [material], uvs, np.array(normals),
                                np.array(day, np.uint8), np.array(night, np.uint8)))
        return out

    def make(self, name):
        return self.place.make([dff.merge(self.parts())], (0, 0, 0), self.solid, name=name)
