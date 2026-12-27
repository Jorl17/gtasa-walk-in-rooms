"""The places and homes within a radius of a point.   python near.py <settings> <x> <y> <radius>"""
import math
import re
import sys

from census import sections

s = sections(sys.argv[1])
cx, cy, radius = map(float, sys.argv[2:5])
for k, v in s.items():
    if not re.fullmatch(r'(Place|Home)\d+', k):
        continue
    d = dict(v)
    x, y = map(float, (d.get('Room') or d['Centre']).split(',')[:2])
    dist = math.hypot(x - cx, y - cy)
    if dist < radius:
        g = [key for key in d if re.fullmatch(r'Guest\d+', key)]
        p = [key for key in d if re.fullmatch(r'Person\d+', key)]
        print('%-8s %-28s %5.0f m  guests %d staff %s ways %d shop %d persons %d' % (k, d['Name'], dist, len(g), d.get('Staff', '-'),
              sum(key.startswith('GuestWay') for key in d), 'Shop' in d, len(p)))
