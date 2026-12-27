"""Test of alike.py with made-up pictures.   python test_alike.py"""
import numpy as np

import alike


def squares(n, one=(200, 190, 170), two=(120, 150, 130), size=64):
    y, x = np.mgrid[0:size, 0:size] * n // size
    noise = np.random.default_rng(1).integers(-6, 7, (size, size, 1))
    return np.clip(np.where(((x + y) % 2 == 1)[..., None], one, two) + noise, 0, 255).astype(np.uint8)


planks = np.repeat(np.random.default_rng(2).integers(90, 150, (1, 64, 3)), 64, 0).astype(np.uint8)
for what, picture, wanted in (('2 x 2 squares', squares(2), True), ('8 x 8 squares', squares(8), True), ('one colour', squares(2, (150, 150, 150), (150, 150, 150)), False),
                              ('planks', planks, False)):
    got = alike.checked(picture)
    print('%s: %s, %s' % ('ok' if got == wanted else 'FAILED', what, got))
    assert got == wanted
