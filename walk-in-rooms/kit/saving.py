"""Where a save icon may stand. The game starts a save as soon as CJ is close enough to the icon, also through a wall."""
import math
import re

import numpy as np

import checks

# CPickup::Update of gta_sa.exe 1.0 US takes a pickup when the square of the flat distance from the middle of CJ to it is
# below 1.8 (the constant at 0x859bb4, compared at 0x457957) and their heights differ by less than 2 m.
REACH = math.sqrt(1.8)  # 1.342 m
CLEAR = 1.9  # REACH and a margin
BODY = 0.35  # how close the middle of CJ comes to the face of a wall
BESIDE_SAVING = 2.5  # from the icon to the spot where CJ stands after saving
FROM_DOORS = 2.0


def _to_line(q, a, b):
    """The distance from q to the straight line from a to b, seen from above."""
    q, a, b = (np.asarray(v[:2], float) for v in (q, a, b))
    along = np.clip(np.dot(q - a, b - a) / np.dot(b - a, b - a), 0, 1)
    return np.linalg.norm(q - a - along * (b - a))


def check(icon, point, walls, doors):
    """Assert that the icon can only be touched on purpose. All positions are in one frame with z up.
    icon, point: the save pickup, and the spot where CJ stands after saving.
    walls: ((x, y), (x, y)) for every face of the room's walls that looks away from the room, into another room or outside.
    doors: (low, high) corners around every door."""
    for a, b in walls:
        near = _to_line(icon, a, b) + BODY
        assert near >= CLEAR, 'CJ can come within %.2f m of the save icon behind the wall %s to %s' % (near, a, b)
    assert math.dist(icon[:2], point[:2]) >= BESIDE_SAVING, 'CJ comes out of saving too close to the icon'
    for low, high in doors:
        gap = np.maximum(0, np.maximum(np.asarray(low[:2]) - icon[:2], np.asarray(icon[:2]) - high[:2]))
        assert np.linalg.norm(gap) >= FROM_DOORS, 'the save icon is too close to a door'


def in_place(place):
    """Problems of every [SavePoint.] of a place, from the places where CJ can really stand around the icon."""
    out = []
    doors = place.doors + place.swapped
    for section in re.findall(r'^\[SavePoint\.\w+\]\n((?:(?!\[).*\n?)*)', place.ini, re.M):
        values = dict(re.findall(r'^(\w+)=(.*)$', section, re.M))
        icon, point = (np.array([float(v) for v in values[key].split(',')[:3]]) for key in ('Pickup', 'Point'))
        if math.dist(icon[:2], point[:2]) < BESIDE_SAVING:
            out.append('save icon: CJ comes out of saving %.2f m from it, and it must be %.1f m' % (math.dist(icon[:2], point[:2]), BESIDE_SAVING))
        for t in doors:
            v = np.vstack([t.world(p.v) for p in t.parts])
            gap = np.linalg.norm(np.maximum(0, np.maximum(v.min(0) - icon, icon - v.max(0)))[:2])
            if gap < FROM_DOORS and abs(t.position[2] - icon[2]) < 2:
                out.append('save icon: the door %s is %.2f m from it, and it must be %.1f m' % (t.name, gap, FROM_DOORS))
        around = checks.Space([t for t in place.things() if t not in doors], icon - (3, 3, 2.5), icon + (3, 3, 2))
        feet = np.argwhere(around.stand) * checks.CELL + around.low + checks.CELL / 2
        near = feet[(np.linalg.norm(feet[:, :2] - icon[:2], axis=1) < CLEAR - BODY) & (abs(feet[:, 2] + 1 - icon[2]) < 2)]
        through = [q for q in near if _wall_between(around, q, icon)]
        if through:
            q = min(through, key=lambda q: math.dist(q[:2], icon[:2]))
            out.append('save icon: CJ can stand %.2f m from it behind a wall, at %s' % (math.dist(q[:2], icon[:2]), q.round(1).tolist()))
    return out


def _wall_between(space, feet, icon):
    """Whether something from the floor to above the head of CJ is between a point on the floor and the icon."""
    steps = np.linspace(0, 1, 40)[:, None]
    i, j = (np.floor((feet[:2] + (icon[:2] - feet[:2]) * steps - space.low[:2]) / checks.CELL).astype(int)).T
    k = int((feet[2] - space.low[2]) / checks.CELL)
    return bool((space.full[i, j, k + 5:k + 18].mean(1) > 0.8).any())
