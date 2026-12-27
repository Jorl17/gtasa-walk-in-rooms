"""What the walk-in Ammu-Nations share: the counter and racks of the game, the company sign, barred windows, and the lines of
Open San Andreas for the shop and its people. places/ammu_blueberry.py uses it."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import assets
import cut
import dff
import scene
import sets
import txd

# Where the seller of the shop script stands in each room of the game. The script has the spot of AMMUN1 and one offset per room
# (script.img, ammu.scm). Everything else of the shop (marker, cameras) has a fixed place from there.
SELLER = {name: (296.506 + x, -40.35 + y, 1000.54 + z) for name, (x, y, z) in {
    'AMMUN1': (0, 0, 0), 'AMMUN2': (-0.765, -42.311, -0.013), 'AMMUN3': (-6.264, -71.34, -0.002),
    'AMMUN4': (11.642, -102.936, -1.929), 'AMMUN5': (16.285, -127.781, -1.929)}.items()}
AREA = {'AMMUN1': 1, 'AMMUN2': 4, 'AMMUN3': 6, 'AMMUN4': 7, 'AMMUN5': 6}
BOARDS = ('ammo_gunboard', 'ammu_gunboard2', 'ammu_gunboard3', 'ammu_gunboard4')  # pegboards with pistols and rifles


def room_model(name, x, y, z):
    """A model of an Ammu-Nation room of the game, by its name, near a point of that room."""
    return min((t for t in scene.around(x, y, 60, AREA['AMMUN2'], z) if t.name == name), key=lambda t: math.hypot(t.position[0] - x, t.position[1] - y))


def _in_room(thing):
    """For the functions of cut.py: boxes are in the coordinates of the room of the game."""
    return dict(rows=thing.rows.T, origin=thing.local((0, 0, 0)))


def counter(p, turn, at):
    """The counter of the AMMUN2 room with its glass cabinets and the boxes on it, placed so that the seller stands at the
    local point `at`. Calls p.put, so p.zone_numbers then moves the shop script with the counter."""
    seller = SELLER['AMMUN2']
    thing = room_model('gun_counter09', seller[0], seller[1], seller[2])
    # The model also has cabinets far from the counter.
    gone = [((0, -200, 0), (291.9, 0, 2000)), ((0, -80.4, 0), (400, 0, 2000)), ((300, -200, 0), (400, 0, 2000))]
    for low, high in gone:
        thing.parts = [cut.part(q, low, high, **_in_room(thing)) for q in thing.parts]
        thing.collision = cut.collision(thing.collision, low, high, **_in_room(thing))
    boxes = room_model('vg_mun_xtras3', seller[0], seller[1], seller[2])
    # Only what lies on the counter and on its short side, not what was on the wall behind it.
    goods = _whole_pieces(boxes, lambda low, high: 292 < low[0] and high[0] < 299.6 and -86.4 < low[1] and high[1] < -80.4
                          and 1001.45 < low[2] and high[2] < 1002.3 and (low[1] > -82.6 or high[0] < 293.5))
    goods = scene.Thing(boxes.name, boxes.archive, boxes.position, boxes.rows, goods, number=boxes.number)
    # Without an empty one of its own, the model would keep the collision of the whole large model of the game.
    goods.collision = sets.col.Collision('new', 0)
    thing, goods = p.put([thing, goods], turn, (seller[0], seller[1], 1000.52), at)[:2]
    p.model(thing)
    p.model(goods)
    return thing


def _whole_pieces(thing, wanted):
    """The connected pieces of a model for which wanted(lowest corner, highest corner) is true, as parts of that model."""
    out = []
    for part in thing.parts:
        world = thing.world(part.v)
        _, same = np.unique(np.round(world, 3), axis=0, return_inverse=True)
        points = same.reshape(-1)[part.t]
        parent = list(range(points.max() + 1))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for a, b, c in points:
            parent[root(a)] = root(b)
            parent[root(b)] = root(c)
        group = np.array([root(a) for a in points[:, 0]])
        keep = []
        for k in np.unique(group):
            v = world[part.t[group == k]].reshape(-1, 3)
            if wanted(v.min(0), v.max(0)):
                keep += list(np.flatnonzero(group == k))
        if keep:
            out.append(part.keep(keep))
    return out


def pieces(sources, low, high, turn=0, textures=lambda name: True):
    """Whole pieces of furniture out of the large models of a room of the game: every connected piece with its middle in the box.
    Returns parts around the middle of the floor under them, turned by `turn` degrees. sources: names of models.
    textures: which faces to take, by the name of their texture."""
    def wanted(a, b):
        middle = (a + b) / 2
        return (middle > low).all() and (middle < high).all() and (b - a).max() < 4
    out = []
    for name in sources:
        thing = room_model(name, (low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2])
        for part in _whole_pieces(thing, wanted):
            keep = [i for i in range(len(part.t)) if textures(part.texture(i))]
            if keep:
                out.append((part.keep(keep), thing))
    assert out, 'no pieces in the box'
    allv = np.vstack([t.world(q.v[q.t].reshape(-1, 3)) for q, t in out])
    origin = np.array([*(allv.min(0) + allv.max(0))[:2] / 2, allv[:, 2].min()])
    a = math.radians(turn)
    rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    parts = []
    for part, thing in out:
        normal = None if part.normal is None else part.normal @ thing.rows @ rows
        q = dff.Part((thing.world(part.v) - origin) @ rows, part.t, part.mat, part.materials, part.uv, normal, part.day, part.night, part.name, b'', part.flags)
        q.render = part.render
        parts.append((q, thing.archive))
    return parts


class Island:
    """Furniture from pieces(), that can stand in a place more than once with one model number."""

    def __init__(self, p, parts):
        for q, archive in parts:
            for m in q.materials:
                # A texture that the place already has can be given to a piece in the place of its own.
                if m['texture'] and m['texture'] not in txd.own.get(p.archive, {}):
                    p.texture(m['texture'], like=(archive, m['texture']))
        self.p, self.parts, self.thing = p, [q for q, _ in parts], None
        v = np.vstack([q.v for q in self.parts])
        self.low, self.high = v.min(0), v.max(0)

    def place(self, at, yaw=0):
        """at: the local point on the floor under its middle. yaw: degrees counter-clockwise."""
        p = self.p
        rows = sets.turn(yaw) @ p.building.rows
        half = (self.high - self.low)[:2] / 2 - 0.02
        if self.thing is None:
            solid = sets.col.Collision('new', 0)
            solid.boxes.append((-float(half[0]), -float(half[1]), 0.0, float(half[0]), float(half[1]), float(self.high[2]), 0, 0, 187, 0))
            self.thing = p.make(self.parts, at, solid, rows=rows)
        else:
            t = self.thing
            p.room.append(scene.Thing(t.name, t.archive, p.world(at)[0], rows, t.parts, t.collision, t.number))


def company_sign(s, width, z, y=-0.03):
    """The sign over the door of every Ammu-Nation, from the picture of the game, on the wall of a set. Returns its height."""
    height = width / 5.2
    for i, name in enumerate(('dt_ammu_sign1', 'dt_ammu_sign2')):
        s.place.texture(name, like=('cunte_blockammo', name))
        x0, x1 = -width / 2 + i * width / 2, i * width / 2
        s.mesh.face([(x0, y, z), (x1, y, z), (x1, y, z + height), (x0, y, z + height)], (0, -1, 0), name, fit=True, light=1.15)
    s.mesh.box((-width / 2 - 0.05, y + 0.005, z - 0.05), (width / 2 + 0.05, 0, z + height + 0.05), sets.STEEL, sets.DARK, skip='Y')
    return height


def barred_windows(p, windows, inner, outer, sill, top, pane_at):
    """Windows with steel bars in a wall that faces -x of the building, as an Ammu-Nation has. windows: (from y, to y) of each.
    inner and outer: x of the face of the room and of the painted window of the building. The holes must be cut already.
    Two models for all of them, and the openings for the checks."""
    s = sets.Set(p, 'windows', (0, 0, 0), -90, 0)
    frame, glass = s.mesh, sets.Mesh(s)
    steel = dict(texture=sets.STEEL, colour=(105, 110, 118))
    cream = dict(texture=sets.WHITE, colour=(205, 196, 176))
    for y0, y1 in windows:
        # The lining through the wall and the casing on the wall of the room.
        for low, high in (((outer - 0.01, y0 - 0.02, sill - 0.02), (inner, y0 + 0.03, top + 0.02)),
                          ((outer - 0.01, y1 - 0.03, sill - 0.02), (inner, y1 + 0.02, top + 0.02)),
                          ((outer - 0.01, y0 + 0.03, sill - 0.02), (inner, y1 - 0.03, sill + 0.03)),
                          ((outer - 0.01, y0 + 0.03, top - 0.03), (inner, y1 - 0.03, top + 0.02))):
            frame.box(low, high, **steel)
        for low, high in (((inner, y0 - 0.08, sill - 0.08), (inner + 0.025, y0 + 0.02, top + 0.08)),
                          ((inner, y1 - 0.02, sill - 0.08), (inner + 0.025, y1 + 0.08, top + 0.08)),
                          ((inner, y0 + 0.02, top - 0.02), (inner + 0.025, y1 - 0.02, top + 0.08)),
                          ((inner, y0 + 0.02, sill - 0.08), (inner + 0.05, y1 - 0.02, sill + 0.02))):
            frame.box(low, high, **cream)
        bars = max(2, round((y1 - y0) / 0.17))
        for y in np.linspace(y0, y1, bars + 1)[1:-1]:
            frame.box((outer + 0.012, y - 0.01, sill), (outer + 0.032, y + 0.01, top), **steel)
        for z in np.linspace(sill, top, 5)[1:-1]:
            frame.box((outer + 0.01, y0, z - 0.012), (outer + 0.036, y1, z + 0.012), **steel)
        ring = [(pane_at, y0, sill), (pane_at, y1, sill), (pane_at, y1, top), (pane_at, y0, top)]
        glass.face(ring, (-1, 0, 0), 'a51_glass', fit=True)
        frame.solid((pane_at - 0.02, y0, sill), (pane_at + 0.02, y1, top), 45)
        p.opening((outer - 0.01, y0, sill), (inner, y1, top), 0)
    frame.make()
    glass.make(glass=True)


def zone(p, interior, box):
    """The sections of Open San Andreas for the shop: its zone with the seller, who stands there before CJ is inside."""
    seller = SELLER[interior]
    return '''[Zone.%(name)s]
Interior=%(interior)s
Area=%(area)d
Shop=%(interior)s
Box=%(box)s
%(numbers)s
Virtual=AMUNAT
Aware=INTMAN
Preview1=179, %(seller)s, 0
Preview1Anim=WEAPONS, SHP_TRAY_POSE
PreviewRadius=80

[Indoor.%(name)s]
Box=%(box)s
Name=%(interior)s
Audio=%(audio)s
Sky=4
''' % dict(name=p.name, interior=interior, area=AREA[interior], box=box, numbers=p.zone_numbers, audio=interior.lower(),
           seller='%.3f,%.3f,%.3f' % seller)


def heading(p, d):
    """The heading in the world of a direction in the frame of the building."""
    return math.degrees(math.atan2(*(np.array([*d, 0]) @ p.building.rows)[:2] * (-1, 1))) % 360


def _at(p, xy, z):
    return '%.2f,%.2f,%.2f' % tuple(p.world((*xy, z))[0])


def customers(p, center, nodes, links, spots, exits):
    """[Shop.]: customers who walk in from the street. Points are (x, y) in the frame of the building, links and spots use the
    numbers of the nodes, and spots have the direction that the customer looks in."""
    lines = ['[Shop.%s]' % p.name, 'Center=' + _at(p, center, 1.1), 'Radius=50', 'PickRadius=30', 'Max=3', 'Interval=12,35', 'Outside=1']
    lines += ['Exit%d=%s' % (i + 1, _at(p, x, 1.1)) for i, x in enumerate(exits)]
    lines += ['Node%d=%s' % (i + 1, _at(p, x, 1.1)) for i, x in enumerate(nodes)]
    lines += ['Links=' + ','.join('%d-%d' % x for x in links)]
    lines += ['Spot%d=%d, %.0f' % (i + 1, n, heading(p, d)) for i, (n, d) in enumerate(spots)]
    return '\n'.join(lines) + '\n'


def crowd(p, center, inside, floor):
    """[Crowd.]: people who are inside when CJ arrives. inside: (model, (x, y), direction, animation)."""
    return '[Crowd.%s]\nCenter=%s\nRadius=45\n' % (p.name, _at(p, center, 1.1)) + ''.join(
        'Ped%d=%d, %s, %.0f\nPed%dAnim=%s\n' % (i + 1, model, _at(p, at, floor), heading(p, d), i + 1, anim)
        for i, (model, at, d, anim) in enumerate(inside))


def guns(p, lay_out):
    """Weapons of the game, with their own textures, as one model. lay_out: (model name, local point of the middle, yaw, flat).
    At yaw 0 the barrel points to +x. flat=False: the gun hangs, seen from -y. flat=True: it lies on its side."""
    meshes, out = {}, []
    for name, at, yaw, flat in lay_out:
        if name not in meshes:
            # The flash of a shot is part of the model of a weapon.
            meshes[name] = [q for q in dff.read(assets.files().get(name + '.dff')) if not any('muzzle' in m['texture'] for m in q.materials)]
            for q in meshes[name]:
                for m in q.materials:
                    _weapon_texture(p, name, m['texture'])
        v = np.vstack([q.v for q in meshes[name]])
        middle = (v.min(0) + v.max(0)) / 2
        lay = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float) if flat else np.eye(3)
        rows = lay @ sets.turn(yaw)
        for q in meshes[name]:
            normal = None if q.normal is None else q.normal @ rows
            day, night = (np.tile(np.array([k, k, k, 255], np.uint8), (len(q.v), 1)) for k in (190, 155))
            out.append(dff.Part((q.v - middle) @ rows + at, q.t, q.mat, q.materials, q.uv, normal, day, night, q.name, b'', q.flags))
    return p.make(out, (0, 0, 0))


def _weapon_texture(p, weapon, texture):
    """Some weapon models of the mods name a texture that only the archive of the unchanged game has."""
    archive = weapon
    if not txd.find(archive, texture):
        archive = 'vanilla_' + weapon
        txd.own[archive] = txd.textures(assets.Files(mods=False).get(weapon + '.txd'))
    p.texture(texture, like=(archive, texture))


# ---------------------------------------------------------------------------------------------- the range in a cellar
# The challenge of the shooting range (script SHRANGE) works in the coordinates of the range of the original Ammu-Nation 2.
# There the shooter of lane 1 stands at this point and shoots towards +x. The other lanes are 3.06 and 6.17 m towards -y.
RANGE_BASE = (303.08, -61.23, 1000.52)
RANGE_SPOT = (301.89, -77.26, 1000.52)  # the player walks to this point to start a challenge
LANES = (0.0, -3.06, -6.17)


def range_zone(p, base, spot):
    """The lines of the zone that move the challenge to a range we built. base and spot are points of the world: where the shooter of
    the first lane stands, and where the player walks to start. The range points towards -y of the world."""
    numbers = lambda *q: ', '.join('%.3f,%.3f,%.3f' % tuple(v) for v in q)
    return '\n'.join(('Sub1Box' + '=297.0,-70.0, 326.0,-55.0', 'Sub1Rotation=-90', 'Sub1Anchor=' + numbers(RANGE_BASE, base),
                      'Sub2Box=299.5,-79.5, 304.5,-75.0', 'Sub2Rotation=-90', 'Sub2Anchor=' + numbers(RANGE_SPOT, spot)))


def stair(m, x0, x1, y0, y1, top, floor, tread=0.28):
    """A straight open stair from (x0, top) down towards +x to (x1, floor), between y0 and y1, with a handrail at y0. People walk on a
    smooth slope through the middle of the steps."""
    steps = int(round((x1 - x0) / tread))
    rise = (top - floor) / steps
    for k in range(steps - 1):
        a, z = x0 + k * tread, top - (k + 1) * rise
        m.box((a, y0, z - 0.04), (a + tread + 0.02, y1, z), 'ammu_grating', (118, 120, 126), 0.45)
        # The edge of the step: a steel angle that catches the light.
        e = a + tread + 0.022
        m.face([(e, y0, z - 0.05), (e, y1, z - 0.05), (e, y1, z + 0.004), (e, y0, z + 0.004)], (1, 0, 0), 'metalic_64', (168, 162, 140), 0.5)
        m.face([(e - 0.045, y0, z + 0.004), (e, y0, z + 0.004), (e, y1, z + 0.004), (e - 0.045, y1, z + 0.004)], (0, 0, 1),
               'metalic_64', (168, 162, 140), 0.5)
    for y in (y0, y1 - 0.05):
        for side, normal in ((y, -1), (y + 0.05, 1)):
            m.face([(x0, side, top), (x1, side, floor), (x1, side, floor - 0.24), (x0, side, top - 0.24)], (0, normal, 0),
                   'metalic_64', (60, 62, 66), 1.0)
    slope = np.array([(x0, y0, top), (x0, y1, top), (x1, y1, floor), (x1, y0, floor)])
    m.collision.add_faces(slope, np.array([(0, 2, 1), (0, 3, 2)]), 0)
    m.collision.add_faces(slope, np.array([(0, 1, 2), (0, 2, 3)]), 0)
    height = lambda x: top - (top - floor) * (x - x0) / (x1 - x0)
    for x in np.linspace(x0, x1, 7):
        m.rod((x, y0 - 0.02, height(x) - 0.1), (x, y0 - 0.02, height(x) + 0.95), 0.022, 'metalic_64', (70, 72, 76), sides=5)
    m.rod((x0, y0 - 0.02, top + 0.95), (x1, y0 - 0.02, floor + 0.95), 0.03, 'metalic_64', (170, 40, 34), sides=6)
    m.collision.add_faces(np.array([(x0, y0 - 0.02, top), (x1, y0 - 0.02, floor), (x1, y0 - 0.02, floor + 1.0), (x0, y0 - 0.02, top + 1.0)]),
                          np.array([(0, 1, 2), (0, 2, 3)]), 0)


def _game_picture(archive, name, size=(256, 256)):
    return txd.decode(txd.find(archive, name)).convert('RGB').resize(size)


def _patch(random_, spots, radius, blur):
    """A mask of soft irregular blobs that fades out before the edges, so that a panel joins the plain panels beside it."""
    mask = Image.new('L', (256, 256), 0)
    d = ImageDraw.Draw(mask)
    for cx, cy, strength in spots:
        for _ in range(60):
            x, y = cx + random_.gauss(0, radius * 0.7), cy + random_.gauss(0, radius * 0.7)
            r = random_.uniform(0.05, 0.4) * radius
            d.ellipse((x - r, y - r, x + r, y + r), fill=int(strength * random_.uniform(0.35, 1.0)))
    mask = np.asarray(mask.filter(ImageFilter.GaussianBlur(blur)), float)
    ramp = np.clip(np.minimum(np.arange(256), 255 - np.arange(256)) / 22.0, 0, 1)
    return Image.fromarray((mask * ramp[None, :] * ramp[:, None]).astype(np.uint8))


def _words(size, lines, fill=(238, 232, 214), ink=(28, 26, 24)):
    """A printed sign: lines of (text, height of the letters)."""
    sign = Image.new('RGB', size, fill)
    d = ImageDraw.Draw(sign)
    d.rectangle((6, 6, size[0] - 7, size[1] - 7), outline=ink, width=5)
    step = size[1] / (len(lines) + 0.4)
    for k, (words, high) in enumerate(lines):
        font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', high)
        assert d.textlength(words, font=font) < size[0] - 24, words
        d.text((size[0] / 2, step * (k + 0.7)), words, font=font, fill=ink, anchor='mm')
    return sign


def cellar_textures(p, seed=3):
    """The surfaces of the range: concrete of the game, with stains, cracks, damp and bullet holes mixed in."""
    random_ = random.Random(seed)
    floor = _game_picture('weemap', 'concretenewb256')
    wall = _game_picture('a51', 'concretewall22_256')
    cracked = _game_picture('genintintcarint3', 'concretebigc256')
    drip = _game_picture('sw_block01', 'bow_concrete_drip')
    dark = Image.eval(floor, lambda v: v * 11 // 20)
    p.texture('ammu_floor', floor)
    p.texture('ammu_floor_spot', Image.composite(dark, floor, _patch(random_, [(96, 112, 215), (170, 168, 150), (150, 70, 110)], 30, 4)))
    p.texture('ammu_floor_oil', Image.composite(dark, floor, _patch(random_, [(150, 140, 190), (120, 190, 130), (84, 84, 90)], 44, 8)))
    p.texture('ammu_floor_crack', Image.composite(cracked, floor, _patch(random_, [(128, 128, 255)], 90, 9)))
    p.texture('ammu_wall', wall)
    # Damp that rises from the floor, and water that has run down from the ceiling.
    for name, spots, down in (('ammu_wall_damp', [(60, 236, 215), (128, 246, 230), (196, 230, 200)], False),
                              ('ammu_wall_run', [(100, 20, 210), (176, 14, 180)], True)):
        mask = _patch(random_, spots, 40, 7)
        if down:
            drips = ImageDraw.Draw(mask)
            for x in (86, 101, 109, 170, 184):
                for y in range(20, random_.randint(90, 180)):
                    drips.line((x + random_.randint(-1, 1), y, x + 2, y), fill=max(30, 150 - y // 2))
            mask = mask.filter(ImageFilter.GaussianBlur(1.5))
        p.texture(name, Image.composite(drip, wall, mask))
    for name in ('ammu_wall_holes', 'ammu_wall_holes2'):
        holes = wall.copy()
        d = ImageDraw.Draw(holes)
        for _ in range(34):
            x = random_.gauss(random_.choice((70, 128, 190)), 24)
            y = random_.gauss(86, 36)
            r = random_.uniform(1.0, 2.6)
            d.ellipse((x - r - 1.5, y - r - 1.5, x + r + 1.5, y + r + 1.5), fill=(150, 146, 136))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(38, 34, 32))
        p.texture(name, holes)
    p.texture('ammu_canvas', _game_picture('cj_noodle_1', 'cj_canvas2'))
    p.texture('ammu_grating', _game_picture('cj_ff_acc2', 'grate'))
    p.texture('ammu_drain', _game_picture('zombtest1', 'grate_zedcit1'))
    p.texture('ammu_man', _game_picture('posters', 'mp_gun_man', (256, 512)))
    for k in (1, 2, 3):
        p.texture('ammu_lane%d' % k, _words((128, 128), [(str(k), 100)]))
    p.texture('ammu_rules', _words((512, 512), [('RANGE RULES', 60), ('Muzzle down range', 40), ('Ears on before you load', 38),
                                                ('Finger off the trigger', 40), ('Red light: stop firing', 40),
                                                ('Brass goes in the bin', 40)]))


def cellar(p, m, low, high, hole, firing_y, seed=7):
    """A shooting range under the floor of a shop, in the mesh m (frame of the building). low and high: the corners of the room.
    hole: (x0, y0, x1, y1), the opening in its ceiling for the stair. firing_y: where the shooters stand; they face -y.
    Returns shade(first), which gives the vertices of m from `first` on the light of the lamps."""
    cellar_textures(p)
    random_ = random.Random(seed)
    (x0, y0, floor), (x1, y1, top) = low, high
    lamps = [(x, y) for x in LANES for y in (firing_y - 0.1, y0 + 2.2)] + [(3.4, firing_y + 0.6)]

    def shade(first):
        """Bright under the lamps, dim in the middle of the lanes, and the walls darker towards the far end."""
        for i in range(first, len(m.v)):
            x, y, z = m.v[i]
            if z > top + 0.01:
                continue
            value = 0.42 + 0.95 * sum(math.exp(-((x - a) ** 2 + (y - b) ** 2) / 3.2) for a, b in lamps)
            if x < x0 + 0.1 or x > x1 - 0.1 or y < y0 + 0.1:
                value *= 1.0 - 0.3 * min(1.0, max(0.0, (firing_y - y) / (firing_y - y0)))
            m.light[i] = m.light[i] * min(1.3, value)

    def quad(points, normal, texture, colour=(255, 255, 255), light=1.0):
        m.face(points, normal, texture, colour, fit=True, light=light)

    def cells(a0, a1, count):
        step = (a1 - a0) / count
        return [(a0 + k * step, a0 + (k + 1) * step) for k in range(count)]

    start = len(m.v)
    # Floor and ceiling in squares of about 2 m, so that the light can change across the room.
    for i, (a, b) in enumerate(cells(x0, x1, 6)):
        for j, (c, d) in enumerate(cells(y0, y1, 12)):
            roll = random_.random()
            near = firing_y - 7 < (c + d) / 2 < firing_y + 2
            texture = ('ammu_floor_spot' if roll < (0.2 if near else 0.08) else 'ammu_floor_oil' if roll < (0.34 if near else 0.14)
                       else 'ammu_floor_crack' if roll > 0.84 else 'ammu_floor')
            quad([(a, c, floor), (b, c, floor), (b, d, floor), (a, d, floor)], (0, 0, 1), texture, (196, 190, 178), 1.0)
    hx0, hy0, hx1, hy1 = hole
    for e, f, g, h in ((x0, hx0, y0, y1), (hx1, x1, y0, y1), (hx0, hx1, y0, hy0), (hx0, hx1, hy1, y1)):
        if f - e > 0.01 and h - g > 0.01:
            for a, b in cells(e, f, max(1, round((f - e) / 2.1))):
                for c, d in cells(g, h, max(1, round((h - g) / 2.1))):
                    quad([(a, c, top), (b, c, top), (b, d, top), (a, d, top)], (0, 0, -1), 'ammu_floor', (132, 128, 120), 1.0)
    # Painted block and raw concrete, with damp here and there, and the holes of the bullets in the far wall.
    half = (floor + top) / 2
    for axis, at, a0, a1, side in ((0, x0, y0, y1, 1), (0, x1, y0, y1, -1), (1, y0, x0, x1, 1), (1, y1, x0, x1, -1)):
        normal = (side, 0, 0) if axis == 0 else (0, side, 0)
        point = lambda a, z: (at, a, z) if axis == 0 else (a, at, z)
        for a, b in cells(a0, a1, max(1, round((a1 - a0) / 2.4))):
            for c, d in ((floor, half), (half, top)):
                texture = 'ammu_wall'
                if random_.random() < 0.28:
                    texture = 'ammu_wall_damp' if c == floor else 'ammu_wall_run'
                if axis == 1 and at == y0 and c == floor:
                    texture = random_.choice(('ammu_wall_holes', 'ammu_wall_holes2'))
                quad([point(a, c), point(b, c), point(b, d), point(a, d)], normal, texture, (178, 174, 162), 1.0)
    for low_, high_ in (((x0 - 0.2, y0 - 0.2, floor - 0.3), (x1 + 0.2, y1 + 0.2, floor)), ((x0 - 0.2, y0, floor), (x0, y1, top)),
                        ((x1, y0, floor), (x1 + 0.2, y1, top)), ((x0, y0 - 0.2, floor), (x1, y0, top)), ((x0, y1, floor), (x1, y1 + 0.2, top))):
        m.solid(low_, high_)
    # Thick beams across the lanes. The targets of the challenge hang 4 m above the floor, below the beams.
    for y in np.arange(y0 + 3.0, firing_y - 1, 4.0):
        m.box((x0, y - 0.16, top - 0.24), (x1, y + 0.16, top), sets.WOOD, (96, 76, 56), 1.0, skip='xXZ')
    # Sound panels on the side walls.
    for x, side in ((x0, 1), (x1, -1)):
        for y in np.arange(y0 + 1.2, firing_y - 1.6, 2.0):
            m.box((min(x, x + side * 0.06), y, floor + 0.7), (max(x, x + side * 0.06), y + 1.5, floor + 2.6), 'ammu_canvas',
                  (66, 62, 66), 0.6, skip='x' if side > 0 else 'X')
    # The bank of sandbags: three rows of round bags, each row half a bag to the side of the one below.
    angles = np.radians((-90, -35, 30, 90))
    for row in range(3):
        for left in np.arange(x0 + 0.02 + 0.33 * (row % 2), x1 - 0.55, 0.66):
            tone = random_.uniform(0.82, 1.06)
            colour = tuple(int(min(255, c * tone)) for c in (176, 146, 98))
            y, z = y0 + 0.2 + random_.uniform(-0.03, 0.03) - 0.02 * row, floor + 0.13 + row * 0.235
            rings = ((left, 0.45), (left + 0.1, 1.0), (left + 0.55, 1.0), (left + 0.65, 0.45))
            for (a, r), (b, s) in zip(rings, rings[1:]):
                for u, v in zip(angles, angles[1:]):
                    corner = lambda x, k, q: (x, y + 0.19 * k * math.cos(q), z + 0.135 * k * math.sin(q))
                    m.face([corner(a, r, u), corner(b, s, u), corner(b, s, v), corner(a, r, v)],
                           (0, math.cos((u + v) / 2), math.sin((u + v) / 2)), 'ammu_canvas', colour, 0.45)
    m.solid((x0, y0, floor), (x1, y0 + 0.4, floor + 0.72))
    # The booths: a counter in front of each shooter and walls between the lanes.
    edges = (1.53, -1.53, -4.6)
    for x in edges:
        m.box((x - 0.04, firing_y - 0.75, floor), (x + 0.04, firing_y + 0.55, floor + 2.0), sets.WOOD, (124, 98, 72), 1.0, solid=True)
        m.box((x - 0.012, y0 + 0.45, floor), (x + 0.012, firing_y - 0.75, floor + 0.012), 'cj_white_wall2', (182, 148, 38), 1.0, skip='z')
    for a, b in zip((x0,) + edges[::-1], edges[::-1] + (edges[0],)):
        if b - a > 0.5:
            m.box((a + 0.05, firing_y - 0.72, floor + 0.98), (b - 0.05, firing_y - 0.42, floor + 1.06), sets.WOOD, (146, 114, 82), 1.0,
                  solid=True)
            m.box((a + 0.05, firing_y - 0.66, floor), (b - 0.05, firing_y - 0.62, floor + 0.98), sets.WOOD, (88, 70, 56), 1.0)
    # A bin for the spent shells, by the booth of the first lane.
    bx, by = 2.15, firing_y - 0.1
    for a, b, n in (((0, 0), (0.42, 0), (0, -1, 0)), ((0.42, 0), (0.42, 0.42), (1, 0, 0)), ((0.42, 0.42), (0, 0.42), (0, 1, 0)),
                    ((0, 0.42), (0, 0), (-1, 0, 0))):
        for normal, tone in ((n, (92, 96, 88)), (tuple(-v for v in n), (48, 50, 46))):
            m.face([(bx + a[0], by + a[1], floor), (bx + b[0], by + b[1], floor), (bx + b[0], by + b[1], floor + 0.6),
                    (bx + a[0], by + a[1], floor + 0.6)], normal, 'metalic_64', tone, 0.5)
    m.face([(bx, by, floor + 0.4), (bx + 0.42, by, floor + 0.4), (bx + 0.42, by + 0.42, floor + 0.4), (bx, by + 0.42, floor + 0.4)],
           (0, 0, 1), 'metalic_64', (206, 162, 70), 0.06)
    m.solid((bx, by, floor), (bx + 0.42, by + 0.42, floor + 0.6))
    # Ear protection on a hook in each booth.
    for x in edges:
        hx, y, z = x - 0.085, firing_y - 0.15, floor + 1.5
        m.box((x - 0.07, y - 0.012, z + 0.14), (x - 0.04, y + 0.012, z + 0.165), 'metalic_64', (60, 60, 60), 0.3)
        arc = [(hx, y + 0.105 * math.sin(t), z + 0.02 + 0.135 * math.cos(t)) for t in np.linspace(-1.45, 1.45, 7)]
        for a, b in zip(arc, arc[1:]):
            m.rod(a, b, 0.017, 'cj_white_wall2', (30, 30, 32), sides=4, caps=False)
        for side in (-1, 1):
            at = y + side * 0.105
            m.rod((hx - 0.04, at, z - 0.04), (hx + 0.022, at, z - 0.04), 0.062, 'cj_white_wall2', (92, 8, 6), sides=8, end_radius=0.072)
            m.rod((hx + 0.022, at, z - 0.04), (hx + 0.04, at, z - 0.04), 0.074, 'cj_white_wall2', (34, 32, 34), sides=8)
    # Two drains in the floor.
    for x, y in ((0.0, firing_y + 1.3), (-3.06, firing_y - 4.6)):
        quad([(x - 0.22, y - 0.22, floor + 0.008), (x + 0.22, y - 0.22, floor + 0.008), (x + 0.22, y + 0.22, floor + 0.008),
              (x - 0.22, y + 0.22, floor + 0.008)], (0, 0, 1), 'ammu_drain', (190, 186, 178))
    # Spent shells on the floor around the shooters.
    for x in LANES:
        for i in range(14):
            cx, cy = x + random_.uniform(-0.9, 1.3), firing_y + random_.uniform(-0.3, 1.5)
            angle = random_.uniform(0, math.pi)
            dx, dy, wx, wy = math.cos(angle) * 0.028, math.sin(angle) * 0.028, -math.sin(angle) * 0.008, math.cos(angle) * 0.008
            z = floor + 0.012 + 0.0002 * (i % 7)
            m.face([(cx - dx - wx, cy - dy - wy, z), (cx + dx - wx, cy + dy - wy, z), (cx + dx + wx, cy + dy + wy, z),
                    (cx - dx + wx, cy - dy + wy, z)], (0, 0, 1), 'metalic_64', (232, 184, 84), 0.1, light=1.2)
    shade(start)
    # What shines or must be read keeps its own light: lamps, the red lamps, the signs and the paper targets.
    for x, y in lamps:
        m.box((x - 0.55, y - 0.11, top - 0.34), (x + 0.55, y + 0.11, top - 0.27), 'metalic_64', (60, 66, 62), 0.5, skip='z')
        m.face([(x - 0.55, y - 0.11, top - 0.34), (x + 0.55, y - 0.11, top - 0.34), (x + 0.55, y + 0.11, top - 0.34),
                (x - 0.55, y + 0.11, top - 0.34)], (0, 0, -1), 'cj_white_wall2', (255, 246, 214), light=1.35)
        m.box((x - 0.45, y - 0.03, top - 0.27), (x + 0.45, y + 0.03, top), 'metalic_64', (50, 50, 50), 0.5, skip='zZ')
    for x in edges:
        m.box((x - 0.05, firing_y - 0.72, floor + 2.0), (x + 0.05, firing_y - 0.62, floor + 2.11), 'cj_white_wall2', (160, 0, 0), 0.3,
              skip='z', light=1.1)
    # The number of each lane, hung above its counter.
    for k, x in enumerate(LANES, 1):
        y, z = firing_y - 0.55, top - 0.75
        quad([(x - 0.2, y, z), (x + 0.2, y, z), (x + 0.2, y, z + 0.4), (x - 0.2, y, z + 0.4)], (0, 1, 0), 'ammu_lane%d' % k)
        m.face([(x - 0.2, y - 0.01, z), (x + 0.2, y - 0.01, z), (x + 0.2, y - 0.01, z + 0.4), (x - 0.2, y - 0.01, z + 0.4)],
               (0, -1, 0), 'metalic_64', (70, 70, 70), 0.5)
        for side in (-0.16, 0.16):
            m.rod((x + side, y - 0.005, z + 0.4), (x + side, y - 0.005, top), 0.006, 'metalic_64', (50, 50, 50), sides=3, caps=False)
    y, z = firing_y - 0.25, floor + 1.15
    quad([(x1 - 0.02, y, z), (x1 - 0.02, y + 1.0, z), (x1 - 0.02, y + 1.0, z + 1.0), (x1 - 0.02, y, z + 1.0)], (-1, 0, 0),
         'ammu_rules', light=0.95)
    # Paper targets on hangers at the far end, behind the furthest target of the challenge.
    for x in LANES:
        y, z = y0 + 1.0, floor + 1.15
        quad([(x - 0.33, y, z), (x + 0.33, y, z), (x + 0.33, y, z + 1.32), (x - 0.33, y, z + 1.32)], (0, 1, 0), 'ammu_man', light=0.95)
        m.face([(x - 0.33, y - 0.008, z), (x + 0.33, y - 0.008, z), (x + 0.33, y - 0.008, z + 1.32), (x - 0.33, y - 0.008, z + 1.32)],
               (0, -1, 0), 'cj_white_wall2', (170, 160, 130), 1.0)
        m.box((x - 0.36, y - 0.02, z + 1.32), (x + 0.36, y + 0.012, z + 1.37), 'metalic_64', (60, 60, 60), 0.5)
        m.solid((x - 0.36, y - 0.02, z), (x + 0.36, y + 0.012, z + 1.37))
        m.rod((x, y - 0.004, z + 1.37), (x, y - 0.004, top), 0.008, 'metalic_64', (60, 60, 60), sides=4, caps=False)
    return shade
