"""The icons on the map that are always there, from the scripts of the game and of the installed mods, and which of ours are too close."""
import functools
import glob
import math
import os
import re
import struct

import assets

APART = 45  # metres. An icon covers about 40 m of the small map while CJ drives.
NEW_ICON = (0x02A7, 0x02A8, 0x04CE, 0x0570)  # the commands with x, y, z and the number of the icon
SET_NUMBER = 0x0005
# Places that stay on the map. The other icons belong to missions and disappear.
PLACES = {5: 'airfield', 6: 'Ammu-Nation', 7: 'barber', 10: 'Burger Shot', 14: "Cluckin' Bell", 17: 'diner', 18: 'Emmet', 22: 'hospital', 25: 'casino',
          27: 'car mods', 29: 'pizza', 30: 'police', 31: 'property for sale', 32: 'locked property', 35: 'save point', 36: 'school', 39: 'tattoo', 45: 'clothes',
          48: 'disco', 49: 'bar', 50: 'restaurant', 54: 'gym', 55: 'impound', 63: 'Pay n Spray'}


def _number(b, o):
    """(value, offset after it) of an argument. The value of a global variable is ('global', its number)."""
    kind = b[o]
    if kind == 6:
        return struct.unpack_from('<f', b, o + 1)[0], o + 5
    if kind == 4:
        return struct.unpack_from('<b', b, o + 1)[0], o + 2
    if kind == 2:
        return ('global', struct.unpack_from('<H', b, o + 1)[0]), o + 3
    raise ValueError


def _globals(b):
    """The first number that a script gives to each global variable."""
    values = {}
    for m in re.finditer(re.escape(struct.pack('<HB', SET_NUMBER, 2)) + b'(..)\x06(....)', b, re.S):
        values.setdefault(struct.unpack('<H', m[1])[0], struct.unpack('<f', m[2])[0])
    return values


def _icons(b, values):
    """Every icon of a compiled script as (icon, x, y, z). values: the global variables."""
    for code in NEW_ICON:
        for m in re.finditer(re.escape(struct.pack('<H', code)), b):
            o, found = m.end(), []
            try:
                for _ in range(4):
                    v, o = _number(b, o)
                    found.append(values[v[1]] if isinstance(v, tuple) else v)
            except (ValueError, KeyError, IndexError, struct.error):
                continue
            x, y, z, icon = found
            if isinstance(icon, int) and icon in PLACES and all(isinstance(v, float) and abs(v) < 4000 for v in (x, y, z)):
                yield icon, x, y, z


@functools.lru_cache(None)
def of_others():
    """(name, x, y) of each permanent icon of the game and of the mods."""
    game = assets.GAME + 'data/script/main.scm'
    with open(game, 'rb') as f:
        values = _globals(f.read())
    paths = [game] + [f for f in glob.glob(assets.GAME + '**/*', recursive=True)
                                                       if f.lower().endswith(('.cs', '.cm', '.s')) and 'App Recipes Walk-in Rooms' not in f]
    out = {}
    for path in paths:
        with open(path, 'rb') as f:
            for icon, x, y, _ in _icons(f.read(), values):
                out[icon, round(x), round(y)] = ('%s in %s' % (PLACES[icon], os.path.basename(path)), x, y)
    return list(out.values())


def too_close(places):
    """A line for each pair of icons that would overlap. places: the saved places of build.py."""
    ours = [('%s of %s' % (PLACES.get(i[0], 'icon %d' % i[0]), p['name']), i[1], i[2]) for p in places for i in p.get('icons', [])]
    out = []
    for n, a in enumerate(ours):
        for b in ours[n + 1:] + of_others():
            apart = math.hypot(a[1] - b[1], a[2] - b[2])
            if apart < APART:
                out.append('two icons on the map are only %.0f m apart: %s, and %s. They need %d m' % (apart, a[0], b[0], APART))
    return out
