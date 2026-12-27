"""Works No. 2 of the San Fierro Municipal Tramways: the shop in the north pier shed of the Esplanade, across from the tram rails,
where three people keep the old cars running.

The shed (pier1_sfe) could never be entered. We take the ground floor behind two of its arches: the south one becomes the car
gate, and the north one the glazed front with the door. Inside are one car of the game on its rails over an inspection pit, the
wheel lathe, the patterns and brass parts, the destination signs, the caps, the wooden map of the lines and a small office.

The room frame: X goes east, into the building, from the inner face of the front wall; Y goes north; Z is the height over our
floor. The building is not turned, so a point of the room is a point of the building plus ORIGIN.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import assets
import col
import cut
import dff
import life
import moving
import music
import pictures
import scene
import sets
import stairs
import txd
from place import Place

p = Place('TramDepotSF', 'pier1_sfe', (-1535.4, 1054.5), 100240)
B = p.building

# The inner face of the front wall, the south wall, and the floor, 6 cm over the pavement.
CORNER = (-1547.36, 1086.60, 6.25)
ORIGIN = np.array(CORNER) - B.position
W, D, H = 14.0, 13.2, 6.5
FRONT = -0.30                                  # the front face of the building
GLAZE = -0.15                                  # the plane of our gate and windows
# The two arches, at the places of the painted ones. HALF: half of the width. The curve starts at SPRING and ends at APEX.
GATE_Y, DOOR_Y, HALF, SPRING, APEX = 3.15, 9.87, 2.27, 3.80, 6.27
DOOR_HALF, DOOR_TOP = 0.72, 2.39
# The car stands on rails with the gauge of a real tram, with its front to the gate.
TRACK = (GATE_Y - 0.72, GATE_Y + 0.72)
CAR_X, CAR_Z = 5.23, 1.55                      # the middle of the car, and the origin of its model over our floor
PIT_X, PIT_FOOT, PIT_TOP = 2.0, 9.8, 12.8      # the flat part of the pit, then the stair up to the floor
PIT_Y = (GATE_Y - 0.60, GATE_Y + 0.60)
DEEP = 1.75
OFFICE_X, OFFICE_Y, OFFICE_H = 9.8, 9.0, 2.8
OFFICE_DOOR = (10.40, 11.29)
MAP_Y, MAP_Z = (4.7, 7.9), (1.05, 4.25)


def L(x, y, z=0.0):
    """A point of the room in the frame of the building."""
    return np.array((x, y, z), float) + ORIGIN


def world(x, y, z=0.0):
    return p.world(L(x, y, z))[0]


def heading(dx, dy):
    return round(math.degrees(math.atan2(-dx, dy))) % 360


# ------------------------------------------------------------------------------------------------------------- textures
def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise(size, cells, seed):
    small = np.random.default_rng(seed).random((cells, cells))
    return np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize(size, Image.BICUBIC), float) / 255 - 0.5


def image(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def game(archive, name, size):
    return txd.decode(txd.find(archive, name)).convert('RGB').resize(size, Image.LANCZOS)


# The brick of the car barn of the game, a plain part of its wall between the mouldings.
brick = game('tramstatsfw', 'tramstation3_sfw', (1024, 1024)).crop((40, 250, 360, 570)).resize((256, 256), Image.LANCZOS)
brick = image(np.asarray(brick, float) * (0.86, 0.80, 0.76))
p.texture('td_brick', brick, plain=True)
grey = np.asarray(brick, float).mean(2, keepdims=True)
p.texture('td_cream', image(np.array((208, 198, 170.0)) + (grey - grey.mean()) * 0.55 + noise((256, 256), 9, 3)[..., None] * 24), plain=True)
p.texture('td_green', image(np.array((62, 86, 70.0)) + (grey - grey.mean()) * 0.6 + noise((256, 256), 9, 4)[..., None] * 24), plain=True)
p.texture('td_plain', Image.new('RGB', (16, 16), (240, 240, 240)), plain=True)
for name, source in (('cj_wood1', 'contachou1_lae2'), ('metalic_64', 'contachou1_lae2')):
    p.texture(name, like=(source, name))
p.texture('td_stone', like=('pier_sfe', 'pierhead3_sfe'))
sets.glass(p)
for name in ('tramtexpage', 'tramwood', 'tram92signs128'):
    p.texture(name, like=('tram', name))
for name in ('vehiclegeneric256', 'vehiclelights128'):
    p.texture(name, like=('vehicle', name))

# The floor: one picture of old concrete, with oil under the car and the lathe, a yellow line around the pit and worn paths.
concrete = np.asarray(game('sf_gene', 'ws_rooftarmac1', (256, 256)).convert('L'), float)
floor = 112 + (np.tile(concrete, (4, 4)) - concrete.mean()) * 0.26 + noise((1024, 1024), 12, 7) * 18 + noise((1024, 1024), 190, 12) * 16
floor = np.stack([floor * 1.01, floor * 0.98, floor * 0.92], 2)
yy, xx = np.mgrid[0:1024, 0:1024]
fx, fy = (xx + 0.5) / 1024 * W, (1 - (yy + 0.5) / 1024) * D
ragged = noise((1024, 1024), 60, 8) * 0.9
for cx, cy, rx, ry, dark in ((2.6, 2.3, 1.4, 0.5, 0.55), (6.5, 4.1, 1.8, 0.5, 0.5), (9.4, 2.2, 0.9, 0.5, 0.45), (4.6, 11.7, 1.8, 0.6, 0.5),
                             (4.2, 6.9, 1.3, 0.8, 0.45), (7.4, 7.3, 0.4, 0.3, 0.3), (12.4, 1.4, 0.9, 0.7, 0.3), (9.4, 5.4, 0.7, 0.6, 0.35),
                             (2.8, 0.9, 1.2, 0.4, 0.35)):
    k = np.clip((1.25 - np.hypot((fx - cx) / rx, (fy - cy) / ry) + ragged) * 1.6, 0, 1)[..., None] * dark
    floor = floor * (1 - k) + np.array((36, 30, 22)) * k
line = ((fx > PIT_X - 0.42) & (fx < PIT_TOP + 0.42) & (fy > TRACK[0] - 0.42) & (fy < TRACK[1] + 0.42)) & \
    ~((fx > PIT_X - 0.33) & (fx < PIT_TOP + 0.33) & (fy > TRACK[0] - 0.33) & (fy < TRACK[1] + 0.33))
worn = np.clip(0.75 + noise((1024, 1024), 45, 9) * 1.4, 0, 1)[..., None] * line[..., None]
floor = floor * (1 - worn) + np.array((190, 150, 40)) * worn
p.texture('td_floor', image(floor), plain=True)
p.texture('td_pitfloor', image(np.array((88, 82, 72.0)) + noise((256, 256), 8, 13)[..., None] * 40 + noise((256, 256), 60, 14)[..., None] * 24), plain=True)
# White tiles of the pit, grey with forty years of grease towards the bottom.
tiles = np.full((256, 256, 3), (196, 192, 180.0)) + noise((256, 256), 6, 11)[..., None] * 45
tiles[(np.arange(256) % 32 < 2), :] = (104, 100, 92)
tiles[:, (np.arange(256) % 32 < 2)] = (104, 100, 92)
p.texture('td_tile', image(tiles), plain=True)

# ---- the sheet with every sign and paper.
sheet = Image.new('RGB', (1024, 1024), (128, 128, 128))
SHEET = {}
INK, RED, CREAM, PEN = (32, 30, 28), (146, 34, 24), (234, 226, 200), (30, 42, 100)


def paper(name, box, back, lines, border=None, grain=4):
    """lines: (text, font, size, colour, y of the middle, x of the middle or None for the centre)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    base = np.array(back, float) + noise((w, h), 7, len(SHEET) + 20)[..., None] * grain * 3
    im = image(base)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=3)
    for text, face, size, colour, y, x in lines:
        while d.textlength(text, font=font(size, face)) > (w * 0.9 if x is None else 2 * min(x, w - x)):
            size -= 1
        d.text((w / 2 if x is None else x, y), text, font=font(size, face), fill=colour, anchor='mm')
    sheet.paste(im, (x0, y0))
    SHEET[name] = box
    return ImageDraw.Draw(sheet)


# Destination boards in the style of the signs of the game's cars, which hang between them.
YELLOW = (202, 176, 62)
NAMES = ('DOHERTY', 'OCEAN FLATS', 'JUNIPER HILL', "KING'S", 'EASTER BASIN', 'SANTA FLORA', 'HASHBURY', 'PARADISO',
         'CAR BARN', 'SPECIAL', 'NOT IN SERVICE', 'QUEENS')
for i, text in enumerate(NAMES):
    x, y = 256 * (i % 4), 64 * (i // 4)
    paper('dest%d' % i, (x, y, x + 256, y + 62), YELLOW, [], INK)
    # Tall, narrow letters as on the signs of the game: we write wide and press the word together.
    face = font(52, 'timesbd')
    word = Image.new('L', (int(face.getlength(text)) + 4, 60), 0)
    ImageDraw.Draw(word).text((2, 30), text, font=face, fill=255, anchor='lm')
    word = word.resize((min(word.width, 236), 60), Image.LANCZOS)
    sheet.paste(Image.new('RGB', word.size, INK), (x + 128 - word.width // 2, y + 1), word)
paper('plate', (0, 192, 512, 320), (176, 138, 70), [('MRS. ODILE MARCHAND', 'timesbd', 40, (44, 30, 10), 28, None),
                                                   ("First car from King's, 5.12", 'times', 30, (44, 30, 10), 68, None),
                                                   ('every working day  1938 - 1988', 'times', 30, (44, 30, 10), 101, None)], (96, 70, 30))
d = paper('times', (512, 192, 768, 576), (228, 222, 200), [('S.F. MUNICIPAL TRAMWAYS', 'georgiab', 18, INK, 22, None),
                                                           ('FIRST AND LAST CARS', 'arialbd', 20, RED, 48, None),
                                                           ('from the Car Barn', 'georgia', 17, INK, 72, None)])
rows = (('LINE 1  Waterfront', None), ('weekdays', '5.12   0.40'), ('Saturday', '6.00   1.10'), ('Sunday', '7.05   0.10'),
        ('LINE 2  Calton', None), ('weekdays', '5.30   0.25'), ('Saturday', '6.10   0.55'), ('Sunday', '7.20   23.50'),
        ('LINE 3  Western Hill', None), ('suspended', '-      -'), ('bus from Garcia', '6.00   22.00'))
for i, (a, b) in enumerate(rows):
    y = 192 + 104 + i * 25
    d.text((524, y), a, font=font(17 if b is None else 16, 'arialbd' if b is None else 'arial'), fill=INK, anchor='lm')
    if b:
        d.text((756, y), b, font=font(16, 'cour'), fill=INK, anchor='rm')
paper('quake', (0, 320, 512, 448), (236, 230, 208), [('LINE 3  -  WESTERN HILL', 'arialbd', 36, RED, 36, None),
                                                    ('No cars since the earthquake.', 'arial', 30, INK, 82, None),
                                                    ('Lamps to stay dark until the track is passed.', 'arial', 22, INK, 112, None)], RED)
paper('umbrellas', (0, 448, 256, 576), (238, 232, 170), [('UMBRELLAS 1992', 'segoepr', 26, PEN, 28, None),
                                                         ('found:  57', 'segoepr', 28, PEN, 66, None),
                                                         ('claimed:  1', 'segoepr', 28, PEN, 102, None)])
paper('enamel', (0, 576, 768, 704), (28, 56, 92), [('SAN FIERRO MUNICIPAL TRAMWAYS', 'georgiab', 44, CREAM, 42, None),
                                                  ('WORKS  No. 2    -    PLEASE USE THE SIDE DOOR', 'georgia', 30, CREAM, 94, None)], CREAM)
paper('painting', (256, 448, 512, 576), YELLOW, [], INK)
d = ImageDraw.Draw(sheet)
d.text((256 + 14, 448 + 42), 'ESPLAN', font=font(38, 'timesbd'), fill=INK, anchor='lm')
done = 256 + 16 + d.textlength('ESPLAN', font=font(38, 'timesbd'))
d.text((done, 448 + 42), 'ADE', font=font(36, 'times'), fill=(150, 132, 70), anchor='lm')       # still in pencil
d.text((384, 448 + 98), 'NORTH', font=font(36, 'times'), fill=(160, 142, 76), anchor='mm')
paper('pitcard', (768, 576, 1024, 704), (232, 228, 214), [('CAR ON THE ROAD?', 'arialbd', 24, RED, 30, None),
                                                         ('Count the men', 'arialbd', 24, INK, 68, None),
                                                         ('in the pit first.', 'arialbd', 24, INK, 100, None)], RED)
d = paper('calendar', (768, 192, 960, 576), (236, 232, 222), [('DECEMBER', 'arialbd', 26, RED, 188, None), ('1992', 'arialbd', 20, INK, 214, None),
                                                              ('GARCIA HARDWARE', 'georgiab', 18, (30, 60, 110), 360, None)])
for i in range(31):
    d.text((768 + 18 + ((i + 2) % 7) * 26, 192 + 242 + ((i + 2) // 7) * 24), str(i + 1), font=font(14, 'arial'), fill=INK, anchor='mm')
PHOTOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'photos')


def photo(name, make):
    path = os.path.join(PHOTOS, name + '.png')
    if not os.path.exists(path):
        os.makedirs(PHOTOS, exist_ok=True)
        make().save(path)
    return Image.open(path).convert('RGB')


def card(name, box, picture, caption):
    """A photo on a mount with a line in ink."""
    x0, y0, x1, y1 = box
    paper(name, box, (226, 218, 196), [(caption, 'segoepr', 20, PEN, y1 - y0 - 20, None)])
    sheet.paste(picture.resize((x1 - x0 - 16, y1 - y0 - 48), Image.LANCZOS), (x0 + 8, y0 + 8))


card('barn', (0, 704, 384, 960), photo('barn', lambda: pictures.photo((-2243, 505, 47), (-2300, 533, 38), (512, 320), radius=200, old=True, lod=True)),
     'The old car barn, 1932')
card('hill', (384, 704, 768, 960), photo('hill', lambda: pictures.photo((-2259, 885, 76), (-2268, 990, 66), (512, 320), radius=220, old=True, lod=True)),
     'Western Hill, the last summer')
d = paper('clock', (896, 704, 1024, 832), (92, 62, 40), [], grain=2)
d.ellipse((896 + 4, 704 + 4, 896 + 124, 704 + 124), fill=(232, 228, 214), outline=INK, width=5)
for k in range(12):
    a = k * math.pi / 6
    d.line((960 + 46 * math.sin(a), 768 - 46 * math.cos(a), 960 + 56 * math.sin(a), 768 - 56 * math.cos(a)), fill=INK, width=4)
d.line((960, 768, 960 - 30, 768 - 16), fill=INK, width=7)        # ten to ten
d.line((960, 768, 960 + 42, 768 - 26), fill=INK, width=4)
p.texture('td_sheet', sheet)


# ---- the great map: the map of the game as a board of inlaid wood, with the rails of the game's trams.
LOW, HIGH_ = (-2850, -260), (-1350, 1490)
SIZE = (878, 1024)


def great_map():
    radar = np.asarray(pictures.state_map(LOW, HIGH_, SIZE).convert('RGB'), float)
    water = (radar[..., 2] > radar[..., 0] + 25) & (radar[..., 2] > radar[..., 1] + 5)
    lum = np.asarray(pictures.state_map(LOW, HIGH_, SIZE).convert('L').filter(ImageFilter.SMOOTH), float)
    grain = noise(SIZE, 5, 30) * 20 + np.sin((np.mgrid[0:SIZE[1], 0:SIZE[0]][1] + noise(SIZE, 7, 31) * 60) / 3.1) * 7
    wood = np.array((206, 164, 106.0)) + (lum - 110)[..., None] * 0.55 + grain[..., None]
    sea = np.array((66, 58, 52.0)) + grain[..., None] * 0.6
    im = image(np.where(water[..., None], sea, wood))
    d = ImageDraw.Draw(im)
    pts = []
    for row in open(assets.GAME + 'data/paths/tracks3.dat'):
        q = row.split()
        if len(q) >= 3:
            pts.append((float(q[0]), float(q[1])))
    at = lambda q: pictures.on_map(q[0], q[1], LOW, HIGH_, SIZE)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        colour = (90, 82, 74) if western(x, y) else (172, 34, 24) if y < 700 else (30, 72, 130)
        d.line([at(a), at(b)], fill=colour, width=11)
    for text, x, y in (('DOHERTY', -2030, 130), ('GARCIA', -2400, -40), ("KING'S", -2130, 440), ('DOWNTOWN', -1760, 800),
                       ('CHINATOWN', -2240, 720), ('CALTON HEIGHTS', -2060, 980), ('ESPLANADE', -1900, 1270), ('OCEAN FLATS', -2620, 230),
                       ('JUNIPER HILL', -2560, 830), ('EASTER BASIN', -1640, 180)):
        d.text(at((x, y)), text, font=font(30, 'timesbd'), fill=(30, 18, 8), stroke_width=4, stroke_fill=(214, 180, 126), anchor='mm')
    d.rectangle((20, 20, 420, 108), fill=(214, 180, 126), outline=(40, 24, 12), width=5)
    d.text((220, 48), 'SAN FIERRO TRAMWAYS', font=font(31, 'timesbd'), fill=(30, 18, 8), anchor='mm')
    d.text((220, 86), '1  Waterfront    2  Calton    3  W. Hill', font=font(22, 'times'), fill=(30, 18, 8), anchor='mm')
    return im


def western(x, y):
    """The part of the loop that the earthquake has closed: the climb over the western hill."""
    return x < -2195 and 480 < y < 1290


p.texture('td_map', great_map().resize((1024, 1024), Image.LANCZOS))
# The stops with their lamps, at points of the rails of the game.
STOPS = ((-2254, 20), (-2157, 31), (-2007, 160), (-2004, 430), (-1900, 603), (-1712, 660), (-1545, 790), (-1680, 849),
         (-1900, 849), (-1760, 921), (-1584, 1100), (-1810, 1381), (-2006, 1308), (-2180, 1274),
         (-2265, 1140), (-2265, 940), (-2265, 720), (-2300, 509))


# ------------------------------------------------------------------------------------------------------------- meshes
class Stub:
    def texture(self, name):
        return name


LAMPS = ((3.0, 7.0), (7.2, 7.0), (11.6, 6.4), (3.6, 11.2), (7.8, 11.2), (3.0, 0.9), (8.6, 0.9), (12.0, 11.0))


class Mesh(sets.Mesh):
    """A model in the room frame, with warm pools of light under the lamps. lit: how strong they are on it."""

    def __init__(self):
        super().__init__(Stub())

    def paper(self, name, centre, normal, width, height, light=1.0, turn=0.0):
        """A piece of the sheet, readable from the side of `normal`."""
        x0, y0, x1, y1 = SHEET[name]
        self.picture('td_sheet', centre, normal, width, height, ((x0 + 1) / 1024, (y0 + 1) / 1024, (x1 - 1) / 1024, (y1 - 1) / 1024), light, turn)

    def picture(self, texture, centre, normal, width, height, box=(0, 0, 1, 1), light=1.0, turn=0.0):
        n = np.array(normal, float)
        right = np.cross((0, 0, 1.0), n) if abs(n[2]) < 0.9 else np.array((1.0, 0, 0))
        right /= np.linalg.norm(right)
        up = np.cross(n, right)
        a = math.radians(turn)
        right, up = right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a)
        c = np.array(centre, float)
        ring = [c - right * width / 2 - up * height / 2, c + right * width / 2 - up * height / 2,
                c + right * width / 2 + up * height / 2, c - right * width / 2 + up * height / 2]
        u0, v0, u1, v1 = box
        self.face(ring, n, texture, uv=np.array([(u0, v1), (u1, v1), (u1, v0), (u0, v0)]), light=light)

    def rod(self, start, end, radius, texture='td_plain', colour=(255, 255, 255), sides=8, caps=True, **kw):
        widest = max(radius, kw.get('end_radius') or 0)
        sides = min(sides, 4 if widest < 0.012 else 5 if widest < 0.025 else 6 if widest < 0.06 else sides)
        super().rod(start, end, radius, texture, colour, sides, caps and widest >= 0.012, **kw)

    def between(self, a, b, texture='td_plain', colour=(255, 255, 255), **kw):
        a, b = np.array(a, float), np.array(b, float)
        self.box(np.minimum(a, b), np.maximum(a, b), texture, colour, **kw)

    def disc(self, centre, axis, radius, thick, colour, hole=0.0, sides=12, texture='metalic_64'):
        """A wheel, a plate or, with a hole, a ring around the axis."""
        c, axis = np.array(centre, float), np.array(axis, float)
        x = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        ring = [x * math.cos(k) + y * math.sin(k) for k in np.arange(sides + 1) * 2 * math.pi / sides]
        for a, b in zip(ring, ring[1:]):
            out = (a + b) / 2
            self.face([c + a * radius, c + b * radius, c + b * radius + axis * thick, c + a * radius + axis * thick], out, texture, colour, 0.5)
            if hole:
                self.face([c + a * hole, c + b * hole, c + b * hole + axis * thick, c + a * hole + axis * thick], -out, texture, colour, 0.5, light=0.6)
            for z, n in ((0.0, -axis), (thick, axis)):
                q = [c + axis * z + a * radius, c + axis * z + b * radius]
                q += [c + axis * z + b * hole, c + axis * z + a * hole] if hole else [c + axis * z]
                self.face(q, n, texture, colour, 0.5)

    def make(self, origin=(0, 0, 0), flags=None, lit=True, solid=True, dim=1.0):
        part = self.part()
        v = np.array(part.v)
        if lit:
            at = v + origin
            d = np.stack([np.linalg.norm((at - (x, y, 3.6)) * (1, 1, 0.5), axis=1) for x, y in LAMPS], 1)
            pool = np.clip(0.70 + 0.34 * np.exp(-(d / 2.4) ** 2).sum(1), 0.70, 1.1)
            below = at[:, 2] < -0.05      # the pit has its own small lamps
            pool[below] = np.clip(0.55 + 0.5 * sum(np.exp(-((at[below, 0] - x) / 1.3) ** 2) for x in (3.2, 6.0, 8.8)), 0.55, 1.05)
            for colours, warm in ((part.day, (0.93, 0.91, 0.87)), (part.night, (0.90, 0.80, 0.64))):
                colours[:, :3] = np.clip(colours[:, :3] * pool[:, None] * warm * dim, 0, 255).astype(np.uint8)
        thing = p.make([part], L(*origin), self.collision if solid else col.Collision('new', 0))
        if flags:
            thing.flags = flags
        return thing


STEEL, IRON, DARK, BLACK = (168, 172, 176), (100, 102, 108), (62, 62, 66), (32, 32, 34)
BRASS, RUST, TIMBER, OAK, PINE = (214, 170, 84), (146, 92, 58), (150, 112, 80), (180, 140, 100), (232, 198, 146)
MAROON, BOTTLE = (122, 36, 30), (58, 92, 74)

# ------------------------------------------------------------------------------------------------------------- the shell
shell = Mesh()


def rect(m, axis, at, a, b, facing, texture, tile=2.0, colour=(255, 255, 255), **kw):
    """A rectangle across `axis`; a and b are the ranges on the two other axes, in their order."""
    i, j = [k for k in range(3) if k != axis]
    c = np.full((4, 3), at, float)
    c[:, i] = [a[0], a[1], a[1], a[0]]
    c[:, j] = [b[0], b[0], b[1], b[1]]
    n = np.zeros(3)
    n[axis] = facing
    m.face(c, n, texture, colour, tile=tile, **kw)


def steps(a, b, step=1.4):
    n = max(1, int(math.ceil((b - a) / step - 1e-6)))
    return list(np.linspace(a, b, n + 1))


def wall(axis, at, span, facing, holes=(), height=H, base=0.0):
    """A brick wall: painted green up to 1.3 m, bare brick above. holes: (from, to, z from, z to) along the other axis."""
    cuts = sorted({v for v in steps(*span)} | {h[k] for h in holes for k in (0, 1)})
    levels = sorted({base, 1.3, 3.0, 4.7, height} | {h[k] for h in holes for k in (2, 3) if base < h[k] < height})
    levels = [z for z in levels if base <= z <= height]
    for s0, s1 in zip(cuts, cuts[1:]):
        for z0, z1 in zip(levels, levels[1:]):
            if any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                continue
            shade = 0.85 if z0 == base else 0.86 if z1 >= height else 1.0
            rect(shell, axis, at, (s0, s1), (z0, z1), facing, 'td_green' if z1 <= 1.31 else 'td_brick', 1.6, light=shade)


def arc(centre, i, n=12):
    """A point of the curve of an arch: (along the wall, height), i from 0 (south) to n (north)."""
    a = math.pi * (1 - i / n)
    return centre + HALF * math.cos(a), SPRING + (APEX - SPRING) * math.sin(a)


wall(1, 0.0, (0, W), 1)
wall(1, D, (0, W), -1)
wall(0, W, (0, D), -1)
# The front wall, around the two arches.
for s0, s1 in ((0, GATE_Y - HALF), (GATE_Y + HALF, DOOR_Y - HALF), (DOOR_Y + HALF, D)):
    wall(0, 0.0, (s0, s1), 1)
for c in (GATE_Y, DOOR_Y):
    for i in range(12):
        (s0, z0), (s1, z1) = arc(c, i), arc(c, i + 1)
        shell.face([(0, s0, z0), (0, s1, z1), (0, s1, H), (0, s0, H)], (1, 0, 0), 'td_brick', tile=1.6, light=0.9)
        # The stone of the reveal, and a band of stone around the arch on the inner face.
        down = np.array((0, c - (s0 + s1) / 2, SPRING - (z0 + z1) / 2))
        shell.face([(FRONT, s0, z0), (FRONT, s1, z1), (0, s1, z1), (0, s0, z0)], down, 'td_stone', tile=1.2, light=0.82)
        out0, out1 = [(c + (s - c) * 1.09, SPRING + (z - SPRING) * 1.08) for s, z in ((s0, z0), (s1, z1))]
        shell.face([(0.012, s0, z0), (0.012, s1, z1), (0.012, *out1), (0.012, *out0)], (1, 0, 0), 'td_stone', tile=1.2)
    for s, n in ((c - HALF, 1), (c + HALF, -1)):
        rect(shell, 1, s, (FRONT, 0), (0, SPRING), n, 'td_stone', 1.2, light=0.86)
        rect(shell, 0, 0.012, (s - 0.2 if n > 0 else s, s if n > 0 else s + 0.2), (0, SPRING), 1, 'td_stone', 1.2)
    rect(shell, 2, 0.0, (FRONT, 0), (c - HALF, c + HALF), 1, 'td_stone', 1.2, light=0.8)
    shell.solid((FRONT, c - HALF, -0.15), (0, c + HALF, 0))
for s0, s1 in ((-0.2, GATE_Y - HALF), (GATE_Y + HALF, DOOR_Y - HALF), (DOOR_Y + HALF, D + 0.2)):
    shell.solid((FRONT, s0, -0.1), (0, s1, H))
shell.solid((-0.3, -0.2, -0.1), (W + 0.2, 0, H))
shell.solid((-0.3, D, -0.1), (W + 0.2, D + 0.2, H))
shell.solid((W, -0.2, -0.1), (W + 0.2, D + 0.2, H))

# The floor around the pit, one picture for all of it.
FLOORS = ((0.0, PIT_X, 0.0, D), (PIT_TOP, W, 0.0, D), (PIT_X, PIT_TOP, 0.0, PIT_Y[0]), (PIT_X, PIT_TOP, PIT_Y[1], D))
for x0, x1, y0, y1 in FLOORS:
    for a, b in zip(steps(x0, x1), steps(x0, x1)[1:]):
        for c, d_ in zip(steps(y0, y1), steps(y0, y1)[1:]):
            q = [(a, c, 0), (b, c, 0), (b, d_, 0), (a, d_, 0)]
            shell.face(q, (0, 0, 1), 'td_floor', uv=[(x / W, 1 - y / D) for x, y, _ in q], light=1.0)
    shell.solid((x0, y0, -0.12), (x1, y1, 0))
# The ceiling of boards, on three trusses of riveted steel.
for a, b in zip(steps(0, W, 2.4), steps(0, W, 2.4)[1:]):
    for c, d_ in zip(steps(0, D, 2.4), steps(0, D, 2.4)[1:]):
        rect(shell, 2, H, (a, b), (c, d_), -1, 'cj_wood1', 1.8, (170, 146, 120), light=0.9)
shell.solid((0, 0, H), (W, D, H + 0.1))
for x in (3.5, 7.0, 10.5):
    for z in (5.75, 6.38):
        shell.between((x - 0.06, 0.02, z), (x + 0.06, D - 0.02, z + 0.08), 'metalic_64', BOTTLE, tile=1.0)
    for i, (a, b) in enumerate(zip(steps(0, D, 1.65), steps(0, D, 1.65)[1:])):
        shell.between((x - 0.025, a - 0.025, 5.83), (x + 0.025, a + 0.025, 6.38), 'metalic_64', BOTTLE, skip='zZ')
        lo, hi = (a, b) if i % 2 else (b, a)
        shell.rod((x, lo, 5.83), (x, hi, 6.38), 0.022, 'metalic_64', BOTTLE, 4, caps=False)

# ---- the pit: tiled walls, a concrete floor and ten steps up at the far end.
rect(shell, 2, -DEEP, (PIT_X, PIT_FOOT), PIT_Y, 1, 'td_pitfloor', 2.0)
for y, n in ((PIT_Y[0], 1), (PIT_Y[1], -1)):
    for a, b in zip(steps(PIT_X, PIT_TOP, 1.2), steps(PIT_X, PIT_TOP, 1.2)[1:]):
        rect(shell, 1, y, (a, b), (-DEEP, -0.12), n, 'td_tile', 1.2)
    shell.between((PIT_X, y - 0.015 if n < 0 else y, -0.12), (PIT_TOP, y if n < 0 else y + 0.015, 0.004), 'metalic_64', (190, 150, 50),
                  skip='z', tile=1.0)
rect(shell, 0, PIT_X, PIT_Y, (-DEEP, 0), 1, 'td_tile', 1.2)
shell.solid((PIT_X - 0.15, PIT_Y[0] - 0.15, -DEEP - 0.15), (PIT_TOP, PIT_Y[1] + 0.15, -DEEP))
shell.solid((PIT_X - 0.15, PIT_Y[0] - 0.15, -DEEP), (PIT_TOP, PIT_Y[0], -0.12))
shell.solid((PIT_X - 0.15, PIT_Y[1], -DEEP), (PIT_TOP, PIT_Y[1] + 0.15, -0.12))
shell.solid((PIT_X - 0.15, PIT_Y[0], -DEEP), (PIT_X, PIT_Y[1], -0.12))
RUN, RISE = (PIT_TOP - PIT_FOOT) / 10, DEEP / 10
for i in range(10):
    x, z = PIT_FOOT + RUN * i, -DEEP + RISE * (i + 1)
    rect(shell, 0, x, PIT_Y, (z - RISE, z), -1, 'metalic_64', 0.8, (120, 118, 112))
    rect(shell, 2, z, (x, x + RUN), PIT_Y, 1, 'metalic_64', 0.6, (150, 146, 138))
    shell.between((x, PIT_Y[0] + 0.02, z - 0.004), (x + 0.05, PIT_Y[1] - 0.02, z + 0.004), 'td_plain', (196, 156, 40), skip='z')
    shell.solid((x, PIT_Y[0], -DEEP - 0.15), (x + RUN, PIT_Y[1], z))
stairs.add(p, L(PIT_FOOT, GATE_Y, -DEEP), L(PIT_TOP, GATE_Y, 0.0), PIT_Y[1] - PIT_Y[0], 10)
# A rail on both sides of the stair, where no car covers it.
for y in (PIT_Y[0] - 0.05, PIT_Y[1] + 0.05):
    for x in (9.85, 10.75, 11.65):
        shell.rod((x, y, 0), (x, y, 0.98), 0.022, 'metalic_64', IRON, 6, caps=False)
    for z in (0.55, 0.98):
        shell.rod((9.8, y, z), (11.7, y, z), 0.022, 'metalic_64', (196, 156, 40), 6)
    shell.solid((9.8, y - 0.02, 0), (11.7, y + 0.02, 1.0))
# The lamps and the tools in the pit.
for x in (3.2, 6.0, 8.8):
    for y, n in ((PIT_Y[0], 1), (PIT_Y[1], -1)):
        shell.between((x - 0.14, y, -0.42), (x + 0.14, y + 0.05 * n, -0.28), 'metalic_64', IRON)
        rect(shell, 1, y + 0.053 * n, (x - 0.11, x + 0.11), (-0.40, -0.30), n, 'td_plain', colour=(255, 236, 180), light=1.6)
# A hand lamp on its cable, hooked to the edge, a tray and three spanners.
shell.rod((4.6, PIT_Y[1] - 0.03, -0.02), (4.75, PIT_Y[1] - 0.07, -0.55), 0.008, 'td_plain', BLACK, 4, caps=False)
shell.rod((4.75, PIT_Y[1] - 0.07, -0.72), (4.75, PIT_Y[1] - 0.07, -0.55), 0.045, 'td_plain', (255, 226, 150), 8, end_radius=0.02)
shell.between((7.2, PIT_Y[0], -0.92), (7.9, PIT_Y[0] + 0.14, -0.89), 'metalic_64', IRON)
for k, x in enumerate((7.28, 7.46, 7.66)):
    shell.rod((x, PIT_Y[0] + 0.07, -0.875), (x + 0.12 + 0.03 * k, PIT_Y[0] + 0.09, -0.875), 0.012, 'metalic_64', STEEL, 5)
shell.between((3.0, PIT_Y[0] + 0.05, -DEEP), (3.55, PIT_Y[0] + 0.32, -DEEP + 0.18), 'metalic_64', MAROON)
shell.rod((8.3, PIT_Y[1] - 0.22, -DEEP), (8.3, PIT_Y[1] - 0.22, -DEEP + 0.34), 0.16, 'metalic_64', (80, 92, 80), 10)

# ---- the rails on the floor, with the stops at their end.
for y in TRACK:
    shell.between((0.02, y - 0.035, 0.0), (10.0, y + 0.035, 0.05), 'metalic_64', (150, 142, 132), skip='z', tile=1.5)
    shell.between((10.0, y - 0.04, 0.0), (10.1, y + 0.04, 0.14), 'metalic_64', DARK, skip='z')
shell.make()

# ------------------------------------------------------------------------------------------------------------- the gate and the front glass
FRAME = (92, 74, 52)          # the bronze of the painted windows
frames, glass = Mesh(), Mesh()


def bar(s0, s1, z0, z1, colour=FRAME, depth=0.07, m=None, **kw):
    (m or frames).between((GLAZE - depth / 2, s0, z0), (GLAZE + depth / 2, s1, z1), 'td_plain', colour, **kw)


def pane(points):
    glass.face([(GLAZE, s, z) for s, z in points], (-1, 0, 0), 'a51_glass', uv=[(0.3 + 0.1 * k, 0.3 + 0.07 * (k % 2)) for k in range(len(points))],
               light=1.0)


def curve(c, i, n=12):
    """The arch of the frame, a little inside the stone."""
    a = math.pi * (1 - i / n)
    return c + (HALF - 0.02) * math.cos(a), SPRING + (APEX - SPRING - 0.02) * math.sin(a)


for c in (GATE_Y, DOOR_Y):
    for i in range(12):
        (s0, z0), (s1, z1) = curve(c, i), curve(c, i + 1)
        in0, in1 = [(c + (s - c) * 0.95, SPRING + (z - SPRING) * 0.95) for s, z in ((s0, z0), (s1, z1))]
        for depth, n in ((-0.035, -1), (0.035, 1)):
            frames.face([(GLAZE + depth, s0, z0), (GLAZE + depth, s1, z1), (GLAZE + depth, *in1), (GLAZE + depth, *in0)], (n, 0, 0), 'td_plain', FRAME)
        frames.face([(GLAZE - 0.035, *in0), (GLAZE - 0.035, *in1), (GLAZE + 0.035, *in1), (GLAZE + 0.035, *in0)],
                    (0, c - (s0 + s1) / 2, SPRING - (z0 + z1) / 2), 'td_plain', FRAME, light=0.8)
        pane([(c, SPRING), (s0, z0), (s1, z1)])
    bar(c - HALF, c + HALF, SPRING - 0.06, SPRING + 0.06)
    for i in (2, 4, 6, 8, 10):       # the bars of the fanlight
        s, z = curve(c, i)
        frames.rod((GLAZE, c, SPRING), (GLAZE, s, z), 0.022, 'td_plain', FRAME, 4, caps=False)
    for s in (c - HALF, c + HALF - 0.08):
        bar(s, s + 0.08, 0, SPRING)
# The car gate: two leaves with boards below and six panes each above, closed with a chain.
for s0, s1 in ((GATE_Y - HALF + 0.08, GATE_Y), (GATE_Y, GATE_Y + HALF - 0.08)):
    bar(s0, s1, 0.02, 1.15, BOTTLE, 0.08)
    for k in range(1, 6):
        s = s0 + (s1 - s0) * k / 6
        for x in (GLAZE - 0.043, GLAZE + 0.043):
            frames.between((x - 0.003, s - 0.008, 0.14), (x + 0.003, s + 0.008, 1.04), 'td_plain', (34, 56, 44), skip='zZ')
    for z in (1.15, 2.38, SPRING - 0.14):
        bar(s0, s1, z, z + 0.08, BOTTLE)
    for s in (s0, (s0 + s1) / 2 - 0.02, s1 - 0.07):
        bar(s, s + 0.06, 1.15, SPRING - 0.06, BOTTLE)
    pane([(s0, 1.15), (s1, 1.15), (s1, SPRING), (s0, SPRING)])
bar(GATE_Y - 0.09, GATE_Y + 0.09, 1.2, 1.34, IRON, 0.11)
frames.rod((GLAZE + 0.07, GATE_Y - 0.12, 1.26), (GLAZE + 0.07, GATE_Y + 0.12, 1.2), 0.014, 'metalic_64', STEEL, 5)
# The glazed front: the door in the middle, with side lights over a low wall of boards.
for side in (-1, 1):
    inner, outer = DOOR_Y + side * DOOR_HALF, DOOR_Y + side * (HALF - 0.08)
    s0, s1 = sorted((inner, outer))
    bar(s0, s1, 0.0, 0.7, BOTTLE, 0.09)
    bar(s0, s1, 0.7, 0.76)
    bar(s0, s1, 2.39, 2.47)
    bar(*sorted((inner, inner + side * 0.07)), 0, SPRING)
    bar((s0 + s1) / 2 - 0.02, (s0 + s1) / 2 + 0.02, 0.76, SPRING)
    pane([(s0, 0.7), (s1, 0.7), (s1, SPRING), (s0, SPRING)])
bar(DOOR_Y - DOOR_HALF, DOOR_Y + DOOR_HALF, DOOR_TOP, DOOR_TOP + 0.09)
bar(DOOR_Y - 0.02, DOOR_Y + 0.02, DOOR_TOP, SPRING)
pane([(DOOR_Y - DOOR_HALF, DOOR_TOP), (DOOR_Y + DOOR_HALF, DOOR_TOP), (DOOR_Y + DOOR_HALF, SPRING), (DOOR_Y - DOOR_HALF, SPRING)])
frames.make(solid=False, lit=False, dim=1.0)
for s0, s1 in ((GATE_Y - HALF, GATE_Y + HALF), (DOOR_Y - HALF, DOOR_Y - DOOR_HALF), (DOOR_Y + DOOR_HALF, DOOR_Y + HALF)):
    glass.solid((GLAZE - 0.04, s0, 0), (GLAZE + 0.04, s1, APEX))
glass.solid((GLAZE - 0.04, DOOR_Y - DOOR_HALF, DOOR_TOP), (GLAZE + 0.04, DOOR_Y + DOOR_HALF, APEX))
glass.make(flags=0x200004, lit=False)
p.door('shop', L(GLAZE, DOOR_Y + 0.75, 0.0), 270)

# Rails that still run from the gate to the kerb, and the enamel plate beside it.
outside = Mesh()
for y in TRACK:
    outside.between((-9.0, y - 0.035, -0.07), (FRONT - 0.01, y + 0.035, -0.045), 'metalic_64', (150, 142, 132), skip='z', tile=1.5)
old_rails = outside.make(solid=False, lit=False)
old_rails.outside = True
plate = Mesh()
plate.paper('enamel', (FRONT - 0.03, (GATE_Y + DOOR_Y) / 2, 2.05), (-1, 0, 0), 2.0, 0.34)
plate = plate.make(solid=False, lit=False)
plate.outside = True


# ------------------------------------------------------------------------------------------------------------- the car
def car_part(part, move, turn=0.0, scale=(1.0, 1.0, 1.0), skip=()):
    """A part of the model of the tram of the game, turned and moved into the room. The paint colours of the game are replaced."""
    keep = [i for i in range(len(part.t)) if tuple(part.materials[part.mat[i]]['colour']) not in skip]
    part = part.keep(keep)
    rows = sets.turn(turn)
    v = (part.v * scale) @ rows + move
    normal = part.normal @ rows
    materials = []
    for m in part.materials:
        colour = tuple(int(c) for c in m['colour'])
        colour = {(60, 255, 0, 255): (150, 38, 30, 255), (94, 94, 94, 255): (176, 172, 164, 255), (0, 255, 200, 255): (226, 220, 190, 255),
                  (255, 60, 0, 255): (168, 40, 30, 255), (255, 255, 255, 128): (150, 180, 190, 70)}.get(colour, colour)
        materials.append(dff.material(m['texture'] or 'td_plain', colour))
    light = np.clip(0.80 + 0.2 * normal[:, 2] + 0.08 * np.abs(normal[:, 1]), 0.5, 1.05)
    day, night = (np.clip(light[:, None] * np.array(k), 0, 255).astype(np.uint8) for k in ((178, 174, 166), (140, 126, 104)))
    alpha = np.full((len(v), 1), 255, np.uint8)
    return dff.Part(v, part.t, part.mat, materials, part.uv, normal, np.hstack([day, alpha]), np.hstack([night, alpha]))


tram = dff.read(assets.files().get('tram.dff'))
HOME = np.array((CAR_X, GATE_Y, CAR_Z))
# The nose of the model is at +y, and ours looks west, to the gate.
pieces = [car_part(tram[3], HOME, 90, skip=((0, 0, 0, 127),)), car_part(tram[4], HOME, 90)]


def wheel(centre, side):
    """One wheel of the game's tram with its middle at `centre`. side: 1 or -1, the side of the car in the model."""
    turn = 90 if side > 0 else 270
    middle = np.array((0.44, 2.94, -1.19)) @ sets.turn(turn)
    return car_part(tram[2], np.array(centre, float) - middle, turn)


def bogie(x, y, z, wheels=True):
    """A bogie for a track along X. (x, y): its middle, z: the top of the rail."""
    base = z + 1.50 - 1.19            # the height of the axles
    out = [car_part(tram[1], np.array((x, y, z + 1.55)) - np.array((0, 2.5, 0)) @ sets.turn(90), 90, (1.22, 1.0, 1.0))]
    for dx in (-0.44, 0.44) if wheels else ():
        for dy, side in ((-0.72, 1), (0.72, -1)):
            out.append(wheel((x + dx, y + dy, base), side))
    return out


for x in (CAR_X - 2.5, CAR_X + 2.5):
    pieces += bogie(x, GATE_Y, 0.05, wheels=False)
running = Mesh()
for x in (CAR_X - 2.5, CAR_X + 2.5):
    for dx in (-0.44, 0.44):
        for y, out in zip(TRACK, (-1, 1)):
            running.disc((x + dx, y - out * 0.05, 0.36), (0, out, 0), 0.31, 0.1, (74, 68, 64), sides=10)
            running.disc((x + dx, y + out * 0.05, 0.36), (0, out, 0), 0.09, 0.05, (120, 116, 110), sides=8)
for x in (CAR_X - 1.55, CAR_X + 1.55):
    running.between((x - 0.3, GATE_Y - 0.34, 0.05), (x + 0.3, GATE_Y + 0.34, 0.24), 'metalic_64', (96, 88, 78), skip='Z')
    running.between((x - 0.36, GATE_Y - 0.1, 0.09), (x + 0.36, GATE_Y + 0.1, 0.2), 'metalic_64', (70, 66, 62), skip='Z')
running.rod((CAR_X - 0.6, GATE_Y - 0.25, 0.12), (CAR_X + 0.6, GATE_Y - 0.25, 0.12), 0.09, 'metalic_64', (150, 60, 40), 8)
for y in (GATE_Y + 0.18, GATE_Y + 0.3):
    running.rod((CAR_X - 2.0, y, 0.19), (CAR_X + 2.0, y, 0.19), 0.025, 'metalic_64', (176, 140, 80), 5, caps=False)
running.make(solid=False, lit=False, dim=0.8)
body = col.Collision('new', 0)
body.boxes.append((0.92, GATE_Y - 1.27, 0.24, 9.55, GATE_Y + 1.27, 3.46, 0, 0, 187, 0))
for z in (0.45, 0.75, 1.05, 1.3):     # also inside, so that the walk checks know that the car is full
    body.boxes.append((0.95, GATE_Y - 1.25, z, 9.5, GATE_Y + 1.25, z + 0.02, 0, 0, 187, 0))
for x in (CAR_X - 2.5, CAR_X + 2.5):
    for y in TRACK:
        body.boxes.append((x - 0.75, y - 0.11, 0.03, x + 0.75, y + 0.11, 0.66, 0, 0, 187, 0))
car = p.make([dff.merge(pieces)], L(0, 0, 0), body, name='ar_tram_car')

# ------------------------------------------------------------------------------------------------------------- the wheel lathe
lathe = Mesh()
LX, LY, LZ = 4.7, 12.45, 1.02        # the middle of the axle
lathe.between((LX - 1.6, LY - 0.42, 0.0), (LX + 1.6, LY + 0.42, 0.34), 'metalic_64', (78, 94, 84), tile=1.0)
for side in (-1, 1):
    x = LX + side * 1.28
    lathe.between((x - 0.27, LY - 0.34, 0.34), (x + 0.27, LY + 0.34, 1.28), 'metalic_64', (90, 108, 96), tile=0.8)
    lathe.disc((x - side * 0.27, LY, LZ), (-side, 0, 0), 0.19, 0.06, STEEL)
    lathe.rod((x - side * 0.33, LY, LZ), (x - side * 0.46, LY, LZ), 0.05, 'metalic_64', STEEL, 8, end_radius=0.02)
    # The tool post with its hand wheels, in front of each wheel.
    x = LX + side * 0.62
    lathe.between((x - 0.12, LY - 0.56, 0.34), (x + 0.12, LY - 0.40, 0.78), 'metalic_64', IRON)
    lathe.between((x - 0.035, LY - 0.46, 0.78), (x + 0.035, LY - 0.29, 0.86), 'metalic_64', (60, 60, 66))
    lathe.disc((x, LY - 0.62, 0.62), (0, -1, 0), 0.11, 0.025, BLACK, hole=0.08, sides=8)
    lathe.rod((x, LY - 0.56, 0.62), (x, LY - 0.645, 0.62), 0.018, 'metalic_64', STEEL, 5)
    lathe.rod((x - 0.1, LY - 0.63, 0.62), (x + 0.1, LY - 0.63, 0.62), 0.008, 'metalic_64', STEEL, 4)
lathe.between((LX + 1.05, LY - 0.36, 1.28), (LX + 1.5, LY + 0.3, 1.5), 'metalic_64', (90, 108, 96))       # the gear box
lathe.disc((LX + 1.55, LY - 0.05, 1.05), (1, 0, 0), 0.34, 0.07, DARK, hole=0.25)
for k in range(8):       # the steel shavings that have fallen under the wheels
    a, b = np.random.default_rng(k).random(2)
    x, y = LX - 0.9 + 1.8 * a, LY - 0.95 + 0.5 * b
    lathe.between((x, y, 0.0), (x + 0.07 * (1 - b), y + 0.014, 0.008 + 0.006 * a), 'metalic_64', (190, 188, 180), skip='z')
lathe.solid((LX - 1.65, LY - 0.5, 0), (LX + 1.65, LY + 0.5, 1.5))
lathe.make()
turning = Mesh()
turning.rod((-0.82, 0, 0), (0.82, 0, 0), 0.062, 'metalic_64', (132, 134, 138), 10)
for side in (-1, 1):
    turning.disc((side * 0.62 - 0.05, 0, 0), (1, 0, 0), 0.40, 0.10, (150, 146, 140), hole=0.075, sides=12)
    turning.disc((side * 0.62 - 0.05 * side - 0.02, 0, 0), (1, 0, 0), 0.45, 0.04, (112, 92, 78), hole=0.39, sides=12)
    for k in range(6):
        a = k * math.pi / 3
        turning.disc((side * 0.675 - 0.008, 0.22 * math.cos(a), 0.22 * math.sin(a)), (1, 0, 0), 0.075, 0.016, BLACK, sides=8)
spinner = turning.make(origin=(0, 0, 0), lit=False, solid=False)
spinner.position = p.world(L(LX, LY, LZ))[0]
moving.turn(p, spinner, 'x', 70, hours=(8, 12, 13, 17))

# ------------------------------------------------------------------------------------------------------------- the left wall
left = Mesh()
NORTH = (0, -1, 0)
# Destination boards in three rows, ours and the ones of the game, on their battens.
GAME_SIGNS = ((0, 0, 1, 0.25), (0, 0.25, 1, 0.5), (0, 0.5, 1, 0.75), (0, 0.75, 1, 1.0))
order = [0, 1, ('game', 0), 2, 3, 4, ('game', 1), 5, 6, ('game', 2), 7, 8, 9, ('game', 3), 10, 11]
for row in range(3):
    z = 4.55 - row * 0.52
    left.between((0.75, D - 0.03, z - 0.02), (9.35, D, z + 0.02), 'cj_wood1', TIMBER, skip='Y')
for i, what in enumerate(order[:15]):
    x, z = 1.55 + 1.7 * (i % 5), 4.55 - (i // 5) * 0.52
    tilt = (0.8, -0.6, 0.3, -1.1, 0.5)[(i * 3) % 5]
    if isinstance(what, tuple):
        left.picture('tram92signs128', (x, D - 0.045, z), NORTH, 1.45, 0.36, GAME_SIGNS[what[1]], turn=tilt)
    else:
        left.paper('dest%d' % what, (x, D - 0.045, z), NORTH, 1.45, 0.36, turn=tilt)
# The drivers' caps on a rail of pegs by the door.
left.between((0.45, D - 0.04, 1.86), (2.55, D, 1.98), 'cj_wood1', OAK, skip='Y')
for k, (x, colour) in enumerate(((0.68, (34, 40, 66)), (1.16, (34, 40, 66)), (1.64, (48, 48, 54)), (2.12, (34, 40, 66)), (2.3, None))):
    left.rod((x, D - 0.02, 1.92), (x, D - 0.12, 1.94), 0.012, 'metalic_64', BRASS, 5)
    if colour is None:
        continue
    y, z = D - 0.15, 1.9
    left.rod((x, y, z), (x, y, z + 0.075), 0.118, 'td_plain', colour, 10)                       # the band
    left.rod((x, y, z + 0.075), (x, y, z + 0.12), 0.12, 'td_plain', colour, 10, end_radius=0.142)   # the crown
    left.rod((x, y, z + 0.12), (x, y, z + 0.145), 0.142, 'td_plain', colour, 10, end_radius=0.09)
    left.rod((x, y, z + 0.022), (x, y, z + 0.046), 0.121, 'metalic_64', BRASS, 10, caps=False)    # the cord
    left.face([(x - 0.11, y - 0.05, z), (x + 0.11, y - 0.05, z), (x + 0.075, y - 0.19, z - 0.035), (x - 0.075, y - 0.19, z - 0.035)],
              (0, -0.2, 1), 'td_plain', BLACK)
    left.face([(x - 0.11, y - 0.05, z), (x + 0.11, y - 0.05, z), (x + 0.075, y - 0.19, z - 0.035), (x - 0.075, y - 0.19, z - 0.035)],
              (0, 0.2, -1), 'td_plain', BLACK)
# The bench of the pattern maker, with the wooden patterns and the brass castings above it.
BX0, BX1 = 6.9, 9.5
left.between((BX0, D - 0.65, 0.86), (BX1, D, 0.93), 'cj_wood1', OAK, tile=1.2)
for x in (BX0 + 0.04, (BX0 + BX1) / 2, BX1 - 0.11):
    for y in (D - 0.62, D - 0.1):
        left.between((x, y, 0), (x + 0.07, y + 0.07, 0.86), 'cj_wood1', TIMBER, skip='zZ')
left.between((BX0 + 0.05, D - 0.6, 0.28), (BX1 - 0.05, D - 0.05, 0.33), 'cj_wood1', TIMBER)
left.solid((BX0, D - 0.65, 0), (BX1, D, 0.93))
left.between((6.85, D - 0.035, 1.2), (9.55, D, 2.75), 'td_green', tile=2.0, skip='Y')
for x, z, r, hole, colour in ((7.3, 2.35, 0.27, 0.07, PINE), (7.95, 2.42, 0.2, 0.12, PINE), (8.55, 2.3, 0.31, 0.2, PINE),
                              (9.15, 2.45, 0.18, 0.05, PINE), (7.25, 1.7, 0.16, 0.1, BRASS), (7.7, 1.62, 0.13, 0.03, BRASS),
                              (9.2, 1.65, 0.21, 0.15, BRASS)):
    left.disc((x, D - 0.035, z), NORTH, r, 0.05, colour, hole=hole, sides=12, texture='cj_wood1' if colour == PINE else 'metalic_64')
    if colour == PINE and hole < 0.1:       # the teeth of a gear
        for k in range(10):
            a = k * math.pi / 5
            u, w = x + (r + 0.015) * math.cos(a), z + (r + 0.015) * math.sin(a)        # each tooth sits on the rim of the wheel
            left.between((u - 0.03, D - 0.08, w - 0.03), (u + 0.03, D - 0.04, w + 0.03), 'cj_wood1', PINE, skip='Y')
for x in (8.15, 8.45, 8.75):    # brake shoes
    for a, b in ((0.0, 0.5), (0.5, 1.0), (1.0, 1.5)):
        q = lambda t, r: (x + r * math.sin(t - 0.75) * 0.55, D - 0.06, 1.52 + r * math.cos(t - 0.75))
        left.face([q(a, 0.24), q(b, 0.24), q(b, 0.31), q(a, 0.31)], NORTH, 'metalic_64', RUST)
left.rod((7.9, D - 0.35, 0.93), (7.9, D - 0.35, 1.02), 0.05, 'metalic_64', BRASS, 8)                       # a brass headlamp ring
left.disc((8.35, D - 0.3, 0.93), (0, 0, 1), 0.2, 0.09, PINE, hole=0.08, texture='cj_wood1')                 # a pattern on the bench
left.rod((8.95, D - 0.3, 0.93), (8.95, D - 0.3, 1.13), 0.07, 'metalic_64', BRASS, 10, end_radius=0.05)
left.between((7.05, D - 0.55, 0.93), (7.45, D - 0.3, 1.0), 'cj_wood1', PINE)
left.make()

# ------------------------------------------------------------------------------------------------------------- the right wall
right = Mesh()
SOUTH = (0, 1, 0)
# The fitter's bench with its vice, and the tools on their boards above.
right.between((1.2, 0.0, 0.86), (5.2, 0.62, 0.93), 'cj_wood1', OAK, tile=1.2)
for x in (1.25, 3.15, 5.08):
    for y in (0.04, 0.51):
        right.between((x, y, 0), (x + 0.07, y + 0.07, 0.86), 'cj_wood1', TIMBER, skip='zZ')
right.between((1.25, 0.05, 0.28), (5.15, 0.57, 0.33), 'cj_wood1', TIMBER)
right.solid((1.2, 0, 0), (5.2, 0.62, 0.93))
right.between((4.55, 0.3, 0.93), (4.85, 0.55, 1.01), 'metalic_64', (70, 84, 110))       # the vice
for y in (0.34, 0.5):
    right.between((4.6, y, 1.01), (4.8, y + 0.04, 1.13), 'metalic_64', (70, 84, 110))
right.rod((4.55, 0.56, 1.0), (4.85, 0.56, 1.0), 0.011, 'metalic_64', STEEL, 5)
for x, colour in ((1.5, MAROON), (2.0, BOTTLE), (2.5, (70, 84, 110))):                 # drawers of small parts
    right.between((x, 0.06, 0.33), (x + 0.42, 0.55, 0.55), 'metalic_64', colour)
    right.between((x + 0.14, 0.55, 0.45), (x + 0.28, 0.57, 0.48), 'metalic_64', STEEL)
right.rod((2.0, 0.25, 0.93), (2.0, 0.25, 1.12), 0.045, 'metalic_64', (170, 40, 30), 8)
right.rod((2.0, 0.25, 1.12), (2.12, 0.33, 1.22), 0.008, 'metalic_64', STEEL, 4)
right.between((3.2, 0.15, 0.93), (3.75, 0.45, 0.945), 'td_plain', (60, 80, 130), skip='z')   # a drawing
right.rod((2.75, 0.3, 0.93), (2.75, 0.3, 0.99), 0.11, 'metalic_64', BRASS, 10)
right.disc((2.75, 0.3, 0.99), (0, 0, 1), 0.07, 0.03, BRASS, hole=0.03, sides=10)
right.between((3.9, 0.12, 0.93), (4.3, 0.42, 1.05), 'metalic_64', (146, 60, 36))
right.rod((3.9, 0.27, 1.13), (4.3, 0.27, 1.13), 0.012, 'metalic_64', IRON, 5)
for x in (3.92, 4.28):
    right.rod((x, 0.27, 1.05), (x, 0.27, 1.13), 0.012, 'metalic_64', IRON, 5)
for k in range(5):
    right.rod((3.0 + 0.09 * k, 0.5, 0.945), (3.03 + 0.09 * k, 0.34, 0.945), 0.012, 'metalic_64', STEEL, 5)
right.between((1.35, 0.1, 0.93), (1.75, 0.45, 0.955), 'td_plain', (150, 60, 50), skip='z')      # a rag
right.between((1.3, 0.0, 1.25), (5.1, 0.03, 2.35), 'cj_wood1', (150, 118, 88), tile=1.4, skip='y')
for i in range(9):      # spanners by size
    x, long_ = 1.5 + i * 0.15, 0.55 - i * 0.04
    right.between((x - 0.015, 0.03, 2.15 - long_), (x + 0.015, 0.045, 2.15), 'metalic_64', STEEL, skip='y')
    for z in (2.15, 2.15 - long_):
        right.disc((x, 0.03, z), SOUTH, 0.038, 0.015, STEEL, sides=6)
for i, x in enumerate((3.2, 3.55, 3.9)):     # hammers
    right.between((x - 0.018, 0.03, 1.5), (x + 0.018, 0.06, 2.1), 'cj_wood1', PINE, skip='y')
    right.between((x - 0.09 + 0.015 * i, 0.03, 2.1), (x + 0.09 - 0.015 * i, 0.11, 2.2), 'metalic_64', IRON, skip='y')
for z, r in ((1.95, 0.2), (1.45, 0.14)):     # coils of wire
    right.disc((4.55, 0.03, z), SOUTH, r, 0.04, BLACK, hole=r - 0.045, sides=12)
right.paper('pitcard', (6.4, 0.015, 1.85), SOUTH, 0.55, 0.29, turn=1.5)
right.paper('barn', (10.0, 0.02, 1.95), SOUTH, 0.72, 0.48, turn=-1.0)
right.paper('hill', (13.0, 0.02, 1.95), SOUTH, 0.72, 0.48, turn=1.2)
for x in (10.0, 13.0):
    right.between((x - 0.39, 0.0, 1.68), (x + 0.39, 0.016, 2.22), 'cj_wood1', (90, 62, 40), skip='y')
# The seat of the first passenger: a bench from a car that was broken up, with her plate and, always, a fresh carnation.
SX0, SX1 = 10.85, 12.15
for x in (SX0, SX1 - 0.07):
    right.between((x, 0.05, 0.0), (x + 0.07, 0.56, 0.07), 'metalic_64', IRON)
    right.between((x, 0.24, 0.07), (x + 0.07, 0.34, 0.40), 'metalic_64', IRON)
    right.between((x, 0.02, 0.40), (x + 0.07, 0.09, 1.08), 'metalic_64', IRON)
for y in (0.09, 0.21, 0.33, 0.45):
    right.between((SX0, y, 0.40), (SX1, y + 0.10, 0.45), 'cj_wood1', (206, 140, 82), tile=1.2)
for z in (0.62, 0.78, 0.94):
    right.between((SX0, 0.09, z), (SX1, 0.12, z + 0.11), 'cj_wood1', (206, 140, 82), tile=1.2)
right.between((11.24, 0.12, 0.945), (11.76, 0.127, 1.045), 'metalic_64', BRASS, skip='y')
right.paper('plate', (11.5, 0.129, 0.995), SOUTH, 0.48, 0.095)
right.rod((11.95, 0.3, 0.45), (11.95, 0.3, 0.57), 0.033, 'a51_glass', (210, 230, 235), 8, caps=False)
right.rod((11.95, 0.3, 0.45), (11.93, 0.31, 0.68), 0.004, 'td_plain', (70, 120, 60), 4, caps=False)
right.rod((11.93, 0.31, 0.67), (11.93, 0.31, 0.73), 0.015, 'td_plain', (176, 8, 18), 8, end_radius=0.06)
right.solid((SX0, 0, 0), (SX1, 0.56, 0.46))
right.solid((SX0, 0, 0.46), (SX1, 0.12, 1.08))
right.make()

# ------------------------------------------------------------------------------------------------------------- the map
chart = Mesh()
EAST = (-1, 0, 0)
my, mz = sum(MAP_Y) / 2, sum(MAP_Z) / 2
wide, high = MAP_Y[1] - MAP_Y[0], MAP_Z[1] - MAP_Z[0]
board_w = high * SIZE[0] / SIZE[1]
chart.picture('td_map', (W - 0.06, my, mz), EAST, board_w, high)
side = (wide - board_w) / 2
for s0, s1 in ((MAP_Y[0], MAP_Y[0] + side), (MAP_Y[1] - side, MAP_Y[1])):
    chart.between((W - 0.06, s0, MAP_Z[0]), (W, s1, MAP_Z[1]), 'cj_wood1', (150, 100, 62), tile=1.2, skip='X')
for z0, z1 in ((MAP_Z[0] - 0.1, MAP_Z[0]), (MAP_Z[1], MAP_Z[1] + 0.14)):
    chart.between((W - 0.11, MAP_Y[0] - 0.1, z0), (W, MAP_Y[1] + 0.1, z1), 'cj_wood1', (112, 72, 44), tile=1.2, skip='X')
for s in (MAP_Y[0] - 0.1, MAP_Y[1]):
    chart.between((W - 0.11, s, MAP_Z[0]), (W, s + 0.1, MAP_Z[1]), 'cj_wood1', (112, 72, 44), tile=1.2, skip='X')
for x, y in STOPS:
    u, v = pictures.on_map(x, y, LOW, HIGH_, SIZE)
    # Who looks east has north on the left.
    s, z = my + board_w / 2 - u / SIZE[0] * board_w, MAP_Z[1] - v / SIZE[1] * high
    dark = western(x, y)
    chart.disc((W - 0.06, s, z), EAST, 0.043, 0.014, BRASS, sides=10)
    if dark:
        chart.rod((W - 0.07, s, z), (W - 0.11, s, z), 0.03, 'td_plain', (24, 20, 18), 8, end_radius=0.014)
    else:
        chart.disc((W - 0.072, s, z), EAST, 0.062, 0.002, (255, 196, 80), hole=0.034, sides=10, texture='td_plain')
        chart.rod((W - 0.07, s, z), (W - 0.12, s, z), 0.034, 'td_plain', (255, 255, 210), 8, end_radius=0.016)
chart.paper('quake', (W - 0.02, MAP_Y[1] + 0.62, 1.55), EAST, 0.92, 0.23, turn=-2.0)
chart.make(lit=False, dim=1.0)

# ------------------------------------------------------------------------------------------------------------- the middle of the hall
work = Mesh()
# A spare bogie on two short rails and blocks.
BOG = (4.1, 6.9)
for y in (BOG[1] - 0.72, BOG[1] + 0.72):
    work.between((BOG[0] - 0.95, y - 0.035, 0.12), (BOG[0] + 0.95, y + 0.035, 0.18), 'metalic_64', (150, 142, 132), tile=1.5)
    for x in (BOG[0] - 0.8, BOG[0] + 0.62):
        work.between((x, y - 0.14, 0.0), (x + 0.18, y + 0.14, 0.12), 'cj_wood1', (120, 86, 60))
work.solid((BOG[0] - 0.95, BOG[1] - 0.9, 0), (BOG[0] + 0.95, BOG[1] + 0.9, 0.85))
spare = p.make([dff.merge(bogie(BOG[0], BOG[1], 0.18))], L(0, 0, 0), col.Collision('new', 0), name='ar_tram_bogie')
for dx in (-0.44, 0.44):                                                        # its two axles, from wheel to wheel
    work.rod((BOG[0] + dx, BOG[1] - 0.72, 0.49), (BOG[0] + dx, BOG[1] + 0.72, 0.49), 0.05, 'metalic_64', (120, 112, 104), 6)
for dx in (-0.14, 0.14):                                                        # and the frame that joins its two sides
    work.between((BOG[0] + dx - 0.05, BOG[1] - 0.72, 0.56), (BOG[0] + dx + 0.05, BOG[1] + 0.72, 0.66), 'metalic_64', (96, 88, 78))
# The hoist over it: a beam, a trolley, the chain and its hook.
work.between((0.02, BOG[1] - 0.06, 4.9), (9.6, BOG[1] + 0.06, 5.06), 'metalic_64', (206, 158, 40), tile=1.0)
work.between((BOG[0] - 0.14, BOG[1] - 0.11, 4.72), (BOG[0] + 0.14, BOG[1] + 0.11, 4.9), 'metalic_64', IRON)
for dy in (-0.035, 0.035):
    work.rod((BOG[0], BOG[1] + dy, 4.72), (BOG[0], BOG[1] + dy, 2.55), 0.011, 'metalic_64', STEEL, 4, caps=False)
work.disc((BOG[0], BOG[1] - 0.06, 2.45), (0, 1, 0), 0.13, 0.12, (196, 120, 30), sides=10)
work.disc((BOG[0], BOG[1] - 0.02, 2.2), (0, 1, 0), 0.1, 0.04, IRON, hole=0.06, sides=10)
# The sign painter's trestle, with the board that she is lettering, her pots and brushes.
TX, TY = 7.3, 7.55
work.between((TX - 0.85, TY - 0.45, 0.72), (TX + 0.85, TY + 0.45, 0.76), 'cj_wood1', (196, 164, 126), tile=1.2)
for x in (TX - 0.68, TX + 0.62):
    for y0, y1 in ((TY - 0.4, TY - 0.22), (TY + 0.4, TY + 0.22)):
        work.rod((x + 0.03, y0, 0), (x + 0.03, y1, 0.72), 0.028, 'cj_wood1', TIMBER, 5, caps=False)
    work.between((x, TY - 0.3, 0.3), (x + 0.06, TY + 0.3, 0.36), 'cj_wood1', TIMBER)
work.solid((TX - 0.85, TY - 0.45, 0), (TX + 0.85, TY + 0.45, 0.76))
work.paper('dest3', (TX - 0.08, TY + 0.1, 0.765), (0, 0, 1), 1.1, 0.3, turn=180)
for k, colour in enumerate((INK, (190, 50, 36), (214, 186, 70), (60, 96, 140))):
    x = TX + 0.5 + 0.1 * (k % 2)
    y = TY - 0.3 + 0.13 * k
    work.rod((x, y, 0.76), (x, y, 0.85), 0.045, 'metalic_64', STEEL, 8, caps=False)
    work.disc((x, y, 0.838), (0, 0, 1), 0.042, 0.004, colour, sides=8, texture='td_plain')
work.rod((TX + 0.7, TY + 0.3, 0.76), (TX + 0.7, TY + 0.3, 0.88), 0.035, 'a51_glass', (210, 230, 235), 8, caps=False)
for k in range(4):
    work.rod((TX + 0.7, TY + 0.3, 0.8), (TX + 0.64 + 0.04 * k, TY + 0.26 + 0.03 * (k % 2), 1.04), 0.006, 'cj_wood1', OAK, 4, caps=False)
# An easel with a finished board, facing the door side of the hall.
EX, EY = 9.0, 6.6
for dy in (-0.45, 0.45):
    work.rod((EX - 0.12, EY + dy, 0), (EX + 0.06, EY + dy * 0.7, 1.55), 0.022, 'cj_wood1', TIMBER, 5)
work.rod((EX + 0.5, EY, 0), (EX + 0.06, EY, 1.5), 0.022, 'cj_wood1', TIMBER, 5)
work.between((EX - 0.11, EY - 0.62, 0.82), (EX - 0.03, EY + 0.62, 0.86), 'cj_wood1', OAK)
work.paper('painting', (EX - 0.07, EY, 1.17), (-1, 0, 0), 1.2, 0.6)
work.between((EX - 0.06, EY - 0.62, 0.86), (EX - 0.02, EY + 0.62, 1.49), 'cj_wood1', PINE)
work.solid((EX - 0.2, EY - 0.62, 0), (EX + 0.55, EY + 0.62, 1.3))
# A crate with the radio on it.
work.between((5.6, 8.3, 0.0), (6.15, 8.85, 0.58), 'cj_wood1', (170, 132, 90), tile=0.8)
work.solid((5.6, 8.3, 0), (6.15, 8.85, 0.58))
RX, RY = 5.87, 8.57
work.between((RX - 0.1, RY - 0.22, 0.58), (RX + 0.1, RY + 0.22, 0.84), 'cj_wood1', (130, 84, 50))
for x, n in ((RX - 0.102, -1), (RX + 0.102, 1)):
    rect(work, 0, x, (RY - 0.19, RY + 0.02), (0.62, 0.80), n, 'metalic_64', 0.1, (150, 120, 80))
    rect(work, 0, x, (RY + 0.05, RY + 0.19), (0.72, 0.79), n, 'td_plain', colour=(236, 216, 150))
    for k in (0.08, 0.16):
        work.disc((x, RY + k, 0.66), (n, 0, 0), 0.022, 0.015, BRASS, sides=8)
work.rod((RX, RY - 0.18, 0.84), (RX, RY - 0.3, 1.25), 0.005, 'metalic_64', STEEL, 4, caps=False)
# The bell on its post by the gate, with the rope that rings it.
QX, QY = 1.0, 5.65
work.disc((QX, QY, 0.0), (0, 0, 1), 0.16, 0.04, IRON, sides=10)
work.rod((QX, QY, 0.0), (QX, QY, 1.72), 0.035, 'metalic_64', (58, 92, 74), 8)
work.rod((QX, QY, 1.68), (QX, QY - 0.34, 1.68), 0.022, 'metalic_64', (58, 92, 74), 6)
by = QY - 0.3
work.rod((QX, by, 1.66), (QX, by, 1.6), 0.02, 'metalic_64', BRASS, 6)
for z0, z1, r0, r1 in ((1.6, 1.56, 0.04, 0.085), (1.56, 1.42, 0.085, 0.11), (1.42, 1.37, 0.11, 0.15)):
    work.rod((QX, by, z0), (QX, by, z1), r0, 'metalic_64', BRASS, 12, caps=False, end_radius=r1, inside=True)
work.rod((QX, by, 1.5), (QX, by, 1.34), 0.012, 'metalic_64', DARK, 5)
work.rod((QX, by, 1.34), (QX + 0.02, by, 1.05), 0.012, 'td_plain', (206, 190, 150), 5)
work.solid((QX - 0.16, QY - 0.45, 0), (QX + 0.16, QY + 0.16, 1.7))
# The old conductor's small table, with his thermos and his paper.
CX, CY = 5.9, 6.05
TBX, TBY = CX + 0.8, CY - 0.15
work.disc((TBX, TBY, 0.66), (0, 0, 1), 0.3, 0.04, OAK, sides=12, texture='cj_wood1')
work.rod((TBX, TBY, 0), (TBX, TBY, 0.66), 0.035, 'metalic_64', IRON, 8)
work.disc((TBX, TBY, 0), (0, 0, 1), 0.2, 0.025, IRON, sides=10)
work.rod((TBX + 0.14, TBY - 0.06, 0.70), (TBX + 0.14, TBY - 0.06, 0.96), 0.045, 'metalic_64', (150, 40, 34), 10)
work.rod((TBX + 0.14, TBY - 0.06, 0.96), (TBX + 0.14, TBY - 0.06, 1.01), 0.035, 'metalic_64', STEEL, 8)
sets.cup(p, L(TBX - 0.08, TBY + 0.08, 0.70), 90, (230, 226, 214), mug=True)
work.between((TBX - 0.2, TBY - 0.22, 0.70), (TBX + 0.06, TBY - 0.02, 0.712), 'td_plain', (206, 204, 192), skip='z')
work.solid((TBX - 0.3, TBY - 0.3, 0), (TBX + 0.3, TBY + 0.3, 0.70))
# Stock along the back: sleepers, lengths of rail, oil drums.
for k in range(3):
    for i in range(3 - k):
        y = 0.05 + 0.28 * i + 0.14 * k
        work.between((7.0, y, 0.02 + 0.17 * k), (9.1, y + 0.24, 0.18 + 0.17 * k), 'cj_wood1', (96, 68, 46), tile=1.0)
work.solid((7.0, 0.05, 0), (9.1, 0.89, 0.52))
for x, y, colour in ((13.45, 8.35, (60, 84, 68)), (13.45, 0.6, (146, 60, 36)), (12.75, 8.45, (146, 60, 36))):
    work.rod((x, y, 0), (x, y, 0.9), 0.29, 'metalic_64', colour, 10)
    for z in (0.3, 0.62):
        work.rod((x, y, z), (x, y, z + 0.03), 0.3, 'metalic_64', colour, 10, caps=False)
    work.solid((x - 0.29, y - 0.29, 0), (x + 0.29, y + 0.29, 0.9))
# Spare wheels stacked in the corner, and a ladder.
for k in range(3):
    work.disc((13.3, 1.75, 0.02 + 0.13 * k), (0, 0, 1), 0.4, 0.1, (124, 102, 84), hole=0.1, sides=12)
work.solid((12.9, 1.35, 0), (13.7, 2.15, 0.42))
for y in (4.15, 4.55):
    work.rod((13.45, y, 0), (13.96, y, 3.3), 0.028, 'cj_wood1', PINE, 5)
for i in range(1, 11):
    work.rod((13.45 + 0.0464 * i, 4.15, 0.3 * i), (13.45 + 0.0464 * i, 4.55, 0.3 * i), 0.016, 'cj_wood1', PINE, 4, caps=False)
work.solid((13.4, 4.1, 0), (14.0, 4.6, 1.2))
# The clock over the gate side of the pier between the arches.
work.disc((0.0, (GATE_Y + DOOR_Y) / 2, 3.2), (1, 0, 0), 0.38, 0.09, (92, 62, 40), sides=16, texture='cj_wood1')
work.paper('clock', (0.095, (GATE_Y + DOOR_Y) / 2, 3.2), (1, 0, 0), 0.66, 0.66)
work.make()

# The lamps: green shades on long rods, and the warm glass under them.
lamps = Mesh()
for x, y in LAMPS[:7]:
    z = 4.45
    lamps.rod((x, y, z + 0.22), (x, y, H), 0.012, 'metalic_64', DARK, 4, caps=False)
    lamps.rod((x, y, z + 0.24), (x, y, z), 0.07, 'td_plain', (60, 106, 80), 12, caps=False, end_radius=0.3, inside=True)
    lamps.disc((x, y, z + 0.015), (0, 0, 1), 0.19, 0.01, (255, 232, 170), sides=12, texture='td_plain')
lamps.make(lit=False, solid=False, dim=1.0)

# ------------------------------------------------------------------------------------------------------------- the office
office = Mesh()
WOODEN = (168, 126, 88)


def partition(axis, at, span, holes):
    """A thin wall of boards to 1.1 m and glass in frames above, 2.8 m high. holes: the doorway."""
    other = 1 - axis

    def pt(s, depth, z):
        q = [0.0, 0.0, z]
        q[axis], q[other] = at + depth, s
        return q

    parts_ = [(span[0], span[1])]
    for h0, h1 in holes:
        parts_ = [(span[0], h0), (h1, span[1])]
    for s0, s1 in parts_:
        if s1 - s0 < 0.02:
            continue
        office.between(pt(s0, -0.05, 0), pt(s1, 0.05, 1.1), 'cj_wood1', WOODEN, tile=1.2)
        office.between(pt(s0, -0.05, 2.2), pt(s1, 0.05, OFFICE_H), 'cj_wood1', WOODEN, tile=1.2)
        n = max(1, round((s1 - s0) / 0.8))
        for i in range(n + 1):
            s = s0 + (s1 - s0 - 0.06) * i / n
            office.between(pt(s, -0.04, 1.1), pt(s + 0.06, 0.04, 2.2), 'cj_wood1', (130, 94, 64), skip='zZ')
        for depth, sign in ((-0.004, -1), (0.004, 1)):
            q = [pt(s0, depth, 1.1), pt(s1, depth, 1.1), pt(s1, depth, 2.2), pt(s0, depth, 2.2)]
            normal = [0.0, 0.0, 0.0]
            normal[axis] = sign
            office.face(q, normal, 'a51_glass', uv=[(0.3, 0.3), (0.4, 0.3), (0.4, 0.4), (0.3, 0.4)], light=1.0)
        office.solid(np.minimum(pt(s0, -0.05, 0), pt(s1, 0.05, 0)), np.maximum(pt(s0, -0.05, OFFICE_H), pt(s1, 0.05, OFFICE_H)))
    for h0, h1 in holes:
        office.between(pt(h0, -0.05, 2.07), pt(h1, 0.05, OFFICE_H), 'cj_wood1', WOODEN, tile=1.2)
        office.solid(np.minimum(pt(h0, -0.05, 2.07), pt(h1, 0.05, 2.07)), np.maximum(pt(h0, -0.05, OFFICE_H), pt(h1, 0.05, OFFICE_H)))


partition(1, OFFICE_Y, (OFFICE_X - 0.05, W), [OFFICE_DOOR])
partition(0, OFFICE_X, (OFFICE_Y + 0.05, D), [])
# Its flat roof, with the things that nobody wants to throw away.
office.between((OFFICE_X - 0.05, OFFICE_Y - 0.05, OFFICE_H), (W, D, OFFICE_H + 0.08), 'cj_wood1', (140, 108, 80), tile=1.5, solid=True)
for x, y, w_, h_ in ((10.3, 9.5, 0.6, 0.4), (10.35, 9.55, 0.45, 0.72), (12.2, 9.4, 0.9, 0.3), (13.0, 12.0, 0.7, 0.55)):
    office.between((x, y, OFFICE_H + 0.08), (x + w_, y + 0.6, OFFICE_H + 0.08 + h_), 'cj_wood1', (176, 140, 98), tile=0.7, solid=True)
# The desk under the window of the back wall, and on it the ledger, the telephone and a ticket punch.
office.between((13.25, 10.3, 0.72), (13.98, 12.1, 0.76), 'cj_wood1', (150, 104, 70), tile=1.2)
for y in (10.34, 11.55):
    office.between((13.3, y, 0.0), (13.94, y + 0.5, 0.72), 'cj_wood1', (130, 90, 62), tile=1.0)
    for z in (0.18, 0.42, 0.62):
        office.between((13.285, y + 0.18, z), (13.3, y + 0.32, z + 0.025), 'metalic_64', BRASS)
office.solid((13.25, 10.3, 0), (14.0, 12.1, 0.76))
office.between((13.4, 11.0, 0.76), (13.7, 11.42, 0.775), 'td_plain', (232, 228, 210), skip='z')
office.between((13.4, 11.205, 0.775), (13.7, 11.215, 0.777), 'td_plain', (80, 60, 50), skip='z')
office.between((13.45, 11.75, 0.76), (13.6, 11.83, 0.82), 'metalic_64', STEEL)
office.solid((12.4, 10.95, 0), (12.9, 11.45, 0.9))
sets.telephone(p, L(13.6, 10.6, 0.76), 180, (38, 36, 36))
office.paper('calendar', (W - 0.012, 10.75, 1.7), (-1, 0, 0), 0.34, 0.68, turn=1.0)
# The kettle on its ring, on a cupboard with the cups.
office.between((13.2, 9.12, 0.0), (13.95, 9.82, 0.86), 'cj_wood1', (112, 130, 112), tile=1.0)
office.between((13.19, 9.46, 0.08), (13.2, 9.48, 0.8), 'td_plain', (60, 70, 60))
office.solid((13.2, 9.12, 0), (13.95, 9.82, 0.86))
office.between((13.35, 9.2, 0.86), (13.7, 9.5, 0.9), 'metalic_64', DARK)
office.rod((13.52, 9.35, 0.9), (13.52, 9.35, 1.02), 0.105, 'metalic_64', (190, 194, 200), 12, end_radius=0.085)
office.rod((13.52, 9.35, 1.02), (13.52, 9.35, 1.05), 0.085, 'metalic_64', (190, 194, 200), 12, end_radius=0.03)
office.rod((13.52, 9.35, 1.05), (13.52, 9.35, 1.085), 0.018, 'td_plain', BLACK, 6)
office.rod((13.44, 9.35, 0.95), (13.33, 9.35, 1.07), 0.022, 'metalic_64', (190, 194, 200), 6, end_radius=0.01)
for y in (9.26, 9.44):
    office.rod((13.52, y, 1.04), (13.52, y, 1.12), 0.008, 'td_plain', BLACK, 4)
office.rod((13.52, 9.26, 1.12), (13.52, 9.44, 1.12), 0.012, 'td_plain', BLACK, 5)
for y, colour in ((9.6, (188, 60, 44)), (9.72, (226, 220, 200))):
    office.rod((13.5, y, 0.86), (13.5, y, 0.955), 0.04, 'td_plain', colour, 8)
# A filing cabinet, a worn rug under the desk chair, the board with the duties and a coat on its hook.
office.between((12.55, 12.62, 0.0), (13.15, 13.18, 1.32), 'metalic_64', (96, 110, 100), tile=0.8)
for z in (0.05, 0.47, 0.89):
    office.between((12.6, 12.6, z), (13.1, 12.62, z + 0.38), 'metalic_64', (112, 128, 116), skip='Y')
    office.between((12.76, 12.57, z + 0.27), (12.94, 12.6, z + 0.3), 'metalic_64', STEEL)
office.solid((12.55, 12.6, 0), (13.15, 13.2, 1.32))
office.rod((12.85, 12.9, 1.32), (12.85, 12.9, 1.5), 0.09, 'td_plain', (60, 106, 80), 10, end_radius=0.05)
office.between((11.3, 10.3, 0.0), (13.2, 12.1, 0.006), 'td_plain', (84, 30, 26), skip='z')
office.between((11.42, 10.42, 0.006), (13.08, 11.98, 0.008), 'td_plain', (112, 82, 52), skip='z')
office.between((11.54, 10.54, 0.008), (12.96, 11.86, 0.01), 'td_plain', (70, 28, 26), skip='z')
office.between((13.97, 11.15, 1.25), (14.0, 12.35, 2.05), 'cj_wood1', (150, 118, 88), skip='X')
for k, (y, z, turn) in enumerate(((11.3, 1.66, 3), (11.62, 1.7, -4), (11.95, 1.62, 2), (11.45, 1.32, -2), (12.02, 1.33, 5))):
    office.paper(('pitcard', 'umbrellas', 'quake', 'times', 'barn')[k], (13.955 - 0.001 * k, y + 0.1, z + 0.14), (-1, 0, 0), 0.27, 0.2 + 0.05 * (k == 3), turn=turn)
office.between((9.87, 12.3, 1.72), (9.9, 13.0, 1.8), 'cj_wood1', OAK)
office.rod((9.9, 12.55, 1.77), (10.02, 12.55, 1.78), 0.012, 'metalic_64', BRASS, 5)
# The coat of a conductor.
office.rod((10.0, 12.55, 1.72), (10.0, 12.55, 0.98), 0.1, 'td_plain', (36, 42, 70), 8, end_radius=0.19)
office.rod((10.0, 12.55, 1.78), (10.0, 12.55, 1.7), 0.05, 'td_plain', (36, 42, 70), 8, end_radius=0.11)
for side in (-1, 1):                                                                     # the sleeves, with a band at each cuff
    elbow = (10.04, 12.55 + 0.2 * side, 1.36)
    cuff = (10.07, 12.55 + 0.215 * side, 1.08)
    office.rod((10.0, 12.55 + 0.085 * side, 1.68), elbow, 0.055, 'td_plain', (32, 37, 62), 6, end_radius=0.045)
    office.rod(elbow, cuff, 0.045, 'td_plain', (32, 37, 62), 6, end_radius=0.038)
    office.rod(cuff, (10.072, 12.55 + 0.216 * side, 1.05), 0.042, 'metalic_64', BRASS, 6)
for z in (1.55, 1.38, 1.21):
    office.disc((10.0 + 0.1 + (1.72 - z) * 0.122, 12.55, z), (1, 0, 0), 0.018, 0.012, BRASS, sides=6)

# The timetable on the wall.
office.paper('times', (11.9, D - 0.012, 1.55), NORTH, 0.66, 0.99)
office.between((11.55, D - 0.01, 1.04), (12.25, D, 2.07), 'cj_wood1', (90, 62, 40), skip='Y')
# Lost umbrellas in an old churn, and their tally.
office.rod((10.25, 12.7, 0.0), (10.25, 12.7, 0.55), 0.2, 'metalic_64', (90, 102, 96), 12, caps=False, inside=True)
office.solid((10.0, 12.45, 0), (10.5, 12.95, 0.9))
rng = np.random.default_rng(57)
for k, colour in enumerate(((30, 30, 34), (130, 36, 30), (40, 60, 110), (30, 30, 34), (170, 140, 60), (96, 56, 100))):
    a = k * math.pi / 3 + 0.3
    foot = np.array((10.25 + 0.06 * math.cos(a), 12.7 + 0.06 * math.sin(a), 0.04))
    top = foot + (0.11 * math.cos(a), 0.11 * math.sin(a), 0.82 + 0.1 * rng.random())
    mid = foot + (top - foot) * 0.3
    high_ = foot + (top - foot) * 0.88
    office.rod(foot, mid, 0.012, 'metalic_64', STEEL, 4)
    office.rod(mid, high_, 0.016, 'td_plain', colour, 6, end_radius=0.042)
    office.rod(high_, top, 0.012, 'cj_wood1', OAK, 4)
    office.rod(top, top + (0.07 * math.cos(a), 0.07 * math.sin(a), 0.0), 0.013, 'cj_wood1', OAK, 5)
office.paper('umbrellas', (10.55, D - 0.012, 1.4), NORTH, 0.42, 0.21, turn=-2.5)
# A lamp on the desk side.
office.rod((12.0, 11.0, 2.45), (12.0, 11.0, OFFICE_H), 0.01, 'metalic_64', DARK, 4, caps=False)
office.rod((12.0, 11.0, 2.5), (12.0, 11.0, 2.34), 0.05, 'td_plain', (60, 106, 80), 10, caps=False, end_radius=0.2, inside=True)
office.disc((12.0, 11.0, 2.352), (0, 0, 1), 0.12, 0.01, (255, 232, 170), sides=10, texture='td_plain')
office.make()
p.door('office', L(OFFICE_DOOR[0] - 0.03, OFFICE_Y, 0.0), 0)


def seat(number, x, y, turn, z=0.0, solid=True):
    """A chair of the game, turned by `turn` degrees."""
    thing = p.add(number, L(x, y, z))
    thing.rows = sets.turn(turn) @ B.rows
    return thing


seat(1806, 12.65, 11.2, -90)                  # its front is at +y: it looks east, to the desk
seat(2120, TX - 0.3, TY + 0.74, 98, 0.64)     # the painter's chair: its front is at -x, and looks south to the trestle
seat(2120, CX, CY, 90, 0.64)                  # the conductor's chair looks south, to the car

# ------------------------------------------------------------------------------------------------------------- the building and the land
pier = p.building
solid = cut.collision(pier.collision, L(FRONT - 0.06, 0.0, -0.1), L(W + 0.02, D, H + 0.08))
solid = cut.collision(solid, L(PIT_X - 0.15, PIT_Y[0] - 0.15, -DEEP - 0.3), L(PIT_TOP, PIT_Y[1] + 0.15, 0.1))
parts = []
for q in pier.parts:
    for c in (GATE_Y, DOOR_Y):
        q = cut.part(q, L(FRONT - 0.06, c - HALF, -0.1), L(0.05, c + HALF, APEX))
    parts.append(q)
# The wall of the shed again between each curve and the square cut, with its own texture.
wall_part = parts[0]
index = next(i for i, m in enumerate(wall_part.materials) if m['texture'] == 'ferry_build1')
near = int(np.argmin(np.linalg.norm(wall_part.v - L(FRONT, GATE_Y - HALF, 0), axis=1)))
for c in (GATE_Y, DOOR_Y):
    for i in range(12):
        (s0, z0), (s1, z1) = arc(c, i), arc(c, i + 1)
        # A little over the edge of the square cut, or a hairline stays open there.
        e0, e1 = s0 - 0.012 * (i == 0), s1 + 0.012 * (i == 11)
        q = [(e0, z0), (s0, z0), (s1, z1), (e1, z1), (e1, APEX + 0.012), (e0, APEX + 0.012)]
        q = [v for k, v in enumerate(q) if np.linalg.norm(np.subtract(v, q[k - 1])) > 1e-4]
        if len(q) < 3:
            continue
        v = np.array([L(FRONT, s, z) for s, z in q])
        t = np.array([(0, k, k + 1) for k in range(1, len(q) - 1)])
        if np.cross(v[1] - v[0], v[2] - v[0])[0] > 0:
            t = t[:, ::-1]
        uv = np.array([((19.95 - s) / 6.72, (8.17 - z) / 8.23) for s, z in q])
        pick = lambda a: None if a is None else np.repeat(a[near:near + 1], len(v), 0)
        add = dff.Part(v, t, np.zeros(len(t), int), [wall_part.materials[index]], uv, np.tile((-1.0, 0, 0), (len(v), 1)),
                       pick(wall_part.day), pick(wall_part.night))
        base = len(wall_part.v)
        for name in ('v', 'uv', 'normal', 'day', 'night'):
            if getattr(wall_part, name) is not None:
                setattr(wall_part, name, np.vstack([getattr(wall_part, name), getattr(add, name)]))
        wall_part.t = np.vstack([wall_part.t, add.t + base])
        wall_part.mat = np.concatenate([wall_part.mat, np.full(len(add.t), index)])
p.change_building(parts, solid)

# The land under the shed has the hole of the pit. It gets a number of its own, see save().
p.context += [t for t in scene.ground([world(5, 5), world(-10, 6)]) if t.name != pier.name
              and (t.name, *t.position.round(1)) not in {(o.name, *o.position.round(1)) for o in p.context}]
land = next(t for t in p.context if t.name == 'ferryland_sfe112')
box = (L(PIT_X - 0.02, PIT_Y[0] - 0.02, -DEEP - 1.0), L(PIT_TOP - 0.02, PIT_Y[1] + 0.02, 0.5))
to_land = dict(rows=p.building.rows @ land.rows.T, origin=land.local(p.building.world(np.zeros((1, 3))))[0])
land_cut = scene.Thing(land.name, land.archive, land.position, land.rows, [cut.part(q, *box, **to_land) for q in land.parts],
                       cut.collision(land.collision, *box, **to_land), land.number, land.quaternion)
p.context[p.context.index(land)] = land_cut
p.cellar(tuple(L(PIT_X - 0.15, PIT_Y[0] - 0.15, -DEEP - 0.15)), tuple(L(PIT_TOP, PIT_Y[1] + 0.15, -0.14)),
         (*L(PIT_X, PIT_Y[0])[:2], *L(PIT_TOP, PIT_Y[1])[:2]))

# ------------------------------------------------------------------------------------------------------------- openings
p.opening(tuple(L(FRONT, GATE_Y - HALF, 0.0)), tuple(L(0.0, GATE_Y + HALF, APEX)), axis=0)
# The door front: the door, the glass at its two sides, and the fanlight over them.
p.opening(tuple(L(FRONT, DOOR_Y - DOOR_HALF, 0.0)), tuple(L(0.0, DOOR_Y + DOOR_HALF, DOOR_TOP)), axis=0)
p.opening(tuple(L(FRONT, DOOR_Y - HALF, 0.0)), tuple(L(0.0, DOOR_Y - DOOR_HALF - 0.05, SPRING)), axis=0)
p.opening(tuple(L(FRONT, DOOR_Y + DOOR_HALF + 0.05, 0.0)), tuple(L(0.0, DOOR_Y + HALF, SPRING)), axis=0)
p.opening(tuple(L(FRONT, DOOR_Y - HALF, DOOR_TOP + 0.02)), tuple(L(0.0, DOOR_Y + HALF, APEX)), axis=0)

# ------------------------------------------------------------------------------------------------------------- sound and people
music.add(p, 'radio', L(RX - 0.12, RY, 0.72), 'Bounce FM', hours=(7, 18), volume=0.35, reach=15)

h = life.Home(p)
GROUND = -0.06
for name, x, y, z in (('street', -2.6, DOOR_Y, GROUND), ('door', 1.2, DOOR_Y, 0), ('aisle', 2.4, 9.6, 0), ('floor', 5.0, 10.4, 0),
                      ('lathe', 4.7, 11.35, 0), ('painter', 8.4, 5.4, 0), ('officeout', 10.85, 8.2, 0), ('officein', 10.85, 9.9, 0),
                      ('desk', 12.7, 10.3, 0), ('east', 11.2, 5.4, 0), ('map', 12.6, 6.0, 0), ('top', 13.3, GATE_Y, 0),
                      ('stair', PIT_TOP, GATE_Y, 0), ('foot', PIT_FOOT, GATE_Y, -DEEP), ('pit', 6.6, GATE_Y, -DEEP),
                      ('mid', 2.4, 5.4, 0), ('chair', 4.85, 5.4, 0), ('bell', 1.9, 5.3, 0)):
    h.point(name, *L(x, y, z))
h.link('street', 'door', 'aisle', 'floor', 'lathe')
h.link('floor', 'officeout', 'officein', 'desk')
h.link('east', 'painter')
h.link('officeout', 'east', 'map', 'top', 'stair', 'foot', 'pit')
h.link('aisle', 'mid', 'chair')
h.link('mid', 'bell')
def spot(name, point, at_, look, action, z=0.0):
    h.spot(name, point, L(*at_)[:2], look, action, L(0, 0, z)[2])


spot('lathe', 'lathe', (4.05, 11.45), (0, 1), 'wash')
spot('pit', 'pit', (5.6, GATE_Y), (0, 1), 'look', -DEEP)
spot('painting', 'painter', (EX - 0.6, EY), (1, 0), 'wash')
spot('chair', 'chair', (CX, CY), (0, -1), 'sit')
spot('map', 'map', (12.7, 6.0), (1, 0), 'look')
spot('desk', 'desk', (12.65, 11.2), (1, 0), 'at_table')
spot('bell', 'bell', (1.75, 5.35), (-1, 0.1), 'stand')
h.away(*L(-2.6, 23.0, GROUND))
h.away(*L(-2.6, -6.0, GROUND))
h.person(50, 'man', {0: 'out', 7: 'lathe', 11: 'pit', 13: 'out', 14: 'pit', 16: 'lathe', 19: 'out'})       # the mechanic
h.person(132, 'man', {0: 'out', 5: 'bell', 6: 'chair', 10: 'desk', 12: 'map', 14: 'chair', 17: 'desk', 21: 'out'})  # the conductor
h.person(56, 'woman', {0: 'out', 11: 'painting', 13: 'out', 14: 'painting', 16: 'out'})                        # the sign painter
h.away_during('INITIL2', 'STEAL2', 'SYN2', 'CPRACE', 'TRIA')

# ------------------------------------------------------------------------------------------------------------- the zone
low, top_ = world(0, 0, -DEEP - 0.1), world(W, D, H + 0.05)
p.ini = '''[Indoor.TramDepotSF]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Rotation=0.00
Sky=4
Windows=1
''' % (*low, *top_)

# The pier has an occluder of the game inside it, which would hide the room from someone who stands in the street.
p.map_lines.append('NoOccluder=-1533.48, 1061.81, -40.0733')

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = world(-6.0, DOOR_Y, 0.6)
at = lambda x, y, z=0.0: world(x, y, z + 0.5)
p.goals = {'inside the door': at(1.2, DOOR_Y), 'the gate from inside': at(1.0, 0.9), 'the fitter bench': at(3.0, 1.2), 'the seat': at(11.5, 1.2),
           'the back corner': at(12.5, 1.0), 'the lathe': at(4.7, 11.3), 'the patterns': at(8.2, 11.8), 'the map': at(12.8, 6.3),
           'the spare bogie': at(4.1, 8.3), 'the painter': at(7.3, 9.3), 'the office': at(11.4, 10.8), 'the head of the stair': at(13.3, GATE_Y),
           'the foot of the stair': at(9.4, GATE_Y, -DEEP), 'the front end of the pit': at(2.7, GATE_Y, -DEEP)}
EYES = [world(*q) for q in ((1.2, DOOR_Y, 1.6), (1.4, 1.0, 1.6), (7.0, 10.0, 1.6), (12.6, 6.0, 1.6), (12.0, 11.5, 1.6), (8.0, 0.8, 1.6),
                            (13.0, 1.2, 1.6), (3.0, GATE_Y, -0.15), (8.0, GATE_Y, -0.15), (3.0, 5.5, 2.2))]


def save():
    """Save, and add the land with its hole: a new number, the model and collision files, and the line that swaps it in."""
    folder = p.save()
    with open(os.path.join(folder, 'place.json')) as f:
        data = json.load(f)
    # save() numbers the joined furniture without telling p, so the land takes the number after the last one of the file.
    p.used = max(int(line.split(',')[0]) for line in data['ide']) + 1 - p.numbers
    p.model(land_cut, 'ar_tramdepot_land')
    open(os.path.join(folder, land_cut.name + '.dff'), 'wb').write(dff.write(land_cut.parts, lambda t: txd.see_through(land.archive, t)))
    v = np.vstack([q.v for q in land_cut.parts])
    land_cut.collision.cover = np.vstack([v.min(0), v.max(0)])
    open(os.path.join(folder, land_cut.name + '.col'), 'wb').write(col.write(land_cut.collision))
    number, distance, flags = land_cut.number, assets.models()[land.number][2], assets.models()[land.number][3]
    data['ide'].append('%d, %s, %s, %g, %d' % (number, land_cut.name, land.archive, distance, flags))
    data['new'].append(land_cut.name)
    data['enex'].append('Swap=%d, %d, %.3f, %.3f, %.3f' % (land.number, number, *land.position))
    with open(os.path.join(folder, 'place.json'), 'w') as f:
        json.dump(data, f, indent=1)
    p.used -= 1      # p.model() counted it, and a second save() counts it again
    p.new.remove(land_cut)
    land_cut.number, land_cut.name = land.number, land.name
    return folder


def shot(eye, target, size=(1600, 1000), fov=80, **options):
    return scene.picture(p.things(), world(*eye), world(*target), size, fov=fov, **options)


def views():
    top = CORNER[2]
    out = {'from_door': shot((0.6, 10.6, 1.75), (8.0, 3.6, 1.2), fov=92), 'car': shot((0.8, 7.6, 1.8), (7.0, 2.4, 1.4)),
           'left_wall': shot((4.8, 6.0, 1.8), (5.4, 13.2, 2.3), fov=90), 'back': shot((5.6, 9.6, 2.0), (14.0, 5.6, 1.8)),
           'map': shot((10.4, 6.6, 1.8), (14.0, 6.1, 2.2), fov=75), 'right_wall': shot((3.6, 1.3, 1.8), (13.0, 0.4, 0.9), fov=80),
           'seat': shot((11.0, 1.75, 1.6), (11.7, 0.0, 0.8), fov=65), 'bench': shot((2.6, 1.8, 1.7), (3.4, 0.0, 1.3), fov=80),
           'lathe': shot((3.0, 9.6, 1.7), (5.2, 12.6, 0.8), fov=70), 'patterns': shot((8.0, 10.2, 1.6), (8.2, 13.2, 1.7), fov=75),
           'caps': shot((1.6, 11.3, 1.7), (1.4, 13.2, 1.9), fov=65), 'painter': shot((5.6, 10.4, 1.9), (8.0, 7.0, 0.7), fov=75),
           'office': shot((10.6, 9.7, 1.75), (13.4, 11.8, 0.9), fov=90), 'office_back': shot((13.6, 11.4, 1.75), (9.8, 12.2, 1.0), fov=90),
           'pit': shot((2.4, GATE_Y, -0.2), (10.0, GATE_Y, -0.9), fov=85), 'pit_stair': shot((13.6, 4.6, 1.9), (9.0, 2.9, -1.0), fov=75),
           'pit_up': shot((6.0, GATE_Y, -0.15), (12.5, GATE_Y, -0.5), fov=80), 'gate_inside': shot((7.0, 6.4, 1.8), (0.0, 4.5, 2.2), fov=90),
           'bell': shot((2.6, 6.6, 1.6), (0.6, 4.6, 1.2), fov=70),
           'outside': shot((-19.0, 12.0, 2.2), (0.0, 5.5, 2.4), fov=70), 'outside_near': shot((-6.5, 6.5, 1.7), (0.0, 6.5, 2.4), fov=90),
           'outside_door': shot((-3.0, 11.0, 1.7), (4.0, 7.0, 1.2), fov=80), 'outside_gate': shot((-3.4, 1.8, 1.7), (5.0, 4.0, 1.6), fov=80),
           'plan': scene.picture(p.things(), world(7.0, 6.55, 22), world(7.0, 6.6, 0), (1600, 1000), fov=56, cut=top + 2.75, swings=p),
           'plan_pit': scene.picture(p.things(), world(7.4, GATE_Y - 0.05, 9), world(7.4, GATE_Y, -DEEP), (1600, 1000), fov=62, cut=top + 0.2),
           'seats_above': scene.picture(p.things(), world(7.4, 6.55, 6.0), world(7.4, 6.6, 0), (1600, 1000), fov=55, cut=top + 2.4),
           'office_above': scene.picture(p.things(), world(12.0, 10.95, 6.5), world(12.0, 11.0, 0), (1600, 1000), fov=50, cut=top + 2.5, swings=p)}
    return out


if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    folder = save()
    print(folder)
    os.makedirs(os.path.join(folder, 'tmp'), exist_ok=True)
    out = views()
    for name, picture_ in out.items():
        picture_.save(os.path.join(folder, 'tmp', name + '.png'))
    progress = Image.new('RGB', (1600, 900))
    for i, name in enumerate(('from_door', 'car', 'left_wall', 'back', 'pit', 'outside_near')):
        progress.paste(out[name].resize((800, 500)).crop((0, 100, 800, 400)), (800 * (i % 2), 300 * (i // 2)))
    progress.save(os.path.join(folder, 'progress.png'))
    plan = Image.new('RGB', (1600, 2000))
    plan.paste(out['plan'], (0, 0))
    plan.paste(out['plan_pit'], (0, 1000))
    plan.save(os.path.join(folder, 'plan.png'))
