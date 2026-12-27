"""Doors of a real size that swing. The doors of the game are 1.5 m wide and 2.5 m high, which is far too large for a toilet or a staff room.

These are the same doors, made smaller. An entry in object.dat makes the game open them when somebody pushes, as for the doors of OSA."""
import numpy as np
from PIL import Image

import assets
import col
import dff
import scene
import txd

WIDE, HIGH = 0.95, 2.10
LEAF, HANDLE = 0.05, 0.07  # the knobs of the game are up to 15 cm long
FIRST = 12300
ARCHIVE = 'ar_doors'  # the textures of all our doors. Some archives of the game are very large, and a door needs one or two textures.
# style -> the door of the game that it is made from
STYLES = {
    'panel': 1502,    # brown wood with four panels: toilets, offices, bedrooms
    'dark': 1494,     # dark planks: a cabin, a store room
    'office': 15322,  # red-brown wood with a brass plate: offices, a sheriff
    'steel': 15297,   # grey steel with a small grid: staff only, cells, back rooms
    'kitchen': 1523,  # stainless steel with a round window: kitchens
    'worn': 1498,     # white paint that comes off: old houses
    'push': 1537,     # grey metal with a push bar: exits
    'glass': 15655,   # wood with wire glass: small shops
}
# The originals have these parts only at the front: the handle, and for 'push' also the panel.
LIFTED = {'panel': 0.24, 'panel_low': 0.31, 'push': 0.17}  # metres, to bring the handle to about 1 m
ONE_SIDED = {'glass': ('cj_chrome2',), 'push': ('cj_chrome2', 'cj_gen_glass2')}
# Shop doors that people look through: style -> (width, height, colour of the aluminium frame)
CLEAR = {'shop': (1.5, 2.42, (118, 122, 126, 255)),
         'shop_narrow': (0.95, 2.10, (118, 122, 126, 255)),
         'shop_tall': (1.535, 2.53, (118, 122, 126, 255))}  # in the place of a door of the original map
# Doors of the original map with the handle on the side of the hinge. They never swung in the original game. We mirror them and keep
# their size, so they fit in the place of the original.
MIRRORED = {'front': 1506}  # pale green wood with a letter box: houses
# barn: dark boards with a latch, 1.20 x 2.19 m, for shacks and barns. glazed: gen_doorext04, wood with panes, for houses. It keeps its size
OWN = ['barn', 'glazed']
# See-through like CLEAR, with a slim frame of dark wood and brass handles, for elegant places: style -> (width, height, colour of the frame)
SLIM = {'portal': (0.95, 2.10, (48, 30, 24, 255))}
# A MIRRORED door painted white, with a brass knob: style -> the style that it is made from. For white wooden buildings.
TINTED = {'front_white': 'front'}
# A lower door for old cabins, where a leaf of the usual height would pass into the eave: style -> (the style that it is made from, height)
LOW = {'panel_low': ('panel', 1.92)}
# One leaf of the great door on the front of the observatory: dark wood with iron, cut from the painted door of the map.
# Two leaves hung 3.6 m apart leave 0.4 mm between them. A strip over that slit would stop a leaf that swings one of the two ways,
# so the leaves are this wide instead: the far corner of one still passes the edge of the other.
GREAT = {'great': (1.7998, 3.21)}  # style -> (width, height)
ALL = [*STYLES, *CLEAR, *MIRRORED, *OWN, *SLIM, *TINTED, *LOW, *GREAT]  # the place in this list gives the model number, so new styles go at the end
NAMES = {s: 'ar_door_' + s for s in ALL}
NUMBERS = {s: FIRST + i for i, s in enumerate(ALL)}
_made = {}


def model(style):
    """(parts, collision, archive) with the hinge at the origin and the door along +x."""
    if style in {**CLEAR, **SLIM} and style not in _made:
        _made[style] = _with_textures(*_clear(style))
    if style in MIRRORED and style not in _made:
        _made[style] = _with_textures(*_mirrored(style))
    if style in TINTED and style not in _made:
        _made[style] = _white(style)
    if style == 'barn' and style not in _made:
        _made[style] = _with_textures(*_barn())
    if style == 'glazed' and style not in _made:
        _made[style] = _with_textures(*_glazed())
    if style in GREAT and style not in _made:
        _made[style] = _great(style)
    if style not in _made:
        source_style, height = LOW.get(style, (style, HIGH))
        name, archive = assets.models()[STYLES[source_style]][:2]
        parts = dff.read(assets.files().get(name + '.dff'))
        v = np.vstack([p.v for p in parts])
        low, high = v.min(0), v.max(0)
        size = np.array([WIDE / (high[0] - low[0]), 1, height / (high[2] - low[2])])
        fit = lambda q: (np.asarray(q) - (low[0], 0, low[2])) * size
        for p in parts:
            p.v = fit(p.v)
        _thin(parts)
        for p in parts:  # shrinking the door has moved its handle down
            chrome = [i for i, m in enumerate(p.materials) if m['texture'] == 'cj_chrome2']
            p.v[np.unique(p.t[np.isin(p.mat, chrome)]), 2] += LIFTED.get(style, 0)
        if style in ONE_SIDED:
            parts = [_on_both_sides(p, ONE_SIDED[style]) for p in parts]
        if style == 'kitchen':
            parts = [dff.merge([*parts, _push_plates(parts[0])])]
        c = col.Collision(NAMES[style], NUMBERS[style])
        source = col.find(name)
        kind = int(source.boxes[0][2]) if len(getattr(source, 'boxes', [])) and len(source.boxes[0]) > 2 else 0
        _box(c, np.array([0.02, -0.04, 0.02]), np.array([WIDE - 0.02, 0.04, height - 0.02]), kind)
        parts, c, ours = _with_textures(parts, c, archive)
        if source_style == 'panel':
            _without_painted_knob(parts)
        _made[style] = parts, c, ours
    return _made[style]


def _without_painted_knob(parts):
    """The texture of the panel door has a small knob, below the knob of the model that LIFTED raised. Put plain wood over it."""
    for m in [m for p in parts for m in p.materials if m['texture'].startswith('cj_wooddoor5')]:
        picture = txd.decode(txd.own[ARCHIVE][m['texture']]).convert('RGBA')
        w, h = picture.size
        box = lambda top: (w * 222 // 256, h * top // 512, w * 247 // 256, h * (top + 28) // 512)
        picture.paste(picture.crop(box(278)), box(318))  # the same upright board, a little higher
        m['texture'] = 'panel_door_wood'
        txd.own[ARCHIVE][m['texture']] = txd.encode(m['texture'], picture)


def _barn():
    """The door of an old shack. Both faces have the part of the texture that the building shows, so the latch is away from the hinge
    from both sides."""
    wide, high = 1.20, 2.19
    v, t, mat, uv, normal, day, night = [], [], [], [], [], [], []

    def block(low, up, material, uv_of, day_colour):
        for axis in range(3):
            for side in (0, 1):
                a, b = [k for k in range(3) if k != axis]
                corners = []
                for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = [0, 0, 0]
                    q[axis], q[a], q[b] = (low, up)[side][axis], (low, up)[x][a], (low, up)[y][b]
                    corners.append(q)
                n = np.zeros(3)
                n[axis] = 2 * side - 1
                if np.cross(np.subtract(corners[1], corners[0]), np.subtract(corners[2], corners[0])) @ n < 0:
                    corners.reverse()
                start = len(v)
                v.extend(corners)
                uv.extend(uv_of(q, a, b) for q in corners)
                normal.extend([n] * 4)
                day.extend([day_colour] * 4)
                night.extend([(33, 28, 20, 255)] * 4)
                t.extend([(start, start + 1, start + 2), (start, start + 2, start + 3)])
                mat.extend([material, material])

    # Where the flat door of the building has the texture, measured from the hinge.
    painted = lambda q, a, b: ((q[0] - 0.031) / 1.141 * 0.5, (2.154 - q[2]) / 2.149 * 0.999)
    metal = lambda q, a, b: (q[a], q[b])
    block((0, -0.025, 0), (wide, 0.025, high), 0, painted, (11, 10, 9, 255))
    for side in (-1, 1):  # a handle on each face, on the latch that the texture has at 0.87 m
        near, far = sorted((side * 0.025, side * 0.065))
        block((1.11, near, 0.855), (1.14, far, 0.885), 1, metal, (40, 34, 28, 255))
        near, far = sorted((side * 0.065, side * 0.085))
        block((1.01, near, 0.855), (1.14, far, 0.885), 1, metal, (40, 34, 28, 255))
    part = dff.Part(np.array(v, float), t, mat, [dff.material('sw_barndoor1'), dff.material('gen_rusty_poll')], uv, np.array(normal),
                    np.array(day, np.uint8), np.array(night, np.uint8))
    c = col.Collision(NAMES['barn'], NUMBERS['barn'])
    _box(c, np.array([0.02, -0.04, 0.02]), np.array([wide - 0.02, 0.04, high - 0.02]), 0)
    return [part], c, 'sw_oldshack'


def _glazed():
    """The glazed wooden front door of a house, gen_doorext04, as a door that swings. The door of the game keeps its size of 1.5 x 2.5 m, but its leaf becomes 5 cm thick. It has a handle on one
    face only, so we copy that handle to the other face. It stays at the side away from the hinge."""
    name, archive = assets.models()[1501][:2]
    parts = dff.read(assets.files().get(name + '.dff'))
    every = np.vstack([q.v for q in parts])
    leaf_back, leaf_front = -0.062, 0.086  # the two faces of the leaf in the model of the game; the handle sticks out below
    handle_scale = min(1, HANDLE / (leaf_back - every[:, 1].min()))
    for part in parts:
        metal = [i for i, m in enumerate(part.materials) if m['texture'].lower() == 'cj_chrome2']
        faces, of = np.asarray(part.t), np.asarray(part.mat)
        handle = np.isin(of, metal)
        ours = np.unique(faces[handle])
        assert not np.isin(ours, faces[~handle]).any(), 'the handle shares points with the leaf'
        v = np.array(part.v, float)
        y = v[:, 1].copy()
        v[:, 1] = (y - (leaf_back + leaf_front) / 2) * LEAF / (leaf_front - leaf_back)
        v[ours, 1] = -LEAF / 2 + (y[ours] - leaf_back) * handle_scale
        # the second handle: the same points mirrored through the leaf, with the faces turned around
        copy = np.arange(len(v))
        copy[ours] = len(v) + np.arange(len(ours))
        extra = {k: np.array(getattr(part, k))[ours] for k in ('uv', 'normal', 'day', 'night')
                 if getattr(part, k) is not None and len(getattr(part, k))}
        if 'normal' in extra:
            extra['normal'] = extra['normal'] * (1, -1, 1)
        for k, value in extra.items():
            setattr(part, k, np.concatenate([np.array(getattr(part, k)), value]))
        part.v = np.vstack([v, v[ours] * (1, -1, 1)])
        part.t = np.vstack([faces, copy[faces[handle]][:, ::-1]])
        part.mat = np.concatenate([of, of[handle]])
    every = np.vstack([q.v for q in parts])
    low, high = every.min(0), every.max(0)
    solid = col.Collision(NAMES['glazed'], NUMBERS['glazed'])
    _box(solid, np.array([low[0] + 0.02, -0.04, low[2] + 0.02]), np.array([high[0] - 0.02, 0.04, high[2] - 0.02]), 0)
    return parts, solid, archive


def _on_both_sides(p, textures):
    """Give the back of a door the handle and the panel that the original has only at its front."""
    names = [m['texture'] for m in p.materials]
    back = p.keep(np.flatnonzero([names[m] in textures for m in p.mat]))
    back.v, back.t = back.v * (1, -1, 1), back.t[:, ::-1]
    if back.normal is not None:
        back.normal = back.normal * (1, -1, 1)
    back.extension = b''
    return dff.merge([p, back])


def _push_plates(like):
    """A steel plate on each side of the kitchen door, where hands push it. like: the mesh of the door, for its material and its light."""
    v, uv, normal, t = [], [], [], []
    for side in (-1, 1):
        y = side * (LEAF / 2 + 0.004)
        corners = [(0.80, y, 1.0), (0.90, y, 1.0), (0.90, y, 1.3), (0.80, y, 1.3)]
        n = len(v)
        v += corners
        uv += [(0.45, 0.60), (0.55, 0.60), (0.55, 0.45), (0.45, 0.45)]  # a plain bright part of the steel
        normal += [(0, side, 0)] * 4
        t += [(n, n + 1, n + 2), (n, n + 2, n + 3)] if side < 0 else [(n, n + 2, n + 1), (n, n + 3, n + 2)]
    steel = next(m for m in like.materials if m['texture'] == 'cj_pizza_door')
    light = lambda c, bright: None if c is None else np.tile(np.minimum(np.asarray(c, float).mean(0) * (bright, bright, bright, 1), 255).astype(np.uint8), (len(v), 1))
    return dff.Part(np.array(v), t, np.zeros(len(t), int), [steel], uv, None if like.normal is None else np.array(normal, float),
                    light(like.day, 1.25), light(like.night, 1.25), flags=like.flags)


def _with_textures(parts, c, archive):
    """Copy the textures of a door from the archive of the game to ours."""
    entries = txd.own.setdefault(ARCHIVE, {})
    # Two meshes of a door can have the same material, and it gets its new name only once.
    for m in {id(m): m for p in parts for m in p.materials if m['texture']}.values():
        source, name = txd.find(archive, m['texture']), m['texture']
        entry = txd.ready(name, source)
        if entries.setdefault(name, entry) != entry:
            # Archives of the game use the same name for different pictures.
            m['texture'] = '%s_%s' % (name[:20], archive[:10])
            entries[m['texture']] = txd.ready(m['texture'], source)
    return parts, c, ARCHIVE


def _thin(parts):
    """Make the leaf 5 cm thick, so that its edges are inside our walls of 10 cm, and the handles at most HANDLE long.

    The doors of the game are up to 17 cm thick at the edge. Their faces would be about 1 cm before the wall, which flickers."""
    v = np.vstack([p.v for p in parts])
    edge = v[(v[:, 0] < 0.02) | (v[:, 0] > WIDE - 0.02)][:, 1]
    low, high = edge.min(), edge.max()
    front, back = (min(1, HANDLE / max(q, 1e-6)) for q in (low - v[:, 1].min(), v[:, 1].max() - high))
    for p in parts:
        y = p.v[:, 1]
        p.v[:, 1] = np.where(y < low, (y - low) * front - LEAF / 2, np.where(y > high, (y - high) * back + LEAF / 2, (y - low) / (high - low) * LEAF - LEAF / 2))


def _mirrored(style):
    name, archive = assets.models()[MIRRORED[style]][:2]
    parts = dff.read(assets.files().get(name + '.dff'))
    v = np.vstack([p.v for p in parts])
    low, high = v.min(0), v.max(0)
    for p in parts:
        p.v = np.asarray(p.v) * (-1, 1, 1) + (low[0] + high[0], 0, 0)
        p.t = np.asarray(p.t)[:, ::-1]
        if p.normal is not None and len(p.normal):
            p.normal = np.asarray(p.normal) * (-1, 1, 1)
    c = col.Collision(NAMES[style], NUMBERS[style])
    _box(c, np.array([low[0] + 0.02, -0.04, low[2] + 0.02]), np.array([high[0] - 0.02, 0.04, high[2] - 0.02]), 0)
    return parts, c, archive


def _white(style):
    parts, c, archive = _mirrored(TINTED[style])
    c.name, c.model = NAMES[style], NUMBERS[style]
    material = parts[0].materials[0]
    old = np.asarray(txd.image(archive, material['texture']))[..., :3].astype(float)
    light = old @ (0.3, 0.6, 0.1)
    new = np.repeat((255 - (255 - light) * 0.55 + 12).clip(0, 250)[..., None], 3, 2)
    brass = light[..., None] / 255 * (300, 225, 100)
    warm = old[..., 0] - old[..., 2] > 30  # the letter box
    y, x = np.mgrid[:old.shape[0], :old.shape[1]]
    knob = (x - 70.5) ** 2 + (y - 64) ** 2 <= 3.0 ** 2  # where the texture of 128 x 128 has its small knob
    warm[:, :64] = False  # the other half of the texture is a yellow door, which this model does not show
    new[warm] = brass[warm]
    new[knob] = np.where((x - 69.5) ** 2 + (y - 63) ** 2 <= 1.5 ** 2, 1.0, 0.0)[knob][:, None] * (60, 50, 30) + (190, 145, 60)
    material['texture'] = 'white_front_door'
    for p in parts:  # the game's door has a dim day light, which leaves white paint grey
        if p.day is not None:
            p.day = np.array(p.day)
            p.day[:, :3] = np.minimum(p.day[:, :3] * 1.6, 255)
    txd.own.setdefault(ARCHIVE, {})[material['texture']] = txd.encode(material['texture'], Image.fromarray(new.clip(0, 255).astype(np.uint8)))
    return parts, c, ARCHIVE


def _clear(style):
    """A frame around a pane of glass. A CLEAR door has a bar to push across the middle, a SLIM door a brass handle on each face."""
    wide, high, metal = {**CLEAR, **SLIM}[style]
    v, t, mat, uv, normal = [], [], [], [], []

    def block(low, up, m):
        for axis in range(3):
            for side in (0, 1):
                a, b = [k for k in range(3) if k != axis]
                corners = []
                for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = [0, 0, 0]
                    q[axis], q[a], q[b] = (low, up)[side][axis], (low, up)[x][a], (low, up)[y][b]
                    corners.append(q)
                n = np.zeros(3)
                n[axis] = 2 * side - 1
                if np.cross(np.subtract(corners[1], corners[0]), np.subtract(corners[2], corners[0])) @ n < 0:
                    corners.reverse()
                start = len(v)
                v.extend(corners)
                uv.extend([(q[a] * 2, q[b] * 2) for q in corners])
                normal.extend([n] * 4)
                t.extend([(start, start + 1, start + 2), (start, start + 2, start + 3)])
                mat.extend([m, m])
    e, bottom, d = (0.055, 0.14, 0.025) if style in SLIM else (0.09, 0.22, 0.025)
    block((0, -d, 0), (e, d, high), 0)
    block((wide - e, -d, 0), (wide, d, high), 0)
    block((e, -d, high - e), (wide - e, d, high), 0)
    block((e, -d, 0), (wide - e, d, bottom), 0)
    if style in SLIM:
        for side in (-1, 1):  # an upright handle at the side away from the hinge, not at the edge, which door_gaps measures
            near, far = sorted((side * d, side * (d + 0.05)))
            block((wide - 0.052, near, 0.85), (wide - 0.028, far, 1.33), 2)
    else:
        block((e, -d - 0.045, 0.98), (wide - e, d + 0.045, 1.03), 0)  # the bar to push
    block((e, -0.004, bottom), (wide - e, 0.004, high - e), 1)
    metal_, glass = dff.material('', metal), dff.material('', (150, 175, 175, 60))
    brass = [dff.material('', (196, 154, 72, 255))] if style in SLIM else []
    light = np.tile(np.array([[205, 205, 205, 255]], np.uint8), (len(v), 1))
    part = dff.Part(np.array(v, float), t, mat, [metal_, glass, *brass], uv, np.array(normal, float), light, (light * [0.45, 0.45, 0.45, 1]).astype(np.uint8))
    c = col.Collision(NAMES[style], NUMBERS[style])
    _box(c, np.array([0.02, -0.04, 0.02]), np.array([wide - 0.02, 0.04, high - 0.02]), 0)
    return [part], c, 'ext_doors_old'


def _great(style):
    """A leaf with the picture of the painted door of the observatory (4.33 x 4.9 m) that it takes the place of, and an iron ring
    at 1 m on both faces. Hung at y=-1.8 and y=+1.8 from the middle of the painted door, two closed leaves show its picture
    without a break."""
    wide, high = GREAT[style]
    picture = txd.decode(txd.find('griffobs_las', 'lasbevcit7')).convert('RGBA')
    # The painting has a ring at 1.9 m on one half. Put the plain rail of the other half over it.
    picture.paste(picture.crop((23, 143, 47, 171)), (142, 143))
    txd.own.setdefault(ARCHIVE, {})['great_door'] = txd.encode('great_door', picture)
    v, t, mat, uv, normal = [], [], [], [], []

    def block(low, up, material, uv_of):
        for axis in range(3):
            for side in (0, 1):
                a, b = [k for k in range(3) if k != axis]
                corners = []
                for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = [0, 0, 0]
                    q[axis], q[a], q[b] = (low, up)[side][axis], (low, up)[x][a], (low, up)[y][b]
                    corners.append(q)
                n = np.zeros(3)
                n[axis] = 2 * side - 1
                if np.cross(np.subtract(corners[1], corners[0]), np.subtract(corners[2], corners[0])) @ n < 0:
                    corners.reverse()
                start = len(v)
                v.extend(corners)
                uv.extend(uv_of(q, n) for q in corners)
                normal.extend([n] * 4)
                t.extend([(start, start + 1, start + 2), (start, start + 2, start + 3)])
                mat.extend([material, material])

    def painted(q, n):
        if not n[1]:  # the edges: plain dark wood
            return 0.012 + 0.004 * (q[0] > wide / 2), -0.5 - 0.004 * (q[2] > high / 2)
        # the painting starts 2.16 m to the side of the middle and 10 cm below the leaf
        return (0.36 + q[0] if n[1] < 0 else 3.96 - q[0]) / 4.33, -(q[2] + 0.1) / 4.9

    block((0, -LEAF / 2, 0), (wide, LEAF / 2, high), 0, painted)
    for side in (-1, 1):  # on each face a plate and, under it, a square ring
        for x0, x1, z0, z1, out in ((1.56, 1.68, 1.02, 1.14, 0.012), (1.54, 1.70, 1.01, 1.035, 0.035), (1.54, 1.70, 0.88, 0.905, 0.035),
                                    (1.54, 1.565, 0.905, 1.01, 0.035), (1.675, 1.70, 0.905, 1.01, 0.035)):
            near, far = sorted((side * LEAF / 2, side * (LEAF / 2 + out)))
            block((x0, near, z0), (x1, far, z1), 1, lambda q, n: (0.0, 0.0))
    day, night = (np.tile(np.array([c], np.uint8), (len(v), 1)) for c in ((111, 111, 111, 255), (30, 22, 9, 255)))
    part = dff.Part(np.array(v, float), t, mat, [dff.material('great_door'), dff.material('', (92, 94, 102, 255))], uv,
                    np.array(normal), day, night)
    c = col.Collision(NAMES[style], NUMBERS[style])
    _box(c, np.array([0.02, -0.04, 0.02]), np.array([wide - 0.02, 0.04, high - 0.02]), 0)
    return [part], c, ARCHIVE


def flags(style):
    """Glass is drawn after everything else."""
    return 4 if style in CLEAR or style in SLIM or style == 'glazed' else 0


def _box(c, low, high, kind):
    x0, y0, z0 = low
    x1, y1, z1 = high
    v = np.array([[x, y, z] for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    # The front of a face in a model is counter-clockwise, which add_faces expects.
    t = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    c.add_faces(v, np.array(t), kind)


def thing(style, position, rows):
    parts, c, archive = model(style)
    t = scene.Thing(NAMES[style], archive, position, rows, parts, c, NUMBERS[style])
    t.flags, t.door = flags(style), style
    return t


def object_lines(styles):
    return ['%s,\t5.0,\t5.0,\t0.98,\t0.1,\t50.0,\t0.0,\t1.0,\t0,\t6,\t1,\t0,\t0,\t0.0, 0.0, 0.0,\tnone' % NAMES[s] for s in styles]
