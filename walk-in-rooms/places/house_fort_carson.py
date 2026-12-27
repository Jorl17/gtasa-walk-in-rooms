"""The house that the player can buy in Fort Carson (property 5), as a house that people walk into. Howard, a retired telephone
lineman and radio amateur, lived here alone until 1992 and listened at night to the signals from over the range.

Ground floor: a kitchen and living room with a bathroom, the radio room with the front bay, a sitting room with a stone
fireplace, and the bedroom where CJ saves and changes. The model of the building also stands in Angel Pine, so this one gets a
copy with its own number, and Open San Andreas swaps it."""
import copy
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import music
import pictures
import saving
import scene
import sets
import txd
from place import Place

p = Place('HouseFortCarson', 'cxrf_savhus2_', (-370, 1170), 18940)
building = p.building
p.context += [t for t in scene.ground([tuple(building.world([(x, y, 0)])[0][:2]) for x in (-12, 12) for y in (-12, 12)])
              if t.name.startswith('s_bit') and t.name not in [c.name for c in p.context]]

# All positions are in the frame of the building, which is turned. The front door and the porch are at -y.
FLOOR, CEILING = -3.77, -1.22
H = CEILING - FLOOR
# Inner faces of the outer walls. The house is an L: a wide wing on the left and a deep wing on the right.
LEFT, RIGHT, SPLIT = -6.96, 7.15, 1.35
FRONT, BACK = -5.49, 6.28
FRONT_LEFT, BACK_LEFT = -2.27, 3.46
WING = SPLIT + 0.1  # the west face of the rooms of the right wing
RADIO = -0.65  # the wall between the radio room and the sitting room, from here 0.1 m
BEDROOM = 2.35  # the wall between the sitting room and the bedroom, from here 0.1 m
BATH_X, BATH_Y = -5.10, 1.40  # the walls of the bathroom in the back left corner, 0.1 m thick
CORNER_X = 4.15  # the end wall of the changing corner, from here 0.1 m
INNER_TOP = FLOOR + 2.07  # the openings of the inner doors, 3 cm inside the doors on each side
OUTER_TOP = -1.342  # 3 cm below the top of the doors to the outside
RADIO_DOOR, SIT_DOOR = (-1.80, -0.91), (0.15, 1.04)  # along y, in the wall between the wings
BED_DOOR, BATH_DOOR = (5.0, 5.89), (-5.97, -5.08)  # along x
FRONT_DOOR, BACK_DOOR = (-3.64, -2.22), (-3.169, -1.735)
UP = np.array((0.0, 0.0, 1.0))


# ---- textures
for name, archive in (('comptwall10', 'des_ufoinn'), ('stoneclad1', 'des_ufoinn'), ('sa_wood07_128', 'ufo_bar'),
                      ('sa_wood08_128', 'ufo_bar'), ('woodboards1', 'ufo_bar'), ('planks01', 'ufo_bar'),
                      ('dinerfloor01_128', 'ufo_bar'), ('beigehotel_128', 'ufo_bar'), ('brwall_128', 'ufo_bar'),
                      ('metalic128', 'ufo_bar'), ('a51_radardisp', 'a51_detailstuff'), ('mp_motel_carpet1', 'dr_gsnew'),
                      ('ah_curtains1', 'svcunthoose')):
    p.texture(name, like=(archive, name))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, seed=1, amount=6):
    noise = np.random.default_rng(seed).normal(0, amount, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image) + noise, 0, 255).astype(np.uint8))


def paper(background, draw, size=(256, 256), seed=1):
    image = Image.new('RGB', size, background)
    draw(ImageDraw.Draw(image))
    return grain(image, seed)


def centred(d, width, y, text, face, fill):
    assert d.textlength(text, font=face) <= width * 0.92, text
    d.text(((width - d.textlength(text, font=face)) / 2, y), text, font=face, fill=fill)


def game_crop(archive, texture, box):
    """A part of a texture of the game, in pixels."""
    return txd.decode(txd.load(archive)[texture]).convert('RGB').crop(box)


def radio_front():
    """The front of a transceiver of the game, without the name of its maker."""
    image = game_crop('ufo_barbakroom', 'ham_radio', (0, 0, 256, 128))
    d = ImageDraw.Draw(image)
    d.rectangle((33, 8, 112, 16), fill=image.getpixel((125, 12)))
    return image


def board_picture(archive, texture, box, size=(128, 128)):
    return game_crop(archive, texture, box).resize(size, Image.LANCZOS)


def card(call, town, colour):
    """A QSL card: what one radio amateur mails to another after they have talked."""
    def draw(d):
        d.rectangle((0, 0, 255, 34), fill=colour)
        centred(d, 256, 4, 'CONFIRMING OUR CONTACT', font(15), (245, 240, 225))
        centred(d, 256, 46, call, font(46), (40, 30, 30))
        centred(d, 256, 118, town, font(26), colour)
        d.text((18, 164), 'DATE', font=font(14), fill=(60, 60, 60))
        d.text((138, 164), 'FREQ.', font=font(14), fill=(60, 60, 60))
        d.line((18, 206, 118, 206), fill=(90, 90, 90))
        d.line((138, 206, 238, 206), fill=(90, 90, 90))
        d.text((24, 182), '%d/%d/92' % (1 + len(town) % 11, 3 + len(call) * 3), font=font(22, 'segoepr'), fill=(30, 40, 100))
        d.text((148, 182), '14.%03d' % (len(town) * 17), font=font(22, 'segoepr'), fill=(30, 40, 100))
        d.text((18, 222), '73! Good signal.', font=font(20, 'segoepr'), fill=(30, 40, 100))
    return paper((232, 224, 200), draw, seed=len(town))


def log_page(d):
    d.line((128, 0, 128, 255), fill=(150, 140, 120), width=3)
    for y in range(34, 250, 24):
        d.line((8, y + 17, 248, y + 17), fill=(170, 190, 205))
    for x, lines in ((8, ('NOV 3  2:14', ' 5 beeps', ' then hum', 'NOV 9  1:50', ' no call sign', ' TAPE 31', 'NOV 12 quiet', ' dog barked')),
                     (136, ('NOV 17 2:14', ' beeps again', ' SAME TIME', 'lights NW', 'over the hills', ' TAPE 32', 'call Ray', ' buy tape'))):
        for i, text in enumerate(lines):
            d.text((x, 10 + 29 * i), text, font=font(16, 'segoepr'), fill=(30, 36, 80))


def note(lines, size=24):
    def draw(d):
        for i, text in enumerate(lines):
            centred(d, 256, 40 + 44 * i, text, font(size, 'segoepr'), (32, 34, 70))
    return paper((232, 222, 150), draw, seed=len(lines[0]))


def calendar(d):
    d.rectangle((0, 0, 255, 92), fill=(38, 62, 96))
    centred(d, 256, 10, 'BONE COUNTY', font(30), (240, 232, 205))
    centred(d, 256, 52, 'RADIO CLUB  1992', font(22, 'arial'), (240, 232, 205))
    centred(d, 256, 100, 'NOVEMBER', font(26), (30, 30, 30))
    for i in range(30):
        x, y = 18 + 33 * ((i) % 7), 138 + 22 * ((i) // 7)
        d.text((x, y), str(i + 1), font=font(15, 'arial'), fill=(40, 40, 40))
        if i in (2, 8, 16):
            d.ellipse((x - 5, y - 3, x + 22, y + 19), outline=(170, 40, 30), width=2)


def tape_label(text):
    def draw(d):
        d.rectangle((6, 6, 121, 57), outline=(150, 40, 30), width=3)
        centred(d, 128, 16, text, font(17, 'segoepr'), (30, 30, 40))
    return paper((226, 218, 192), draw, (128, 64), len(text))


p.texture('ar_radio', radio_front(), plain=True)
p.texture('ar_map', board_picture('ufo_barbakroom', 'ufo_pics2', (10, 207, 310, 505), (256, 256)), plain=True)
p.texture('ar_papers', board_picture('ufo_barbakroom', 'ufo_pics2', (330, 242, 490, 478)), plain=True)
for name, texture, box, size in (('ar_ufo1', 'ufo_pics1', (12, 10, 182, 108), (256, 128)), ('ar_ufo2', 'ufo_pics1', (120, 278, 272, 348), (256, 128)),
                                 ('ar_ufo3', 'ufo_pics1', (367, 342, 485, 486), (128, 128)), ('ar_ufo4', 'ufo_pics2', (6, 6, 130, 82), (128, 128)),
                                 ('ar_ufo5', 'ufo_pics2', (30, 97, 228, 196), (256, 128)), ('ar_ufo6', 'ufo_pics2', (362, 63, 492, 193), (128, 128))):
    p.texture(name, board_picture('ufo_bar' if texture == 'ufo_pics1' else 'ufo_barbakroom', texture, box, size), plain=True)
CARDS = (('SA7 KQV', 'LAS VENTURAS', (150, 60, 40)), ('SF2 MOE', 'SAN FIERRO', (40, 90, 110)), ('LC1 DGA', 'LIBERTY CITY', (60, 60, 60)),
         ('VC4 PAZ', 'VICE CITY', (170, 80, 120)), ('SA3 TOW', 'LAS BARRANCAS', (90, 100, 40)))
for i, q in enumerate(CARDS):
    p.texture('ar_qsl%d' % i, card(*q))
p.texture('ar_log', paper((226, 222, 204), log_page))
p.texture('ar_joke', note(('IF THEY', 'ANSWER,', 'BE POLITE.'), 36))
p.texture('ar_soup', note(('Howard -', 'soup is in the', 'ice box. Sleep', 'sometime. - Ray'), 26))
p.texture('ar_calendar', paper((232, 228, 212), calendar))
for i, text in enumerate(('TAPE 1-10', 'TAPE 11-20', 'TAPE 21-30', 'NIGHTS 91', 'NIGHTS 92')):
    p.texture('ar_tape%d' % i, tape_label(text))
p.texture('ar_dark', paper((26, 24, 23), lambda d: None, (64, 64)), plain=True)
p.texture('ar_cork', grain(Image.new('RGB', (128, 128), (156, 112, 70)), 3, 16), plain=True)

# The window textures of the building, with the glass made see-through. The frames stay as they are.
PANES = {'sw_wind10': [(a, b, c, d) for a, c in ((27, 83), (96, 151), (164, 222), (289, 343), (357, 412), (426, 480))
                       for b, d in ((60, 174), (196, 314), (335, 455))],
         'sw_wind07': [(22, 40, 116, 238), (22, 258, 116, 455), (158, 46, 354, 240), (158, 264, 354, 455), (396, 40, 488, 238),
                       (396, 254, 488, 455)]}
for name, panes_ in PANES.items():
    image = np.array(txd.image(building.archive, name, 512))
    image[..., 3] = 255
    for x0, y0, x1, y1 in panes_:
        inside = image[y0:y1, x0:x1]
        glass = inside[..., :3].mean(2) < 128 if name == 'sw_wind07' else np.ones(inside.shape[:2], bool)
        inside[..., 3][glass] = 55
    p.texture('ar_' + name[3:], Image.fromarray(image, 'RGBA'), plain=True)


class Mesh:
    """Flat faces with textures, in the frame of the building, with collision when asked."""

    def __init__(self):
        self.v, self.t, self.uv, self.normal, self.day, self.night, self.mat, self.textures, self.solid = [], [], [], [], [], [], [], [], []

    def quad(self, corners, texture, uv, normal, solid=True, shade=1.0):
        """corners go around the rectangle. The face looks along `normal`."""
        c, uv, normal = np.asarray(corners, float), np.asarray(uv, float), np.asarray(normal, float)
        if abs(normal[2]) < 0.5:
            across = c @ np.cross(UP, normal)
            if (across - across.mean()) @ (uv[:, 0] - uv[:, 0].mean()) < -1e-6:
                uv = np.column_stack([uv[:, 0].min() + uv[:, 0].max() - uv[:, 0], uv[:, 1]])
        if np.cross(c[1] - c[0], c[2] - c[0]) @ normal < 0:
            c, uv = c[::-1], uv[::-1]
        if texture not in self.textures:
            self.textures.append(texture)
        base = len(self.v)
        for q, t in zip(c, uv):
            # Darker towards the floor and the ceiling, as in the rooms of the game.
            k = shade * (0.80 + 0.20 * min(1.0, max(0.0, min(q[2] - FLOOR, CEILING - q[2] + 0.25) / 0.6)))
            self.v.append(q)
            self.uv.append(t)
            self.normal.append(normal)
            self.day.append([min(255, x * k) for x in (120, 112, 100)] + [255])
            self.night.append([min(255, x * k) for x in (74, 64, 48)] + [255])
        self.t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        self.mat += [self.textures.index(texture)] * 2
        if solid:
            self.solid.append(c)

    def box(self, low, high, texture, solid=False, rate=1.0, faces='xXyYzZ', shade=1.0):
        low, high = np.asarray(low, float), np.asarray(high, float)
        for name in faces:
            axis, end = 'xyz'.index(name.lower()), name.isupper()
            a, b = [i for i in range(3) if i != axis]
            corners = []
            for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
                q = np.empty(3)
                q[axis] = (high if end else low)[axis]
                q[a], q[b] = (low, high)[i][a], (low, high)[j][b]
                corners.append(q)
            normal = np.zeros(3)
            normal[axis] = 1 if end else -1
            self.quad(corners, texture, [((q[a] - low[a]) * rate, (high[b] - q[b]) * rate) for q in corners], normal, solid, shade)

    def part(self):
        materials = [dff.material(t) for t in self.textures]
        return dff.Part(np.array(self.v), self.t, self.mat, materials, self.uv, np.array(self.normal), np.array(self.day, np.uint8),
                        np.array(self.night, np.uint8), 'house')

    def collision(self):
        c = col.Collision('new', 0)
        for q in self.solid:
            c.add_faces(q, [(0, 1, 2), (0, 2, 3)], 0)
        return c


# ---- the walls, floor and ceiling
shell = Mesh()
# style -> texture and repeats per metre
STYLES = {'main': ('comptwall10', 0.6), 'radio': ('sa_wood07_128', 0.55), 'sit': ('woodboards1', 0.6), 'bed': ('beigehotel_128', 0.7),
          'bath': ('brwall_128', 0.8)}


def wall(a, b, normal, style, holes=()):
    """A wall face from a to b (x, y) with a skirting board. holes: (from, to, low, high), from and to along the wall."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    axis = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1
    start, end = sorted((a[axis], b[axis]))
    point = lambda s, z: (s, a[1], z) if axis == 0 else (a[0], s, z)
    stops = sorted({start, end} | {x for h in holes for x in h[:2] if start < x < end})
    texture, rate = STYLES[style]
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for low, high, skin, r in ((FLOOR, FLOOR + 0.12, 'sa_wood08_128', 2.0), (FLOOR + 0.12, CEILING, texture, rate)):
            for z0, z1 in [(low, high)] if not hole else [(low, min(high, hole[2])), (max(low, hole[3]), high)]:
                if z1 - z0 > 0.004:
                    v = lambda z: (high - z) * r
                    shell.quad([point(s, z0), point(e, z0), point(e, z1), point(s, z1)], skin,
                               [(s * r, v(z0)), (e * r, v(z0)), (e * r, v(z1)), (s * r, v(z1))], (*normal, 0))


def doorway(axis, at, s, e, top=INNER_TOP):
    """The inside of a doorway through an inner wall from `at` to at + 0.1, with a dark wooden frame on both sides."""
    swap = (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))
    for value, facing in ((s, 1), (e, -1)):
        shell.quad([swap(q) for q in ((at, value, FLOOR), (at + 0.1, value, FLOOR), (at + 0.1, value, top), (at, value, top))],
                   'sa_wood08_128', [(0, 1), (0.1, 1), (0.1, 0), (0, 0)], swap((0, facing, 0)))
    shell.quad([swap(q) for q in ((at, s, top), (at + 0.1, s, top), (at + 0.1, e, top), (at, e, top))],
               'sa_wood08_128', [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], (0, 0, -1), False)
    for x0, x1 in ((at - 0.015, at), (at + 0.1, at + 0.115)):
        for y0, y1, z0, z1 in ((s - 0.07, s, FLOOR, top + 0.07), (e, e + 0.07, FLOOR, top + 0.07), (s, e, top, top + 0.07)):
            shell.box(swap((x0, y0, z0)), swap((x1, y1, z1)), 'sa_wood08_128', shade=1.2)


# The windows of the building that are flat on a wall: the axis through the wall, the outer and inner face there, (from, to) along
# the wall, the heights, the texture and its u at `from` and `to`.
WINDOWS = ((0, 7.29, RIGHT, (-2.45, -1.22), (-3.34, -1.30), 'ar_wind10', (0.01, 0.5)),
           (0, 7.29, RIGHT, (2.48, 3.62), (-3.34, -1.30), 'ar_wind10', (0.5, 0.99)),
           (0, -7.10, LEFT, (-0.73, 0.55), (-3.19, -1.30), 'ar_wind10', (0.5, 0.01)),
           (1, 3.62, BACK_LEFT, (-4.93, -3.98), (-2.86, -1.30), 'ar_wind10', (0.99, 0.5)))
window_hole = lambda i: (*WINDOWS[i][3], WINDOWS[i][4][0], min(WINDOWS[i][4][1], CEILING - 0.07))
# The two bays of the building: the three windows of each, from left to right on the plan, with u at each end.
BAYS = (dict(wall=FRONT, z=(-3.59, -1.52), mouth=(2.47, 6.04), faces=(((2.47, -5.71), (3.47, -6.60), 0.02, 0.27),
             ((3.54, -6.66), (4.97, -6.66), 0.27, 0.74), ((5.03, -6.60), (6.04, -5.71), 0.75, 0.99))),
        dict(wall=BACK, z=(-3.19, -1.30), mouth=(2.62, 5.88), faces=(((5.88, 6.42), (4.98, 6.72), 0.99, 0.74),
             ((4.98, 6.72), (3.52, 6.72), 0.74, 0.27), ((3.52, 6.72), (2.62, 6.42), 0.27, 0.02))))
# The front bay goes down to the floor. The back bay hangs out over the wall of the house, so inside it is a window seat.
bay_floor = lambda bay: FLOOR if bay['wall'] < 0 else bay['z'][0]
bay_hole = lambda bay: (*bay['mouth'], FLOOR - 1 if bay['wall'] < 0 else bay_floor(bay), min(bay['z'][1], CEILING - 0.02))
door_hole = lambda d, top=INNER_TOP: (*d, FLOOR - 1, top)

# kitchen and living room
wall((LEFT, FRONT_LEFT), (LEFT, BATH_Y), (1, 0), 'main', [window_hole(2)])
wall((LEFT, FRONT_LEFT), (SPLIT, FRONT_LEFT), (0, 1), 'main', [door_hole(FRONT_DOOR, OUTER_TOP)])
wall((BATH_X + 0.1, BACK_LEFT), (SPLIT, BACK_LEFT), (0, -1), 'main', [door_hole(BACK_DOOR, OUTER_TOP), window_hole(3)])
wall((SPLIT, FRONT_LEFT), (SPLIT, BACK_LEFT), (-1, 0), 'main', [door_hole(RADIO_DOOR), door_hole(SIT_DOOR)])
wall((LEFT, BATH_Y), (BATH_X + 0.1, BATH_Y), (0, -1), 'main', [door_hole(BATH_DOOR)])
wall((BATH_X + 0.1, BATH_Y), (BATH_X + 0.1, BACK_LEFT), (1, 0), 'main')
# bathroom
wall((LEFT, BATH_Y + 0.1), (BATH_X, BATH_Y + 0.1), (0, 1), 'bath', [door_hole(BATH_DOOR)])
wall((BATH_X, BATH_Y + 0.1), (BATH_X, BACK_LEFT), (-1, 0), 'bath')
wall((LEFT, BACK_LEFT), (BATH_X, BACK_LEFT), (0, -1), 'bath')
wall((LEFT, BATH_Y + 0.1), (LEFT, BACK_LEFT), (1, 0), 'bath')
doorway(1, BATH_Y, *BATH_DOOR)
# radio room, with the front bay
wall((WING, FRONT), (WING, RADIO), (1, 0), 'radio', [door_hole(RADIO_DOOR)])
wall((WING, FRONT), (RIGHT, FRONT), (0, 1), 'radio', [bay_hole(BAYS[0])])
wall((RIGHT, FRONT), (RIGHT, RADIO), (-1, 0), 'radio', [window_hole(0)])
wall((WING, RADIO), (RIGHT, RADIO), (0, -1), 'radio')
doorway(0, SPLIT, *RADIO_DOOR)
# sitting room
wall((WING, RADIO + 0.1), (WING, BEDROOM), (1, 0), 'sit', [door_hole(SIT_DOOR)])
wall((WING, RADIO + 0.1), (RIGHT, RADIO + 0.1), (0, 1), 'sit')
wall((RIGHT, RADIO + 0.1), (RIGHT, BEDROOM), (-1, 0), 'sit')
wall((WING, BEDROOM), (RIGHT, BEDROOM), (0, -1), 'sit', [door_hole(BED_DOOR)])
doorway(0, SPLIT, *SIT_DOOR)
# bedroom, with the back bay
wall((WING, BEDROOM + 0.1), (RIGHT, BEDROOM + 0.1), (0, 1), 'bed', [door_hole(BED_DOOR)])
wall((WING, BEDROOM + 0.1), (WING, BACK), (1, 0), 'bed')
wall((RIGHT, BEDROOM + 0.1), (RIGHT, BACK), (-1, 0), 'bed', [window_hole(1)])
wall((WING, BACK), (RIGHT, BACK), (0, -1), 'bed', [bay_hole(BAYS[1])])
shell.box((SPLIT, BACK_LEFT, FLOOR), (WING, BACK, CEILING), 'beigehotel_128', faces='x')
doorway(1, BEDROOM, *BED_DOOR)


def plane(x0, y0, x1, y1, z, texture, rate, normal, step=1.5):
    for x in np.arange(x0, x1 - 1e-6, step):
        for y in np.arange(y0, y1 - 1e-6, step):
            c = [(x, y, z), (min(x + step, x1), y, z), (min(x + step, x1), min(y + step, y1), z), (x, min(y + step, y1), z)]
            shell.quad(c, texture, [(q[0] * rate, q[1] * rate) for q in c], (0, 0, normal))


plane(BATH_X, FRONT_LEFT, SPLIT, BACK_LEFT, FLOOR, 'planks01', 0.6, 1)
plane(LEFT, FRONT_LEFT, BATH_X, BATH_Y + 0.1, FLOOR, 'planks01', 0.6, 1)
plane(LEFT, BATH_Y + 0.1, BATH_X, BACK_LEFT, FLOOR, 'dinerfloor01_128', 1.2, 1)
plane(SPLIT, FRONT, RIGHT, RADIO + 0.1, FLOOR, 'mp_motel_carpet1', 0.7, 1)
plane(SPLIT, RADIO + 0.1, RIGHT, BACK, FLOOR, 'planks01', 0.6, 1)
plane(LEFT, FRONT_LEFT, SPLIT, BACK_LEFT, CEILING, 'beigehotel_128', 0.4, -1)
plane(SPLIT, FRONT, RIGHT, BACK, CEILING, 'beigehotel_128', 0.4, -1)

# ---- the windows: the frame through the wall and the pane, where the outside of the building has them
panes = Mesh()


def pane(a, b, z0, z1, u, texture, normal):
    """The glass with its painted frame, from a to b (x, y). It is seen from both sides."""
    a, b = np.array((*a, 0.0)), np.array((*b, 0.0))
    panes.quad([a + UP * z0, b + UP * z0, b + UP * z1, a + UP * z1], texture,
               [(u[0], -1.01), (u[1], -1.01), (u[1], -1.99), (u[0], -1.99)], normal, True)
    panes.solid.append(panes.solid[-1][::-1])
    first = len(panes.v) - 4
    for values in (panes.v, panes.uv, panes.day, panes.night):
        values.extend(values[first:first + 4])
    panes.normal.extend(-q for q in panes.normal[first:first + 4])
    panes.t += [tuple(i + 4 for i in q[::-1]) for q in panes.t[-2:]]
    panes.mat += panes.mat[-2:]


for i, (axis, outer, inner, (s, e), (z0, z1), texture, u) in enumerate(WINDOWS):
    swap = (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))
    facing = 1 if outer > inner else -1  # towards the street
    glass = outer - facing * 0.02
    pane(swap((glass, s, 0))[:2], swap((glass, e, 0))[:2], z0 - 0.02, z1 + 0.02, u, texture, swap((facing, 0, 0)))
    top = window_hole(i)[3]
    for value, side in ((s, 1), (e, -1)):
        shell.quad([swap(q) for q in ((inner, value, z0), (glass, value, z0), (glass, value, top), (inner, value, top))],
                   'sa_wood08_128', [(0, 1), (0.15, 1), (0.15, 0), (0, 0)], swap((0, side, 0)), True, 1.3)
    for z, side in ((z0, 1), (top, -1)):
        shell.quad([swap(q) for q in ((inner, s, z), (glass, s, z), (glass, e, z), (inner, e, z))], 'sa_wood07_128',
                   [(0, 0), (0.15, 0), (0.15, 1), (0, 1)], (0, 0, side), True, 1.3)

for bay, style in zip(BAYS, ('radio', 'bed')):
    z0, z1 = bay['z']
    top = bay_hole(bay)[3]
    out = -1 if bay['wall'] < 0 else 1
    left, right = bay['mouth']
    outline = sorted((np.array(q) for f in bay['faces'] for q in f[:2]), key=lambda q: q[0])
    for a, b in zip(outline, outline[1:]):
        for z, texture, side in ((bay_floor(bay), 'mp_motel_carpet1' if style == 'radio' else 'sa_wood07_128', 1), (top, 'beigehotel_128', -1)):
            c = [(a[0], bay['wall'], z), (b[0], bay['wall'], z), (b[0], b[1], z), (a[0], a[1], z)]
            shell.quad(c, texture, [(q[0] * 0.6, q[1] * 0.6) for q in c], (0, 0, side), side == 1)
    for a, b, u0, u1 in bay['faces']:
        along = np.subtract(b, a)
        normal = np.array((-along[1], along[0])) / np.linalg.norm(along)
        if normal[1] * out > 0:
            normal = -normal  # into the room
        pane(np.add(a, 0.02 * normal), np.add(b, 0.02 * normal), z0 - 0.02, z1 + 0.02, (u0, u1), 'ar_wind07', (*-normal, 0))
        for low, high in ((bay_floor(bay), z0), (z1, top)):
            if high - low > 0.005:
                c = [(*a, low), (*b, low), (*b, high), (*a, high)]
                shell.quad(c, 'sa_wood08_128', [(0, 1), (1.5, 1), (1.5, 1 - (high - low)), (0, 1 - (high - low))], (*normal, 0))
    # the posts between the three windows and at the walls
    middle = np.array(((left + right) / 2, bay['wall']))
    for a, b in (((left, bay['wall']), tuple(outline[0])), (tuple(outline[1]), tuple(outline[2])), (tuple(outline[3]), tuple(outline[4])),
                 (tuple(outline[-1]), (right, bay['wall']))):
        along = np.subtract(b, a)
        if np.linalg.norm(along) < 0.005:
            continue
        normal = np.array((-along[1], along[0])) / np.linalg.norm(along)
        if normal @ (middle - a) < 0:
            normal = -normal
        shell.quad([(*a, bay_floor(bay)), (*b, bay_floor(bay)), (*b, top), (*a, top)], 'sa_wood08_128', [(0, 1), (0.2, 1), (0.2, 0), (0, 0)], (*normal, 0))

# the thresholds of the doors to the outside
for (x0, x1), y0, y1 in ((FRONT_DOOR, -2.47, FRONT_LEFT), (BACK_DOOR, BACK_LEFT, 3.66)):
    c = [(x0, y0, FLOOR), (x1, y0, FLOOR), (x1, y1, FLOOR), (x0, y1, FLOOR)]
    shell.quad(c, 'sa_wood08_128', [(q[0], q[1]) for q in c], (0, 0, 1))
# the end wall of the changing corner
shell.box((CORNER_X, BEDROOM + 0.1, FLOOR), (CORNER_X + 0.1, BEDROOM + 1.4, CEILING), 'sa_wood07_128', True, 0.55, 'xXY')

# ---- our own things. x and y are those of the building, z is over the floor.
things = sets.Set(p, 'things', (0, 0, FLOOR), -90, 7)
m = things.mesh


def board(centre, normal, width, height, texture, light=1.15):
    """All of a texture on an upright rectangle."""
    n = np.asarray(normal, float)
    along = np.cross(UP, n)
    c = [np.asarray(centre) + along * width / 2 * i + UP * height / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(c, n, texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=light)


def flat(x0, y0, x1, y1, z, texture, turned=0.0, light=1.1):
    """A sheet of paper that lies flat, with its top towards -x, as somebody at the desk reads it."""
    c, a = np.array(((x0 + x1) / 2, (y0 + y1) / 2, z)), math.radians(turned)
    spin = np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))
    q = [c + np.array((dx * (x1 - x0) / 2, dy * (y1 - y0) / 2, 0)) @ spin for dx, dy in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    m.face(q, (0, 0, 1), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=light)


def table(x0, y0, x1, y1, height, texture='sa_wood07_128', colour=(255, 255, 255)):
    """A plain table or desk top on four legs."""
    m.box((x0, y0, height - 0.04), (x1, y1, height), texture, colour, 1.0)
    for x in (x0 + 0.04, x1 - 0.09):
        for y in (y0 + 0.04, y1 - 0.09):
            m.box((x, y, 0), (x + 0.05, y + 0.05, height - 0.04), 'metalic128', (80, 80, 84), skip='zZ')
    m.solid((x0, y0, 0), (x1, y1, height))


def transceiver(x, y, z, width=0.46):
    """A radio with its front towards +x."""
    high = width * 0.42
    m.box((x - 0.32, y - width / 2, z), (x, y + width / 2, z + high), 'metalic128', (52, 52, 56), skip='Xz')
    board((x + 0.001, y, z + high / 2), (1, 0, 0), width, high, 'ar_radio', 1.25)


def reel(x, y, z, radius):
    """A reel of tape that faces +x."""
    m.rod((x, y, z), (x + 0.015, y, z), radius, 'metalic128', (190, 192, 196), sides=12)
    m.rod((x + 0.015, y, z), (x + 0.02, y, z), radius * 0.7, 'ar_dark', (120, 80, 60), sides=12)
    m.rod((x + 0.02, y, z), (x + 0.035, y, z), radius * 0.16, 'metalic128', sides=8)


def headphones(x, y, z):
    for side in (-0.09, 0.09):
        m.rod((x, y + side - 0.025, z + 0.045), (x, y + side + 0.025, z + 0.045), 0.045, 'ar_dark', sides=8)
    band = [(x, y - 0.09, z + 0.07), (x - 0.02, y - 0.05, z + 0.14), (x - 0.02, y + 0.05, z + 0.14), (x, y + 0.09, z + 0.07)]
    for a, b in zip(band, band[1:]):
        m.rod(a, b, 0.008, 'ar_dark', sides=4, caps=False)


# the radio desk along the porch wall, and the shelf above it
DESK_Y0, DESK_Y1, DESK = -5.35, -2.35, 0.76
table(WING + 0.02, DESK_Y0, WING + 0.82, DESK_Y1, DESK)
X = WING + 0.40  # the front of the radios
transceiver(X, -4.25, DESK, 0.5)
transceiver(X, -3.68, DESK, 0.46)
transceiver(X - 0.02, -3.96, DESK + 0.215, 0.46)
# the tape recorder with two reels
m.box((WING + 0.12, -3.28, DESK), (WING + 0.34, -2.72, DESK + 0.46), 'metalic128', (150, 150, 154), skip='z')
reel(WING + 0.34, -3.14, DESK + 0.33, 0.115)
reel(WING + 0.34, -2.86, DESK + 0.33, 0.115)
for k, y in enumerate((-3.14, -3.04, -2.94, -2.84)):
    m.box((WING + 0.34, y - 0.025, DESK + 0.06), (WING + 0.37, y + 0.025, DESK + 0.11), 'ar_dark', (255, 90 if k == 3 else 255, 90 if k == 3 else 255), skip='x')
# the oscilloscope
m.box((WING + 0.08, -5.02, DESK), (X, -4.66, DESK + 0.26), 'metalic128', (120, 126, 118), skip='z')
board((X + 0.001, -4.90, DESK + 0.13), (1, 0, 0), 0.19, 0.19, 'a51_radardisp', 1.38)
for z in (0.08, 0.18):
    m.rod((X, -4.72, DESK + z), (X + 0.025, -4.72, DESK + z), 0.024, 'ar_dark', sides=8)
# microphone, headphones, log book and notes
m.rod((WING + 0.62, -4.12, DESK), (WING + 0.62, -4.12, DESK + 0.025), 0.07, 'ar_dark', sides=10)
m.rod((WING + 0.62, -4.12, DESK + 0.025), (WING + 0.64, -4.12, DESK + 0.17), 0.012, 'metalic128', sides=6)
m.rod((WING + 0.62, -4.12, DESK + 0.17), (WING + 0.69, -4.12, DESK + 0.2), 0.033, 'metalic128', sides=8)
headphones(WING + 0.58, -3.22, DESK)
flat(WING + 0.48, -3.93, WING + 0.74, -3.53, DESK + 0.004, 'ar_log', 6)
for k, (y, turned) in enumerate(((-4.62, -12), (-4.55, 8))):
    flat(WING + 0.45, y - 0.11, WING + 0.75, y + 0.11, DESK + 0.003 + 0.002 * k, 'ar_papers', turned, 1.0)
m.rod((WING + 0.62, -2.62, DESK), (WING + 0.62, -2.62, DESK + 0.1), 0.042, 'metalic128', (170, 90, 60), sides=8)
# the upper shelf with more equipment and tape boxes
m.box((WING, -5.3, 1.36), (WING + 0.34, -2.4, 1.39), 'sa_wood08_128', skip='x')
for y in (-5.2, -3.85, -2.5):
    m.box((WING, y - 0.015, 1.2), (WING + 0.24, y + 0.015, 1.36), 'metalic128', (80, 80, 84), skip='xZ')
transceiver(WING + 0.32, -4.5, 1.39, 0.42)
m.box((WING + 0.04, -3.9, 1.39), (WING + 0.28, -3.55, 1.62), 'sa_wood08_128', skip='z')
m.rod((WING + 0.28, -3.725, 1.505), (WING + 0.285, -3.725, 1.505), 0.085, 'ar_dark', sides=12)
for i in range(3):
    y = -3.3 + i * 0.27
    m.box((WING + 0.05, y, 1.39), (WING + 0.29, y + 0.23, 1.55 + 0.02 * (i % 2)), 'sa_wood07_128', (200, 170, 130), skip='z')
    board((WING + 0.291, y + 0.115, 1.47), (1, 0, 0), 0.19, 0.095, 'ar_tape%d' % i)
# cards from other amateurs, and the one note that he wrote to himself
for i, (y, z) in enumerate(((-5.02, 1.98), (-4.68, 1.92), (-4.3, 2.0), (-3.95, 1.93), (-3.55, 1.99))):
    board((WING + 0.008, y, z), (1, 0, 0), 0.27, 0.19, 'ar_qsl%d' % i)
board((WING + 0.01, -2.95, 1.92), (1, 0, 0), 0.24, 0.24, 'ar_joke')

# the board with the map and the photos of lights, on the wall to the sitting room
N = RADIO - 0.01
m.box((2.45, N - 0.02, 0.85), (6.35, N, 2.2), 'ar_cork', skip='Y', tile=0.6)
for low, high in (((2.4, N - 0.035, 0.8), (6.4, N, 0.85)), ((2.4, N - 0.035, 2.2), (6.4, N, 2.25)),
                  ((2.4, N - 0.035, 0.85), (2.45, N, 2.2)), ((6.35, N - 0.035, 0.85), (6.4, N, 2.2))):
    m.box(low, high, 'sa_wood08_128', skip='Y')
board((4.35, N - 0.024, 1.52), (0, -1, 0), 1.2, 1.2, 'ar_map')
PINNED = (('ar_ufo1', 2.95, 1.93, 0.62, 0.36), ('ar_ufo2', 3.05, 1.45, 0.66, 0.33), ('ar_ufo4', 2.86, 1.05, 0.38, 0.28),
          ('ar_ufo3', 3.42, 1.05, 0.3, 0.34), ('ar_ufo5', 5.55, 1.92, 0.68, 0.36), ('ar_ufo6', 5.38, 1.4, 0.4, 0.4),
          ('ar_papers', 5.95, 1.35, 0.34, 0.46))
for texture, x, z, width, height in PINNED:
    board((x, N - 0.025, z), (0, -1, 0), width, height, texture)
    m.rod((x, N - 0.026, z + height / 2 - 0.03), (x, N - 0.045, z + height / 2 - 0.03), 0.012, 'metalic128', (220, 50, 40), sides=6)
board((5.6, N - 0.025, 1.0), (0, -1, 0), 0.3, 0.22, 'ar_tape4')
# red wool from two photos to their places on the map
for a, b in (((3.3, 1.8), (4.12, 1.9)), ((5.2, 1.4), (4.45, 1.62))):
    m.rod((a[0], N - 0.04, a[1]), (b[0], N - 0.04, b[1]), 0.004, 'ar_dark', (255, 40, 30), sides=3, caps=False)

# a small telescope on three legs, looking up through the front window
T = np.array((4.95, -4.35, 1.12))
for dx, dy in ((0.3, 0.14), (-0.3, 0.14), (0.0, -0.32)):
    m.rod(T, (T[0] + dx, T[1] + dy, 0.0), 0.016, 'sa_wood08_128', sides=5)
m.rod(T + (0, 0.3, -0.07), T + (0, -0.38, 0.27), 0.065, 'metalic128', (200, 196, 180), sides=10)
m.rod(T + (0, -0.38, 0.27), T + (0, -0.46, 0.31), 0.078, 'ar_dark', sides=10)
m.rod(T + (0, 0.3, -0.07), T + (0, 0.36, -0.1), 0.02, 'ar_dark', sides=8)
m.solid((4.65, -4.7, 0), (5.25, -4.15, 1.4))

# the workbench for repairs under the high kitchen window, lower than its sill
table(-4.86, 2.84, -3.55, BACK_LEFT - 0.02, 0.82, 'sa_wood08_128')
m.box((-4.7, 3.02, 0.82), (-4.22, 3.34, 0.87), 'metalic128', (150, 150, 140), skip='z')
for i, x in enumerate((-4.62, -4.52, -4.42, -4.32)):
    m.rod((x, 3.18, 0.87), (x, 3.18, 0.93 + 0.02 * (i % 2)), 0.022, 'metalic128', (200, 190, 160), sides=8)
m.rod((-4.05, 3.0, 0.835), (-3.82, 3.12, 0.835), 0.014, 'ar_dark', sides=6)
m.rod((-3.82, 3.12, 0.835), (-3.7, 3.18, 0.835), 0.005, 'metalic128', sides=4)
m.rod((-3.75, 3.32, 0.82), (-3.75, 3.32, 0.89), 0.06, 'metalic128', (90, 110, 90), sides=10)

# the lineman: his hard hat, his belt and two coils of telephone wire by the front door
m.box((-1.75, FRONT_LEFT, 1.6), (-0.55, FRONT_LEFT + 0.035, 1.72), 'sa_wood08_128', skip='y')
for x in (-1.55, -1.15, -0.75):
    m.rod((x, FRONT_LEFT + 0.035, 1.66), (x, FRONT_LEFT + 0.12, 1.69), 0.012, 'metalic128', sides=5)
m.rod((-1.55, FRONT_LEFT + 0.14, 1.6), (-1.55, FRONT_LEFT + 0.14, 1.72), 0.125, 'metalic128', (250, 200, 50), sides=12, end_radius=0.07)
m.rod((-1.55, FRONT_LEFT + 0.14, 1.59), (-1.55, FRONT_LEFT + 0.14, 1.605), 0.155, 'metalic128', (240, 190, 45), sides=12)
for x, radius, colour in ((-1.15, 0.17, (60, 60, 66)), (-0.75, 0.14, (200, 120, 60))):
    ring = [(x + radius * math.sin(a), FRONT_LEFT + 0.07, 1.67 - radius + radius * math.cos(a)) for a in np.arange(13) * math.pi / 6]
    for a, b in zip(ring, ring[1:]):
        m.rod(a, b, 0.022, 'metalic128', colour, sides=5, caps=False)

# the kitchen: his small wooden radio on the counter, notes and the calendar
RADIO_AT = (-5.05, FRONT_LEFT + 0.37, FLOOR + 1.1)
m.box((-5.23, FRONT_LEFT + 0.18, 0.99), (-4.87, FRONT_LEFT + 0.34, 1.19), 'sa_wood08_128', skip='z')
m.box((-5.2, FRONT_LEFT + 0.34, 1.02), (-5.05, FRONT_LEFT + 0.343, 1.16), 'ar_cork', (150, 140, 110), skip='y')
m.box((-5.02, FRONT_LEFT + 0.34, 1.09), (-4.9, FRONT_LEFT + 0.343, 1.15), 'metalic128', (250, 230, 160), skip='y')
for x in (-5.0, -4.92):
    m.rod((x, FRONT_LEFT + 0.34, 1.05), (x, FRONT_LEFT + 0.36, 1.05), 0.018, 'ar_dark', sides=8)
board((SPLIT - 0.008, 1.55, 1.55), (-1, 0, 0), 0.4, 0.46, 'ar_calendar')
board((SPLIT - 0.008, 2.15, 1.45), (-1, 0, 0), 0.22, 0.22, 'ar_soup')

# framed photos of the county that he worked in
def photo(name, eye_at, target):
    saved = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'HouseFortCarson', name + '.png')
    if not os.path.exists(saved):
        os.makedirs(os.path.dirname(saved), exist_ok=True)
        pictures.photo(eye_at, target, (384, 288), radius=220, fov=55).save(saved)
    return Image.open(saved).convert('RGB')


sets.picture(p, (-0.2, BACK_LEFT, FLOOR), 270, image=photo('town', (-300, 1105, 34), (-352, 1175, 21)), width=1.0, height=0.7,
             z=1.75, name='ar_town', mount=0.06, seed=3)
sets.picture(p, (4.6, BEDROOM + 0.1, FLOOR), 90, image=photo('hills', (-395, 1100, 30), (-520, 1230, 45)), width=0.55, height=0.42,
             z=1.6, name='ar_hills', mount=0.04, seed=4)

# two more photos beside the large one over the couch, and one past the calendar
sets.picture(p, (-1.22, BACK_LEFT, FLOOR), 270, image=photo('street', (-200, 1100, 28), (-175, 1180, 22)), width=0.46, height=0.36,
             z=1.85, name='ar_street', mount=0.03, seed=5)
sets.picture(p, (0.85, BACK_LEFT, FLOOR), 270, image=photo('motel', (-700, 1500, 45), (-800, 1430, 20)), width=0.46, height=0.36,
             z=1.85, name='ar_motel', mount=0.03, seed=6)
sets.picture(p, (SPLIT, 2.82, FLOOR), 180, image=photo('dam', (-600, 2000, 70), (-720, 2070, 40)), width=0.55, height=0.42, z=1.6, name='ar_dam',
             mount=0.04, seed=8)

# a shelf of glass insulators from the telephone poles, high over the television, and a clock over it
m.box((-0.4, FRONT_LEFT, 1.72), (1.15, FRONT_LEFT + 0.2, 1.76), 'sa_wood08_128', skip='y')
for x in (-0.3, 1.05):
    m.box((x - 0.02, FRONT_LEFT, 1.56), (x + 0.02, FRONT_LEFT + 0.14, 1.72), 'sa_wood08_128', skip='yZ')
for k, colour in enumerate(((110, 175, 150), (130, 190, 210), (110, 175, 150), (170, 120, 60), (130, 190, 210), (110, 175, 150))):
    x, y = -0.25 + 0.25 * k, FRONT_LEFT + 0.11
    m.rod((x, y, 1.76), (x, y, 1.82), 0.062, 'metalic128', colour, sides=8)
    m.rod((x, y, 1.82), (x, y, 1.89), 0.042, 'metalic128', colour, sides=8, end_radius=0.03)
m.rod((0.4, FRONT_LEFT, 2.18), (0.4, FRONT_LEFT + 0.05, 2.18), 0.2, 'sa_wood08_128', sides=16)
m.rod((0.4, FRONT_LEFT + 0.05, 2.18), (0.4, FRONT_LEFT + 0.056, 2.18), 0.165, 'metalic128', (250, 244, 220), sides=16)
for end in ((0.4, 2.3), (0.48, 2.14)):
    m.rod((0.4, FRONT_LEFT + 0.066, 2.18), (end[0], FRONT_LEFT + 0.066, end[1]), 0.009, 'ar_dark', sides=4)

# an old wooden wall telephone between the two inner doors: two bells, the mouthpiece and the earpiece on its hook
TEL = -0.38
m.box((SPLIT - 0.11, TEL - 0.15, 1.15), (SPLIT, TEL + 0.15, 1.68), 'sa_wood08_128', skip='X')
for y in (TEL - 0.07, TEL + 0.07):
    m.rod((SPLIT - 0.11, y, 1.58), (SPLIT - 0.15, y, 1.58), 0.05, 'metalic128', (215, 180, 90), sides=10, end_radius=0.02)
m.rod((SPLIT - 0.11, TEL, 1.42), (SPLIT - 0.22, TEL, 1.4), 0.022, 'ar_dark', sides=6)
m.rod((SPLIT - 0.22, TEL, 1.4), (SPLIT - 0.26, TEL, 1.39), 0.03, 'ar_dark', sides=8, end_radius=0.055)
m.rod((SPLIT - 0.06, TEL - 0.19, 1.45), (SPLIT - 0.06, TEL - 0.19, 1.29), 0.028, 'ar_dark', sides=8, end_radius=0.045)
m.rod((SPLIT - 0.06, TEL - 0.15, 1.45), (SPLIT - 0.06, TEL - 0.21, 1.45), 0.008, 'metalic128', sides=4)
m.box((SPLIT - 0.2, TEL - 0.13, 1.18), (SPLIT - 0.11, TEL + 0.13, 1.21), 'sa_wood08_128', skip='X')

# his tool board on the side of the bathroom, beside the workbench: a hammer, a saw, two spanners, pliers and coils of wire
TB = BATH_X + 0.1
m.box((TB, 1.58, 0.95), (TB + 0.02, 2.75, 2.0), 'ar_cork', (175, 160, 130), skip='x')
m.rod((TB + 0.035, 1.75, 1.45), (TB + 0.035, 1.75, 1.82), 0.018, 'sa_wood08_128', sides=6)
m.box((TB + 0.02, 1.68, 1.8), (TB + 0.06, 1.84, 1.87), 'metalic128', (95, 95, 100), skip='x')
m.face([(TB + 0.03, 1.95, 1.86), (TB + 0.03, 2.55, 1.86), (TB + 0.03, 2.55, 1.79), (TB + 0.03, 1.95, 1.68)], (1, 0, 0),
       'metalic128', (190, 192, 196))
m.box((TB + 0.02, 1.86, 1.7), (TB + 0.05, 1.98, 1.88), 'sa_wood08_128', skip='x')
for y, long in ((2.0, 0.34), (2.12, 0.27)):
    m.box((TB + 0.02, y - 0.018, 1.55 - long), (TB + 0.032, y + 0.018, 1.55), 'metalic128', (170, 172, 178), skip='x')
    for z in (1.55, 1.55 - long):
        m.rod((TB + 0.02, y, z), (TB + 0.034, y, z), 0.04, 'metalic128', (170, 172, 178), sides=8)
for side in (-1, 1):
    m.rod((TB + 0.03, 2.3, 1.45), (TB + 0.03, 2.3 + side * 0.05, 1.22), 0.014, 'metalic128', (170, 50, 40), sides=5)
    m.rod((TB + 0.03, 2.3, 1.45), (TB + 0.03, 2.3 - side * 0.025, 1.53), 0.012, 'metalic128', (90, 90, 95), sides=4)
for y, z, radius, colour in ((2.56, 1.42, 0.13, (60, 60, 66)), (2.55, 1.13, 0.1, (200, 120, 60))):
    ring = [(TB + 0.035, y + radius * math.sin(a), z + radius * math.cos(a)) for a in np.arange(13) * math.pi / 6]
    for u, v in zip(ring, ring[1:]):
        m.rod(u, v, 0.018, 'metalic128', colour, sides=5, caps=False)

# the sitting room: the stone chimney wall with its fire, and a shelf of old radio valves
FIRE = 1.25
m.box((RIGHT - 0.36, FIRE - 0.85, 0.95), (RIGHT, FIRE + 0.85, H), 'stoneclad1', tile=1.1, skip='X')
for y0, y1 in ((FIRE - 0.85, FIRE - 0.45), (FIRE + 0.45, FIRE + 0.85)):
    m.box((RIGHT - 0.36, y0, 0), (RIGHT, y1, 0.95), 'stoneclad1', tile=1.1, skip='Xz')
m.box((RIGHT - 0.02, FIRE - 0.45, 0), (RIGHT, FIRE + 0.45, 0.95), 'ar_dark', skip='X')
m.box((RIGHT - 0.5, FIRE - 0.97, 1.18), (RIGHT, FIRE + 0.97, 1.27), 'sa_wood08_128', skip='X')
m.box((RIGHT - 0.72, FIRE - 0.93, 0), (RIGHT, FIRE + 0.93, 0.04), 'stoneclad1', tile=1.1, skip='Xz')
for k, (y, z) in enumerate(((-0.2, 0.09), (0.12, 0.09), (-0.04, 0.19))):
    m.rod((RIGHT - 0.32, FIRE + y - 0.04 * k, z), (RIGHT - 0.04, FIRE + y + 0.05 * k, z), 0.05, 'sa_wood08_128', (150, 110, 90))
m.solid((RIGHT - 0.4, FIRE - 0.93, 0), (RIGHT, FIRE + 0.93, 1.3))
# a mantel clock and two of the tapes on the mantel
m.box((RIGHT - 0.44, FIRE - 0.14, 1.27), (RIGHT - 0.32, FIRE + 0.14, 1.5), 'sa_wood08_128', skip='z')
m.rod((RIGHT - 0.44, FIRE, 1.39), (RIGHT - 0.45, FIRE, 1.39), 0.085, 'metalic128', (250, 244, 220), sides=14)
for y, z in ((0.0, 0.055), (0.035, 0.0)):
    m.rod((RIGHT - 0.452, FIRE, 1.39), (RIGHT - 0.452, FIRE + y, 1.39 + z), 0.004, 'ar_dark', sides=3)
for y in (-0.62, -0.45):
    m.rod((RIGHT - 0.3, FIRE + y, 1.27), (RIGHT - 0.3, FIRE + y, 1.31), 0.075, 'metalic128', (180, 182, 186), sides=12)
S = RADIO + 0.1
for z in (0.55, 1.05, 1.55):
    m.box((2.5, S, z), (4.3, S + 0.28, z + 0.035), 'sa_wood08_128', skip='y')
for x in (2.5, 4.265):
    m.box((x, S, 0), (x + 0.035, S + 0.28, 1.6), 'sa_wood08_128', skip='y')
m.solid((2.5, S, 0), (4.3, S + 0.28, 1.6))
# a small round table beside the armchair, with his mug and a notebook
SIDE = (4.45, -0.12)
m.rod((*SIDE, 0.52), (*SIDE, 0.55), 0.26, 'sa_wood08_128', sides=12)
m.rod((*SIDE, 0.0), (*SIDE, 0.52), 0.03, 'sa_wood08_128', sides=6)
m.rod((*SIDE, 0.0), (*SIDE, 0.03), 0.17, 'sa_wood08_128', sides=10)
m.rod((4.55, -0.2, 0.55), (4.55, -0.2, 0.65), 0.04, 'metalic128', (90, 120, 150), sides=8)
flat(4.27, -0.14, 4.47, 0.12, 0.555, 'ar_log', 20)
m.solid((4.2, -0.37, 0), (4.7, 0.13, 0.55))
rnd = random.Random(12)
for z in (0.585, 1.085, 1.585):
    x = 2.66
    while x < 4.15:
        if rnd.random() < 0.55:  # a valve: glass on a black foot
            high = rnd.uniform(0.09, 0.17)
            m.rod((x, S + 0.14, z), (x, S + 0.14, z + 0.035), 0.034, 'ar_dark', sides=6)
            m.rod((x, S + 0.14, z + 0.035), (x, S + 0.14, z + high), 0.03, 'metalic128', (170, 200, 205), sides=6, end_radius=0.014)
            x += 0.11
        else:  # a box of spare parts
            wide = rnd.uniform(0.14, 0.26)
            m.box((x - 0.03, S + 0.04, z), (x - 0.03 + wide, S + 0.24, z + rnd.uniform(0.08, 0.2)), 'sa_wood07_128',
                  rnd.choice(((190, 150, 110), (150, 170, 150), (180, 110, 90))), skip='z')
            x += wide + 0.04

# mats inside both doors
for y0, y1, x in ((FRONT_LEFT + 0.35, FRONT_LEFT + 0.9, -2.91), (BACK_LEFT - 0.65, BACK_LEFT - 0.1, -2.45)):
    m.face([(x - 0.55, y0, 0.012), (x + 0.55, y0, 0.012), (x + 0.55, y1, 0.012), (x - 0.55, y1, 0.012)], (0, 0, 1), 'ar_cork',
           (110, 90, 70), 0.6)


# his blanket and pillow on the iron bed
BED = (5.93, 5.35)
X0, X1, W, TOP = BED[0] - 1.05, BED[0] + 0.55, 0.625, 0.795
m.face([(X0, BED[1] - W, TOP), (X1, BED[1] - W, TOP), (X1, BED[1] + W, TOP), (X0, BED[1] + W, TOP)], (0, 0, 1), 'mp_motel_carpet1',
       (200, 180, 160), 1.0)
for side in (-1, 1):
    y = BED[1] + side * W
    m.face([(X0, y, 0.55), (X1, y, 0.55), (X1, y, TOP), (X0, y, TOP)], (0, side, 0), 'mp_motel_carpet1', (170, 150, 135), 1.0)
m.face([(X0, BED[1] - W, 0.55), (X0, BED[1] + W, 0.55), (X0, BED[1] + W, TOP), (X0, BED[1] - W, TOP)], (-1, 0, 0),
       'mp_motel_carpet1', (170, 150, 135), 1.0)
m.box((X1 + 0.08, BED[1] - 0.38, 0.76), (X1 + 0.46, BED[1] + 0.38, 0.9), 'beigehotel_128', (235, 232, 225))

# in the bathroom a bath mat, a towel on a rail and a shelf with his shaving things
m.face([(-6.35, 2.05, 0.012), (-5.65, 2.05, 0.012), (-5.65, 2.95, 0.012), (-6.35, 2.95, 0.012)], (0, 0, 1), 'mp_cloth_subwall',
       (120, 140, 160), 0.5)
m.rod((BATH_X - 0.06, 2.0, 1.25), (BATH_X - 0.06, 2.6, 1.25), 0.012, 'metalic128', sides=6)
m.box((BATH_X - 0.085, 2.08, 0.72), (BATH_X - 0.045, 2.52, 1.26), 'mp_cloth_subwall', (190, 150, 90), 0.6, skip='')
m.box((BATH_X - 0.13, 2.75, 1.3), (BATH_X, 3.25, 1.33), 'sa_wood08_128', skip='X')
for y, high, colour in ((2.85, 0.16, (90, 130, 170)), (2.98, 0.1, (190, 70, 60)), (3.12, 0.07, (210, 200, 170))):
    m.rod((BATH_X - 0.065, y, 1.33), (BATH_X - 0.065, y, 1.33 + high), 0.035, 'metalic128', colour, sides=8)

# the small table of the television
table(-0.6, FRONT_LEFT + 0.06, 0.3, FRONT_LEFT + 0.6, 0.6, 'sa_wood08_128')
# a stool, a toolbox and a coil of wire at the workbench
m.rod((-4.3, 2.55, 0.5), (-4.3, 2.55, 0.55), 0.17, 'sa_wood08_128', sides=10)
for dx, dy in ((-0.1, -0.1), (0.1, -0.1), (0.1, 0.1), (-0.1, 0.1)):
    m.rod((-4.3 + dx, 2.55 + dy, 0.5), (-4.3 + 1.4 * dx, 2.55 + 1.4 * dy, 0.0), 0.018, 'metalic128', (90, 90, 95), sides=5)
m.solid((-4.48, 2.37, 0), (-4.12, 2.73, 0.55))
m.box((-3.95, 3.2, 0.82), (-3.62, 3.38, 0.98), 'metalic128', (170, 50, 40), skip='z')
m.rod((-3.87, 3.29, 1.01), (-3.7, 3.29, 1.01), 0.012, 'ar_dark', sides=5)

# ---- curtains
def curtains(at, facing, width, z0, z1, cloth, seed, sides=(-1, 1), walls=(9.0, 9.0)):
    """A rod over a window of the building with a curtain at each side of it. `at` is on the floor under its middle.
    walls: how far the wall goes from the middle, to the left and to the right of someone who looks at the window."""
    s = sets.Set(p, 'curtain', at, facing, seed)
    low, high, w = max(0.03, z0 - FLOOR - 0.12), min(H - 0.03, z1 - FLOOR + 0.08), width / 2
    ends = [min(w + 0.28, walls[i] - 0.02) if side in sides else w + 0.05 for i, side in enumerate((-1, 1))]
    s.mesh.rod((-ends[0], -0.09, high), (ends[1], -0.09, high), 0.016, 'sa_wood08_128')
    for i, side in enumerate((-1, 1)):
        if side in sides:
            sets._drape(s.mesh, side * (w - 0.08), side * ends[i] - side * 0.02, low, high - 0.01, 'ah_curtains1', cloth)
    s.mesh.make()


OLIVE, RUST, SLATE = (150, 150, 105), (185, 115, 80), (130, 150, 170)
curtains((RIGHT, -1.835, FLOOR), 180, 1.23, -3.34, -1.36, OLIVE, 1, walls=(1.1, 1.15))
# The bedroom partition leaves no wall beside this window, so it has a blind that is partly let down.
blind = sets.Set(p, 'curtain', (RIGHT, 3.05, FLOOR), 180, 2)
blind.mesh.rod((-0.56, -0.05, 2.46), (0.56, -0.05, 2.46), 0.035, 'sa_wood08_128')
blind.mesh.box((-0.55, -0.05, 1.98), (0.55, -0.035, 2.45), 'beigehotel_128', (215, 200, 170), skip='Y')
blind.mesh.rod((-0.56, -0.045, 1.98), (0.56, -0.045, 1.98), 0.016, 'sa_wood08_128')
blind.mesh.make()
curtains((LEFT, -0.09, FLOOR), 0, 1.28, -3.19, -1.36, RUST, 3)
curtains(((2.47 + 6.04) / 2, FRONT, FLOOR), 90, 3.57, -3.59, -1.52, OLIVE, 4)
curtains(((2.62 + 5.88) / 2, BACK, FLOOR), 270, 3.26, -3.19, -1.33, SLATE, 5, walls=(9.0, 1.9))

# ---- our models
m.make()
p.make([shell.part()], (0, 0, 0), shell.collision(), name='ar_fort_house')
glass = p.make([panes.part()], (0, 0, 0), panes.collision(), name='ar_fort_glass')
glass.flags = 0x4  # drawn last
for q in glass.parts:
    q.day[:], q.night[:] = (200, 200, 200, 255), (105, 100, 90, 255)


# ---- furniture and doors of the game
def turn(degrees):
    a = math.radians(degrees)
    return np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))


def stand(number, x, y, degrees=0, z=0.0, solid=None):
    """A model of the game, turned counter-clockwise, with the middle of its outline at (x, y) and its underside z over the floor.
    solid: the (width, depth, height) of a box for a model that has no collision."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), turn(degrees) @ building.rows, number=number)
    v = np.vstack([q.v for q in thing.parts]) @ turn(degrees)
    thing.position = p.world(np.array((x, y, FLOOR + z)) - (*((v.min(0) + v.max(0))[:2] / 2), v.min(0)[2]))[0]
    p.room.append(thing)
    if solid:
        w, d, h = solid
        things.mesh.solid((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h))
    return thing


# Doors. Each starts at the left end of its doorway.
old_front = next(t for t in p.context if t.number == 1506 and np.linalg.norm(building.local(t.position)[:2] - (-3.68, -2.37)) < 0.2)
front_door = p.swap_door(old_front.name, 'front')
back_door = p.door('front', (-3.21, 3.54, -3.81), 0, (-88, 88))
p.door('worn', (BATH_DOOR[0] - 0.03, BATH_Y + 0.05, FLOOR), 0)
p.door('dark', (SPLIT + 0.05, RADIO_DOOR[1] + 0.03, FLOOR), 270)
p.door('panel', (SPLIT + 0.05, SIT_DOOR[0] - 0.03, FLOOR), 90)
p.door('panel', (BED_DOOR[1] + 0.03, BEDROOM + 0.05, FLOOR), 180)

m = things.mesh
things.mesh = sets.Mesh(things)  # a second group of our own things, for the boxes of the furniture
extra = things.mesh

# radio room: the chair at the desk, the tapes on steel shelves, the filing cabinet, a fan and a lamp
stand(1714, 2.75, -3.85, -90 + 12, solid=(0.65, 0.65, 1.2))
sets.shelves(p, (RIGHT, -3.9, FLOOR), 180, units=2, levels=4, goods=('parcels',), height=1.6, empty=0.3, seed=5)
stand(2000, 6.82, -0.98, -90)
stand(2192, 1.85, -5.12, 40, DESK)
stand(2196, 1.72, -2.52, 130, DESK)
stand(2196, -4.7, 2.98, -30, 0.82)

# kitchen and living room
sets.kitchen(p, (-5.44, FRONT_LEFT, FLOOR), 90, units=('sink', 'fridge'), style='marble', splash='mp_gs_kitchwall', wall_shelf=False,
             things=0, seed=4)
stand(2144, -6.5, 1.02, 0, solid=(0.62, 0.76, 1.1))             # his old stove, against the bathroom wall
stand(1433, -4.75, -0.1, 0, solid=(1.0, 1.0, 0.75))
stand(2636, -5.5, -0.1, 180, solid=(0.45, 0.45, 1.1))
stand(2636, -4.0, -0.15, 6, solid=(0.45, 0.45, 1.1))
stand(2831, -4.8, -0.05, 20, 0.73)
stand(2500, -4.55, FRONT_LEFT + 0.3, 90, 0.99)
stand(1757, -0.15, BACK_LEFT - 0.58, 0)                    # couch with its back to the back wall
stand(1814, -0.15, 1.45, 0)                                # low table
stand(2852, -0.45, 1.45, 30, 0.47)                         # magazines
stand(1748, -0.15, FRONT_LEFT + 0.34, 180, 0.601)
stand(2834, -0.15, 1.45, 0, 0.002)                         # rug
# sitting room
stand(1711, 5.3, 0.27, 124)                               # armchair that looks at the fire
stand(2096, 3.75, 1.75, 82, solid=(0.6, 0.7, 1.0))     # rocking chair
stand(2841, 5.6, FIRE, 0, 0.003)
# bathroom
sets.bathroom(p, (LEFT, 2.48, FLOOR), 0, width=1.9, mirror='cabinet', tiles='mp_gs_kitchwall', towel=(160, 130, 80), seed=3)
# bedroom: an iron bed, a night stand, a chair and his chest of drawers
stand(1800, 5.93, 5.35, 90, solid=(2.4, 1.24, 1.2))
stand(2328, 6.72, 4.33, 0)
stand(2196, 6.72, 4.33, -60, 0.76)
stand(1741, 1.87, 5.4, 90)
# Its knobs and drawers are the same pale wood as the rest and could not be seen: dark knobs, and dark gaps between the drawers.
DARK_WOOD = (70, 48, 30)
trim = sets.Mesh(things)
for knob_y in (4.717, 6.082):
    for knob_z in (0.221, 0.537, 0.857):
        trim.box((2.261, knob_y - 0.036, knob_z - 0.036), (2.271, knob_y + 0.036, knob_z + 0.036), sets.WHITE, DARK_WOOD, skip='xyYzZ')
for gap_z in (0.382, 0.705):
    trim.box((2.203, 4.65, gap_z - 0.012), (2.206, 6.15, gap_z + 0.012), sets.WHITE, DARK_WOOD, skip='xyYzZ')
trim.make()
stand(2841, 5.6, 3.9, 0, 0.002)
wardrobe = sets.changing_corner(p, ((WING + CORNER_X) / 2, BEDROOM + 0.1, FLOOR), 90, width=CORNER_X - WING, behind=1.2, height=H,
                                wall='sa_wood07_128', door_frame='sa_wood08_128', zone=False,
                                floor=((WING + CORNER_X) / 2 - 5.0, (CORNER_X - WING) / 2, 2.5), seed=8)
extra.make()

# lamps on cords, and one lamp of the game for the radio room that glows at night
for x, y, colour in ((-4.7, -0.1, (215, 160, 90)), (-0.2, 0.6, (225, 205, 150)), (-6.1, 2.45, (230, 230, 220)),
                     (4.0, 0.85, (210, 150, 100)), (3.6, 4.9, (170, 180, 190))):
    sets.ceiling_lamps(p, (x, y, FLOOR), -90, ceiling=H, columns=1, style='shade', colour=colour, seed=int(x * 7) % 50)
sets.ceiling_lamps(p, (3.9, -3.0, FLOOR), -90, ceiling=H, columns=1, style='bulb', seed=2)

# Large furniture of the game is only drawn from 30 to 50 m, and people would see it appear behind the windows.
for i, t in enumerate(p.room):
    size = np.ptp(np.vstack([t.world(q.v) for q in t.parts]), axis=0).max()
    if t not in p.new and t not in p.doors and t is not front_door and size > 1.9 and assets.models()[t.number][2] < 60:
        archive = t.archive
        t.collision = copy.copy(t.collision)
        p.model(t, 'ar_fort_far%d' % i)
        t.archive = archive

# ---- the building: its doorways and windows, the painted back door and windows, and the space inside
OUT_FRONT = p.room_wall(p.original, 1, -2.44, (-5.5, -3.5), (-4.3, -1.6))
OUT_BACK = p.room_wall(p.original, 1, 3.64, (-6.5, -3.5), (-5.0, -1.6))
SILL = FLOOR - 0.03
INSIDE = [((LEFT - 0.01, FRONT_LEFT - 0.1, FLOOR - 0.1), (SPLIT + 0.02, BACK_LEFT + 0.08, CEILING)),
          ((SPLIT - 0.02, FRONT - 0.06, FLOOR - 0.1), (RIGHT + 0.01, BACK + 0.07, CEILING))]
STREET = ((FRONT_DOOR[0], OUT_FRONT - 0.06, SILL), (FRONT_DOOR[1], FRONT_LEFT + 0.06, OUTER_TOP))
YARD = ((BACK_DOOR[0], BACK_LEFT - 0.06, SILL), (BACK_DOOR[1], OUT_BACK + 0.06, OUTER_TOP))
HOLES = []
for i, (axis, outer, inner, (s, e), (z0, _), texture, u) in enumerate(WINDOWS):
    low, high = sorted((inner - 0.02 if outer > inner else inner + 0.02, outer + (0.05 if outer > inner else -0.05)))
    top = window_hole(i)[3]
    HOLES.append(((low, s, z0), (high, e, top)) if axis == 0 else ((s, low, z0), (e, high, top)))
for bay in BAYS:
    left, right = bay['mouth']
    y0, y1 = sorted((bay['wall'], bay['wall'] + (-1.0 if bay['wall'] < 0 else 0.36)))
    HOLES.append(((left + 0.1, y0, bay['z'][0]), (right - 0.1, y1, min(bay['z'][1], bay_hole(bay)[3]) - 0.012)))
# Below the sill of the front bay, the building has a wall across its mouth, which would stand in the floor of the bay.
INSIDE.append(((BAYS[0]['mouth'][0] + 0.02, BAYS[0]['faces'][0][0][1] - 0.02, FLOOR - 0.03),
               (BAYS[0]['mouth'][1] - 0.02, FRONT, BAYS[0]['z'][0])))
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('des_adobedoor1', 'sw_wind10', 'sw_wind07')])
    for low, high in INSIDE + HOLES + [STREET, YARD]:
        q = cut.part(q, low, high)
    parts.append(q)
# The front frame starts 1 cm behind the face of the front door, because a frame that sticks out of it shows as a line on it.
parts.append(cut.frame((FRONT_DOOR[0], -2.425, SILL), (FRONT_DOOR[1], FRONT_LEFT, OUTER_TOP), 1, 'des_ghotwood1'))
parts.append(cut.frame((BACK_DOOR[0], BACK_LEFT, SILL), (BACK_DOOR[1], OUT_BACK, OUTER_TOP), 1, 'des_ghotwood1'))
# A wooden landing behind the back door, over the steps of the collision.
landing = Mesh()
landing.box((-3.4, 3.67, -4.41), (-1.5, 4.95, FLOOR - 0.25), 'des_ghotwood1', True, faces='xXYZ')
parts.append(landing.part())
solid = building.collision
wide = lambda o: ((o[0][0] - 0.08, o[0][1] - 0.06, o[0][2] - 0.05), (o[1][0] + 0.08, o[1][1] + 0.06, o[1][2]))
for low, high in [((LEFT - 0.01, FRONT_LEFT - 0.05, FLOOR - 0.035), (SPLIT + 0.02, BACK_LEFT + 0.01, CEILING + 0.02)),
                  ((SPLIT - 0.02, FRONT - 0.01, FLOOR - 0.035), (RIGHT + 0.01, BACK + 0.01, CEILING + 0.02)), wide(STREET), wide(YARD)] + HOLES + INSIDE[2:]:
    solid = cut.collision(solid, low, high)
# The collision of the building ends at the wall. The bays get their own walls and lid.
for bay in BAYS:
    top = bay_hole(bay)[3] + 0.02
    outline = sorted((q for f in bay['faces'] for q in f[:2]), key=lambda q: q[0])
    ring = [(bay['mouth'][0], bay['wall']), *outline, (bay['mouth'][1], bay['wall'])]
    low = bay_floor(bay)
    if low > FLOOR:  # nobody gets through the seat of the back bay
        for a, b in zip(ring[1:], ring[2:]):
            solid.add(np.array([(a[0], bay['wall'], low), (b[0], bay['wall'], low), (*b, low), (*a, low)]),
                      [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], int(solid.mat[0]))
    for a, b in zip(ring, ring[1:]):
        for quad in ([(*a, low), (*b, low), (*b, top), (*a, top)], [(a[0], bay['wall'], top), (b[0], bay['wall'], top), (*b, top), (*a, top)]):
            solid.add(np.array(quad), [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], int(solid.mat[0]))
for q in landing.solid:
    solid.add(q, [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], int(solid.mat[0]))
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_fort_shell')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

# ---- Open San Andreas: the teleport goes, the save point, the wardrobe and the locks come
p.remove_door('SVCUNT', -369.456, 1169.14)
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))
xyz = lambda q: '%.3f,%.3f,%.3f' % tuple(q)
at = lambda x, y, z: xyz(p.world((x, y, z))[0])


def turned_box(x0, y0, x1, y1):
    """A box for [Indoor.]: straight sides around its middle, then turned by Rotation."""
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + FLOOR - 0.3,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + CEILING + 0.3)


# The save point of the room SVCUNT is slot 5 of the save script.
SAVE_PICKUP, SAVE_POINT = (4.45, 4.95, FLOOR + 0.9), (1.98, 4.18, FLOOR + 0.02)
# The faces of the bedroom walls that CJ can stand before from elsewhere: the sitting room, the side yard and the back yard.
back_bay = [BAYS[1]['faces'][0][0], *(face[1] for face in BAYS[1]['faces'])]
bedroom_walls = [((SPLIT, BEDROOM), (RIGHT, BEDROOM)), ((WINDOWS[1][1], BEDROOM), (WINDOWS[1][1], back_bay[0][1])),
                 ((WINDOWS[1][1], back_bay[0][1]), back_bay[0]), *zip(back_bay, back_bay[1:]),
                 (back_bay[-1], (SPLIT, back_bay[-1][1])), ((SPLIT, BEDROOM), (SPLIT, back_bay[-1][1]))]
door_corners = [(v.min(0), v.max(0)) for v in (np.vstack([building.local(t.world(q.v)) for q in t.parts])
                                               for t in p.doors + [front_door])]
saving.check(SAVE_PICKUP, SAVE_POINT, bedroom_walls, door_corners)
assert math.dist(SAVE_PICKUP[:2], wardrobe.spot[:2]) > saving.REACH + 0.2, 'the wardrobe scene would start a save'
away = p.world(SAVE_POINT)[0] - p.world(SAVE_PICKUP)[0]
HEADING = math.degrees(math.atan2(-away[0], away[1])) % 360  # CJ looks away from the icon
DOOR_LINES = ['Door%d=%d, %s' % (n + 1, t.number, xyz(t.position)) for n, t in enumerate((front_door, back_door))]
p.ini = '''[Indoor.HouseFortCarson]
Box=%(left)s
Rotation=%(angle).2f
Name=SVCUNT
Sky=12
Windows=1

[Indoor.HouseFortCarsonWing]
Box=%(right)s
Rotation=%(angle).2f
Name=SVCUNT
Sky=12
Windows=1

[SavePoint.HouseFortCarson]
Slot=5
Pickup=%(pickup)s
Point=%(point)s,%(heading).1f
Vanilla=2342.873,-1063.939,1048.523,2339.254,-1063.86,1048.023,90.773
Radius=60

; shut until the house is bought (property 5: $Property_Bought_Flags[5] = 1, at byte 2912 + 4 * 5)
[LockedDoors.HouseFortCarson]
Bit=2932,0
%(doors)s

[SwingDoors.HouseFortCarson]
%(swing)s
''' % {'left': turned_box(LEFT, FRONT_LEFT, SPLIT, BACK_LEFT), 'right': turned_box(SPLIT, FRONT, RIGHT, BACK), 'angle': ANGLE % 180,
       'pickup': at(*SAVE_PICKUP), 'point': at(*SAVE_POINT), 'heading': HEADING, 'doors': '\n'.join(DOOR_LINES),
       'swing': DOOR_LINES[0] + ', -88,88'}  # p.door writes the lines of the other doors
p.ini += wardrobe.zone
music.add(p, 'radio', RADIO_AT, 'K-DST', hours=(0, 0), volume=0.4, reach=10)  # nobody lives here now, so it starts only by hand

# ---- what must work
p.street = p.world((-2.9, -7.6, FLOOR - 0.45))[0]
p.opening((FRONT_DOOR[0], OUT_FRONT, SILL), (FRONT_DOOR[1], FRONT_LEFT, OUTER_TOP))
p.opening((BACK_DOOR[0], BACK_LEFT, SILL), (BACK_DOOR[1], OUT_BACK, OUTER_TOP))
for (axis, outer, inner, *_), (low, high) in zip(WINDOWS, HOLES):
    low, high = list(low), list(high)
    low[axis], high[axis] = sorted((inner, outer))
    p.opening(tuple(low), tuple(high), axis)
for bay in BAYS:
    low, high = sorted((-6.78 if bay['wall'] < 0 else 6.766, bay['wall']))
    p.opening((bay['mouth'][0] - 0.1, low, bay_floor(bay) + (0.25 if bay['wall'] < 0 else 0)), (bay['mouth'][1] + 0.1, high, bay_hole(bay)[3]))
p.explain('des_ghotwood1 on ar_fort_shell is mirrored', 'plain boards without text, inside the two doorways and on the landing')
p.explain('seats: kb_chair01 at (5.45, 0.35)', 'the armchair looks at the fire in the stone fireplace')
p.explain('sill: no floor or ground', 'the two bays are windows, not doors: there is a floor or a seat inside them and open air outside')
spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'inside the front door': spot(-2.9, -1.5), 'kitchen': spot(-5.9, -0.7), 'workbench': spot(-3.7, 2.45),
           'bathroom': spot(-5.6, 2.3), 'living room couch': spot(-1.2, 1.6), 'radio desk': spot(3.3, -4.6),
           'front bay': spot(3.6, -5.4), 'map board': spot(4.4, -1.4), 'sitting room fire': spot(6.35, 0.2),
           'bedroom': spot(5.4, 3.1), 'save point': spot(*SAVE_POINT[:2]), 'save icon': spot(*SAVE_PICKUP[:2]),
           'wardrobe': p.world(wardrobe.spot)[0], 'corner behind the changing wall': spot(2.9, 3.0),
           'behind the house': p.world((-2.45, 5.6, FLOOR - 0.45))[0]}
eye = lambda x, y: p.world((x, y, FLOOR + 1.65))[0]
EYES = [eye(*q) for q in ((-2.9, -1.5), (-2.45, 2.4), (-5.6, -0.8), (-5.8, 2.4), (0.6, 0.6), (0.6, -1.4), (3.2, -1.6), (4.4, -4.8),
                          (2.6, 0.9), (5.9, 2.0), (5.4, 3.2), (3.0, 5.2), (6.2, 3.3))]


def shot(eye_at, target, fov=85, size=(800, 500), cut_at=None):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov,
                         cut=None if cut_at is None else building.position[2] + cut_at)


def sheet(shots, size=(800, 500), columns=2):
    out = Image.new('RGB', (columns * size[0], (len(shots) + columns - 1) // columns * size[1]))
    for i, s in enumerate(shots):
        out.paste(shot(s[0], s[1], s[2] if len(s) > 2 else 85, size, *s[3:]), (size[0] * (i % columns), size[1] * (i // columns)))
    return out


Z = FLOOR
VIEWS = (((-2, -14, -1.6), (0, -3, -2.6), 70), ((-3, 14, -0.5), (0, 3, -2.8), 70),
         ((0.7, -1.35, Z + 1.9), (-5.5, 1.4, Z + 0.7)), ((-3.2, -1.7, Z + 1.8), (-0.2, 3.2, Z + 0.8)),
         ((-4.0, 2.4, Z + 1.85), (-5.8, -2.0, Z + 0.7)), ((-1.0, 3.0, Z + 1.85), (-3.0, -2.0, Z + 0.8)),
         ((5.6, -2.2, Z + 1.85), (1.6, -4.4, Z + 0.8)), ((2.4, -4.6, Z + 1.85), (5.2, -0.8, Z + 1.0)),
         ((3.0, -1.2, Z + 1.85), (6.8, -4.6, Z + 0.7)), ((1.8, 1.9, Z + 1.9), (6.8, 0.2, Z + 0.7)),
         ((6.4, 1.9, Z + 1.9), (2.0, -0.2, Z + 0.7)), ((5.4, 2.55, Z + 1.9), (5.6, 5.8, Z + 0.6)),
         ((2.0, 5.9, Z + 1.9), (6.5, 3.6, Z + 0.7)), ((-5.5, 1.7, Z + 1.9), (-6.6, 3.0, Z + 0.6)))
PLAN = ((0.1, 0.35, 18.0), (0.1, 0.4, -3.0), CEILING - 0.15)

if __name__ == '__main__':
    # With the argument "views" or "progress" we only draw pictures, so that each run stays short.
    if 'views' in sys.argv:
        sheet(VIEWS).save(os.path.join(p.save(), 'views.png'))
    elif 'progress' in sys.argv:
        image = Image.new('RGB', (1600, 900), (30, 30, 30))
        for i, k in enumerate((0, 6, 7, 2, 9, 11, 3, 5)):
            image.paste(shot(VIEWS[k][0], VIEWS[k][1], 85 if k else 70, (400, 300)), (400 * (i % 4), 300 * (i // 4)))
        # The house from above, turned so that the street is at the bottom.
        eye_at, target, cut_at = PLAN
        plan = scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], (900, 800), 40,
                             cut=building.position[2] + cut_at, up=tuple(building.rows[1]))
        image.paste(plan.resize((338, 300)), (631, 600))
        image.save(os.path.join(p.save(), 'progress.png'))
    else:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
