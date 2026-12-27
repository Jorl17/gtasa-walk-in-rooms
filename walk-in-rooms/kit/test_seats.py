"""Tests of seats.py with furniture of the game in the test room of test_sets.py.   python kit/test_seats.py"""
import sys
import time

import numpy as np

import dff
import seats
import sets
from test_sets import Room

CHAIRS = {2636: '-x', 2124: '-x', 1811: '-x', 2120: '-x', 2079: '-x', 2788: '-x', 1720: '-y', 1810: '-y', 2121: '-y', 1711: '-y',
          1757: '-y', 2096: '-y', 1806: '+y', 2356: '+y', 1721: '+y'}
TILLS = {2369: '+y', 1514: '+y', 2422: '+y', 1984: '-y'}
TABLE, CHAIR, STOOL, TILL = 1433, 2636, 1805, 2369
AHEAD = {'-x': 180, '-y': 270, '+x': 0, '+y': 90}  # the direction of each side, in degrees

failed = []


def check(ok, what):
    print('ok    ' if ok else 'FAILED', what)
    failed.extend([] if ok else [what])


def room():
    p = Room('SeatRoom', 6.0, 5.0)
    p.goals = {'middle': p.world((0, -2.5, 0))[0]}
    return p


def put(p, number, x, y, looks=None, z=0.0):
    """A model of the game with the middle of its outline at (x, y) and its underside at z. looks: the direction of its front in degrees."""
    front = seats.model_fronts(number)
    degrees = 0 if looks is None else looks - AHEAD[front.get('seat') or front.get('till')]
    t = p.add(number, (0, 0, 0))
    v = np.vstack([q.v for q in t.parts]) @ sets.turn(degrees)
    low, high = v.min(0), v.max(0)
    t.rows = sets.turn(degrees) @ p.building.rows
    t.position = p.world((x - (low[0] + high[0]) / 2, y - (low[1] + high[1]) / 2, z - low[2]))[0]
    return t


def merged(p, things):
    """The same furniture as one model of the place."""
    parts = []
    for t in things:
        p.room.remove(t)
        for q in t.parts:
            new = q.keep(np.arange(len(q.t)))
            new.v = p.building.local(t.world(q.v))
            parts.append(dff.Part(new.v, new.t, new.mat, new.materials, new.uv))
    p.make(parts, (0, 0, 0))


def test_fronts():
    for number, side in CHAIRS.items():
        check(seats.model_fronts(number).get('seat') == side, 'the front of chair %d is at %s' % (number, side))
    for number, side in TILLS.items():
        check(seats.model_fronts(number).get('till') == side, 'the keys of till %d are at %s' % (number, side))
    check(not seats.model_seats(STOOL), 'a stool has no front')
    check(len(seats.model_seats(2027)) == 2, 'a diner booth has two seats')


def test_table():
    for join in (False, True):
        kind = 'in one model' if join else 'as separate models'
        for turned, right in ((0, True), (20, True), (90, False), (-90, False), (180, False)):
            p = room()
            things = [put(p, TABLE, 0, -2.5), put(p, CHAIR, -1.0 if turned == 180 else -0.75, -2.5, looks=turned), put(p, CHAIR, 0.75, -2.5, looks=180)]
            if join:
                merged(p, things)
            found = seats.check(p)
            check(not found if right else len(found) == 1 and 'away from its table' in found[0], 'a chair turned by %d degrees at a table, %s' % (turned, kind))


def test_wall():
    p = room()
    put(p, CHAIR, 0, -0.75, looks=90)
    check(any('looks at a wall' in f for f in seats.check(p)), 'a chair before a wall')
    p = room()
    put(p, CHAIR, 0, -0.75, looks=270)
    check(not seats.check(p), 'a chair with its back to the wall')
    for y, right in ((-1.45, False), (-2.6, True)):
        p = room()
        put(p, CHAIR, 0, y, looks=90)
        check(bool(seats.check(p)) != right, 'a chair %.1f m before a bare wall' % -y)
    for sill, right in ((0.9, True), (1.6, False)):
        p = Room('WindowRoom', 6.0, 5.0, hole=(1.6, sill, 0.7))
        p.goals = {'middle': p.world((0, -2.5, 0))[0]}
        put(p, CHAIR, 0, -1.3, looks=90)
        check(bool(seats.check(p)) != right, 'a chair before a window with its sill at %.1f m' % sill)


def test_boxes():
    p = room()
    s = sets.Set(p, 'boxes', (0, -0.1, 0), 270, 1)
    s.mesh.box((-0.25, -0.65, 0), (0.25, -0.20, 0.42))
    s.mesh.box((-0.40, -0.07, 0), (0.40, 0.0, 1.0))
    s.mesh.make()
    check(not seats.Room(p).seats, 'a box on the floor before a low cupboard is not a seat')


def test_long_bench():
    p = room()
    s = sets.Set(p, 'bench', (0, -2.5, 0), 270, 1)
    for side in (-1, 1):
        s.mesh.box((-2.5, min(side * 0.08, side * 0.55), 0.40), (2.5, max(side * 0.08, side * 0.55), 0.45))
    s.mesh.box((-2.5, -0.08, 0.40), (2.5, 0.08, 0.95))
    s.mesh.make()
    start = time.time()
    found = seats.check(p)
    looks = sorted(seats.side_name(p.building.rows[:2, :2] @ seat.front) for _, seat in seats.Room(p).seats)
    check(not found and looks == ['+y', '-y'], 'a bench of 5 m with a seat on both sides of its back')
    check(time.time() - start < 10, 'the check of a long bench is fast')


def test_row():
    p = room()
    for x, looks in ((-1.2, 270), (-0.6, 270), (0.0, 0), (0.6, 270), (1.2, 270)):
        put(p, CHAIR, x, -1.0, looks=looks)
    found = seats.check(p)
    check(len(found) == 1 and 'against its row' in found[0], 'one chair of a row looks another way')


def test_person():
    for heading, right in ((180, True), (90, False)):
        p = room()
        put(p, CHAIR, 0, -1.0, looks=270)
        p.ini = '[Crowd.SeatRoom]\nPed1=1, %.2f,%.2f,%.2f, %d\nPed1Anim=PED, SEAT_idle\n' % (*p.world((0, -1.2, 1.0))[0], heading)
        check(bool(seats.check(p)) != right, 'a person with the heading %d on a chair that looks to -y' % heading)


def test_till():
    for looks, right in ((90, True), (270, False)):
        p = room()
        put(p, TILL, 0, -2.5, looks=looks, z=1.0)
        p.goals['behind the counter'] = p.world((0.3, -1.5, 0))[0]
        check(bool(seats.check(p)) != right, 'a till with its keys %s' % ('to the seller' if right else 'to the customers'))


if __name__ == '__main__':
    for test in (test_fronts, test_table, test_wall, test_boxes, test_long_bench, test_row, test_person, test_till):
        test()
    sys.exit('%d failed' % len(failed) if failed else 0)
