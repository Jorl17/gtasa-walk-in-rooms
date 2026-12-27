"""Read and write static models (.dff) with one or more parts, for buildings and rooms."""
import struct

import numpy as np

from assets import chunks

VERSION = 0x1803FFFF
CLUMP, STRUCT, STRING, EXTENSION, TEXTURE, MATERIAL, MATERIALS = 0x10, 1, 2, 3, 6, 7, 8
FRAMES, GEOMETRY, ATOMIC, GEOMETRIES, BIN_MESH, NIGHT, SKIN, BONES = 0xE, 0xF, 0x14, 0x1A, 0x50E, 0x253F2F9, 0x116, 0x11E


class Part:
    render = b''  # the extension of the atomic, with the data that selects how the game draws it
    skinned = False  # bones move the points, as in a person
    bone = None  # for each point of a skinned mesh as read, the number of the bone that moves it most
    """One mesh. Arrays: v (n,3), uv (n,2), normal (n,3) or None, day and night colours (n,4) uint8 or None, t (m,3), mat (m).

    materials is a list of dictionaries with texture, mask, colour (4 bytes), lighting (ambient, specular, diffuse) and
    extension, the unchanged bytes of the extension chunk."""

    def __init__(self, v, t, mat, materials, uv=None, normal=None, day=None, night=None, name='', extension=b'', flags=None):
        self.v, self.t, self.mat, self.materials = np.asarray(v, float), np.asarray(t, int).reshape(-1, 3), np.asarray(mat, int), materials
        self.uv = np.zeros((len(self.v), 2)) if uv is None else np.asarray(uv, float)
        self.normal, self.day, self.night, self.name, self.extension, self.flags = normal, day, night, name, extension, flags

    def texture(self, face):
        return self.materials[self.mat[face]]['texture']

    def keep(self, faces):
        """A copy with only these faces, without unused points and materials."""
        faces = np.asarray(faces)
        t, mat = self.t[faces], self.mat[faces]
        used, index = np.unique(t, return_inverse=True)
        materials, new = np.unique(mat, return_inverse=True)
        pick = lambda a: None if a is None else a[used]
        out = Part(self.v[used], index.reshape(-1, 3), new, [self.materials[i] for i in materials], self.uv[used], pick(self.normal), pick(self.day),
                   pick(self.night), self.name, self.extension, self.flags)
        out.render, out.skinned = self.render, self.skinned
        return out


def read(b):
    clump = next((s, e) for k, s, e, _ in chunks(b, 0, len(b)) if k == CLUMP)
    geometry, atomics, frames, bones = [], [], [], {}
    for kind, s, e, _ in chunks(b, *clump):
        if kind == FRAMES:
            inside = list(chunks(b, s, e))
            count = struct.unpack_from('<I', b, inside[0][1])[0]
            frames = [struct.unpack_from('<12fiI', b, inside[0][1] + 4 + 56 * i) for i in range(count)]
            bones = _bones(b, inside)
        elif kind == GEOMETRIES:
            geometry = [_geometry(b, s2, e2) for k2, s2, e2, _ in chunks(b, s, e) if k2 == GEOMETRY]
        elif kind == ATOMIC:
            inside = list(chunks(b, s, e))
            atomics.append(struct.unpack_from('<2I', b, inside[0][1]) + (b''.join(b[s2:e2] for k2, s2, e2, _ in inside if k2 == EXTENSION),))
    out = []
    for frame, index, extension in atomics:
        if index >= len(geometry):
            continue  # a mod has emptied this model to hide it
        part = geometry[index]
        part.render = extension
        turn, move = _to_model(frames, frame, part.skinned)
        if not (np.allclose(turn, np.eye(3)) and np.allclose(move, 0)):
            part.v = part.v @ turn + move
            if part.normal is not None:
                part.normal = part.normal @ turn
        out.append(part)
    _stand_up(out, bones)
    return out


# The bones of a person, with the numbers that all models of the game use
HEAD, LEGS, LEFT_ARM, RIGHT_ARM = range(4, 9), (41, 42, 43, 44, 51, 52, 53, 54), range(31, 37), range(21, 27)


def _bones(b, frames):
    """Number that the game gives a bone -> its number in the meshes. frames: the chunks of the list of frames."""
    for kind, s, e, _ in frames:
        if kind == EXTENSION:
            for k, s2, _, _ in chunks(b, s, e):
                if k == BONES:
                    count = struct.unpack_from('<3i', b, s2)[2]
                    if count:
                        return {struct.unpack_from('<i', b, s2 + 20 + 12 * i)[0]: i for i in range(count)}
    return {}


def _stand_up(parts, bones):
    """Turn a person so that the head is up (+z) and the left arm at +y, in steps of 90 degrees. The meshes of people lie in different
    directions in the files, and only their bones say where the head is. Animals keep their direction, because their backs are not upright."""
    parts = [p for p in parts if p.bone is not None]
    if not parts:
        return
    v, bone = np.vstack([p.v for p in parts]), np.concatenate([p.bone for p in parts])
    head, legs, left, right = (v[np.isin(bone, [bones[i] for i in ids if i in bones])] for ids in (HEAD, LEGS, LEFT_ARM, RIGHT_ARM))
    if not all(len(q) for q in (head, legs, left, right)):
        return
    up, side = head.mean(0) - legs.mean(0), left.mean(0) - right.mean(0)
    up, side = up / np.linalg.norm(up), side / np.linalg.norm(side)
    if min(abs(up).max(), abs(side).max()) < 0.94 or abs(up).argmax() == abs(side).argmax():
        return
    up, side = (np.round(q) for q in (up, side))
    turn = np.array([np.cross(side, up), side, up]).T  # +x is the front
    if np.allclose(turn, np.eye(3)):
        return
    for p in parts:
        p.v = p.v @ turn
        if p.normal is not None:
            p.normal = p.normal @ turn


def _to_model(frames, frame, skinned):
    """(rotation, offset) from a frame to the model. A frame can be in another one. The position of the first one does not count.

    skinned: then only the frame of the mesh itself counts. The frames around it are bones."""
    turn, move = np.eye(3), np.zeros(3)
    while frames[frame][12] >= 0:
        m = np.array(frames[frame][:9]).reshape(3, 3)
        turn, move = turn @ m, move @ m + frames[frame][9:12]
        if skinned:
            break
        frame = frames[frame][12]
    return turn, move


def write_animated(original, parts):
    """The bytes of a model with moving parts. original: its file. parts: as from read(), in the same order. Only meshes that differ from
    the original are written again, and everything that the animation needs stays."""
    before = read(original)
    assert len(before) == len(parts), 'a model with moving parts keeps its %d meshes' % len(before)
    start, end = next((s, e) for k, s, e, _ in chunks(original, 0, len(original)) if k == CLUMP)
    frames, atomics = [], []
    for kind, s, e, _ in chunks(original, start, end):
        inside = list(chunks(original, s, e))
        if kind == FRAMES:
            count = struct.unpack_from('<I', original, inside[0][1])[0]
            frames = [struct.unpack_from('<12fiI', original, inside[0][1] + 4 + 56 * i) for i in range(count)]
        elif kind == ATOMIC:
            atomics.append(struct.unpack_from('<2I', original, inside[0][1]))
    new = {}
    for (frame, index), old, part in zip(atomics, before, parts):
        if part.v.shape == old.v.shape and part.t.shape == old.t.shape and np.array_equal(part.v, old.v) and np.array_equal(part.t, old.t) \
                and np.array_equal(part.mat, old.mat) and part.materials == old.materials:
            continue
        turn, move = _to_model(frames, frame, old.skinned)
        own = part.keep(np.arange(len(part.t)))
        own.v = (own.v - move) @ np.linalg.inv(turn)
        if own.normal is not None:
            own.normal = own.normal @ np.linalg.inv(turn)
        new[index] = _write_geometry(own)
    body = b''
    for kind, s, e, _ in chunks(original, start, end):
        if kind != GEOMETRIES:
            body += original[s - 12:e]
            continue
        inside, n = b'', 0
        for k, s2, e2, _ in chunks(original, s, e):
            inside += new.get(n, original[s2 - 12:e2]) if k == GEOMETRY else original[s2 - 12:e2]
            n += k == GEOMETRY
        body += _chunk(kind, inside)
    return _chunk(CLUMP, body)


def _geometry(b, start, end):
    inside = list(chunks(b, start, end))
    s = inside[0][1]
    flags, faces, points, _ = struct.unpack_from('<4I', b, s)
    o, day, night, normal = s + 16, None, None, None
    if flags & 8:
        day = np.frombuffer(b, np.uint8, 4 * points, o).reshape(-1, 4).copy()
        o += 4 * points
    sets = (flags >> 16) & 255 or (2 if flags & 0x80 else 1 if flags & 4 else 0)
    uv = np.frombuffer(b, '<f4', 2 * points, o).reshape(-1, 2).astype(float) if sets else None
    o += 8 * points * sets
    tri = np.frombuffer(b, '<u2', 4 * faces, o).reshape(-1, 4).astype(int)
    o += 8 * faces + 16
    has_v, has_n = struct.unpack_from('<2I', b, o)
    o += 8
    v = np.frombuffer(b, '<f4', 3 * points, o).reshape(-1, 3).astype(float)
    o += 12 * points * bool(has_v)
    if has_n:
        normal = np.frombuffer(b, '<f4', 3 * points, o).reshape(-1, 3).astype(float)
    materials, extension, skinned, bone = [], b'', False, None
    for kind, s, e, _ in inside[1:]:
        if kind == MATERIALS:
            materials = [_material(b, s2, e2) for k2, s2, e2, _ in chunks(b, s, e) if k2 == MATERIAL]
        elif kind == EXTENSION:
            for k2, s2, e2, _ in chunks(b, s, e):
                if k2 == NIGHT and struct.unpack_from('<I', b, s2)[0]:
                    night = np.frombuffer(b, np.uint8, 4 * points, s2 + 4).reshape(-1, 4).copy()
                elif k2 not in (BIN_MESH, NIGHT):
                    extension += b[s2 - 12:e2]
                    if k2 == SKIN and points:
                        skinned, at = True, s2 + 4 + b[s2 + 1]
                        four = np.frombuffer(b, np.uint8, 4 * points, at).reshape(-1, 4)
                        weight = np.frombuffer(b, '<f4', 4 * points, at + 4 * points).reshape(-1, 4)
                        bone = four[np.arange(points), weight.argmax(1)].astype(int)
    out = Part(v, tri[:, [1, 0, 3]], tri[:, 2], materials, uv, normal, day, night, extension=extension, flags=flags)
    out.skinned, out.bone = skinned, bone
    return out


def _material(b, start, end):
    out = {'texture': '', 'mask': '', 'extension': b'', 'filter': 0x1106}
    for i, (kind, s, e, _) in enumerate(chunks(b, start, end)):
        if i == 0:
            out['colour'] = tuple(b[s + 4:s + 8])
            out['lighting'] = struct.unpack_from('<3f', b, s + 16)
        elif kind == TEXTURE:
            names = []
            for k2, s2, e2, _ in chunks(b, s, e):
                if k2 == STRUCT:
                    out['filter'] = struct.unpack_from('<I', b, s2)[0]
                elif k2 == STRING:
                    names.append(b[s2:e2].split(b'\0')[0].decode('latin1').lower())
            out['texture'], out['mask'] = (names + ['', ''])[:2]
        elif kind == EXTENSION:
            out['extension'] = b[s:e]
    return out


def material(texture, colour=(255, 255, 255, 255), lighting=(1.0, 0.0, 1.0)):
    return {'texture': texture, 'mask': '', 'colour': colour, 'lighting': lighting, 'extension': b'', 'filter': 0x1106}


def _chunk(kind, body):
    return struct.pack('<III', kind, len(body), VERSION) + body


def _string(text):
    raw = text.encode('latin1') + b'\0'
    return _chunk(STRING, raw + b'\0' * (-len(raw) % 4))


def merge(parts):
    """One part from several. The game draws only the last part of a model on the map, so a building must have exactly one."""
    if len(parts) == 1:
        return parts[0]
    count = [len(p.v) for p in parts]
    start = np.cumsum([0] + count)
    materials, first = [], []
    for p in parts:
        first.append(len(materials))
        materials += p.materials

    def join(name, default):
        if all(getattr(p, name) is None for p in parts):
            return None
        return np.vstack([np.broadcast_to(default, (n, len(default))) if getattr(p, name) is None else getattr(p, name) for p, n in zip(parts, count)])
    white = np.array([255, 255, 255, 255], np.uint8)
    effects = [p.extension for p in parts if p.extension]
    assert len(effects) < 2, 'several parts have effects'
    out = Part(np.vstack([p.v for p in parts]), np.vstack([p.t + s for p, s in zip(parts, start)]), np.concatenate([p.mat + f for p, f in zip(parts, first)]),
                materials, np.vstack([p.uv for p in parts]), join('normal', np.array([0.0, 0, 1])), join('day', white), join('night', white), parts[0].name,
                effects[0] if effects else b'', parts[0].flags)
    out.render = parts[0].render
    return out


def _same_material(m):
    return m['texture'], m['mask'], tuple(m['colour']), tuple(m['lighting']), m['extension'], m['filter']


def _join_materials(p, see_through):
    """Give faces with identical materials one number, because the game draws each number separately. Return the numbers and the materials.

    The faces are drawn in the order of these numbers. Joining moves faces before those of the materials in between, which changes nothing
    when all of them are opaque. Glass keeps its place in the order."""
    clear = [m['colour'][3] < 255 or see_through(m['texture']) for m in p.materials]
    used, kept, new = set(p.mat.tolist()), [], {}
    for i, m in enumerate(p.materials):
        if i not in used:
            continue
        for k in range(len(kept) - 1, -1, -1):
            if _same_material(p.materials[kept[k]]) == _same_material(m):
                new[i] = k
                break
            if clear[i] or clear[kept[k]]:
                break
        if i not in new:
            new[i] = len(kept)
            kept.append(i)
    return np.array([new[i] for i in p.mat.tolist()], int), [p.materials[i] for i in kept]


def _join_points(p):
    """The part with one point where several have the same place, texture point, normal and colours."""
    fields = [('v', '<f4'), ('uv', '<f4'), ('normal', '<f4'), ('day', np.uint8), ('night', np.uint8)]
    fields = [(name, np.ascontiguousarray(getattr(p, name), kind)) for name, kind in fields if getattr(p, name) is not None]
    whole = np.hstack([a.view(np.uint8).reshape(len(a), -1) for _, a in fields])
    _, first, index = np.unique(whole, axis=0, return_index=True, return_inverse=True)
    order = np.argsort(first)  # the points stay in the order of the file
    place = np.empty(len(order), int)
    place[order] = np.arange(len(order))
    arrays = {name: a[first[order]] for name, a in fields}
    out = Part(arrays['v'], place[index.reshape(-1)][p.t], p.mat, p.materials, arrays['uv'], arrays.get('normal'), arrays.get('day'), arrays.get('night'),
               p.name, p.extension, p.flags)
    out.render = p.render
    return out


def draw_calls(parts, see_through=lambda texture: True):
    """How many times the game draws something for a model, after write() has joined its materials."""
    whole = merge([p for p in parts if len(p.t)])
    return len(_join_materials(whole, see_through)[1])


def write(parts, see_through=lambda texture: True):
    """The bytes of a model with one part. Every part has the origin of the model.

    see_through(texture) says whether a texture has transparent pixels, which is needed to join materials in any order. Without it, only
    neighbours are joined."""
    whole = _join_points(merge([p for p in parts if len(p.t)]))
    whole.mat, whole.materials = _join_materials(whole, see_through)
    parts = [whole]
    assert len(parts[0].v) < 65536, 'too many points for one model'
    frame = struct.pack('<12fiI', 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, -1, 0)
    body = _chunk(STRUCT, struct.pack('<3I', len(parts), 0, 0))
    body += _chunk(FRAMES, _chunk(STRUCT, struct.pack('<I', 1) + frame) + _chunk(EXTENSION, _chunk(0x253F2FE, (parts[0].name or 'building').encode('latin1')[:23])))
    body += _chunk(GEOMETRIES, _chunk(STRUCT, struct.pack('<I', len(parts))) + b''.join(map(_write_geometry, parts)))
    body += _chunk(ATOMIC, _chunk(STRUCT, struct.pack('<4I', 0, 0, 5, 0)) + _chunk(EXTENSION, parts[0].render))
    return _chunk(CLUMP, body + _chunk(EXTENSION, b''))


def _write_geometry(p):
    n, m = len(p.v), len(p.t)
    flags = 0x10000 | 2 | 4 | 0x20 | (0x40 if p.flags is None else p.flags & 0x40) | (8 if p.day is not None else 0) | (16 if p.normal is not None else 0)
    data = struct.pack('<4I', flags, m, n, 1)
    if p.day is not None:
        data += np.asarray(p.day, np.uint8).tobytes()
    data += np.asarray(p.uv, '<f4').tobytes()
    tri = np.empty((m, 4), '<u2')
    tri[:, 1], tri[:, 0], tri[:, 3], tri[:, 2] = p.t[:, 0], p.t[:, 1], p.t[:, 2], p.mat
    data += tri.tobytes()
    centre = (p.v.min(0) + p.v.max(0)) / 2
    data += struct.pack('<4f2I', *centre, float(np.linalg.norm(p.v - centre, axis=1).max()), 1, int(p.normal is not None))
    data += np.asarray(p.v, '<f4').tobytes()
    if p.normal is not None:
        data += np.asarray(p.normal, '<f4').tobytes()
    materials = _chunk(STRUCT, struct.pack('<I', len(p.materials)) + b'\xff' * 4 * len(p.materials))
    for q in p.materials:
        inside = _chunk(STRUCT, struct.pack('<I4BII3f', 0, *q['colour'], 0, int(bool(q['texture'])), *q['lighting']))
        if q['texture']:
            inside += _chunk(TEXTURE, _chunk(STRUCT, struct.pack('<I', q['filter'])) + _string(q['texture']) + _string(q['mask']) + _chunk(EXTENSION, b''))
        materials += _chunk(MATERIAL, inside + _chunk(EXTENSION, q['extension']))
    meshes = [(i, p.t[p.mat == i]) for i in range(len(p.materials)) if (p.mat == i).any()]
    split = struct.pack('<3I', 0, len(meshes), 3 * m) + b''.join(struct.pack('<2I', 3 * len(t), i) + t.astype('<u4').tobytes() for i, t in meshes)
    extension = _chunk(BIN_MESH, split) + p.extension
    if p.night is not None:
        extension += _chunk(NIGHT, struct.pack('<I', 1) + np.asarray(p.night, np.uint8).tobytes())
    return _chunk(GEOMETRY, _chunk(STRUCT, data) + _chunk(MATERIALS, materials) + _chunk(EXTENSION, extension))


EFFECTS = 0x253F2F8


def effects(extension):
    """(offset of the position in the extension, kind) of each effect of a model. Kind 0 is a light."""
    for kind, s, e, _ in chunks(extension, 0, len(extension)):
        if kind == EFFECTS:
            count, o = struct.unpack_from('<I', extension, s)[0], s + 4
            for _ in range(count):
                yield o, struct.unpack_from('<I', extension, o + 12)[0]
                o += 20 + struct.unpack_from('<I', extension, o + 16)[0]


def effect_points(part):
    """(n,3): where the effects of a part are, in the coordinates of the model."""
    return np.array([struct.unpack_from('<3f', part.extension, o) for o, _ in effects(part.extension)]).reshape(-1, 3)


def move_effects(part, change):
    """The extension of a part with every effect moved by change((n,3) points)."""
    b, points = bytearray(part.extension), effect_points(part)
    if len(points):
        for (o, _), q in zip(list(effects(part.extension)), change(points)):
            struct.pack_into('<3f', b, o, *q)
    return bytes(b)


def hide_glow_behind_walls(part):
    """The extension of a part, with every light set so that its glow is hidden when something is between it and the camera. The game draws
    a glow up to 1.5 m closer to the camera than the lamp is, so without this it shines through the roof and the walls."""
    b = bytearray(part.extension)
    for o, kind in effects(part.extension):
        if kind == 0:
            b[o + 44] |= 1
    return bytes(b)


def glows(part):
    """(point in the model, size of the glow, hidden behind walls) of each light."""
    b = part.extension
    return [(np.array(struct.unpack_from('<3f', b, o)), struct.unpack_from('<f', b, o + 32)[0], bool(b[o + 44] & 1)) for o, kind in effects(b) if kind == 0]
