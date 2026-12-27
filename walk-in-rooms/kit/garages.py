"""Checks that a room is not in a garage of the game (Pay 'n' Spray, garages of missions, where the player keeps his cars), nor in a building
of the story."""
import functools
import glob
import math
import re

import assets

NEAR = 2.0  # metres between the room and the garage
STORY = {"Toreno's ranch": (-688, 938, 60)}  # what it is: the middle and the radius in metres


@functools.lru_cache(None)
def garages():
    """[(name, lowest x, highest x, lowest y, highest y)] from the map files of the game and of all mods."""
    out = {}
    for path in glob.glob(assets.GAME + 'data/maps/**/*.ipl', recursive=True) + glob.glob(assets.GAME + 'modloader/**/*.ipl', recursive=True):
        for section in re.findall(r'(?ms)^grge\s*$(.*?)^end', open(path, encoding='latin1').read()):
            for line in section.splitlines():
                q = [v.strip() for v in line.split('#')[0].split(',')]
                if len(q) > 10:
                    v = [float(n) for n in q[:8]]
                    x, y = (v[0], v[3], v[5]), (v[1], v[4], v[6])
                    out[q[10]] = q[10], min(x), max(x), min(y), max(y)
    return list(out.values())


def check(place):
    low, high = place.box(NEAR)
    x, y = (low[:2] + high[:2]) / 2
    out = ['garage: the room is in or beside the garage %s of the game. Leave it as it is, and take another building' % name
           for name, x0, x1, y0, y1 in garages() if x0 < high[0] and x1 > low[0] and y0 < high[1] and y1 > low[1]]
    return out + ['story: this is %s. It belongs to the story, take another building' % what
                  for what, (x1, y1, radius) in STORY.items() if math.hypot(x - x1, y - y1) < radius]
