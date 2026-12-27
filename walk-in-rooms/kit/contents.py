"""What the game and its mods have in a room that we replace: pickups, and scripts that use a point there.
    python kit/contents.py NAME x y     the name of a teleport and its place outside"""
import contextlib
import functools
import glob
import itertools
import json
import math
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assets
import scene

PICKUPS = {0x015F: 'camera', 0x0160: 'camera looks at', 0x0213: 'pickup', 0x032B: 'weapon pickup', 0x02E1: 'money', 0x0517: 'locked property', 0x0518: 'property for sale', 0x0958: 'snapshot',
           0x0959: 'horseshoe', 0x095A: 'oyster', 0x04A6: 'asset money', 0x014B: 'parked car', 0x09E2: 'parked car', 0x009A: 'person', 0x0107: 'object',
           0x029B: 'object', 0x00A5: 'car', 0x0570: 'map icon', 0x04CE: 'map icon', 0x02A7: 'map icon', 0x02A8: 'map icon', 0x00A1: 'puts a person', 0x07FB: 'interior access'}

GROUND = -100.0  # the height in a script that means the ground at this point


def scripts():
    yield 'main.scm', open(glob.glob(assets.GAME + 'data/script/main.scm')[0], 'rb').read()
    b = open(assets.GAME + 'data/script/script.img', 'rb').read()
    for i in range(struct.unpack_from('<I', b, 4)[0]):
        at, size, _, name = struct.unpack_from('<IHH24s', b, 8 + 32 * i)
        yield 'script.img/' + name.split(b'\0')[0].decode('latin1'), b[at * 2048:(at + size) * 2048]
    for path in glob.glob(assets.GAME + '**/*', recursive=True):
        if re.search(r'\.(cs|csa|csi|cm|cleo|qa|s|scm)$', path, re.I) and not path.replace('\\', '/').endswith('script/main.scm') \
                and 'App Recipes Walk-in Rooms' not in path:  # our own people are inside on purpose
            yield os.path.relpath(path, assets.GAME).replace('\\', '/'), open(path, 'rb').read()


def points(b):
    """Every x, y, z of three constant numbers in a script, with the command before them when we can see it."""
    for m in re.finditer(b'(?=\x06....\x06....\x06....)', b, re.S):
        o = m.start()
        x, y, z = (struct.unpack_from('<f', b, o + 1 + 5 * k)[0] for k in range(3))
        if all(math.isfinite(v) and abs(v) < 4000 for v in (x, y, z)):
            yield x, y, z, o


# "variable = decimal number", for a global or a local variable. An element of an array with a fixed place is such a variable too.
_SET = re.compile(rb'(?:\x05\x00\x02|\x07\x00\x03)(..)\x06(....)', re.S)


def assigned_points(b):
    """Every x, y, z that a script puts into variables, one after the other, as races do with their points. The three variables have the
    same distance from each other, because they follow each other or are at the same place of three arrays."""
    last = []
    for m in _SET.finditer(b):
        if last and last[-1][0] != m.start():
            last = []
        last = last[-2:] + [(m.end(), struct.unpack('<H', m[1])[0], struct.unpack('<f', m[2])[0], m.start())]
        if len(last) == 3 and last[1][1] - last[0][1] == last[2][1] - last[1][1] != 0:
            x, y, z = (q[2] for q in last)
            if all(math.isfinite(v) and abs(v) < 4000 for v in (x, y, z)) and abs(x) + abs(y) > 50:
                yield x, y, z, last[0][3]


def command(b, o):
    for back in range(2, 14):
        if o >= back:
            code = struct.unpack_from('<H', b, o - back)[0] & 0x7FFF
            if code in PICKUPS and (back == 2 or b[o - back + 2] in (2, 3, 4, 5, 1)):
                return PICKUPS[code]
    return 'uses a point'


def look(places, reach=25):
    found = {k: [] for k in places}
    for line in assets._lines('*.ipl'):
        path, section, q = line
        if section == 'pick' and len(q) >= 4:
            p = [float(v) for v in q[1:4]]
            for k, c in places.items():
                if math.dist(p, c) < reach:
                    found[k].append(('pickup in ' + os.path.basename(path), q))
    for name, b in scripts():
        for x, y, z, o in points(b):
            for k, c in places.items():
                if math.hypot(x - c[0], y - c[1]) < reach and abs(z - c[2]) < 8:
                    found[k].append((name, command(b, o), round(x, 1), round(y, 1), round(z, 1)))
        for x, y, z, _ in assigned_points(b):
            for k, c in places.items():
                if math.hypot(x - c[0], y - c[1]) < reach and (abs(z - c[2]) < 8 or z <= GROUND):
                    found[k].append((name, 'keeps a point in variables', round(x, 1), round(y, 1), round(z, 1)))
    return found


@functools.lru_cache(1)
def all_points():
    """[script, command, x, y, z] for the whole game. The search takes a while, so the result stays in a file until a script changes."""
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', '_map', 'points.json')
    stamp = max(os.path.getmtime(p) for p in glob.glob(assets.GAME + '**/cleo*', recursive=True) + glob.glob(assets.GAME + 'data/script/*'))
    if os.path.exists(cache):
        saved = json.load(open(cache))
        if saved['stamp'] == stamp:
            return saved['points']
    points_ = [[name, command(b, o), round(x, 2), round(y, 2), round(z, 2)] for name, b in scripts() for x, y, z, o in points(b)]
    temporary = '%s.%d' % (cache, os.getpid())
    try:
        with open(temporary, 'w') as f:
            json.dump({'stamp': stamp, 'points': points_}, f)
        os.replace(temporary, cache)
    except OSError:  # another run reads the file at this moment, and it writes the same
        with contextlib.suppress(OSError):
            os.remove(temporary)
    return points_



@functools.lru_cache(1)
def mission_points():
    """(name of the script, x, y, z) for every point in the missions of main.scm, also those of races. The name is the one that the running script has."""
    name, b = next(scripts())
    header = 0
    for _ in range(2):  # the third part of the header has the list of missions
        header = struct.unpack_from('<i', b, header + 3)[0]
    count = struct.unpack_from('<H', b, header + 16)[0]
    starts = list(struct.unpack_from('<%di' % count, b, header + 24))
    out = []
    for start, end in zip(starts, starts[1:] + [len(b)]):
        mission = b[start:end]
        names = {m[1].split(b'\0')[0].decode('latin1').upper() for m in re.finditer(rb'\xa4\x03\x09([A-Za-z0-9_]{2,7}\0.{0,5})', mission, re.S)}
        out += [(n, x, y, z) for x, y, z, _ in itertools.chain(points(mission), assigned_points(mission)) for n in names]
    return out


def missions_near(spots, reach=30):
    """Name of a mission -> its smallest distance in metres to one of these points (n, 3), for the missions that come so near."""
    out = {}
    for name, x, y, z in mission_points():
        away = min(math.dist((x, y, q[2] if z <= GROUND else z), q) for q in spots)
        if away < reach:
            out[name] = min(away, out.get(name, reach))
    return dict(sorted(out.items(), key=lambda item: item[1]))


if __name__ == '__main__':
    name, x, y = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    lines = [d for d in assets.doors() if d[3] == name]
    inside = [d for d in lines if d[2]]
    print('buildings with the same room:', [tuple(round(v) for v in d[0][:2]) for d in lines if not d[2]])
    outside = [d[0] for d in lines if not d[2]]
    if outside:
        height = min(outside, key=lambda p: math.hypot(p[0] - x, p[1] - y))[2]
    else:  # a building that nobody can enter
        height = min(z for found in scene.ground([(x, y)]).values() for _, z in found) + 1
    spots = {'outside': (x, y, height)}
    if inside:
        spots['in the room'] = inside[0][0]
    for where, items in look(spots).items():
        print(where)
        for item in sorted(set(map(str, items))):
            print('   ', item)
