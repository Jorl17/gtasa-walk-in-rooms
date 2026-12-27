"""The projection house of the drive-in in Bone County, which nobody could enter.

The last owner still shows a film every evening, although nobody has come for years. The small square windows that the
building has towards the screen are the ports of two projectors. West of a partition is the projection room, east of it his
snack counter, the armchair in which he sleeps, and a small screen on which a romance on a train runs.

The big screen outside stays as it is: a mod of this installation (Animated Movie Theater) already plays a film on it at
night. Frame of the building: x along the front (+ east), y from the screen side (-) to the back (+)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import film
import life
import moving
import pictures
import scene
import sets
from place import Place

p = Place('DriveIn', 'drvin_projhut', (110.6, 1109.5), 19680)
B = p.building
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'DriveIn')
PHOTOS = os.path.join(OUT, 'photos')
os.makedirs(PHOTOS, exist_ok=True)

F = 0.0                                                 # the floor. The ground around is at -0.12.
CEIL = 2.30
OUTER = (-4.99, -2.49, 5.01, 2.51)                      # the walls of the hut
LEFT, FRONT, RIGHT, BACK = -4.89, -2.39, 4.91, 2.41     # the walls of the room
PART = (-1.47, -1.35)                                   # the partition of the projection room
PASSAGE = (-0.45, 0.75)                                 # the open way through it
DOOR_TOP = F + 2.07
SOUTH_DOOR, EAST_DOOR = (-0.645, 0.245), (-0.455, 0.435)
NORTH_DOORS = ((-3.475, -2.585), (0.515, 1.405))
WINDOW = (1.45, 4.16, 0.86, 1.78)
# The four ports, where the building has painted small windows: (x0, x1, z0, z1). Each projector has one for its beam and a
# higher one through which the owner watches.
PORTS = ((-4.70, -4.43, 1.37, 1.63), (-4.28, -4.02, 1.07, 1.34), (-2.84, -2.57, 1.37, 1.63), (-2.42, -2.16, 1.07, 1.34))
BEAMS = (-4.15, -2.29)                                  # the x of the two projectors
LENS = 1.21


def world(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- textures
rng = np.random.default_rng(7)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def aged(colour, size, grain=7):
    a = np.full((size[1], size[0], 3), colour, float) + rng.normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def lines(picture, rows, face='arialbd'):
    """rows: (y as a share of the height, text, height of the letters as a share, colour)."""
    d = ImageDraw.Draw(picture)
    w, h = picture.size
    for y, text, tall, colour in rows:
        f = font(int(tall * h), face)
        assert d.textlength(text, font=f) <= 0.92 * w, text
        d.text((w / 2, y * h), text, font=f, fill=colour, anchor='mm')
    return picture


for name, archive in (('mp_apt1_woodpanel', 'contachou1_lae2'), ('mp_diner_woodwall', 'rybath'), ('cj_wood1', 'contachou1_lae2'),
                      ('metalic_64', 'contachou1_lae2'), ('cj_white_wall2', 'genintint711_1'), ('mcstraps_wall2', 'svcunthoose'),
                      ('mp_cop_floor2', 'genintintsex'), ('mp_motel_carpet1', 'dr_gsnew')):
    p.texture(name, like=(archive, name))
WOOD, METAL, WHITE = 'cj_wood1', 'metalic_64', 'cj_white_wall2'

TITLES = ('MOON OVER TIERRA ROBADA', 'THE WIDOW\'S RANCH', 'TWO TICKETS WEST', 'DUST AND LACE', 'THE NIGHT FREIGHT',
          'CACTUS WALTZ', 'RETURN TO BONE COUNTY', 'LAST TRAIN, SADDLE FLAT')
tape = Image.new('RGB', (256, 256))
for i, title in enumerate(TITLES):
    tape.paste(lines(aged((226, 214, 176), (256, 32), 9), [(0.52, title, 0.45, (40, 32, 26))], 'comicbd'), (0, 32 * i))
p.texture('dr_tape', tape)

# The board with the letters of the last programme. Some have fallen off.
board = aged((22, 22, 24), (512, 384), 3)
d = ImageDraw.Draw(board)
for y in range(14, 384, 24):
    d.line((8, y + 17, 504, y + 17), fill=(52, 52, 56), width=2)
letters = random.Random(4)
for row, (text, tall, gone) in enumerate((('TONIGHT', 62, ()), ('THE LAST TRAIN', 44, (10,)), ('TO SADDLE FLAT', 44, (12,)),
                                          ('AT SUNDOWN', 40, (4,)), ('$2 A CAR', 46, ()))):
    f = font(tall)
    x, y = 256 - d.textlength(text, font=f) / 2, 52 + 70 * row
    for i, letter in enumerate(text):
        if i not in gone:
            slip = 9 if (row, i) == (0, 5) else letters.randint(-2, 2)
            d.text((x, y + slip), letter, font=f, fill=(238, 234, 220), anchor='lm')
        x += d.textlength(letter, font=f)
p.texture('dr_board', board.resize((512, 512), Image.LANCZOS))
fallen = Image.new('RGB', (128, 32), (30, 30, 32))
for i, letter in enumerate('IAOA'):
    ImageDraw.Draw(fallen).text((16 + 32 * i, 17), letter, font=font(26), fill=(238, 234, 220), anchor='mm')
p.texture('dr_fallen', fallen)

p.texture('dr_popcorn', lines(aged((150, 30, 26), (256, 64), 5), [(0.53, 'HOT POPCORN', 0.45, (246, 222, 140))]))
p.texture('dr_price', lines(aged((232, 224, 196), (128, 128), 6), [(0.25, 'POPCORN', 0.17, (130, 30, 24)), (0.48, '50c', 0.26, (30, 26, 24)),
                                                                  (0.76, 'SPRUNK', 0.17, (130, 30, 24)), (0.9, 'sold out', 0.11, (30, 26, 24))]))
p.texture('dr_caption', lines(aged((236, 230, 210), (512, 64), 5), [(0.5, 'All 200 places taken. June 1968.', 0.52, (38, 34, 52))], 'Inkfree'))
p.texture('dr_note', lines(aged((238, 228, 150), (128, 128), 5), [(0.2, 'Reel 2', 0.2, (30, 40, 90)), (0.45, 'jumps at', 0.19, (30, 40, 90)),
                                                                 (0.66, 'the kiss.', 0.19, (30, 40, 90)), (0.87, 'Fix it!', 0.17, (150, 30, 30))], 'Inkfree'))

# A calendar of 1992 with a picture of the desert of the game.
CACHE = os.path.join(PHOTOS, 'desert.png')
if not os.path.exists(CACHE):
    pictures.photo((60, 1150, 30), (-60, 1190, 24), (256, 192)).save(CACHE)
calendar = Image.new('RGB', (256, 384), (236, 232, 220))
calendar.paste(Image.open(CACHE), (0, 0))
d = ImageDraw.Draw(calendar)
d.text((128, 216), 'JULY 1992', font=font(30), fill=(140, 30, 24), anchor='mm')
for day in range(31):
    col_, row = (day + 3) % 7, (day + 3) // 7
    d.text((26 + 34 * col_, 250 + 26 * row), str(day + 1), font=font(17), fill=(36, 32, 30), anchor='mm')
p.texture('dr_calendar', calendar.resize((256, 256), Image.LANCZOS))


def all_taken():
    """The photograph of the evening when all 200 places were taken: the parking lot of the game, full of its old cars."""
    cache = os.path.join(PHOTOS, 'all_taken.png')
    if not os.path.exists(cache):
        cars = {}
        for name in ('glendale', 'greenwoo', 'tampa', 'oceanic', 'clover', 'majestic', 'sabre', 'bravura'):
            cars[name] = scene.Thing(name, name, (0, 0, 0))
        paints = ((150, 40, 34), (44, 70, 110), (210, 200, 176), (60, 90, 66), (40, 40, 44), (170, 130, 60), (120, 150, 160))
        choose = random.Random(68)
        things = [t for t in scene.around(110, 1075, 170) if t.parts]
        count = 0
        for row in range(10):
            y = 1040.0 + 5.6 * row
            for i in range(20):
                x = 75.0 + 3.6 * i + choose.uniform(-0.2, 0.2)
                base = cars[choose.choice(list(cars))]
                paint = choose.choice(paints)
                parts = []
                for part in base.parts:
                    materials = []
                    for m in part.materials:
                        m = dict(m)
                        if tuple(m['colour'][:3]) in ((60, 255, 0), (255, 0, 175)):
                            m['colour'] = (*paint, 255)
                        elif not m['texture'] or m['texture'].startswith('vehicle'):
                            m['colour'] = (70, 74, 82, 255)
                        materials.append(m)
                    parts.append(dff.Part(part.v, part.t, part.mat, materials, part.uv, part.normal, part.day, part.night))
                # The fronts of the cars are at +y of their files, and they look at the screen at -y.
                car = scene.Thing(base.name, base.name, (x, y, 13.35), np.array(((-1, 0, 0), (0, -1, 0), (0, 0, 1.0))), parts, base.collision)
                things.append(car)
                count += 1
        assert count == 200
        # The kit does not read the materials of the screen's face, so we lay a white one over it.
        face = np.array(((101.8, 1024.08, 14.75), (119.8, 1024.08, 14.75), (119.8, 1024.08, 23.35), (101.8, 1024.08, 23.35)))
        white = dff.Part(face - (110.8, 1024.0, 12.65), np.array(((0, 1, 2), (0, 2, 3))), np.array((0, 0)),
                         [{'texture': '', 'colour': (250, 250, 250, 255)}], np.zeros((4, 2)), None,
                         np.full((4, 4), 255, np.uint8), np.full((4, 4), 255, np.uint8))
        things.append(scene.Thing('face', 'face', (110.8, 1024.0, 12.65), np.eye(3), [white], None))
        picture = scene.picture(things, (135, 1126, 40), (108, 1045, 17), (1280, 800), 58).resize((512, 320), Image.LANCZOS)
        g = np.asarray(picture.convert('L'), float)
        g = np.clip((g - 110) * 1.15 + 125, 0, 255)[..., None] / 255 * (238, 216, 178) + (12, 8, 4)
        g += rng.normal(0, 5, (320, 512, 1))
        Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).save(cache)
    return Image.open(cache)


p.texture('dr_taken', all_taken().resize((512, 256), Image.LANCZOS), plain=True)

# ---------------------------------------------------------------------------------------------------- the film inside
# A romance on a train, photographed on a straight stretch of the railway of the game and made to look like an old print.
RAIL = np.array((608.6, 1289.1, 10.85))
ALONG = np.array((69.3, 40.6, 0.0)) / np.linalg.norm((69.3, 40.6, 0.0))
SOUTH = np.array((ALONG[1], -ALONG[0], 0.0))


def film_stills():
    there = film.Set(tuple(RAIL), radius=260)
    grain = np.random.default_rng(3)

    def at(along, side, up=0.0):
        return RAIL + ALONG * along + SOUTH * side + (0, 0, up)

    def floor(along, side):
        q = at(along, side)
        z = there.ground(q[0], q[1], RAIL[2] + 2)
        return np.array((q[0], q[1], RAIL[2] - 0.2 if z is None else z))

    def coach(name, along, paint=(96, 40, 34)):
        a = math.atan2(ALONG[1], ALONG[0]) - math.pi / 2
        t = scene.Thing(name, name, (0, 0, 0), np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1.0))))
        t.parts = [t.parts[2], t.parts[4], t.parts[5]]   # the body without the wheels, whose places dff.read loses
        for part in t.parts:
            for m in part.materials:
                if tuple(m['colour'][:3]) in ((60, 255, 0), (255, 0, 175)):
                    m['colour'] = (*paint, 255)
                elif not m['texture'] or m['texture'].startswith('vehicle'):
                    m['colour'] = (60, 62, 70, 255)
        t.position = at(along, 0, 2.55 if name == 'streak' else 2.85)
        return t

    def train(d):                                       # the engine leads towards +along
        return [coach('streak', d + 20), coach('streakc', d, (120, 96, 66)), coach('streakc', d - 21.5, (120, 96, 66))]

    def person(model, along, side, look):
        return film.person(model, floor(along, side), floor(*look), arms_down=False)

    def old_print(picture):
        g = np.clip((np.asarray(picture.convert('L'), float) - 115) * 1.18 + 128, 0, 255)
        a = g[..., None] / 255 * np.array((236.0, 214, 176)) + np.array((14.0, 8, 4))
        h, w = g.shape
        y, x = np.mgrid[0:h, 0:w]
        a *= np.clip(1.12 - 0.55 * (((x - w / 2) / (0.62 * w)) ** 2 + ((y - h / 2) / (0.62 * h)) ** 2), 0.2, 1.05)[..., None]
        a += grain.normal(0, 6, (h, w, 1))
        for scratch in grain.integers(0, w, 2):
            a[:, scratch] += 35
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    def photograph(eye, target, things, fov):
        colour, depth = scene.view(there.things + things, eye, target, (1024, 512), fov)
        down = np.linspace(0, 1, 512)[:, None, None]
        sky = np.array((150.0, 165, 190)) * (1 - down) + np.array((235, 225, 205)) * down
        a = np.where((depth > 1e8)[..., None], sky, colour.astype(float))
        return old_print(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((512, 256), Image.LANCZOS))

    def card(*rows):
        picture = aged((22, 18, 14), (512, 256), 6)
        d = ImageDraw.Draw(picture)
        d.rectangle((14, 14, 497, 241), outline=(214, 196, 150), width=2)
        d.rectangle((22, 22, 489, 233), outline=(150, 134, 100), width=1)
        for i, (text, size) in enumerate(rows):
            d.text((256, 128 + 48 * i - 24 * (len(rows) - 1)), text, font=font(size, 'georgia'), fill=(236, 222, 182), anchor='mm')
        return picture

    her, him = 'wfyri', 'wmyri'
    z = floor(0, 6)[2] - RAIL[2]
    return [
        card(('THE LAST TRAIN', 40), ('TO SADDLE FLAT', 40)),
        photograph(at(48, 26, 7), at(0, 0, 2), train(-4), 50),
        photograph(at(6.5, 9.5, z + 1.7), at(0, 3, z + 1.1), train(-6) + [person(her, 1, 4.0, (8, 9))], 45),
        photograph(at(9, 8.5, z + 1.6), at(1, 4, z + 1.0), train(-6) + [person(her, 1.0, 4.0, (-6, 4.5)), person(him, -2.6, 4.6, (1, 4))], 45),
        photograph(at(0.3, 8.6, z + 1.55), at(0.3, 4, z + 1.34), train(-6) + [person(her, 0.9, 4.2, (-0.4, 4.4)), person(him, -0.3, 4.4, (0.9, 4.2))], 34),
        photograph(at(-1.0, 5.6, z + 1.62), at(1.0, 4.2, z + 1.55), train(-6) + [person(her, 1.0, 4.2, (-1.0, 5.6))], 34),
        card(('"Will you write to me?"', 34)),
        photograph(at(2.4, 5.8, z + 1.68), at(-0.3, 4.4, z + 1.55), train(-6) + [person(him, -0.3, 4.4, (2.4, 5.8))], 34),
        photograph(at(-14, 15, z + 3.2), at(14, 0, 2), train(14) + [person(him, -0.3, 4.4, (20, 3))], 55),
        photograph(at(-7, 8, z + 1.8), at(8, 2, z + 1.0), train(52) + [person(him, 0.0, 4.4, (30, 2))], 50),
        card(('THE END', 52)),
    ]


NAMES = [os.path.join(PHOTOS, 'film%02d.png' % i) for i in range(11)]
if not all(os.path.exists(n) for n in NAMES):
    for name, still in zip(NAMES, film_stills()):
        still.save(name)
STILLS = [(Image.open(n).convert('RGB'), seconds) for n, seconds in zip(NAMES, (5, 7, 5, 5, 6, 5, 4, 5, 6, 6, 6))]
p.texture('dr_film', STILLS[0][0], plain=True)

# Posters of old films, made from two stills of the romance.
for name, still, title, small in (('dr_poster1', 4, 'TWO TICKETS WEST', 'She had one. He had the other.'),
                                  ('dr_poster2', 1, 'THE NIGHT FREIGHT', 'It stops for nobody')):
    poster = aged((222, 204, 160), (256, 384), 6)
    poster.paste(STILLS[still][0].crop((40, 0, 472, 256)).resize((232, 138)), (12, 34))
    lines(poster, [(0.63, title.rsplit(' ', 1)[0], 0.065, (150, 34, 24)), (0.73, title.rsplit(' ', 1)[1], 0.095, (150, 34, 24)),
                   (0.86, small, 0.032, (40, 32, 26)), (0.94, 'IN COLOR', 0.045, (40, 32, 26))], 'georgiab')
    p.texture(name, poster.resize((256, 512), Image.LANCZOS), plain=True)

# ---------------------------------------------------------------------------------------------------- the hut
# The holes: (axis of the wall, outer plane, inner plane, from, to, z0, z1).
HOLES = [(1, OUTER[1], FRONT, x0, x1, z0, z1) for x0, x1, z0, z1 in PORTS]
HOLES += [(1, OUTER[1], FRONT, *SOUTH_DOOR, F, DOOR_TOP), (1, OUTER[1], FRONT, *WINDOW)]
HOLES += [(0, OUTER[2], RIGHT, *EAST_DOOR, F, DOOR_TOP)]
HOLES += [(1, OUTER[3], BACK, a, b, F, DOOR_TOP) for a, b in NORTH_DOORS]

cuts = [((x0, -2.55, z0), (x1, -2.45, z1)) for x0, x1, z0, z1 in PORTS]
cuts += [((-0.675, -2.55, -0.2), (0.275, -2.30, 1.915)), ((SOUTH_DOOR[0], -2.55, -0.2), (SOUTH_DOOR[1], -2.30, DOOR_TOP)),
         ((WINDOW[0], -2.55, WINDOW[2]), (WINDOW[1], -2.45, WINDOW[3])),
         ((4.80, -0.485, -0.2), (5.07, 0.465, 1.915)), ((4.80, EAST_DOOR[0], -0.2), (5.07, EAST_DOOR[1], DOOR_TOP))]
cuts += [((a, 2.45, -0.2), (b, 2.56, DOOR_TOP)) for a, b in NORTH_DOORS]
parts = p.building.parts
for low, high in cuts:
    parts = [cut.part(q, low, high) for q in parts]
# The collision of the hut is one solid box. Our walls replace it below the roof.
solid = cut.collision(p.building.collision, (-5.015, -2.50, -0.2), (5.015, 2.52, 2.32))
p.change_building(parts, solid)


# ---------------------------------------------------------------------------------------------------- the room
def new_set(label, seed):
    s = sets.Set(p, label, (0, 0, 0), 270, seed)  # turned like this, a set has the coordinates of the building
    return s, s.mesh


room_set, room = new_set('room', 1)


def wall(axis, at, facing, span, holes, texture, tile=1.4, colour=(255, 255, 255), light=None, panel=False):
    """A wall face at `at` of `axis`, along the other axis, without the holes (from, to, z0, z1). panel: the texture stands once
    from the floor to the ceiling."""
    side = 1 - axis
    along = sorted({*span} | {min(max(h[i], span[0]), span[1]) for h in holes for i in (0, 1)})
    up = sorted({F, CEIL} | {min(max(h[i], F), CEIL) for h in holes for i in (2, 3)})
    normal = np.zeros(3)
    normal[axis] = facing
    for s0, s1 in zip(along, along[1:]):
        for z0, z1 in zip(up, up[1:]):
            if s1 - s0 < 1e-3 or z1 - z0 < 1e-3 or any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                continue
            q = np.zeros((4, 3))
            q[:, axis] = at
            q[:, side] = [s0, s1, s1, s0]
            q[:, 2] = [z0, z0, z1, z1]
            uv = [(v[side] / tile, (CEIL - v[2]) / (CEIL - F) if panel else -v[2] / tile) for v in q]
            room.face(q, normal, texture, colour, light=light if light else (0.93 if axis == 1 else 0.83), uv=uv)


def solid_wall(axis, a, b, span, holes):
    """The collision of a wall between the planes a and b, around its holes."""
    side = 1 - axis
    along = sorted({*span} | {min(max(h[i], span[0]), span[1]) for h in holes for i in (0, 1)})
    up = sorted({-0.12, CEIL} | {min(max(h[i], -0.12), CEIL) for h in holes for i in (2, 3)})
    for s0, s1 in zip(along, along[1:]):
        for z0, z1 in zip(up, up[1:]):
            if s1 - s0 < 1e-3 or z1 - z0 < 1e-3 or any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                continue
            low, high = [0, 0, z0], [0, 0, z1]
            low[axis], high[axis] = min(a, b), max(a, b)
            low[side], high[side] = s0, s1
            room.solid(low, high)


def holes_of(axis, outer):
    return [(h[3], h[4], h[5] if h[5] != F else -0.12, h[6]) for h in HOLES if h[0] == axis and h[1] == outer]


PLASTER = ('mcstraps_wall2', (150, 150, 140))           # the projection room is painted dark
for axis, inner, outer, facing, (a, b) in ((1, FRONT, OUTER[1], 1, (LEFT, RIGHT)), (1, BACK, OUTER[3], -1, (LEFT, RIGHT)),
                                           (0, LEFT, OUTER[0], 1, (FRONT, BACK)), (0, RIGHT, OUTER[2], -1, (FRONT, BACK))):
    holes = holes_of(axis, outer)
    if axis == 1:
        wall(axis, inner, facing, (a, PART[0]), holes, *PLASTER[:1], colour=PLASTER[1])
        wall(axis, inner, facing, (PART[1], b), holes, 'mp_apt1_woodpanel', panel=True)
    elif inner < 0:
        wall(axis, inner, facing, (a, b), holes, PLASTER[0], colour=PLASTER[1])
    else:
        wall(axis, inner, facing, (a, b), holes, 'mp_apt1_woodpanel', panel=True)
    solid_wall(axis, inner, outer, (a - 0.1, b + 0.1) if axis == 1 else (a, b), holes)

# The partition of the projection room.
gap = [(*PASSAGE, F, 2.07)]
wall(0, PART[0], -1, (FRONT, BACK), gap, PLASTER[0], colour=PLASTER[1])
wall(0, PART[1], 1, (FRONT, BACK), gap, 'mp_apt1_woodpanel', panel=True)
solid_wall(0, PART[0], PART[1], (FRONT, BACK), gap)
for y, n in ((PASSAGE[0], 1), (PASSAGE[1], -1)):
    room.face([(PART[0], y, F), (PART[1], y, F), (PART[1], y, 2.07), (PART[0], y, 2.07)], (0, n, 0), WOOD, (150, 110, 80))
room.face([(PART[0], PASSAGE[0], 2.07), (PART[1], PASSAGE[0], 2.07), (PART[1], PASSAGE[1], 2.07), (PART[0], PASSAGE[1], 2.07)],
          (0, 0, -1), WOOD, (150, 110, 80))
for x, out in ((PART[0], -1), (PART[1], 1)):            # the casing of the open way
    a, b = sorted((x, x + 0.015 * out))
    for y0, y1, z0, z1 in ((PASSAGE[0] - 0.07, PASSAGE[0], F, 2.14), (PASSAGE[1], PASSAGE[1] + 0.07, F, 2.14), (*PASSAGE, 2.07, 2.14)):
        room.box((a, y0, z0), (b, y1, z1), WOOD, (135, 96, 68))

# Floors and ceiling.
for x0, x1, texture, colour in ((LEFT, PART[0], 'mp_cop_floor2', (130, 128, 124)), (PART[0], RIGHT, 'mp_diner_woodwall', (170, 150, 130))):
    room.face([(x0, FRONT, F), (x1, FRONT, F), (x1, BACK, F), (x0, BACK, F)], (0, 0, 1), texture, colour, tile=1.8, light=0.95)
room.face([(LEFT, FRONT, CEIL), (RIGHT, FRONT, CEIL), (RIGHT, BACK, CEIL), (LEFT, BACK, CEIL)], (0, 0, -1), WHITE,
          (196, 188, 170), tile=2.4, light=0.82)
room.solid((-4.99, -2.49, -0.2), (5.01, 2.51, F))
room.solid((-4.99, -2.49, CEIL), (5.01, 2.51, CEIL + 0.02))

# The inner sides of the holes, and around the doors a frame of aluminium on the outside.
for axis, outer, inner, s0, s1, z0, z1 in HOLES:
    if (axis, z0, z1) == (1, WINDOW[2], WINDOW[3]):
        continue                                        # sets.window() lines its own hole
    side = 1 - axis
    door = z0 == F
    colour = (190, 192, 196) if door else (70, 66, 62)
    faces = [(side, s0, 1), (side, s1, -1), (2, z1, -1)] + ([] if door else [(2, z0, 1)])
    for k, value, n in faces:
        q = np.zeros((4, 3))
        free = [i for i in range(3) if i != k]
        box = {axis: sorted((outer, inner)), side: (s0, s1), 2: (z0, z1)}
        q[:, k] = value
        q[:, free[0]] = [box[free[0]][0], box[free[0]][1], box[free[0]][1], box[free[0]][0]]
        q[:, free[1]] = [box[free[1]][0], box[free[1]][0], box[free[1]][1], box[free[1]][1]]
        normal = np.zeros(3)
        normal[k] = n
        room.face(q, normal, METAL, colour)
    if door:
        out = 1 if outer > inner else -1
        reach = 0.05
        for a, b, c, d_ in ((s0 - reach, s0, -0.12, z1 + reach), (s1, s1 + reach, -0.12, z1 + reach), (s0, s1, z1, z1 + reach)):
            low, high = [0, 0, c], [0, 0, d_]
            low[axis], high[axis] = sorted((outer, outer + 0.018 * out))
            low[side], high[side] = a, b
            room.box(low, high, METAL, (185, 188, 192))
        low, high = [0, 0, -0.12], [0, 0, F]
        low[axis], high[axis] = sorted((outer, inner))
        low[side], high[side] = s0, s1
        room.box(low, high, METAL, (120, 120, 120), skip='z')

# The ports: a dark steel frame on the wall of the room, and glass.
for x0, x1, z0, z1 in PORTS:
    for low, high in (((x0 - 0.04, z0 - 0.04), (x0, z1 + 0.04)), ((x1, z0 - 0.04), (x1 + 0.04, z1 + 0.04)),
                      ((x0, z0 - 0.04), (x1, z0)), ((x0, z1), (x1, z1 + 0.04))):
        room.box((low[0], FRONT, low[1]), (high[0], FRONT + 0.015, high[1]), METAL, (80, 78, 74), skip='y')
    p.opening((x0, OUTER[1], z0), (x1, FRONT, z1))
room.make()
pane_set, pane = new_set('panes', 2)
for x0, x1, z0, z1 in PORTS:
    pane.face([(x0, -2.44, z0), (x1, -2.44, z0), (x1, -2.44, z1), (x0, -2.44, z1)], (0, -1, 0), 'a51_glass', fit=True)
    pane.solid((x0, -2.45, z0), (x1, -2.43, z1))
pane.make(glass=True)

sets.window(p, ((WINDOW[0] + WINDOW[1]) / 2, FRONT, F), 90, width=WINDOW[1] - WINDOW[0], sill=WINDOW[2], height=WINDOW[3] - WINDOW[2],
            wall=0.1, panes=3, frame=(190, 192, 196), drapes=None)

# The doors. Each handle is on the side where the building has painted it.
p.door('shop_narrow', (SOUTH_DOOR[1] + 0.03, -2.44, F), 180)
p.door('shop_narrow', (4.96, EAST_DOOR[1] + 0.03, F), 270)
for a, b in NORTH_DOORS:
    p.door('steel', (a - 0.03, 2.46, F), 0)

# ---------------------------------------------------------------------------------------------------- the projection room
gear_set, m = new_set('projectors', 3)
PAINT, BLACK, CHROME = (96, 112, 96), (34, 34, 36), (210, 212, 216)
for x in BEAMS:
    # Pedestal, head, lamp house with its chimney through the ceiling, and the lens before the lower port.
    m.box((x - 0.24, -2.02, F), (x + 0.24, -1.40, F + 0.07), METAL, BLACK)
    m.box((x - 0.10, -1.85, F + 0.07), (x + 0.10, -1.60, 0.98), METAL, PAINT)
    m.box((x - 0.13, -2.08, 0.98), (x + 0.11, -1.62, 1.36), METAL, PAINT)
    m.box((x - 0.19, -1.62, 1.03), (x + 0.15, -1.20, 1.42), METAL, (66, 76, 68))
    m.rod((x, -1.38, 1.42), (x, -1.38, CEIL), 0.075, METAL, (150, 150, 150))
    m.rod((x, -2.08, LENS), (x, -2.25, LENS), 0.055, METAL, BLACK, sides=10)
    m.rod((x, -2.25, LENS), (x, -2.28, LENS), 0.066, METAL, CHROME, sides=10)
    for y in (-1.90, -1.54):                            # the arms of the two reels, on the right side of the head
        m.rod((x + 0.11, -1.74, 1.3), (x + 0.15, y, 1.62), 0.018, METAL, BLACK, sides=5)
    m.rod((x - 0.14, -1.86, 1.1), (x - 0.19, -1.86, 1.1), 0.035, METAL, CHROME)   # the knob that frames the picture
    m.box((x - 0.06, -1.2, 1.12), (x + 0.06, -1.17, 1.3), METAL, (150, 40, 34))    # the switch box
    m.solid((x - 0.24, -2.28, F), (x + 0.24, -1.20, 1.42))

def spoked(mesh, centre=(0, 0, 0), size=1.0):
    """A reel of film with its axis along x: two flanges with a rim and three spokes."""
    at = lambda q: tuple(np.array(centre, float) + np.array(q, float) * (1, size, size))
    mesh.rod(at((-0.022, 0, 0)), at((0.022, 0, 0)), 0.135 * size, METAL, (44, 36, 32), sides=14)
    for side in (-0.028, 0.024):
        for k in range(14):
            a, b = k * math.tau / 14, (k + 1) * math.tau / 14
            ring = [at((side, r * math.cos(t), r * math.sin(t))) for r, t in ((0.155, a), (0.19, a), (0.19, b), (0.155, b))]
            mesh.face(ring, (1, 0, 0), METAL, CHROME)
            mesh.face(ring, (-1, 0, 0), METAL, CHROME)
        for k in range(3):
            t = k * math.tau / 3
            u, w = np.array((0, math.cos(t), math.sin(t))), np.array((0, -math.sin(t), math.cos(t)))
            strip = [at(np.array((side + 0.002, 0, 0)) + u * r + w * s_) for r, s_ in ((0, -0.018), (0.16, -0.012), (0.16, 0.012), (0, 0.018))]
            mesh.face(strip, (1, 0, 0), METAL, CHROME)
            mesh.face(strip, (-1, 0, 0), METAL, CHROME)
    mesh.rod(at((-0.04, 0, 0)), at((0.04, 0, 0)), 0.03 * size, METAL, BLACK)


# A bench along the west wall where films are spliced and wound back.
TOP = 0.88
m.box((LEFT, -0.45, TOP - 0.04), (-4.27, 1.15, TOP), WOOD, (185, 150, 110))
for y in (-0.41, 1.07):
    for x in (-4.87, -4.33):
        m.box((x, y, F), (x + 0.04, y + 0.04, TOP - 0.04), METAL, BLACK)
m.box((-4.85, -0.40, 0.30), (-4.33, 1.10, 0.33), WOOD, (150, 120, 90))
m.solid((LEFT, -0.45, F), (-4.27, 1.15, TOP))
for y in (-0.25, 0.95):                                 # the two rewinds with their reels
    m.box((-4.62, y - 0.03, TOP), (-4.54, y + 0.03, TOP + 0.16), METAL, BLACK)
    spoked(m, (-4.52, y, TOP + 0.2), 0.9)
m.box((-4.60, -0.25, TOP + 0.295), (-4.56, 0.95, TOP + 0.305), METAL, (44, 36, 32))    # the film between them
m.box((-4.48, 0.22, TOP), (-4.32, 0.46, TOP + 0.05), METAL, CHROME)                     # the splicer
m.box((-4.46, 0.30, TOP + 0.05), (-4.34, 0.36, TOP + 0.08), METAL, (150, 40, 34))
m.rod((-4.75, 0.55, TOP), (-4.75, 0.55, TOP + 0.35), 0.015, METAL, BLACK)               # a small lamp
m.rod((-4.75, 0.55, TOP + 0.35), (-4.62, 0.45, TOP + 0.33), 0.012, METAL, BLACK)
m.rod((-4.62, 0.45, TOP + 0.36), (-4.62, 0.45, TOP + 0.28), 0.03, METAL, (60, 90, 70), end_radius=0.075)
m.face([(-4.55, 0.55, TOP + 0.002), (-4.40, 0.55, TOP + 0.002), (-4.40, 0.70, TOP + 0.002), (-4.55, 0.70, TOP + 0.002)], (0, 0, 1),
       'dr_note', uv=[(1, 1), (1, 0), (0, 0), (0, 1)])
# A pegboard with empty reels above the bench.
m.box((LEFT, -0.35, 1.30), (LEFT + 0.02, 1.05, 1.95), WOOD, (120, 92, 66), skip='x')
for y, r in ((-0.1, 0.19), (0.35, 0.19), (0.78, 0.16)):
    spoked(m, (LEFT + 0.065, y, 1.62), r / 0.19)


def label(i, q, normal):
    """A strip of tape with a title. q: the lower left corner first, in a ring, as the reader sees it."""
    v0, v1 = i / 8 + 0.002, (i + 1) / 8 - 0.002
    m.face(q, normal, 'dr_tape', light=1.0, uv=[(0, v1), (1, v1), (1, v0), (0, v0)])


def can_shelf(x0, x1, seed):
    """Shelves on the back wall with cans of film: some stacked with a title on their rim, some on edge with a title on the face."""
    pick = random.Random(seed)
    for x in (x0, x1 - 0.03):
        m.box((x, BACK - 0.40, F), (x + 0.03, BACK, 1.95), METAL, (100, 104, 110))
    for z in (0.10, 0.62, 1.14, 1.66):
        m.box((x0 + 0.03, BACK - 0.40, z), (x1 - 0.03, BACK, z + 0.025), METAL, (120, 124, 130))
    m.solid((x0, BACK - 0.40, F), (x1, BACK, 1.95))
    silver = [(176, 178, 182), (140, 142, 146), (132, 118, 96)]
    for level, z in enumerate((0.125, 0.645, 1.165)):
        x = x0 + 0.24
        while x + 0.19 < x1 - 0.02:
            if level == 1:                              # on edge, the round face to the room
                m.rod((x, BACK - 0.36, z + 0.18), (x, BACK - 0.30, z + 0.18), 0.18, METAL, pick.choice(silver), sides=12)
                y = BACK - 0.362
                label(pick.randrange(8), [(x - 0.165, y, z + 0.155), (x + 0.165, y, z + 0.155), (x + 0.165, y, z + 0.205),
                                          (x - 0.165, y, z + 0.205)], (0, -1, 0))
            else:
                for k in range(pick.randint(2, 5)):
                    dx = pick.uniform(-0.02, 0.02)
                    m.rod((x + dx, BACK - 0.20, z + 0.065 * k), (x + dx, BACK - 0.20, z + 0.065 * k + 0.06), 0.18, METAL,
                          pick.choice(silver), sides=12)
                    y = BACK - 0.383
                    label(pick.randrange(8), [(x + dx - 0.12, y, z + 0.065 * k + 0.008), (x + dx + 0.12, y, z + 0.065 * k + 0.008),
                                              (x + dx + 0.12, y, z + 0.065 * k + 0.052), (x + dx - 0.12, y, z + 0.065 * k + 0.052)], (0, -1, 0))
            x += 0.40


can_shelf(LEFT, -3.62, 11)
can_shelf(-2.40, PART[0], 12)
# Cans that did not fit on the shelves, on the floor by the bench.
for k, (dx, dy) in enumerate(((0, 0), (0.02, 0.01), (-0.01, 0.02))):
    m.rod((-4.65 + dx, 1.40 + dy, F + 0.065 * k), (-4.65 + dx, 1.40 + dy, F + 0.065 * k + 0.06), 0.19, METAL, (150, 140, 120), sides=12)
m.solid((-4.84, 1.21, F), (-4.46, 1.59, F + 0.2))
# A red lamp over the passage, a fire extinguisher, a bucket of sand, and the clock that says when the film starts.
m.box((PART[0] - 0.09, 0.05, 2.14), (PART[0], 0.25, 2.26), WHITE, (210, 40, 30))
m.rod((PART[0] - 0.09, -0.75, 0.55), (PART[0] - 0.09, -0.75, 1.05), 0.075, METAL, (170, 36, 30), sides=10)
m.rod((PART[0] - 0.09, -0.75, 1.05), (PART[0] - 0.09, -0.75, 1.13), 0.025, METAL, BLACK)
m.rod((PART[0] - 0.2, -2.15, F), (PART[0] - 0.2, -2.15, F + 0.32), 0.12, METAL, (160, 40, 30), sides=10, end_radius=0.15)
m.make()

# The four reels turn while he shows the film. Each is a model of its own with its axis at x.
reel_set, _ = new_set('reels', 4)


def reel():
    one = sets.Mesh(reel_set)
    spoked(one)
    return one.part()


for x in BEAMS:
    for y, speed in ((-1.95, 90), (-1.49, 140)):
        thing = p.make([reel()], (x + 0.18, y, 1.62), name='ar_dr_reel%d' % p.used)
        moving.turn(p, thing, 'x', speed, hours=(20, 24))

# ---------------------------------------------------------------------------------------------------- the front room
# The snack counter before the window, with the till, one coin in its open drawer.
sets.counter(p, (2.75, -1.72, F), 90, width=2.0, height=0.95, front='mp_diner_woodwall', front_colour=(205, 180, 150),
             top_colour=(120, 40, 34), style='slats', till=False, items=())
front_set, m = new_set('front', 5)
C = 0.95                                                # the top of the counter
m.box((2.02, -1.55, C), (2.48, -1.17, C + 0.13), METAL, (120, 96, 60))                 # the body of the till
m.box((2.06, -1.42, C + 0.13), (2.44, -1.19, C + 0.30), METAL, (120, 96, 60))
m.box((2.10, -1.423, C + 0.21), (2.40, -1.42, C + 0.28), METAL, (40, 44, 40))          # its window with the price
for i in range(5):
    for j in range(3):
        x, y, z = 2.09 + 0.072 * i, -1.53 + 0.038 * j, C + 0.13 + 0.012 * j
        m.box((x, y, z), (x + 0.042, y + 0.028, z + 0.016), WHITE, (232, 226, 205), skip='z')
m.box((2.06, -1.82, C + 0.01), (2.44, -1.55, C + 0.025), METAL, (90, 74, 50))          # the open drawer
for low, high in (((2.06, -1.82), (2.44, -1.805)), ((2.06, -1.82), (2.075, -1.55)), ((2.425, -1.82), (2.44, -1.55)),
                  ((2.18, -1.805), (2.19, -1.55)), ((2.31, -1.805), (2.32, -1.55))):
    m.box((*low, C + 0.025), (*high, C + 0.065), METAL, (90, 74, 50), skip='z')
m.rod((2.25, -1.70, C + 0.025), (2.25, -1.70, C + 0.031), 0.018, METAL, (250, 205, 80), sides=10)     # the one coin
for k in range(6):                                      # paper bags for popcorn, waiting for guests
    m.box((3.05 + 0.004 * k, -1.50, C + 0.012 * k), (3.23 + 0.004 * k, -1.34, C + 0.012 * k + 0.009), WHITE,
          (236, 232, 222) if k % 2 else (190, 60, 50))
m.box((3.45, -1.24, C), (3.65, -1.22, C + 0.20), WOOD, (150, 110, 80))
m.face([(3.65, -1.218, C + 0.005), (3.45, -1.218, C + 0.005), (3.45, -1.218, C + 0.195), (3.65, -1.218, C + 0.195)], (0, 1, 0),
       'dr_price', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# A loudspeaker on the counter that he is repairing, with a screwdriver.


def speaker(x, y, z, turn_=0.0, colour=(150, 152, 150)):
    """One of the loudspeakers that hung on the window of a car, as a box with its grille and its cut cord."""
    c, s_ = math.cos(math.radians(turn_)), math.sin(math.radians(turn_))
    at = lambda u, v, w: (x + u * c - v * s_, y + u * s_ + v * c, z + w)
    for low, high, paint in (((-0.11, -0.07, 0), (0.11, 0.07, 0.09), colour), ((-0.07, -0.045, 0.09), (0.07, 0.045, 0.102), (60, 60, 62))):
        corners = [at(u, v, w) for w in (low[2], high[2]) for u, v in ((low[0], low[1]), (high[0], low[1]), (high[0], high[1]), (low[0], high[1]))]
        for ids in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            q = np.array([corners[i] for i in ids])
            out = q.mean(0) - np.mean(corners, 0)
            m.face(q, out, METAL, paint, light=1.0 if ids[0] == 4 and ids[1] == 5 else 0.85)
    m.rod(at(0.11, 0, 0.045), at(0.21, 0.05, 0.008), 0.007, METAL, (30, 30, 30), sides=4)


speaker(3.45, -1.55, C, 25)
m.rod((3.22, -1.66, C + 0.012), (3.34, -1.70, C + 0.012), 0.012, METAL, (200, 150, 40))
m.rod((3.34, -1.70, C + 0.012), (3.43, -1.73, C + 0.012), 0.005, METAL, CHROME, sides=4)

# The popcorn machine on its red cart, between the door and the window.
X0, X1, Y0, Y1 = 0.42, 1.14, FRONT + 0.02, -1.86
RED = (140, 14, 10)
m.box((X0, Y0, 0.28), (X1, Y1, 0.90), METAL, RED)
m.box((X0 - 0.02, Y0, 0.90), (X1 + 0.02, Y1 + 0.02, 0.93), METAL, CHROME)
for x in (X0 + 0.14, X1 - 0.14):                        # wheels
    m.rod((x, Y1 - 0.02, 0.16), (x, Y1 + 0.02, 0.16), 0.16, METAL, BLACK, sides=14)
    m.rod((x, Y1 + 0.02, 0.16), (x, Y1 + 0.03, 0.16), 0.05, METAL, (250, 205, 80), sides=8)
    m.box((x - 0.02, Y0 + 0.03, F), (x + 0.02, Y0 + 0.08, 0.28), METAL, BLACK)
for x in (X0, X1 - 0.03):
    for y in (Y0 + 0.01, Y1 - 0.03):
        m.box((x, y, 0.93), (x + 0.03, y + 0.03, 1.55), METAL, CHROME)
m.box((X0 - 0.02, Y0, 1.55), (X1 + 0.02, Y1 + 0.02, 1.71), METAL, RED)
m.face([(X1, Y1 + 0.022, 1.56), (X0, Y1 + 0.022, 1.56), (X0, Y1 + 0.022, 1.70), (X1, Y1 + 0.022, 1.70)], (0, 1, 0), 'dr_popcorn',
       light=1.2, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
kx, ky = (X0 + X1) / 2, (Y0 + Y1) / 2
m.rod((kx, ky, 1.42), (kx, ky, 1.55), 0.008, METAL, CHROME, sides=4)
m.rod((kx, ky, 1.24), (kx, ky, 1.42), 0.11, METAL, (190, 170, 130), sides=10)            # the kettle
pop = random.Random(9)
for k in range(110):                                    # popcorn in the case, and a few in the air under the kettle
    if k < 102:
        x, y = pop.uniform(X0 + 0.07, X1 - 0.07), pop.uniform(Y0 + 0.08, Y1 - 0.08)
        z = 0.95 + pop.uniform(0, 0.13) * (1 - abs(x - kx) / 0.5)
    else:
        x, y, z = kx + pop.uniform(-0.15, 0.15), ky + pop.uniform(-0.1, 0.1), pop.uniform(1.12, 1.24)
    colour = (250, pop.randint(222, 242), pop.randint(140, 195))
    r = [pop.uniform(0.016, 0.03) for _ in range(6)]
    tips = [np.array(q) for q in ((r[0], 0, 0), (0, r[1], 0), (-r[2], 0, 0), (0, -r[3], 0))]
    for i in range(4):
        for top in (np.array((0, 0, r[4])), np.array((0, 0, -r[5]))):
            tri = [tips[i] + (x, y, z), tips[(i + 1) % 4] + (x, y, z), top + (x, y, z)]
            m.face(tri, np.mean(tri, 0) - (x, y, z), WHITE, colour, light=1.1 if top[2] > 0 else 0.9)
m.solid((X0 - 0.02, Y0, F), (X1 + 0.02, Y1 + 0.03, 1.71))

# The board with the last programme, on the partition, and the letters that fell off it on the floor below.
x = PART[1]
m.box((x, -2.20, 0.93), (x + 0.03, -0.66, 2.07), WOOD, (90, 62, 44), skip='x')
m.face([(x + 0.032, -2.14, 0.98), (x + 0.032, -0.72, 0.98), (x + 0.032, -0.72, 2.02), (x + 0.032, -2.14, 2.02)], (1, 0, 0), 'dr_board',
       light=1.0, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
for i, (fx, fy, a) in enumerate(((-1.18, -1.55, 20), (-1.02, -1.15, -50), (-1.22, -0.95, 100), (-0.95, -1.75, 160))):
    c, s_ = math.cos(math.radians(a)) * 0.07, math.sin(math.radians(a)) * 0.07
    q = [(fx - c + s_, fy - s_ - c, 0.004), (fx + c + s_, fy + s_ - c, 0.004), (fx + c - s_, fy + s_ + c, 0.004), (fx - c - s_, fy - s_ + c, 0.004)]
    m.face(q, (0, 0, 1), 'dr_fallen', light=1.0, uv=[(i / 4, 1), ((i + 1) / 4, 1), ((i + 1) / 4, 0), (i / 4, 0)])


def framed(axis, at, facing, centre, z, width, height, texture, frame=(110, 78, 52), border=0.045):
    """A picture on a wall. at: the plane of the wall. facing: 1 or -1 along the axis. centre: along the wall."""
    side = 1 - axis
    normal = np.zeros(3)
    normal[axis] = facing

    def point(s_, zz, out):
        q = [0, 0, zz]
        q[axis], q[side] = at + facing * out, s_
        return tuple(q)
    low, high = [0, 0, z - height / 2 - border], [0, 0, z + height / 2 + border]
    low[axis], high[axis] = sorted((at, at + facing * 0.025))
    low[side], high[side] = centre - width / 2 - border, centre + width / 2 + border
    m.box(low, high, WOOD, frame)
    # The reader's left: -x on a wall that faces -y, +x when it faces +y, and along y for the walls along y.
    left = -1 if (axis == 1 and facing < 0) or (axis == 0 and facing > 0) else 1
    a, b = centre + left * width / 2, centre - left * width / 2
    if axis == 0:
        a, b = centre - facing * width / 2, centre + facing * width / 2
    else:
        a, b = centre + facing * width / 2, centre - facing * width / 2
    m.face([point(a, z - height / 2, 0.027), point(b, z - height / 2, 0.027), point(b, z + height / 2, 0.027), point(a, z + height / 2, 0.027)],
           normal, texture, light=1.0, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])


# The photograph of the full evening, with a slip of paper under it.
framed(1, BACK, -1, 3.70, 1.55, 1.36, 0.80, 'dr_taken')
framed(1, BACK, -1, 3.70, 1.01, 0.90, 0.11, 'dr_caption', (226, 220, 200), 0.008)
framed(0, PART[1], 1, 1.45, 1.52, 0.55, 0.92, 'dr_poster1')
framed(1, BACK, -1, -0.45, 1.55, 0.50, 0.84, 'dr_poster2')
for x in (-1.12, 0.22):
    m.box((x, 2.04, F), (x + 0.06, 2.36, 0.42), METAL, BLACK)
m.box((-1.18, 2.00, 0.42), (0.34, 2.38, 0.46), WOOD, (165, 125, 90))
m.box((-1.18, 2.37, 0.66), (0.34, BACK, 0.86), WOOD, (165, 125, 90), skip='Y')
m.rod((0.12, 2.18, 0.46), (0.12, 2.18, 0.56), 0.04, WHITE, (190, 40, 34), sides=10)      # a cup that somebody forgot
m.solid((-1.18, 2.00, F), (0.34, BACK, 0.46))
framed(0, RIGHT, -1, -1.25, 1.50, 0.40, 0.55, 'dr_calendar', (200, 200, 204), 0.008)

# The box full of broken loudspeakers, by the back wall.
bx, by = 1.98, 2.13
CARD = (170, 130, 82)
m.box((bx - 0.33, by - 0.24, F), (bx + 0.33, by + 0.24, F + 0.02), WOOD, CARD, skip='z')
for low, high in (((bx - 0.33, by - 0.24), (bx + 0.33, by - 0.22)), ((bx - 0.33, by + 0.22), (bx + 0.33, by + 0.24)),
                  ((bx - 0.33, by - 0.22), (bx - 0.31, by + 0.22)), ((bx + 0.31, by - 0.22), (bx + 0.33, by + 0.22))):
    m.box((*low, F), (*high, F + 0.34), WHITE, CARD, skip='z')
heap = random.Random(21)
for k in range(14):
    speaker(bx + heap.uniform(-0.18, 0.18), by + heap.uniform(-0.10, 0.10), 0.02 + 0.026 * k, heap.uniform(0, 180),
            heap.choice(((150, 152, 150), (120, 130, 124), (168, 160, 140))))
m.solid((bx - 0.33, by - 0.24, F), (bx + 0.33, by + 0.24, F + 0.45))

# The small screen on the east wall, which rolls down from a case, and his little projector on a stand beside the armchair.
SCREEN = (0.72, 2.22, 1.00, 1.78)                       # y0, y1, z0, z1
m.rod((RIGHT - 0.06, SCREEN[0] - 0.08, 1.88), (RIGHT - 0.06, SCREEN[1] + 0.08, 1.88), 0.045, METAL, (60, 62, 66), sides=8)
m.box((RIGHT - 0.012, SCREEN[0] - 0.06, SCREEN[2] - 0.06), (RIGHT, SCREEN[1] + 0.06, 1.86), WHITE, (240, 240, 236), skip='X')
m.box((RIGHT - 0.03, SCREEN[0] - 0.06, SCREEN[2] - 0.085), (RIGHT, SCREEN[1] + 0.06, SCREEN[2] - 0.06), METAL, BLACK)
sx, sy = 3.08, 0.98
for dx, dy in ((-0.16, -0.14), (0.14, -0.14), (-0.16, 0.12), (0.14, 0.12)):
    m.box((sx + dx, sy + dy, F), (sx + dx + 0.03, sy + dy + 0.03, 0.82), METAL, BLACK)
m.box((sx - 0.19, sy - 0.17, 0.82), (sx + 0.20, sy + 0.18, 0.85), WOOD, (150, 110, 80))
m.box((sx - 0.12, sy - 0.07, 0.85), (sx + 0.12, sy + 0.07, 1.07), METAL, (105, 110, 120))
m.rod((sx + 0.12, sy + 0.02, 0.99), (sx + 0.19, sy + 0.04, 1.00), 0.035, METAL, BLACK, sides=8)
for dx, z in ((-0.08, 1.18), (0.12, 1.15)):
    m.rod((sx + dx * 0.5, sy, 1.06), (sx + dx, sy, z), 0.012, METAL, BLACK, sides=4)
    m.rod((sx + dx, sy - 0.02, z), (sx + dx, sy + 0.02, z), 0.095, METAL, (150, 154, 160), sides=12)
    m.rod((sx + dx, sy - 0.022, z), (sx + dx, sy + 0.022, z), 0.055, METAL, (40, 34, 30), sides=12)
m.solid((sx - 0.19, sy - 0.17, F), (sx + 0.20, sy + 0.18, 1.05))
m.rod((sx + 0.12, sy + 0.12, 0.85), (sx + 0.12, sy + 0.12, 0.96), 0.042, WHITE, (232, 228, 214), sides=10)   # his cup

# His armchair, which looks at the screen, with a blanket over its back and a pillow.
CHAIR = (2.55, 1.68)
chair = front_set.game(1735, *CHAIR, spin=0)
m.rod((2.22, 1.42, 0.012), (2.22, 1.42, 0.25), 0.035, METAL, (60, 100, 60), sides=8)                             # bottles on the floor
m.rod((2.22, 1.42, 0.25), (2.22, 1.42, 0.33), 0.014, METAL, (60, 100, 60), sides=6)
m.rod((2.10, 1.58, 0.035), (2.34, 1.33, 0.035), 0.035, METAL, (110, 74, 36), sides=8)

# A coat on a hook and a broom, in the corner by the east door.
m.box((RIGHT - 0.03, -2.02, 1.68), (RIGHT, -1.66, 1.74), WOOD, (100, 72, 50), skip='X')
m.rod((RIGHT - 0.07, -1.84, 1.70), (RIGHT - 0.075, -1.84, 1.02), 0.05, 'mp_motel_carpet1', (120, 120, 150), sides=8, end_radius=0.085)
m.rod((RIGHT - 0.30, -2.22, F + 0.16), (RIGHT - 0.05, -2.32, 1.45), 0.016, WOOD, (190, 160, 110), sides=6)
m.box((RIGHT - 0.42, -2.30, F), (RIGHT - 0.20, -2.14, F + 0.17), WOOD, (170, 140, 80))
m.make()

# The seat of the chair of the game looks to -y of its file. We turn it to the screen, which is at +x.
spin = sets.turn(90) @ B.rows
points = np.vstack([q.v for q in chair.parts]) @ sets.turn(90)
low, high = points.min(0), points.max(0)
chair.rows = spin
chair.position = world(CHAIR[0] - (low[0] + high[0]) / 2, CHAIR[1] - (low[1] + high[1]) / 2, F - low[2])
half = (high - low) / 2
throw_set, m = new_set('blanket', 6)
back = CHAIR[0] - half[0]
# The blanket hangs over the back of the chair. Each pair is a point of its fold, seen from the side: how far in front of
# the back of the chair, and how high. The back of the chair is highest in the middle, and the hems are uneven.
FOLD = ((0.035, 0.80), (0.015, 1.00), (-0.025, 1.20), (0.01, 1.295), (0.09, 1.325), (0.22, 1.295), (0.31, 1.255), (0.355, 1.17), (0.375, 1.02))
COLUMNS = ((-0.31, -0.06, 0.06), (-0.22, -0.02, 0.0), (-0.12, 0.0, -0.03), (0.11, 0.0, 0.04), (0.23, -0.025, -0.05))  # across, crest, hem
folds = [[(back + dx + (0.012 if k % 2 else 0), CHAIR[1] + y, z + crest + (hem if i in (0, len(FOLD) - 1) else 0))
          for i, (dx, z) in enumerate(FOLD)] for k, (y, crest, hem) in enumerate(COLUMNS)]
for left, right in zip(folds, folds[1:]):
    for i in range(len(FOLD) - 1):
        quad = [left[i], right[i], right[i + 1], left[i + 1]]
        dx, dz = FOLD[i + 1][0] - FOLD[i][0], FOLD[i + 1][1] - FOLD[i][1]
        for side in (1, -1):
            m.face(quad, (-dz * side, 0, dx * side), 'mp_motel_carpet1', (205, 150, 110))
m.rod((back + 0.25, CHAIR[1] - 0.19, 0.66), (back + 0.25, CHAIR[1] + 0.13, 0.66), 0.085, WHITE, (214, 206, 188), sides=10)     # a bolster
m.solid((CHAIR[0] - half[0], CHAIR[1] - half[1], F), (CHAIR[0] - half[0] + 0.22, CHAIR[1] + half[1], 0.9))
m.make()

# The film on the small screen.
screen_set, _ = new_set('screen', 7)
face = sets.Mesh(screen_set)
x = RIGHT - 0.016
face.face([(x, SCREEN[1], SCREEN[2]), (x, SCREEN[0], SCREEN[2]), (x, SCREEN[0], SCREEN[3]), (x, SCREEN[1], SCREEN[3])], (-1, 0, 0),
          'dr_film', light=1.38, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
screen = p.make([face.part()], (0, 0, 0), name='ar_dr_screen')
film.show(p, screen, STILLS, light=(RIGHT - 0.7, 1.45, 1.35), reach=4.5)

# The stirrer on the lid of the kettle turns in the evening.
stir_set, _ = new_set('stirrer', 8)
stir = sets.Mesh(stir_set)
stir.box((-0.13, -0.012, -0.008), (0.13, 0.012, 0.008), METAL, CHROME)
stir.rod((0.12, 0, 0), (0.12, 0, 0.05), 0.014, METAL, (150, 40, 34), sides=6)
stirrer = p.make([stir.part()], (kx, ky, 1.438), name='ar_dr_stir')
moving.turn(p, stirrer, 'z', 160, hours=(17, 24))

sets.ceiling_lamps(p, (0.5, 0.0, F), 90, ceiling=CEIL, columns=1, rows=2, spacing=(2.4, 3.4), style='bulb')
sets.ceiling_lamps(p, (-4.3, 0.35, F), 90, ceiling=CEIL, columns=1, rows=1, style='shade', colour=(230, 190, 150))

# ---------------------------------------------------------------------------------------------------- the people and the zone


def turned_box(x0, y0, x1, y1):
    c = world((x0 + x1) / 2, (y0 + y1) / 2, 0)
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, B.position[2] + F - 0.2,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, B.position[2] + CEIL + 0.1)


p.ini = '''[Indoor.DriveIn]
Box=%s
Rotation=0.00
NameText=Drive-In Projection House
Sky=4
Windows=1
''' % turned_box(LEFT, FRONT, RIGHT, BACK)

h = life.Home(p)
for name, x, y in (('street', -0.2, -3.9), ('in the door', -0.2, -1.55), ('middle', -0.2, 0.15), ('passage', -1.95, 0.15),
                   ('projection', -3.15, 0.15), ('at the projectors', -3.15, -1.0), ('east', 1.6, 0.15), ('corner', 4.45, -0.6),
                   ('behind', 4.4, -2.0), ('by the chair', 3.75, 0.2), ('before the chair', 3.72, 1.68)):
    h.point(name, x, y, F)
h.link('street', 'in the door', 'middle', 'passage', 'projection', 'at the projectors')
h.link('middle', 'east', 'by the chair', 'corner', 'behind')
h.link('by the chair', 'before the chair')
h.link('east', 'corner')
h.spot('chair', 'before the chair', (CHAIR[0] + 0.08, CHAIR[1]), (1, 0), 'sit', F, up=0.08)
h.spot('bench', 'projection', (-3.9, 0.35), (-1, 0), 'stand', F)
h.spot('counter', 'behind', (2.55, -2.08), (0, 1), 'stand', F)
h.spot('port', 'at the projectors', (-2.75, -1.75), (0, -1), 'look', F)
h.away(-11.0, -4.0, -0.12)
h.away(-10.0, -8.0, -0.12)
# He sleeps in the chair, drives to town in the morning, winds the reels, sells popcorn to nobody, and shows the film.
h.person(235, 'man', {0: 'chair', 8: 'out', 11: 'bench', 14: 'chair', 17: 'counter', 20: 'port'})

# ---------------------------------------------------------------------------------------------------- what must work
p.street = world(-0.2, -6.0, 0.1)
p.opening((SOUTH_DOOR[0], OUTER[1], F), (SOUTH_DOOR[1], FRONT, DOOR_TOP))
p.opening((RIGHT, EAST_DOOR[0], F), (OUTER[2], EAST_DOOR[1], DOOR_TOP), 0)
for a, b in NORTH_DOORS:
    p.opening((a, BACK, F), (b, OUTER[3], DOOR_TOP))
spot = lambda x, y: world(x, y, F + 0.2)
p.explain('drvin_wind1', 'the painted panel around the two real ports on each side is wall and frame, and its dark glass is cut out')
p.goals = {'inside the front door': spot(-0.2, -1.5), 'at the projectors': spot(-3.2, -1.2), 'at the splicing bench': spot(-3.85, 0.4),
           'at the can shelves': spot(-4.2, 1.6), 'at the programme': spot(-0.8, -1.3), 'before the counter': spot(2.7, -0.5),
           'behind the counter': spot(2.6, -2.05), 'at the screen': spot(4.3, 1.4), 'at the photograph': spot(3.6, 1.95),
           'behind the east door': world(6.2, 0.0, 0.1), 'behind the west back door': world(-3.0, 3.6, 0.1),
           'behind the east back door': world(1.0, 3.6, 0.1)}
eye = lambda x, y: world(x, y, F + 1.6)
EYES = [eye(*q) for q in ((-0.2, -1.6), (-3.0, -0.8), (-3.9, 0.8), (-2.2, 1.2), (0.3, 0.3), (1.0, 1.7), (2.6, -0.4), (2.6, -2.05),
                          (4.2, 0.0), (3.8, 1.9), (-0.2, -1.2), (-3.0, 1.6))]


def shot(eye_at, target, fov=85, size=(800, 500), cut_at=None, swings=None):
    return scene.picture(p.things(), world(*eye_at), world(*target), size, fov,
                         cut=None if cut_at is None else B.position[2] + cut_at, swings=swings)


VIEWS = {'outside_screen_side': ((1.5, -10.5, 2.6), (0.0, -1.0, 1.0), 62), 'outside_back': ((9.0, 8.5, 3.5), (0.0, 0.5, 1.0), 62),
         'projection': ((-1.75, 0.65, 1.95), (-3.9, -1.7, 0.85), 95), 'bench': ((-2.0, -0.9, 1.9), (-4.5, 0.9, 0.9), 95),
         'front_west': ((3.6, 0.2, 1.95), (-0.9, -1.2, 0.8), 95), 'front_east': ((0.0, -0.9, 1.95), (3.6, 1.3, 0.8), 95),
         'counter': ((3.9, 0.5, 1.9), (1.4, -1.9, 0.75), 85), 'screen': ((0.9, 0.6, 1.6), (4.9, 1.45, 1.1), 70),
         'till': ((2.6, -2.25, 1.75), (2.25, -1.45, 0.95), 75), 'north': ((2.4, -1.0, 1.9), (1.6, 2.4, 0.7), 85),
         'port': ((-2.75, -1.7, 1.55), (-2.72, -12.0, 1.4), 70),
         'plan': ((0.0, -0.02, 13.0), (0.0, 0.0, 0), 45, CEIL - 0.05)}

if __name__ == '__main__':
    # With "views" or "progress" we only draw pictures, so that each run stays short.
    if 'views' in sys.argv:
        os.makedirs(os.path.join(OUT, 'views'), exist_ok=True)
        for name, v in VIEWS.items():
            if len(sys.argv) > 2 and name not in sys.argv:
                continue
            shot(v[0], v[1], v[2], (1600, 1000), *v[3:]).save(os.path.join(OUT, 'views', name + '.png'))
        if len(sys.argv) <= 2 or 'swings' in sys.argv:
            shot((0.0, -0.02, 13.0), (0.0, 0.0, 0), 45, (1600, 1000), CEIL - 0.05, p).save(os.path.join(OUT, 'views', 'swings.png'))
    elif 'progress' in sys.argv:
        shot((4.55, 0.75, 2.05), (-0.6, -1.2, 0.7), 92, (1600, 900)).save(os.path.join(p.save(), 'progress.png'))
    else:
        import checks
        problems = sets.clashes(p) + p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
