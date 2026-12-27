"""Check the doughnut counters: python kit/test_donuts.py

We read the points at which JFUD puts the vendor, the customer and its cameras from script.img, move them with the numbers of the zone as
OSA does, and compare them with the points that the place files use for the furniture."""
import configparser
import math
import os
import re
import struct
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import assets
import contents
import donuts

failed = 0


def check(ok, what):
    global failed
    print('ok    ' if ok else 'FAILED', what)
    failed += not ok


class Place:
    """A building at a point in the world, turned by some degrees."""

    def __init__(self, name, turn, position):
        a = math.radians(turn)
        self.name, self.position = name, np.array(position, float)
        self.rows = np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))

    def world(self, v):
        return np.atleast_2d(np.asarray(v, float)) @ self.rows + self.position

    def box(self):
        v = self.world([(x, y, z) for x in (-9, 9) for y in (-9, 9) for z in (0, 3)])
        return v.min(0), v.max(0)


def script_points():
    """The vendor with his heading, the distance to the customer, and the two cameras with their targets, in the pizza room."""
    code = dict(contents.scripts())['script.img/junkfud.scm']
    start = code.index(struct.pack('<f', 374.0)) - 6
    numbers = [struct.unpack('<f', m[1])[0] for m in re.finditer(rb'\x05\x00\x02..\x06(....)\x59\x00', code[start:start + 330], re.S)]
    assert len(numbers) == 16, 'JFUD is another version'
    far = re.search(rb'FDPIZA.*?\x02\xb0\x0a\x06....\x05\x00\x02\xb4\x0a\x06(....)', code[690:900], re.S)
    return np.array(numbers[:3]), numbers[3], struct.unpack('<f', far[1])[0], np.array(numbers[4:]).reshape(4, 3)


vendor, heading, distance, cameras = script_points()
check(distance == donuts.CUSTOMER[1] and heading == 180, 'the customer stands %.1f m in front of the vendor' % distance)
for name, turn, look in (('DoughnutsFortCarson', 0, (0, -1)), ('TuffNutDonuts', 0, (1, 0)), ('DoughnutsFortCarson', 37, (0.6, 0.8))):
    p = Place(name, turn, (-140, 1230, 19))
    counter = donuts.Counter(p, (-0.4, 5.0), look, 0.06)
    ini = configparser.ConfigParser(comment_prefixes=(';',))
    ini.optionxform = str
    ini.read_string(counter.ini)
    zone = ini['Zone.' + donuts.ZONES[name]]
    anchor = np.array([float(v) for v in zone['Anchor'].split(',')])
    a = math.radians(float(zone['Rotation']))
    moved = lambda q: anchor[3:] + np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1))) @ (np.asarray(q) - anchor[:3])
    same = lambda local, q: np.allclose(p.world(local)[0], moved(q), atol=0.01)
    label = '%s, building turned by %d: ' % (name, turn)
    check(same(counter.vendor, vendor), label + 'the vendor of the script stands behind our counter')
    check(same(counter.customer, vendor - (0, distance, 0)), label + 'the customer stands before it')
    check(all(same(q, c) for q, c in zip([v for pair in counter.cameras for v in pair], cameras)), label + 'both cameras are where we expect them')
    theirs = donuts.osa_zone()
    check(all(zone[k] == theirs[k] for k in ('Interior', 'Area', 'Shop', 'Virtual', 'Aware')) and zone['Room'] == name, label + 'the settings are those of OSA')

with tempfile.TemporaryDirectory() as folder:
    os.makedirs(folder + '/modloader/OSA')
    for file, change in (('OSAScripts.ini', lambda b: b), ('OSAScripts.asi', lambda b: b.replace(b'DonutsFierro', b'SomethingNew'))):
        with open(assets.GAME + donuts.OSA + file, 'rb') as source, open(folder + '/modloader/OSA/' + file, 'wb') as copy:
            copy.write(change(source.read()))
    try:
        donuts.osa_zone(folder + '/')
        check(False, 'a version of OSA without these names is refused')
    except AssertionError:
        check(True, 'a version of OSA without these names is refused')
print(failed, 'failed')
sys.exit(failed != 0)
