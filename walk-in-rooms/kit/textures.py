"""Textures that the game does not find, or that let the ground shine through a floor."""
import numpy as np

import assets
import txd


def in_game(place, thing):
    """The archives in which the game looks for the textures of a model: the one in its line of the map files, and the parents of it."""
    archive = thing.archive if thing in place.new or thing in place.doors + place.swapped else assets.models()[thing.number][1]
    out = []
    while archive:
        out.append(archive.lower())
        archive = assets.parents().get(archive.lower())
    return out


def missing(place):
    """The game draws a texture that it cannot find in plain white. Textures that are missing in the original model as well do not count."""
    out = []
    for t in place.new + list(place.changed.values()):
        archives = in_game(place, t)
        ours = {name for a in archives for name in txd.load(a)} | _of_original(place, t)
        for name in sorted({m['texture'] for p in t.parts for m in p.materials if m['texture']} - ours):
            out.append('texture: %s uses %s, and the game does not find it in %s. It would be white' % (t.name, name, ' or '.join(archives)))
    return out


def _of_original(place, thing):
    """The textures that the original of a changed building has, whether they exist or not."""
    if thing not in place.changed.values():
        return set()
    return {m['texture'] for p in place.in_game.parts for m in p.materials}


def thin_floors(place, least=1.0):
    """Floors with a texture that is partly see-through, at least `least` square metres of it."""
    out = []
    for t in place.new:
        for p in t.parts:
            tri = place.building.local(t.world(p.v))[p.t]
            up = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            size = np.linalg.norm(up, axis=1)
            flat = up[:, 2] > 0.95 * size
            for i, m in enumerate(p.materials):
                area = size[flat & (p.mat == i)].sum() / 2
                pixels = txd.image(t.archive, m['texture']) if m['texture'] and area > least else None
                if pixels is not None and pixels[..., 3].mean() < 250:
                    out.append('texture: %s is see-through (%d of 255), and %s has %.0f square metres of floor with it' % (
                        m['texture'], pixels[..., 3].mean(), t.name, area))
    return out
