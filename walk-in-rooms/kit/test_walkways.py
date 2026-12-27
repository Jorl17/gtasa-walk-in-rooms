"""Tests of walkways.py and of the fit of a door in swings.py, in a room of boxes.   python kit/test_walkways.py"""
import sys

import numpy as np

import col
import dff
import scene
import swings
import walkways

failed = []


def check(ok, what):
    print('ok    ' if ok else 'FAILED', what)
    failed.extend([] if ok else [what])


def box(low, high, position=(0, 0, 0)):
    v = np.array([[x, y, z] for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])], float)
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    t = [f[:3] for f in faces] + [(f[0], f[2], f[3]) for f in faces]
    c = col.Collision('box')
    c.add(v, t, 0)
    return scene.Thing('box', '', position, None, [dff.Part(v, t, [0] * len(t), [dff.material('', (255, 255, 255, 255))])], c)


def room(wide=0.89):
    """A floor, a ceiling and walls around 6 x 4 m, with an opening in the south wall at x = 1 and in the north wall at x = 4."""
    things = [box((-0.2, -0.2, -0.2), (6.2, 4.2, 0)), box((-0.2, -0.2, 2.6), (6.2, 4.2, 2.8)),
              box((-0.2, 0, 0), (0, 4, 2.6)), box((6, 0, 0), (6.2, 4, 2.6))]
    for y, at in ((-0.15, 1.0), (4.0, 4.0)):
        things += [box((-0.2, y, 0), (at, y + 0.15, 2.6)), box((at + wide, y, 0), (6.2, y + 0.15, 2.6)), box((at, y, 2.07), (at + wide, y + 0.15, 2.6))]
    return things


def door(x, y, z=0.0):
    leaf = box((0, -0.02, 0), (0.95, 0.02, 2.1), (x - 0.03, y, z))
    return swings.Door(leaf, (-90, 90), True)


def ways(*furniture):
    doors = [door(1.0, -0.075), door(4.0, 4.075)]
    return walkways.problems(room() + list(furniture) + [d.thing for d in doors], doors, [])


def test_ways():
    check(ways() == [], 'the empty room has a way from door to door')
    check(ways(box((2.5, 1.5, 0), (3.5, 2.5, 0.75))) == [] or ways(box((0, 1.5, 0), (1.0, 2.5, 0.75))) == [], 'a table out of the way is fine')
    check(any('no way' in text for text in ways(box((0, 1.7, 0), (5.3, 2.3, 0.75)))), 'a table that leaves 0.7 m beside the wall blocks the way')
    check(any('instead of' in text for text in ways(box((1.2, 1.7, 0), (6, 2.3, 0.75)))), 'a long detour around a table is a problem')
    check(ways(box((0, 1.7, 0), (2.0, 2.3, 0.75)), box((3.0, 1.7, 0), (6, 2.3, 0.75))) == [], 'a way of 1 m between two tables is enough')


def fit(z=0.0, wide=0.89):
    d = door(1.0, -0.075, z)
    return swings.fit(d, room(wide))


def test_fit():
    check(fit() == [], 'a door that fits its opening is fine')
    check(any('gap' in text and 'side' in text for text in fit(wide=1.1)), 'an opening that is too wide leaves a gap beside the door')
    low = fit(z=-0.23)
    sill = [box((-0.2, 0, 0), (6.2, 4.2, 0.09))]
    check(swings.fit(door(1.0, -0.075), room() + sill) == [], 'a door that ends at the pavement, with the floor of the room 9 cm higher, is fine')
    both = [box((-0.2, -2, 0), (6.2, 4.2, 0.09))]
    check(any('into the floor' in text for text in swings.fit(door(1.0, -0.075), room() + both)), 'a door that is 9 cm in the floor on both sides is found')
    check(any('above' in text for text in low) and any('into the floor' in text for text in low), 'a door that is 23 cm too low is found')


if __name__ == '__main__':
    test_ways()
    test_fit()
    print('%d failed' % len(failed))
    sys.exit(bool(failed))
