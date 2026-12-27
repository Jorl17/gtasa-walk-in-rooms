"""Tests of open_round.py with small things in the test room of test_sets.py.   python kit/test_open_round.py"""
import sys
import time

import numpy as np

import open_round
import sets
from test_sets import SETS, Room

TABLE = 0.75  # metres, the height of the table on which the small things stand
UP = np.array((0.0, 0, 1))
RED, GREY, BROWN = (170, 40, 40), (150, 150, 155), (90, 60, 40)

failed = []


def check(ok, what):
    print('ok    ' if ok else 'FAILED', what)
    failed.extend([] if ok else [what])


def found_with(build):
    """What the check says about a room with a table and the things that build(mesh, middle of the table top) makes."""
    p = Room('OpenRoom', 6.0, 5.0)
    p.goals = {'middle': p.world((-1.8, -2.5, 0.1))[0]}
    p.street = p.goals['middle']
    m = sets.Set(p, 'things', (0, 0, 0), 270, 0).mesh
    m.box((-0.6, -2.9, TABLE - 0.04), (0.6, -2.1, TABLE), solid=True)
    build(m, np.array((0.0, -2.5, TABLE)))
    m.make()
    return open_round.check(p)


def expect(what, kind, build):
    """kind: 'open', 'loose', or None when the thing is fine."""
    lines = found_with(build)
    check(len(lines) == 1 and lines[0].startswith(kind + ':') if kind else not lines, '%s: %s' % (what, lines or 'nothing'))


def disc(m, at, radius, colour, sides=10, normal=UP):
    m.face([at + q * radius for q in sets._ring(UP, sides)[:-1]], normal, sets.STEEL, colour)


def tube(m, at, height, radius, **options):
    m.rod(at, at + UP * height, radius, sets.STEEL, GREY, 10, **{'caps': False, **options})


def cup_without_inner_side(m, at):
    tube(m, at, 0.1, 0.045)
    disc(m, at, 0.045, GREY, normal=-UP)


def cup_with_inner_side(m, at):
    tube(m, at, 0.1, 0.045, inside=True)
    disc(m, at + UP * 0.004, 0.045, GREY)


def kettle(hole):
    """A round body that narrows to `hole` metres at its top."""
    def build(m, at):
        tube(m, at, 0.14, 0.11)
        m.rod(at + UP * 0.14, at + UP * 0.22, 0.11, sets.STEEL, GREY, 10, caps=False, end_radius=max(hole, 0.03))
        if not hole:
            disc(m, at + UP * 0.22, 0.03, GREY)
    return build


def box(**options):
    return lambda m, at: m.box(at + (-0.15, -0.1, 0), at + (0.15, 0.1, 0.2), **options)


def box_at_wall(away):
    """A cupboard on the wall at y 0 without a back, `away` metres before the wall."""
    return lambda m, at: m.box((-0.3, -0.3 - away, 1.2), (0.3, -away, 1.6), skip='Y')


def flat_things(m, at):
    """A card, a bent leaf and a piece of cloth that hangs from the table."""
    m.face([at + (x, y, 0.001) for x, y in ((-0.3, -0.1), (-0.2, -0.1), (-0.2, 0.1), (-0.3, 0.1))], UP)
    for side in (-1, 1):
        m.face([at + (0.1, -0.06, 0.03), at + (0.1, 0.06, 0.03), at + (0.1 + 0.05 * side, 0, 0.05)], UP)
    for k in range(6):
        a, b = (at + (-0.605 - 0.02 * ((k + i) % 2), 0.05 * (k + i) - 0.15, 0) for i in (0, 1))
        m.face([a, b, b - UP * 0.4, a - UP * 0.4], (-1, 0, 0))


def pot(gap, top=0.02):
    """A pot with an inner side and paint in it, `top` metres under the rim and `gap` metres away from the wall."""
    def build(m, at):
        tube(m, at, 0.2, 0.12, inside=True)
        disc(m, at + UP * (0.2 - top), 0.12 - gap, RED)
    return build


def label_on_a_tin(m, at):
    tube(m, at, 0.1, 0.06, caps=True)
    disc(m, at + UP * 0.103, 0.045, RED)


def round_table(m, at):
    """A disc on a thin leg: nothing is around it."""
    tube(m, at, 0.2, 0.02)
    disc(m, at + UP * 0.2, 0.15, BROWN)


def lamp(m, at):
    """A shade with an inner side and a small bright disc in it, over the head of a person."""
    at = at + UP * 1.4
    m.rod(at, at + UP * 0.15, 0.2, sets.STEEL, GREY, 10, caps=False, end_radius=0.05, inside=True)
    disc(m, at + UP * 0.05, 0.1, (255, 250, 220), normal=-UP)


def test_open():
    expect('a cup without an inner side', 'open', cup_without_inner_side)
    expect('a cup with an inner side', None, cup_with_inner_side)
    expect('a kettle with a hole in its top', 'open', kettle(0.03))
    expect('a closed kettle without a bottom, on a table', None, kettle(0))
    expect('a box without a top', 'open', box(skip='Z'))
    expect('a box without a bottom, on a table', None, box(skip='z'))
    expect('a cupboard without a back, against the wall', None, box_at_wall(0.0))
    expect('flat and bent things', None, flat_things)


def test_loose():
    expect('paint that ends before the wall of its pot', 'loose', pot(0.012))
    expect('paint that reaches the wall of its pot', None, pot(0))
    expect('a label on a closed tin', None, label_on_a_tin)
    expect('a round table', None, round_table)
    expect('the bright disc in a lamp shade', None, lamp)


def test_position():
    line = found_with(cup_without_inner_side)[0]
    check('0.00, -2.50, 0.85' in line and '9 cm' in line, 'the line has the position and the size of the opening')
    line = found_with(lambda m, at: [cup_without_inner_side(m, at + (x, 0, 0)) for x in (-0.3, 0, 0.3)])
    check(len(line) == 1 and '3 times' in line[0], 'equal things are one line')


def test_the_sets():
    """Nothing that the kit builds is open."""
    for name, variants in SETS.items():
        for label, v in variants.items():
            room = Room('OpenSet', v['width'], v['depth'], v['hole'], v['spin'])
            v['build'](room)
            room.street = room.spot(0, 0.35 - v['depth'])
            room.goals = {str(at): room.spot(*at) for at in v['goals']}
            lines = open_round.check(room)
            check(not lines, 'the set %s, %s: %s' % (name, label, lines or 'nothing'))


if __name__ == '__main__':
    start = time.time()
    for test in (test_open, test_loose, test_position, test_the_sets):
        test()
    print('%d failed, %.0f s' % (len(failed), time.time() - start))
    sys.exit(bool(failed))
