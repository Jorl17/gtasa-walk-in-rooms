"""Tests of the people of film.py with models of the game.   python kit/test_film.py"""
import sys

import numpy as np

import film

failed = []


def check(ok, what):
    print('ok    ' if ok else 'FAILED', what)
    failed.extend([] if ok else [what])


def widest(thing):
    """How far the hands are from the middle, seen from the front."""
    return max(np.abs(part.v[:, 1]).max() for part in thing.parts)


for model in ('cwmofr', 'cwmyhb2', 'wfyri', 'wmori', 'csclaude', 'pulaski'):  # their meshes lie in three different directions
    somebody = film.person(model, (10.0, 20.0, 5.0), (13.0, 20.0, 5.0))
    points = np.vstack([somebody.world(part.v) for part in somebody.parts])
    wide_x, wide_y, tall = np.ptp(points, axis=0)
    out, down = film.person(model, (0, 0, 0), (1, 0, 0), arms_down=False), film.person(model, (0, 0, 0), (1, 0, 0))
    check(widest(down) < widest(out) - 0.03 and all(len(a.v) == len(b.v) and np.array_equal(a.t, b.t) for a, b in zip(out.parts, down.parts)),
          '%s has the arms down: %.2f m to the side, and %.2f in the model file' % (model, widest(down), widest(out)))
    check(tall > 1.5 and tall > 1.5 * max(wide_x, wide_y), '%s stands: %.2f tall, %.2f by %.2f wide' % (model, tall, wide_x, wide_y))
    check(abs(points[:, 2].min() - 5.0) < 0.01, '%s has its feet on the given point' % model)
    check(wide_y > wide_x, '%s looks along x: the shoulders are across it' % model)

sys.exit('%d FAILED' % len(failed) if failed else 0)
