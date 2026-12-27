"""Describe one building with a walk-in room, check it and save it for build.py."""
import contextlib
import copy
import floors
import garages
import json
import math
import os
import re
import tempfile
import time

import numpy as np

import alike
import assets
import checks
import col
import cost
import dff
import doors as door_models
import life
import looks
import music
import open_round
import pack
import roadside
import saving
import scene
import seats
import sets
import stairs
import swings
import textures
import txd
import visible
import walkways

OUT = os.environ.get('ROOMS_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))


class Place:
    """name: letters only. building: the name of the building model. at: (x, y) near it.
    numbers: the first of 20 free model numbers for this place.
    shared: several places are in this building model. Each place changes only its own part of it.
    after: the place whose finished building we continue with, when the model is shared."""

    def __init__(self, name, building, at, numbers, shared=False, after=None):
        self.name, self.numbers, self.used = name, numbers, 0
        self.roadside = []  # the signs of roadside_sign()
        self.numbers_of_joined = 0, -1  # `used` before and after the furniture of the last save() was joined
        if isinstance(building, scene.Thing):  # a building that is not on the map, for tests
            self.context, self.building = [building], building
        else:
            self.context = scene.around(*at, 60)
            if not any(t.name == building for t in self.context):  # a large building, whose origin is far from the door
                self.context.append(_nearest(building, at))
            self.building = min((t for t in self.context if t.name == building), key=lambda t: math.hypot(t.position[0] - at[0], t.position[1] - at[1]))
            self._add_ground()
        self.after, self.in_game = after, self.building
        if shared or after:
            self._share(after)
        self.original = self.building
        self.room, self.new, self.changed = [], [], {}
        self.removed_doors, self.ini, self.goals, self.openings, self.street = [], '', {}, [], None
        self.cameras, self.zones, self.dates, self.scripts, self.doors = [], [], [], {}, []
        self.map_lines, self.swapped, self.mirrors = [], [], []
        self.icons, self.signs, self.reasons, self.climbs = [], set(), [], []
        self.music, self.home, self.missions = [], None, []  # music.add and life.Home fill the first two
        self.cellars, self.views = [], []  # views: the boxes of each part()
        self.archive = 'ar_' + name.lower()[:16]

    def _share(self, after):
        """Use the building as another place saved it. Without `after`, merge its parts in the same way, so that a place file
        finds the same number of parts in both cases."""
        b = self.building
        if after:
            path = os.path.join(OUT, after, b.name)
            parts, collision = dff.read(open(path + '.dff', 'rb').read()), col.read(open(path + '.col', 'rb').read())[b.name]
        else:
            parts, collision = b.parts if b.name in assets.animated() else dff.read(dff.write(b.parts)), b.collision
        self.building = scene.Thing(b.name, b.archive, b.position, b.rows, parts, collision, b.number, b.quaternion)
        self.context[self.context.index(b)] = self.building

    def _add_ground(self):
        """Add the pieces of land around the building whose origin is too far away for `context`."""
        v = np.vstack([p.v for p in self.building.parts] or [np.zeros((1, 3))])
        low, high = v.min(0) - 4, v.max(0) + 4
        around = self.building.world([[x, y, 0] for x in (low[0], high[0]) for y in (low[1], high[1])])
        bare = [q for q in around if not any(scene.heights(t, [q]) for t in self.context if t is not self.building)]
        if bare:
            here = {(t.name, *t.position.round(1)) for t in self.context}
            self.context += [t for t in scene.ground(bare) if (t.name, *t.position.round(1)) not in here]

    def _before(self):
        """name -> our models of each place that changed this building before us, as placed things."""
        out, name = {}, self.after
        while name:
            folder = os.path.join(OUT, name)
            with open(os.path.join(folder, 'place.json')) as f:
                saved = json.load(f)
            out[name], flags = [], {q[1].strip(): int(q[4]) for q in (line.split(',') for line in saved['ide'])}
            for line in saved['ipl']:
                q = [v.strip() for v in line.split(',')]
                if q[1] in saved['new']:
                    with open(os.path.join(folder, q[1] + '.dff'), 'rb') as f:
                        parts = dff.read(f.read())
                    t = scene.Thing(q[1], '', [float(v) for v in q[3:6]], assets.matrix([float(v) for v in q[6:10]]), parts, col.Collision(q[1]))
                    t.flags = flags[q[1]]
                    out[name].append(t)
            name = saved['after']
        return out

    # Coordinates. "local" is the frame of the building model.
    def world(self, v):
        return self.building.world(np.atleast_2d(np.asarray(v, float)))

    def interior(self, x, y, z, radius, area, keep=lambda thing: True):
        """The things of a room of the game, around a point in its own coordinates."""
        return [t for t in scene.around(x, y, radius, area, z) if keep(t)]

    def put(self, things, turn, old, new):
        """Turn a room counter-clockwise by `turn` degrees in the frame of the building, and bring the interior point `old` to the
        local point `new`. Returns the things in the world. The numbers for the zone of Open San Andreas are in self.zone_numbers."""
        old, new = np.asarray(old, float), self.world(new)[0]
        angle = math.degrees(math.atan2(self.building.rows[0, 1], self.building.rows[0, 0])) + turn
        moved = scene.move(things, angle, old, new)
        self.zone_numbers = 'Rotation=%.3f\nAnchor=%.4f,%.4f,%.4f, %.4f,%.4f,%.4f' % ((angle % 360,) + tuple(old) + tuple(new))
        self.move_point = lambda p: ((np.asarray(p, float) - old) @ scene.move([_Point()], angle, 0, 0)[0].rows) + new
        self.room += moved
        return moved

    def model(self, thing, name=None):
        """Give a changed model its own number and name, so that the original stays as it is elsewhere."""
        assert self.used < 20, 'more than 20 new models'
        thing.flags = assets.models()[thing.number][3] if thing.number in assets.models() else 0
        thing.copy_of, thing.copy_name = getattr(thing, 'copy_of', thing.number), getattr(thing, 'copy_name', thing.name)
        thing.number, thing.name = self.numbers + self.used, (name or 'ar_%s%d' % (self.name.lower()[:12], self.used)).lower()
        assert len(thing.name) <= assets.MOST_LETTERS, '%s has more than %d letters, so the game would not load it' % (thing.name, assets.MOST_LETTERS)
        self.used += 1
        if thing.collision is not None:
            thing.collision.name, thing.collision.model = thing.name, thing.number
        self.new.append(thing)
        return thing

    def texture(self, name, picture=None, like=None, plain=False):
        """Put a texture in the archive of this place, for models that we make. picture: a PIL image, 256 x 256 for example.
        plain: it has no text or picture that people could see mirrored, like wood or paint.
        Or like=(archive, texture): a copy of a texture of the game, with its name unless `name` is another one."""
        entries = txd.own.setdefault(self.archive, {})
        name = name.lower()
        assert (picture is None) != (like is None), 'give a picture or a texture of the game'
        if like:
            source = txd.find(*like)
            assert source, 'no such texture'
            entry = txd.ready(name, source)
        else:
            entry = txd.encode(name, picture)
        if entries.get(name) != entry:
            entries[name] = entry
            txd.image.cache_clear()
            txd.see_through.cache_clear()
        if picture is not None and not plain and not like:
            self.signs.add(name)
        return name

    def cellar(self, low, high, stair=None):
        """Name a room below the ground, so that the checks accept that it is not in the building. low and high: its corners in the frame of
        the building. stair: (x0, y0, x1, y1), the opening in its ceiling. A cellar with corners, or the tunnels of a mine, is several boxes
        that touch or overlap, one call for each. People can look from one into the next, and only one needs a stair."""
        self.cellars.append({'low': low, 'high': high, 'stair': stair, 'rows': self.building.rows, 'origin': self.world((0, 0, 0))[0]})

    def part(self, things, *views):
        """Draw these things only while the camera is among them, or in one of the boxes `views` from which it can see them: (low, high) in
        the frame of the building. For a cellar, or a room upstairs without windows."""
        for t in things:
            t.part = len(self.views)
        self.views.append(views)

    def make(self, parts, position, collision=None, rows=None, name=None):
        """Put a model that we made at a local point. parts: dff.Part, in metres around that point, with textures from texture().
        Without collision people walk through it. A thing that people can touch needs one."""
        thing = self.model(scene.Thing('new', self.archive, self.world(position)[0], self.building.rows if rows is None else rows, parts,
                                       collision or col.Collision('new', 0)), name)
        self.room.append(thing)
        return thing

    def in_building(self, thing):
        """For the functions of cut.py: boxes for this thing are in the frame of the building."""
        return dict(rows=self.building.rows @ thing.rows.T, origin=thing.local(self.world((0, 0, 0)))[0])

    def add(self, number, position):
        """Put a model of the game at a local point, with the direction of the building."""
        name, archive = assets.models()[number][:2]
        thing = scene.Thing(name, archive, self.world(position)[0], self.building.rows, number=number)
        self.room.append(thing)
        return thing

    def opening(self, low, high, axis=1, degrees=0, around=(0, 0, 0)):
        """Tell the checks about an opening. low and high are in the frame of the building, and reach from the outside of the wall of the
        building to the inside of the wall of the room. For a wall at an angle, low and high are measured from the local point `around`,
        along axes that are turned counter-clockwise by `degrees`."""
        a = math.radians(degrees)
        turn = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
        self.openings.append({'low': low, 'high': high, 'axis': axis, 'rows': turn @ self.building.rows, 'origin': self.world(around)[0]})

    def room_wall(self, thing, axis, at, low, high):
        """Where the wall of the room is: the coordinate along `axis` in the frame of the building of the upright faces of `thing` that
        are closest to `at`, between low and high on the other two axes."""
        best = None
        for p in thing.parts:
            v = self.building.local(thing.world(p.v))[p.t]
            others = [a for a in range(3) if a != axis]
            flat = np.ptp(v[:, :, axis], axis=1) < 0.02
            near = (v[:, :, others].max(1) > low).all(1) & (v[:, :, others].min(1) < high).all(1)
            for value in v[flat & near][:, 0, axis]:
                if best is None or abs(value - at) < abs(best - at):
                    best = value
        return float(best)

    def close_wall(self, thing, low, high, axis, at, facing, like):
        """Close a doorway of the room with a wall that is not needed as a door: a rectangle from low to high (the other two axes) at the
        coordinate `at`. facing is 1 or -1 along the axis. like: a function from (n,3) points of the building to (n,2) texture points."""
        side = 1 - axis
        c = np.empty((4, 3))
        c[:, axis] = at
        c[:, side] = [low[0], high[0], high[0], low[0]]
        c[:, 2] = [low[1], low[1], high[1], high[1]]
        t = np.array([[0, 1, 2], [0, 2, 3]])
        if np.cross(c[1] - c[0], c[2] - c[0])[axis] * facing < 0:
            t = t[:, ::-1]
        normal = np.zeros((4, 3))
        normal[:, axis] = facing
        # Colours of the closest points of the wall, so that the light is the same.
        part = max(thing.parts, key=lambda p: len(p.v))
        near = [int(np.argmin(np.linalg.norm(self.building.local(thing.world(part.v)) - q, axis=1))) for q in c]
        pick = lambda a: None if a is None else a[near]
        v = thing.local(self.world(c))
        new = dff.Part(v, t, np.zeros(2, int), [m for m in part.materials if m['texture'] == like[0]][:1], like[1](c),
                       normal @ self.building.rows @ thing.rows.T, pick(part.day), pick(part.night), flags=part.flags)
        thing.parts.append(new)
        thing.collision.add_faces(v, t, int(thing.collision.mat[0]) if len(thing.collision.mat) else 0)

    def change_building(self, parts=None, collision=None):
        """Replace the building model. It keeps its name and number."""
        b = self.building
        new = scene.Thing(b.name, b.archive, b.position, b.rows, parts or b.parts, collision or b.collision, b.number, b.quaternion)
        self.context[self.context.index(b)] = new
        self.building = new
        self.changed[b.name] = new

    def remove_door(self, name, x, y):
        """Remove a teleporting door outside."""
        assert any(d[3] == name and math.hypot(d[0][0] - x, d[0][1] - y) < 3 for d in assets.doors()), 'no such door'
        self.removed_doors.append((name, x, y))

    def icon(self, sprite, point):
        """Show an icon on the map, for a shop that had none. sprite: the number of the icon in the game, 7 for a barber.
        point: the street door, in world coordinates."""
        self.icons.append((sprite, *map(float, point)))

    def map_zone(self, line):
        """A line for the cull section of the map, for example for a mirror. Every mirror of OSA has one, next to its [Mirror...] section."""
        self.zones.append(line)

    def date_door(self, name):
        """The removed teleport `name` is a place to eat on a date. The add-on brings it back while a date is in progress."""
        self.dates.append(self._teleport(name))

    def _teleport(self, name):
        """The name and the original place of a teleport that remove_door() has taken away."""
        x, y = next((x, y) for n, x, y in self.removed_doors if n == name)
        z = min((d[0] for d in assets.doors() if d[3] == name), key=lambda q: math.hypot(q[0] - x, q[1] - y))[2]
        return name, x, y, z

    def mission_door(self, name, script, doors=None):
        """The mission with this script name plays in the original room behind the removed teleport `name`. While it runs, the add-on brings
        the teleport back and locks `doors`: every street door of our room, by default the ones from swap_door()."""
        doors = self.swapped if doors is None else doors
        assert doors, 'a mission needs the street doors of the room'
        self.missions.append((self._teleport(name), script, [(t.number, *map(float, t.position)) for t in doors]))

    def _on_the_map_twice(self):
        """A changed model that stands in several places would open the walls of all of them. When that is on purpose, set
        `everywhere = True` for the place."""
        if getattr(self, 'everywhere', False):
            return []
        out = []
        for b in self.changed.values():
            others = [p for n, _, p, _, _ in assets.placements() if n == b.number and np.linalg.norm(np.asarray(p) - b.position) > 0.1]
            if others:
                out.append('%s is on the map %d times, for example at %s. Give yours a number of its own, and [Map] Swap= in map_lines' % (
                    b.name, len(others) + 1, np.round(others[0]).tolist()))
        return out

    def _unlocked(self):
        """Street doors that stay open while a mission plays in the original room."""
        out = []
        every = self.swapped + self.doors + [t for t in self.things() if t.name.startswith('gen_door')]
        for (name, *_), script, locked in self.missions:
            for o in visible.street(self):
                low, high = np.minimum(o['low'], o['high']) - 0.7, np.maximum(o['low'], o['high']) + 0.7
                for t in every:
                    at = visible.in_frame(o, t.position)
                    if (at[:2] > low[:2]).all() and (at[:2] < high[:2]).all() and abs(at[2] - low[2] - 0.7) < 0.6 \
                            and not any(np.linalg.norm(t.position - q[1:]) < 0.05 for q in locked):
                        out.append('mission %s: the street door %s at %s is not in mission_door(%r, %r, doors)' % (
                            script, t.name, t.position.round(1).tolist(), name, script))
        return list(dict.fromkeys(out))

    def doorways(self):
        """A point on the floor in the middle of every doorway in the room and to the street, in the world."""
        out = []
        for t in self.doors + self.swapped:
            v = np.vstack([p.v for p in t.parts])
            out.append(t.world([(v[:, 0].min() + v[:, 0].max()) / 2, 0, v[:, 2].min()]))
        for o in self.openings:
            low, high = np.minimum(o['low'], o['high']), np.maximum(o['low'], o['high'])
            at = np.array([*((low + high) / 2)[:2], low[2]]) @ o['rows'] + o['origin']
            if high[2] - low[2] > 1.8 and all(np.linalg.norm(at - q) > 0.8 for q in out):
                out.append(at)
        return out

    def door(self, style, hinge, degrees=0, limits=(-90, 90)):
        """A swinging door of a real size, 0.95 x 2.10 m (kit/doors.py has the styles). hinge: the local point at the floor where it turns.
        degrees: the direction from the hinge to the handle in the frame of the building, 0 is +x, counter-clockwise.
        limits: how far it opens, from closed, counter-clockwise is +. The opening in the wall must be 0.89 m wide and 2.07 m high, 3 cm
        inside the door on each side. Add the name of the returned door to the doors for check()."""
        a = math.radians(degrees)
        turn = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
        t = door_models.thing(style, self.world(hinge)[0], turn @ self.building.rows)
        t.limits = limits
        self.room.append(t)
        self.doors.append(t)
        return t

    def zone_text(self):
        """The sections for Open San Andreas as the game gets them, with the angles of every door. Without a line of its own, a door opens
        up to 108 degrees to both sides, which is into the wall beside it."""
        listed = [[float(v) for v in line.split(',')[:4]] for section in re.findall(r'^\[SwingDoors\.\w+\]\n((?:(?!\[).*\n?)*)', self.ini, re.M)
                  for line in re.findall(r'^Door\d+=(.*)$', section, re.M)]
        low, high = self.box(1.0)
        doors = self.doors + self.swapped
        doors += [t for t in self.things() if t.name.startswith('gen_door') and t not in doors and ((t.position > low) & (t.position < high)).all()]
        new = [t for t in doors if not any(q[0] == t.number and np.linalg.norm(t.position - q[1:]) < 0.1 for q in listed)]
        text = cost.with_radii(self.ini)
        if new:
            text = text.rstrip('\n') + '\n\n[SwingDoors.%sDoors]\n' % self.name + ''.join(
                'Door%d=%d, %.3f,%.3f,%.3f, %d,%d\n' % (i + 1, t.number, *t.position, *getattr(t, 'limits', (-90, 90))) for i, t in enumerate(new))
        return text

    def swap_door(self, name, style='shop_tall', limits=(-90, 90)):
        """Turn a door that stands in the original map at this building, for example gen_doorshop3, into one of kit/doors.py."""
        old = min((t for t in self.context if t.name == name), key=lambda t: np.linalg.norm(t.position - self.building.position))
        new = door_models.thing(style, old.position, old.rows)
        new.limits = limits
        self.context[self.context.index(old)] = new
        self.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (old.number, new.number, *old.position))
        self.swapped.append(new)
        return new

    def space(self):
        """The room as a box in the frame of the building, for the add-on, which keeps wild plants out of it."""
        v = np.vstack([self.building.local(t.world(p.v)) for t in self.new if not getattr(t, 'outside', False) for p in t.parts])
        low, high = v.min(0) - 0.4, v.max(0) + 0.4
        x, y, _ = self.building.world((low + high) / 2)
        return [float(q) for q in (x, y, math.degrees(math.atan2(self.building.rows[0, 1], self.building.rows[0, 0])), (high[0] - low[0]) / 2, (high[1] - low[1]) / 2,
                                   self.building.position[2] + low[2] - 1, self.building.position[2] + high[2])]

    def script(self, name, code):
        """A script that runs with this place, for example one of people.py."""
        self.scripts[name] = code

    def wall_sign(self, parts, position, name=None):
        """A sign or a number on an outer wall, made like make(). The checks know that it belongs outside."""
        sign = self.make(parts, position, name=name)
        sign.outside, sign.group = True, visible.Group.ALWAYS
        return sign

    def roadside_sign(self, parts, x, y, degrees=0, collision=None, name=None):
        """A sign that stands beside a road, away from the building, at a point of the world. parts: in metres around the point on the ground
        in its middle, with the front at -y and posts that go into the ground. degrees: turned counter-clockwise, so the front looks south
        at 0 and east at 90. It is not in things(), because the checks of the room do not count it. kit/roadside.py has its own check."""
        ground = roadside.highest(x, y)
        assert ground, 'there is no ground at %.1f, %.1f' % (x, y)
        sign = self.model(scene.Thing('new', self.archive, (x, y, ground[0]), roadside.turned(degrees), parts, collision or col.Collision('new', 0)), name)
        self.new.remove(sign)
        sign.outside, sign.group, sign.seen = True, visible.Group.ALWAYS, roadside.SEEN
        self.roadside.append(sign)
        return sign

    def move(self, name, near, by):
        """Move a thing of the map, for example a tree, and its simple copy for far away with it. near: (x, y) of the thing. by: (x, y, z)
        in the world. Returns the moved things."""
        numbers = {n for n, m in assets.models().items() if m[0] == name.lower()}
        close = lambda q: math.hypot(q[0] - near[0], q[1] - near[1]) < 1
        found = [(n, p, q) for n, p, q, _ in assets.near(*near, 2) if close(p) and (n in numbers or 'lod' in assets.models()[n][0])]
        assert any(n in numbers for n, _, _ in found), 'there is no %s near %s' % (name, near)
        out = []
        for n, p, q in found:
            to = np.asarray(p) + by
            self.map_lines.append('Move=%d, %.7f,%.7f,%.7f, %.7f,%.7f,%.7f, %.8f,%.8f,%.8f,%.8f' % (n, *p, *to, *q))
            old = next((t for t in self.context if t.number == n and np.allclose(t.position, p, atol=0.01)), None)
            thing = scene.place(n, to, q)
            if old in self.context:
                self.context[self.context.index(old)] = thing
            out.append(thing)
        return out

    def mirror(self, name, corners, deep=5.0):
        """A real mirror. corners: its four corners in the world, first the two at the bottom, from left to right for someone who looks
        into it. The mirror is drawn while the camera is in its zone, which covers the room it hangs in, up to the walls. deep is not used."""
        self.mirrors.append((name, np.asarray(corners, float), deep))

    def _walls(self, middle):
        """The triangles of everything that is drawn around a point, with the doors closed."""
        tri = np.vstack([t.world(p.v)[p.t] for t in self.things() for p in t.parts if len(p.t)])
        reach = MIRROR_REACH + 2
        return tri[((tri.max(1) > middle - (reach, reach, 5)) & (tri.min(1) < middle + (reach, reach, 7))).all(1)]

    def _facing(self, q):
        """A mirror as its middle, the direction along it, the direction towards the person, and half its width. The order of the corners
        says on which side the person is."""
        along = (q[1] - q[0]) * (1, 1, 0)
        half = np.linalg.norm(along) / 2
        along /= 2 * half
        normal = np.array([along[1], -along[0], 0])
        return q.mean(0), along, normal, half

    def _mirror_room(self, q):
        """How far the room of a mirror is open: to the left and right of its middle, and in front of it. Left is against the direction of
        _whole_zone along the mirror. We cast rays at head height, at several places, and take the longest one, so that a shelf or a
        cupboard does not end the room."""
        middle, _, normal, half = self._facing(q)
        along = np.array([-normal[1], normal[0], 0])
        walls = self._walls(middle)
        floors = [_reach(walls, middle + normal * d, (0, 0, -1)) for d in (0.5, 0.8, 1.1, 1.4, 1.7)]
        height = middle[2] - float(np.median([f for f in floors if f < 3] or [1.5])) + 1.9

        def point(side, deep):
            return np.array([*(middle + along * side + normal * deep)[:2], height])

        walls = _at_height(walls, height)
        sides, deep = [half, half], 0.3
        for start in (0.15, 0.6, 1.2):
            if start > 0.15 and _reach(walls, point(0, 0.15), normal) < start - 0.15:
                continue
            left, right = (min(_reach(walls, point(0, start), along * way), MIRROR_REACH) for way in (-1, 1))
            for side in np.arange(-left + 0.15, right - 0.1, 0.25):
                deep = max(deep, start + min(_reach(walls, point(side, start), normal), MIRROR_REACH - start))
        for d in np.arange(0.15, deep, 0.25):
            if _reach(walls, point(0, 0.15), normal) >= d - 0.15:
                sides = [max(sides[i], min(_reach(walls, point(0, d), along * way), MIRROR_REACH)) for i, way in enumerate((-1, 1))]
        return sides[0], sides[1], deep

    def _mirrors(self):
        """For each mirror: its line of the map and its section for Open San Andreas. The game draws one mirror at a time, so where the zones
        of two mirrors overlap, we end both half way between their rooms.

        The game keeps the direction as whole hundredths and the zone in whole metres. With exact numbers, the mirror would be metres away
        from its wall, so we use a direction and a zone that it can store."""
        rooms = []
        for name, q, _ in self.mirrors:
            middle, _, normal, _ = self._facing(q)
            kept = np.round(normal[:2] * 100) / 100
            left, right, deep = self._mirror_room(q)
            rooms.append((name, q, middle, kept, normal[:2], left, right, deep))
        limits = [[] for _ in rooms]
        zone = lambda i: _whole_zone(rooms[i][2][:2], rooms[i][4], *rooms[i][5:], limits[i])
        zones = [zone(i) for i in range(len(rooms))]
        for i in range(len(rooms)):
            for k in range(i + 1, len(rooms)):
                if not _overlap(zones[i], zones[k]):
                    continue
                boxes = [_corners(rooms[n][2][:2], rooms[n][4], *rooms[n][5:]) for n in (i, k)]
                # Two rooms with a wall between them end at the wall. Two mirrors of one room share it half way between them.
                apart = rooms[k][2][:2] - rooms[i][2][:2]
                gaps = [max(boxes[1][:, a].min() - boxes[0][:, a].max(), boxes[0][:, a].min() - boxes[1][:, a].max()) for a in (0, 1)]
                walled = max(gaps) > -0.5
                axis = int(np.argmax(gaps if walled else abs(apart)))
                way = 1 if apart[axis] > 0 else -1
                ends = ((boxes[0][:, axis] * way).max(), (boxes[1][:, axis] * way).min()) if walled \
                    else (rooms[i][2][axis] * way, rooms[k][2][axis] * way)
                at = round(float(sum(ends) / 2))
                limits[i].append((axis, way, at))
                limits[k].append((axis, -way, -at))
                zones[i], zones[k] = zone(i), zone(k)
        out = []
        for (name, q, middle, kept, *_), (corner, v1, v2) in zip(rooms, zones):
            centre = corner + (v1 + v2) / 2
            z0, z1 = math.floor(q[:, 2].min() - 2), math.ceil(q[:, 2].max() + 2)
            small = np.sign(kept) * 0.0001 * (kept != 0)  # so that 0.78 does not become 0.77 when the game cuts it off
            line = '%.1f, %.1f, %d, %.1f, %.1f, %d, %.1f, %.1f, %d, 1, %.4f, %.4f, 0, %.3f' % (
                *centre, z0, *(v1 / 2), z0, *(v2 / 2), z1, *(kept + small), kept @ middle[:2])
            out.append((line, '\n[Mirror.%s]\nQuad=%s\n' % (name, ', '.join('%.3f,%.3f,%.3f' % tuple(c) for c in q))))
        return out

    def mirror_blind_spots(self):
        """Problems of the mirror zones: places in front of a mirror, under the roof and with a free line to it, where the camera can be
        although the mirror is not drawn."""
        out = []
        for (name, q, _), (line, _) in zip(self.mirrors, self._mirrors()):
            middle, _, normal, half = self._facing(q)
            along = np.array([-normal[1], normal[0], 0])
            walls = self._walls(middle)
            if _reach(walls, middle + normal * 0.02, normal) < 0.3:
                out.append('mirror %s looks into a wall: give its corners from left to right for someone who looks into it' % name)
                continue
            floors = [_reach(walls, middle + normal * d, (0, 0, -1)) for d in (0.5, 0.8, 1.1, 1.4, 1.7)]
            floor = middle[2] - float(np.median([f for f in floors if f < 3] or [1.5]))
            low, high = self.box()
            lows, highs = walls.min(1), walls.max(1)
            slices = {height: _at_height(walls, floor + height) for height in (1.2, 1.7, 2.2)}
            missed = []
            for side in np.arange(-MIRROR_REACH, MIRROR_REACH, 0.5):
                for deep in np.arange(0.35, MIRROR_REACH, 0.5):
                    at = middle + along * side + normal * deep
                    if not ((at[:2] > low[:2]) & (at[:2] < high[:2])).all() or _zone_has(line, at[:2]):
                        continue
                    under = walls[((highs[:, :2] >= at[:2]) & (lows[:, :2] <= at[:2])).all(1)]
                    for height in (1.2, 1.7, 2.2):
                        eye = np.array([at[0], at[1], floor + height])
                        if not any(_free(walls, lows, highs, eye, middle + along * s + normal * 0.05) for s in (-0.8 * half, 0, 0.8 * half)):
                            continue
                        if _reach(under, eye, (0, 0, 1)) > 5 or any(_reach(slices[height], eye, way) < 0.25 for way in (along, -along, normal, -normal)):
                            continue
                        missed.append(eye)
                        break
            if missed:
                far = max(missed, key=lambda e: np.linalg.norm(e - middle))
                out.append('mirror %s is not drawn at %d places from which people see it, for example %s' % (name, len(missed), far.round(1).tolist()))
        return out

    def mission_camera(self, point):
        """A mission films from this point inside the building. The add-on hides the room while the camera is there."""
        self.cameras.append(tuple(map(float, point)))

    def things(self):
        return self.context + self.room

    def box(self, margin=0.0):
        v = np.vstack([t.world(p.v) for t in self.room for p in t.parts])
        return v.min(0) - margin, v.max(0) + margin

    def _picture(self, name):
        """The picture of a texture of our own meshes, or None."""
        return next((i for i in (txd.image(t.archive, name) for t in self.room) if i is not None), None)

    def explain(self, words, reason):
        """Accept the problems of the checks in looks.py that contain these words, for a reason that people can agree with. The reason
        is printed with every run."""
        assert len(words) > 8 and len(reason) > 15, 'say exactly which problem, and why it is fine'
        self.reasons.append((words, reason))

    def climb(self, goal, door, reason):
        """Accept that people reach this goal, and the outside of this door, only by climbing, for example over a low wall of the map
        that was there before. goal: its name in p.goals. The reason is printed with every run."""
        assert goal in self.goals and len(reason) > 15, 'name a goal of this place, and say why it is fine'
        self.climbs.append((goal, door.name, reason))

    def _without_climbs(self, problems):
        left = []
        for problem in problems:
            why = next((r for goal, door, r in self.climbs if problem.endswith('"%s"' % goal) or problem.startswith(door + ' at ') and 'door to nowhere' in problem), None)
            if why:
                print('explained: %s. %s' % (problem, why))
            else:
                left.append(problem)
        return left

    def check(self, eyes, doors=()):
        """Every check. eyes: points in the world at eye height in the room. doors: names of models that open."""
        doors = tuple(doors) + tuple(t.name for t in self.doors + self.swapped)
        solid = [t for t in self.things() if t.name not in doors]
        low, high = self.box(4.0)
        low[2], high[2] = self.box()[0][2] - 1.5, self.box()[1][2] + 1
        out = []
        for t in self.room:
            if not t.parts:
                out.append('%s has no model' % t.name)
        out += checks.walk(solid, self.street, self.goals, low, high, self.doorways())
        shell = [t for t in self.room if t in self.new] or self.room
        # The places before this one have opened walls of a shared building, and those openings are fine.
        out += checks.inside([t for t in shell if not getattr(t, 'outside', False)], [self.in_game], self.openings, self.cellars, self.building.rows)
        out += [problem for c in self.cellars for problem in checks.cellar(self, c)]
        out += checks.neighbours(self, self._before())
        out += self._unlocked() + self._on_the_map_twice()
        out += self.mirror_blind_spots()
        # Without the things outside, a wall across the street cannot hide a hole, and the check is much faster.
        out += checks.lamps(self.room, [self.building], eyes)
        out += checks.holes([self.building] + self.swapped + self.room, eyes, self.openings)
        out += checks.flicker(shell, [self.building])
        for t in self.changed.values():
            out += checks.inside_out(t, self.original)
        near = [t for t in self.things() if t.name in doors and ((t.position > low) & (t.position < high)).all()]
        out += checks.doors_lead_somewhere(self.things(), near, self.street, low, high)
        out += checks.frame_ends(self, self.openings)
        out += checks.door_gaps([t for t in self.things() if t.name in doors], self.openings)
        for t in self.new + self.roadside:
            for p in t.parts:
                for m in p.materials:
                    if m['texture'] and txd.image(t.archive, m['texture']) is None:
                        out.append('%s: texture %s is not in %s' % (t.name, m['texture'], t.archive))
        one_way, locked_in = swings.ways(self)
        out += locked_in
        found = roadside.check(self) + looks.on_each_floor(self, doors) + looks.mirrored(self) + looks.unfinished(self) + looks.painted_windows(self, doors) + looks.outside_same(self) \
            + looks.game_points(self) + looks.use(self, doors) + stairs.check(self) + one_way \
            + music.check(self) + (self.home.check() if self.home else []) + seats.check(self) + swings.fits(self)
        ground = [t for t in self.context if t is not self.building and t not in self.swapped]
        newer = life.customers(self) + saving.in_place(self) + checks.flicker(shell, ground) + textures.missing(self) + textures.thin_floors(self) + swings.leaves(self) + looks.backs_from_outside(self) \
            + walkways.problems(self.things(), swings.of(self), walkways.targets(self.zone_text()))
        if cost.is_finished(self):
            for line in cost.for_later(newer):
                print('note: ' + line)
        else:
            found += newer
        found += ['changed: %s has a number of its own, so it must not be in p.changed too. p.model and the Swap= line are enough' % n
                  for n in self.changed if n in [t.name for t in self.new]]
        problems, notes = alike.check(self, self._picture)
        if cost.is_finished(self):
            notes += floors.check(self) + garages.check(self)
        else:
            problems += floors.check(self) + garages.check(self)
        for note in notes:
            print('note: ' + note)
        found += problems
        notes, problems = cost.collision_faces(self)
        for note in notes:
            print('note: ' + note)
        found += problems + (sets.clashes(self) if getattr(self, 'sets', None) else [])
        notes, problems = cost.drawing(self._packed())
        for note in notes:
            print('note: ' + note)
        out += problems
        for line in open_round.check(self, doors):
            print('note: ' + line)
        for problem in found:
            why = next((r for w, r in self.reasons if w in problem), None)
            if why:
                print('explained: %s. %s' % (problem, why))
            else:
                out.append(problem)
        return self._without_climbs(out)

    def _building_distance(self):
        """The draw distance of the building in the map files. A building with a number of ours keeps the one of the model it replaces."""
        return assets.models()[getattr(self.building, 'copy_of', self.building.number)][2]

    def _far_pane(self, folder, kinds):
        """Save the model of visible.far_pane for build.py, only for the places in ROOMS_FAR_PANE. near: the thing that it replaces when
        that is too far away to be drawn. The game accepts only one, so it is the glass, or the room when there is no glass."""
        if self.name not in os.environ.get('ROOMS_FAR_PANE', '').split(','):
            return None
        glass = [i for i, (t, k) in enumerate(zip(self.room, kinds)) if t in self.new and k == visible.Group.ALWAYS]
        shell = [i for i, (t, k) in enumerate(zip(self.room, kinds)) if t in self.new and k == visible.Group.SHELL]
        pane = visible.far_pane(self)
        if pane is None or self.used == 20 or not glass + shell:
            return None
        b, name = self.building, 'ar_%s_far' % self.name.lower()[:14]
        open(os.path.join(folder, name + '.dff'), 'wb').write(dff.write([pane]))
        number, distance = self.numbers + self.used, self._building_distance()
        return {'name': name, 'near': (glass or shell)[0], 'ide': '%d, %s, %s, %g, 0' % (number, name, b.archive, distance),
                'ipl': assets.placement_line(number, name, b.position, scene.quaternion(b.rows))}

    def save(self):
        """Save everything that build.py needs to out/<name>/, with the plain furniture in as few models as possible (pack.py)."""
        before, after = self.numbers_of_joined
        if self.used == after:  # saved again without a new model, so the joined furniture gets the same numbers again
            self.used = before
        packed = self._packed()
        packed.room, packed.new = packed.room + self.roadside, packed.new + self.roadside
        folder = packed._save()
        self.numbers_of_joined = self.used, packed.used
        self.used = packed.used  # a model that comes after this gets a free number
        return folder

    def _packed(self):
        """The place with its plain furniture in as few models as possible. The things of a part() keep their own models, because the
        add-on draws them at other times."""
        rest = copy.copy(self)
        rest.room = [t for t in self.room if not hasattr(t, 'part')]
        out = pack.packed(rest)
        smaller = {t.number: t.parts for t in out.new}
        for t in self.room:
            if hasattr(t, 'part'):
                t = copy.copy(t)
                t.parts = smaller.get(t.number, t.parts)
                out.room.append(t)
        return out

    def _box(self, low, high):
        """A box in the frame of the building as the add-on reads it."""
        x, y, _ = self.building.world((np.asarray(low) + high) / 2)
        z = self.building.position[2]
        return [float(q) for q in (x, y, math.degrees(math.atan2(self.building.rows[0, 1], self.building.rows[0, 0])),
                                   (high[0] - low[0]) / 2, (high[1] - low[1]) / 2, z + low[2], z + high[2])]

    def _parts(self, line):
        """The parts as build.py needs them. line(thing): the numbers of a thing."""
        out = []
        for n, views in enumerate(self.views):
            things = [t for t in self.room if getattr(t, 'part', None) == n]
            v = np.vstack([self.building.local(t.world(q.v)) for t in things for q in t.parts])
            out.append({'space': self._box(v.min(0), v.max(0)), 'views': [self._box(*w) for w in views], 'things': [line(t) for t in things]})
        return out

    def _save(self):
        """Write everything to a folder aside, and then swap it in, so that other runs always find a complete place."""
        target = os.path.join(OUT, self.name)
        os.makedirs(target, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=OUT, prefix='_new_') as folder:
            self._write(folder)
            new = os.listdir(folder)
            for name in sorted(new, key=lambda n: n == 'place.json'):  # place.json comes last, because it lists the others
                _replace(os.path.join(folder, name), os.path.join(target, name))
        for old in os.listdir(target):
            if old.endswith(('.dff', '.col', '.txd', '.cs')) and old not in new:
                with contextlib.suppress(OSError):
                    os.remove(os.path.join(target, old))
        return target

    def _write(self, folder):
        for t in self.new + list(self.changed.values()):
            if t.name in assets.animated():
                model = dff.write_animated(assets.files().get(t.name + '.dff'), t.parts)
            else:
                model = dff.write(t.parts, lambda texture: txd.see_through(t.archive, texture))
            with open(os.path.join(folder, t.name + '.dff'), 'wb') as f:
                f.write(model)
            # A model without collision also needs a file, for its bounds.
            c = t.collision if t.collision is not None else col.Collision(t.name, t.number)
            # Someone can give a model its collision after it has its number.
            c.name, c.model = t.name, t.number
            v = np.vstack([q.v for q in t.parts])
            c.cover = np.vstack([v.min(0), v.max(0)])
            open(os.path.join(folder, t.name + '.col'), 'wb').write(col.write(c))
        used = {m[k] for t in self.new if t.archive == self.archive for p in t.parts for m in p.materials for k in ('texture', 'mask')}
        textures = {name: entry for name, entry in txd.own.get(self.archive, {}).items() if name in used}
        if textures:
            open(os.path.join(folder, self.archive + '.txd'), 'wb').write(txd.write(textures))
        for name, code in self.scripts.items():
            open(os.path.join(folder, name + '.cs'), 'wb').write(code)
        kinds, space, openings = visible.groups(self), self.space(), visible.outward(self)
        above = copy.copy(self)  # visible.missing has no ground, so it would see a cellar from the street
        above.room = [t for t in self.room if not (self.cellars and hasattr(t, 'part'))]
        spot = visible.missing(above, openings, space, [k for t, k in zip(self.room, kinds) if t in above.room])
        if spot:
            print('note: people at %s can see into the room, but no opening of p.opening() faces them. We draw it from every side' % spot)
            openings = []
        mirrors = self._mirrors()
        distance = {id(t): visible.ide_distance(t, k) for t, k in zip(self.room, kinds)}
        if self.building in self.new:
            distance[id(self.building)] = self._building_distance()
        group = {id(t): int(k) for t, k in zip(self.room, kinds)}
        line = lambda t: [t.number, *map(float, t.position), group[id(t)]]
        data = {
            'name': self.name,
            'after': self.after,
            'ide': ['%d, %s, %s, %g, %d' % (t.number, t.name, t.archive, distance.get(id(t), visible.FAR), t.flags) for t in self.new],
            'ipl': [assets.placement_line(t.number, t.name, t.position, scene.quaternion(t.rows)) for t in self.room],
            'replace': list(self.changed),
            'new': [t.name for t in self.new],
            'enex': ['Enex=%s, %.3f, %.3f, -100' % d for d in self.removed_doors] + self.map_lines,
            'ini': self.zone_text() + ''.join(section for _, section in mirrors),
            'icons': self.icons,
            'cameras': self.cameras,
            'zones': self.zones + [line for line, _ in mirrors],
            'dates': self.dates,
            'missions': self.missions,
            'music': music.saved(self),
            'home': self.home.saved() if self.home else None,
            'space': space,
            'openings': openings,
            'windows': visible.windows(self),
            'things': [line(t) for t in self.room if not hasattr(t, 'part')],
            'parts': self._parts(line),
            'scripts': list(self.scripts),
            'doors': sorted({t.door for t in self.doors + self.swapped}),
            'textures': self.archive if textures else None,
        }
        data['far'] = self._far_pane(folder, kinds)
        assets.check_tilt(data['ipl'])
        with open(os.path.join(folder, 'place.json'), 'w') as f:
            json.dump(data, f, indent=1)


def _nearest(name, at, reach=400):
    """The model of the map with this name whose origin is nearest to a point."""
    found = [q for q in assets.near(*at, reach) if assets.models()[q[0]][0] == name]
    assert found, 'there is no %s within %d m of %s' % (name, reach, at)
    return scene.place(*min(found, key=lambda q: math.hypot(q[1][0] - at[0], q[1][1] - at[1]))[:3])


MIRROR_REACH = 24.0  # metres. The largest distance from a mirror at which we still draw it. It is more than the length of our longest room with a mirror.


def _reach(tri, start, direction):
    """How far a ray goes until it hits a triangle, in lengths of the direction, or infinity."""
    start, direction = np.asarray(start, float), np.asarray(direction, float)
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    h = np.cross(direction, e2)
    det = np.einsum('ij,ij->i', e1, h)
    ok = abs(det) > 1e-9
    f = 1 / np.where(ok, det, 1)
    s = start - tri[:, 0]
    u = f * np.einsum('ij,ij->i', s, h)
    q = np.cross(s, e1)
    v = f * (q @ direction)
    t = f * np.einsum('ij,ij->i', e2, q)
    hit = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-6)
    return float(t[hit].min()) if hit.any() else math.inf


def _at_height(tri, height):
    """The triangles that a level ray at this height can hit."""
    return tri[(tri[:, :, 2].min(1) <= height) & (tri[:, :, 2].max(1) >= height)]


def _free(tri, lows, highs, a, b):
    """Whether nothing is between two points. lows, highs: the corners of the box around each triangle."""
    near = tri[((highs > np.minimum(a, b) - 0.01) & (lows < np.maximum(a, b) + 0.01)).all(1)]
    return _reach(near, a, b - a) >= 1


def _corners(middle, normal, left, right, deep):
    along = np.array([-normal[1], normal[0]])
    return np.array([middle + along * s + normal * d for s in (-left, right) for d in (0, deep)])


def _whole_zone(middle, normal, left, right, deep, limits=()):
    """A zone in front of a mirror as the game can store it: a corner and two sides, all in whole metres. It covers the room up to `deep`
    metres before the mirror, `left` and `right` metres to the sides, and as little more as possible. People and their camera stay 20 cm
    from walls, so that strip does not have to be covered. limits: (axis, way, at) the zone stays where way * position[axis] <= at."""
    along = np.array([-normal[1], normal[0]])
    for axis, way, at in limits:
        most = at - way * middle[axis]
        towards, sideways = way * normal[axis], way * along[axis]
        if abs(towards) > abs(sideways):
            deep = min(deep, most / towards) if towards > 0 else deep
        elif sideways > 0:
            right = min(right, most / sideways)
        else:
            left = min(left, most / -sideways)
    s, d = [a.ravel() for a in np.meshgrid(np.arange(-left - 3, right + 3, 0.1), np.arange(-3, deep + 3, 0.1))]
    # The corners of the ground that we want to cover, because the points between them can miss a narrow strip at the edge.
    s, d = np.append(s, [-left + 0.21, right - 0.21] * 2), np.append(d, [0.21, 0.21, deep - 0.21, deep - 0.21])
    points = middle + s[:, None] * along + d[:, None] * normal
    inside = (s > -left + 0.2) & (s < right - 0.2) & (d > 0.2) & (d < deep - 0.2)
    outside = (s < -left - 0.3) | (s > right + 0.3) | (d > deep + 0.3) | (d < -0.3)
    near = [np.array([i, j]) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    best = None
    for v1 in [np.round(along * (left + right)) + n for n in near]:
        for v2 in [np.round(normal * deep) + n for n in near]:
            if not v1.any() or not v2.any() or abs(v1 @ v2) > 0.3 * np.linalg.norm(v1) * np.linalg.norm(v2):
                continue
            for corner in [np.round(middle - along * left) + n for n in near]:
                if any((way * np.array([corner, corner + v1, corner + v2, corner + v1 + v2])[:, axis] > at + 1e-6).any() for axis, way, at in limits):
                    continue
                q = points - corner
                a, b = q @ v1, q @ v2
                covered = (a >= 0) & (a <= v1 @ v1) & (b >= 0) & (b <= v2 @ v2)
                bad = 100 * (inside & ~covered).sum() + (outside & covered).sum()
                if best is None or bad < best[0]:
                    best = bad, corner, v1, v2
    assert best, 'there is no room for the zone of the mirror at %s' % middle.round(1)
    return best[1:]


def _overlap(a, b):
    """Whether two zones have ground in common."""
    corner, v1, v2 = a
    share = np.linspace(0.02, 0.98, 49)
    points = corner + np.outer(np.repeat(share, 49), v1) + np.outer(np.tile(share, 49), v2)
    q = points - b[0]
    return bool(any(((q @ b[1] > 0) & (q @ b[1] < b[1] @ b[1]) & (q @ b[2] > 0) & (q @ b[2] < b[2] @ b[2]))))


def _zone_has(line, point):
    """Whether a zone of a mirror line of the map has a point of the ground, as the game tests it."""
    v = [float(x) for x in line.split(',')]
    v1, v2 = 2 * np.array(v[3:5]), 2 * np.array(v[6:8])
    q = point - (np.array(v[:2]) - (v1 + v2) / 2)
    return bool(0 <= q @ v1 <= v1 @ v1 and 0 <= q @ v2 <= v2 @ v2)


def _replace(source, target):
    """os.replace, which Windows refuses for a moment while another run reads the target."""
    for _ in range(50):
        try:
            return os.replace(source, target)
        except PermissionError:
            time.sleep(0.1)
    os.replace(source, target)


class _Point:
    name, archive, position, rows, parts, collision, number = '', '', np.zeros(3), np.eye(3), [], None, None


def bend(thing, change):
    """A copy of a placed thing with every point moved by change(points in the coordinates of its room)."""
    parts = []
    for p in thing.parts:
        # Lamps are effects of the model, with their own positions. They have to move with the ceiling.
        extension = dff.move_effects(p, lambda points: thing.local(change(thing.world(points))))
        q = dff.Part(thing.local(change(thing.world(p.v))), p.t, p.mat, p.materials, p.uv, p.normal, p.day, p.night, p.name, extension, p.flags)
        q.render = p.render
        parts.append(q)
    c = None
    if thing.collision is not None:
        c = col.Collision(thing.name)
        t = thing.collision
        c.spheres = list(t.spheres)
        for box in t.boxes:
            corners = thing.local(change(thing.world(np.array([[box[i], box[j], box[k]] for i in (0, 3) for j in (1, 4) for k in (2, 5)]))))
            c.boxes.append(tuple(corners.min(0)) + tuple(corners.max(0)) + tuple(box[6:]))
        if len(t.t):
            c.add(thing.local(change(thing.world(t.v))), t.t, t.mat, t.light)
    return scene.Thing(thing.name, thing.archive, thing.position, thing.rows, parts, c, thing.number)


def lower_ceiling(floor, start, ceiling, new_ceiling):
    """For bend(): everything above `start` metres over the floor is squeezed, so that `ceiling` comes to `new_ceiling` metres."""
    k = (new_ceiling - start) / (ceiling - start)

    def change(v):
        v = np.array(v, float)
        h = v[:, 2] - floor
        v[:, 2] = floor + np.where(h > start, start + (h - start) * k, h)
        return v
    return change
