"""Tests of functions of Place, in the test room of test_sets.py and on the real map.   python kit/test_place.py"""
import json
import math
import os
import shutil
import sys
import tempfile
import types

import numpy as np

import assets
import checks
import col
import cut
import dff
import looks
import place as places
import roadside
import scene
import sets
import visible
from test_sets import BACK, Room, THICK

failed = []


def check(ok, what):
    print('ok    ' if ok else 'FAILED', what)
    failed.extend([] if ok else [what])


def quad(width, height, colour=(200, 180, 60, 255)):
    """An upright plate that looks towards +y."""
    v = [(-width / 2, 0, 0), (width / 2, 0, 0), (width / 2, 0, height), (-width / 2, 0, height)]
    return dff.Part(np.array(v), [(0, 2, 1), (0, 3, 2)], [0, 0], [dff.material('', colour)], normal=np.tile([0.0, 1, 0], (4, 1)))


def test_wall_sign():
    p = Room('SignRoom', 4.0, 3.0)
    before = p.space()
    sign = p.wall_sign([quad(0.4, 0.3)], (1.0, THICK + 0.3, 1.6), name='ar_testsign')
    room = [t for t in p.new if t is not sign]
    check(bool(checks.inside([sign], [p.building])) and not checks.inside(room, [p.building]), 'the check `inside` would reject the sign, and the room is fine')
    check(p.space() == before, 'a sign does not make the room larger for the add-on')
    kind = visible.groups(p)[p.room.index(sign)]
    check(kind == visible.Group.ALWAYS, 'the add-on never hides a sign on an outer wall')
    check(visible.ide_distance(sign, kind) < 10, 'a small sign has a short draw distance')


def test_opening_at_an_angle():
    p = Room('TurnedRoom', 4.0, 3.0, spin=25)
    p.opening((-0.5, 0.0, 0.0), (0.5, 0.2, 2.0), 1, degrees=45, around=(2.0, 0.0, 0.0))
    o = p.openings[-1]
    points = p.world([(2.0, 0.0, 1.0), (2.0 + 0.4 * math.cos(math.radians(45)), 0.4 * math.sin(math.radians(45)), 1.0), (2.7, 0.0, 1.0)])
    local = visible.in_frame(o, points)
    check(np.allclose(local, [(0, 0, 1), (0.4, 0, 1), (0.7 * math.cos(math.radians(45)), -0.7 * math.sin(math.radians(45)), 1)], atol=1e-6),
          'the axes of an opening at an angle are turned counter-clockwise around its point')
    q = Room('StraightRoom', 4.0, 3.0, spin=25)
    q.opening((-0.5, 0.0, 0.0), (0.5, 0.2, 2.0))
    check(np.allclose(q.openings[-1]['rows'], q.building.rows) and np.allclose(q.openings[-1]['origin'], q.building.position), 'without an angle nothing changes')


def test_cut_window():
    for spin in (0, 25):
        p = Room('WindowRoom', 4.0, 3.0, spin=spin)
        wall, eye = p.new[0], p.world((0.3, -2.0, 1.5))[0]
        ahead = p.world((0.3, 1.0, 1.5))[0] - eye
        blocked = lambda: [checks._hits(t.solid(), eye, ahead, 1.0) for t in (wall, p.building)]
        closed = blocked()
        sets.window(p, (0, 0, 0), BACK, width=1.4, sill=0.95, height=1.25, wall=THICK)
        cut.window(p, wall)
        check(closed == [True, True] and blocked() == [False, False], 'cut.window opens the wall of the room and the building, turned by %d degrees' % spin)
        below = p.world((0.3, -2.0, 0.5))[0]
        check(checks._hits(wall.solid(), below, ahead, 1.0) and checks._hits(p.building.solid(), below, ahead, 1.0), 'and the wall below the window stays')


def test_backs_from_outside():
    """A partition of ours that is drawn only towards the back room. From the street, people look through it."""
    for both_sides in (True, False):
        p = Room('PartitionRoom', 4.0, 5.0, hole=(1.6, 0.6, 1.6))
        p.opening((-0.8, 0.0, 0.6), (0.8, THICK, 2.2))
        v = np.array([(-2, 0, 0), (2, 0, 0), (2, 0, 2.8), (-2, 0, 2.8)], float)
        faces = [(0, 1, 2), (0, 2, 3)]  # towards -y, away from the street
        faces += [f[::-1] for f in faces] if both_sides else []
        p.make([dff.Part(v, faces, [0] * len(faces), [dff.material('')])], (0, -2.0, 0))
        found = looks.backs_from_outside(p)
        check(bool(found) != both_sides, 'a partition %s' % ('with two sides is fine' if both_sides else 'without a side to the street is found'))


def test_mine():
    """Two tunnels that meet in a corner. Each is a cellar, and the open side of one leads into the other."""
    plan = [(0, 0), (8, 0), (8, 8), (6, 8), (6, 2), (0, 2)]  # counter-clockwise, seen from above

    def tunnels(missing=()):
        tri = []
        for i, (a, b) in enumerate(zip(plan, plan[1:] + plan[:1])):
            if i not in missing:
                q = [(*a, 0), (*a, 2.5), (*b, 2.5), (*b, 0)]  # the front looks into the tunnel
                tri += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        for x0, y0, x1, y1 in ((0, 0, 8, 2), (6, 2, 8, 8)):
            for z, order in ((0, (0, 1, 2, 3)), (2.5, (3, 2, 1, 0))):
                q = [((x0, y0), (x1, y0), (x1, y1), (x0, y1))[k] + (z,) for k in order]
                tri += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        v, shape = np.array(tri, float).reshape(-1, 3), col.Collision('mine', 0)
        faces = np.arange(len(v)).reshape(-1, 3)
        shape.add_faces(v, faces, 0)
        thing = scene.Thing('mine', '', (0, 0, 0), None, [dff.Part(v, faces, [0] * len(faces), [dff.material('')])], shape)
        box = lambda low, high: {'low': low, 'high': high, 'stair': None, 'rows': np.eye(3), 'origin': np.zeros(3)}
        return types.SimpleNamespace(room=[thing], doors=[], cellars=[box((0, 0, 0), (8, 2, 2.5)), box((6, 2, 0), (8, 8, 2.5))])

    def problems(p):
        same = lambda q: np.asarray(q, float)
        return [x for c in p.cellars for x in checks._open_sides(p, c, np.array(c['low'], float), np.array(c['high'], float), same, same)]
    check(not problems(tunnels()), 'tunnels that open into each other are closed: %s' % problems(tunnels())[:1])
    check(bool(problems(tunnels(missing=(2,)))) and bool(problems(tunnels(missing=(4,)))), 'a missing end or side of a tunnel is found')


def test_clusters():
    """Small pieces of one model in two corners of a room are two things to walk through, and not one large one."""
    cells = np.zeros((40, 40), bool)
    cells[2:5, 2:4], cells[30:36, 33], cells[30:36, 36] = True, True, True
    found = sorted((len(a), int(a.min()), int(np.ptp(b))) for a, b in looks._clusters(cells))
    check(found == [(6, 2, 1), (12, 30, 3)], 'pieces that are close together are one group, and far ones are another')


def test_flicker():
    """A floor over one large triangle of land that is not quite level. They meet only far from the corners of the triangle."""
    land = dff.Part(np.array([(-80, -80, -1.6), (80, -80, 1.6), (0, 90, 0)], float), [(0, 1, 2)], [0], [dff.material('')])
    v = np.array([(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)], float)
    level = lambda z: [scene.Thing('floor', '', (0, 0, z), None, [dff.Part(v, [(0, 1, 2), (0, 2, 3)], [0, 0], [dff.material('')])], col.Collision('floor'))]
    ground = [scene.Thing('land', '', (0, 0, 0), None, [land], col.Collision('land'))]
    check(len(checks.flicker(level(0.0), ground)) == 1, 'a floor that meets the land in its middle flickers')
    check(not checks.flicker(level(0.2), ground), 'and 20 cm higher it does not')


def test_cut_collision():
    """Two walls, one in the plane of a side of the cut box and one in the middle, and a floor in the plane of its bottom."""
    c = col.Collision('walls', 0)
    for y in (0.0, 2.0):
        c.add_faces(np.array([(-3, y, 0), (3, y, 0), (3, y, 3), (-3, y, 3)], float), np.array([(0, 1, 2), (0, 2, 3)]), 0)
    c.add_faces(np.array([(-3, 0, 0), (3, 0, 0), (3, 4, 0), (-3, 4, 0)], float), np.array([(0, 1, 2), (0, 2, 3)]), 0)
    hits = lambda shape, y: checks._hits(shape.v[shape.t], (0.2, y - 0.5, 1), (0, 1, 0), 1.0)
    floor = lambda shape: checks._hits(shape.v[shape.t], (0.2, 1, 0.5), (0, 0, -1), 1.0)
    plain, flush = cut.collision(c, (-1, -1, 0), (1, 2, 2.5)), cut.collision(c, (-1, -1, 0), (1, 2, 2.5), flush='Y')
    check(not hits(plain, 0) and hits(plain, 2) and floor(plain), 'a wall in the plane of the box stays, and so does a floor')
    check(not hits(flush, 0) and not hits(flush, 2) and floor(flush), 'with flush the wall goes, and the floor stays')
    beside = flush.v[flush.t]
    check(checks._hits(beside, (2, 1.5, 1), (0, 1, 0), 1.0) and checks._hits(beside, (0.2, 1.5, 2.8), (0, 1, 0), 1.0), 'beside the box and above it the wall stays')


def test_move():
    p = Room('MoveRoom', 4.0, 3.0)
    tree = (-436.711, 600.969)
    moved = p.move('sm_veg_tree6', tree, (3.0, -2.0, 0.5))
    names = sorted(assets.models()[t.number][0] for t in moved)
    check(names == ['lodsm_veg_tree6', 'sm_veg_tree6'], 'a tree and its simple copy move together: ' + ', '.join(names))
    lines = [line for line in p.map_lines if line.startswith('Move=')]
    numbers = [[float(v) for v in line[5:].split(',')] for line in lines]
    check(len(lines) == 2 and all(len(n) == 11 for n in numbers), 'each has a line with the 11 numbers of Open San Andreas')
    check(all(np.allclose(np.subtract(n[4:7], n[1:4]), (3, -2, 0.5), atol=1e-5) for n in numbers), 'they move by the same distance')
    try:
        p.move('sm_veg_tree6', (0, 0), (1, 0, 0))
        check(False, 'a wrong place is an error')
    except AssertionError:
        check(True, 'a wrong place is an error')


def plate(wide, high, solid=True):
    """An upright plate like quad(), with collision."""
    part, shape = quad(wide, high), col.Collision('plate', 0)
    if solid:
        shape.add_faces(part.v, part.t, 0)
    return part, shape


def test_outer_end():
    """A terrace of ours before the door moves the middle of the rooms outside. The outer end of the opening stays the same."""
    for spin in (0, 25):
        p = Room('TerraceRoom', 4.0, 3.0, hole=(1.0, 0.0, 2.1), spin=spin)
        p.opening((-0.5, 0.0, 0.0), (0.5, THICK, 2.1))
        first = checks.outer_end(p, p.openings[0])
        floor = col.Collision('terrace', 0)
        v = np.array([(-3, 3, 0), (3, 3, 0), (3, 12, 0), (-3, 12, 0)], float)
        floor.add_faces(v, np.array([(0, 1, 2), (0, 2, 3)]), 0)
        p.make([dff.Part(v, [(0, 1, 2), (0, 2, 3)], [0, 0], [dff.material('')], normal=np.tile([0.0, 0, 1], (4, 1)))], (0, 0, 0), floor)
        nearer = p.building.local(checks.middle(p))[1]
        check(first == THICK and nearer > THICK and checks.outer_end(p, p.openings[0]) == THICK, 'the outer end of an opening does not depend on the middle of the rooms')


def test_terrace():
    """A window over a terrace of ours is an opening to the outside, although we have a floor there. A door between two rooms is not."""
    p = Room('TerraceWindowRoom', 4.0, 3.0, hole=(1.0, 0.9, 1.1))
    p.opening((-0.5, 0.0, 0.9), (0.5, THICK, 2.0))
    p.opening((-0.5, -1.6, 0.0), (0.5, -1.5, 2.1))
    v = np.array([(-3, 0.3, 0), (3, 0.3, 0), (3, 4, 0), (-3, 4, 0)], float)
    p.make([dff.Part(v, [(0, 1, 2), (0, 2, 3)], [0, 0], [dff.material('')], normal=np.tile([0.0, 0, 1], (4, 1)))], (0, 0, 0))
    found = visible.outward(p)
    check(len(found) == 1 and abs(found[0][3] - 1) < 1e-6, 'a window over a terrace looks outside, and an inner door does not')


def test_far_origin():
    """The point of a place can be its door, also when the origin of the building is more than 60 m away."""
    near, far = (places.Place(name, 'airport02_lvs', at, 12560) for name, at in (('NearOrigin', (1622.9, 1448.6)), ('FarOrigin', (1716.0, 1500.0))))
    check(np.allclose(near.building.position, far.building.position) and far.building in far.context, 'a building is found from a door that is 106 m from its origin')
    try:
        places.Place('NoBuilding', 'no_such_model', (1716.0, 1500.0), 12560)
        check(False, 'a wrong name is an error')
    except AssertionError:
        check(True, 'a wrong name is an error')


def test_nobody_inside_a_building():
    v = np.array([(x, y, z) for x in (-5, 5) for y in (-5, 5) for z in (0, 8)], float)
    walls = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3)]
    faces = np.array([[v[q[0]], v[q[i]], v[q[i + 1]]] for q in walls for i in (1, 2)])
    n = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
    out = np.einsum('ij,ij->i', n, faces.mean(1) - (0, 0, 4)) > 0
    faces[~out] = faces[~out][:, ::-1]
    land = np.array([[(-50, -50, 0), (50, -50, 0), (50, 50, 0)], [(-50, -50, 0), (50, 50, 0), (-50, 50, 0)]], float)
    street = np.vstack([faces, land])
    canopy = np.vstack([land, land * 0.1 + (0, 0, 4), (land * 0.1 + (0, 0, 3.9))[:, ::-1]])
    inside, beside, below = (np.array(q, float) for q in ((1, 1, 2), (8, 1, 2), (8, 1, -3)))
    check(visible._within(street, inside) and visible._within(street, below), 'nobody looks from inside a building or from below the ground')
    check(np.allclose(visible._above_ground(street, np.array((8.0, 1, 0.05))), (8, 1, 0.5)) and np.allclose(visible._above_ground(street, beside), beside), 'the camera is not lower than half a metre')
    check(not visible._within(street, beside) and not visible._within(canopy, inside), 'beside a building and below a canopy somebody can stand')


def test_leaning_wall():
    o = {'low': (0, 5.2, 1.0), 'high': (1, 5.5, 2.0), 'axis': 1}
    wall = lambda lean: np.array([[(-2, 5.5, 0), (3, 5.5, 0), (3, 5.5 - lean, 3)]], float)
    check(checks._on_leaning(wall(0.6), o, 5.2, 0.05) and checks._on_leaning(wall(0.6), o, 5.3, 0.05), 'an opening can end on a leaning wall, between its depths at the opening')
    check(not checks._on_leaning(wall(0.6), o, 5.5, 0.05) and not checks._on_leaning(wall(0.6), o, 4.9, 0.05), 'and before or behind that wall it does not')
    check(not checks._on_leaning(wall(0.0), o, 5.3, 0.05), 'an upright wall is no leaning one')


def test_window_above_the_floor():
    for sill, glass, window in ((0.27, True, True), (0.27, False, False), (0.05, True, False)):
        p = Room('LoftRoom', 4.0, 3.0, hole=(1.4, sill, 1.2))
        p.opening((-0.7, 0.0, sill), (0.7, THICK, sill + 1.2))
        if glass:
            part, shape = plate(1.4, 1.2)
            p.make([part], (0, THICK / 2, sill), shape)
        ground = p.building.position[2]
        check(looks._is_window(p, p.openings[0], ground, ()) == window, 'a sill of %.2f m %s glass is %s' % (sill, 'with' if glass else 'without', 'a window' if window else 'a door'))


def test_roadside_sign():
    p = Room('SignpostRoom', 4.0, 3.0)
    post = quad(2.4, 2.4)
    post.v = post.v - (0, 0, 0.6)
    before = p.box(), p.space(), len(p.things())
    good = p.roadside_sign([post], -1491.0, 2062.0, 0, name='ar_testroad')
    check(np.allclose(before[0], p.box()) and before[1] == p.space() and before[2] == len(p.things()), 'a sign beside a road does not count as part of the room')
    check(not roadside.check(p), 'a sign on the verge is fine: %s' % roadside.check(p))
    front = np.array((0, -1, 0)) @ good.rows
    check(np.allclose(front, (0, -1, 0)) and np.allclose(np.array((0, -1, 0)) @ roadside.turned(90), (1, 0, 0)), 'the front looks south at 0 and east at 90')
    p.save()
    with open(os.path.join(places.OUT, p.name, 'place.json')) as f:
        line = next(q for q in json.load(f)['ide'] if 'ar_testroad' in q)
    check(float(line.split(',')[3]) * visible.IDE_FACTOR > 240, 'it is in the saved place, and people see it from far: ' + line)
    p.roadside.clear()
    x, y = next((x, y) for x in range(1300, 1360, 4) for y in range(-60, 60, 6) if (roadside.highest(x, y) or (0, 0))[1] in roadside.ROAD)
    p.roadside_sign([quad(2.4, 2.4)], x, y)
    found = ' '.join(roadside.check(p))
    check('stands on the road' in found and 'into the ground' in found, 'on a road, and with posts that end at the ground, it is a problem')


def test_textures():
    """The size of the textures changes the colours of a picture, and only of the ones that we name."""
    thing = max((t for t in scene.around(-2070, -2316, 30) if t.parts), key=lambda t: sum(len(q.t) for q in t.parts))
    v = np.vstack([thing.world(q.v) for q in thing.parts])
    middle, names = (v.min(0) + v.max(0)) / 2, {m['texture'] for q in thing.parts for m in q.materials}
    see = lambda **more: scene.view([thing], middle + (0.1, np.ptp(v, axis=0).max(), 2), middle, (240, 150), 60, **more)
    plain, same, large, named, other = see(), see(textures=128), see(textures=512), see(textures=dict.fromkeys(names, 512)), see(textures={'no_such_texture': 512})
    check(np.array_equal(plain[0], same[0]) and np.array_equal(plain[0], other[0]), 'with a size for another texture, a picture stays the same')
    check(not np.array_equal(plain[0], large[0]) and np.array_equal(named[0], large[0]) and np.array_equal(plain[1], large[1]),
          'larger textures change the colours and not the shape')


def test_inside_a_turned_tower():
    """A room of 4 m width in a tower of 18 x 18 m that is turned by 45 degrees and 90 m high."""
    m = col.Collision('tower', 0)
    for a, b in (((-9, -9), (9, -9)), ((9, -9), (9, 9)), ((9, 9), (-9, 9)), ((-9, 9), (-9, -9))):
        m.add_faces(np.array([(*a, 0), (*b, 0), (*b, 90), (*a, 90)], float), np.array([(0, 1, 2), (0, 2, 3)]), 0)
    m.add_faces(np.array([(-9, -9, 90), (9, -9, 90), (9, 9, 90), (-9, 9, 90)], float), np.array([(0, 1, 2), (0, 2, 3)]), 0)
    tower = scene.Thing('tower', '', (0, 0, 0), sets.turn(45), [], m)

    def problems(x):
        room = scene.Thing('room', '', tower.world([(x, 0, 1)])[0], tower.rows, [quad(4, 3)], col.Collision('room', 0))
        return checks.inside([room], [tower], axes=tower.rows)
    check(not problems(0) and not problems(6.9), 'a room in a high turned tower is inside, also close to its wall')
    check(bool(problems(7.3)) and bool(problems(20)), 'a room that sticks out of the tower by 0.3 m, or stands beside it, is found')


def test_numbers_after_save():
    p = Room('SaveRoom', 4.0, 3.0)
    for i in range(3):
        p.make([quad(0.4, 0.3 + i / 10)], (i / 2, -1.0, 0.2), name='ar_testbox%d' % i)
    before = p.used
    p.save()
    joined = {t.number for t in p._packed().new}
    first = p.used
    p.save()
    check(p.used == first, 'saving again uses no more numbers (%d, then %d)' % (before, first))
    later = p.make([quad(0.4, 0.3)], (0, -2.0, 0.2), name='ar_testlater')
    check(first > before and later.number == p.numbers + first and later.number not in joined - {later.number}, 'a model that comes after save() has a free number')


if __name__ == '__main__':
    places.OUT = tempfile.mkdtemp()  # the rooms that the tests save are not places for the package
    for test in (test_wall_sign, test_opening_at_an_angle, test_cut_window, test_backs_from_outside, test_mine, test_clusters, test_flicker, test_cut_collision, test_move, test_outer_end, test_terrace, test_far_origin, test_nobody_inside_a_building, test_leaning_wall, test_window_above_the_floor, test_roadside_sign, test_textures, test_inside_a_turned_tower, test_numbers_after_save):
        test()
    shutil.rmtree(places.OUT)
    print(len(failed), 'failed')
    sys.exit(bool(failed))
