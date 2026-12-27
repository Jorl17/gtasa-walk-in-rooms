"""Look for problems that checks.py does not know, before anyone tests the place in the game.   python kit/audit.py <place file without .py>

Every line that starts with "LOOK" needs a decision: fix it, or say in the report why it is fine."""
import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'places')]
import numpy as np

import assets
import dff
import visible


def main(name):
    module = importlib.import_module(name)
    p = module.p
    b, look = p.building, []
    centre = p.box()[0] / 2 + p.box()[1] / 2
    local = lambda t: b.local(np.vstack([t.world(q.v) for q in t.parts]))
    shell = np.vstack([local(t) for t in p.new])
    removed = [[float(x) for x in line.split('=')[1].split(',')[:3]] for line in p.map_lines if line.startswith('NoOccluder=')]
    for path, section, q in assets._lines('*.ipl'):
        v = [float(x) for x in q[:7]] if section in ('occl', 'cull') and len(q) >= 7 else None
        if v and section == 'occl' and math.hypot(v[0] - centre[0], v[1] - centre[1]) < math.hypot(v[3], v[4]) / 2 + 20 \
                and not any(math.dist(v[:3], q) < 1 for q in removed):
            look.append('an occluder of the game is here and can hide the room: %s. OSA can remove it with NoOccluder=' % q)
        if v and section == 'cull' and max(abs(v[3]), abs(v[4])) < 200 and abs(v[0] - centre[0]) < abs(v[3]) + abs(v[4]) and abs(v[1] - centre[1]) < abs(v[3]) + abs(v[4]):
            look.append('a special zone of the game is here: %s' % q)
    places = [(t.name, tuple(b.local(t.position).round(2))) for t in p.room]
    look += ['%s stands twice at %s' % x for x in sorted(set(places)) if places.count(x) > 1]
    floor = shell[:, 2].min()
    for t in p.room:
        if t in p.new or t.number not in assets.models():
            continue
        v = local(t)
        if (v.min(0)[:2] < shell.min(0)[:2] - 1).any() or (v.max(0)[:2] > shell.max(0)[:2] + 1).any() or v[:, 2].max() > shell[:, 2].max() + 0.05:
            look.append('%s is outside the walls or above the ceiling' % t.name)
        if v[:, 2].min() < floor - 0.1:
            look.append('%s is %.2f m below the floor' % (t.name, floor - v[:, 2].min()))
        distance = assets.models()[t.number][2] * visible.IDE_FACTOR
        if distance < 60 and np.ptp(v, axis=0).max() > 2:
            look.append('%s is large and only visible from %d m. People can see it appear through an open door or window' % (t.name, distance))
    for t in list(p.changed.values()) + p.new:
        for q in t.parts:
            for point in t.world(dff.effect_points(q)) if len(dff.effect_points(q)) else []:
                h = b.local(point)
                if t in p.new and not (shell.min(0) - 0.3 < h).all() or t in p.new and not (h < shell.max(0) + 0.05).all():
                    look.append('%s has an effect outside the room, at %s' % (t.name, h.round(1)))
    before, after = [np.vstack([q.v for q in t.parts]) for t in (p.original, b)]
    if (abs(before.min(0) - after.min(0)) > 0.02).any() or (abs(before.max(0) - after.max(0)) > 0.02).any():
        look.append('the outside of the building has another size than before')
    print('\n'.join('LOOK: ' + x for x in dict.fromkeys(look)) or 'nothing to look at')


if __name__ == '__main__':
    main(sys.argv[1])
