"""People who come and go. customers() checks the [Shop.] section of Open San Andreas, for places with a seller. Home is for places
where people live or work without customers, with the add-on in room-life."""
import math
import os
import re

import numpy as np

import checks
import contents
import cost
import looks
import visible

ADD_ON = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../room-life/life.c')
STEP = 0.05
WALK_SPEED = 1.3        # metres per second
CUSTOMER_LEG = 20.0     # seconds. After this time, the game puts a customer of [Shop.] at the end of his way at once.
CREATED = 15.0          # [Shop.] creates customers when CJ is within this distance of Center, along x and y
SETUP = ('INITIAL', 'INITIL2', 'BUYPRO1')  # scripts that only prepare the map or sell a house
NEAR_MISSION = 30       # metres from a way or a door to a point of a mission
MOST = {'points': 40, 'missions': 12, 'spots': 16, 'away': 4, 'people': 4, 'hours': 10}
SEAT = 0.45             # metres before a seat where people already touch it


def check_add_on():
    """Stop when the add-on is older than its source. It could not read the settings that we write."""
    folder = os.path.dirname(ADD_ON)
    source = max(os.path.getmtime(os.path.join(folder, f)) for f in os.listdir(folder) if f.endswith(('.c', '.h')) and not f.startswith('test'))
    assert os.path.getmtime(os.path.join(folder, 'AppRecipes.RoomLife.asi')) >= source, 'run build.sh in room-life first'


def actions():
    """What people can do at a spot, from the table of the add-on: name -> (direction in which they walk in, right, ahead), or None when
    they only stand there. right and ahead: where the body is, seen from where the person stands."""
    text = open(ADD_ON).read()
    seat = re.search(r'#define SEATED \{"\w+", "\w+", \d+, ([-\d.]+)f?, ([-\d.]+)f?', text)
    out = {}
    for name, kind in re.findall(r'^    \{"(\w+)", ((?:SEATED|STANDING|\{).*)$', text, re.M):
        if kind.startswith('STANDING'):
            out[name] = None
        elif kind.startswith('SEATED'):
            out[name] = (0.0, float(seat[1]), float(seat[2]))
        else:
            first = re.match(r'\{"\w+", "\w+", \d+, ([-\d.]+)f?, ([-\d.]+)f?, [-\d.]+f?\}, \{[^}]*\}, (\d+)', kind)
            out[name] = (float(first[3]), float(first[1]), float(first[2]))
    assert len(out) >= 8, 'the table of the add-on has another form'
    return out


def variants():
    """How many people can do each action at the same time without the same animation."""
    text = open(ADD_ON).read()
    lines = re.findall(r'^    \{"(\w+)", (.*)$', text, re.M)
    return {name: len(re.findall(r'SEAT_LOOP|OFFICE\(|\{"\w+", "\w+", 0,', rest)) for name, rest in lines if name in actions()}


def heading(place, look):
    """The heading in the game of someone who looks in this direction of the building."""
    x, y = (place.world((*look, 0))[0] - place.world((0, 0, 0))[0])[:2]
    return math.degrees(math.atan2(-x, y)) % 360


class _Walk:
    """The solid parts around some points, to test straight ways between them."""

    def __init__(self, place, points):
        points = np.asarray(points)
        doors = place.doors + place.swapped
        self.space = checks.Space([t for t in place.things() if t not in doors], points.min(0) - (1, 1, 2.2), points.max(0) + (1, 1, 1.2))

    def blocked(self, a, b, end=0.0):
        """The first point between a and b (1 m above the floor) where nobody can walk, or None. end: metres before b that do not count."""
        a, b, s = np.asarray(a, float), np.asarray(b, float), self.space
        length = np.linalg.norm((b - a)[:2])
        floor = a[2] - 1
        for d in np.arange(0, max(length - end, 0) + 1e-6, STEP):
            at = a + (b - a) * (d / max(length, 1e-6))
            i, j, k = np.floor((at - s.low) / checks.CELL).astype(int)
            # The person can be 1 cell beside the line, and the floor can rise or fall on the way.
            near = np.argwhere(s.stand[max(i - 1, 0):i + 2, max(j - 1, 0):j + 2].any((0, 1))).ravel() * checks.CELL + s.low[2]
            near = near[abs(near - floor) < 0.3]  # a step of a stair, but not a low table
            if not len(near):
                return at.round(2)[:2].tolist()
            floor = near[np.argmin(abs(near - floor))]
        return None


class Home:
    """A place with people of its own. Points are local, on the floor. `people` of [Crowd.] must not be there as well.

        h = life.Home(p)
        h.point('hall', 0.8, -2.0); h.point('stove', 1.2, 3.6)
        h.link('street', 'hall', 'stove')
        h.spot('cook', 'stove', (2.3, 4.3), (0, 1), 'stand')
        h.away((20, -14, 0))
        h.person(158, 'man', {6: 'cook', 8: 'out', 18: ('sofa', 'chair')})

    The point 'street' is the last one before the pavement. away: where people come from and go to, 10 to 25 m from it, on the ground and
    out of sight of the rooms."""

    def __init__(self, place, radius=45):
        self.place, self.radius = place, radius
        self.points, self.links, self.spots, self.outside, self.people = {}, [], {}, [], []
        self.missions, self.empty_in_mission = (), False
        place.home = self

    def _at(self, x, y, z):
        return self.place.world((x, y, z))[0] + (0, 0, 1.0)

    def point(self, name, x, y, z):
        """z: the height of the floor, as in all functions of this class."""
        self.points[name] = self._at(x, y, z)

    def link(self, *names):
        """People walk straight between these points, from each one to the next, and back."""
        assert all(n in self.points for n in names), 'a point is missing'
        self.links += zip(names, names[1:])

    def spot(self, name, point, at, look, action, z, up=0.0):
        """at: where the body is: the middle of the seat or the bed. look: the direction of the person, for a bed the side where he gets
        up. up: how much higher the body is than in the animations. They fit a seat of 0.37 m for 'sit', 'at_table'
        and 'eat', of 0.50 m for 'lounge', and a bed of 0.71 m."""
        assert point in self.points and action in actions(), 'the point or the action does not exist: ' + ', '.join(actions())
        self.spots[name] = {'point': point, 'at': self._at(*at, z), 'heading': heading(self.place, look), 'action': action, 'up': up}

    def away(self, x, y, z):
        self.outside.append(self._at(x, y, z))

    def person(self, model, kind, day):
        """day: the hour from which he uses a spot, or one of several, or is 'out'. The last one of the day goes on until the first."""
        self.people.append({'model': model, 'type': {'man': 4, 'woman': 5}[kind],
                            'day': [(hour, () if what == 'out' else (what,) if isinstance(what, str) else tuple(what)) for hour, what in sorted(day.items())]})

    def away_during(self, *missions, empty=False):
        """The names of the scripts of missions that happen near the door, as in p.mission_door. While one of them runs, nobody goes outdoors
        or comes from there. empty: nobody is in the room either."""
        self.missions, self.empty_in_mission = missions, empty

    def outdoors(self):
        """The points that people reach from the street without a way through a door."""
        def goes_in(a, b):
            for o in self.place.openings:
                # Every opening of the place, because a door with a step or a porch of ours before it is not in visible.outward().
                a_, b_ = visible.in_frame(o, [a, b])
                low, high = np.minimum(o['low'], o['high']), np.maximum(o['low'], o['high'])
                through, beside = o['axis'], 1 - o['axis']
                middle = (low[through] + high[through]) / 2
                if (a_[through] - middle) * (b_[through] - middle) < 0:
                    at = a_ + (b_ - a_) * (middle - a_[through]) / (b_[through] - a_[through])
                    if low[beside] < at[beside] < high[beside]:
                        return True
            return False
        out, todo = {'street'}, ['street']
        while todo:
            here = todo.pop()
            for a, b in [*self.links, *(link[::-1] for link in self.links)]:
                if a == here and b not in out and not goes_in(self.points[a], self.points[b]):
                    out.add(b)
                    todo.append(b)
        return out

    def _missions(self):
        """Missions with a point near the ways outdoors that away_during does not have, and names that no mission has."""
        outdoors = self.outdoors()
        if len(outdoors) == len(self.points):
            return ['life: every point is outdoors, so the way from the street does not go through an opening of the place']
        near = contents.missions_near([*(self.points[n] for n in outdoors), *self.outside], NEAR_MISSION)
        out = ['life: the mission %s has a point %.0f m from the way outdoors. Add it to away_during' % (name, away)
               for name, away in near.items() if name not in (*SETUP, *self.missions)]
        names = {name for name, *_ in contents.mission_points()}
        return out + ['life: no mission has a script with the name ' + name for name in self.missions if name not in names]

    def stand(self, spot):
        """Where a person stands before he sits down, as in stand_point() of the add-on."""
        action = actions()[spot['action']]
        if action is None:
            return spot['at']
        turned, right, ahead = action
        a = math.radians(spot['heading'] + turned)
        return spot['at'] - (right * math.cos(a) - ahead * math.sin(a), right * math.sin(a) + ahead * math.cos(a), 0)

    def check(self):
        out = []
        for name, most in (('points', self.points), ('spots', self.spots), ('away', self.outside), ('people', self.people), ('missions', self.missions)):
            if len(most) > MOST[name]:
                out.append('life: more than %d %s' % (MOST[name], name))
        if 'street' not in self.points or not self.outside or not self.people:
            return out + ['life: a home needs the point "street", a point away and a person']
        if re.search(r'^\[Crowd\.', self.place.ini, re.M):
            out.append('life: the place still has a [Crowd.] section, so the same people would be there twice')
        walk = _Walk(self.place, [*self.points.values(), *self.outside, *(self.stand(s) for s in self.spots.values())])
        for a, b in self.links:
            stop = walk.blocked(self.points[a], self.points[b])
            if stop:
                out.append('life: nobody can walk from %s to %s, at %s' % (a, b, stop))
        for name, s in self.spots.items():
            stop = walk.blocked(self.points[s['point']], self.stand(s), SEAT if actions()[s['action']] else 0.0)
            if stop:
                out.append('life: nobody can walk from %s to the spot %s, at %s' % (s['point'], name, stop))
        for q in self.outside:
            stop = walk.blocked(self.points['street'], q)
            if stop:
                out.append('life: nobody can walk from the street to %s, at %s' % (q.round(1).tolist(), stop))
        reached, todo = {'street'}, ['street']
        while todo:
            here = todo.pop()
            for a, b in self.links:
                for c in ((b,) if a == here else (a,) if b == here else ()):
                    if c not in reached:
                        reached.add(c)
                        todo.append(c)
        out += ['life: no way from the street to the spot ' + n for n, s in self.spots.items() if s['point'] not in reached]
        for i, p in enumerate(self.people):
            if len(p['day']) > MOST['hours'] or not all(0 <= h < 24 for h, _ in p['day']):
                out.append('life: the day of person %d is wrong' % (i + 1))
            for _, spots in p['day']:
                out += ['life: person %d has no spot %s' % (i + 1, s) for s in spots if s not in self.spots]
        return out + self._together() + self._missions()

    def _together(self):
        """Hours in which two people have only one and the same spot, or do the same because the action has too few animations."""
        def at(p, hour):
            return next((s for h, s in reversed(p['day']) if h <= hour), p['day'][-1][1])
        out = set()
        for hour in np.arange(0, 24, 0.5):
            only = [at(p, hour) for p in self.people]
            only = [s[0] for s in only if len(s) == 1]
            doing = [self.spots[s]['action'] for s in only if s in self.spots]
            out |= {'life: %d people do "%s" at %d o\'clock, which has %d animations' % (doing.count(a), a, hour, variants()[a])
                    for a in set(doing) if doing.count(a) > variants()[a]}
            out |= {'life: two people have only the spot %s at %d o\'clock' % (s, hour) for s in set(only) if only.count(s) > 1}
        return sorted(out)

    def saved(self):
        """What Place.save writes to place.json for build.py."""
        points, spots = list(self.points), list(self.spots)
        centre = np.mean(list(self.points.values()), 0)
        lines = ['Centre=%.2f, %.2f, %.2f, %g' % (*centre, self.radius)]
        lines += ['Point%d=%.2f, %.2f, %.2f' % (i + 1, *self.points[n]) for i, n in enumerate(points)]
        lines += ['Links=' + ', '.join('%d-%d' % (points.index(a) + 1, points.index(b) + 1) for a, b in self.links), 'Street=%d' % (points.index('street') + 1)]
        outdoors = self.outdoors()
        lines += ['Outdoors=' + ', '.join(str(i + 1) for i, n in enumerate(points) if n in outdoors)]
        lines += ['Missions=' + ', '.join(self.missions)] if self.missions else []
        lines += ['EmptyInMission=1'] if self.empty_in_mission else []
        lines += ['Away%d=%.2f, %.2f, %.2f' % (i + 1, *q) for i, q in enumerate(self.outside)]
        lines += ['Spot%d=%d, %.2f, %.2f, %.2f, %.0f, %.2f, %s' % (i + 1, points.index(s['point']) + 1, *s['at'], s['heading'], s['up'], s['action'])
                  for i, s in enumerate(self.spots.values())]
        for i, p in enumerate(self.people):
            day = ', '.join('%g:%s' % (h, '|'.join(str(spots.index(s) + 1) for s in use) or 'out') for h, use in p['day'])
            lines += ['Person%d=%d, %d' % (i + 1, p['model'], p['type']), 'Day%d=%s' % (i + 1, day)]
        return lines


def settings(places):
    """The sections of AppRecipes.RoomLife.ini. places: the contents of the place.json files."""
    homes = [p for p in places if p.get('home')]
    return ''.join('[Home%d]\nName=%s\n%s\n\n' % (i + 1, p['name'], '\n'.join(p['home'])) for i, p in enumerate(homes))


def customers(place):
    """What stops the customers of [Shop.] from coming, from walking, or from looking real."""
    out = []
    for name, text in re.findall(r'^\[Shop\.(\w+)\]\n((?:(?!\[).*\n?)*)', place.ini, re.M):
        values = dict(re.findall(r'^(\w+)=(.*)$', text, re.M))
        numbers = lambda key: [float(v) for v in values[key].split(',')]
        nodes = {int(k[4:]): np.array(numbers(k)) for k in values if re.fullmatch(r'Node\d+', k)}
        exits = [np.array(numbers(k)) for k in sorted(values) if re.fullmatch(r'Exit\d+', k)]
        spots = [numbers(k) for k in values if re.fullmatch(r'Spot\d+', k)]
        links = [tuple(map(int, pair.split('-'))) for pair in values['Links'].replace(' ', '').split(',')]
        door = int(values['Outside'])
        # Some places give the points at the floor and some 1 m above it.
        walk = _Walk(place, [*nodes.values(), *exits])
        up = lambda q: q if walk.space.floor(q - (0, 0, 1.0), 0.5) else q + (0, 0, 1.0)
        nodes, exits = {k: up(q) for k, q in nodes.items()}, [up(q) for q in exits]
        reached, todo = {door}, [door]
        while todo:
            here = todo.pop()
            for a, b in links:
                for c in ((b,) if a == here else (a,) if b == here else ()):
                    if c not in reached:
                        reached.add(c)
                        todo.append(c)
        wanted = [int(s[0]) for s in spots] + ([int(numbers('Pay')[0])] if 'Pay' in values else [])
        out += ['customers: no way from the door to node %d' % n for n in wanted if n not in reached]
        legs = [('node %d to node %d' % (a, b), nodes[a], nodes[b]) for a, b in links]
        legs += [('the door to exit %d' % (i + 1), nodes[door], q) for i, q in enumerate(exits)]
        for what, a, b in legs:
            stop = walk.blocked(a, b)
            if stop:
                out.append('customers: nobody can walk from %s, at %s' % (what, stop))
            if np.linalg.norm((b - a)[:2]) / WALK_SPEED > CUSTOMER_LEG:
                out.append('customers: from %s is more than %d s, and then the game moves the person at once' % (what, CUSTOMER_LEG))
        out += _created_in_sight(place, [q for k, q in nodes.items() if k != door], exits)
        out += _in_the_way(place, legs)
        radius = float(values.get('Radius', cost.RADIUS['Shop'][1]))
        far = [i + 1 for i, q in enumerate(exits) if np.linalg.norm((q - numbers('Center'))[:2]) > radius]
        out += ['customers: exit %d is outside the radius' % i for i in far]
    return out


def _created_in_sight(place, inside, exits):
    """Exits that someone in the room sees. Open San Andreas creates a customer there without a look at the camera, when nobody passes."""
    solid = np.vstack([looks._Visible(t).tri for t in place.things() if t not in place.doors + place.swapped and not _is_glass(t)])
    out = []
    for i, q in enumerate(exits):
        for eye in inside:
            eye, to = eye + (0, 0, 0.7), q + (0, 0, 0.3)
            away = np.linalg.norm(to - eye)
            if not _between(solid, eye, to, away):
                out.append('customers: exit %d is visible from %s, so CJ can see how someone appears' % (i + 1, eye.round(1)[:2].tolist()))
                break
    return out


def _between(triangles, a, b, away):
    """Is a face between two points?"""
    d = (b - a) / away
    e1, e2 = triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]
    h = np.cross(d, e2)
    det = np.einsum('ij,ij->i', e1, h)
    ok = abs(det) > 1e-9
    f = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = a - triangles[:, 0]
    u = f * np.einsum('ij,ij->i', s, h)
    q = np.cross(s, e1)
    v = f * (q @ d)
    t = f * np.einsum('ij,ij->i', e2, q)
    return bool((ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.05) & (t < away - 0.05)).any())


def _is_glass(thing):
    """A model of ours that is drawn last because one looks through it."""
    return bool(getattr(thing, 'flags', 0) & 0x4)


def _in_the_way(place, legs):
    """People of [Crowd.] who stand where customers walk."""
    out = []
    for name, text in re.findall(r'^\[Crowd\.(\w+)\]\n((?:(?!\[).*\n?)*)', place.ini, re.M):
        for number, line in re.findall(r'^Ped(\d+)=(.*)$', text, re.M):
            q = np.array([float(v) for v in line.split(',')[1:3]])
            for what, a, b in legs:
                d = (b - a)[:2]
                t = np.clip((q - a[:2]) @ d / max(d @ d, 1e-6), 0, 1)
                if np.linalg.norm(a[:2] + d * t - q) < 0.45:
                    out.append('customers: person %s of [Crowd.%s] stands in the way from %s' % (number, name, what))
                    break
    return out
