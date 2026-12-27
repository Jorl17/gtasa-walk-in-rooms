"""Music from a thing in a room, played by the add-on in room-life. A place without a call of add() has no music, which is the
normal case. Use it where people expected music in 1992: a radio on a counter, the player of a record shop, a television at home."""
import math
import os
import re

import numpy as np

import checks
import film
import life
import moving

# The numbers of Live Traffic Radio, which plays the stations.
STATIONS = {'Playback FM': 1, 'K-Rose': 2, 'K-DST': 3, 'Bounce FM': 4, 'SF-UR': 5, 'Radio Los Santos': 6, 'Radio X': 7, 'CSR 103.9': 8,
            'K-Jah West': 9, 'Master Sounds 98.3': 10, 'WCTR': 11}
THINGS = ('radio', 'stereo', 'record player', 'jukebox', 'television', 'headphones')  # the words in "switch off the ..."
MACHINES = {'saw': (36, 1, 0.75)}  # sounds of the game that repeat: bank, number, and speed, where less than 1 is lower
MOST_DOORS = 4
OPENED_BY_CJ = 1.4  # metres from CJ to the thing, as in music.c


def add(place, thing, point, station, hours=(8, 20), volume=0.5, reach=14.0, speakers=(), doors=None):
    """thing: one of THINGS. point: a local point at its front. hours: it starts and stops by itself, and CJ can switch it at any time.
    (7, 12, 13, 17) is with a break. The same two hours mean never by itself. volume: 0 to 1, where 1 is as loud as the radio of a car that
    CJ drives. reach: how far away it is silent, in metres. speakers: local points of loudspeakers, when the music does not come from the thing itself. All of them
    are one sound in the middle between them. Only CJ hears 'headphones', while he stands before them, and other music is quiet then.
    doors: the doors to the street, when the kit does not find them, and a local point on the floor for a doorway without a door."""
    assert thing in THINGS and station in STATIONS, 'use a thing of THINGS and a station of STATIONS'
    _check_numbers(volume, reach, hours)
    at = [float(v) for v in place.world(point)[0]]
    sound = [float(v) for v in place.world(speakers).mean(0)] if len(speakers) else at
    place.music.append({'thing': thing, 'point': at, 'sound': sound, 'station': station, 'hours': list(hours),
                        'volume': volume, 'reach': reach, 'doors': doors})


def machine(place, kind, point, hours, volume=0.5, reach=22.0, doors=None):
    """The sound of a machine, one of MACHINES, during its working hours. CJ cannot switch it. The rest is as for add()."""
    assert kind in MACHINES, 'use a machine of MACHINES'
    _check_numbers(volume, reach, hours)
    at = [float(v) for v in place.world(point)[0]]
    place.music.append({'thing': kind, 'point': at, 'sound': at, 'sample': list(MACHINES[kind]), 'hours': list(hours), 'volume': volume, 'reach': reach,
                        'doors': doors})


def _check_numbers(volume, reach, hours):
    assert 0 < volume <= 1 and 3 <= reach <= 40 and len(hours) in (2, 4, 6) and all(0 <= h <= 24 for h in hours)


def street_doors(place):
    """(model, hinge, direction when closed) of each door to the street: a door model that stands in an opening of the outer wall."""
    out = []
    for t in place.things():
        if 'door' not in t.name or t is place.building:
            continue
        for o in place.openings:
            low, high = np.asarray(o['low'], float), np.asarray(o['high'], float)
            q = (t.position - o['origin']) @ o['rows'].T
            if (q[:2] > low[:2] - 0.3).all() and (q[:2] < high[:2] + 0.3).all() and abs(q[2] - low[2]) < 0.3:
                out.append((t.number, t.position, math.degrees(math.atan2(t.rows[0, 1], t.rows[0, 0]))))
                break
    return out


def _doors(place, music):
    """The doors that were given, or those that the kit finds. A point is a doorway without a door."""
    if not music['doors']:
        return street_doors(place)
    return [(d.number, d.position, math.degrees(math.atan2(d.rows[0, 1], d.rows[0, 0]))) if hasattr(d, 'rows') else (0, place.world(d)[0], 0.0) for d in music['doors']]


def table():
    """The rows of the table of stations in BRIEF.md: (place, town, thing, station, hours)."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'BRIEF.md'), encoding='utf-8') as f:
        rows = [[c.strip() for c in line.strip('|\n ').split('|')] for line in f if line.startswith('| ')]
    out = []
    for name, town, thing, station, hours in (r for r in rows if len(r) == 5 and r[3] in STATIONS):
        out.append((name, town, thing, station, [0, 0] if hours == 'by hand' else [float(h) for h in re.findall(r'[\d.]+', hours)]))
    return out


def _against_table(place):
    """Calls that differ from the table of stations, and neighbours with the same station."""
    rows, out = table(), []
    ours = [r for r in rows if r[0] == place.name]
    for m in (m for m in place.music if 'station' in m):
        if not any(r[2] == m['thing'] for r in ours):
            print('note: the %s is not in the table of stations in BRIEF.md yet' % m['thing'])
        elif not any(r[2:] == (m['thing'], m['station'], [float(h) for h in m['hours']]) for r in ours):
            out.append('music: the %s plays %s at %s, and the table in BRIEF.md has %s' % (
                m['thing'], m['station'], m['hours'], ' or '.join('%s at %s' % r[3:] for r in ours if r[2] == m['thing'])))
    for r in (r for r in ours if r[2] != 'headphones'):
        out += ['music: %s in the same town plays %s as well' % (q[0], r[3]) for q in rows if q[1] == r[1] and q[0] != r[0] and q[3] == r[3] and q[2] != 'headphones']
    return out


def check(place):
    """Problems of the music in this place."""
    out = _against_table(place)
    if place.music and re.search(r'^Audio=', place.ini, re.M):
        out.append('music: remove Audio= from [Indoor.]. It can be music as well, and then two songs play at the same time')
    for m in place.music:
        name, at = 'music: the ' + m['thing'], np.array(m['point'])
        x, y, degrees, wide, deep, low, high = place.space()
        a, d = math.radians(degrees), at[:2] - (x, y)
        if abs(d @ (math.cos(a), math.sin(a))) > wide or abs(d @ (-math.sin(a), math.cos(a))) > deep or not low < at[2] < high:
            out.append('%s at %s is not in the room' % (name, at.round(1).tolist()))
            continue
        near = min(np.abs(np.vstack([t.world(p.v) for p in t.parts]) - at).max(1).min() for t in place.room if t.parts)
        if near > 0.35:
            out.append('%s: nothing is visible at %s' % (name, at.round(1).tolist()))
        space = checks.Space([t for t in place.things() if t not in place.doors + place.swapped], at - 2.5, at + 2.5)
        spots = np.argwhere(space.stand) * checks.CELL + space.low
        if 'sample' not in m and (not len(spots) or (np.linalg.norm((spots - at)[:, :2], axis=1) > OPENED_BY_CJ - 0.1).all()):
            print('note: CJ cannot come close enough to the %s to switch it' % m['thing'])
        doors = _doors(place, m)
        if not doors:
            out.append('%s: no door to the street, so nobody hears it outside. Give doors=' % name)
        if len(doors) > MOST_DOORS:
            out.append('%s: more than %d doors to the street' % (name, MOST_DOORS))
    return out


def saved(place):
    """What Place.save writes to place.json for build.py."""
    out = []
    for m in place.music:
        out.append(dict(m, doors=[[int(n), *map(float, at), float(turn)] for n, at, turn in _doors(place, m)], room=place.space()))
    return out + getattr(place, 'films', [])  # films and things that turn are in the same list


def settings(places):
    """The sections of AppRecipes.RoomLife.ini. places: the contents of the place.json files."""
    life.check_add_on()
    out, n = '', 0
    for p in places:
        for m in (m for m in p.get('music', []) if 'thing' in m):
            n += 1
            out += '[Music%d]\nName=%s\nThing=%s\nPoint=%.3f, %.3f, %.3f\n' % (n, p['name'], m['thing'], *m['point'])
            if m['sound'] != m['point']:
                out += 'Sound=%.3f, %.3f, %.3f\n' % tuple(m['sound'])
            if m['thing'] == 'headphones':
                out += 'Headphones=1\n'
            out += 'Sample=%d, %d, %g\n' % tuple(m['sample']) if 'sample' in m else '; %s\nStation=%d\n' % (m['station'], STATIONS[m['station']])
            out += 'Hours=%s\nVolume=%.2f\nReach=%.1f\n' % (', '.join('%g' % h for h in m['hours']), m['volume'], m['reach'])
            out += 'Room=%s\n' % ', '.join('%.2f' % v for v in m['room'])
            out += ''.join('Door%d=%d, %.3f, %.3f, %.3f, %.1f\n' % (k + 1, *d) for k, d in enumerate(m['doors'])) + '\n'
    return out + film.settings(places) + moving.settings(places)
