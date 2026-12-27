"""Tests of how the game shows the rotation of a placement.   python kit/test_tilt.py"""
import math
import sys

import numpy as np

import assets
import scene

failed = []


def check(ok, what):
    print('ok    ' if ok else 'FAILED', what)
    failed.extend([] if ok else [what])


def tilted(degrees, heading=0.0):
    """The quaternion in the files of a thing that leans around x by these degrees, and is then turned to a heading."""
    a, b = math.radians(degrees), math.radians(heading)
    lean = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])
    turn = np.array([[math.cos(b), math.sin(b), 0], [-math.sin(b), math.cos(b), 0], [0, 0, 1]])
    return list(scene.quaternion(lean @ turn))


def upright(quaternion):
    return np.allclose(assets.matrix(quaternion)[2], (0, 0, 1))


def heading(quaternion):
    rows = assets.matrix(quaternion)
    return math.degrees(math.atan2(rows[0, 1], rows[0, 0]))


def test_shown():
    for turn in (-170, -90, -12.5, 0, 30, 90, 177.5):
        q = tilted(3, turn)
        # The game reads the heading from w, so a small lean adds a little to it.
        angle = math.degrees(2 * math.acos(q[3])) * (1 if q[2] < 0 else -1)
        out = assets.shown(q)
        check(upright(out) and abs((heading(out) - angle + 180) % 360 - 180) < 0.01, 'a lean of 3 degrees is dropped at the heading %g' % turn)
        check(np.allclose(assets.shown(tilted(0, turn)), tilted(0, turn), atol=1e-7), 'an upright thing turned to %g keeps its quaternion' % turn)
    check(assets.shown(tilted(10, 30)) == tilted(10, 30), 'a lean of 10 degrees stays')
    small = [0.03, 0.02, 0.1, 0.994]
    check(assets.shown(small, assets.FULL_ROTATION) == small, 'with the flag, a small lean around x and y stays')
    check(assets.shown([0.03, 0.0, 0.1, 0.994], assets.FULL_ROTATION)[0] == 0, 'with the flag, a small lean around x alone is dropped')


def read(line):
    q = line.split(',')
    return assets.shown([float(v) for v in q[6:10]], int(q[2]))


def test_our_lines():
    for name, q in (('a lean of 3 degrees', tilted(3, 30)), ('a lean around x alone', tilted(3)),
                    ('a lean around x with a y that the line rounds to 0', [0.026, 1e-9, 0.0, 0.99966])):
        line = assets.placement_line(1, 'thing', (0, 0, 0), q)
        check(np.allclose(assets.matrix(read(line)), assets.matrix(q), atol=1e-5), 'the game shows %s of our own line' % name)
    for degrees in (0, 10):
        check(assets.placement_line(1, 'thing', (0, 0, 0), tilted(degrees, 30)).split(',')[2].strip() == '0', 'no flag for a lean of %g degrees' % degrees)
    try:
        assets.check_tilt(['1, thing, 0, 0, 0, 0, %.8f, %.8f, %.8f, %.8f, -1' % tuple(tilted(3, 30))])
        check(False, 'a line with a small lean and no flag is refused')
    except AssertionError:
        check(True, 'a line with a small lean and no flag is refused')


def test_map():
    """The barn in Flint County leans 3 degrees and has the flag, so the game shows the lean."""
    barn = next(t for t in scene.around(-390.2, -1149.8, 5) if t.name == 'cw2_weebarn1_01')
    check(2 < math.degrees(math.acos(barn.rows[2, 2])) < 4, 'the barn of the map leans, as in the game')


if __name__ == '__main__':
    test_shown()
    test_our_lines()
    test_map()
    print('%d failed' % len(failed))
    sys.exit(bool(failed))
