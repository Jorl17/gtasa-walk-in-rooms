"""Checks what makes one room look like all the others, and whether its people have something to do.

Whether a room fits its place comes first, so the parts of the usual recipe are only a note. A room with the walls and the ceiling of its
neighbour, without anybody who comes or goes, or with the wrong clothes is a problem. Every line starts with "alike:", for Place.explain. Rooms
that are already in finished.txt only get notes."""
import json
import math
import os
import re

import numpy as np

CEILING = 'gun_ceiling1128'
SHADE = 'kb_lightshade'
TILL = 2369
BREAK = (0.7, 1.35)  # metres over the floor where a panel usually ends
NEAR = 300  # metres. Two rooms this close must not have the same walls and ceiling, walls and floor, or ceiling and floor
LOOKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'looks.json')  # written by table_of_looks.py
FINISHED = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'finished.txt')


def _faces(place):
    """(texture, area, upward part of the direction, lowest and highest point) of all our faces, one row for each texture and mesh."""
    for thing in place.room:
        for part in thing.parts:
            if len(part.t) == 0:
                continue
            tri = thing.world(part.v)[part.t]
            cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            size = np.linalg.norm(cross, axis=1)
            names = np.array([m['texture'].lower() for m in part.materials])[np.asarray(part.mat)]
            yield names, size / 2, cross[:, 2] / np.maximum(size, 1e-9), tri[:, :, 2].min(1), tri[:, :, 2].max(1)


def checked(picture):
    """True for a picture with the squares of two colours of a checked floor."""
    a = np.asarray(picture)[..., :3].astype(float)
    for n in (2, 4, 8):
        h, w = a.shape[0] // n, a.shape[1] // n
        if min(h, w) < 4:
            break
        mean = np.array([[a[i * h:(i + 1) * h, j * w:(j + 1) * w].mean((0, 1)) for j in range(n)] for i in range(n)])
        odd = np.add.outer(np.arange(n), np.arange(n)) % 2 == 1
        one, two = mean[odd], mean[~odd]
        apart = np.abs(one.mean(0) - two.mean(0)).max()
        if apart > 18 and max(one.std(0).max(), two.std(0).max()) < apart / 3:
            return True
    return False


def recipe(place, picture):
    """The parts of the usual recipe in this room: a list of (what it is, what to use instead). picture: a function, name of a texture -> its picture."""
    area, walls_low, walls_high, floor = {}, {}, {}, {}
    rows = list(_faces(place))
    # The floor is the height with the most area that people can stand on.
    heights = np.concatenate([low[up > 0.95].round(2) for _, _, up, low, _ in rows] or [np.zeros(1)])
    sizes = np.concatenate([size[up > 0.95] for _, size, up, _, _ in rows] or [np.ones(1)])
    values, which = np.unique(heights, return_inverse=True)
    ground = float(values[np.argmax(np.bincount(which, sizes))]) if len(values) else 0.0
    for names, size, up, low, high in rows:
        for name in np.unique(names):
            k = names == name
            down, flat, side = k & (up < -0.95), k & (up > 0.95) & (np.abs(low - ground) < 0.05), k & (np.abs(up) < 0.1)
            area[name] = area.get(name, 0) + size[down].sum()
            floor[name] = floor.get(name, 0) + size[flat].sum()
            lower = side & (low < ground + 0.3) & (high > ground + BREAK[0]) & (high < ground + BREAK[1])
            upper = side & (low > ground + BREAK[0] - 0.05) & (low < ground + BREAK[1] + 0.05) & (high > ground + 2)
            walls_low[name] = walls_low.get(name, 0) + size[lower].sum()
            walls_high[name] = walls_high.get(name, 0) + size[upper].sum()
    found = []
    if area.get(CEILING, 0) > 8:
        found.append(('the grey ceiling with tiles (%s)' % CEILING, 'boards, beams with plaster, bare concrete, painted metal, or the roof itself'))
    if any(SHADE in names for names, *_ in rows):
        found.append(('the cone-shaped lamps on a cord', "another style of sets.ceiling_lamps, wall lamps or standard lamps"))
    if sum(walls_low.values()) > 6 and sum(walls_high.values()) > 6:
        found.append(('walls with a panel up to the hip and plaster over it', 'one material from the floor to the ceiling, or paper, brick, boards, tiles'))
    if floor and max(floor.values()) > 6:
        name = max(floor, key=floor.get)
        if picture(name) is not None and checked(picture(name)):
            found.append(('a checked floor', 'planks, carpet, concrete, stone or tiles in one colour'))
    if any(thing.number == TILL for thing in place.room):
        found.append(('a counter with the till %d' % TILL, 'a desk, a hatch, a cash box, or another till (1514, 2422, 2753, 2771)'))
    return found


def neighbours(place):
    """Rooms near this one that have two of the three same main textures of walls, ceiling and floor."""
    if not os.path.exists(LOOKS):
        return []
    from table_of_looks import main_textures
    mine, (low, high) = main_textures([row[:3] for row in _faces(place)]), place.box()
    x, y = (low[:2] + high[:2]) / 2
    out = []
    for name, (x1, y1, *theirs) in json.load(open(LOOKS)).items():
        same = [what for what, a, b in zip(('walls', 'ceiling', 'floor'), mine, theirs) if a and a == b]
        if name != place.name and len(same) > 1 and math.hypot(x - x1, y - y1) < NEAR:
            out.append('alike: %s, %d m away, has the same %s (%s). Change one of them' % (name, math.hypot(x - x1, y - y1), ' and '.join(same), ', '.join(mine)))
    return out


def doubles(place):
    """Faces of ours that are there more than once at the same place, which costs time in each frame and shows nothing."""
    keys, sizes = [], []
    for thing in place.room:
        for part in thing.parts:
            if len(part.t):
                tri = thing.world(part.v)[part.t]
                cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
                size = np.linalg.norm(cross, axis=1)
                keys.append(np.hstack([tri.mean(1), cross / np.maximum(size, 1e-9)[:, None]]).round(3) + 0.0)
                sizes.append(size / 2)
    keys, sizes = np.concatenate(keys), np.concatenate(sizes)
    _, first = np.unique(keys, axis=0, return_index=True)
    again = np.ones(len(keys), bool)
    again[first] = False
    twice = sizes[again].sum()
    if twice < 1:
        return []
    at = keys[again][np.argmax(sizes[again]), :3]
    return ['double: %.1f m2 of our faces are there more than once, for example at %.1f %.1f %.1f. Look for a line that is in the file twice' % (twice, *at)]


def clothes(place):
    """People in the work clothes of a chain or a job that this place is not."""
    from crowd import UNIFORMS
    listed = re.findall(r'(?m)^(?:Clerk|Ped\d+|Guest\d+)=(\d+)', place.zone_text())
    listed += [line.split('=')[-1].split(',')[0].strip() for line in (place.home.saved() if place.home else []) if line.startswith('Person')]
    return ['alike: model %s wears the clothes of another chain or job (%s). Take somebody else' % (m, UNIFORMS[m].replace('|', ', '))
            for m in sorted(set(listed)) if m in UNIFORMS and not re.search(UNIFORMS[m], place.name)]


def check(place, picture):
    """(problems, notes)"""
    found = recipe(place, picture)
    lines, notes = [], []
    if len(found) >= 4:
        notes.append('alike: this room has %d parts of the usual recipe. That is fine where it fits. Otherwise: %s'
                     % (len(found), '; '.join('%s -> %s' % f for f in found)))
    if not place.home and not re.search(r'(?m)^\[Shop\.', place.zone_text()) and re.search(r'(?m)^\[Crowd\.', place.zone_text()):
        lines.append('alike: nobody comes or goes here. Give the people a plan for the day with life.Home, or let customers in with [Shop.]')
    lines += clothes(place) + neighbours(place) + doubles(place)
    done = os.path.exists(FINISHED) and place.name in open(FINISHED, encoding='utf-8').read().split()
    return ([], notes + lines) if done else (lines, notes)
