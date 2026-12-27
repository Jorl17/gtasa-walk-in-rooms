"""A place in the world: buildings, rooms and furniture with their textures and collision, and pictures of it."""
import functools
import math

import numpy as np
from PIL import Image

import assets
import col
import dff
import txd


class Thing:
    """A placed model. parts and collision are in the coordinates of the model."""

    def __init__(self, name, archive, position, rows=None, parts=None, collision=None, number=None, quaternion=None):
        self.name, self.archive, self.position = name, archive, np.asarray(position, float)
        self.rows = np.eye(3) if rows is None else np.asarray(rows, float)
        self.number, self.quaternion = number, quaternion
        self.parts = dff.read(assets.files().get(name + '.dff')) if parts is None else parts
        self.collision = col.find(name) if collision is None else collision

    def world(self, v):
        return np.asarray(v) @ self.rows + self.position

    def local(self, v):
        return (np.asarray(v) - self.position) @ self.rows.T

    def solid(self):
        """The collision triangles in the world, (m,3,3)."""
        t = self.collision.triangles() if self.collision else np.zeros((0, 3, 3))
        return self.world(t.reshape(-1, 3)).reshape(-1, 3, 3)


def place(number, position, quaternion):
    name, archive = assets.models()[number][:2]
    return Thing(name, archive, position, assets.matrix(quaternion), number=number, quaternion=quaternion)


def around(x, y, radius, area=0, z=None, height=12, lod=False):
    out = []
    for number, p, q, _ in assets.near(x, y, radius, area):
        name, _, distance, _, _ = assets.models()[number]
        if (z is None or abs(p[2] - z) < height) and name + '.dff' in assets.files().found and (lod or not ('lod' in name and distance >= 300)):
            thing = place(number, p, q)
            if thing.parts or len(thing.solid()):
                out.append(thing)
            else:
                _note_empty(name)
    return out


@functools.lru_cache(None)
def _note_empty(name):
    print('note: %s has no mesh and no collision, because a mod has emptied it to hide it. We leave it out' % name)


def heights(thing, points):
    """Where the solid parts of a thing are exactly above or below points in the world: (which point, height)."""
    tri = thing.solid()
    a, b, c = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    area = b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0]
    flat = abs(area) > 1e-6
    a, b, c, area = a[flat], b[flat], c[flat], area[flat]
    out = []
    for i, q in enumerate(points):
        x, y = q[0] - a[:, 0], q[1] - a[:, 1]
        u, w = (x * c[:, 1] - y * c[:, 0]) / area, (y * b[:, 0] - x * b[:, 1]) / area
        hit = (u >= 0) & (w >= 0) & (u + w <= 1)
        out += [(i, z) for z in a[hit, 2] + u[hit] * b[hit, 2] + w[hit] * c[hit, 2]]
    return out


def ground(points, reach=400):
    """The things of the map below or above these points, also the large pieces of land whose origin is far away. thing -> heights()."""
    x, y = np.mean([q[:2] for q in points], 0)
    out = {}
    for number, p, q, _ in assets.near(x, y, reach):
        name, _, distance = assets.models()[number][:3]
        shape = col.find(name)
        if shape is None or name + '.dff' not in assets.files().found or 'lod' in name and distance >= 300:
            continue
        away = np.linalg.norm(np.abs(shape.cover).max(0)[:2])
        if any(math.hypot(p[0] - v[0], p[1] - v[1]) < away for v in points):
            thing = place(number, p, q)
            found = heights(thing, points)
            if found:
                out[thing] = found
    return out


def move(things, degrees, old, new):
    """Rotate things counter-clockwise around the point `old`, and bring that point to `new`."""
    a = math.radians(degrees)
    rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    out = []
    for t in things:
        m = Thing(t.name, t.archive, (t.position - old) @ rows + new, t.rows @ rows, t.parts, t.collision, t.number)
        out.append(m)
    return out


def quaternion(rows):
    """The quaternion for a placement in a map file, from the rows of a rotation."""
    m = np.asarray(rows).T
    w = math.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    x = math.copysign(math.sqrt(max(0, 1 + m[0, 0] - m[1, 1] - m[2, 2])) / 2, m[2, 1] - m[1, 2])
    y = math.copysign(math.sqrt(max(0, 1 - m[0, 0] + m[1, 1] - m[2, 2])) / 2, m[0, 2] - m[2, 0])
    z = math.copysign(math.sqrt(max(0, 1 - m[0, 0] - m[1, 1] + m[2, 2])) / 2, m[1, 0] - m[0, 1])
    return -x, -y, -z, w


def picture(things, *args, swings=None, **options):
    """A picture from `eye` to `target`, see view(). swings: a place, to draw how its doors swing in the game (kit/swings.py)."""
    if swings is not None:
        import swings as door_swings
        things = list(things) + door_swings.marks(swings)
    args = (things, *args)
    return Image.fromarray(np.clip(view(*args, **options)[0], 0, 255).astype(np.uint8))


def view(things, eye, target, size=(960, 600), fov=75, collision=False, cut=None, culling=True, up=(0, 0, 1), textures=txd.SMALL):
    """A picture from `eye` to `target`, in world coordinates. cut=z leaves out everything above that height.

    Returns the colours, and the distance along the view of the first opaque face, 1e9 without one.
    With culling, faces are only visible from their front, as in the game. collision=True shows the collision instead.
    textures: how many pixels wide the textures are, 128 as in the checks, or 512 to judge a room. A dictionary gives single ones more,
    {'my_signs': 1024}, and the others get 128, or the number for None. Large ones take time and memory."""
    width, height = size
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    forward = (target - eye) / np.linalg.norm(target - eye)
    right = np.cross(forward, up)
    right /= np.linalg.norm(right)
    above = np.cross(right, forward)
    focal = width / 2 / math.tan(math.radians(fov) / 2)
    depth = np.full((height, width), 1e9)
    colour = np.full((height, width, 3), (150, 185, 215), np.float32)
    camera = np.stack([right, above, forward], 1)
    later = []
    for thing in things:
        if collision:
            tri = thing.solid()
            if len(tri):
                n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
                n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
                shade = 90 + 120 * abs(n @ np.array([0.4, 0.3, 0.86]))
                base = np.array([hash(thing.name) % 97 / 97, hash(thing.name[::-1]) % 89 / 89, 0.6]) * 0.5 + 0.5
                later.append((tri, None, shade[:, None] * base, None, None, thing, cut))
            continue
        for part in thing.parts:
            v = thing.world(part.v)
            light = part.day if part.day is not None else None
            for m, material in enumerate(part.materials):
                f = part.t[part.mat == m]
                if len(f):
                    image = _image(thing.archive, material['texture'], textures) if material['texture'] else None
                    tint = np.array(material['colour'], float)
                    later.append((v[f], part.uv[f], tint, image, None if light is None else light[f][..., :3].astype(float), thing, cut))
    for tri, uv, tint, image, light, thing, cut in later:
        flags = assets.models()[thing.number][3] if thing.number in assets.models() else getattr(thing, 'flags', 0)
        # 0x200000: the game draws both sides of the model.
        _draw(tri, uv, tint, image, light, eye, camera, focal, depth, colour, culling and not collision and not flags & 0x200000, cut)
    return colour, depth


def _image(archive, texture, textures):
    size = textures.get(texture, textures.get(None, txd.SMALL)) if isinstance(textures, dict) else textures
    return txd.image(archive, texture) if size == txd.SMALL else txd.image(archive, texture, size)


def _library():
    """The compiled version of the loop in _draw (kit/fast/draw.c), or None when it is not there."""
    import ctypes
    import os
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fast', 'draw.dll')
    if os.environ.get('SLOW_DRAW') or not os.path.exists(path):
        return None
    f = ctypes.CDLL(path).draw
    p = ctypes.c_void_p
    f.argtypes, f.restype = [ctypes.c_int, p, p, p, p, ctypes.c_int, p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_double, p, p], None
    return f


FAST = _library()


def _draw(tri, uv, tint, image, light, eye, camera, focal, depth, colour, culling, cut):
    height, width = depth.shape
    if cut is not None:
        ok = tri[..., 2].min(1) < cut
        tri, uv, light = tri[ok], None if uv is None else uv[ok], None if light is None else light[ok]
        tint = tint[ok] if np.ndim(tint) == 2 else tint
    if culling:
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        ok = np.einsum('ij,ij->i', n, eye - tri[:, 0]) > 0
        tri, uv, light = tri[ok], None if uv is None else uv[ok], None if light is None else light[ok]
    c = (tri - eye) @ camera
    if FAST and len(c):
        whole = lambda a, kind=float: None if a is None else np.ascontiguousarray(a, kind)
        at = lambda a: None if a is None else a.ctypes.data
        tints = np.ndim(tint) == 2
        c, uv_, light_, tint_, image_ = whole(c), whole(uv if image is not None else None), whole(light), whole(tint), whole(image, np.uint8)
        FAST(len(c), at(c), at(uv_), at(light_), at(tint_), int(tints), at(image_), 0 if image is None else image.shape[0], width, height, focal, at(depth), at(colour))
        return
    for i in range(len(c)):
        points, a = c[i], np.eye(3)
        if (points[:, 2] < 0.05).all():
            continue
        if (points[:, 2] < 0.05).any():
            points, a = _clip(points)
        x, y, z = width / 2 + focal * points[:, 0] / points[:, 2], height / 2 - focal * points[:, 1] / points[:, 2], 1 / points[:, 2]
        for k in range(1, len(points) - 1):
            j = [0, k, k + 1]
            X, Y, Z, A = x[j], y[j], z[j], a[j]
            x0, x1, y0, y1 = max(int(X.min()), 0), min(int(X.max()) + 2, width), max(int(Y.min()), 0), min(int(Y.max()) + 2, height)
            area = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
            if x1 <= x0 or y1 <= y0 or abs(area) < 1e-9:
                continue
            gx, gy = np.arange(x0, x1) + 0.5, (np.arange(y0, y1) + 0.5)[:, None]
            l0 = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / area
            l1 = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / area
            l2 = 1 - l0 - l1
            iz = l0 * Z[0] + l1 * Z[1] + l2 * Z[2]
            ok = (l0 >= 0) & (l1 >= 0) & (l2 >= 0) & (1 / np.maximum(iz, 1e-9) < depth[y0:y1, x0:x1])
            if not ok.any():
                continue
            w = np.stack([l0[ok] * Z[0], l1[ok] * Z[1], l2[ok] * Z[2]], 1) / iz[ok][:, None] @ A
            if image is not None:
                t = w @ uv[i]
                s = image.shape[0]
                pixel = image[(t[:, 1] * s).astype(int) % s, (t[:, 0] * s).astype(int) % s].astype(np.float32)
                rgb, alpha = pixel[:, :3] * tint[:3] / 255, pixel[:, 3] * tint[3] / 65025
            else:
                rgb = np.broadcast_to(np.asarray(tint[i] if np.ndim(tint) == 2 else tint)[:3], (len(w), 3)).astype(np.float32)
                alpha = np.full(len(w), 1.0 if np.ndim(tint) == 2 else tint[3] / 255)
            if light is not None:
                rgb = rgb * (0.35 + 0.65 * (w @ light[i]) / 255 * 1.4)
            place_ = np.zeros_like(ok)
            place_[ok] = alpha > 0.1
            keep = alpha > 0.1
            view = colour[y0:y1, x0:x1]
            view[place_] = view[place_] * (1 - alpha[keep][:, None]) + rgb[keep] * alpha[keep][:, None]
            solid = np.zeros_like(ok)
            solid[ok] = alpha > 0.9
            depth[y0:y1, x0:x1][solid] = (1 / iz)[solid]


def _clip(p):
    out, weight, eye = [], [], np.eye(3)
    for i in range(3):
        j = (i + 1) % 3
        if p[i, 2] >= 0.05:
            out.append(p[i])
            weight.append(eye[i])
        if (p[i, 2] >= 0.05) != (p[j, 2] >= 0.05):
            t = (0.05 - p[i, 2]) / (p[j, 2] - p[i, 2])
            out.append(p[i] + t * (p[j] - p[i]))
            weight.append(eye[i] + t * (eye[j] - eye[i]))
    return np.array(out), np.array(weight)
