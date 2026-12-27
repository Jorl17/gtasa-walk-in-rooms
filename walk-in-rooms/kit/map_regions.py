"""An option of build.py that is off: placements as map files that the game loads only near CJ.   python build.py <mod folder> --streamed

The game has room for 32,767 buildings. Our .ipl file is always loaded, with about 11 buildings for each place, so the room is used up at
about 750 places. The game also has map files that it loads while CJ is within about 160 m of the things in them, with the name of the .ipl
file and _stream0, _stream1 and so on. With --streamed, the furniture goes there, one file for each part of the map (region_of).

These stay in the .ipl file, because they are visible from farther away than the game loads such a file, or must always be there:
- windows, walls and everything else in the groups ALWAYS and SHELL (visible.Group), or a hole would be in the wall
- doors and other things that move
- places with a dark pane for far away, whose lines refer to each other

THE TEST THAT IS MISSING. The game gives each streamed map file a number, in the order in which it finds them. A saved game has a list of
these numbers with the files that a mission has switched on or off, for example the roadblocks between the cities and the farm of The Truth.
If Mod Loader puts our files before those, the numbers in every older save mean other files. Only the game can show the order:
1. Copy the folder with the saved games. Install a package made with --streamed.
2. Load a save, walk through a room in Angel Pine, drive more than 1 km away and come back. The furniture must be there before one can see it
   through the windows, and it must still be there after coming back.
3. Save the game to a free slot, without playing a mission.
4. python kit/map_regions.py <older save> <new save>
   It compares the lists of both files. When they are the same, the option can be switched on."""
import collections
import re
import struct
import sys

from visible import Group

PARTS = 7          # the map has 7 x 7 parts of about 860 m. Each is at most one file.
HALF_MAP = 3000.0  # metres
MOST_FILES = 255   # streamed map files of the game and all mods. The game has 256 places and does not use the first one.
STREAMED = (Group.SMALL, Group.INSIDE)  # the add-on shows them only within 45 or 80 m of an opening
LIST_IN_SAVE = 21  # the block of a saved game with the list of map files


def region_of(x, y):
    column, row = (min(PARTS - 1, max(0, int((v + HALF_MAP) / (2 * HALF_MAP) * PARTS))) for v in (x, y))
    return row * PARTS + column


def _place(line):
    """(number, x, y, z) of a line of a map file, as in the things for the room add-on."""
    q = line.split(',')
    return (int(q[0]), *(round(float(v), 2) for v in q[3:6]))


def split(places, movable):
    """Take the lines that can be streamed out of the places. Return region -> lines. movable: names of models that are not buildings."""
    regions = collections.defaultdict(list)
    for p in places:
        if p.get('far'):
            continue
        groups = {(t[0], *(round(v, 2) for v in t[1:4])): t[4] for things in [p['things']] + [q['things'] for q in p.get('parts', [])] for t in things}
        near = [line for line in p['ipl'] if groups.get(_place(line)) in STREAMED and line.split(',')[1].strip().lower() not in movable]
        p['ipl'] = [line for line in p['ipl'] if line not in near]
        # The whole place is in one region, also when it stands on the border.
        regions[region_of(*p['space'][:2])] += near
    return {r: lines for r, lines in sorted(regions.items()) if lines}


def write(lines):
    """The bytes of a streamed map file."""
    header = 4 + 18 * 4
    out = b'bnry' + struct.pack('<18I', len(lines), 0, 0, 0, 0, 0, header, 0, 0, 0, 0, 0, 0, 0, header + 40 * len(lines), 0, 0, 0)
    for line in lines:
        q = [v.strip() for v in line.split(',')]
        assert len(q) == 11 and q[10] == '-1', 'a streamed thing cannot have another one for far away: ' + line
        out += struct.pack('<7f3i', *map(float, q[3:10]), int(q[0]), int(q[2]), -1)
    return out


def read(b):
    """(number, area, position, rotation) of each thing in a streamed map file."""
    count, offset = struct.unpack_from('<I', b, 4)[0], struct.unpack_from('<I', b, 0x1C)[0]
    assert b[:4] == b'bnry' and len(b) == offset + 40 * count, 'this is not a map file of ours'
    values = [struct.unpack_from('<7f3i', b, offset + 40 * i) for i in range(count)]
    return [(v[7], v[8], v[:3], v[3:7]) for v in values]


def write_files(folder, regions, files):
    """files: assets.Files. The names go on from 0, because the game looks for them in that way."""
    there = sum(name.endswith('.ipl') for name in files.found)
    assert there + len(regions) <= MOST_FILES, 'the game has room for %d streamed map files, there are %d, and we have %d' % (MOST_FILES, there, len(regions))
    for i, lines in enumerate(regions.values()):
        with open('%s/ar_rooms_stream%d.ipl' % (folder, i), 'wb') as f:
            f.write(write(lines))


def switched_on(path):
    """The numbers of the map files that are on in a saved game."""
    with open(path, 'rb') as f:
        b = f.read()
    blocks = [m.end() for m in re.finditer(b'BLOCK', b)]
    count = struct.unpack_from('<I', b, blocks[LIST_IN_SAVE])[0]
    assert count == 256, 'this is not a saved game that we can read'
    return [i for i in range(1, count) if b[blocks[LIST_IN_SAVE] + 3 + i]]


if __name__ == '__main__':
    old, new = (switched_on(path) for path in sys.argv[1:3])
    print('switched on in the older save:', old)
    print('switched on in the new save:  ', new)
    print('The lists are the same.' if old == new else 'THE LISTS ARE DIFFERENT. Do not use --streamed.')
    sys.exit(old != new)
