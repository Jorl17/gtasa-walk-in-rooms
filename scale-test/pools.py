"""How many buildings and dummies the game has at the same time: those of the text map files, which are always there, and those of the
streamed map files around CJ.   python pools.py <package>"""
import collections, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'walk-in-rooms', 'kit'))
import numpy as np
import assets, visible

AROUND = 350  # metres. The game unloads a streamed map file when CJ is this far from the box around its things. It loads it at 160 m.
LIMIT = 32767  # of Open Limit Adjuster, for each of the two lists
moves, models = visible.movable(), assets.models()
kind = lambda n: 'dummies' if models.get(n, ('',))[0] in moves else 'buildings'
always, files, streamed = collections.Counter(), collections.Counter(), collections.defaultdict(list)
for number, area, at, _, name in assets.placements():
    if '_stream' in name: streamed[name].append((kind(number), at))
    else: always[kind(number)] += 1; files[name] += 1
boxes = []
for name, things in streamed.items():
    p = np.array([at[:2] for _, at in things])
    boxes.append((p.min(0) - AROUND, p.max(0) + AROUND, collections.Counter(k for k, _ in things)))
most = {'buildings': (0, 0), 'dummies': (0, 0)}
for x in range(-3000, 3001, 50):
    for y in range(-3000, 3001, 50):
        here = collections.Counter()
        for low, high, c in boxes:
            if low[0] < x < high[0] and low[1] < y < high[1]: here += c
        for k in most: most[k] = max(most[k], (here[k], (x, y)), key=lambda q: q[0])
own = {int(l.split(',')[0]): l.split(',')[1].strip().lower() for l in open(sys.argv[1] + '/data/maps/ar_rooms.ide') if ',' in l}
lines = [int(l.split(',')[0]) for l in open(sys.argv[1] + '/data/maps/ar_rooms.ipl') if l.count(',') >= 10 and '.' not in l.split(',')[0]]
places = open(sys.argv[1] + '/AppRecipes.WalkInRooms.ini').read().count('Opening=') and len([l for l in open(assets.os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'walk-in-rooms', 'finished.txt')) if l.strip() and l[0] != '#'])
mine = collections.Counter('dummies' if (own.get(n) or models.get(n, ('',))[0]) in moves or own.get(n, '').startswith('ar_door') else 'buildings' for n in lines)
print('streamed files', len(streamed), 'largest text files', files.most_common(3))
for k in most:
    each = mine[k] / places
    free = LIMIT - always[k] - most[k][0]
    print('%-9s always %d, most streamed at one point %d %s, free %d. Ours: %d = %.1f in a place, so the limit is at %d places' % (k, always[k], *most[k], free, mine[k], each, free / each))
