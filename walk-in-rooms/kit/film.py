"""A film on a screen: stills from the world of the game, at night, with lamps, people and cars. The add-on in room-life shows one
after the other.

    set_ = film.Set((x, y, z))
    picture = set_.still(eye, target, lamps=[film.Lamp(point)], things=[film.person('cwmofr', (x, y, z), looks_at)])
    film.show(p, screen, [(picture, 6), ...], light=(x, y, z), reach=9)"""
import math
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageFilter

import dff
import scene

WARM, HEADLIGHT, TAIL_LIGHT = (255, 170, 80), (235, 235, 255), (255, 30, 15)
MOONLIGHT = np.array((0.13, 0.17, 0.27))


@dataclass
class Lamp:
    """at: a world point. reach: metres until half of the light is left. glow: metres of the bright spot, 0 for a lamp that nobody sees.
    room: (low, high) of the only space that it lights. towards: a point in the middle of its beam, for headlights."""
    at: tuple
    colour: tuple = WARM
    reach: float = 3.0
    glow: float = 0.0
    room: tuple = None
    towards: tuple = None


class Set:
    """A place of the game, from which the stills are taken."""

    def __init__(self, middle, radius=220):
        self.things = [t for t in scene.around(*middle[:2], radius) if t.parts]

    def ground(self, x, y, top=1000.0):
        """The highest solid height at a point, below `top`."""
        best = None
        for t in self.things:
            tri = t.solid()
            if not len(tri):
                continue
            near = ((tri[:, :, :2].min(1) <= (x, y)) & (tri[:, :, :2].max(1) >= (x, y))).all(1)
            for a, b, c in tri[near]:
                m = np.array([(b - a)[:2], (c - a)[:2]]).T
                if abs(np.linalg.det(m)) < 1e-6:
                    continue
                u, v = np.linalg.solve(m, np.array((x, y)) - a[:2])
                z = a[2] + u * (b - a)[2] + v * (c - a)[2]
                if u >= 0 and v >= 0 and u + v <= 1 and z < top and (best is None or z > best):
                    best = z
        return best

    def still(self, eye, target, lamps=(), things=(), size=(512, 256), fov=60, moon=1.0, seed=1):
        """moon: how much light there is without any lamp."""
        w, h = 2 * size[0], 2 * size[1]
        colour, depth = scene.view(self.things + list(things), eye, target, (w, h), fov)
        eye, target = np.asarray(eye, float), np.asarray(target, float)
        forward = (target - eye) / np.linalg.norm(target - eye)
        right = np.cross(forward, (0, 0, 1))
        right /= np.linalg.norm(right)
        above = np.cross(right, forward)
        focal = w / 2 / math.tan(math.radians(fov) / 2)
        x, y = np.meshgrid((np.arange(w) + 0.5 - w / 2) / focal, (h / 2 - np.arange(h) - 0.5) / focal)
        rays = forward + x[..., None] * right + y[..., None] * above
        sky = depth > 1e8
        points = eye + rays * np.where(sky, 0, depth)[..., None]
        surface = colour.astype(float) / 255
        # Which way each point looks, from its neighbours in the picture.
        across, down = np.gradient(points, axis=1), np.gradient(points, axis=0)
        facing = np.cross(down, across)
        facing /= np.linalg.norm(facing, axis=2)[..., None] + 1e-9
        light = np.broadcast_to(MOONLIGHT * moon, surface.shape).copy()
        for lamp in lamps:
            light += self._light(lamp, points, facing)
        out = surface * light
        rng = np.random.default_rng(seed)
        height = np.clip(rays[..., 2] / np.linalg.norm(rays, axis=2), 0, 1)[..., None]
        night = np.array((0.075, 0.10, 0.17)) * (1 - 0.6 * height) * moon + (rng.random((h, w, 1)) > 0.9993) * 0.5 * moon
        out = np.where(sky[..., None], night, out)
        for lamp in lamps:
            out += self._glow(lamp, eye, (right, above, forward), focal, depth, w, h)
        image = Image.fromarray((np.clip(1 - np.exp(-1.9 * out), 0, 1) * 255).astype(np.uint8)).resize(size, Image.LANCZOS)
        return _like_film(image, rng)

    @staticmethod
    def _light(lamp, points, facing):
        away = points - np.asarray(lamp.at, float)
        distance = np.linalg.norm(away, axis=2)
        strength = 1.9 / (1 + (distance / lamp.reach) ** 2)
        strength *= 0.06 + 0.94 * np.clip(-(away * facing).sum(2) / (distance + 1e-6) * 1.3, 0, 1)
        if lamp.towards is not None:
            beam = np.asarray(lamp.towards, float) - lamp.at
            strength *= np.clip((away @ beam / np.linalg.norm(beam) / (distance + 1e-6) - 0.72) / 0.2, 0, 1)
        if lamp.room is not None:
            strength *= ((points > lamp.room[0]) & (points < lamp.room[1])).all(2)
        return strength[..., None] * np.array(lamp.colour) / 255

    @staticmethod
    def _glow(lamp, eye, camera, focal, depth, w, h):
        if not lamp.glow:
            return 0
        x, y, z = (np.asarray(lamp.at, float) - eye) @ np.stack(camera, 1)
        if z < 0.5:
            return 0
        px, py, size = w / 2 + focal * x / z, h / 2 - focal * y / z, max(focal * lamp.glow / z, 2.5)
        i, j = int(np.clip(py, 0, h - 1)), int(np.clip(px, 0, w - 1))
        if depth[max(i - 2, 0):i + 3, max(j - 2, 0):j + 3].max() < z - 0.4:
            return 0  # something stands before it
        gx, gy = np.meshgrid(np.arange(w) - px, np.arange(h) - py)
        r = np.hypot(gx, gy) / size
        return (1.6 * np.exp(-r ** 2) + 0.30 / (1 + (r / 2.2) ** 2.4))[..., None] * np.array(lamp.colour) / 255


def _like_film(image, rng):
    """The look of an old print: darker corners and grain."""
    a = np.asarray(image.filter(ImageFilter.GaussianBlur(0.35)), float)
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    a *= np.clip(1.12 - 0.55 * (((x - w / 2) / (0.62 * w)) ** 2 + ((y - h / 2) / (0.62 * h)) ** 2), 0.2, 1.1)[..., None]
    a += rng.normal(0, 5, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def person(model, at, looks_at, arms_down=True):
    """Somebody who stands with their feet at the point `at` and looks at another point. In the model files the arms stand out from the
    body. arms_down=False leaves them there, for a place that gives the arms a pose of its own."""
    thing = _placed(model, at, looks_at, 0.0)
    if arms_down:
        for part in thing.parts:
            part.v = _with_arms_down(part.v.copy())
    return thing


SHOULDER = 0.19, 0.45  # metres to the side and up from the origin of a person
HANGING = 11  # degrees between an arm that hangs and the body


def _with_arms_down(v):
    """The points of a standing person with the arms turned down around the shoulders. x is the front, y the side and z the height."""
    for side in (-1, 1):
        out, up = side * v[:, 1] - SHOULDER[0], v[:, 2] - SHOULDER[1]
        arm = np.clip((out + 0.02) / 0.1, 0, 1) * ((v[:, 2] > -0.3) & (v[:, 2] < 0.55))  # less near the shoulder, so nothing tears
        if not arm.any():
            continue
        hand = np.argmax(out * (arm > 0))
        turn = max(0.0, math.atan2(out[hand], -up[hand]) - math.radians(HANGING)) * arm
        v[:, 1] = side * (SHOULDER[0] + out * np.cos(turn) + up * np.sin(turn))
        v[:, 2] = SHOULDER[1] + up * np.cos(turn) - out * np.sin(turn)
    return v


def car(model, at, looks_at, paint=(74, 44, 34)):
    """A car on the ground, with its front to the point `looks_at`."""
    thing = _placed(model, at, looks_at, 90.0)
    for part in thing.parts:
        for m in part.materials:
            if tuple(m['colour'][:3]) in ((60, 255, 0), (255, 0, 175)):  # the colours that the game replaces by the paint
                m['colour'] = (*paint, 255)
            elif not m['texture'] or m['texture'].startswith('vehicle'):
                m['colour'] = (70, 74, 82, 255)  # windows, bumpers and lamps, which are white in the file
    return thing


def _placed(model, at, looks_at, front):
    a = math.atan2(looks_at[1] - at[1], looks_at[0] - at[0]) - math.radians(front)
    thing = scene.Thing(model, model, (0, 0, 0), np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1.0))))
    low = min(p.v[:, 2].min() for p in thing.parts)
    thing.position = np.array((at[0], at[1], at[2] - low), float)
    return thing


def show(place, screen, stills, light, reach):
    """screen: the model of the screen, which has one texture and nothing else. stills: (picture, seconds) of the film, which begins again
    after its end. light: a local point before the screen, from where the film lights the people within `reach` metres."""
    assert len(screen.parts) == 1 and len(screen.parts[0].materials) == 1 and 2 <= len(stills) <= 16, 'a screen has one part with one texture'
    names = []
    for i, (picture, seconds) in enumerate(stills):
        names.append(place.texture('%s_%d' % (place.archive[:20], i + 1), picture, plain=True))
    # Place.save keeps the textures that a model names. No face uses these materials, so they are not in the model of the game.
    screen.parts[0].materials += [dff.material(n) for n in names]
    v = np.vstack([screen.world(q.v) for q in screen.parts])
    place.films = getattr(place, 'films', []) + [{
        'model': screen.number, 'screen': [float(x) for x in v.mean(0)], 'light': [float(x) for x in place.world(light)[0]], 'reach': reach,
        'stills': [[n, seconds, *_light_of(picture)] for n, (picture, seconds) in zip(names, stills)]}]


def _light_of(picture):
    """The colour of the light that a picture throws into the room."""
    middle = np.asarray(picture.convert('RGB'), float).mean((0, 1))
    return [int(min(255, 40 + 2.2 * c)) for c in middle]


def settings(places):
    """The sections of AppRecipes.RoomLife.ini. places: the contents of the place.json files."""
    films = [(p['name'], f) for p in places for f in p.get('music', []) if 'stills' in f]
    out = ''
    for n, (name, f) in enumerate(films):
        out += '[Film%d]\nName=%s\nModel=%d\nScreen=%.2f, %.2f, %.2f\nLight=%.2f, %.2f, %.2f, %.1f\n' % (n + 1, name, f['model'], *f['screen'], *f['light'], f['reach'])
        out += ''.join('Still%d=%s, %g, %d, %d, %d\n' % (i + 1, *s) for i, s in enumerate(f['stills'])) + '\n'
    return out
