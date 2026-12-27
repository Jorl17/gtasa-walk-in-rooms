"""The exact place of every guest in a finished package.   python kit/guests.py <mod folder>

The places give the point of a guest at the floor or 1 m above it, and for somebody who sits the middle of the seat. The game would lift him
onto his chair, because a chair is solid. Here we measure the floor and the seat in the finished models and write into
AppRecipes.RoomLife.ini where the middle of the body must be. The add-on holds people who sit at that point, so nothing moves them.

Guest1=model, type, clerk, x, y, z, heading[, animation file, motion[, 1 for somebody whom the add-on holds]]"""
import math
import multiprocessing
import os
import re
import sys

import numpy as np

import assets
import dff
import seats
import ways

NEAR = 70               # metres to the middle of a model that can reach into the room
AROUND = 2.2            # metres around a guest that we look at
SEAT = 0.28, 1.0        # metres over the floor, the height of a seat or a stool
INTO = 0.15             # metres from the middle of a seat, forward or back, where somebody sits
TURNED = 10             # degrees. Somebody who sits turned more than this gets the direction of his chair.
ON_SEAT = 0.09          # metres from the top of a seat to the hips
SCRIPT_HIPS = -0.83     # metres from the middle of the body to the hips, in the motions of restql_seat and police_seat
SAME = 0.17             # metres between two measurements of one floor


def body_in(motion):
    """(height, metres ahead) of the hips, from the middle of the person as the game keeps it, for motions of people on a seat. The
    numbers are in the animation files."""
    if motion.startswith('OFF_Sit'):
        return -0.40, 0
    if motion.startswith('FF_Sit'):
        return -0.72, -0.05
    return {'SEAT_idle': (-0.54, -0.51), 'Seat_talk_02': (-0.53, -0.54), 'LOU_Loop': (-0.41, 0.03)}.get(motion)


class Package:
    def __init__(self, folder):
        self.folder, self.meshes = folder, {}
        lines = [l.split(',') for l in open(folder + '/data/maps/ar_rooms.ipl') if l.count(',') == 10 and l.split(',')[0].strip().isdigit()]
        self.placed = [(q[1].strip().lower(), [float(v) for v in q[6:10]]) for q in lines]
        self.at = np.array([[float(v) for v in q[3:6]] for q in lines])

    def mesh(self, name):
        if name not in self.meshes:
            path = '%s/models/gta3.img/%s.dff' % (self.folder, name)
            b = open(path, 'rb').read() if os.path.exists(path) else assets.files().get(name + '.dff')
            self.meshes[name] = np.vstack([p.v[p.t] for p in dff.read(b)])
        return self.meshes[name]

    def around(self, at):
        """The triangles of our models near a point, (n,3,3)."""
        out = [np.zeros((0, 3, 3))]
        for i in np.nonzero(np.hypot(*(self.at[:, :2] - at[:2]).T) < NEAR)[0]:
            name, quaternion = self.placed[i]
            t = (self.mesh(name).reshape(-1, 3) @ assets.matrix(quaternion) + self.at[i]).reshape(-1, 3, 3)
            out.append(t[((t.min(1) < at + (AROUND, AROUND, AROUND)) & (t.max(1) > at - (AROUND, AROUND, 1.7))).all(1)])
        return np.vstack(out)


def heights(tri, x, y, low, high):
    """The heights of the faces above or below a point."""
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    size = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    ok = abs(size) > 1e-6
    size = np.where(ok, size, 1)
    u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (y - a[:, 1]) * (c[:, 0] - a[:, 0])) / size
    v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])) / size
    z = (a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2]))[ok & (u >= 0) & (v >= 0) & (u + v <= 1)]
    return sorted(z[(z > low) & (z < high)])


def floor_at(tri, at):
    """The height of the floor for a point that is at the floor or 1 m above it, or None."""
    found = [z for dx, dy in ((0, 0), (0.25, 0.25), (0.25, -0.25), (-0.25, 0.25), (-0.25, -0.25)) for z in heights(tri, at[0] + dx, at[1] + dy, at[2] - 1.7, at[2] + 0.35)]
    groups = [[z for z in found if abs(z - wanted) < SAME] for wanted in (at[2] - 1, at[2])]
    best = max(groups, key=len)
    if best:
        return best[len(best) // 2]
    return found and min(found) or None


def ahead_of(heading):
    return np.array([-math.sin(math.radians(heading)), math.cos(math.radians(heading))])


def _on_seat(tri, at, heading, motion):
    """The middle of the body and the direction of somebody who sits, or None when no seat is under him."""
    hips, ahead = body_in(motion)
    look, best = ahead_of(heading), None
    levels = heights(tri, at[0], at[1], at[2] - 1.7, at[2] + 0.35)
    for floor in levels:
        wrong = min(abs(at[2] - floor), abs(at[2] - 1 - floor))
        for seat in seats.find(tri, lambda q, floor=floor: np.full(np.shape(q)[:-1], floor)):
            away = math.hypot(*(seat.at[:2] - at[:2]))
            if away < 0.6 and (best is None or away + 0.3 * wrong < best[0]):
                best = away + 0.3 * wrong, seat
    move = 0
    if best:
        seat = best[1]
        top = seat.at[2]
        if look @ seat.front < math.cos(math.radians(TURNED)):
            look = seat.front
            heading = math.degrees(math.atan2(-look[0], look[1])) % 360
        now = (at[:2] - seat.at[:2]) @ look
        move = min(max(now, -INTO), INTO) - now
    else:
        found = [z for z in levels if SEAT[0] < z - levels[0] < SEAT[1]]
        if not found:
            return None
        top = found[-1]
    return np.array([*(at[:2] + look * (move - ahead)), top + ON_SEAT - hips]), heading


def exact(package, line):
    """The line of a guest with his exact place, and a note when we could not measure it."""
    q = [v.strip() for v in line.split(',')]
    at, heading, motion = np.array([float(v) for v in q[3:6]]), float(q[6]), q[8] if len(q) > 8 else ''
    tri, held, note = package.around(at), False, None
    if body_in(motion):
        found = _on_seat(tri, at, heading, motion)
        if found:
            (at, heading), held = found, True
        else:  # the seat can be in the model of the building, or the place gives the point before the seat
            note = 'no seat under him'
    if not held:
        floor = floor_at(tri, at)
        if floor is None:
            note = 'no floor under him'
        at = np.array([at[0], at[1], at[2] if floor is None else floor + 1])
    return ', '.join([*q[:3], *('%.2f' % v for v in at), '%g' % round(heading), *q[7:9], *(['1'] if held else [])]), note


def script_seat(package, line):
    """The middle of the body of somebody whom a script puts on a seat, or None for a spot where people stand."""
    at = np.array([float(v) for v in line.split(',')])
    found = heights(package.around(at), at[0], at[1], at[2] - 1.8, at[2] + 0.2)
    seat = [z for z in found if SEAT[0] < z - found[0] < SEAT[1]]
    if not seat or at[2] - found[0] < 1.2:  # the scripts give 1 m above the floor, or 1 m above the seat
        return None
    return '%.2f, %.2f, %.2f' % (at[0], at[1], seat[-1] + ON_SEAT - SCRIPT_HIPS)


def _visitors(folder, section, lines):
    """The lines with the ways of those who leave: visitors who stand. The first `Staff` people work there and stay."""
    numbers = lambda text: [float(v) for v in text.split(',')]
    staff = int((re.search(r'(?m)^Staff=(\d+)', section) or [0, 0])[1])
    who = [n for n, line in enumerate(lines) if n >= staff and not line.endswith(', 1')]
    if not who:
        return []
    out, room = [], numbers(re.search(r'(?m)^Room=([^\r\n]*)', section)[1])
    way = ways.Ways(ways.Town(folder), room, [numbers(o) for o in re.findall(r'(?m)^Opening\d+=([^\r\n]*)', section)])
    for n in who:
        points = way.out(numbers(','.join(lines[n].split(',')[3:6])))
        out.append((n, points and 'GuestWay%d=%s' % (n + 1, ', '.join('%.2f, %.2f, %.2f' % tuple(p) for p in points))))
    return out


def _place(job):
    folder, name, lines, spots, section = job
    package = Package(folder)
    found = [exact(package, line) for line in lines]
    return name, found, [s for s in (script_seat(package, line) for line in spots) if s], _visitors(folder, section, [line for line, _ in found])


def measure(folder):
    path = folder + '/AppRecipes.RoomLife.ini'
    text = open(path, newline='').read()
    sections = re.split(r'(?m)^(?=\[)', text)
    jobs = [(folder, i, re.findall(r'(?m)^Guest\d+=([^\r\n]*)', s), re.findall(r'(?m)^ScriptSpot\d+=([^\r\n]*)', s), s) for i, s in enumerate(sections) if s.startswith('[Place')]
    assert not any(line.count(',') > 8 for _, _, lines, _, _ in jobs for line in lines), 'the guests of this package have their exact places already'
    with multiprocessing.Pool(6) as pool:
        leave = 0
        for i, lines, chairs, going in pool.imap_unordered(_place, [j for j in jobs if j[2] or j[3]]):
            name = re.search(r'(?m)^Name=(\w+)', sections[i])[1]
            for n, way in going:
                if way:
                    leave += 1
                    sections[i] = re.sub(r'(?m)^(Guest%d=.*)$' % (n + 1), lambda m: m[1] + '\n' + way, sections[i], count=1)
                else:
                    print('note: %s, guest %d: no way to the street, so he stays' % (name, n + 1))
            for n, chair in enumerate(chairs):
                sections[i] = re.sub(r'(?m)^(Script=.*)$', r'\1\nScriptSeat%d=%s' % (n + 1, chair), sections[i], count=1)
            for n, (line, note) in enumerate(lines):
                sections[i] = re.sub(r'(?m)^Guest%d=[^\r\n]*' % (n + 1), 'Guest%d=%s' % (n + 1, line), sections[i])
                if note:
                    print('note: %s, guest %d: %s. Look at him in the game' % (name, n + 1, note))
    print('%d visitors can leave' % leave)
    with open(path, 'w', newline='') as f:
        f.write(''.join(sections))


if __name__ == '__main__':
    measure(sys.argv[1].rstrip('/'))
