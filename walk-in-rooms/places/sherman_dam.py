"""The visitor centre of the Sherman Dam, in the west intake tower on the lake side of the crest.

The tower (dam_turbine_3) is a ten-sided drum with tall windows on a round deck, reached by a footbridge from the road. It was a
solid shell that nobody could enter. We add two floors: the visitor centre at the level of the bridge, and the old control room above
it, with a stair along the one face that we keep closed. The outside keeps its shape and windows: the painted panes become real
ones, with the same frames. The door stands where the pane at the end of the bridge was. No mission has a point within 30 m, and
we do not touch the generator hall, its entrances or its points.

Design frame: the middle of the tower, +x and +y turned so that the door faces -y. Faces of the drum have their outward directions
at -90 (door), -54, -18 and so on. F is the ground floor, U the control room."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

import assets
import col
import cut
import dff
import flat
import life
import music
import pictures
import scene
import sets
import stairs
import txd
from place import Place

p = Place('ShermanDam', 'dam_turbine_3', (-781.2, 2097.2), 100080)
B = p.building
# The road on the dam is too far from the tower for the kit to take it by itself.
p.context += [t for t in scene.around(-794.8, 2025.4, 3) + scene.around(-615.3, 2028.6, 3) if t.name.startswith('dambit')]
F = 59.40 - B.position[2]
U = F + 3.40
C1 = F + 3.10                      # the ceiling of the ground floor
C2 = U + 3.10
RI = 5.62                          # inner faces of the drum
H = RI * math.tan(math.radians(18))  # half a face
TURN = 36.0                        # design frame -> frame of the building
FACES = [-90 + 36 * k for k in range(10)]
WIN = 1.10                         # half the width of a window inside
LOW_SILL, LOW_HEAD = F + 1.0, F + 2.9
UP_SILL, UP_HEAD = U + 0.9, U + 3.06
SCREEN = 5.87                      # the plane of the door and the panes beside it
DOOR = 0.445                       # half the width of its opening
DOOR_TOP = F + 2.07
rng = random.Random(1936)


def turned(a):
    a = math.radians(a)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


R = turned(TURN)


def D(x, y, z):
    """A design point in the frame of the building."""
    return np.array((x, y, z), float) @ R


def Dv(x, y, z=0.0):
    return np.array((x, y, z), float) @ R


def W(x, y, z):
    return p.world(D(x, y, z))[0]


def nt(angle):
    a = math.radians(angle)
    return np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))


def on(angle, d, s):
    """The design point d metres out along the direction `angle`, and s metres to the left of it."""
    n, t = nt(angle)
    return n * d + t * s


def at(angle, d, s, z):
    q = on(angle, d, s)
    return (q[0], q[1], z)


STAIR = 162                        # the face along which the stair goes. s grows towards the door side: the foot is at the far end
S0, S1 = -2.40, 2.40               # foot and top
D0, D1 = 3.35, 4.45                # inner and outer edge
STEPS = 19
HOLE0 = S0 + 0.05                  # the opening above the stair is as long as the stair


def stair_z(s):
    return F + (U - F) * min(max((s - S0) / (S1 - S0), 0), 1)


# ------------------------------------------------------------------------------------------------------------- textures


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/' + name, size)


def speckled(size, base, spread, seed):
    r = np.random.RandomState(seed)
    a = np.clip(np.array(base, float) + r.randn(size[1], size[0], 1) * spread, 0, 255)
    return Image.fromarray(a.astype(np.uint8))


COLOURS = {'brass': (176, 136, 62), 'bronze': (92, 70, 40), 'black': (30, 30, 32), 'slate': (56, 62, 66), 'silver': (172, 176, 180),
           'wood': (122, 82, 48), 'darkwood': (78, 50, 32), 'green': (62, 98, 82), 'red': (164, 36, 28), 'cream': (216, 206, 178),
           'white': (232, 230, 220), 'water': (52, 104, 138), 'river': (74, 118, 116), 'conc': (170, 164, 150), 'cutface': (198, 188, 166),
           'road': (70, 70, 72), 'sand': (176, 140, 98), 'rock': (146, 92, 60), 'rockdark': (110, 68, 46), 'lamp': (255, 238, 186),
           'yellow': (222, 180, 50), 'tin': (38, 44, 40), 'helmet': (150, 118, 62), 'felt': (48, 84, 62)}
NAMES = list(COLOURS)
sheet = Image.new('RGB', (256, 256))
for i, name in enumerate(NAMES):
    sheet.paste(speckled((48, 48), COLOURS[name], 4, i), (i % 5 * 48, i // 5 * 48))
PALETTE = p.texture('sd_colours', sheet, plain=True)


def wall_texture(dado, plaster, line, seed, marble=True):
    """One repeat is the height of a room: 3.1 m. The dado is as high as the sills, 1 m."""
    im = speckled((256, 256), plaster, 3, seed)
    d = ImageDraw.Draw(im)
    top = 256 - round(256 * 1.0 / 3.1)
    low = speckled((256, 256 - top), dado, 5, seed + 1)
    r = random.Random(seed)
    g = ImageDraw.Draw(low)
    if marble:
        light = tuple(min(255, v + 34) for v in dado)
        for _ in range(16):
            x, y = r.randint(0, 255), r.randint(0, 90)
            pts = [(x, y)]
            for _ in range(5):
                x, y = x + r.randint(4, 18), y + r.randint(-9, 9)
                pts.append((x, y))
            g.line(pts, fill=light, width=1)
    for x in range(0, 256, 64):
        g.line((x, 0, x, 90), fill=tuple(int(v * 0.6) for v in dado), width=2)
    im.paste(low, (0, top))
    d.rectangle((0, top - 5, 255, top), fill=line)
    d.rectangle((0, 250, 255, 255), fill=(40, 34, 30))
    d.rectangle((0, 14, 255, 18), fill=line)                      # a thin band under the ceiling
    d.rectangle((0, 24, 255, 26), fill=line)
    return im


WALL_LOW = p.texture('sd_walllow', wall_texture((52, 86, 74), (214, 204, 176), (160, 124, 58), 3), plain=True)
WALL_UP = p.texture('sd_wallup', wall_texture((96, 62, 40), (188, 198, 180), (80, 56, 36), 7, marble=False), plain=True)

terrazzo = speckled((256, 256), (168, 154, 132), 14, 5)
d = ImageDraw.Draw(terrazzo)
for k in (0, 128):
    d.line((k, 0, k, 255), fill=(150, 116, 56), width=3)
    d.line((0, k, 255, k), fill=(150, 116, 56), width=3)
d.polygon([(128, 92), (164, 128), (128, 164), (92, 128)], fill=(72, 100, 88))
FLOOR_LOW = p.texture('sd_terrazzo', terrazzo, plain=True)
lino = speckled((256, 256), (104, 66, 50), 6, 9)
d = ImageDraw.Draw(lino)
for y in range(0, 256, 64):
    for x in range(0, 256, 64):
        if (x + y) // 64 % 2:
            d.rectangle((x, y, x + 63, y + 63), fill=(86, 54, 42))
FLOOR_UP = p.texture('sd_lino', lino, plain=True)
plaster = speckled((128, 128), (222, 216, 198), 3, 11)
d = ImageDraw.Draw(plaster)
d.rectangle((0, 0, 127, 127), outline=(182, 174, 154), width=3)
CEILING = p.texture('sd_ceiling', plaster, plain=True)

# The panes: the window of the tower, with glass that people look through. The frames stay solid.
source = txd.image('des_wdam', 'comptwindo1')
if source is None:
    source = txd.decode(txd.find('des_wdam', 'comptwindo1'))
source = Image.fromarray(np.asarray(source)).convert('RGB') if not isinstance(source, Image.Image) else source.convert('RGB')
pane = np.asarray(source).astype(float)
# The frame and the three bars are where the picture has them. A rule by brightness left holes in the bars.
glassy = np.zeros(pane.shape[:2], bool)
glassy[10:120, 15:113] = True
for y in (34, 64, 93):
    glassy[y:y + 4] = False
rgba = np.dstack([pane, np.where(glassy, 46, 255)])
PANE = p.texture('sd_pane', Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8)), plain=True)


# ---- photographs: made from the game

_around = [t for t in scene.around(-730, 2030, 420, lod=False) if t.parts and 'sbcn' not in t.name]


def shot(eye, target, keep=lambda t: True, low=None, cut_at=None, fov=60, old=True, size=(384, 288)):
    """low: the names of the things that stop at cut_at, for a picture of the time before they were finished."""
    big, chosen = (size[0] * 2, size[1] * 2), [t for t in _around if keep(t)]
    part = [t for t in chosen if low and t.name.startswith(low)]
    a, far = scene.view([t for t in chosen if t not in part], eye, target, big, fov)
    if part:
        b, near = scene.view(part, eye, target, big, fov, cut=cut_at)
        a, far = np.where((near < far)[..., None], b, a), np.minimum(near, far)
    # The water of the game is not a model. Without it, the dam and the hills float in the sky.
    forward = np.subtract(target, eye) / np.linalg.norm(np.subtract(target, eye))
    right = np.cross(forward, (0, 0, 1))
    above = np.cross(right / np.linalg.norm(right), forward)
    focal = big[0] / 2 / math.tan(math.radians(fov) / 2)
    drop = forward[2] + (big[1] / 2 - np.arange(big[1]) - 0.5) / focal * above[2]
    water = (far > 1e8) & (drop[:, None] < -0.004)
    down = np.linspace(0, 1, big[1])[:, None, None]
    a = np.where((far > 1e8)[..., None], (110, 150, 200) * (1 - down) + np.array((228, 232, 234)) * down, a)
    a = np.where(water[..., None], (60, 96, 112) * (1 - down) + np.array((36, 66, 76)) * down, a)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize(size, Image.LANCZOS)
    if old:
        im = ImageOps.colorize(ImageOps.grayscale(im), (38, 26, 16), (240, 224, 188)).filter(ImageFilter.GaussianBlur(0.5))
    return im


DAM = ('dambit1', 'dambit2', 'dambit3', 'desn2dambit01', 'dam_turbine', 'dam_trellis', 'substa', 'pylon', 'dam_stat', 'n_dambarriers',
       'des_powercable', 'sw_teline')
bare = lambda t: not t.name.startswith(DAM)
FROM_EAST = ((-560, 2150, 125), (-740, 2040, 30))
PHOTOS = {
    'canyon': shot(*FROM_EAST, keep=bare),
    'pour': shot(*FROM_EAST, keep=lambda t: not t.name.startswith(('substa', 'pylon', 'dam_turbine', 'dam_trellis')), low=DAM, cut_at=30.0),
    'towers': shot((-650, 2190, 100), (-760, 2080, 40), keep=lambda t: not t.name.startswith(('pylon', 'des_powercable'))),
    'done': shot((-716, 1810, 105), (-716, 2040, 20), fov=66),
    'card_a': shot(*FROM_EAST, old=False),
    'card_b': shot((-905, 1995, 66), (-760, 2060, 60), old=False, fov=70),
}
atlas = Image.new('RGB', (1024, 1024), (38, 34, 28))
PHOTO = {}
for i, (name, im) in enumerate(PHOTOS.items()):
    box_ = (i % 2 * 384, i // 2 * 288, i % 2 * 384 + 384, i // 2 * 288 + 288)
    atlas.paste(im, box_[:2])
    PHOTO[name] = box_
PICS = p.texture('sd_photos', atlas)

# ---- papers, boards and dials

papers = Image.new('RGB', (1024, 1024), (40, 40, 40))
REGION = {}


def region(name, box, image):
    papers.paste(image.resize((box[2] - box[0], box[3] - box[1])), box[:2])
    REGION[name] = box


def lines(size, rows, paper, margin=0, face='georgia.ttf', ink=(30, 26, 20), border=None):
    """rows: (text, height, colour or None, face or None). Text stays 6 % inside."""
    im = Image.new('RGB', size, paper)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((6, 6, size[0] - 7, size[1] - 7), outline=border, width=4)
    heights = [round(h * 1.35) for _, h, _, _ in rows]
    y = (size[1] - sum(heights)) // 2 + margin
    for (text, h, colour, f_), step in zip(rows, heights):
        f = font(f_ or face, h)
        while d.textlength(text, font=f) > size[0] * 0.86:
            h -= 1
            f = font(f_ or face, h)
        d.text((size[0] / 2, y + step / 2), text, font=f, fill=colour or ink, anchor='mm')
        y += step
    assert sum(heights) <= size[1] * 0.94, 'too much text: %s' % rows[0][0]
    return im


BRONZE, GOLD, PAPER, CREAM = (62, 48, 30), (228, 192, 110), (236, 230, 210), (224, 214, 186)
region('sign', (0, 0, 768, 112), lines((768, 112), [('SHERMAN DAM', 46, GOLD, 'georgiab.ttf'), ('VISITOR CENTRE', 28, GOLD, None)], BRONZE, border=GOLD))

region('wheel', (256, 912, 512, 1012), lines((256, 100), [('TURBINE WHEEL', 24, None, 'georgiab.ttf'), ('1936 to 1971', 18, None, None)], CREAM))
MEN = ('J. Abbott  R. Alvarez  T. Amundsen  P. Baird  C. Bell  W. Boone  H. Brandt  M. Cahill  E. Carver  L. Castillo  '
       'D. Clay  F. Corrigan  A. Dade  S. Dietz  G. Dunn  O. Ekberg  J. Farrow  K. Fujita  B. Gage  R. Gallo  N. Greeley  '
       'T. Haines  V. Hruska  W. Ibarra  C. Jessup  M. Kade  P. Kowalski  L. Lamb  E. Loomis  H. Mabry  A. Marek  J. Nakai  '
       'S. Oakes  D. Orr  F. Paredes  R. Quill  G. Rausch  T. Redfern  M. Roark  C. Saari  W. Sayle  B. Tso  E. Ulrich  '
       'A. Varga  J. Whitlock  K. Yazzie  R. Yount  P. Zeller').split('  ')
names = Image.new('RGB', (768, 480), BRONZE)
d = ImageDraw.Draw(names)
d.rectangle((8, 8, 759, 471), outline=GOLD, width=4)
d.text((384, 40), 'THE MEN WHO BUILT THIS DAM', font=font('georgiab.ttf', 34), fill=GOLD, anchor='mm')
d.text((384, 76), '1931 - 1936', font=font('georgia.ttf', 24), fill=GOLD, anchor='mm')
for i, name in enumerate(sorted(MEN, key=lambda n: n.split()[-1])):
    d.text((44 + i % 4 * 180, 106 + i // 4 * 28), name, font=font('georgia.ttf', 21), fill=(236, 208, 140))
region('names', (0, 112, 768, 592), names)

for i, (year, text) in enumerate((('1931', 'The canyon, before the first blast'), ('1933', 'The first concrete is in'),
                                  ('1935', 'The intake towers from the lake side'), ('1936', 'Finished. The turbines turn'))):
    region('cap%d' % i, (768, i * 64, 1024, i * 64 + 64), lines((256, 64), [(year, 22, None, 'georgiab.ttf'), (text, 17, None, None)], CREAM))
region('visitors', (768, 256, 1024, 448), lines((256, 192), [('VISITORS TODAY', 22, (230, 230, 220), None), ('3', 46, (250, 246, 230), None),
       ('BEST DAY: 41', 22, (240, 214, 130), None), ('(a bus broke down)', 18, (240, 214, 130), None)], (40, 58, 48), face='Inkfree.ttf', border=(122, 82, 48)))
region('view', (768, 448, 1024, 544), lines((256, 96), [('TELESCOPE', 28, None, 'georgiab.ttf'), ('25 cents  -  see the far shore', 18, None, None)], PAPER))
region('cards', (768, 544, 1024, 608), lines((256, 64), [('POSTCARDS  20c', 30, (120, 30, 24), 'georgiab.ttf')], PAPER))
region('helmet', (768, 608, 1024, 704), lines((256, 96), [('Hard hat and dinner pail', 20, None, None), ('of Earl Loomis, rigger', 20, None, None),
       ('given by his daughter', 16, None, 'georgiai.ttf')], PAPER))
region('model', (0, 592, 512, 656), lines((512, 64), [('THE DAM, CUT THROUGH ITS MIDDLE', 28, GOLD, 'georgiab.ttf')], BRONZE, border=GOLD))
region('today', (512, 592, 640, 640), lines((128, 48), [('LAKE TODAY', 18, (150, 20, 16), 'arialbd.ttf')], (244, 240, 228)))
region('hours', (640, 592, 768, 752), lines((128, 160), [('OPEN', 24, None, 'georgiab.ttf'), ('DAILY', 20, None, None), ('9 to 5', 26, None, None),
       ('Tours on', 16, None, None), ('the hour', 16, None, None)], PAPER))


def gauge(label, unit, value, size=256):
    """A dial from 0 to 100 with a green, a yellow and a red part. value: where the needle is."""
    im = Image.new('RGB', (size, size), COLOURS['slate'])
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, size - 5, size - 5), fill=(236, 232, 214), outline=(150, 116, 56), width=10)
    c, r = size / 2, size * 0.36
    angle = lambda v: 150 + v * 2.4
    for a, b, colour in ((0, 62, (60, 140, 70)), (62, 82, (232, 188, 30)), (82, 100, (190, 36, 28))):
        d.arc((c - r, c - r, c + r, c + r), angle(a), angle(b), fill=colour, width=18)
    for k in range(0, 101, 10):
        a = math.radians(angle(k))
        d.line((c + (r - 22) * math.cos(a), c + (r - 22) * math.sin(a), c + (r + 6) * math.cos(a), c + (r + 6) * math.sin(a)), fill=(20, 20, 20), width=3)
    a = math.radians(angle(value))
    d.line((c, c, c + (r + 2) * math.cos(a), c + (r + 2) * math.sin(a)), fill=(16, 16, 16), width=8)
    d.ellipse((c - 12, c - 12, c + 12, c + 12), fill=(16, 16, 16))
    d.text((c, c + size * 0.25), label, font=font('arialbd.ttf', size // 11), fill=(30, 30, 30), anchor='mm')
    d.text((c, c + size * 0.35), unit, font=font('arial.ttf', size // 14), fill=(60, 60, 60), anchor='mm')
    return im


region('big', (0, 656, 256, 912), gauge('PENSTOCK 3', 'pressure', 72))
for i, (label, unit, value) in enumerate((('UNIT 1', 'load', 41), ('UNIT 2', 'load', 38), ('UNIT 3', 'load', 47), ('UNIT 4', 'idle', 3),
                                          ('LAKE', 'level', 33), ('OIL', 'temp.', 55))):
    region('g%d' % i, (256 + i % 3 * 128, 656 + i // 3 * 128, 384 + i % 3 * 128, 784 + i // 3 * 128), gauge(label, unit, value))

log = Image.new('RGB', (384, 256), (232, 224, 198))
d = ImageDraw.Draw(log)
d.line((192, 0, 192, 255), fill=(120, 96, 70), width=5)
for y in range(34, 250, 22):
    d.line((10, y, 182, y), fill=(170, 182, 196))
    d.line((202, y, 374, y), fill=(170, 182, 196))
hand = font('Inkfree.ttf', 17)
for i, text in enumerate(('June 14', '6.00  all four steady', '9.00  No. 4 taken out', '9.40  bearing warm', '11.15 oil changed',
                          '13.00 3 visitors', '14.30 lake down 2 in.', '16.00 P3 in yellow')):
    d.text((14, 14 + i * 22), text, font=hand, fill=(34, 40, 92), stroke_width=0)
for i, text in enumerate(('June 15', '6.00  P3 still yellow', '7.20  rang the office', '8.00  they say watch it', '10.00 watching it')):
    d.text((206, 14 + i * 22), text, font=hand, fill=(34, 40, 92))
region('log', (640, 752, 1024, 1008), log)

# The crack, with a pencil mark at its end for every June.
crack = speckled((256, 768), (188, 198, 180), 3, 7)
d = ImageDraw.Draw(crack)
r = random.Random(4)
points = [(104, 40)]
for k in range(1, 30):
    points.append((104 + r.randint(-15, 15) + k // 3, 40 + k * 22))
d.line(points, fill=(66, 58, 50), width=4)
d.line([points[9], (points[9][0] - 26, points[9][1] + 30), (points[9][0] - 34, points[9][1] + 62)], fill=(96, 88, 78), width=2)
pencil = font('segoepr.ttf', 25)
d.text((128, 6), 'CRACK No. 2', font=font('segoeprb.ttf', 22), fill=(60, 60, 66), anchor='ma')
for year, k in (('1958', 9), ('1964', 14), ('1971', 18), ('1979', 21), ('1984', 23), ('1988', 25), ('1990', 26), ('1991', 28), ('1992', 29)):
    x, y = points[k]
    d.line((x - 14, y, x + 30, y), fill=(58, 60, 70), width=3)
    d.text((x + 36, y - 2), year, font=pencil if year != '1992' else font('segoeprb.ttf', 27), fill=(52, 54, 64), anchor='lm')
d.text((128, 724), 'do NOT paint - R.M.', font=font('segoepr.ttf', 22), fill=(60, 60, 66), anchor='ma')
CRACK = p.texture('sd_crack', crack.resize((256, 512), Image.LANCZOS))
PAPERS = p.texture('sd_papers', papers)
ROCK = p.texture('sd_rock', like=('des_nw', 'des_redrockmid'), plain=True)
# a second sheet, for the labels and boards of the fuller rooms
more = Image.new('RGB', (1024, 1024), (40, 40, 40))
MORE = {}


def paper(name, x, y, width, height, image):
    more.paste(image.resize((width, height)), (x, y))
    MORE[name] = (x, y, x + width, y + height)


def label(name, k, *rows):
    sizes = (40,) if len(rows) == 1 else (24, 20)
    paper(name, k % 4 * 256, k // 4 * 64, 256, 64,
          lines((256, 64), [(t, h, None, 'georgiab.ttf' if i == 0 else None) for i, ((t, _), h) in enumerate(zip(rows, sizes))], CREAM))


for k, (name, rows) in enumerate((
        ('l_tools', (('TOOLS OF THE CREWS', 18), ('1931 to 1936', 16))), ('l_core', (('CONCRETE CORE', 18), ('drilled 1985. Still setting.', 15))),
        ('l_cable', (('CABLEWAY CABLE', 18), ('3 inches thick', 16))), ('l_fish', (('STRIPED BASS', 18), ('from the lake, 31 lb', 16))),
        ('l_diver', (("DIVER'S HELMET", 18), ('for the intake screens', 16))), ('t_dam', (('THE DAM', 30),)),
        ('t_towers', (('INTAKE TOWERS', 24),)), ('t_power', (('POWER HOUSE', 24),)), ('t_turbine', (('TURBINE', 30),)), ('t_river', (('RIVER', 30),)),
        ('t_lake', (('LAKE', 30),)), ('brochure', (('FREE: THE DAM', 18), ('take one', 16))))):
    label(name, k, *rows)
paper('boats', 0, 192, 512, 128, lines((512, 128), [('BOAT TRIPS ON THE LAKE', 34, None, 'georgiab.ttf'), ('closed since 1978', 30, (150, 30, 20), None)], CREAM, border=(90, 60, 30)))
paper('banner', 0, 320, 1024, 192, lines((1024, 192), [('SHERMAN DAM', 76, GOLD, 'georgiab.ttf'), ('OPENED TO THE PUBLIC 1936', 38, (240, 230, 205), None)], (122, 34, 28), border=GOLD))
flag = Image.new('RGB', (256, 160), (232, 228, 214))
d = ImageDraw.Draw(flag)
d.rectangle((0, 118, 255, 159), fill=(160, 36, 28))
d.polygon([(40 + r * math.sin(k * math.pi / 5), 44 - r * math.cos(k * math.pi / 5)) for k in range(10) for r in ((24 if k % 2 == 0 else 10),)], fill=(160, 36, 28))
d.text((128, 92), 'SAN ANDREAS', font=font('georgiab.ttf', 26), fill=(70, 46, 28), anchor='mm')
paper('flag', 0, 512, 256, 160, flag)
# the level of the lake in each month, in feet below the top of the dam
levels = Image.new('RGB', (384, 256), PAPER)
d = ImageDraw.Draw(levels)
d.text((192, 22), 'LAKE LEVEL 1992', font=font('georgiab.ttf', 24), fill=(30, 26, 20), anchor='mm')
for i, (month, feet) in enumerate(zip('JFMAMJJASOND', (38, 36, 31, 27, 24, 26, None, None, None, None, None, None))):
    x = 22 + i * 29
    d.text((x + 10, 232), month, font=font('arialbd.ttf', 18), fill=(30, 26, 20), anchor='mm')
    d.rectangle((x, 50, x + 20, 214), outline=(120, 110, 90), width=2)
    if feet:
        d.rectangle((x + 2, 50 + feet * 3, x + 18, 212), fill=(52, 104, 138))
        d.text((x + 10, 40 + feet * 3), str(feet), font=font('arial.ttf', 14), fill=(30, 26, 20), anchor='mm')
paper('levels', 256, 512, 384, 256, levels)
shifts = speckled((384, 256), (34, 50, 44), 4, 31)
d = ImageDraw.Draw(shifts)
for i, row in enumerate(('SHIFTS', 'DAY     R. Mabry', 'NIGHT   J. Ortiz', 'SUN     R. Mabry', 'P3: look every hour', 'No. 4 out until parts come')):
    d.text((24, 14 + i * 40), row, font=font('segoepr.ttf' if i else 'arialbd.ttf', 24), fill=(226, 228, 214))
paper('shifts', 640, 512, 384, 256, shifts)
chess = Image.new('RGB', (128, 128), (216, 196, 150))
d = ImageDraw.Draw(chess)
for i in range(64):
    if (i // 8 + i % 8) % 2:
        d.rectangle((i % 8 * 16, i // 8 * 16, i % 8 * 16 + 15, i // 8 * 16 + 15), fill=(92, 62, 36))
paper('chess', 0, 768, 128, 128, chess)
radio = Image.new('RGB', (256, 128), (52, 58, 56))
d = ImageDraw.Draw(radio)
for x in (50, 128):
    d.ellipse((x - 30, 18, x + 30, 78), fill=(226, 220, 196), outline=(150, 116, 56), width=4)
    d.line((x, 48, x + 14, 28), fill=(20, 20, 20), width=3)
for x in range(182, 240, 10):
    d.line((x, 16, x, 100), fill=(20, 20, 20), width=4)
for x in (40, 90, 140):
    d.ellipse((x - 12, 92, x + 12, 116), fill=(20, 20, 20), outline=(172, 176, 180), width=2)
paper('radio', 128, 768, 256, 128, radio)
PAPERS2 = p.texture('sd_papers2', more)
RUNNER = p.texture('sd_runner', speckled((64, 64), (128, 42, 34), 9, 41), plain=True)

# the cut through the dam: concrete, poured in blocks
blocks = speckled((128, 128), (188, 180, 160), 7, 21)
d = ImageDraw.Draw(blocks)
for row, y in enumerate(range(0, 128, 16)):
    d.line((0, y, 127, y), fill=(128, 120, 102), width=2)
    for x in range(row % 2 * 16, 128, 32):
        d.line((x, y, x, y + 16), fill=(146, 138, 118), width=1)
BLOCKS = p.texture('sd_blocks', blocks, plain=True)

# ------------------------------------------------------------------------------------------------------------- helpers

DAY, NIGHT = 1, 1


def shade(n):
    n = np.asarray(n, float)
    n = n / np.linalg.norm(n)
    k = 196 if n[2] > 0.7 else 130 if n[2] < -0.7 else 160 + 22 * abs(n[0])
    return (int(k), int(k * 0.72))


def cell(colour):
    i = NAMES.index(colour)
    u, v = (i % 5 * 48 + 24) / 256, (i // 5 * 48 + 24) / 256
    return lambda pts: np.array([(u + 0.01 * (k % 2), v + 0.01 * (k // 2 % 2)) for k in range(len(pts))])


def poly(m, points, facing, colour, solid=False, light=None, both=False):
    """A face of one colour. points and facing are design coordinates."""
    pts = np.asarray(points, float) @ R
    n = np.asarray(facing, float) @ R
    m.face(pts, n, PALETTE, cell(colour), light or shade(n))
    if both:
        m.face(pts.copy(), -n, PALETTE, cell(colour), light or shade(-n))
    if solid:
        m.collide(pts, both=True)


def block(m, centre, angle, half_d, half_s, z0, z1, colour, solid=False, skip='', light=None):
    """A box. angle: the direction of its d axis. skip: faces 'D' (towards angle), 'd', 'S' (left), 's', 'Z', 'z'."""
    n, t = nt(angle)
    c = np.asarray(centre, float)
    q = lambda a, b, z: (*(c + n * a + t * b), z)
    faces = {'D': ([q(half_d, -half_s, z0), q(half_d, half_s, z0), q(half_d, half_s, z1), q(half_d, -half_s, z1)], (*n, 0)),
             'd': ([q(-half_d, -half_s, z0), q(-half_d, half_s, z0), q(-half_d, half_s, z1), q(-half_d, -half_s, z1)], (*-n, 0)),
             'S': ([q(-half_d, half_s, z0), q(half_d, half_s, z0), q(half_d, half_s, z1), q(-half_d, half_s, z1)], (*t, 0)),
             's': ([q(-half_d, -half_s, z0), q(half_d, -half_s, z0), q(half_d, -half_s, z1), q(-half_d, -half_s, z1)], (*-t, 0)),
             'Z': ([q(-half_d, -half_s, z1), q(half_d, -half_s, z1), q(half_d, half_s, z1), q(-half_d, half_s, z1)], (0, 0, 1)),
             'z': ([q(-half_d, -half_s, z0), q(half_d, -half_s, z0), q(half_d, half_s, z0), q(-half_d, half_s, z0)], (0, 0, -1))}
    for key, (points, facing) in faces.items():
        if key not in skip:
            poly(m, points, facing, colour, solid and key not in 'z', light)


def prism(m, centre, radius, z0, z1, colour, sides=8, top=True, light=None):
    ring = [(centre[0] + radius * math.cos(k * math.tau / sides), centre[1] + radius * math.sin(k * math.tau / sides)) for k in range(sides)]
    for k in range(sides):
        a, b = ring[k], ring[(k + 1) % sides]
        poly(m, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], ((a[0] + b[0]) / 2 - centre[0], (a[1] + b[1]) / 2 - centre[1], 0), colour, light=light)
    if top:
        poly(m, [(*q, z1) for q in ring], (0, 0, 1), colour, light=light)


def underside(m, centre, radius, z, colour, sides=8):
    """The bottom of a prism that people see from below."""
    poly(m, [(centre[0] + radius * math.cos(k * math.tau / sides), centre[1] + radius * math.sin(k * math.tau / sides), z) for k in range(sides)],
         (0, 0, -1), colour)


def solid_box(m, centre, angle, half_d, half_s, z0, z1):
    """Collision only, for a thing that is made of many small faces."""
    n, t = nt(angle)
    c = np.asarray(centre, float)
    q = [c + n * a + t * b for a, b in ((-half_d, -half_s), (half_d, -half_s), (half_d, half_s), (-half_d, half_s))]
    for a, b in zip(q, q[1:] + q[:1]):
        m.collide(np.array([(*a, z0), (*b, z0), (*b, z1), (*a, z1)]) @ R, both=True)
    m.collide(np.array([(*a, z1) for a in q]) @ R, both=True)


def skin(m, points, facing, texture, scale=3.0, light=None):
    """A face with a repeating texture, mapped by its position."""
    pts = np.asarray(points, float) @ R
    n = np.asarray(facing, float) @ R
    u = np.array((-n[1], n[0], 0.0)) if abs(n[2]) < 0.9 else np.array((1.0, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(u, n / np.linalg.norm(n))
    m.face(pts, n, texture, lambda q: np.stack([q @ u * scale, -(q @ v) * scale], 1), light or shade(n))


def card(m, centre, angle, width, height, name, table=None, texture=None, size=1024, light=(196, 160), back=None):
    """A paper or picture on an upright plane. centre: its middle (design). angle: the direction that it faces.
    back: the colour of its other side, when people can see it."""
    n, _ = nt(angle)
    right = np.array((-n[1], n[0]))     # the reader looks against n
    c = np.asarray(centre, float)
    q = lambda side, up: (*(c[:2] + right * side * width / 2), c[2] + up * height / 2)
    pts = np.array([q(-1, 1), q(1, 1), q(1, -1), q(-1, -1)]) @ R
    put_uv(m, pts, (*(np.array(n)), 0), name, table, texture, size, light)
    if back:
        behind = np.array([q(-1, 1), q(1, 1), q(1, -1), q(-1, -1)]) - (*(n * 0.003), 0)
        poly(m, behind, (*(-n), 0), back)


def lying(m, centre, look, width, depth, name, table=None, texture=None):
    """A paper that lies flat, for a reader who looks in the direction `look`."""
    up, _ = nt(look)
    right = np.array((up[1], -up[0]))
    c = np.asarray(centre, float)
    q = lambda a, b: (*(c[:2] + right * a * width / 2 + up * b * depth / 2), c[2])
    pts = np.array([q(-1, 1), q(1, 1), q(1, -1), q(-1, -1)]) @ R
    put_uv(m, pts, (0, 0, 1), name, table, texture, 1024, (196, 150))


def put_uv(m, pts, n, name, table, texture, size, light):
    """pts: top left, top right, bottom right, bottom left, in the frame of the building."""
    if name is None:
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    else:
        x0, y0, x1, y1 = [q / size for q in (table or REGION)[name]]
        uv = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    known = {tuple(np.round(c, 3)): v for c, v in zip(pts, uv)}
    m.face(pts, np.asarray(n, float) @ R, texture or PAPERS, lambda q: np.array([known[tuple(np.round(c, 3))] for c in q]), light)


def clip(polygon, normal, limit):
    """The part of a convex polygon (2D) with q . normal <= limit."""
    out = []
    for i, a in enumerate(polygon):
        b = polygon[(i + 1) % len(polygon)]
        da, db = a @ normal - limit, b @ normal - limit
        if da <= 1e-9:
            out.append(a)
        if (da < -1e-9 and db > 1e-9) or (da > 1e-9 and db < -1e-9):
            out.append(a + (b - a) * da / (da - db))
    return out


DECAGON = [on(a + 18, RI / math.cos(math.radians(18)), 0) for a in FACES]
_n, _t = nt(STAIR)
AROUND_HOLE = []
for cuts in ([(_t, HOLE0)], [(-_t, -S1)], [(-_t, -HOLE0), (_t, S1), (_n, D0)], [(-_t, -HOLE0), (_t, S1), (-_n, -D1)]):
    piece = DECAGON
    for normal, limit in cuts:
        piece = clip(piece, normal, limit)
    AROUND_HOLE.append(piece)


def floor_face(m, points, z, up, texture, scale, solid):
    pts = np.array([(*q, z) for q in points]) @ R
    m.face(pts, (0, 0, up), texture, lambda q: q[:, :2] * scale, (176, 122) if up > 0 else (158, 118))
    if solid:
        m.collide(pts, both=True)


# ------------------------------------------------------------------------------------------------------------- the shell

shell = flat.Model(p)

floor_face(shell, DECAGON, F, 1, FLOOR_LOW, 0.55, True)
for piece in AROUND_HOLE:
    floor_face(shell, piece, U, 1, FLOOR_UP, 0.6, True)
    floor_face(shell, piece, C1, -1, CEILING, 0.8, True)
floor_face(shell, DECAGON, C2, -1, CEILING, 0.8, True)

# The glass of the tower: the two lower corners of every pane, as the mesh has them, in design coordinates.
part = B.parts[0]
PANE_Z0, PANE_Z1 = 59.38 - B.position[2], 68.02 - B.position[2]
window_faces = [i for i in range(len(part.t)) if part.materials[part.mat[i]]['texture'].lower() == 'comptwindo1']
assert len(window_faces) == 20, 'the tower has other windows than expected'
GLASS = {}
for i in window_faces:
    corners = part.t[i]
    points = part.v[corners] @ R.T
    a, b, c = points
    normal = np.cross(b - a, c - a)
    angle = math.degrees(math.atan2(normal[1], normal[0]))
    face = min(FACES, key=lambda q: abs((q - angle + 180) % 360 - 180))
    for k, q in zip(corners, points):
        key = (bool(part.uv[k][0] > 0.5), bool(q[2] > (PANE_Z0 + PANE_Z1) / 2))
        GLASS.setdefault(face, {})[key] = (q, part.uv[k], None if part.day is None else part.day[k], None if part.night is None else part.night[k], k)


def pane_edge(face, side):
    """The design point (x, y) of the pane of a face at its left (side -1) or right end, s being the direction of the face."""
    pts = [GLASS[face][(u, False)][0] for u in (False, True)]
    pts.sort(key=lambda q: q[:2] @ nt(face)[1])
    return pts[0 if side < 0 else 1][:2]


def pane_d(face):
    return float((pane_edge(face, -1) + pane_edge(face, 1)) / 2 @ nt(face)[0])


def wall(face, z0, z1, holes, texture, floor):
    """The inner wall of one face, with holes (s0, s1, z0, z1)."""
    n, t = nt(face)
    along = sorted({-H, H} | {h[i] for h in holes for i in (0, 1)})
    up = sorted({z0, z1} | {min(max(h[i], z0), z1) for h in holes for i in (2, 3)})
    for s0, s1 in zip(along, along[1:]):
        for a, b in zip(up, up[1:]):
            if any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (a + b) / 2 <= h[3] for h in holes):
                continue
            pts = np.array([(*on(face, RI, s0), a), (*on(face, RI, s1), a), (*on(face, RI, s1), b), (*on(face, RI, s0), b)]) @ R
            known = {tuple(np.round(q, 3)): (s * 0.5, (floor + 3.1 - q[2]) / 3.1) for q, s in zip(pts, (s0, s1, s1, s0))}
            shell.face(pts, (*(-n), 0) @ R, texture, lambda q, known=known: np.array([known[tuple(np.round(c, 3))] for c in q]),
                       (172 + int(10 * abs(n[0])), 124))
            shell.collide(pts, both=True)


def reveal(face, z0, z1, floor_colour='cream', bottom=True, floor_texture=None):
    """The sides of a window from the inner wall to the pane."""
    for side in (-1, 1):
        inner, outer = on(face, RI, side * WIN), pane_edge(face, side)
        t = nt(face)[1]
        poly(shell, [(*inner, z0), (*outer, z0), (*outer, z1), (*inner, z1)], (*(-side * t), 0), 'cream', solid=True, light=(168, 122))
    for z, up, colour, make in ((z0, 1, floor_colour, bottom), (z1, -1, 'cream', True)):
        if make:
            poly(shell, [(*on(face, RI, -WIN), z), (*on(face, RI, WIN), z), (*pane_edge(face, 1), z), (*pane_edge(face, -1), z)], (0, 0, up), colour,
                 solid=True)


GROUND_FACES = [f for f in FACES if f != STAIR]
for face in GROUND_FACES:
    sill = F if face == -90 else LOW_SILL
    wall(face, F, C1, [(-WIN, WIN, sill, LOW_HEAD)], WALL_LOW, F)
    reveal(face, sill, LOW_HEAD, 'conc' if face == -90 else 'darkwood')
for face in FACES:
    wall(face, U, C2, [(-WIN, WIN, UP_SILL, UP_HEAD)], WALL_UP, U)
    reveal(face, UP_SILL, UP_HEAD, 'darkwood')

# The entrance screen: a door between two panes, with a pane above it, in bronze.
for side in (-1, 1):
    for x, w in ((DOOR + 0.02, 0.02), (1.12, 0.03)):
        block(shell, (side * x, -SCREEN), -90, 0.04, w, F, LOW_HEAD, 'bronze', solid=True, skip='z')
    block(shell, (side * 0.80, -SCREEN), -90, 0.045, 0.33, F, F + 0.22, 'bronze', solid=True, skip='zSs')
for z0, z1 in ((DOOR_TOP, DOOR_TOP + 0.09), (LOW_HEAD - 0.05, LOW_HEAD)):
    block(shell, (0, -SCREEN), -90, 0.04, 1.12, z0, z1, 'bronze', solid=True, skip='Ss')
for x0, x1 in ((-1.12, -DOOR - 0.04), (DOOR + 0.04, 1.12)):
    shell.collide(np.array([(x0, -SCREEN, F), (x1, -SCREEN, F), (x1, -SCREEN, DOOR_TOP), (x0, -SCREEN, DOOR_TOP)]) @ R, both=True)
shell.collide(np.array([(-1.12, -SCREEN, DOOR_TOP), (1.12, -SCREEN, DOOR_TOP), (1.12, -SCREEN, LOW_HEAD), (-1.12, -SCREEN, LOW_HEAD)]) @ R, both=True)
# The threshold, from the floor inside to the deck outside.
poly(shell, [(-WIN, -SCREEN, F), (WIN, -SCREEN, F), (*pane_edge(-90, 1), F - 0.015), (*pane_edge(-90, -1), F - 0.015)], (0, 0, 1), 'conc', solid=True)

# ---- the stair, along the one closed face

n2, t2 = nt(STAIR)
rise, run = (U - F) / STEPS, (S1 - S0) / STEPS
for i in range(STEPS):
    s, z = S0 + i * run, F + (i + 1) * rise
    q = lambda d, s: on(STAIR, d, s)
    poly(shell, [(*q(D0, s), z - rise), (*q(D1, s), z - rise), (*q(D1, s), z), (*q(D0, s), z)], (*(-t2), 0), 'darkwood')
    poly(shell, [(*q(D0, s), z), (*q(D1, s), z), (*q(D1, s + run), z), (*q(D0, s + run), z)], (0, 0, 1), 'wood')
    poly(shell, [(*q(D0 + 0.001, s), z - 0.03), (*q(D0 + 0.001, s + run), z - 0.03), (*q(D0 + 0.001, s + run), z), (*q(D0 + 0.001, s), z)], (*(-n2), 0), 'brass')
ramp = np.array([at(STAIR, D0, S0, F), at(STAIR, D1, S0, F), at(STAIR, D1, S1, U), at(STAIR, D0, S1, U)]) @ R
shell.collide(ramp, both=True)
# The closed side below the steps, and the wall behind the stair.
for i in range(STEPS):
    s = S0 + i * run
    a, b = min(F + i * rise + rise - 0.03, C1), min(F + (i + 1) * rise + rise - 0.03, C1)
    top = min(F + (i + 1) * rise - 0.03, C1)
    poly(shell, [(*on(STAIR, D0, s), F), (*on(STAIR, D0, s + run), F), (*on(STAIR, D0, s + run), top), (*on(STAIR, D0, s), top)], (*(-n2), 0),
         'green', solid=True)
for d0, s0, d1, s1, facing in ((D1, S0, D1, S1, -n2), (D1, S0, 5.203, S0, -t2), (D1, S1, 5.203, S1, t2)):
    pts = np.array([at(STAIR, d0, s0, F), at(STAIR, d1, s1, F), at(STAIR, d1, s1, C1), at(STAIR, d0, s0, C1)]) @ R
    known = {tuple(np.round(q, 3)): (s * 0.5, (F + 3.1 - q[2]) / 3.1) for q, s in zip(pts, (0, 4.8, 4.8, 0))}
    shell.face(pts, (*facing, 0) @ R, WALL_LOW, lambda q, known=known: np.array([known[tuple(np.round(c, 3))] for c in q]), (164, 120))
    shell.collide(pts, both=True)
pts = np.array([at(STAIR, D0, S1, F), at(STAIR, D1, S1, F), at(STAIR, D1, S1, C1), at(STAIR, D0, S1, C1)]) @ R
known = {tuple(np.round(q, 3)): (s * 0.5, (F + 3.1 - q[2]) / 3.1) for q, s in zip(pts, (0, 1.1, 1.1, 0))}
shell.face(pts, (*t2, 0) @ R, WALL_LOW, lambda q: np.array([known[tuple(np.round(c, 3))] for c in q]), (164, 120))
shell.collide(pts, both=True)
# The edges of the slab around the opening.
for (d0, s0), (d1, s1), facing in (((D0, HOLE0), (D0, S1), n2), ((D1, HOLE0), (D1, S1), -n2), ((D0, HOLE0), (D1, HOLE0), t2), ((D0, S1), (D1, S1), -t2)):
    if facing is not n2 and s0 == S1:
        continue                    # at the top the stair arrives
    poly(shell, [(*on(STAIR, d0, s0), C1), (*on(STAIR, d1, s1), C1), (*on(STAIR, d1, s1), U), (*on(STAIR, d0, s0), U)], (*facing, 0), 'darkwood', solid=True)


def rail(m, a, b, za, zb, high=0.95, posts=5):
    """A brass rail from design point a to b, with a wall that nobody passes."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = b - a
    angle = math.degrees(math.atan2(along[1], along[0])) - 90
    for k in range(posts + 1):
        u = k / posts
        q, z = a + along * u, za + (zb - za) * u
        block(m, q, angle, 0.02, 0.02, z, z + high, 'bronze', skip='z')
    side = np.array((-along[1], along[0])) / np.linalg.norm(along) * 0.03
    for h in (high, high * 0.52):
        for e, facing, colour in ((side, side, 'brass'), (-side, -side, 'brass')):
            poly(m, [(*(a + e), za + h - 0.05), (*(b + e), zb + h - 0.05), (*(b + e), zb + h), (*(a + e), za + h)], (*facing, 0), colour)
        poly(m, [(*(a - side), za + h), (*(b - side), zb + h), (*(b + side), zb + h), (*(a + side), za + h)], (0, 0, 1), 'brass')
        poly(m, [(*(a - side), za + h - 0.05), (*(b - side), zb + h - 0.05), (*(b + side), zb + h - 0.05), (*(a + side), za + h - 0.05)], (0, 0, -1), 'bronze')
    m.collide(np.array([(*a, za + 0.1), (*b, zb + 0.1), (*b, zb + high), (*a, za + high)]) @ R, both=True)


rail(shell, on(STAIR, D0 + 0.03, S0 + 0.1), on(STAIR, D0 + 0.03, S1), stair_z(S0 + 0.1), U, posts=7)
rail(shell, on(STAIR, D0, HOLE0 - 0.02), on(STAIR, D0, S1 - 0.6), U, U, posts=4)
rail(shell, on(STAIR, D0, HOLE0 - 0.02), on(STAIR, D1, HOLE0 - 0.02), U, U, posts=2)
rail(shell, on(STAIR, D1 + 0.02, HOLE0 - 0.02), on(STAIR, D1 + 0.02, S1), U, U, posts=5)

# Lamps: bowls of opal glass in brass rings.
for z, places in ((C1, ((0.3, 0.3), (0.0, -3.6), (3.2, 2.0), (-1.6, 3.4))), (C2, ((0.0, -0.6), (-2.0, 2.8), (2.6, 2.4), (2.6, -2.6)))):
    for x, y in places:
        block(shell, (x, y), 0, 0.008, 0.008, z - 0.22, z, 'bronze', skip='Zz')
        prism(shell, (x, y), 0.19, z - 0.27, z - 0.22, 'brass')
        prism(shell, (x, y), 0.16, z - 0.34, z - 0.27, 'lamp', top=False, light=(255, 244))
        poly(shell, [(x + 0.16 * math.cos(k * math.pi / 4), y + 0.16 * math.sin(k * math.pi / 4), z - 0.34) for k in range(8)], (0, 0, -1), 'lamp',
             light=(255, 244))
shell.make('ar_sdam_shell')

# ------------------------------------------------------------------------------------------------------------- the tower
# The painted panes become real where a room looks out, and stay painted over floors and ceilings.


def pane_pieces(face, z0, z1):
    """The piece of a pane between two heights: corners, uv, day and night, in the order bottom left, bottom right, top right, top left."""
    g = GLASS[face]
    out = []
    for u, z in ((False, z0), (True, z0), (True, z1), (False, z1)):
        low, high = g[(u, False)], g[(u, True)]
        k = (z - PANE_Z0) / (PANE_Z1 - PANE_Z0)
        mix = lambda i: None if low[i] is None else low[i] + (np.asarray(high[i], float) - low[i]) * k
        out.append((low[0] + (high[0] - low[0]) * k, mix(1), mix(2), mix(3), low[4]))
    return out


def glazed(face):
    """The heights of a face where people look through."""
    if face == STAIR:
        return [(UP_SILL, UP_HEAD)]
    if face == -90:
        return [(PANE_Z0, LOW_HEAD), (UP_SILL, UP_HEAD)]
    return [(LOW_SILL, LOW_HEAD), (UP_SILL, UP_HEAD)]


keep = np.ones(len(part.t), bool)
keep[window_faces] = False
v, t, uv, normal, day, night, mat = [list(a) if a is not None else None for a in (part.v, part.t[keep], part.uv, part.normal, part.day, part.night, part.mat[keep])]
window_mat = int(part.mat[window_faces[0]])
for face in FACES:
    cuts_ = [PANE_Z0] + [z for span in glazed(face) for z in span] + [PANE_Z1]
    for z0, z1 in zip(cuts_[::2], cuts_[1::2]):
        if z1 - z0 < 0.02:
            continue
        piece = pane_pieces(face, z0, z1)
        base = len(v)
        for q, tex, dc, nc, k in piece:
            v.append(q @ R)
            uv.append(tex)
            if normal is not None:
                normal.append(part.normal[k])
            if day is not None:
                day.append(np.clip(np.round(dc), 0, 255).astype(np.uint8))
            if night is not None:
                night.append(np.clip(np.round(nc), 0, 255).astype(np.uint8))
        tris = [(0, 1, 2), (0, 2, 3)]
        for tri in tris:
            a, b, c = [piece[i][0] for i in tri]
            if np.cross(b - a, c - a)[:2] @ nt(face)[0] < 0:
                tri = tri[::-1]
            t.append([base + i for i in tri])
            mat.append(window_mat)
new_part = dff.Part(np.array(v), np.array(t), np.array(mat), part.materials, np.array(uv), None if normal is None else np.array(normal),
                    None if day is None else np.array(day), None if night is None else np.array(night), part.name, part.extension, part.flags)
new_part.render = part.render
solid = cut.collision(B.collision, (-DOOR, -6.8, F - 0.005), (DOOR, -5.4, DOOR_TOP), rows=R, origin=(0, 0, 0))
p.change_building([new_part] + B.parts[1:], solid)
B = p.building

# The panes, seen from both sides, in a model of ours that is drawn last.
glass = flat.Model(p)
for face in FACES:
    for z0, z1 in glazed(face):
        spans = [(z0, z1)]
        if face == -90 and z0 == PANE_Z0:
            continue
        for a, b in spans:
            piece = pane_pieces(face, a, b)
            pts = np.array([q for q, *_ in piece]) @ R
            known = {tuple(np.round(c, 3)): x[1] for c, x in zip(pts, piece)}
            n = np.array((*nt(face)[0], 0)) @ R
            for way, light in ((1, (150, 96)), (-1, (124, 88))):
                glass.face(pts.copy(), n * way, PANE, lambda q, known=known: np.array([known[tuple(np.round(c, 3))] for c in q]), light)
# The panes of the entrance.
for x0, x1, z0, z1 in ((-1.10, -DOOR - 0.03, F + 0.22, DOOR_TOP), (DOOR + 0.03, 1.10, F + 0.22, DOOR_TOP), (-1.10, 1.10, DOOR_TOP + 0.09, LOW_HEAD - 0.05)):
    pts = np.array([(x0, -SCREEN, z0), (x1, -SCREEN, z0), (x1, -SCREEN, z1), (x0, -SCREEN, z1)]) @ R
    for way in (1, -1):
        glass.face(pts.copy(), np.array((0, way, 0)) @ R, flat.GLASS, lambda q: np.zeros((len(q), 2)), (190, 140))

# ------------------------------------------------------------------------------------------------------------- the visitor centre

ex = flat.Model(p)
MX, MY, TOP = 0.0, 0.2, F + 0.76           # the middle of the model of the dam and the top of its table
HW, HD = 1.3, 1.0
SX, SY, SZ = 1.58, 1.6, 1.4                # from the coordinates below to the model


def mp(x, y, z):
    """A point of the model: x towards the lake, y from the cut face away from the door, z above the table."""
    return (MX + x * SX, MY - HD + 0.02 + y * SY, TOP + z * SZ)


# the table
block(ex, (MX, MY), 0, HW - 0.12, HD - 0.12, F, F + 0.68, 'darkwood', solid=True, skip='zZ')
block(ex, (MX, MY), 0, HW + 0.02, HD + 0.02, F + 0.68, TOP, 'wood', solid=True)
card(ex, (MX, MY - HD - 0.023, F + 0.72), -90, 0.62, 0.078, 'model')

LEVEL = lambda z: 0.45 * (z + 54) / 113          # heights of the game on the model
CREST, LAKE, RIVER = LEVEL(59), LEVEL(40.6), LEVEL(0)
YS = [0.0, 0.18, 0.36, 0.54, 0.72, 0.90, 1.06]
bend_x = lambda y: -0.50 * (y / 1.1) ** 2 + 0.10
PROFILE = ((0.05, CREST), (0.075, 0.02), (-0.25, 0.02), (-0.05, CREST))      # up face top and bottom, down face bottom and top
for y0, y1 in zip(YS, YS[1:]):
    a, b = bend_x(y0), bend_x(y1)
    for (x0, z0), (x1, z1), facing, colour in ((PROFILE[0], PROFILE[1], (1, 0, 0.05), 'conc'), (PROFILE[2], PROFILE[3], (-1, 0, 0.5), 'conc'),
                                               (PROFILE[3], PROFILE[0], (0, 0, 1), 'road')):
        poly(ex, [mp(a + x0, y0, z0), mp(a + x1, y0, z1), mp(b + x1, y1, z1), mp(b + x0, y1, z0)], facing, colour)
    # the lake and the river, with their beds in the cut
    for x_far, level, colour, ix in ((0.80, LAKE, 'water', 0), (-0.80, RIVER, 'river', 3)):
        face_x = lambda y, k: bend_x(y) + (0.05 + 0.025 * (CREST - level) / CREST if ix == 0 else -0.05 - 0.20 * (CREST - level) / CREST)
        poly(ex, [mp(face_x(y0, 0), y0, level), mp(x_far, y0, level), mp(x_far, y1, level), mp(face_x(y1, 0), y1, level)], (0, 0, 1), colour)
# the cut face of the dam, the water and the rock below them
skin(ex, [mp(bend_x(0) + x, 0, z) for x, z in PROFILE], (0, -1, 0), BLOCKS, 5.0)
base = bend_x(0)
for x0, x1, level, colour in ((base + 0.06, 0.80, LAKE, 'water'), (-0.80, base - 0.13, RIVER, 'river')):
    inner0 = base + 0.075 if colour == 'water' else base - 0.25
    inner1 = base + 0.05 + 0.025 * (CREST - level) / CREST if colour == 'water' else base - 0.05 - 0.20 * (CREST - level) / CREST
    far = 0.80 if colour == 'water' else -0.80
    poly(ex, [mp(inner0, 0, 0.02), mp(far, 0, 0.02), mp(far, 0, level), mp(inner1, 0, level)], (0, -1, 0), colour)
for k, (z0, z1, colour) in enumerate(((0.0, 0.02, 'rockdark'),)):
    skin(ex, [mp(-0.80, 0, z0), mp(0.80, 0, z0), mp(0.80, 0, z1), mp(-0.80, 0, z1)], (0, -1, 0), ROCK)
for x in (-0.80, 0.80):
    level = LAKE if x > 0 else RIVER
    skin(ex, [mp(x, 0, 0), mp(x, YS[-1], 0), mp(x, YS[-1], level), mp(x, 0, level)], (x, 0, 0), ROCK)
# the canyon wall behind
ridge = [(-0.80, 0.29), (-0.55, 0.44), (-0.30, 0.40), (-0.05, 0.50), (0.20, 0.47), (0.45, 0.53), (0.80, 0.42)]
for (x0, z0), (x1, z1) in zip(ridge, ridge[1:]):
    skin(ex, [mp(x0, 1.06, 0), mp(x1, 1.06, 0), mp(x1, 1.10, z1), mp(x0, 1.10, z0)], (0, -1, 0.1), ROCK)
    poly(ex, [mp(x0, 1.10, z0), mp(x1, 1.10, z1), mp(x1, 1.22, z1 - 0.03), mp(x0, 1.22, z0 - 0.03)], (0, 0, 1), 'sand')
    skin(ex, [mp(x0, 1.22, 0), mp(x1, 1.22, 0), mp(x1, 1.22, z1 - 0.03), mp(x0, 1.22, z0 - 0.03)], (0, 1, 0), ROCK)
for x, z in ((-0.80, 0.30), (0.80, 0.44)):
    skin(ex, [mp(x, 1.06, 0), mp(x, 1.22, 0), mp(x, 1.22, z - 0.03), mp(x, 1.10, z)], (x, 0, 0), ROCK)
# towers on the crest and in the lake, with their footbridge
for y in (0.30, 0.66):
    block(ex, mp(bend_x(y) - 0.045, y, 0)[:2], 0, 0.034, 0.034, TOP + (CREST - 0.08) * SZ, TOP + (CREST + 0.075) * SZ, 'cutface', skip='z')
for y in (0.34, 0.70):
    x = bend_x(y) + 0.27
    prism(ex, mp(x, y, 0)[:2], 0.07, TOP + (LAKE - 0.02) * SZ, TOP + CREST * SZ, 'conc', top=True)
    prism(ex, mp(x, y, 0)[:2], 0.05, TOP + CREST * SZ, TOP + (CREST + 0.075) * SZ, 'cutface')
    prism(ex, mp(x, y, 0)[:2], 0.016, TOP + (CREST + 0.075) * SZ, TOP + (CREST + 0.10) * SZ, 'brass', sides=4)
    poly(ex, [mp(bend_x(y) + 0.05, y - 0.012, CREST), mp(x - 0.03, y - 0.012, CREST), mp(x - 0.03, y + 0.012, CREST), mp(bend_x(y) + 0.05, y + 0.012, CREST)],
         (0, 0, 1), 'cutface', both=True)
# the power house at the foot, along the canyon wall
ph = bend_x(0.95) - 0.37
block(ex, mp(ph, 0.99, 0)[:2], 0, 0.34, 0.11, TOP + (RIVER - 0.01) * SZ, TOP + (RIVER + 0.09) * SZ, 'cutface', skip='z')
block(ex, mp(ph, 0.99, 0)[:2], 0, 0.32, 0.095, TOP + (RIVER + 0.09) * SZ, TOP + (RIVER + 0.105) * SZ, 'road', skip='z')
for k in range(7):
    block(ex, mp(ph - 0.18 + 0.06 * k, 0.99 - 0.072, 0)[:2], 90, 0.002, 0.018, TOP + (RIVER + 0.02) * SZ, TOP + (RIVER + 0.07) * SZ, 'black', skip='dz')
# in the cut: the pipe from the intake to a turbine, and two galleries


def on_cut(a, b, w, colour):
    a, b = np.array(a), np.array(b)
    d_ = b - a
    side = np.array((-d_[1], d_[0])) / np.linalg.norm(d_) * w / 2
    poly(ex, [mp(q[0], -0.002, q[1]) for q in (a - side, b - side, b + side, a + side)], (0, -1, 0), colour)


c = base
on_cut((c + 0.34, LAKE - 0.04), (c + 0.34, 0.20), 0.030, 'road')
on_cut((c + 0.345, 0.21), (c - 0.04, 0.18), 0.030, 'road')
on_cut((c - 0.04, 0.185), (c - 0.19, RIVER - 0.04), 0.030, 'road')
prism(ex, mp(c - 0.215, 0.015, 0)[:2], 0.045, TOP + (RIVER - 0.075) * SZ, TOP + (RIVER - 0.015) * SZ, 'red')
block(ex, mp(c - 0.22, 0.04, 0)[:2], 0, 0.09, 0.06, TOP + RIVER * SZ, TOP + (RIVER + 0.075) * SZ, 'cutface', skip='z')
for z in (0.09, CREST - 0.07):
    on_cut((c - 0.01, z), (c + 0.025, z), 0.022, 'black')
# a flag in the lake: where the water is today
x = 0.56
block(ex, mp(x, 0.05, 0)[:2], 0, 0.005, 0.005, TOP + LAKE * SZ, TOP + (LAKE + 0.10) * SZ, 'brass', skip='z')
card(ex, mp(x, 0.044, LAKE + 0.085), -90, 0.16, 0.055, 'today', back='cream')
solid_box(ex, (MX, MY), 0, HW - 0.04, HD - 0.04, TOP, TOP + 0.62)
# small labels on brass pins
for name, x, y, z in (('t_dam', bend_x(0.54), 0.54, CREST), ('t_towers', bend_x(0.34) + 0.30, 0.20, CREST + 0.07), ('t_power', ph, 0.82, RIVER + 0.11),
                      ('t_turbine', base - 0.30, 0.02, RIVER), ('t_river', -0.62, 0.45, RIVER), ('t_lake', 0.60, 0.70, LAKE)):
    q = mp(x, y, z)
    block(ex, q[:2], 0, 0.003, 0.003, q[2], q[2] + 0.09, 'brass', skip='z')
    card(ex, (q[0], q[1] - 0.006, q[2] + 0.125), -90, 0.32, 0.08, name, MORE, PAPERS2, back='cream')
# two towers of the power line on the rock
for x, y in ((-0.55, 1.15), (0.45, 1.19)):
    q = mp(x, y, CREST)
    for dx in (-0.035, 0.035):
        block(ex, (q[0] + dx * 0.6, q[1]), 0, 0.003, 0.003, q[2] - 0.05, q[2] + 0.14, 'slate', skip='zZ')
    for z_, half in ((0.05, 0.025), (0.11, 0.05), (0.14, 0.04)):
        block(ex, q[:2], 0, 0.004, half, q[2] + z_, q[2] + z_ + 0.005, 'slate')
# a brass rail with a red rope all around
RX, RY = HW + 0.45, HD + 0.45
posts = [(MX + x * RX, MY + y * RY) for x, y in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))]
for q0, q1 in zip(posts, posts[1:] + posts[:1]):
    prism(ex, q0, 0.09, F, F + 0.03, 'brass')
    prism(ex, q0, 0.025, F + 0.03, F + 0.92, 'brass', sides=6)
    prism(ex, q0, 0.045, F + 0.92, F + 0.97, 'brass', sides=6)
    a, b = np.array(q0), np.array(q1)
    along = math.degrees(math.atan2(*(b - a)[::-1]))
    # the rope hangs a little between two posts
    for (u0, z0), (u1, z1) in (((0.0, 0.89), (0.3, 0.80)), ((0.3, 0.80), (0.7, 0.80)), ((0.7, 0.80), (1.0, 0.89))):
        q = [a + (b - a) * u0, a + (b - a) * u1]
        n = nt(along)[1]
        poly(ex, [(*q[0], F + z0 - 0.025), (*q[1], F + z1 - 0.025), (*q[1], F + z1 + 0.025), (*q[0], F + z0 + 0.025)], (*n, 0), 'red', both=True)
    solid_box(ex, (a + b) / 2, along, np.linalg.norm(b - a) / 2, 0.03, F, F + 0.95)


# ---- the counter with postcards and the till, with the guide behind it

CF = 18
CC = on(CF, 3.82, 0)
block(ex, CC, CF, 0.24, 1.15, F, F + 0.91, 'wood', solid=True, skip='zZ')
block(ex, CC, CF, 0.29, 1.20, F + 0.91, F + 0.95, 'darkwood', solid=True)
for s in (-0.9, -0.3, 0.3, 0.9):
    block(ex, on(CF, 3.575, s), CF, 0.006, 0.24, F + 0.18, F + 0.78, 'darkwood', skip='Dz')
    block(ex, on(CF, 3.565, s), CF, 0.004, 0.19, F + 0.23, F + 0.73, 'wood', skip='Dz')
card(ex, (*on(CF, 3.556, 0), F + 0.84), CF + 180, 0.44, 0.11, 'cards')
# postcards on the top, and a small stand with two rows of them
for k, (d_, s, which, tilt) in enumerate(((3.74, -0.60, 'card_a', 5), (3.74, -0.40, 'card_b', -7), (3.95, -0.62, 'towers', 12), (3.95, -0.40, 'card_a', -4))):
    lying(ex, (*on(CF, d_, s), F + 0.953 + k * 0.001), CF + 180 + tilt, 0.155, 0.11, which, PHOTO, PICS)
for row, which in enumerate((('card_b', 'card_a', 'done'), ('done', 'card_b', 'card_a'))):
    d_, z = 3.74 - row * 0.09 + 0.06, F + 0.955 + (1 - row) * 0.0 + row * 0.0
    for k, name in enumerate(which):
        card(ex, (*on(CF, 3.70 + row * 0.09, -0.16 + k * 0.17), F + 1.02 + row * 0.11), CF + 180, 0.15, 0.108, name, PHOTO, PICS, back='cream')
    block(ex, on(CF, 3.715 + row * 0.09, 0.01), CF, 0.008, 0.27, F + 0.95, F + 0.966 + row * 0.11, 'brass', skip='z')
# The till is an old brass one of our own. The tills of the game have the name of a restaurant on their screens.
TILL = on(CF, 3.80, 0.52)
block(ex, TILL, CF, 0.17, 0.19, F + 0.95, F + 1.02, 'darkwood', skip='z')
block(ex, on(CF, 3.76, 0.52), CF, 0.11, 0.17, F + 1.02, F + 1.22, 'brass', skip='z')
block(ex, on(CF, 3.75, 0.52), CF, 0.06, 0.15, F + 1.22, F + 1.34, 'brass', skip='z')
block(ex, on(CF, 3.812, 0.52), CF, 0.004, 0.10, F + 1.245, F + 1.315, 'cream', skip='z')
block(ex, on(CF, 3.688, 0.52), CF, 0.004, 0.09, F + 1.245, F + 1.315, 'cream', skip='z')
for row in range(3):
    for k in range(5):
        block(ex, on(CF, 3.895 + row * 0.042, 0.40 + k * 0.06), CF, 0.016, 0.018, F + 1.02, F + 1.115 - row * 0.03, 'black', skip='z')
        block(ex, on(CF, 3.895 + row * 0.042, 0.40 + k * 0.06), CF, 0.018, 0.02, F + 1.115 - row * 0.03, F + 1.128 - row * 0.03, 'cream', skip='z')
block(ex, on(CF, 3.78, 0.73), CF, 0.012, 0.012, F + 1.10, F + 1.13, 'silver')
block(ex, on(CF, 3.78, 0.76), CF, 0.008, 0.008, F + 1.02, F + 1.13, 'silver', skip='z')
# a brass bell and the book of visitors
prism(ex, on(CF, 3.99, 0.16), 0.045, F + 0.95, F + 0.975, 'brass')
prism(ex, on(CF, 3.99, 0.16), 0.020, F + 0.975, F + 0.995, 'brass')

# a low shelf behind the guide, with boxes of postcards, books and tins
for z in (0.42, 0.80):
    block(ex, on(CF, 5.38, 0), CF, 0.17, 0.90, F + z, F + z + 0.035, 'wood')
for s in (-0.90, -0.30, 0.30, 0.90):
    block(ex, on(CF, 5.38, s), CF, 0.17, 0.015, F, F + 0.835, 'darkwood', skip='z')
r = random.Random(8)
for z in (0.455,):
    s_ = -0.82
    while s_ < 0.80:
        w = r.uniform(0.035, 0.09)
        block(ex, on(CF, 5.36, s_ + w), CF, 0.11, w * 0.92, F + z, F + z + r.uniform(0.14, 0.30), r.choice(('cream', 'red', 'green', 'slate', 'brass', 'bronze')), skip='zD')
        s_ += w * 2 + 0.02
for k, s_ in enumerate((-0.6, -0.15, 0.3, 0.7)):
    prism(ex, on(CF, 5.36, s_), 0.07, F + 0.835, F + 0.96 + 0.03 * (k % 2), ('silver', 'green', 'silver', 'red')[k])
solid_box(ex, on(CF, 5.38, 0), CF, 0.18, 0.92, F, F + 0.98)
# the stool of the guide
STOOL = on(CF, 4.82, 0.75)
prism(ex, STOOL, 0.16, F + 0.66, F + 0.72, 'red', sides=10)
prism(ex, STOOL, 0.035, F + 0.02, F + 0.66, 'silver', sides=6)
prism(ex, STOOL, 0.18, F, F + 0.03, 'black', sides=10)
solid_box(ex, STOOL, 0, 0.15, 0.15, F, F + 0.72)
# a turning rack of postcards at the end of the counter
RACK = on(CF, 3.55, 1.65)
prism(ex, RACK, 0.20, F, F + 0.03, 'black', sides=10)
prism(ex, RACK, 0.018, F + 0.03, F + 1.62, 'silver', sides=6)
prism(ex, RACK, 0.06, F + 1.62, F + 1.66, 'brass')
for turn_ in range(0, 360, 60):
    for k, z in enumerate((0.80, 1.00, 1.20, 1.40)):
        n, t = nt(turn_)
        which = ('card_a', 'card_b', 'done', 'towers')[(turn_ // 60 + k) % 4]
        card(ex, (*(RACK + n * 0.14), F + z), turn_, 0.13, 0.10, which, PHOTO, PICS, back='cream')
        block(ex, RACK + n * 0.14, turn_, 0.008, 0.07, F + z - 0.065, F + z - 0.052, 'silver')
solid_box(ex, RACK, 0, 0.19, 0.19, F, F + 1.62)

# ---- an old turbine wheel on a low stand, between the telescope and the stair

TW = np.array((-0.35, 3.85))
prism(ex, TW, 0.82, F, F + 0.14, 'darkwood', sides=12, top=False)
skin(ex, [(TW[0] + 0.82 * math.cos(k * math.tau / 12), TW[1] + 0.82 * math.sin(k * math.tau / 12), F + 0.14) for k in range(12)], (0, 0, 1), BLOCKS, 1.6)
solid_box(ex, TW, 0, 0.72, 0.72, F, F + 1.05)
# a runner: twisted blades between a narrow ring at the top and a wide one at the foot
prism(ex, TW, 0.20, F + 0.14, F + 0.74, 'bronze', sides=12)


def hoop(inner, outer, z0, z1):
    for k in range(16):
        a0, a1 = k * math.tau / 16, (k + 1) * math.tau / 16
        q = lambda r_, a_, z: (TW[0] + r_ * math.cos(a_), TW[1] + r_ * math.sin(a_), z)
        out = (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0)
        poly(ex, [q(outer, a0, z0), q(outer, a1, z0), q(outer, a1, z1), q(outer, a0, z1)], out, 'bronze', both=True)
        poly(ex, [q(inner, a0, z1), q(inner, a1, z1), q(outer, a1, z1), q(outer, a0, z1)], (0, 0, 1), 'brass')


hoop(0.56, 0.66, F + 0.14, F + 0.24)
for a in range(0, 360, 24):
    # each blade leans round the hub on its way up
    rows = [[(*(TW + nt(a + turn_)[0] * r_), F + z) for r_ in (0.19, out)] for turn_, out, z in ((0, 0.62, 0.20), (14, 0.50, 0.45), (38, 0.46, 0.68))]
    for low, high in zip(rows, rows[1:]):
        poly(ex, [low[0], low[1], high[1], high[0]], (*nt(a + 100)[0], 0.3), 'brass', both=True)
hoop(0.20, 0.49, F + 0.68, F + 0.75)
prism(ex, TW, 0.14, F + 0.74, F + 0.86, 'silver')
prism(ex, TW, 0.07, F + 0.86, F + 1.02, 'brass')
# its label, on a post at the side that people come from
block(ex, TW + (0.10, -0.92), 0, 0.015, 0.015, F, F + 0.72, 'brass', skip='z')
card(ex, (*(TW + (0.10, -0.94)), F + 0.79), -90, 0.34, 0.14, 'wheel', back='brass')

# ---- the telescope at the window to the lake

TF = 54
tc = on(TF, 4.55, 0)
prism(ex, tc, 0.17, F, F + 0.05, 'bronze')
prism(ex, tc, 0.045, F + 0.05, F + 1.22, 'bronze', top=False)
block(ex, tc, TF, 0.10, 0.10, F + 0.86, F + 1.08, 'green', solid=True)
block(ex, on(TF, 4.445, 0), TF, 0.006, 0.012, F + 0.99, F + 1.045, 'black', skip='D')
card(ex, (*on(TF, 4.437, 0), F + 0.925), TF + 180, 0.19, 0.072, 'view')
ex.collide(np.array([at(TF, 4.45, -0.12, F), at(TF, 4.45, 0.12, F), at(TF, 4.45, 0.12, F + 1.3), at(TF, 4.45, -0.12, F + 1.3)]) @ R, both=True)
nT, tT = nt(TF)
for (d0, r0, z0), (d1, r1, z1), colour in (((4.20, 0.05, 1.45), (4.34, 0.06, 1.44), 'black'), ((4.34, 0.10, 1.44), (5.00, 0.13, 1.39), 'silver'),
                                           ((5.00, 0.145, 1.39), (5.11, 0.145, 1.382), 'brass')):
    rings = []
    for d_, r_, z in ((d0, r0, z0), (d1, r1, z1)):
        rings.append([(*on(TF, d_, r_ * math.cos(k * math.pi / 4)), F + z + r_ * math.sin(k * math.pi / 4)) for k in range(8)])
    for k in range(8):
        a, b = math.pi / 4 * k + math.pi / 8, None
        poly(ex, [rings[0][k], rings[0][(k + 1) % 8], rings[1][(k + 1) % 8], rings[1][k]], (*(tT * math.cos(a)), math.sin(a)), colour)
    poly(ex, rings[0], (*(-nT), 0), 'black')
    poly(ex, rings[1], (*nT, 0), 'water')
block(ex, on(TF, 4.55, 0), TF, 0.03, 0.03, F + 1.20, F + 1.34, 'bronze')

# ---- the case with the hat and the dinner pail, at the pier beside the door

KA = -36
kc = on(KA, 5.22, 0)
block(ex, kc, KA, 0.24, 0.55, F, F + 0.82, 'darkwood', solid=True, skip='z')
block(ex, kc, KA, 0.22, 0.53, F + 0.821, F + 0.824, 'felt', skip='z')
for d_ in (-0.23, 0.23):
    for s in (-0.54, 0.54):
        block(ex, on(KA, 5.22 + d_, s), KA, 0.008, 0.008, F + 0.82, F + 1.20, 'brass', skip='z')
    block(ex, on(KA, 5.22 + d_, 0), KA, 0.008, 0.548, F + 1.20, F + 1.215, 'brass')
for s in (-0.54, 0.54):
    block(ex, on(KA, 5.22, s), KA, 0.238, 0.008, F + 1.20, F + 1.215, 'brass')
ex.collide(np.array([at(KA, 4.98, -0.55, F + 0.82), at(KA, 4.98, 0.55, F + 0.82), at(KA, 4.98, 0.55, F + 1.2), at(KA, 4.98, -0.55, F + 1.2)]) @ R, both=True)
# the hard hat: a brim and a round crown of boiled canvas
hc = on(KA, 5.20, 0.26)
levels = ((0.150, 0.826), (0.150, 0.838), (0.112, 0.842), (0.104, 0.90), (0.075, 0.945), (0.030, 0.968))
for (r0, z0), (r1, z1) in zip(levels, levels[1:]):
    for k in range(10):
        a, b = k * math.tau / 10, (k + 1) * math.tau / 10
        poly(ex, [(hc[0] + r0 * math.cos(a), hc[1] + r0 * math.sin(a), F + z0), (hc[0] + r0 * math.cos(b), hc[1] + r0 * math.sin(b), F + z0),
                  (hc[0] + r1 * math.cos(b), hc[1] + r1 * math.sin(b), F + z1), (hc[0] + r1 * math.cos(a), hc[1] + r1 * math.sin(a), F + z1)],
             (math.cos((a + b) / 2), math.sin((a + b) / 2), 0.6), 'helmet')
poly(ex, [(hc[0] + 0.03 * math.cos(k * math.tau / 10), hc[1] + 0.03 * math.sin(k * math.tau / 10), F + 0.968) for k in range(10)], (0, 0, 1), 'helmet')
# the dinner pail: black tin with a round lid for the flask, and a wire handle
block(ex, on(KA, 5.22, -0.24), KA, 0.085, 0.15, F + 0.825, F + 0.94, 'tin', skip='z')
dome = [(-0.085, 0.94), (-0.07, 0.98), (-0.035, 1.005), (0.035, 1.005), (0.07, 0.98), (0.085, 0.94)]
for (a0, z0), (a1, z1) in zip(dome, dome[1:]):
    poly(ex, [at(KA, 5.22 + a0, -0.39, F + z0), at(KA, 5.22 + a0, -0.09, F + z0), at(KA, 5.22 + a1, -0.09, F + z1), at(KA, 5.22 + a1, -0.39, F + z1)],
         (*(nt(KA)[0] * (a0 + a1)), 0.1), 'tin')
for s, way in ((-0.39, -1), (-0.09, 1)):
    poly(ex, [at(KA, 5.22 + a, s, F + z) for a, z in dome], (*(nt(KA)[1] * way), 0), 'tin')
for s0, s1, z0, z1 in ((-0.31, -0.29, 1.0, 1.06), (-0.19, -0.17, 1.0, 1.06), (-0.31, -0.17, 1.06, 1.072)):
    block(ex, on(KA, 5.22, (s0 + s1) / 2), KA, 0.006, (s1 - s0) / 2, F + z0, F + z1, 'silver')
card(ex, (*on(KA, 4.975, 0), F + 0.70), KA + 180, 0.40, 0.15, 'helmet')

# ---- two benches for visitors, which look at the model

for BENCH in (np.array((-1.75, -3.05)), np.array((1.75, -3.05))):
    LOOK = math.degrees(math.atan2(MY - BENCH[1], MX - BENCH[0]))
    ahead, left = nt(LOOK)
    for k in range(3):
        block(ex, BENCH + ahead * (0.14 - 0.15 * k), LOOK, 0.062, 0.72, F + 0.42, F + 0.46, 'wood')
    for k in range(2):
        block(ex, BENCH - ahead * (0.25 + 0.035 * k), LOOK, 0.018, 0.72, F + 0.58 + 0.17 * k, F + 0.70 + 0.17 * k, 'wood')
    for side in (-0.62, 0.62):
        end = BENCH + left * side
        block(ex, end + ahead * 0.16, LOOK, 0.025, 0.03, F, F + 0.42, 'black', skip='zZ')
        block(ex, end - ahead * 0.20, LOOK, 0.025, 0.03, F, F + 0.42, 'black', skip='zZ')
        block(ex, end - ahead * 0.27, LOOK, 0.02, 0.03, F + 0.42, F + 0.88, 'black', skip='z')
        block(ex, end - ahead * 0.02, LOOK, 0.21, 0.025, F + 0.38, F + 0.42, 'black')
    solid_box(ex, BENCH - ahead * 0.05, LOOK, 0.26, 0.72, F, F + 0.46)
    solid_box(ex, BENCH - ahead * 0.28, LOOK, 0.05, 0.72, F + 0.46, F + 0.88)

# ---- in the floor: a compass of two stones, and a red runner from the door to the counter

ROSE = np.array((0.0, -2.75))


def ring(centre, radius, a):
    return (centre[0] + radius * math.cos(math.radians(a)), centre[1] + radius * math.sin(math.radians(a)))


for a in range(0, 360, 15):
    skin(ex, [(*ring(ROSE, r_, a_), F + 0.004) for r_, a_ in ((0.88, a), (0.98, a), (0.98, a + 15), (0.88, a + 15))], (0, 0, 1), BLOCKS, 4.0)
for a in range(0, 360, 45):
    long = 0.92 if a % 90 == 0 else 0.60
    z = F + (0.008 if a % 90 == 0 else 0.006)
    for side, texture in ((1, BLOCKS), (-1, RUNNER)):
        skin(ex, [(*ROSE, z), (*ring(ROSE, long, a), z), (*ring(ROSE, 0.17, a + side * 45), z)], (0, 0, 1), texture, 2.0)
poly_ = lambda rows, z: [(*q, z) for q in rows]
for way in (((0.0, -5.55), (0.0, -3.73)), ((0.95, -2.47), (2.35, -1.45), (2.85, 0.35))):
    pts = [np.array(q) for q in way]
    ways = [(b - a) / np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])]
    left = [np.array((-d_[1], d_[0])) for d_ in ways]
    # at a bend both pieces end on the line that halves the angle
    miter = [left[0], *((a + b) / (1 + a @ b) for a, b in zip(left, left[1:])), left[-1]]
    for (a, ma), (b, mb) in zip(zip(pts, miter), zip(pts[1:], miter[1:])):
        skin(ex, poly_((a - ma * 0.42, b - mb * 0.42, b + mb * 0.42, a + ma * 0.42), F + 0.003), (0, 0, 1), RUNNER, 1.0)
        for side in (1, -1):
            poly(ex, poly_((a + ma * side * 0.42, b + mb * side * 0.42, b + mb * side * 0.36, a + ma * side * 0.36), F + 0.005), (0, 0, 1), 'brass')

# ---- show cases in the corners between the windows

glass_faces = []


def case(angle, text, d_=5.36):
    """A low cabinet with a glass top, its back to the corner. Returns a point in it: s to the left, z above its floor."""
    c = on(angle, d_, 0)
    block(ex, c, angle, 0.22, 0.52, F, F + 0.80, 'darkwood', solid=True, skip='z')
    block(ex, c, angle, 0.20, 0.50, F + 0.801, F + 0.804, 'felt', skip='z')
    for a_ in (-0.21, 0.21):
        for s_ in (-0.51, 0.51):
            block(ex, on(angle, d_ + a_, s_), angle, 0.008, 0.008, F + 0.80, F + 1.24, 'brass', skip='z')
        block(ex, on(angle, d_ + a_, 0), angle, 0.008, 0.518, F + 1.24, F + 1.255, 'brass')
    for s_ in (-0.51, 0.51):
        block(ex, on(angle, d_, s_), angle, 0.218, 0.008, F + 1.24, F + 1.255, 'brass')
    solid_box(ex, c, angle, 0.22, 0.52, F + 0.80, F + 1.25)
    glass_faces.append(([at(angle, d_ - 0.215, -0.51, F + 0.81), at(angle, d_ - 0.215, 0.51, F + 0.81), at(angle, d_ - 0.215, 0.51, F + 1.24),
                         at(angle, d_ - 0.215, -0.51, F + 1.24)], angle))
    card(ex, (*on(angle, d_ - 0.225, 0), F + 0.66), angle + 180, 0.44, 0.11, text, MORE, PAPERS2)
    return lambda s_, z=0.0, deeper=0.0: (on(angle, d_ + deeper, s_), F + 0.804 + z)


# the tools of the crews: a hammer, a wrench, a pick, a chisel
at_case = case(0, 'l_tools')
for s_, colour, head, grip in ((-0.34, 'wood', 'slate', 0.05), (-0.14, 'silver', 'silver', 0.035), (0.10, 'wood', 'bronze', 0.11), (0.32, 'slate', 'silver', 0.0)):
    q, z = at_case(s_)
    block(ex, q, 0, 0.14, 0.016, z, z + 0.028, colour, skip='z')
    if grip:
        block(ex, q + nt(0)[0] * 0.14, 0, 0.028, grip, z, z + 0.05, head, skip='z')
q, z = at_case(0.32, deeper=-0.11)
block(ex, q, 0, 0.05, 0.028, z, z + 0.035, 'red', skip='z')
# a core of concrete, on two wooden feet, with the stones in it
at_case = case(36, 'l_core')
for s_ in (-0.24, 0.24):
    q, z = at_case(s_)
    block(ex, q, 36, 0.07, 0.03, z, z + 0.05, 'wood', skip='z')
q, z = at_case(0.0)
n_, t_ = nt(36)
for k in range(10):
    a0, a1 = k * math.tau / 10, (k + 1) * math.tau / 10
    ring0 = [(*(q + t_ * s_ + n_ * 0.09 * math.cos(a_)), z + 0.14 + 0.09 * math.sin(a_)) for s_, a_ in ((-0.38, a0), (0.38, a0), (0.38, a1), (-0.38, a1))]
    skin(ex, ring0, (*(n_ * math.cos((a0 + a1) / 2)), math.sin((a0 + a1) / 2)), BLOCKS, 7.0)
for s_, way in ((-0.38, -1), (0.38, 1)):
    skin(ex, [(*(q + t_ * s_ + n_ * 0.09 * math.cos(k * math.tau / 10)), z + 0.14 + 0.09 * math.sin(k * math.tau / 10)) for k in range(10)], (*(t_ * way), 0), ROCK, 6.0)
# a short piece of the great cable, cut to show its wires
at_case = case(72, 'l_cable')
q, z = at_case(0.0)
n_, t_ = nt(72)


def disc(centre, z_, radius, out, colour, sides=10):
    poly(ex, [(*(centre + t_ * radius * math.cos(k * math.tau / sides)), z_ + radius * math.sin(k * math.tau / sides)) for k in range(sides)], (*out, 0), colour)


for k in range(10):
    a0, a1 = k * math.tau / 10, (k + 1) * math.tau / 10
    poly(ex, [(*(q + t_ * 0.14 * math.cos(a_) + n_ * d__), z + 0.15 + 0.14 * math.sin(a_)) for d__, a_ in ((-0.05, a0), (0.12, a0), (0.12, a1), (-0.05, a1))],
         (*(t_ * math.cos((a0 + a1) / 2)), math.sin((a0 + a1) / 2)), 'slate')
disc(q - n_ * 0.05, z + 0.15, 0.14, -n_, 'bronze')
for k in range(7):
    a = k * math.tau / 6
    off = 0.0 if k == 6 else 0.086
    disc(q - n_ * 0.053 + t_ * off * math.cos(a), z + 0.15 + off * math.sin(a), 0.038, -n_, 'silver', 8)
    disc(q - n_ * 0.056 + t_ * off * math.cos(a), z + 0.15 + off * math.sin(a), 0.012, -n_, 'black', 6)


def fish(angle, d_, z):
    """A striped bass on a board, on the wall above a case: the head to the left, a dark green back and a pale belly."""
    n_, t_ = nt(angle)
    block(ex, on(angle, d_ + 0.03, 0), angle, 0.015, 0.52, z - 0.23, z + 0.23, 'darkwood', skip='Dz')

    def flat_(rows, depth, colour):
        poly(ex, [(*(on(angle, d_ - depth, 0) + t_ * s_), z + h_) for s_, h_ in rows], (*-n_, 0), colour)

    back = [(0.42, 0.0), (0.33, 0.07), (0.18, 0.125), (-0.02, 0.135), (-0.20, 0.08), (-0.30, 0.03)]
    belly = [(-0.30, -0.03), (-0.18, -0.085), (0.02, -0.12), (0.20, -0.10), (0.34, -0.055), (0.42, -0.012)]
    flat_(back + [(-0.30, 0.0), (0.42, -0.012)], 0.0, 'green')
    flat_([(0.42, -0.012), (-0.30, 0.0)] + belly, 0.001, 'silver')
    flat_([(-0.29, 0.03), (-0.44, 0.13), (-0.40, 0.0), (-0.44, -0.12), (-0.29, -0.03)], 0.0, 'slate')      # tail
    flat_([(0.10, 0.133), (0.02, 0.20), (-0.08, 0.19), (-0.14, 0.11)], 0.0, 'slate')                        # fin on the back
    flat_([(0.02, -0.12), (-0.04, -0.175), (-0.12, -0.10)], 0.0, 'slate')                                   # fin below
    flat_([(0.20, -0.02), (0.08, -0.075), (0.11, -0.015)], 0.004, 'bronze')                                 # fin at the side
    for k, h_ in enumerate((0.07, 0.035, 0.0)):
        flat_([(0.20, h_ + 0.006), (-0.24 + 0.04 * k, h_ * 0.3 + 0.006), (-0.24 + 0.04 * k, h_ * 0.3 - 0.004), (0.20, h_ - 0.006)], 0.003, 'black')
    flat_([(0.25, 0.10), (0.262, 0.10), (0.235, -0.085), (0.222, -0.08)], 0.005, 'slate')                   # gill
    flat_([(0.42, -0.012), (0.34, -0.022), (0.34, -0.030), (0.415, -0.020)], 0.006, 'black')                # mouth
    for radius, depth, colour in ((0.024, 0.005, 'cream'), (0.012, 0.007, 'black')):
        flat_([(0.33 + radius * math.cos(k * math.pi / 4), 0.022 + radius * math.sin(k * math.pi / 4)) for k in range(8)], depth, colour)


fish(36, 5.50, F + 1.85)
card(ex, (*on(36, 5.50, 0), F + 1.54), 36 + 180, 0.44, 0.11, 'l_fish', MORE, PAPERS2, back='cream')
# the helmet of a diver, on its own block
DIVER = on(108, 5.22, 0)
block(ex, DIVER, 108, 0.28, 0.32, F, F + 0.78, 'darkwood', solid=True, skip='z')
prism(ex, DIVER, 0.26, F + 0.78, F + 0.86, 'brass', sides=12)
levels_ = ((0.20, 0.86), (0.17, 0.92), (0.20, 1.00), (0.20, 1.12), (0.15, 1.21), (0.06, 1.26))
for (r0, z0), (r1, z1) in zip(levels_, levels_[1:]):
    for k in range(12):
        a, b = k * 30, (k + 1) * 30
        poly(ex, [(*ring(DIVER, r0, a), F + z0), (*ring(DIVER, r0, b), F + z0), (*ring(DIVER, r1, b), F + z1), (*ring(DIVER, r1, a), F + z1)],
             (*nt(a + 15)[0], 0.3), 'bronze' if z0 < 0.9 else 'brass')
poly(ex, [(*ring(DIVER, 0.06, k * 30), F + 1.26) for k in range(12)], (0, 0, 1), 'brass')
for turn_, size in ((108 + 180, 0.085), (108 + 90, 0.055), (108 - 90, 0.055)):
    n_, t_ = nt(turn_)
    for radius, out, colour in ((size + 0.025, 0.205, 'bronze'), (size, 0.210, 'black')):
        poly(ex, [(*(DIVER + n_ * out + t_ * radius * math.cos(k * math.tau / 10)), F + 1.07 + radius * math.sin(k * math.tau / 10)) for k in range(10)], (*n_, 0), colour)
    for s_ in (-0.3, 0.3):
        block(ex, DIVER + n_ * 0.215 + t_ * s_ * size, turn_, 0.004, 0.005, F + 1.07 - size, F + 1.07 + size, 'brass', skip='d')
card(ex, (*on(108, 4.93, 0), F + 0.62), 108 + 180, 0.44, 0.11, 'l_diver', MORE, PAPERS2)

solid_box(ex, DIVER, 108, 0.24, 0.24, F + 0.78, F + 1.28)

# ---- the coats of the boat trips, which have hung here since the last boat

n_, t_ = nt(216)
for s_ in (-0.72, 0.72):
    block(ex, on(216, 5.18, s_), 216, 0.025, 0.025, F, F + 1.72, 'bronze', skip='z')
    block(ex, on(216, 5.18, s_), 216, 0.24, 0.03, F, F + 0.04, 'bronze', skip='z')
block(ex, on(216, 5.18, 0), 216, 0.018, 0.74, F + 1.66, F + 1.70, 'bronze')
for k, (s_, colour) in enumerate(((-0.52, 'yellow'), (-0.20, 'yellow'), (0.14, 'red'), (0.48, 'yellow'))):
    low = 0.62 + 0.06 * (k % 2)
    for d__, half, z0, z1 in ((5.18, 0.13, low, 1.40), (5.18, 0.16, 1.40, 1.55)):
        block(ex, on(216, d__, s_), 216, 0.06, half, F + z0, F + z1, colour)
    block(ex, on(216, 5.18, s_), 216, 0.012, 0.012, F + 1.55, F + 1.66, 'black', skip='zZ')
    block(ex, on(216, 5.115, s_), 216, 0.004, 0.006, F + low + 0.03, F + 1.53, 'black', skip='D')
    block(ex, on(216, 5.115, s_), 216, 0.012, 0.07, F + 1.50, F + 1.60, 'slate')
    for side in (-0.185, 0.185):
        block(ex, on(216, 5.18, s_ + side * 0.85), 216, 0.035, 0.028, F + low + 0.20, F + 1.45, colour)
block(ex, on(216, 5.16, 0), 216, 0.012, 0.50, F + 1.74, F + 2.02, 'darkwood')
card(ex, (*on(216, 5.145, 0), F + 1.88), 216 + 180, 0.96, 0.24, 'boats', MORE, PAPERS2, back='darkwood')
for k in range(12):
    a0, a1 = k * math.tau / 12, (k + 1) * math.tau / 12
    n_, t_ = nt(216)
    poly(ex, [(*(on(216, 5.11, 0.73) + t_ * r_ * math.cos(a_)), F + 1.02 + r_ * math.sin(a_)) for r_, a_ in ((0.20, a0), (0.20, a1), (0.12, a1), (0.12, a0))],
         (*-n_, 0), 'red' if k // 3 % 2 else 'white', both=True)
block(ex, on(216, 5.12, 0.73), 216, 0.005, 0.012, F + 1.19, F + 1.68, 'darkwood', skip='zZ')       # the strap of the life ring
for s_ in (-0.4, 0.4):
    block(ex, on(216, 5.18, s_), 216, 0.008, 0.008, F + 1.70, F + 1.75, 'bronze', skip='zZ')
solid_box(ex, on(216, 5.18, 0), 216, 0.16, 0.76, F, F + 1.72)

# ---- beside the door: a coat stand, an umbrella stand, a stand of brochures, a drinking fountain

COATS = np.array((-2.35, -4.70))
prism(ex, COATS, 0.17, F, F + 0.04, 'darkwood', sides=10)
prism(ex, COATS, 0.025, F + 0.04, F + 1.82, 'darkwood', sides=6)
prism(ex, COATS, 0.045, F + 1.82, F + 1.88, 'darkwood', sides=6)
for a in (0, 90, 180, 270):
    block(ex, COATS + nt(a)[0] * 0.09, a, 0.09, 0.012, F + 1.68, F + 1.70, 'darkwood')
block(ex, COATS + (0.13, 0.0), 0, 0.05, 0.17, F + 0.95, F + 1.66, 'slate')
prism(ex, COATS + (-0.14, 0.0), 0.11, F + 1.70, F + 1.715, 'bronze', sides=10)
prism(ex, COATS + (-0.14, 0.0), 0.06, F + 1.715, F + 1.79, 'bronze', sides=10)
solid_box(ex, COATS, 0, 0.18, 0.18, F, F + 1.85)
UMBRELLAS = np.array((-2.90, -4.42))
prism(ex, UMBRELLAS, 0.14, F, F + 0.55, 'brass', sides=10)
poly(ex, [(*ring(UMBRELLAS, 0.13, k * 36), F + 0.552) for k in range(10)], (0, 0, 1), 'black')
for (dx, dy), colour in (((0.05, 0.02), 'black'), ((-0.04, -0.04), 'green')):
    q = UMBRELLAS + (dx, dy)
    prism(ex, q, 0.028, F + 0.55, F + 0.92, colour, sides=6)
    block(ex, q + (0.025, 0.0), 0, 0.035, 0.008, F + 0.92, F + 0.945, 'wood')
solid_box(ex, UMBRELLAS, 0, 0.14, 0.14, F, F + 0.9)
LEAFLETS = on(234, 5.25, -0.55)
n_, t_ = nt(234)
block(ex, LEAFLETS, 234, 0.05, 0.30, F, F + 1.30, 'wood', skip='z')
for row, z in enumerate((0.62, 0.86, 1.10)):
    block(ex, LEAFLETS - n_ * 0.075, 234, 0.025, 0.29, F + z - 0.10, F + z - 0.07, 'darkwood')
    for k, s_ in enumerate((-0.19, 0.0, 0.19)):
        card(ex, (*(LEAFLETS - n_ * 0.058 + t_ * s_), F + z + 0.01), 54, 0.15, 0.17 if (row + k) % 4 else 0.12, 'brochure', MORE, PAPERS2)
solid_box(ex, LEAFLETS - n_ * 0.04, 234, 0.09, 0.30, F, F + 1.30)
WATER = on(-54, 5.30, -0.55)
n_, t_ = nt(-54)
prism(ex, WATER, 0.09, F, F + 0.82, 'silver', sides=10)
prism(ex, WATER, 0.21, F + 0.82, F + 0.90, 'white', sides=12)
poly(ex, [(*ring(WATER, 0.19, k * 30), F + 0.902) for k in range(12)], (0, 0, 1), 'water')
block(ex, WATER + n_ * 0.15, -54, 0.015, 0.015, F + 0.90, F + 1.02, 'silver', skip='z')
block(ex, WATER + n_ * 0.11, -54, 0.045, 0.012, F + 1.0, F + 1.02, 'silver')
solid_box(ex, WATER, 0, 0.2, 0.2, F, F + 0.95)

# ---- hanging from the ceiling: the banner of the opening, a flag of the state, a bucket of the cableway

for way in (-90, 90):
    card(ex, (0.0, 1.9 + (0.001 if way > 0 else -0.001), F + 2.62), way, 2.30, 0.43, 'banner', MORE, PAPERS2, light=(200, 165))
for x in (-1.17, 1.17):
    block(ex, (x, 1.9), 0, 0.018, 0.018, F + 2.38, F + 2.86, 'brass')
    block(ex, (x, 1.9), 0, 0.005, 0.005, F + 2.86, C1, 'black', skip='zZ')
for way, off in ((CF + 180, -0.006), (CF, 0.006)):
    card(ex, (*on(CF, 4.85 + off / 6, 0), F + 2.62), way, 1.0, 0.62, 'flag', MORE, PAPERS2, light=(200, 165))
block(ex, on(CF, 4.85, 0), CF, 0.016, 0.54, F + 2.93, F + 2.955, 'brass')
for s_ in (-0.5, 0.5):
    block(ex, on(CF, 4.85, s_), CF, 0.005, 0.005, F + 2.955, C1, 'black', skip='zZ')
BUCKET = np.array((-2.05, 1.55))
block(ex, BUCKET, 40, 0.90, 0.008, C1 - 0.12, C1 - 0.10, 'black')
for d__ in (-0.85, 0.85):
    block(ex, BUCKET + nt(40)[0] * d__, 40, 0.008, 0.008, C1 - 0.10, C1, 'black', skip='zZ')
block(ex, BUCKET, 40, 0.13, 0.04, C1 - 0.20, C1 - 0.09, 'red')
for d__ in (-0.08, 0.08):
    block(ex, BUCKET + nt(40)[0] * d__, 40, 0.035, 0.05, C1 - 0.11, C1 - 0.07, 'black')
block(ex, BUCKET, 40, 0.004, 0.004, F + 2.62, C1 - 0.17, 'black', skip='zZ')
for side in (-0.12, 0.12):
    block(ex, BUCKET + nt(40)[0] * side, 40, 0.005, 0.005, F + 2.44, F + 2.62, 'silver', skip='zZ')
block(ex, BUCKET, 40, 0.13, 0.006, F + 2.61, F + 2.625, 'silver')
prism(ex, BUCKET, 0.15, F + 2.18, F + 2.24, 'brass', sides=10)
underside(ex, BUCKET, 0.15, F + 2.18, 'brass', 10)
prism(ex, BUCKET, 0.20, F + 2.24, F + 2.46, 'bronze', sides=10)
underside(ex, BUCKET, 0.20, F + 2.24, 'bronze', 10)
prism(ex, BUCKET, 0.215, F + 2.43, F + 2.47, 'brass', sides=10, top=False)
poly(ex, [(*ring(BUCKET, 0.19, k * 36), F + 2.472) for k in range(10)], (0, 0, 1), 'conc')

# ---- on the walls: the photographs, the names, the board


def pier(face, side, d=RI - 0.018):
    """The middle of the half pier beside a window: side -1 to the right of someone who looks at the face."""
    return on(face, d, side * (H - 0.37))


def framed(m, face, side, z, width, height, name, table=None, texture=None, border=0.025):
    q = pier(face, side)
    block(m, pier(face, side, RI - 0.008), face, 0.008, width / 2 + border, z - height / 2 - border, z + height / 2 + border, 'darkwood', skip='Dz')
    card(m, (*pier(face, side, RI - 0.019), z), face + 180, width, height, name, table, texture)


for k, (face, side, which) in enumerate(((126, -1, 'canyon'), (90, 1, 'pour'), (-126, 1, 'towers'), (90, -1, 'done'))):
    framed(ex, face, side, F + 1.62, 0.60, 0.45, which, PHOTO, PICS)
    card(ex, (*pier(face, side, RI - 0.012), F + 1.27), face + 180, 0.44, 0.11, 'cap%d' % k)
framed(ex, -54, -1, F + 1.55, 0.52, 0.39, 'visitors')
# The wall of names, on the side of the stair.
block(ex, on(STAIR, D0 - 0.012, 1.02), STAIR, 0.012, 0.93, F + 0.30, F + 1.50, 'brass', solid=True, skip='Dz')
card(ex, (*on(STAIR, D0 - 0.026, 1.02), F + 0.90), STAIR + 180, 1.82, 1.14, 'names')

for pane_, angle in glass_faces:
    for way in (1, -1):
        glass.face(np.array(pane_) @ R, np.array((*(way * nt(angle)[0]), 0)) @ R, flat.GLASS, lambda q: np.zeros((len(q), 2)), (196, 150))
glass_case = [at(KA, 4.99, -0.54, F + 0.83), at(KA, 4.99, 0.54, F + 0.83), at(KA, 4.99, 0.54, F + 1.2), at(KA, 4.99, -0.54, F + 1.2)]
for way in (1, -1):
    glass.face(np.array(glass_case) @ R, np.array((*(way * nt(KA)[0]), 0)) @ R, flat.GLASS, lambda q: np.zeros((len(q), 2)), (196, 150))

# the outside: the name over the door, and the hours beside it
signs = flat.Model(p)
front = pane_d(-90) + 0.035
card(signs, (0, -front - 0.05, F + 3.33), -90, 2.15, 0.34, 'sign', light=(200, 120))
block(signs, (0, -front - 0.02), -90, 0.028, 1.10, F + 3.15, F + 3.51, 'bronze', skip='zd')
card(signs, (0.80, -SCREEN - 0.012, F + 1.45), -90, 0.22, 0.28, 'hours', light=(200, 120), back='cream')
sign_model = signs.make('ar_sdam_sign')
sign_model.outside = True

# ------------------------------------------------------------------------------------------------------------- the control room

ctl = flat.Model(p)
# The switchboard: three panels of black slate in green iron frames, turned towards the desk, with dials and knife switches.


def panel(centre, face, half):
    """One panel of the switchboard. face: the direction that its front faces. Returns a point s to the left and z above the floor."""
    c = np.asarray(centre, float)
    block(ctl, c, face, 0.09, half, U + 0.12, U + 2.15, 'slate', solid=True)
    for s_ in (-half, half):
        block(ctl, c + nt(face)[1] * s_, face, 0.11, 0.035, U, U + 2.22, 'green', solid=True, skip='z')
    block(ctl, c, face, 0.11, half, U + 2.15, U + 2.22, 'green', skip='Ss')
    block(ctl, c, face, 0.06, half, U, U + 0.12, 'green', solid=True, skip='zSs')
    solid_box(ctl, c + nt(face)[0] * 0.17, face, 0.08, half - 0.06, U + 0.55, U + 1.1)
    return lambda s_, z, out=0.0: (*(c + nt(face)[1] * s_ + nt(face)[0] * (0.09 + out)), U + z)


def dial(at_, face, s_, z, size, name):
    # The dials get the light of the board, so their corners cannot be seen on it.
    card(ctl, at_(s_, z, 0.005), face, size, size, name, light=shade(Dv(*nt(face)[0])))


def knife(at_, face, s_, closed):
    n, _ = nt(face)
    for dx in (-0.06, 0.06):
        for z in (0.66, 1.02):
            block(ctl, at_(s_ + dx, 0, 0.015)[:2], face, 0.015, 0.02, U + z - 0.025, U + z + 0.025, 'brass', skip='d')
    lean = 0.0 if closed else 0.19
    for dx in (-0.06, 0.06):
        poly(ctl, [at_(s_ + dx + e, z_, o_) for e, z_, o_ in ((-0.012, 0.66, 0.04), (0.012, 0.66, 0.04), (0.012, 1.02 - lean / 3, 0.04 + lean),
                                                              (-0.012, 1.02 - lean / 3, 0.04 + lean))], (*n, 0.2), 'brass', both=True)
    block(ctl, at_(s_, 0, 0.04 + lean)[:2], face, 0.022, 0.085, U + 0.99 - lean / 3, U + 1.035 - lean / 3, 'black')
    block(ctl, at_(s_, 0, 0.008)[:2], face, 0.008, 0.07, U + 0.45, U + 0.52, 'white', skip='d')


middle = panel((0, 1.35), -90, 0.80)
dial(middle, -90, 0.0, 1.66, 0.56, 'big')
for k, s_ in enumerate((-0.54, 0.54)):
    dial(middle, -90, s_, 1.80, 0.30, 'g%d' % k)
for k, s_ in enumerate((-0.45, 0.45)):
    dial(middle, -90, s_, 1.22, 0.24, 'g%d' % (4 + k))
for s_, closed in ((-0.62, True), (-0.36, True), (0.36, False), (0.62, True)):
    knife(middle, -90, s_, closed)
for x in (-0.14, 0.14):
    prism(ctl, (x, 1.24), 0.035, U + 0.82, U + 0.90, 'red' if x > 0 else 'green')
for side, names in ((-1, ('g2', 'g0')), (1, ('g3', 'g1'))):
    face = -90 - side * 30
    centre = np.array((side * 0.80, 1.35)) + np.array((side * 0.866, -0.5)) * 0.47
    wing = panel(centre, face, 0.43)
    for k, s_ in enumerate((-0.19, 0.19)):
        dial(wing, face, s_, 1.76, 0.30, names[k])
        dial(wing, face, s_, 1.34, 0.24, 'g%d' % (4 + (k + side) % 2))
        knife(wing, face, s_, (k + side) % 3 != 0)
# at the back of the board: the fuses
for i in range(3):
    for j in range(3):
        block(ctl, (-0.52 + i * 0.52, 1.455), 90, 0.015, 0.14, U + 0.6 + j * 0.45, U + 0.9 + j * 0.45, 'black' if (i + j) % 4 else 'silver', skip='d')
DY = -0.15                            # the middle of the desk
# the desk
for x in (-0.72, 0.72):
    block(ctl, (x, DY), 0, 0.06, 0.33, U, U + 0.72, 'darkwood', solid=True, skip='zZ')
block(ctl, (0, DY + 0.32), 90, 0.012, 0.66, U + 0.25, U + 0.72, 'darkwood', solid=True, skip='zZSs')
block(ctl, (0, DY), 0, 0.85, 0.40, U + 0.72, U + 0.76, 'wood', solid=True)
lying(ctl, (-0.05, DY - 0.09, U + 0.775), 90, 0.46, 0.31, 'log')
block(ctl, (-0.05, DY - 0.09), 0, 0.245, 0.165, U + 0.76, U + 0.774, 'darkwood', skip='z')
block(ctl, (0.24, DY - 0.15), 25, 0.09, 0.006, U + 0.761, U + 0.772, 'yellow', skip='z')
# a lamp with a green shade
prism(ctl, (0.64, DY + 0.16), 0.09, U + 0.76, U + 0.785, 'brass')
block(ctl, (0.64, DY + 0.16), 0, 0.012, 0.012, U + 0.785, U + 1.12, 'brass', skip='z')
block(ctl, (0.51, DY + 0.16), 0, 0.14, 0.010, U + 1.10, U + 1.12, 'brass')
block(ctl, (0.36, DY + 0.16), 0, 0.11, 0.065, U + 1.04, U + 1.10, 'green')
block(ctl, (0.36, DY + 0.16), 0, 0.09, 0.045, U + 1.036, U + 1.039, 'lamp', light=(255, 240))
solid_box(ctl, (0.45, DY + 0.16), 0, 0.2, 0.07, U + 0.76, U + 1.12)
# two hand wheels for the gates, at the windows to the lake
for x, y, label in ((-1.5, 3.55, 'g4'), (1.5, 3.55, 'g5')):
    block(ctl, (x, y), 0, 0.22, 0.22, U, U + 0.08, 'green', solid=True, skip='z')
    prism(ctl, (x, y), 0.07, U + 0.08, U + 0.95, 'green', top=True)
    ctl.collide(np.array([(x - 0.3, y - 0.3, U), (x + 0.3, y - 0.3, U), (x + 0.3, y - 0.3, U + 1.0), (x - 0.3, y - 0.3, U + 1.0)]) @ R, both=True)
    ring = [(x + 0.33 * math.cos(k * math.pi / 8), y + 0.33 * math.sin(k * math.pi / 8)) for k in range(16)]
    inner = [(x + 0.28 * math.cos(k * math.pi / 8), y + 0.28 * math.sin(k * math.pi / 8)) for k in range(16)]
    for k in range(16):
        j = (k + 1) % 16
        poly(ctl, [(*ring[k], U + 1.02), (*ring[j], U + 1.02), (*inner[j], U + 1.02), (*inner[k], U + 1.02)], (0, 0, 1), 'red', both=True)
        poly(ctl, [(*ring[k], U + 0.98), (*ring[j], U + 0.98), (*ring[j], U + 1.02), (*ring[k], U + 1.02)],
             (math.cos((k + 0.5) * math.pi / 8), math.sin((k + 0.5) * math.pi / 8), 0), 'red', both=True)
    for angle in (0, 60, 120):
        block(ctl, (x, y), angle, 0.29, 0.015, U + 0.96, U + 1.0, 'red')
    prism(ctl, (x, y), 0.05, U + 0.95, U + 1.05, 'brass')
    solid_box(ctl, (x, y), 0, 0.34, 0.34, U + 0.08, U + 1.05)
# two governors, one for a pair of turbines: an iron cabinet with a dial, a hand wheel and a lever, on a rubber mat
for k, (x, y) in enumerate(((3.0, 1.45), (3.0, -0.25))):
    skin(ctl, [(x + dx, y + dy, U + 0.004) for dx, dy in ((-0.65, -0.55), (0.45, -0.55), (0.45, 0.55), (-0.65, 0.55))], (0, 0, 1), BLOCKS, 3.0,
         light=(120, 70))
    block(ctl, (x, y), 180, 0.27, 0.36, U, U + 1.05, 'green', solid=True, skip='z')
    block(ctl, (x, y), 180, 0.30, 0.39, U + 1.05, U + 1.09, 'slate', solid=True)
    block(ctl, (x, y), 180, 0.06, 0.20, U + 1.09, U + 1.45, 'green', solid=True, skip='z')
    card(ctl, (x - 0.065, y, U + 1.27), 180, 0.28, 0.28, 'g%d' % (k + 2), light=shade(Dv(-1, 0)))
    for k2 in range(10):
        a0, a1 = k2 * math.tau / 10, (k2 + 1) * math.tau / 10
        poly(ctl, [(x - 0.33, y + r_ * math.cos(a_), U + 0.62 + r_ * math.sin(a_)) for r_, a_ in ((0.19, a0), (0.19, a1), (0.14, a1), (0.14, a0))],
             (-1, 0, 0), 'red', both=True)
    for dy, dz in ((0.16, 0.012), (0.012, 0.16)):
        block(ctl, (x - 0.33, y), 180, 0.006, dy, U + 0.62 - dz, U + 0.62 + dz, 'red')
    block(ctl, (x - 0.29, y), 180, 0.03, 0.025, U + 0.595, U + 0.645, 'brass')
    block(ctl, (x, y + 0.29), 180, 0.015, 0.015, U + 1.09, U + 1.42, 'brass', skip='z')
    block(ctl, (x, y + 0.29), 180, 0.025, 0.025, U + 1.42, U + 1.50, 'black')
    block(ctl, (x - 0.278, y - 0.20), 180, 0.004, 0.07, U + 0.90, U + 0.98, 'brass', skip='d')

# a repair table with an opened gauge and tools on it, and a stool
BENCHWORK = np.array((0.15, -3.35))
block(ctl, BENCHWORK, 0, 0.70, 0.36, U + 0.80, U + 0.86, 'wood', solid=True)
for x in (-0.64, 0.64):
    for y in (-0.30, 0.30):
        block(ctl, BENCHWORK + (x, y), 0, 0.035, 0.035, U, U + 0.80, 'darkwood', skip='zZ')
block(ctl, BENCHWORK, 0, 0.64, 0.30, U + 0.22, U + 0.25, 'darkwood')
for x, colour in ((-0.40, 'slate'), (0.05, 'green'), (0.42, 'bronze')):
    block(ctl, BENCHWORK + (x, 0.02), 0, 0.15, 0.20, U + 0.25, U + 0.43, colour, skip='z')
lying(ctl, (*(BENCHWORK + (-0.30, 0.02)), U + 0.865), 90, 0.30, 0.30, 'g1')
prism(ctl, BENCHWORK + (0.02, 0.05), 0.10, U + 0.86, U + 0.90, 'brass', sides=10)
for k, (x, y, turn_) in enumerate(((0.22, -0.12, 20), (0.34, 0.06, -35), (0.45, -0.06, 70))):
    block(ctl, BENCHWORK + (x, y), turn_, 0.11, 0.014, U + 0.861, U + 0.882, ('silver', 'wood', 'silver')[k], skip='z')
    block(ctl, BENCHWORK + (x, y) + nt(turn_)[0] * 0.11, turn_, 0.022, 0.035 if k < 2 else 0.02, U + 0.861, U + 0.89, 'slate', skip='z')
block(ctl, BENCHWORK + (0.52, 0.22), 0, 0.09, 0.06, U + 0.86, U + 0.99, 'red', solid=True, skip='z')
solid_box(ctl, BENCHWORK, 0, 0.70, 0.36, U, U + 0.99)
STOOL_UP = BENCHWORK + (-0.95, 0.15)
prism(ctl, STOOL_UP, 0.17, U + 0.55, U + 0.60, 'wood', sides=10)
for x in (-0.10, 0.10):
    for y in (-0.10, 0.10):
        block(ctl, STOOL_UP + (x, y), 0, 0.018, 0.018, U, U + 0.55, 'darkwood', skip='zZ')
solid_box(ctl, STOOL_UP, 0, 0.16, 0.16, U, U + 0.6)

# the table with the plan of the waterways, which is the photograph of the dam from above, along the wall to the east
PLAN = on(18, 5.12, 0)
block(ctl, PLAN, 18, 0.42, 0.72, U + 0.76, U + 0.81, 'darkwood', solid=True)
for d_ in (-0.36, 0.36):
    for s in (-0.66, 0.66):
        block(ctl, on(18, 5.12 + d_, s), 18, 0.035, 0.035, U, U + 0.76, 'darkwood', skip='zZ')
solid_box(ctl, PLAN, 18, 0.42, 0.72, U, U + 0.81)
lying(ctl, (*on(18, 5.10, 0), U + 0.812), 18, 1.10, 0.70, 'done', PHOTO, PICS)

# the radio set of the dam, on a desk of its own
block(ctl, on(-18, 5.15, 0), -18, 0.36, 0.68, U + 0.72, U + 0.76, 'wood', solid=True)
for s in (-0.62, 0.62):
    block(ctl, on(-18, 5.15, s), -18, 0.34, 0.035, U, U + 0.72, 'darkwood', solid=True, skip='zZ')
block(ctl, on(-18, 5.27, 0.12), -18, 0.17, 0.36, U + 0.76, U + 1.14, 'slate', solid=True, skip='z')
card(ctl, (*on(-18, 5.095, 0.12), U + 0.95), -18 + 180, 0.68, 0.34, 'radio', MORE, PAPERS2)
MIKE = on(-18, 4.98, -0.40)
prism(ctl, MIKE, 0.065, U + 0.76, U + 0.78, 'black')
prism(ctl, MIKE, 0.01, U + 0.78, U + 0.93, 'silver', sides=6)
prism(ctl, MIKE, 0.038, U + 0.93, U + 1.01, 'black')
block(ctl, on(-18, 4.93, 0.34), -18, 0.09, 0.11, U + 0.761, U + 0.772, 'cream', skip='z')
solid_box(ctl, on(-18, 5.15, 0), -18, 0.36, 0.68, U, U + 1.14)

# the blackboard with the shifts
block(ctl, on(0, 5.47, 0), 0, 0.02, 0.62, U + 0.92, U + 1.86, 'wood', skip='z')
card(ctl, (*on(0, 5.445, 0), U + 1.39), 180, 1.16, 0.86, 'shifts', MORE, PAPERS2)
block(ctl, on(0, 5.42, 0), 0, 0.04, 0.58, U + 0.90, U + 0.92, 'wood')
block(ctl, on(0, 5.40, 0.2), 0, 0.012, 0.04, U + 0.92, U + 0.94, 'white')

# the board with the level of the lake in each month
block(ctl, on(36, 5.46, 0), 36, 0.02, 0.62, U + 0.95, U + 1.83, 'darkwood', skip='z')
card(ctl, (*on(36, 5.435, 0), U + 1.39), 216, 1.15, 0.78, 'levels', MORE, PAPERS2)


solid_box(ctl, on(0, 5.45, 0), 0, 0.06, 0.62, U + 0.90, U + 1.86)
solid_box(ctl, on(36, 5.45, 0), 36, 0.05, 0.62, U + 0.95, U + 1.83)


def pipe(centre, radius, z0, z1, colour):
    band = z1 - z0 < 0.3 and z0 > U + 0.01  # a short ring around a pipe, seen from above and from below
    prism(ctl, centre, radius, z0, z1, colour, sides=8, top=band)
    if band:
        underside(ctl, centre, radius, z0, colour)


def valve(angle, d_, s_, z, size):
    """A red hand wheel on a pipe, seen from the room."""
    n, t = nt(angle)
    q = on(angle, d_, s_)
    for k in range(10):
        a, b = k * math.tau / 10, (k + 1) * math.tau / 10
        poly(ctl, [(*(q + t * r * math.cos(c_)), z + r * math.sin(c_)) for r, c_ in ((size, a), (size, b), (size * 0.72, b), (size * 0.72, a))], (*-n, 0), 'red', both=True)
    for a in (0.0, math.pi / 3, -math.pi / 3):
        poly(ctl, [(*(q + t * (math.cos(a) * u - math.sin(a) * v)), z + math.sin(a) * u + math.cos(a) * v)
                   for u, v in ((-size, -0.009), (size, -0.009), (size, 0.009), (-size, 0.009))], (*-n, 0), 'red', both=True)
    block(ctl, on(angle, d_ + 0.05, s_), angle, 0.05, 0.02, z - 0.02, z + 0.02, 'brass')


# pipes up the wall, with their valves and gauges
for s_, radius, colour, z in ((-0.42, 0.085, 'green', 1.05), (-0.08, 0.055, 'silver', 1.45), (0.30, 0.095, 'bronze', 0.85)):
    pipe(on(108, 5.36, s_), radius, U, C2, colour)
    for h_ in (0.25, 2.3):
        pipe(on(108, 5.36, s_), radius + 0.025, U + h_, U + h_ + 0.07, 'slate')
    valve(108, 5.36 - radius - 0.09, s_, U + z, 0.13)
block(ctl, on(108, 5.37, -0.08), 108, 0.05, 0.47, U + 1.86, U + 1.95, 'bronze')
solid_box(ctl, on(108, 5.34, -0.05), 108, 0.18, 0.52, U, U + 2.0)
# the great cable comes down from the roof and goes on through the floor
CABLE = on(144, 5.22, 0)
pipe(CABLE, 0.11, U, C2, 'black')
for z0, z1, radius, colour in ((0.0, 0.05, 0.30, 'brass'), (0.05, 0.22, 0.17, 'slate'), (1.45, 1.62, 0.15, 'bronze'), (2.85, 3.10, 0.19, 'slate')):
    pipe(CABLE, radius, U + z0, U + z1, colour)
    poly(ctl, [(CABLE[0] + radius * math.cos(k * math.tau / 8), CABLE[1] + radius * math.sin(k * math.tau / 8), U + z1) for k in range(8)], (0, 0, 1), colour)
solid_box(ctl, CABLE, 144, 0.25, 0.25, U, U + 1.7)

# the gauges with glass tubes, on a low board under the south window
TUBES = on(-90, 5.36, 0)
block(ctl, TUBES, -90, 0.035, 0.78, U + 0.20, U + 0.88, 'darkwood', solid=True)
for s_ in (-0.66, 0.66):
    block(ctl, on(-90, 5.36, s_), -90, 0.03, 0.035, U, U + 0.20, 'darkwood', solid=True, skip='zZ')
for k, level in enumerate((0.24, 0.27, 0.37, 0.18, 0.25, 0.20)):
    q = on(-90, 5.29, -0.60 + k * 0.24)
    pipe(q, 0.028, U + 0.36, U + 0.36 + level, 'water')
    pipe(q, 0.022, U + 0.36 + level, U + 0.79, 'silver')
    for z in (0.32, 0.79):
        pipe(q, 0.045, U + z, U + z + 0.05, 'brass')
        poly(ctl, [(q[0] + 0.045 * math.cos(j * math.tau / 8), q[1] + 0.045 * math.sin(j * math.tau / 8), U + z + 0.05) for j in range(8)], (0, 0, 1), 'brass')
    block(ctl, on(-90, 5.318, -0.60 + k * 0.24), -90, 0.004, 0.05, U + 0.24, U + 0.29, 'brass', skip='d')
solid_box(ctl, TUBES, -90, 0.12, 0.78, U + 0.20, U + 0.88)

# the engineer's own corner behind a folding screen: a cot, his coffee, his radio and a photograph
COT = on(-54, 5.05, 0)
for x in (-0.88, 0.88):
    for y in (-0.33, 0.33):
        block(ctl, COT + nt(36)[0] * x + nt(36)[1] * y, 36, 0.025, 0.025, U, U + 0.34, 'black', skip='z')
block(ctl, COT, 36, 0.92, 0.37, U + 0.30, U + 0.36, 'black', solid=True)
block(ctl, COT, 36, 0.90, 0.355, U + 0.36, U + 0.45, 'cream', solid=True, skip='z')
block(ctl, COT - nt(36)[0] * 0.22, 36, 0.68, 0.362, U + 0.37, U + 0.462, 'slate', skip='z')
block(ctl, COT + nt(36)[0] * 0.66, 36, 0.17, 0.26, U + 0.45, U + 0.54, 'silver', skip='z')
# three leaves of cloth in a wooden frame, a little folded
folds = [on(-33, 5.45, 0), on(-32, 4.85, 0), on(-36, 4.28, 0), on(-35, 3.72, 0)]
for a, b in zip(folds, folds[1:]):
    along = math.degrees(math.atan2(*(b - a)[::-1]))
    half = np.linalg.norm(b - a) / 2
    block(ctl, (a + b) / 2, along, half - 0.03, 0.008, U + 0.18, U + 1.66, 'felt')
    for q in (a, b):
        block(ctl, q, along, 0.022, 0.022, U, U + 1.74, 'wood', skip='z')
    for z in (0.16, 1.66):
        block(ctl, (a + b) / 2, along, half, 0.016, U + z, U + z + 0.035, 'wood')
    solid_box(ctl, (a + b) / 2, along, half, 0.04, U, U + 1.7)
TABLE = on(-72, 5.22, 0)
block(ctl, TABLE, -72, 0.28, 0.40, U + 0.70, U + 0.74, 'wood', solid=True)
for d_ in (-0.22, 0.22):
    for s in (-0.34, 0.34):
        block(ctl, on(-72, 5.22 + d_, s), -72, 0.025, 0.025, U, U + 0.70, 'darkwood', skip='zZ')
# the radio: a wooden cabinet with a rounded top, its cloth and its dial to the cot
RADIO = on(-72, 5.30, 0.18)
block(ctl, RADIO, -72, 0.09, 0.15, U + 0.74, U + 0.93, 'wood', solid=True, skip='z')
block(ctl, RADIO, -72, 0.09, 0.10, U + 0.93, U + 0.98, 'wood', skip='z')
block(ctl, on(-72, 5.205, 0.18), -72, 0.004, 0.10, U + 0.82, U + 0.95, 'felt', skip='D')
block(ctl, on(-72, 5.203, 0.18), -72, 0.004, 0.055, U + 0.765, U + 0.80, 'cream', skip='D')
# his photograph on the wall
framed(ctl, -54, 1, U + 1.45, 0.40, 0.30, 'card_b', PHOTO, PICS)

# a table with a game of chess that nobody has finished, and two chairs
CHESS = np.array((-2.05, -2.75))
prism(ctl, CHESS, 0.22, U, U + 0.03, 'darkwood', sides=8)
prism(ctl, CHESS, 0.05, U + 0.03, U + 0.70, 'darkwood', sides=8)
block(ctl, CHESS, 0, 0.36, 0.36, U + 0.70, U + 0.74, 'wood', solid=True)
lying(ctl, (*CHESS, U + 0.742), 0, 0.52, 0.52, 'chess', MORE, PAPERS2)
for colour, squares in (('cream', ((0, 0), (1, 1), (3, 1), (4, 3), (5, 0), (6, 1), (2, 2))), ('black', ((0, 7), (1, 6), (4, 4), (5, 7), (6, 6), (7, 5), (3, 5)))):
    for k, (i, j) in enumerate(squares):
        q = CHESS + ((j - 3.5) * 0.065, (i - 3.5) * 0.065)
        prism(ctl, q, 0.020, U + 0.744, U + 0.77, colour, sides=6, top=False)
        prism(ctl, q, 0.011, U + 0.77, U + 0.79 + 0.018 * (k % 3), colour, sides=6)
solid_box(ctl, CHESS, 0, 0.36, 0.36, U, U + 0.8)

# a steel locker with two doors against the wall, and the engineer's cap on it
LOCKER = on(252, 5.34, 0)
block(ctl, LOCKER, 72, 0.24, 0.44, U, U + 1.80, 'slate', solid=True, skip='z')
for side in (-0.22, 0.22):
    q = LOCKER + nt(72)[0] * 0.245 + nt(72)[1] * side
    block(ctl, q, 72, 0.006, 0.20, U + 0.08, U + 1.72, 'green', skip='dz')
    block(ctl, q + nt(72)[0] * 0.01 - nt(72)[1] * side * 0.5, 72, 0.008, 0.015, U + 0.86, U + 1.0, 'silver', skip='d')
    for k in range(3):
        block(ctl, q + nt(72)[0] * 0.008, 72, 0.003, 0.11, U + 1.48 + k * 0.06, U + 1.50 + k * 0.06, 'black', skip='d')
prism(ctl, LOCKER, 0.13, U + 1.80, U + 1.87, 'green')

# a row of filing cabinets along the wall to the south-west
for k in range(4):
    s = -0.87 + k * 0.58
    block(ctl, on(234, 5.28, s), 234, 0.27, 0.27, U, U + 1.02, 'green', solid=True, skip='z')
    for j in range(2):
        z = U + 0.07 + j * 0.47
        block(ctl, on(234, 5.003, s), 234, 0.006, 0.235, z, z + 0.42, 'slate', skip='Dz')
        block(ctl, on(234, 4.988, s), 234, 0.01, 0.07, z + 0.30, z + 0.33, 'silver', skip='D')
        block(ctl, on(234, 4.993, s), 234, 0.004, 0.05, z + 0.19, z + 0.26, 'cream', skip='D')
for k, (s, colour) in enumerate(((-0.7, 'cream'), (-0.55, 'red'), (0.2, 'slate'))):
    block(ctl, on(234, 5.28, s), 234, 0.14, 0.10, U + 1.02, U + 1.06 + 0.04 * k, colour, skip='z')

# coat hooks with a yellow slicker and a lamp
block(ctl, on(216, 5.52, 0), 216, 0.02, 0.60, U + 1.62, U + 1.72, 'darkwood', skip='z')
block(ctl, on(216, 5.44, -0.25), 216, 0.05, 0.17, U + 0.75, U + 1.55, 'yellow')
block(ctl, on(216, 5.44, -0.25), 216, 0.04, 0.09, U + 1.55, U + 1.66, 'yellow')
for side in (-0.215, 0.215):
    block(ctl, on(216, 5.43, -0.25 + side), 216, 0.04, 0.04, U + 0.90, U + 1.50, 'yellow')
block(ctl, on(216, 5.385, -0.25), 216, 0.005, 0.007, U + 0.78, U + 1.52, 'black', skip='D')
prism(ctl, on(216, 5.38, 0.02), 0.13, U + 1.62, U + 1.64, 'yellow')
underside(ctl, on(216, 5.38, 0.02), 0.13, U + 1.62, 'yellow')
prism(ctl, on(216, 5.38, 0.02), 0.075, U + 1.64, U + 1.72, 'yellow')


def boots(model, centre, angle, z):
    """A pair of rubber boots, the toes to the direction `angle`."""
    for side in (-0.08, 0.08):
        q = np.asarray(centre) + nt(angle)[1] * side
        prism(model, q, 0.062, z, z + 0.36, 'black', sides=8)
        block(model, q + nt(angle)[0] * 0.08, angle, 0.07, 0.052, z, z + 0.09, 'black', skip='z')


boots(ctl, on(216, 5.28, -0.25), 36, U)
solid_box(ctl, on(216, 5.28, -0.25), 216, 0.14, 0.18, U, U + 0.4)
# at the cot: a rag rug and his boots
skin(ctl, [(*(on(-54, 4.25, 0) + nt(36)[0] * x + nt(36)[1] * y), U + 0.004) for x, y in ((-0.75, -0.40), (0.75, -0.40), (0.75, 0.40), (-0.75, 0.40))],
     (0, 0, 1), RUNNER, 1.0)
boots(ctl, on(-54, 4.62, -1.05), 126, U)
solid_box(ctl, on(-54, 4.62, -1.05), 126, 0.12, 0.16, U, U + 0.4)
prism(ctl, on(216, 5.40, 0.25), 0.07, U + 1.36, U + 1.52, 'brass')
block(ctl, on(216, 5.40, 0.25), 216, 0.006, 0.006, U + 1.52, U + 1.66, 'brass', skip='zZ')
# the crack on the pier at the head of the stair
crack_at = pier(90, -1, RI - 0.012)
card(ctl, (*crack_at, U + 1.28), 90 + 180, 0.56, 1.66, None, texture=CRACK, light=(188, 140))

for x in (-1.75, 1.75):                       # the pots by the door, which have no collision of their own
    solid_box(ex, (x, -4.9), 0, 0.27, 0.27, F, F + 1.2)
ex.make('ar_sdam_visit')
solid_box(ctl, on(216, 5.46, 0), 216, 0.12, 0.60, U + 0.75, U + 1.72)
ctl.make('ar_sdam_control')
panes = glass.make('ar_sdam_panes')
panes.flags = 0x200004

# ------------------------------------------------------------------------------------------------------------- furniture of the game


def furniture(number, x, y, z, turn):
    """A model of the game, turned by `turn` degrees in the design frame."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, W(x, y, z), turned(turn + TURN) @ B.rows, number=number)
    p.room.append(thing)
    return thing


def bottom(number):
    name, archive = assets.models()[number][:2]
    return min(q.v[:, 2].min() for q in scene.Thing(name, archive, (0, 0, 0), number=number).parts)


# The keys of till 2771 are at +y: towards the guide, who is further out along CF.
# a pot with a plant on each side of the entrance
for x in (-1.75, 1.75):
    furniture(2811, x, -4.9, F - bottom(2811), 0)
CHAIR = -1.25
# The engineer's chair looks at the board. The front of 2123 is at -x.
furniture(2123, 0.0, CHAIR, U - bottom(2123), 90 - 180)
# The front of 2079 is at -x.
for side in (-1, 1):
    furniture(2079, CHESS[0] + side * 0.62, CHESS[1], U - bottom(2079), 90 - side * 90)
sets.telephone(p, D(-0.55, DY + 0.12, U + 0.76), 270 + TURN, colour=(140, 0, 0))
for side, depth, colour in ((-0.12, 5.12, (228, 224, 210)), (-0.27, 5.22, (60, 90, 130))):
    q = on(-72, depth, side)
    sets.cup(p, D(q[0], q[1], U + 0.74), 0, colour, mug=True)
q = on(-72, 5.30, 0.18)
music.add(p, 'radio', D(q[0], q[1], U + 0.86), 'WCTR', hours=(6, 20), volume=0.25, reach=9)

# ------------------------------------------------------------------------------------------------------------- doors and openings

p.opening((-DOOR, -pane_d(-90) - 0.02, F), (DOOR, -5.55, DOOR_TOP), 1, degrees=TURN)
door = p.door('portal', D(-DOOR - 0.03, -SCREEN, F), TURN)


def see(face, z0, z1, s0=-1.15, s1=1.15):
    """Tell the kit about a window: in a frame in which the face looks to -y."""
    p.opening((s0, -pane_d(face) - 0.02, z0), (s1, -RI + 0.03, z1), 1, degrees=face + 90 + TURN)


for face in FACES:
    for z0, z1 in glazed(face):
        if face == -90 and z0 == PANE_Z0:
            see(face, F, DOOR_TOP, -1.15, -DOOR - 0.04)
            see(face, F, DOOR_TOP, DOOR + 0.04, 1.15)
            see(face, DOOR_TOP + 0.045, LOW_HEAD)
        else:
            see(face, z0, z1)

# ------------------------------------------------------------------------------------------------------------- the zone and the people

corners = [W(x, y, F)[:2] for x in (-4.4, 4.4) for y in (-4.4, 4.4)]
corners += [W(*on(a, 5.7, 0), F)[:2] for a in FACES]
low, high = np.min(corners, 0), np.max(corners, 0)
p.ini = '''[Indoor.ShermanDam]
; the visitor centre and the old control room in the west intake tower of the dam. It never had an enex.
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Sherman Dam
Sky=4
Windows=1
''' % (low[0], low[1], B.position[2] + F - 0.6, high[0], high[1], B.position[2] + C2 + 0.3)

foot, top = on(STAIR, (D0 + D1) / 2, S0), on(STAIR, (D0 + D1) / 2, S1)
stairs.add(p, D(*foot, F), D(*top, U), D1 - D0, STEPS)

h = life.Home(p)


def point(name, x, y, z):
    h.point(name, *D(x, y, z))


mid = (D0 + D1) / 2
for name, q, z in (('street', (0, -37.0), 59.22 - B.position[2]), ('porch', (0, -7.4), F), ('in', (0, -4.6), F), ('model', (0.0, -1.9), F),
                   ('east', (2.35, -1.5), F), ('corner', (4.3, -0.5), F), ('behind', on(CF, 4.55, -1.15), F), ('till', on(CF, 4.55, 0), F),
                   ('west', (-2.55, -1.55), F), ('before', on(STAIR, 3.0, -3.05), F), ('foot', on(STAIR, mid, -2.75), F),
                   ('low', on(STAIR, mid, S0), F), ('high', on(STAIR, mid, S1), U), ('landing', on(STAIR, mid, 2.95), U),
                   ('off', on(STAIR, 2.6, 2.95), U), ('uwest', (-2.0, -0.2), U), ('uchair', (-1.0, -1.2), U), ('uback', (-0.6, -2.1), U), ('usouth', (1.3, -1.9), U),
                   ('ueast', (2.2, 0.2), U), ('gauges', (1.3, 0.3), U)):
    point(name, q[0], q[1], z)
h.link('street', 'porch', 'in', 'model', 'east', 'corner', 'behind', 'till')
h.link('model', 'west', 'before', 'foot', 'low', 'high', 'landing', 'off', 'uwest', 'uback', 'usouth', 'ueast', 'gauges')
h.link('uwest', 'uchair')


def spot(name, via, q, look_at, action, z, up=0.0):
    look_dir = np.asarray(look_at, float)[:2] - np.asarray(q, float)[:2]
    d_ = Dv(*look_dir)
    h.spot(name, via, tuple(D(q[0], q[1], z)[:2]), (d_[0], d_[1]), action, z, up)


SPOTS = {'tour': ((-0.95, -1.6), (MX, MY), 'talk', F), 'counter': (on(CF, 4.45, 0), (0, 0), 'stand', F),
         'desk': ((0.0, CHAIR + 0.02), (0.0, 1.0), 'at_table', U), 'dials': ((0.45, 0.75), (0.45, 1.4), 'look', U)}
spot('tour', 'model', *SPOTS['tour'])
spot('counter', 'till', *SPOTS['counter'])
spot('desk', 'uchair', *SPOTS['desk'], up=0.10)
spot('dials', 'gauges', *SPOTS['dials'])
for q in ((-747.0, 2068.5), (-779.0, 2060.5)):
    h.away(*((np.array((*q, 59.25)) - B.position) @ B.rows.T))
h.away_during('CPRACE', 'TRIA')
h.person(150, 'woman', {9: 'tour', 12: 'counter', 14: 'tour', 16: 'counter', 17: 'out'})
h.person(153, 'man', {6: 'desk', 11: 'dials', 13: 'desk', 16: 'dials', 17: 'desk', 20: 'out'})

p.street = W(0, -8.6, F + 0.1)
p.goals = {name: W(q[0], q[1], z + 0.1) for name, q, z in (
    ('inside the door', (0, -4.8), F), ('the model', (0.0, -1.65), F), ('the counter', on(CF, 3.05, 0), F), ('behind the counter', on(CF, 4.55, 0), F),
    ('the telescope', on(TF, 3.75, 0), F), ('the case', on(KA, 4.35, 0), F), ('the names', on(STAIR, 2.6, 1.0), F),
    ('the foot of the stair', on(STAIR, mid, -2.7), F), ('the head of the stair', on(STAIR, mid, 2.95), U), ('the desk', (-1.3, -1.0), U),
    ('the board', (0.45, 0.75), U), ('the gates', (0, 3.6), U), ('the crack', (1.3, 4.3), U), ('the plan', on(18, 4.35, 0), U),
    ('the radio set', on(-18, 4.4, 0), U), ('the cot', on(-62, 4.2, 0), U), ('the chess', (-1.3, -1.9), U))}

p.explain('comptwindo1 is still painted glass', 'the panes that stay painted are in front of the floor, the ceiling and the wall behind the stair')
EYES = [W(x, y, z) for x, y, z in ((0.0, -4.6, F + 1.6), (-2.6, 2.6, F + 1.6), (3.0, -0.6, F + 1.6), (1.4, 2.4, F + 1.6),
                                   (0.0, -3.0, U + 1.6), (0.0, 3.0, U + 1.6), (-2.6, 0.0, U + 1.6))]

# ------------------------------------------------------------------------------------------------------------- pictures


def view(eye, target, size=(1600, 1000), fov=85, cut_at=None, swings=False, ground=True):
    things = [t for t in p.things()]
    if ground:
        have = {id(t) for t in things}
        things += [t for t in _around if t.name != 'dam_turbine_3']
    return scene.picture(things, W(*eye), W(*target), size, fov, swings=p if swings else None,
                         cut=None if cut_at is None else B.position[2] + cut_at)


if __name__ == '__main__':
    folder = p.save()
    problems = sets.clashes(p) + p.check(EYES) + h.check() + stairs.check(p)
    for problem in problems:
        print(problem)
    print('every check passed' if not problems else '%d problems' % len(problems))
    folder = p.save()
