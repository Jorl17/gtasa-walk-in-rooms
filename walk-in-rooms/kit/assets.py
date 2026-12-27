"""Find and read the files of the game as Mod Loader combines them: models, collision, textures and map placements."""
import ctypes
import functools
import glob
import math
import os
import re
import struct

import numpy as np

GAME = os.environ.get('SA_GAME', 'C:/Path/To/Game').rstrip('/') + '/'
if os.name == 'nt':
    # Someone may be playing while we work. Processes that we start get the same low priority.
    ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x40)

OURS = 'App Recipes Walk-in Rooms'  # its files are the result of our work, so we never read them
# The mods that change the map, from the lowest to the highest priority, as in modloader.ini.
LAYERS = ('RoSA Project Evolved', 'OSA/OSA.generated', 'Proper Fixes', 'Proper Fixes + OSA/OSA.generated',
          'Enterable Hidden Interiors Repatched', 'App Recipes Interiors Patch')


LEAST_TILT = 0.05  # the game reads the tilt of a placement only when the x or y of its quaternion is larger than this
FULL_ROTATION = 0x200  # a flag in the area of a placement, with which smaller tilts count too when x and y are both not 0
ROUNDING = 0.0005  # an x or y this small is no tilt that anyone can see
NOT_ZERO = 0.000005  # the smallest x or y that we write into a tilted line. A smaller one can become 0 with the digits of the line
MOST_LETTERS = 19  # of the name of a model or texture file. The game has 24 bytes for it with .dff or .txd and a zero, and skips longer ones
NOT_MODELS = ('player.img', 'cuts.img')  # archives with clothes and with cutscene data


def chunks(b, start, end):
    """Yield (type, start, end, version) of the RenderWare chunks between two offsets."""
    while start + 12 <= end:
        kind, size, version = struct.unpack_from('<III', b, start)
        if kind == 0 and size == 0:
            return
        yield kind, start + 12, min(start + 12 + size, end), version
        start += 12 + size


def mods():
    """The folders of all mods except ours, from the lowest to the highest priority."""
    with open(GAME + 'modloader/modloader.ini', encoding='latin1') as f:
        given = {name.strip().lower(): int(n) for name, n in re.findall(r'^([^;\[\n=]+?)[ \t]*=[ \t]*(\d+)[ \t]*$', f.read(), re.M)}
    names = [n for n in os.listdir(GAME + 'modloader') if os.path.isdir(GAME + 'modloader/' + n) and n != OURS and n[0] != '.']
    return [GAME + 'modloader/' + n for n in sorted(names, key=lambda n: (given.get(n.lower(), 50), n.lower())) if given.get(n.lower(), 50) > 0]


class Files:
    """An index of every .dff, .txd, .col and .ipl of the game, with the file that the game loads for each name:

    1. A file in a folder of a mod is stronger than every archive. Among several, the mod with the highest priority counts. A folder can
       have the name of an archive, like gta3.img.
    2. An archive of a mod with the name of an archive of the game replaces that one completely, also what is only in the replaced one.
    3. When several archives have the same name inside, the first one counts: gta3.img, gta_int.img, and then the archives that mods add.

    mods=False: the game without mods."""

    ARCHIVES = ('gta3.img', 'gta_int.img', 'cutscene.img')

    def __init__(self, mods=True):
        self.found, archives = {}, {name: GAME + ('anim/' if name == 'cutscene.img' and not os.path.exists(GAME + 'models/' + name) else 'models/') + name for name in self.ARCHIVES}
        loose = {}
        for path in glob.glob(GAME + 'models/coll/*.col'):
            loose[os.path.basename(path).lower()] = path
        for folder in globals()['mods']() if mods else ():
            for root, _, names in os.walk(folder):
                for name in names:
                    if name.lower().endswith('.img') and name.lower() not in NOT_MODELS:
                        archives[name.lower()] = os.path.join(root, name)
                    elif name.lower().endswith(('.dff', '.txd', '.col')):
                        loose[name.lower()] = os.path.join(root, name)
        for path in archives.values():
            if os.path.exists(path):
                self._archive(path)
        for name, path in loose.items():
            self.found[name] = (path, 0, os.path.getsize(path))

    def _archive(self, path):
        with open(path, 'rb') as f:
            if f.read(4) != b'VER2':
                return
            count = struct.unpack('<I', f.read(4))[0]
            table = f.read(32 * count)
        for i in range(count):
            offset, a, b, name = struct.unpack_from('<IHH24s', table, 32 * i)
            self.found.setdefault(name.split(b'\0')[0].decode('latin1').lower(), (path, offset * 2048, (a or b) * 2048))

    def get(self, name):
        path, offset, size = self.found[name.lower()]
        with open(path, 'rb') as f:
            f.seek(offset)
            return f.read(size)

    def where(self, name):
        return self.found.get(name.lower(), (None,))[0]


@functools.lru_cache(None)
def files():
    return Files()


def _lines(pattern):
    """The text map files, with the file of the highest layer for each name."""
    chosen = {}
    for path in glob.glob(GAME + 'data/maps/**/' + pattern, recursive=True):
        chosen[os.path.basename(path).lower()] = path
    for layer in LAYERS:
        for path in glob.glob(GAME + 'modloader/' + layer + '/**/' + pattern, recursive=True):
            chosen[os.path.basename(path).lower()] = path
    for path in chosen.values():
        section = None
        for line in open(path, encoding='latin1'):
            line = line.split('#')[0].strip()
            if line and ',' not in line:
                section = line.lower()
            elif line:
                yield path, section, [x.strip() for x in line.split(',')]


@functools.lru_cache(None)
def models():
    """Model number -> (model, texture archive, draw distance, flags, file)."""
    out = {}
    for path, section, q in _lines('*.ide'):
        if section in ('objs', 'tobj') and q[0].isdigit() and len(q) >= 5:
            numbers = [x for x in q[3:]]
            out[int(q[0])] = (q[1].lower(), q[2].lower(), float(numbers[0]), int(q[4]) if q[4].lstrip('-').isdigit() else 0, os.path.basename(path))
        elif section == 'anim' and q[0].isdigit() and len(q) >= 6:  # with the name of the animation before the distance
            out[int(q[0])] = (q[1].lower(), q[2].lower(), float(q[4]), int(q[5]), os.path.basename(path))
    return out


@functools.lru_cache(None)
def animated():
    """The names of the models with moving parts, for example a building with a turning sign on its roof."""
    return {q[1].lower() for _, section, q in _lines('*.ide') if section == 'anim' and len(q) >= 6}


@functools.lru_cache(None)
def parents():
    """Texture archive -> the archive that has the rest of its textures."""
    return {q[0].lower(): q[1].lower() for _, section, q in _lines('*.ide') if section == 'txdp' and len(q) >= 2}


@functools.lru_cache(None)
def placements():
    """Every placed object: (number, area, position, quaternion as the game shows it (see shown), map file)."""
    out = []
    for path, section, q in _lines('*.ipl'):
        if section == 'inst' and len(q) >= 11:
            v = list(map(float, q[3:10]))
            out.append((int(q[0]), int(q[2]) & 255, v[:3], shown(v[3:], int(q[2])), os.path.basename(path).lower()))
    for name in files().found:
        if name.endswith('.ipl'):
            b = files().get(name)
            if b[:4] != b'bnry':
                continue
            count, offset = struct.unpack_from('<I', b, 4)[0], struct.unpack_from('<I', b, 0x1C)[0]
            for i in range(count):
                v = struct.unpack_from('<7fiii', b, offset + 40 * i)
                out.append((v[7], v[8] & 255, list(v[:3]), shown(v[3:7], v[8]), name))
    return out


def shown(quaternion, area=0):
    """The quaternion of a placement as the game shows it (CFileLoader::LoadObjectInstance). When x and y are both small, the game reads only
    the heading around the vertical axis, from w and the sign of z, and the thing stands upright.

    area: the whole number of the area in the map file, with its flags."""
    x, y, z, w = quaternion
    if abs(x) > LEAST_TILT or abs(y) > LEAST_TILT or area & FULL_ROTATION and x != 0 and y != 0:
        return list(quaternion)
    half = math.acos(max(-1.0, min(1.0, w)))
    return [0.0, 0.0, math.sin(-half if z < 0 else half), math.cos(half)]


def placement_line(number, name, position, quaternion):
    """A line of our own for a map file. A thing with a small tilt, as in a building that leans with its hill, needs the flag FULL_ROTATION,
    and then x and y must both be other than 0."""
    x, y, z, w = quaternion
    area = 0
    if ROUNDING < max(abs(x), abs(y)) <= LEAST_TILT:
        area, (x, y) = FULL_ROTATION, (v if abs(v) > NOT_ZERO else NOT_ZERO for v in (x, y))
    return '%d, %s, %d, %.4f, %.4f, %.4f, %.8f, %.8f, %.8f, %.8f, -1' % ((number, name, area) + tuple(position) + (x, y, z, w))


def check_tilt(lines):
    """Fail on a placement line of ours with a tilt that the game does not show, because we would check and draw the thing tilted."""
    for line in lines:
        q = line.split(',')
        rotation = [float(v) for v in q[6:10]]
        if max(abs(rotation[0]), abs(rotation[1])) > ROUNDING:
            assert shown(rotation, int(q[2])) == rotation, 'the game stands this upright, although the line has a tilt: ' + line


def doors():
    """Every ENEX line: (position, exit position, area, name, time on, time off, file)."""
    out = []
    for path, section, q in _lines('*.ipl'):
        if section == 'enex' and len(q) >= 14:
            out.append((tuple(map(float, q[:3])), tuple(map(float, q[7:10])), int(q[11]), q[13].strip('"').upper(), q[-2], q[-1], os.path.basename(path)))
    return out


def matrix(quaternion):
    """Rotation of a placement as three rows: world = local @ rows + position. The files have the inverse rotation."""
    x, y, z, w = quaternion
    x, y, z = -x, -y, -z
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)],
                     [2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)],
                     [2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)]])


def quaternion_z(degrees):
    """The quaternion in the files for a rotation around the vertical axis, counter-clockwise from above."""
    a = math.radians(degrees) / 2
    return 0.0, 0.0, -math.sin(a), math.cos(a)


def near(x, y, radius, area=0):
    out = []
    for number, a, p, q, name in placements():
        if a == area and math.hypot(p[0] - x, p[1] - y) < radius and number in models():
            out.append((number, p, q, name))
    return out
