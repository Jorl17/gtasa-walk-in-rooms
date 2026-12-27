"""What a place costs the game apart from drawing: collision faces, and people that exist at the same time."""
import collections
import math
import os
import re

import numpy as np

import dff
import looks
import txd
import visible

MOST_FACES = 300  # for furniture. Boxes and simple hulls stay far below this.
TOO_MANY_FACES = 2100
MOST_PEOPLE = 60
MOST_TRIANGLES, MOST_DRAW_CALLS = 14000, 150  # for a whole place, without the building
MOST_WITH_TWO_FLOORS = 18000  # triangles for a place with two floors or a cellar. People see only one of them at a time.
# From how far away people exist, in metres. A place file does not set them. It can only give a smaller number.
RADIUS = {'Crowd': ('Radius', 45), 'Shop': ('Radius', 45), 'Zone': ('PreviewRadius', 70)}  # Open San Andreas shows sellers without a look at the camera, so CJ must be far away then
TINY, TINY_TRIANGLES, TINY_TOGETHER = 0.30, 300, 2000  # a thing below 30 cm, its triangles, and those of all its copies
FINISHED = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'finished.txt')


def _calls(place, thing):
    """The draw calls of one thing. dff.write joins the materials of our models."""
    if any(t.number == thing.number for t in place.new):
        return dff.draw_calls(thing.parts, lambda texture: txd.see_through(thing.archive, texture))
    return sum(len(np.unique(p.mat)) for p in thing.parts)


def draw_calls(place):
    return sum(_calls(place, t) for t in place.room)


def most_triangles(place):
    return MOST_WITH_TWO_FLOORS if place.cellars or len(looks._levels(place)) > 1 else MOST_TRIANGLES


def triangles(place):
    return sum(len(p.t) for t in place.room for p in t.parts)


def drawing(place):
    """(notes, problems) about the triangles and draw calls of everything in the room: our models and the furniture of the game."""
    count, faces, calls, size = collections.Counter(), {}, {}, {}
    for t in place.room:
        count[t.name] += 1
        if t.name not in faces:
            faces[t.name] = sum(len(p.t) for p in t.parts)
            calls[t.name] = _calls(place, t)
            size[t.name] = float(np.ptp(np.vstack([p.v for p in t.parts]), axis=0).max())
    top = lambda each: ', '.join('%s %d%s' % (n, each[n] * k, ' (%d times)' % k if k > 1 else '')
                                 for n, k in sorted(count.items(), key=lambda x: -each[x[0]] * x[1])[:4])
    problems = []
    whole = [sum(each[n] * k for n, k in count.items()) for each in (faces, calls)]
    for what, total, most, each in (('triangles', whole[0], most_triangles(place), faces), ('draw calls', whole[1], MOST_DRAW_CALLS, calls)):
        if total > most:
            problems.append('cost: %d %s, at most %d. Most of them: %s' % (total, what, most, top(each)))
    for n, k in count.items():
        if size[n] < TINY and faces[n] > TINY_TRIANGLES and faces[n] * k > TINY_TOGETHER:
            problems.append('cost: %s is %.0f cm large and has %d triangles, %d times. Use a simpler model' % (n, 100 * size[n], faces[n], k))
    notes = ['cost: %d triangles and %d draw calls in %d things' % (*whole, sum(count.values()))]
    return (notes + for_later(problems), []) if is_finished(place) else (notes, problems)


def is_finished(place):
    with open(FINISHED, encoding='utf-8') as f:
        return place.name in f.read().split('\n')


def for_later(problems):
    """New checks do not stop places that are finished already. They print this."""
    return ['allowed for now, because this place is in finished.txt. ' + p for p in problems]


def collision_faces(place):
    """(notes, problems) about furniture whose collision has too many faces."""
    out = {False: [], True: []}
    for t in place.new:
        faces = len(t.collision.t) if t.collision is not None else 0
        if faces > MOST_FACES and visible.radius(t) < visible.LARGE or faces > TOO_MANY_FACES:
            out[faces > TOO_MANY_FACES].append('collision: %s has %d faces. Use boxes for furniture, at most %d faces' % (t.name, faces, MOST_FACES))
    return out[False], out[True]


def with_radii(ini):
    """The text of a zone file with the radius of every crowd, shop and seller."""
    out = []
    for section in re.split(r'(?m)^(?=\[)', ini):
        kind = re.match(r'\[(\w+)\.', section)
        key, most = RADIUS.get(kind[1] if kind else '', (None, 0))
        if key and not re.search(r'(?m)^Script=', section) and (key == 'Radius' or re.search(r'(?m)^Preview\d', section)):
            given = re.search(r'(?m)^%s=([\d.]+)\n?' % key, section)
            radius = min(most, float(given[1])) if given else most
            section = section.replace(given[0], '', 1) if given else section
            head, rest = section.split('\n', 1)
            section = '%s\n%s=%g\n%s' % (head, key, radius, rest)
        out.append(section)
    return ''.join(out)


def circles(ini):
    """(name, x, y, radius, people) of each crowd and shop in the text of a zone file, and of each seller who is visible from outside."""
    for section in re.split(r'\n(?=\[)', '\n' + ini):
        head = re.match(r'\n?\[(\w+)\.(\w+)\]', section)
        if not head:
            continue
        kind, values = head[1], dict(re.findall(r'^(\w+)=(.*)$', section, re.M))
        numbers = lambda key: [float(v) for v in values[key].split(',')]
        count = lambda pattern: sum(bool(re.fullmatch(pattern, key)) for key in values)
        if kind == 'Crowd' and 'Script' not in values:
            yield (head[0].strip(), *numbers('Center')[:2], float(values['Radius']), count(r'Ped\d+'))
        elif kind == 'Shop':
            yield (head[0].strip(), *numbers('Center')[:2], float(values['Radius']), int(values['Max']) + ('Clerk' in values))
        elif kind == 'Zone' and count(r'Preview\d+'):
            box = numbers('Box')
            yield head[0].strip() + ' sellers', (box[0] + box[3]) / 2, (box[1] + box[4]) / 2, float(values.get('PreviewRadius', 80)), count(r'Preview\d+')


def crowded(inis):
    """The largest number of people that exist while CJ stands at one point, and the names of their circles."""
    every = [c for ini in inis for c in circles(ini)]
    best = (0, [])
    # The largest sum is at a point of the grid around some circle.
    for _, x, y, r, _ in every:
        near = [c for c in every if math.hypot(c[1] - x, c[2] - y) < c[3] + r]
        for i in range(-10, 11):
            for j in range(-10, 11):
                px, py = x + i * r / 10, y + j * r / 10
                here = [c for c in near if math.hypot(c[1] - px, c[2] - py) < c[3]]
                best = max(best, (sum(c[4] for c in here), sorted(c[0] for c in here)))
    return best
