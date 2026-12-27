"""The people of Busy Pedestrians in walk-in rooms: its own compiled scripts, with other positions and another way to start and end.

The scripts of the mod run while CJ is in a closed interior, at fixed places there. We keep every command for what the people do, and change
where they are, when they appear, and how the script finds out that CJ is inside."""
import math

import assets
import script
from script import FLOAT, number

MOD = assets.GAME + 'modloader/Busy Pedestrians (Peds Events Project)/Busy Pedestrians/cleo/'
PLAYER, INTERIOR, ON_MISSION = (2, 12), (2, 172), (2, 1636)
WAIT, IF, JUMP, GO, NEAR = 0x0001, 0x00D6, 0x004D, 0x0002, 0x0EEA  # JUMP is taken when the condition is false
ANY = 20  # IF with n conditions of which one is enough: ANY + n - 1. All of n conditions: n - 1

def f(v):
    return FLOAT, float(v)


def load(name):
    return script.read(open(MOD + name, 'rb').read())


def near(who, point, radius):
    return [NEAR, [who, *map(f, point), f(radius)]]


def moved(commands, move, turn, low=980, high=1015):
    """Move every place in the closed interior to the walk-in room, and turn every heading."""
    out = []
    for n, a in commands:
        a = list(a)
        for i in range(len(a) - 2):
            if all(q[0] == FLOAT for q in a[i:i + 3]) and low < a[i + 2][1] < high:
                a[i:i + 3] = map(f, move([q[1] for q in a[i:i + 3]]))
        if n == 0x00F0:  # someone at a point on the ground, without a height
            a[1:3] = map(f, move([a[1][1], a[2][1], 999.5])[:2])
        if n == 0x0173 and a[1][0] == FLOAT:
            a[1] = f((a[1][1] + turn) % 360)
        if n == 0x0860:
            a[1] = number(0)
        out.append([n, a])
    return out


def find(commands, n, first=0, **arguments):
    """The index of the next command with this number, and with these arguments: a0=..., a1=..."""
    for i in range(first, len(commands)):
        if commands[i][0] == n and all(commands[i][1][int(k[1:])][1] == v for k, v in arguments.items()):
            return i
    raise ValueError('no command %04X %s' % (n, arguments))


def turned(place):
    return float(place.zone_numbers.split('=')[1].split('\n')[0])


def walk_in(commands, name, centre, appear=45, forget=90):
    """Start the people when CJ comes near, and again after he has been away, instead of once for each visit to the interior."""
    end = find(commands, 0x0A93)
    wait = max(i for i in range(end) if commands[i][0] == 0x8038 and commands[i][1][0] == INTERIOR)
    assert commands[wait - 1][0] == WAIT and commands[wait + 1] == [JUMP, [('label', wait - 1)]] and wait + 2 == end
    commands = script.replace(commands, wait - 1, end + 1, [
        [WAIT, [number(500)]], near(PLAYER, centre, forget), [JUMP, [('here', 4)]], [GO, [('here', 0)]], [GO, [('start', 0)]]])
    left = find(commands, 0x8038, a0=INTERIOR[1])
    assert commands[left - 1] == [IF, [number(0)]] and commands[left + 1][0] == JUMP and commands[left + 2][0] == GO
    commands = script.replace(commands, left - 1, left + 3, [[0x0000, []]])
    commands = script.replace(commands, 2, 2, [
        [WAIT, [number(500)]], [IF, [number(3)]], [0x0256, [number(0)]], [0x0038, [ON_MISSION, number(0)]], [0x0038, [INTERIOR, number(0)]],
        near(PLAYER, centre, appear), [JUMP, [('here', 0)]]], jump_over=True)
    commands[1] = [0x03A4, [(0xE, name)]]
    return [[n, [('label', 2) if q[0] == 'start' else q for q in a]] for n, a in commands]


def out_of_step(commands, other=None):
    """People who are created in the same frame move in step. Wait between them, so that everybody is at another point of the animation.
    other: (animation, second animation), to give every second person the second one."""
    i, count = 0, 0
    while i < len(commands):
        n, a = commands[i]
        if n == 0x0812 and a[0][0] == 3:
            if other and a[1][1] == other[0]:
                count += 1
                if count % 2 == 0:
                    a[1] = (a[1][0], other[1])
            commands = script.replace(commands, i + 1, i + 1, [[WAIT, [number((370, 610, 830, 290, 710)[i % 5])]]])
            i += 1
        i += 1
    return commands


def check(b):
    """A script must read back as it was written, and every jump must go to a command."""
    c = script.read(b, len(b))
    assert script.write(c) == b
    for n, a in c:
        assert n not in script.JUMPS or 0 <= a[0][1] < len(c), 'a jump to nowhere'
        assert not (n & 0x7FFF == 0x0038 and a[0] == INTERIOR and a[1][1] != 0), 'it still waits for the interior'
        assert not any(t == FLOAT and 980 < v < 1015 for t, v in a if n != 0x0812), 'a place in the closed interior is left: ' + script.text([n, a])
    return b


def police(place, inside, centre):
    """The three officers and the man at the cells. inside: circles (point, radius) that cover the room."""
    c = moved(load('Interior Police.qa'), place.move_point, turned(place))
    # Someone who carries a gun is wanted only inside, not when he walks past the building.
    i = find(c, 0x0E83)
    after = find(c, 0x010E, i) + 2
    c = script.replace(c, i, i, [[IF, [number(ANY + len(inside) - 1)]], *[near(PLAYER, q, r) for q, r in inside], [JUMP, [('label', after)]]])
    c = out_of_step(c)
    return check(script.write(walk_in(c, b'ARPDQ1', centre)))


def diner(place, centre, seats, sweeper):
    """The day and the night of the diner, with the snack at the counter. The room is shorter than the original one.
    seats: old place -> (x, y, heading) of the seat to use instead. sweeper: where the second cleaner stands."""
    c = load('Interior RestQa2.qa')
    for i, (n, a) in enumerate(c):
        k = {0x0376: 0, 0x009A: 2}.get(n)
        if k is None:
            continue
        new = seats.get((round(a[k][1], 1), round(a[k + 1][1], 1)))
        if (round(a[k][1], 1), round(a[k + 1][1], 1)) == (447.1, -107.8):
            new = sweeper
        if new:
            assert c[i + 1][0] == 0x0173
            a[k], a[k + 1], c[i + 1][1][1] = f(new[0]), f(new[1]), f(new[2])
    c = moved(c, place.move_point, turned(place))
    # The room has a till already.
    till = find(c, 0x0E01)
    assert [c[till + k][0] for k in (1, 2)] == [0x0177, 0x07F7]
    c = script.replace(c, till, till + 3, [[0x0006, [(3, 20), number(0)]]])
    # The script that starts the original gives it the model of the broom.
    assert c[2] == [0x0085, [(3, 25), (3, 0)]]
    c[2] = [0x0AF0, [(0xE, b'cleo\\Improved interiors.ini'), (0xE, b'Models'), (0xE, b'Broom'), (3, 25)]]
    c = out_of_step(c, (b'restql_seat', b'restql_seat2'))
    return check(script.write(walk_in(c, b'ARREQ2', centre)))


def basket(centre, radius):
    """One customer of a shop carries a basket. We never remove it: CLEO+ does that together with the person, sometimes earlier, and removing it
    a second time crashes the game. So he keeps it when he leaves, and `last` stops us from giving him another one."""
    c = load('Shopping Basket.qa')
    who, model, render, find_, last = (3, 28), (3, 1), (3, 2), (3, 27), (3, 6)
    pick = c[26:39]  # choose one of three baskets
    show = [[n, [render if (k == len(a) - 1 and n == 0x0F02) or (k == 0 and n == 0x0E37) else q for k, q in enumerate(a)]] for n, a in c[39:41]]
    out = [c[0], [0x03A4, [(0xE, b'ARBASK')]], *[c[i] for i in range(2, 7)],
           [WAIT, [number(1000)]], [IF, [number(1)]], [0x0256, [number(0)]], near(PLAYER, centre, 30), [JUMP, [('label', 7)]], [0x0006, [find_, number(0)]]]
    search = len(out)
    out += [[0x0EA7, [find_, find_, who]], [JUMP, [('label', 7)]], [0x803B, [who, last]], [JUMP, [('label', search)]], [0x0EFF, [who, model, (3, 3)]], [IF, [number(1)]], [0x0039, [model, number(900)]],
            near(who, centre, radius), [JUMP, [('label', search)]]]
    base = len(out)
    for n, a in pick:
        out.append([n, [('label', base + q[1] - 26) if q[0] == 'label' else q for q in a]])
    # The choice uses 2@ for the number of the basket, which is free again before we use it for the basket itself.
    out += show
    hold = len(out)
    out += [[WAIT, [number(200)]], [0x056D, [who]], [JUMP, [('label', hold + 6)]], near(who, centre, radius), [JUMP, [('label', hold + 6)]], [GO, [('label', hold)]],
            [0x0085, [last, who]], [GO, [('label', 7)]]]
    return check(script.write(out))


REMOVE_PICKUPS = 0x456D30  # CPickups::RemovePickUpsInArea(x1, x2, y1, y2, z1, z2)


def pickups(name, centre, weapons=(), cash=(), appear=40, forget=70):
    """Things to find: weapons as (model, ammunition, point), cash as (amount, point). They are there again when CJ comes back later.

    The game saves every pickup. We make them only when CJ is near and first remove what an autosave has kept, so that they never pile up."""
    out = [[0x0000, []], [0x03A4, [(0xE, name)]],
           [WAIT, [number(1000)]], [IF, [number(1)]], [0x0256, [number(0)]], near(PLAYER, centre, appear), [JUMP, [('label', 2)]]]
    things, points = [], [q[-1] for q in (*weapons, *cash)]
    for i, (model, ammunition, point) in enumerate(weapons):
        things.append([0x032B, [number(model), number(15), number(ammunition), *map(f, point), (3, i)]])
    for i, (amount, point) in enumerate(cash, len(weapons)):
        things.append([0x02E1, [number(amount), *map(f, point), number(0), (3, i)]])
    for x, y, z in points:
        area = (x - 0.3, x + 0.3, y - 0.3, y + 0.3, z - 0.5, z + 0.5)
        out.append([0x0AA5, [number(REMOVE_PICKUPS), number(6), number(6), *map(f, reversed(area)), (script.END, b'')]])
    out += things
    away = len(out)
    out += [[WAIT, [number(1000)]], [0x0256, [number(0)]], [JUMP, [('label', 2)]], near(PLAYER, centre, forget), [JUMP, [('label', away + 6)]], [GO, [('label', away)]]]
    out += [[0x0215, [(3, i)]] for i in range(len(points))]
    out.append([GO, [('label', 2)]])
    return check(script.write(out))


BARBER = (2, 38924)  # the barber of the script BARB


def barber():
    """The barber holds clippers and has his own way to stand, in every barber shop that people walk into. One script does it for all
    of them, because BARB runs only where CJ is."""
    c = load('Improved Barber.qa')
    render, running, who = (3, 2), (3, 1), (3, 5)  # BARBER can be somebody else when we put the clippers away
    in_hand, animation, search = c[5], c[6:15], c[16]
    in_hand[1][-1] = render
    out = [c[0], [0x03A4, [(0xE, b'ARBARB')]],
           [WAIT, [number(700)]], search, [IF, [number(3)]], [0x0256, [number(0)]], [0x0038, [INTERIOR, number(0)]], [0x8039, [running, number(0)]],
           [0x056D, [BARBER]], [JUMP, [('label', 2)]],
           [0x0AF0, [(0xE, b'cleo\\Improved interiors.ini'), (0xE, b'Models'), (0xE, b'HairCLipper'), (3, 0)]], [0x008B, [who, BARBER]], in_hand]
    base = len(out)
    out += [[n, [('label', base + a[1] - 6) if a[0] == 'label' else a for a in args]] for n, args in animation]
    hold = len(out)
    out += [[WAIT, [number(200)]], search, [IF, [number(1)]], [0x8039, [running, number(0)]], [0x056D, [who]], [JUMP, [('label', hold + 7)]],
            [GO, [('label', hold)]], [GO, [('label', 2)]]]
    return check(script.write(out))
