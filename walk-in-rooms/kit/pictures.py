"""Real pictures for posters, calendars, photos and maps: taken from the game instead of drawn by hand.

    photo(eye, target, size)          a photo of a place in the world, for example Mount Chiliad or a building
    state_map(low, high, size)        a part of the map of the game, between two world points
    crop(archive, texture, box)       a part of a texture of the game, for example a face or a product"""
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

import assets
import scene
import txd


def photo(eye, target, size=(512, 384), radius=250, fov=60, old=False, lod=False):
    """Everything around the target, as the game places it. old=True gives a brown photo of earlier days."""
    middle = (np.asarray(eye, float) + target) / 2
    things = [t for t in scene.around(middle[0], middle[1], radius, lod=lod) if t.parts]
    w, h = size
    im = scene.picture(things, eye, target, (w * 2, h * 2), fov).resize(size, Image.LANCZOS)
    # The renderer paints the sky in one colour. A real one is lighter near the horizon.
    a = np.asarray(im).astype(float)
    sky = (abs(a - (150, 185, 215)) <= 3).all(2)
    down = np.linspace(0, 1, h)[:, None, None]
    a = np.where(sky[..., None], (95, 140, 195) * (1 - down) + np.array((225, 230, 232)) * down, a)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    im = ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.15)).enhance(1.12)
    if old:
        im = ImageOps.colorize(ImageOps.grayscale(im), (45, 30, 18), (242, 226, 190)).filter(ImageFilter.GaussianBlur(0.6))
    return im


def state_map(low=(-3000, -3000), high=(3000, 3000), size=(1024, 1024)):
    """The map of the game, from its 144 radar pictures, at their full size."""
    first = txd.decode(next(iter(txd.load('radar00').values())))
    n = first.size[0]
    whole = Image.new('RGB', (12 * n, 12 * n))
    for i in range(144):
        tile = txd.load('radar%02d' % i)
        if tile:
            whole.paste(txd.decode(next(iter(tile.values()))).convert('RGB').resize((n, n)), ((i % 12) * n, (i // 12) * n))
    at = lambda x, y: ((x + 3000) / 500 * n, (3000 - y) / 500 * n)
    (x0, y1), (x1, y0) = at(*low), at(*high)
    return whole.crop(tuple(round(v) for v in (x0, y0, x1, y1))).resize(size, Image.LANCZOS)


def on_map(x, y, low, high, size):
    """Where a world point is on state_map(low, high, size), to write a name there."""
    return (x - low[0]) / (high[0] - low[0]) * size[0], (high[1] - y) / (high[1] - low[1]) * size[1]


def crop(archive, texture, box=None, size=None):
    """box: left, top, right, bottom as shares of the texture, 0 to 1."""
    entries = txd.load(archive)
    while texture.lower() not in entries and assets.parents().get(archive.lower()):
        archive = assets.parents()[archive.lower()]
        entries = txd.load(archive)
    im = txd.decode(entries[texture.lower()]).convert('RGBA')
    if box:
        im = im.crop(tuple(round(v * im.size[k % 2]) for k, v in enumerate(box)))
    return im.resize(size, Image.LANCZOS) if size else im
