"""Which side of a thing goes against the wall, learned from the rooms of the game.

Rockstar Games placed the same sinks, toilets, desks and sofas in hundreds of rooms. For each model that we use, we look at every one of
those places: which side touches a wall, and which side has free space. When most of them agree, ours must agree too.

This does not work for chairs and tills, because the "wall" that a chair touches is often its table. We find their fronts in the model
itself, with seats.py."""
import collections
import json
import math
import os

import numpy as np

import assets
import scene
import seats
from checks import _hits

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', '_map', 'fronts.json')
SIDES = {'-y': (0, -1), '+y': (0, 1), '-x': (-1, 0), '+x': (1, 0)}


def touching(thing, solid):
    """The sides of a thing that have a wall within 0.3 m, and those with 0.7 m of free space."""
    v = np.vstack([p.v for p in thing.parts])
    low, high = v.min(0), v.max(0)
    middle = (low + high) / 2
    wall, free = [], []
    for name, (x, y) in SIDES.items():
        half = (high - low)[0 if x else 1] / 2
        ahead = np.array([x, y, 0.0]) @ thing.rows
        ahead /= np.linalg.norm(ahead)
        along = np.array([-ahead[1], ahead[0], 0])
        hits = lambda far: [_hits(solid, thing.world(middle) + along * s, ahead, half + far) for s in (-0.12, 0.12)]
        if all(hits(0.3)):
            wall.append(name)
        elif not any(hits(0.7)):
            free.append(name)
    return wall, free


OPPOSITE = {'-y': '+y', '+y': '-y', '-x': '+x', '+x': '-x'}
CERTAIN = 99  # in place of a number of places, for a back that we found in the model itself


def _learn(number):
    """(model, back side, share, places)"""
    front = seats.model_fronts(number)
    front = front.get('seat') or front.get('till')
    if front:
        return number, OPPOSITE[front], 1.0, CERTAIN
    votes, seen = collections.Counter(), 0
    for i, area, position, quaternion, _ in assets.placements():
        if i != number or not area and position[2] < 900 or seen >= 14:
            continue
        thing = scene.place(i, position, quaternion)
        if not thing.parts:
            break
        solid = [t.solid() for t in scene.around(position[0], position[1], 14, area, position[2], 5) if np.linalg.norm(t.position - thing.position) > 0.01]
        solid = [s for s in solid if s.size]
        if not solid:
            continue
        wall, free = touching(thing, np.vstack(solid))
        backs = [s for s in wall if OPPOSITE[s] in free]
        if len(backs) == 1:
            votes[backs[0]] += 1
            seen += 1
    if not votes:
        return number, None, 0, 0
    side, n = votes.most_common(1)[0]
    return number, side, n / seen, seen


def backs(numbers):
    """model number -> the side that goes to the wall, for the models where the rooms of the game agree."""
    known = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    new = [n for n in numbers if str(n) not in known]
    if new:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(6) as pool:
            for number, side, share, seen in pool.map(_learn, new):
                known[str(number)] = [side, share, seen]
        name = '%s.%d' % (CACHE, os.getpid())
        json.dump(known, open(name, 'w'))
        os.replace(name, CACHE)
    return {n: known[str(n)][0] for n in numbers if known[str(n)][0] and known[str(n)][1] >= 0.75 and known[str(n)][2] >= 3}
