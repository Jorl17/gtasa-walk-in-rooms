"""Fewer draw calls and triangles for a finished room, when it is saved. The place file does not need to do anything.

The game draws every material of every thing separately. So we put the furniture that only stands there into one model, in which equal
materials are joined, with its textures in the archive of the place. From small things of the game we leave out the faces that nobody can
see, for example those between the plates of a stack.

These keep their own model: doors, glass, what CJ can push or use, what mods look for, lamps and other things with effects, and our room."""
import copy
import functools
import hashlib
import math
import os
import re
import struct

import numpy as np
from PIL import Image

import assets
import checks
import col
import dff
import cost
import looks
import scene
import simple
import txd
import visible

TWO_SIDED = 0x200000
JOINED_FLAGS = 128 | TWO_SIDED  # the flags of models that we join: no shadow from the game, and visible from both sides
TINTED = 0x40  # in the flags of a mesh: the colour of the material counts
RIGHT_TO_RENDER, PLAYSTATION = 0x1F, 0x131
CELL, EDGE = 128, 8  # pixels of one colour in a texture with all colours, and how far its picture goes on around it
CARE = 300  # triangles. Below this, we leave a thing as it is.
SMALL, MOST_ERROR = 1.3, 0.013  # metres. Smaller things of the game get fewer triangles, and their points move at most this far.
SIZE, TURNS, HEIGHTS = 420, 12, (-50, -25, -8, 8, 25, 45, 70)  # pixels, and the directions in degrees from which we look at a thing
ROOM = 800  # cells of 0.1 m with a floor. A model with more is a room, and people see it from inside.
# Models that main.scm connects with a script (command 0929): basketball, vending and arcade machines, food carts, gates, consoles,
# casino and betting tables and machines, gym machines, and the pool table.
SCRIPTED = {946, 947, 955, 956, 985, 986, 1209, 1302, 1340, 1341, 1342, 1718, 1719, 1775, 1776, 1895, 1977, 1978, 2028, 2188, 2325, 2627, 2629, 2630,
            2631, 2640, 2681, 2754, 2778, 2779, 2785, 2872, 2964, 3496, 3497}
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', '_map', 'seen')


@functools.lru_cache(None)
def _wanted_by_mods():
    """Names of models that mods look for in the world."""
    names = set()
    for path in ('CLEO/Urbanize/Urbanize.dat', 'modloader/Project2DFX/SALodLights.dat'):
        if os.path.exists(assets.GAME + path):
            with open(assets.GAME + path, encoding='latin1') as f:
                names |= set(re.findall(r'[a-z0-9_]+', f.read().lower()))
    return names


def _ours(place, thing):
    """The model of ours that this thing is, or None. A place can put the same model in several positions."""
    return next((t for t in place.new if t.number == thing.number), None)


def _flags(place, thing):
    ours = _ours(place, thing)
    return ours.flags if ours else assets.models()[thing.number][3]


def _is_film(place, thing):
    """Whether this is a screen of film.py. The add-on changes its texture, so it keeps its own model and texture."""
    return thing.number in {f['model'] for f in getattr(place, 'films', [])}


def _named_in(ini):
    """The numbers of placed models that a zone file uses."""
    return {int(n) for line in re.findall(r'^(?:Scene\w+|\w*Kit|On\d*|Off\d*|Skin\d*)=.*$', ini, re.M) for n in re.findall(r'\b\d+\b', line)}


def _is_plain(place, thing, group):
    """Whether a thing only stands there, so that it can be a part of a larger model."""
    if thing in place.doors or _is_film(place, thing) or group not in (visible.Group.SMALL, visible.Group.INSIDE) or _flags(place, thing) & ~JOINED_FLAGS:
        return False
    if getattr(thing, 'copy_of', thing.number) in SCRIPTED | looks.MACHINES or thing.name in _wanted_by_mods() or thing.number in _named_in(place.ini):
        return False
    return not any(p.extension for p in thing.parts)


def _render(p):
    """The data that selects how the game draws a mesh, without the one for the PlayStation 2, which the game on the PC does not read."""
    b, out, o = p.render, b'', 0
    while o + 12 <= len(b):
        kind, size = struct.unpack_from('<II', b, o)
        if (kind, struct.unpack_from('<I', b, o + 12)[0] if size >= 4 else 0) != (RIGHT_TO_RENDER, PLAYSTATION):
            out += b[o:o + 12 + size]
        o += 12 + size
    return out


def _way_of_drawing(place, thing):
    """Only things that the game draws in the same way can be in one model."""
    ways = {(_render(p), p.day is None, p.night is None, p.normal is None, _flags(place, thing)) for p in thing.parts}
    return ways.pop() if len(ways) == 1 else None


def _kept(key, make):
    """An array that takes long to compute, from the folder that all runs share."""
    path = os.path.join(CACHE, key + '.npy')
    try:
        return np.load(path)
    except (OSError, ValueError, EOFError):
        whole = make()
        txd._store(path, whole)
        return whole


def _is_small_and_fine(place, thing):
    return not _ours(place, thing) and np.ptp(np.vstack([p.v for p in thing.parts]), axis=0).max() <= SMALL


def _simple(parts):
    """The meshes of a thing with fewer triangles, when it has many."""
    if sum(len(p.t) for p in parts) <= CARE:
        return parts
    out = []
    for p in parts:
        faces = _kept(hashlib.md5(np.hstack([p.v[p.t].reshape(-1, 9), p.uv[p.t].reshape(-1, 6)]).astype('<f4').tobytes()).hexdigest() + '_simple%g' % (1000 * MOST_ERROR), lambda: simple.simpler(p, MOST_ERROR))
        q = dff.Part(p.v, faces[:, :3], faces[:, 3], p.materials, p.uv, p.normal, p.day, p.night, p.name, p.extension, p.flags)
        q.render = p.render
        out.append(q)
    return out


def _seen(parts, two_sided):
    """Which faces of a thing people can see, as one array for each mesh. We look at it from all sides, but not from straight below."""
    count = [len(p.t) for p in parts]
    tri = np.vstack([p.v[p.t] for p in parts])
    if len(tri) <= CARE:
        return [np.ones(n, bool) for n in count]
    whole = _kept(hashlib.md5(np.round(tri, 4).astype('<f4').tobytes()).hexdigest() + '_2' * two_sided, lambda: _look_around(tri, two_sided))
    return np.split(whole, np.cumsum(count)[:-1])


def _only_seen(place, thing):
    seen = _seen(thing.parts, bool(_flags(place, thing) & TWO_SIDED))
    return [p.keep(np.flatnonzero(s)) for p, s in zip(thing.parts, seen) if s.any()]


def _look_around(tri, two_sided):
    """Draw every face in a colour of its own, and collect the colours in the pictures."""
    numbers = np.arange(1, len(tri) + 1)
    colours = np.stack([numbers & 255, numbers >> 8 & 255, numbers >> 16], 1).astype(float)
    points, normal = tri.reshape(-1, 3), np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    middle = (points.min(0) + points.max(0)) / 2
    radius = np.linalg.norm(points - middle, axis=1).max()
    seen = np.zeros(len(tri) + 1, bool)
    focal = SIZE / 2 / math.tan(math.radians(20))
    for height in HEIGHTS:
        for turn in range(TURNS):
            a, h = 2 * math.pi * turn / TURNS, math.radians(height)
            forward = -np.array([math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)])
            right = np.cross(forward, (0, 0, 1))
            right /= np.linalg.norm(right)
            camera = np.stack([right, np.cross(right, forward), forward], 1)
            eye = middle - forward * radius * 3
            front = two_sided | (np.einsum('ij,ij->i', normal, eye - tri[:, 0]) > 0)
            depth, picture = np.full((SIZE, SIZE), 1e9), np.zeros((SIZE, SIZE, 3), np.float32)
            scene._draw(tri[front], None, colours[front], None, None, eye, camera, focal, depth, picture, False, None)
            r = np.round(picture).astype(int)
            seen[np.unique(r[..., 0] + (r[..., 1] << 8) + (r[..., 2] << 16))] = True
    return seen[1:]


def _texture(entries, archive, name):
    """Copy a texture to the archive of the place, and return its name there."""
    source = txd.find(archive, name)
    if source is None:
        return ''  # some models of the game have a texture that does not exist
    entry = txd.ready(name, source)
    if entries.setdefault(name, entry) == entry:
        return name
    other = '%s_%s' % (name[:22], hashlib.md5(source).hexdigest()[:8])  # archives of the game use one name for different pictures
    entries[other] = txd.ready(other, source)
    return other


def _to_building(place, v):
    """Points of the world in the frame of the model of the building. A place file can give building.local another meaning."""
    return scene.Thing.local(place.building, v)


def _in_order(p, archive):
    """The same mesh with its opaque materials first, and equal see-through materials next to each other, so that dff.write joins them."""
    key = lambda i: (p.materials[i]['colour'][3] < 255 or txd.see_through(archive, p.materials[i]['texture']), repr(dff._same_material(p.materials[i])))
    order = sorted(range(len(p.materials)), key=key)
    place_of = np.empty(len(order), int)
    place_of[order] = np.arange(len(order))
    p.mat, p.materials = place_of[p.mat], [p.materials[i] for i in order]
    return p


def _join(place, things, name):
    """One thing from several, with the origin and the direction of the building."""
    entries = txd.own.setdefault(place.archive, {})
    parts, solid = [], col.Collision(name)
    for t in things:
        meshes = _simple(t.parts) if _is_small_and_fine(place, t) else t.parts
        for p, seen in zip(meshes, _seen(meshes, bool(_flags(place, t) & TWO_SIDED))):
            if not seen.any():
                continue
            q = p.keep(np.flatnonzero(seen))
            q.v = _to_building(place, t.world(q.v))
            if q.normal is not None:
                q.normal = q.normal @ t.rows @ place.building.rows.T
            if t.archive != place.archive:
                q.materials = [{**m, 'texture': _texture(entries, t.archive, m['texture']) if m['texture'] else '', 'mask': ''} for m in q.materials]
            if not (p.flags or TINTED) & TINTED:
                q.materials = [{**m, 'colour': (255, 255, 255, 255)} for m in q.materials]
            q.flags = TINTED
            parts.append(q)
        _add_collision(solid, place, t)
    whole = scene.Thing(name, place.archive, place.building.position, place.building.rows, [_in_order(dff.merge(parts), place.archive)], solid)
    whole.parts[0].render = _render(parts[0])
    whole.flags = _flags(place, things[0])
    return whole


def _add_collision(solid, place, thing):
    c = thing.collision
    if c is None:
        return
    move = lambda v: _to_building(place, thing.world(v))
    if len(c.t):
        solid.add(move(c.v), c.t, c.mat, c.light)
    solid.spheres += [(*move(np.array(s[:3])), *s[3:]) for s in c.spheres]
    straight = np.allclose(abs(thing.rows @ place.building.rows.T).max(1), 1, atol=1e-3)
    for b in c.boxes:
        if straight:
            corners = move(np.array([[b[i], b[j], b[k]] for i in (0, 3) for j in (1, 4) for k in (2, 5)]))
            solid.boxes.append((*corners.min(0), *corners.max(0), *b[6:]))
        else:
            one = col.Collision('')
            one.boxes = [b]
            tri = one.triangles_as_stored().reshape(-1, 3)
            solid.add(move(tri), np.arange(len(tri)).reshape(-1, 3), b[6], b[9])


def _with_one_texture(place, thing):
    """The meshes of one of our models, in which parts with the same texture in at least three colours use one new texture with all of these
    colours. That needs one draw call instead of one for each colour. Only for parts on which the texture does not repeat."""
    p = dff.merge([q for q in thing.parts if len(q.t)])
    p = p.keep(np.arange(len(p.t)))  # a copy. Points at the edge between two materials are split below.
    p.v, p.uv, p.normal, p.day, p.night = [None if a is None else np.asarray(a)[p.t.ravel()] for a in (p.v, p.uv, p.normal, p.day, p.night)]
    p.t = np.arange(len(p.v)).reshape(-1, 3)
    together = {}
    for i, m in enumerate(p.materials):
        uv = p.uv[p.t[p.mat == i]].reshape(-1, 2)
        if m['texture'] and len(uv) and (np.ptp(uv, axis=0) < 1.01).all() and m['colour'][3] == 255 and not txd.see_through(thing.archive, m['texture']):
            together.setdefault(repr({**m, 'colour': 0}), []).append(i)
    changed = False
    for numbers in together.values():
        colours = sorted({p.materials[i]['colour'] for i in numbers})
        if len(colours) < 3 or len(numbers) > (1024 // CELL) ** 2:
            continue
        side = next(n for n in (2, 4, 8) if n * n >= len(numbers))
        whole, inner = Image.new('RGB', (side * CELL, side * CELL)), CELL - 2 * EDGE
        name = p.materials[numbers[0]]['texture']
        source = np.asarray(txd.decode(txd.find(thing.archive, name)).convert('RGB')).astype(float)
        for n, i in enumerate(numbers):
            faces = p.t[p.mat == i].ravel()
            low = p.uv[faces].min(0)
            shift = np.round((low % 1) * (source.shape[1], source.shape[0])).astype(int)
            tinted = np.roll(source, (-shift[1], -shift[0]), (0, 1)) * np.array(p.materials[i]['colour'][:3]) / 255
            small = np.asarray(Image.fromarray(tinted.round().astype(np.uint8)).resize((inner, inner), Image.LANCZOS))
            whole.paste(Image.fromarray(np.pad(small, ((EDGE, EDGE), (EDGE, EDGE), (0, 0)), 'wrap')), (n % side * CELL, n // side * CELL))
            p.uv[faces] = ((n % side, n // side) + (EDGE + (p.uv[faces] - low) * inner) / CELL) / side
        new = '%s_%s' % (name[:18], hashlib.md5(whole.tobytes()).hexdigest()[:8])
        txd.own.setdefault(place.archive, {})[new] = txd.encode(new, whole)
        for i in numbers:
            p.materials[i] = {**p.materials[i], 'texture': new, 'colour': (255, 255, 255, 255)}
        changed = True
    return [p] if changed else thing.parts


def _change(place, which, parts):
    """Give some of our models in this copy of a place other meshes. The things of the original place stay as they are."""
    meshes = {t.number: parts(t) for t in place.new if not _is_film(place, t) and which(t)}

    def changed(thing):
        out = copy.copy(thing)
        out.parts = meshes[thing.number]
        return out
    place.room, place.new = ([changed(t) if t.number in meshes else t for t in every] for every in (place.room, place.new))


def packed(place):
    """A copy of the place with its plain furniture in as few models as possible. The place itself stays as it is."""
    out, together = copy.copy(place), {}
    for t, g in zip(place.room, visible.groups(place)):
        way = _way_of_drawing(place, t) if _is_plain(place, t, g) else None
        if way:
            together.setdefault(way, []).append(t)
    out.room, out.new = list(place.room), list(place.new)
    for things in sorted(together.values(), key=len, reverse=True):
        if len(things) < 2 or out.used == 20:
            continue
        whole = _join(place, things, 'ar_%s_a%d' % (place.name.lower()[:12], out.used))
        whole.number, whole.group = place.numbers + out.used, visible.Group.INSIDE
        out.used += 1
        out.room = [t for t in out.room if t not in things] + [whole]
        placed = {t.number for t in out.room}
        out.new = [t for t in out.new if t not in things or t.number in placed] + [whole]
    if cost.triangles(out) > cost.MOST_TRIANGLES:
        _change(out, lambda t: t in place.new and len(checks._floor(place.building, [t])) < ROOM, lambda t: _only_seen(place, t))
    if cost.draw_calls(out) > cost.MOST_DRAW_CALLS:
        _change(out, lambda t: t.archive == place.archive, lambda t: _with_one_texture(place, t))
    return out
