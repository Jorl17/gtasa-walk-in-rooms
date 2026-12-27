"""Show how the open buildings are spread over the map, and which doors are far from all of them.

python spread.py [number of doors]  prints the doors with a yellow marker, the loneliest first, and draws out/_map/spread.png."""
import contextlib
import glob
import json
import math
import re
import sys

from PIL import Image, ImageDraw

GAME = 'C:/Path/To/Game/modloader/OSA/OSAScripts.ini'
DOORS = 'C:/Path/To/Builds/_AppRecipes/WALK-IN DOORS.md'


def ours():
    """The places of our kit, with those that are being built. A saved place has the middle of its room. The point in the place file of
    another one can be the origin of a large building, far from its door."""
    found = {}
    for path in glob.glob('places/*.py'):
        m = re.search(r"Place\('(\w+)', *'[^']+', *\((-?[\d.]+), *(-?[\d.]+)", open(path, encoding='utf-8').read())
        if m:
            found[m.group(1)] = float(m.group(2)), float(m.group(3))
            with contextlib.suppress(OSError, ValueError, KeyError), open('out/%s/place.json' % m.group(1)) as f:
                found[m.group(1)] = tuple(json.load(f)['space'][:2])
    return found


def theirs():
    """The rooms that Open San Andreas has in the street."""
    found, name = {}, None
    for line in open(GAME, encoding='utf-8', errors='replace'):
        m = re.match(r'\[(?:Zone|Indoor)\.(\w+)', line)
        if line.startswith('['):
            name = m and m.group(1)
        m = re.match(r'Box=(.+)', line)
        if name and m:
            q = [float(v) for v in re.findall(r'-?[\d.]+', m.group(1))]
            if len(q) >= 5 and abs(q[2]) < 500:
                found.setdefault(name, ((q[0] + q[3]) / 2, (q[1] + q[4]) / 2))
    return found


def doors():
    region = None
    for line in open(DOORS, encoding='utf-8'):
        if line.startswith('## '):
            region = line[3:].split(' (')[0].strip()
        m = re.match(r'- \[ \] (\w*) at (-?[\d.]+), (-?[\d.]+)', line)
        if m:
            yield region, m.group(1), float(m.group(2)), float(m.group(3))


if __name__ == '__main__':
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    a, b = ours(), theirs()
    points = {**b, **a}
    rows = []
    for region, name, x, y in doors():
        d, near = min((math.hypot(x - px, y - py), n) for n, (px, py) in points.items())
        rows.append((d, region, name, x, y, near))
    print(len(a), 'of ours,', len(b), 'of Open San Andreas')
    for d, region, name, x, y, near in sorted(rows, reverse=True)[:count]:
        print('%5.0f m  %-28s %-8s %8.1f %8.1f   nearest: %s' % (d, region[:28], name, x, y, near))
    size = 1200
    at = lambda x, y: ((x + 3000) / 6000 * size, (3000 - y) / 6000 * size)
    picture = Image.new('RGB', (size, size), (34, 40, 46))
    draw = ImageDraw.Draw(picture)
    for _, _, name, x, y, _ in rows:
        u, v = at(x, y)
        draw.ellipse((u - 2, v - 2, u + 2, v + 2), fill=(120, 120, 120))
    for group, colour in ((b, (90, 160, 255)), (a, (255, 200, 60))):
        for x, y in group.values():
            u, v = at(x, y)
            draw.ellipse((u - 5, v - 5, u + 5, v + 5), fill=colour)
    picture.save('out/_map/spread.png')
