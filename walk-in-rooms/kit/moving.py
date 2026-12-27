"""Things that turn: the blade of a saw, a fan under the ceiling, the pole of a barber. The add-on in room-life turns them."""
import numpy as np


def turn(place, thing, axis, speed, hours=(0, 24)):
    """thing: a model of its own from place.make, with its origin in the axis. axis: 'x', 'y' or 'z' of the model. speed: degrees in a second,
    about 200 for a fan under the ceiling, 90 for the pole of a barber and 1300 for a saw. hours: as for music.add().

    The collision does not turn, and neither does the light on the model."""
    assert axis in 'xyz' and speed, 'use one axis and a speed'
    assert thing in place.new, 'the thing needs a model of its own: place.make, or place.model for a thing of the game'
    v = np.vstack([p.v for p in thing.parts])
    others = [k for k in range(3) if k != 'xyz'.index(axis)]
    assert (abs(v.min(0) + v.max(0))[others] < 0.06 + 0.1 * np.ptp(v, axis=0)[others]).all(), 'the origin is not in the axis, so the thing would swing around'
    # pack.py leaves the models in place.films as they are.
    place.films = getattr(place, 'films', []) + [{'model': thing.number, 'at': [float(q) for q in thing.position], 'axis': axis, 'speed': speed, 'hours': list(hours)}]


def settings(places):
    """The sections of AppRecipes.RoomLife.ini. places: the contents of the place.json files."""
    turns = [(p['name'], f) for p in places for f in p.get('music', []) if 'axis' in f]
    return ''.join('; %s\n[Turn%d]\nModel=%d\nPoint=%.3f, %.3f, %.3f\nTurn=%s, %g\nHours=%s\n\n' % (
        name, n + 1, f['model'], *f['at'], f['axis'], f['speed'], ', '.join('%g' % h for h in f['hours'])) for n, (name, f) in enumerate(turns))
