"""Tests of the zones of mirrors in the test room of test_sets.py.   python kit/test_mirror.py"""
import sys

import numpy as np

import place as places
from test_sets import Room

failed = []


def check(ok, what):
    print('ok    ' if ok else 'FAILED', what)
    failed.extend([] if ok else [what])


def hang(p, name, x, y, faces):
    """A mirror at (x, y) in the frame of the room that looks towards the direction `faces`."""
    along = np.array([-faces[1], faces[0], 0])
    middle = np.array([x, y, 0])
    q = [p.world(middle + along * side + (0, 0, z))[0] for side, z in ((-0.6, 1.2), (0.6, 1.2), (0.6, 1.9), (-0.6, 1.9))]
    p.mirror(name, q, 1.0)


def lines(p):
    return [line for line, _ in p._mirrors()]


def test_barber_room():
    for spin in (0, 33):
        p = Room('MirrorRoom', 9.0, 5.0, spin=spin)
        hang(p, 'MirrorRoom', 0.5, -0.01, (0, -1, 0))
        zone = lines(p)[0]
        corners = [p.world((x, y, 1.7))[0] for x in (-4.2, 4.2) for y in (-4.7, -0.3)]
        check(all(places._zone_has(zone, c[:2]) for c in corners), 'the camera in every corner of a room turned by %d degrees is in the zone' % spin)
        outside = [p.world((x, y, 1.7))[0] for x, y in ((-6.5, -2.5), (6.5, -2.5), (0, -7.0), (0, 1.5))]
        check(not any(places._zone_has(zone, c[:2]) for c in outside), 'the zone ends at the walls of the room turned by %d degrees' % spin)
        check(not p.mirror_blind_spots(), 'no place in the room turned by %d degrees sees the mirror without it being drawn' % spin)


def test_whole_room():
    for wide, deep, x, y, faces in ((4.0, 20.0, 0.0, -0.01, (0, -1, 0)), (2.34, 2.34, 1.16, -1.36, (-1, 0, 0))):
        p = Room('MirrorRoom', wide, deep)
        hang(p, 'MirrorRoom', x, y, faces)
        zone = lines(p)[0]
        corners = [p.world((a, b, 1.7))[0] for a in (0.22 - wide / 2, wide / 2 - 0.22) for b in (0.22 - deep, -0.22)]
        check(all(places._zone_has(zone, c[:2]) for c in corners), 'the zone covers a room of %g x %g m up to 22 cm from its walls' % (wide, deep))


def test_sides():
    p = Room('MirrorRoom', 9.0, 5.0)
    hang(p, 'MirrorRoom', 2.0, -2.5, (1, 0, 0))  # most of the room is behind it
    zone = lines(p)[0]
    check(places._zone_has(zone, p.world((4.0, -2.5, 0))[0][:2]) and not places._zone_has(zone, p.world((0.0, -2.5, 0))[0][:2]),
          'the zone is on the side that the order of the corners gives')
    p = Room('MirrorRoom', 9.0, 5.0)
    hang(p, 'MirrorRoom', 4.49, -2.5, (1, 0, 0))
    check(any('looks into a wall' in problem for problem in p.mirror_blind_spots()), 'a mirror that looks into a wall is reported')


def test_two_mirrors():
    p = Room('MirrorRoom', 9.0, 5.0)
    hang(p, 'Left', -4.49, -2.5, (1, 0, 0))
    hang(p, 'Right', 4.49, -2.5, (-1, 0, 0))
    a, b = lines(p)
    spots = [p.world((x, y, 0))[0][:2] for x in np.arange(-4.3, 4.4, 0.2) for y in np.arange(-4.8, 0, 0.2)]
    check(not any(places._zone_has(a, q) and places._zone_has(b, q) for q in spots), 'the zones of two mirrors in one room do not overlap')
    check(places._zone_has(a, p.world((-3.5, -2.5, 0))[0][:2]) and places._zone_has(b, p.world((3.5, -2.5, 0))[0][:2]),
          'each of the two mirrors is drawn in front of it')


if __name__ == '__main__':
    test_barber_room()
    test_whole_room()
    test_sides()
    test_two_mirrors()
    print('%d failed' % len(failed))
    sys.exit(bool(failed))
