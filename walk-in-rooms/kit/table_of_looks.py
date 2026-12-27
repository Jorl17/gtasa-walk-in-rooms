"""Write looks.json: the main texture of the walls, the ceiling and the floor of every finished place, for the comparison in alike.py.

    python table_of_looks.py"""
import collections
import json
import os

import numpy as np

import dff

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(HERE, 'looks.json')


def main_textures(parts):
    """(walls, ceiling, floor) from [(names of the textures, area, upward part of the direction)] for each mesh. A name is '' when there is
    less than 6 square metres of it."""
    found = [collections.Counter(), collections.Counter(), collections.Counter()]
    for names, size, up in parts:
        for name in np.unique(names):
            k = names == name
            for n, side in enumerate((np.abs(up) < 0.1, up < -0.6, up > 0.95)):
                found[n][str(name)] += float(size[k & side].sum())
    return [c.most_common(1)[0][0] if c and c.most_common(1)[0][1] > 6 else '' for c in found]


if __name__ == '__main__':
    out = {}
    for name in [l.strip() for l in open(os.path.join(HERE, '..', 'finished.txt')) if l.strip() and l[0] != '#']:
        folder = os.path.join(HERE, '..', 'out', name)
        place, rows = json.load(open(folder + '/place.json')), []
        for model in place['new']:
            if model in place['replace'] or not os.path.exists('%s/%s.dff' % (folder, model)):
                continue
            for part in dff.read(open('%s/%s.dff' % (folder, model), 'rb').read()):
                if len(part.t):
                    tri = part.v[part.t]
                    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
                    size = np.linalg.norm(cross, axis=1)
                    rows.append((np.array([m['texture'].lower() for m in part.materials])[np.asarray(part.mat)], size / 2, cross[:, 2] / np.maximum(size, 1e-9)))
        out[name] = [round(place['space'][0]), round(place['space'][1]), *main_textures(rows)]
    json.dump(out, open(TARGET, 'w'), indent=0)
    print(len(out), 'places')
