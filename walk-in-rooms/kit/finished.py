"""The finished places as the game places them, from what build.py gets: place.json and the models in out/<name>/.

    python kit/finished.py doors|ways [place names]     the check of the doors or of the ways, over all places of finished.txt"""
import functools
import glob
import json
import math
import os
import re
import sys
import traceback

import numpy as np

import assets
import col
import dff
import doors as door_models
import scene
import swings

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
ROOT = os.path.dirname(OUT)
AROUND = 40  # metres from the middle of a room in which we load the things of the map


def names():
    with open(os.path.join(ROOT, 'finished.txt')) as f:
        return sorted(line.strip() for line in f if line.strip() and line[0] != '#')


@functools.lru_cache(None)
def data(name):
    with open(os.path.join(OUT, name, 'place.json')) as f:
        return json.load(f)


@functools.lru_cache(None)
def _ours(folder, name):
    """(parts, collision) of a model of ours or of a door."""
    path = os.path.join(OUT, folder, name)
    if os.path.exists(path + '.dff'):
        with open(path + '.dff', 'rb') as f:
            parts = dff.read(f.read())
        c = None
        if os.path.exists(path + '.col'):
            with open(path + '.col', 'rb') as f:
                c = col.read(f.read()).get(name)
        return parts, c
    if name.startswith('ar_door_'):
        return door_models.model(name[len('ar_door_'):])[:2]
    return None


@functools.lru_cache(None)
def _replaced():
    """Model name of a changed building -> the folder with its last state."""
    found = {}
    after = {data(n)['after'] for n in names()}
    for n in sorted(names(), key=lambda n: n not in after):  # a place that another one continues comes first
        for model in data(n)['replace']:
            found[model] = n
    return found


def _line(folder, line):
    q = [v.strip() for v in line.split(',')]
    number, name, position = int(q[0]), q[1], np.array([float(v) for v in q[3:6]])
    rows = assets.matrix(assets.shown([float(v) for v in q[6:10]], int(q[2])))
    model = _ours(folder, name)
    if model is None:
        return scene.place(number, position, assets.shown([float(v) for v in q[6:10]], int(q[2])))
    return scene.Thing(name, _archive(folder, number), position, rows, model[0], model[1] or col.Collision(name), number)


def _archive(folder, number):
    """The texture archive of a model of a place, or of a door."""
    if number in door_models.NUMBERS.values():
        return door_models.model(next(s for s, n in door_models.NUMBERS.items() if n == number))[2]
    return next((line.split(',')[2].strip() for line in data(folder)['ide'] if int(line.split(',')[0]) == number), '')


def _map(centre):
    """The things of the map around a point, with our changed buildings in place of theirs."""
    out, models, replaced = [], assets.models(), _replaced()
    for number, position, quaternion, _ in assets.near(centre[0], centre[1], 400):
        name, _, distance = models[number][:3]
        if name + '.dff' not in assets.files().found or 'lod' in name and distance >= 300:
            continue
        shape = col.find(name)
        away = np.linalg.norm(np.abs(shape.cover).max(0)[:2]) if shape is not None else 10
        if math.hypot(position[0] - centre[0], position[1] - centre[1]) > AROUND + away:
            continue
        thing = scene.place(number, position, quaternion)
        if name in replaced:
            parts, c = _ours(replaced[name], name)
            thing = scene.Thing(name, thing.archive, thing.position, thing.rows, parts, c or thing.collision, number)
        out.append(thing)
    return out


class Finished:
    """One place: things, the doors that swing, and the middle and size of its room."""

    def __init__(self, name):
        self.name, self.data = name, data(name)
        x, y = self.data['space'][:2]
        self.centre = np.array([x, y])
        self.things = _map((x, y))
        for other in names():
            d = data(other)
            if math.hypot(d['space'][0] - x, d['space'][1] - y) < AROUND:
                self.things += [_line(other, line) for line in d['ipl']]
                self._move(other, d)
        self.doors = []
        for section in re.findall(r'^\[SwingDoors\.\w+\]\n((?:(?!\[).*\n?)*)', self.data['ini'], re.M):
            for line in re.findall(r'^Door\d+=(.*)$', section, re.M):
                q = [float(v) for v in line.split(',')]
                thing = min((t for t in self.things if t.number == int(q[0]) and t.parts), default=None,
                            key=lambda t: np.linalg.norm(t.position - q[1:4]))
                assert thing is not None and np.linalg.norm(thing.position - q[1:4]) < 0.2, '%s: there is no door for %s' % (name, line)
                self.doors.append(swings.Door(thing, (q[4], q[5]), True))

    def _move(self, place, data):
        """[Map] Swap= and Move= lines of Open San Andreas."""
        for line in data['enex']:
            kind, _, rest = line.partition('=')
            if kind not in ('Swap', 'Move'):
                continue
            q = [float(v) for v in rest.split(',')]
            old = np.array(q[2:5] if kind == 'Swap' else q[1:4])
            at = next((i for i, t in enumerate(self.things) if t.number == int(q[0]) and np.linalg.norm(t.position - old) < 0.05), None)
            if at is None:
                continue
            t = self.things[at]
            if kind == 'Swap':
                style = next((s for s, n in door_models.NUMBERS.items() if n == int(q[1])), None)
                if style:
                    self.things[at] = door_models.thing(style, t.position, t.rows)
                else:  # a building that is on the map more than once, of which we change only this one
                    ours = next((line for line in data['ipl'] if int(line.split(',')[0]) == int(q[1])), None)
                    if ours is not None:
                        self.things[at] = _line(place, ours)
                        continue
                    name = next((line.split(',')[1].strip() for line in data['ide'] if int(line.split(',')[0]) == int(q[1])), None)
                    if name is None:
                        del self.things[at]
                    else:  # it has no line of its own, and stands where the building of the map stood
                        parts, c = _ours(place, name)
                        self.things[at] = scene.Thing(name, _archive(place, int(q[1])), t.position, t.rows, parts, c or t.collision, int(q[1]))
            else:
                self.things[at] = scene.place(t.number, np.array(q[4:7]), q[7:11])


def doors(name):
    place = Finished(name)
    out = []
    for i, d in enumerate(place.doors):
        for text in swings.fit(d, [t for t in place.things if t is not d.thing]):
            out.append('door %d: %s at %s %s' % (i + 1, d.name, d.hinge.round(2).tolist(), text))
    return out


def ways(name):
    import walkways
    place = Finished(name)
    return walkways.problems(place.things, place.doors, walkways.targets(place.data['ini']))


if __name__ == '__main__':
    check = {'doors': doors, 'ways': ways}[sys.argv[1]]
    failed = 0
    for n in sys.argv[2:] or names():
        try:
            found = check(n)
        except Exception:  # one place that cannot be read must not hide the results of the others
            found = ['COULD NOT CHECK: ' + traceback.format_exc().strip().replace('\n', ' / ')]
        failed += bool(found)
        for text in found:
            print('%s | %s' % (n, text), flush=True)
    print('%d places with a finding' % failed)
    sys.exit(bool(failed))
