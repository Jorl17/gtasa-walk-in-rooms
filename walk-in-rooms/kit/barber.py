"""A barber shop in a room of our own, with the haircut of the script BARB.

BARB places the chair, the barber, CJ and its cameras at fixed points of the barber room of the game. Open San Andreas moves all of
them together with the zone of the shop, by one turn and one offset. So a room of any plan works, as long as the chair stands where
these points expect it and they have free space around them.

`turn` below is the direction in the frame of the building, in degrees, that the person in the chair looks to, towards the mirror."""
import math

import numpy as np

import col
import scene
import sets

# The same points are in each barber room of the game, moved by this much from the points of the room BARBERS.
ROOMS = {'BARBERS': (0.0, 0.0), 'BARBER2': (6.987, -61.401), 'BARBER3': (0.371, -31.421)}
# The interior of each room, and the model of the barber that BARB creates in it.
AREAS = {'BARBERS': 2, 'BARBER2': 3, 'BARBER3': 12}
SELLERS = {'BARBERS': 156, 'BARBER2': 177, 'BARBER3': 176}

# The points of BARB in the room BARBERS. CHAIR is the middle of the chair, at the height that the zone of the shop uses as anchor.
FLOOR_Z = 1000.8
CHAIR = np.array((413.543, -18.907, 1001.477))
BARBER = (414.327, -18.002, 1000.86)        # where the barber stands, looking to the right of the person in the chair
START = (414.300, -19.900, 1000.806)        # where CJ stands before he sits down
CAMERAS = (((412.001, -19.802, 1001.765), (412.850, -19.275, 1001.797)), ((414.933, -18.448, 1002.286), (414.056, -18.796, 1001.955)),
           ((412.649, -19.708, 1001.992), (413.358, -19.005, 1002.043)), ((414.551, -20.877, 1001.405), (414.057, -20.025, 1001.578)),
           ((412.516, -21.745, 1001.946), (412.944, -20.841, 1001.963)))
AISLE = (411.957, -19.779, 1000.836)        # behind the chair, on the way out
DOOR = (411.795, -23.300, 1000.836)         # at the door of the room


class Barber:
    """The barber part of one place.

    room: the barber room that the teleport of the building led to. chair: the local point on the floor under the chair of the script.
    turn: see the text of this file."""

    def __init__(self, place, room, chair, turn):
        self.place, self.room, self.turn = place, room, float(turn)
        self.offset = np.array((*ROOMS[room], 0.0))
        self.floor = float(chair[2])
        self.local_chair = np.array((chair[0], chair[1], self.floor + CHAIR[2] - FLOOR_Z))
        a = math.radians(turn)
        self.forward, self.left = np.array((math.cos(a), math.sin(a), 0.0)), np.array((-math.sin(a), math.cos(a), 0.0))

    def local(self, point):
        """A point of the script, given in the room BARBERS, in the frame of the building."""
        d = np.asarray(point, float) - CHAIR
        return self.local_chair + d[0] * self.forward + d[1] * self.left + (0, 0, d[2])

    def interior(self, point):
        """The same point in the room of this shop."""
        return np.asarray(point, float) + self.offset

    def chair(self):
        """The chair of the game in which the script sits CJ, taken out of the room BARBER2, at the place of the script.
        Call it before the zone, as it sets place.zone_numbers."""
        p = self.place
        anchor = CHAIR + (*ROOMS['BARBER2'], 0.0)
        source = next(t for t in p.interior(418.65, -78, 1001, 20, 3) if t.name == 'cj_ab_barber2_2')
        parts = []
        for part in source.parts:
            world = source.world(part.v)
            faces = [f for f in range(len(part.t))
                     if (part.texture(f) or '').startswith('barberschr') and world[part.t[f]][:, 1].mean() < -79.2]
            if faces:
                q = part.keep(faces)
                q.v = source.world(q.v) - anchor
                q.render = part.render
                parts.append(q)
        v = np.vstack([q.v for q in parts])
        low, high = v.min(0), v.max(0)
        c = col.Collision('new', 0)
        c.boxes.append((*map(float, low), *map(float, high), 0, 0, 187, 0))
        thing = scene.Thing('chair', source.archive, anchor, np.eye(3), parts, c, source.number)
        at = p.put([thing], self.turn, anchor, self.local_chair)[0]
        # p.put() added it to the room. p.model() gives our part of the model its own number.
        p.model(at)
        # p.put() works with the room BARBER2. The zone needs the numbers of the room of this shop.
        interior = self.interior(CHAIR)
        p.zone_numbers = 'Rotation=%.3f\nAnchor=%.4f,%.4f,%.4f, %.4f,%.4f,%.4f' % (
            (self.angle() % 360,) + tuple(interior) + tuple(p.world(self.local_chair)[0]))
        self.thing = at
        return at

    def angle(self):
        """The turn from the room of the game into the world."""
        rows = self.place.building.rows
        return math.degrees(math.atan2(rows[0, 1], rows[0, 0])) + self.turn

    def another_chair(self, at):
        """A second chair of the same model, at a local point on the floor."""
        first, p = self.thing, self.place
        local = np.array((at[0], at[1], self.local_chair[2]))
        chair = scene.Thing(first.name, first.archive, p.world(local)[0], first.rows, first.parts, first.collision, first.number,
                            first.quaternion)
        chair.flags = first.flags
        p.room.append(chair)
        return chair

    def customer(self, chair_at):
        """(local point, local direction of looking) for a person who sits in a chair with the animation HAIRCUTS, BRB_SIT_LOOP.
        The animation moves the body from this point into the chair."""
        d = np.asarray(START) - CHAIR
        point = np.array((chair_at[0], chair_at[1], self.floor)) + d[0] * self.forward + d[1] * self.left
        return point, -self.forward

    def mirror(self, name, low, high, wall):
        """A real mirror on a wall that the person in the chair looks at. low, high: (along, height) of two corners, `along` measured
        from the chair of the script towards the left of the person in it. wall: how far in front of the chair the wall is.
        It makes the plain pane that is seen while the mirror is off."""
        p = self.place
        p.texture('barbersmir1', like=('genintintbarbera', 'barbersmir1'))
        s = sets.Set(p, 'mirror', (0, 0, 0), -90, 0)

        def point(along, height, out):
            q = self.local_chair + (wall - out) * self.forward + along * self.left
            return (q[0], q[1], height)

        corners = [(low[0], low[1]), (high[0], low[1]), (high[0], high[1]), (low[0], high[1])]
        # The pane is see-through, so a plain grey face stands behind it.
        s.mesh.face([point(a, z, 0.004) for a, z in corners], -self.forward, sets.STEEL, (175, 185, 190), fit=True)
        s.mesh.make()
        glass = sets.Mesh(s)
        glass.face([point(a, z, 0.010) for a, z in corners], -self.forward, 'barbersmir1', fit=True)
        glass.make(glass=True)
        # For someone who looks into it, the left of the person in the chair is on the left.
        quad = [point(high[0], low[1], 0.025), point(low[0], low[1], 0.025), point(low[0], high[1], 0.025), point(high[0], high[1], 0.025)]
        p.mirror(name, p.world(np.array(quad)), 6.0)

    def zone(self, box, door, name=None):
        """The sections for Open San Andreas. box: the text of the zone box. door: the local point inside the street door."""
        p, room = self.place, self.room
        name = name or p.name
        outside, inside = self.interior(DOOR), p.world(door)[0]
        barber = self.interior(BARBER)
        sub = 'Sub1Box=%.2f,%.2f, %.2f,%.2f\nSub1Anchor=%.4f,%.4f,%.4f, %.4f,%.4f,%.4f' % (
            outside[0] - 0.06, outside[1] - 0.06, outside[0] + 0.06, outside[1] + 0.06, *outside, *inside)
        return '''[Zone.%s]
Interior=%s
Area=%d
Shop=%s
Box=%s
%s
%s
Virtual=BARB
Aware=INTMAN
Preview1=%d, %.3f,%.3f,%.2f, 180
Preview1Anim=HAIRCUTS, BRB_LOOP
PreviewRadius=80
''' % (name, room, AREAS[room], room, box, p.zone_numbers, sub, SELLERS[room], *barber)

    def views(self, skip=()):
        """(eye, target) of each camera of the script, in the world."""
        return [(self.place.world(self.local(e))[0], self.place.world(self.local(t))[0]) for e, t in CAMERAS]

    def check(self, low, high, door):
        """Problems of the points of the script: a camera outside the room (low, high: local corners), something between a camera and
        its target, or something where the barber, CJ or the way to the door need the floor."""
        p, out = self.place, []
        solid = np.vstack([t.world(q.v)[q.t] for t in p.room if t is not getattr(self, 'thing', None) for q in t.parts
                           if not (getattr(t, "flags", 0) & 4)])
        for i, (eye, target) in enumerate(CAMERAS):
            at = self.local(eye)
            if not ((at > low) & (at < high)).all():
                out.append('barber: camera %d is outside the room, at %s' % (i + 1, at.round(2)))
            a, b = p.world(at)[0], p.world(self.local(target))[0]
            hit = _ray(solid, a, b - a)
            if hit < 1:
                out.append('barber: camera %d does not see its target, something is %.2f m in front of it' % (i + 1, hit * np.linalg.norm(b - a)))
        aisle, door = self.local(AISLE), np.array((door[0], door[1], self.floor))
        ways = [('barber', self.local(BARBER), self.local(BARBER)), ('start of CJ', self.local(START), self.local(START)),
                ('way to the door', aisle, door)]
        for what, a, b in ways:
            a, b = np.array((a[0], a[1], self.floor)), np.array((b[0], b[1], self.floor))
            for t in p.room:
                if t is getattr(self, 'thing', None):
                    continue
                c = t.collision
                for box in (c.boxes if c is not None else []):
                    corners = p.building.local(t.world(np.array([[box[x], box[y], box[z]] for x in (0, 3) for y in (1, 4) for z in (2, 5)])))
                    lo, hi = corners.min(0) - (0.25, 0.25, 0), corners.max(0) + (0.25, 0.25, 0)
                    if hi[2] < self.floor + 0.2 or lo[2] > self.floor + 1.7:
                        continue
                    points = a + np.linspace(0, 1, 60)[:, None] * (b - a)
                    if ((points[:, :2] > lo[:2]) & (points[:, :2] < hi[:2])).all(1).any():
                        out.append('barber: %s needs the floor where %s stands, near %s' % (what, t.name, ((lo + hi) / 2).round(1)))
        return out


def _ray(triangles, start, direction):
    """How far along `direction` (1 is its whole length) the first triangle is, or 1."""
    a, e1, e2 = triangles[:, 0], triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]
    h = np.cross(direction, e2)
    det = (e1 * h).sum(1)
    ok = np.abs(det) > 1e-9
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = start - a
    u = (s * h).sum(1) * inv
    q = np.cross(s, e1)
    v = (q @ direction) * inv
    t = (e2 * q).sum(1) * inv
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.01) & (t < 0.999)
    return float(t[hit].min()) if hit.any() else 1.0
