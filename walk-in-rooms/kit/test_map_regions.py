"""Tests of map_regions.py.   python kit/test_map_regions.py <package> <the same package made with --streamed>"""
import collections
import glob
import os
import struct
import sys

import assets
import map_regions
import model_numbers

failed = []


def check(ok, what):
    print('ok    ' if ok else 'FAILED', what)
    failed.extend([] if ok else [what])


def lines_of(package):
    with open(package + '/data/maps/ar_rooms.ipl', encoding='latin1') as f:
        text = f.read().split('\ncull')[0]
    return [line for line in text.split('\n') if ',' in line]


def row(number, area, position, rotation):
    return number, area, tuple(round(v, 3) for v in position), tuple(round(v, 5) for v in rotation)


def of_line(line):
    q = line.split(',')
    return row(int(q[0]), int(q[2]), map(float, q[3:6]), map(float, q[6:10]))


# The game's own files have the same form.
files = assets.files()
name = next(n for n in sorted(files.found) if n.endswith('_stream0.ipl'))
theirs = files.get(name)
count, offset = struct.unpack_from('<I', theirs, 4)[0], struct.unpack_from('<I', theirs, 0x1C)[0]
ours = map_regions.write(['%d, x, %d, %r, %r, %r, %r, %r, %r, %r, -1' % (v[7], v[8], *v[:7]) for v in (struct.unpack_from('<7f3i', theirs, offset + 40 * i) for i in range(count))])
same = all(ours[offset + 40 * i:offset + 40 * i + 36] == theirs[offset + 40 * i:offset + 40 * i + 36] for i in range(count))
check(offset == struct.unpack_from('<I', ours, 0x1C)[0] and same, '%s of the game, read and written by us, has the same %d things' % (name, count))

if len(sys.argv) > 2:
    plain, streamed = sys.argv[1:3]
    paths = glob.glob(streamed + '/models/gta3.img/ar_rooms_stream*.ipl')
    in_files = [map_regions.read(open(p, 'rb').read()) for p in paths]
    all_lines, left = lines_of(plain), lines_of(streamed)
    moved = [row(*t) for things in in_files for t in things]
    # Rounding can differ by one step between text and 32 bit, so we compare with a little room.
    before, after = sorted(map(of_line, all_lines)), sorted([of_line(line) for line in left] + moved)
    near = lambda a, b: a[:2] == b[:2] and all(abs(x - y) < 0.002 for p, q in zip(a[2:], b[2:]) for x, y in zip(p, q))
    check(len(before) == len(after) and all(map(near, before, after)), 'all %d things are still there once, %d of them in %d streamed files' % (len(before), len(moved), len(paths)))
    check(sorted(os.path.basename(p) for p in paths) == sorted('ar_rooms_stream%d.ipl' % i for i in range(len(paths))), 'the files have the numbers from 0')
    check(all(len({map_regions.region_of(*t[2][:2]) for t in things}) <= 4 for things in in_files), 'each file has things of one part of the map')
    with open(streamed + '/AppRecipes.WalkInRooms.ini', encoding='latin1') as f:
        things = [(int(q[0]), [float(v) for v in q[1:4]], int(q[4])) for q in (line[6:].split(',') for line in f if line.startswith('Thing='))]
    kinds = collections.Counter(next((g for n, at, g in things if n == t[0] and all(abs(a - b) < 0.01 for a, b in zip(at, t[2]))), None) for t in moved)
    check(set(kinds) <= set(map_regions.STREAMED), 'no window, wall or door is in them: %s' % dict(kinds))
    others = [os.path.relpath(p, plain) for p in glob.glob(plain + '/**/*.*', recursive=True) if os.path.isfile(p) and not p.endswith('ar_rooms.ipl')]
    check(all(open(plain + '/' + p, 'rb').read() == open(streamed + '/' + p, 'rb').read() for p in others), 'the other %d files are the same' % len(others))
    check(model_numbers.prove(streamed) > 0, 'every model number is known')
print('%d failed' % len(failed))
sys.exit(bool(failed))
