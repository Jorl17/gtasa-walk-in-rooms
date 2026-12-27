"""Hotel Palisade: an old grand hotel of San Fierro behind the stone arcade of sfe_swank1, on the courtyard with the trees.

The three middle bays of the long arcade get real windows. The middle one has a double glass door. Downstairs is the lobby with the
desk, the lift that is out of order, the wide stair, a small bar and two places to sit. Upstairs are a corridor, the room of an old
guest, a room that the maid is cleaning, a linen closet and closed doors.

The story: Mr. Albert Finch took room 7 in 1958 to wait for a letter from June. Then he moved up to room 201. The letter arrived that
week, went into the pigeonhole of room 7, and is still there.

Everything is in the frame of the room: x along the arcade, to the right for someone who comes in, y into the building, z over
the pavement of the courtyard.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import checks
import col
import cut
import life
import pictures
import scene
import sets
import stairs
import txd
from place import Place

p = Place('HotelSF', 'sfe_swank1', (-1611, 785), 100060)
B = p.building

# ---------------------------------------------------------------------------------------------------- the frame of the room
# The line of the painted windows of the arcade: from its point at x 0 along the arcade, 130 degrees from the building's +x.
ARCADE = np.array((15.379, -25.418, -34.65))   # local point of the building at x 0, on the pavement
YAW = 130.02
frame = sets.Set(p, 'shell', ARCADE, YAW - 90, 1)


def L(x, y, z=0.0):
    return frame.point(x, y, z)


def W(x, y, z=0.0):
    return frame.world(x, y, z)


F, C0, F1, C1 = 0.15, 4.75, 5.0, 8.0          # floor, ceiling, upper floor, upper ceiling
X0, X1, Y1 = 7.0, 27.4, 9.25                  # inner faces of the side walls and the back wall
FRONT = 0.25                                  # inner face of the front wall; the glass is at y 0
BAYS = [(7.52 * k + 0.25, 7.52 * k + 4.09) for k in (1, 2, 3)]   # the glass of the three bays
GROUND_WINDOW = (0.80, 4.74)
UPPER_WINDOW = (5.30, 6.66)
MIDDLE = 17.19                                # the middle of the middle bay, where the door is
DOOR = (MIDDLE - 0.92, MIDDLE + 0.92, F + 2.07)
# the stair: along the back wall, from the right to the left
STAIR_Y = 7.65                                # its open side
STAIR_FOOT, TREAD, STEPS = 21.0, 0.26, 28
RISE = (F1 - F) / STEPS
STAIR_TOP = STAIR_FOOT - (STEPS - 1) * TREAD  # the last riser, 13.98
WELL_END = 19.0                               # the opening in the upper floor ends here
COR = (5.9, 7.55)                             # the corridor upstairs
ROOM_A = (7.0, 13.3)                          # the room of Mr. Finch
ROOM_B = (14.4, 20.4)                         # the room that is being cleaned
A_DOOR = (12.0, 12.89)
B_DOOR = (15.0, 15.95)
LINEN = (21.9, 22.9)

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paper(size, ground, seed=1, amount=4):
    a = np.full((size[1], size[0], 3), ground, float)
    a += np.random.default_rng(seed).normal(0, amount, a.shape[:2] + (1,))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


for name, archive in (('csnewspaper', 'csnewspaper'), ('ah_wpaper12', 'sweetsmain'), ('mp_motel_carpet1', sets.TEXTURES['mp_motel_carpet1'])):
    p.texture(name, like=(archive, name))
WOOD, METAL, PLAIN = 'cj_wood1', 'metalic_64', 'cj_white_wall2'
for name in (WOOD, METAL, PLAIN):
    p.texture(name, like=(sets.TEXTURES[name], name))


def marble():
    """Two kinds of stone in a chequer, with thin veins."""
    rng = np.random.default_rng(4)
    a = np.zeros((128, 128, 3))
    for i in range(2):
        for j in range(2):
            tile = np.full((64, 64, 3), (196, 186, 166) if (i + j) % 2 else (132, 108, 94), float)
            tile += rng.normal(0, 3, (64, 64, 1))
            for _ in range(4):
                x, y = rng.integers(0, 64, 2).astype(float)
                for _ in range(45):
                    x, y = x + rng.normal(0.8, 0.8), y + rng.normal(0.3, 0.9)
                    if 0 <= x < 63 and 0 <= y < 63:
                        tile[int(y), int(x)] += 22
            tile[0, :] = tile[:, 0] = (70, 60, 55)
            a[i * 64:i * 64 + 64, j * 64:j * 64 + 64] = tile
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


p.texture('ar_hs_floor', marble(), plain=True)

# one picture with all signs and papers. Regions in points of 1024 x 1024.
R = {'hotel': (0, 0, 768, 128), 'bar': (768, 0, 1024, 128), 'reception': (0, 128, 384, 192), 'phone': (384, 128, 768, 192),
     'clock': (768, 128, 1024, 384), 'lift': (0, 192, 384, 448), 'envelope': (0, 448, 512, 768), 'book': (512, 448, 1024, 768),
     'note': (0, 768, 384, 1024), 'calendar': (384, 768, 704, 1024), 'label': (704, 768, 1024, 896), 'cleaning': (704, 896, 1024, 1024)}
NUMBERS = [201, 202, 203, 204, 205, 206, 207, 208, 209, 210]
for i, n in enumerate(NUMBERS):
    x, y = 384 + 128 * (i % 3), 192 + 64 * (i // 3)
    R[n] = (x, y, x + 128, y + 64)


def art():
    im = paper((1024, 1024), (236, 228, 205), 2)
    d = ImageDraw.Draw(im)

    def text(box, words, size, ink, name='arialbd', dy=0, at=None):
        x0, y0, x1, y1 = box
        f = font(size, name)
        assert d.textlength(words, font=f) <= (x1 - x0) * 0.92, 'too wide: ' + words
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 + dy), words, font=f, fill=ink, anchor='mm')

    gold, dark = (224, 190, 110), (38, 30, 26)
    for key, words, size in (('hotel', 'HOTEL PALISADE', 68), ('bar', 'BAR', 80), ('reception', 'RECEPTION', 40), ('phone', 'TELEPHONE', 40)):
        d.rectangle(R[key], fill=dark)
        x0, y0, x1, y1 = R[key]
        d.rectangle((x0 + 5, y0 + 5, x1 - 6, y1 - 6), outline=gold, width=4)
        text(R[key], words, size, gold, 'georgiab')
    for n in NUMBERS:
        x0, y0, x1, y1 = R[n]
        d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=(182, 145, 72))
        d.rectangle((x0 + 4, y0 + 4, x1 - 5, y1 - 5), outline=(100, 76, 34), width=3)
        text(R[n], str(n), 40, (46, 32, 14), 'georgiab')
    # the card on the lift
    x0, y0, x1, y1 = R['lift']
    d.rectangle(R['lift'], fill=(246, 242, 232))
    text((x0, y0, x1, y0 + 80), 'LIFT', 60, (150, 30, 24))
    text((x0, y0 + 80, x1, y0 + 150), 'OUT OF ORDER', 38, (150, 30, 24))
    text((x0, y0 + 160, x1, y0 + 200), 'part on order', 34, dark, 'segoepr')
    text((x0, y0 + 205, x1, y0 + 250), 'since 1974', 34, dark, 'segoepr')
    # the letter in the pigeonhole: an envelope with a stamp and a round postmark
    x0, y0, x1, y1 = R['envelope']
    d.rectangle(R['envelope'], fill=(232, 220, 188))
    d.rectangle((x1 - 92, y0 + 18, x1 - 20, y0 + 104), fill=(150, 52, 48), outline=(245, 240, 225), width=5)
    text((x1 - 92, y0 + 40, x1 - 20, y0 + 84), '4c', 30, (245, 240, 225))
    d.ellipse((x1 - 190, y0 + 22, x1 - 84, y0 + 128), outline=(70, 64, 70), width=4)
    text((x1 - 190, y0 + 40, x1 - 84, y0 + 76), 'SEP 3', 24, (70, 64, 70))
    text((x1 - 190, y0 + 76, x1 - 84, y0 + 110), '1958', 24, (70, 64, 70))
    ink = (34, 46, 100)
    for k, words in enumerate(('Mr. Albert Finch', 'Hotel Palisade, Room 7', 'San Fierro')):
        d.text((x0 + 70, y0 + 136 + 50 * k), words, font=font(36, 'segoepr'), fill=ink)
    d.text((x0 + 20, y0 + 16), 'J. Harlow', font=font(28, 'segoepr'), fill=ink)
    # the guest book, two pages
    x0, y0, x1, y1 = R['book']
    d.rectangle(R['book'], fill=(244, 238, 220))
    d.line(((x0 + x1) / 2, y0, (x0 + x1) / 2, y1), fill=(150, 130, 100), width=6)
    for side in (0, 1):
        for k in range(8):
            d.line((x0 + 14 + 256 * side, y0 + 56 + 33 * k, x0 + 242 + 256 * side, y0 + 56 + 33 * k), fill=(170, 185, 200), width=2)
    for side, rows in enumerate((('2 June  R. Ortega, LS', '3 June  B. Dunn', '5 June  T. Blake', '5 June  K. Ito', '8 June  P. Novak'),
                                 ('9 June  L. Hart, LV', '11 June  Sam Reed', '14 June  M. Costa', '15 June  A. Finch,', '     still here'))):
        for k, words in enumerate(rows):
            d.text((x0 + 18 + 256 * side, y0 + 22 + 33 * k), words, font=font(21, 'segoepr'), fill=(40, 40, 90))
    # the note on the desk of Mr. Finch
    x0, y0, x1, y1 = R['note']
    d.rectangle(R['note'], fill=(245, 236, 190))
    for k, words in enumerate(('June said she', 'would write.', 'Ask at the desk', 'on Monday.')):
        text((x0, y0 + 14 + 58 * k, x1, y0 + 70 + 58 * k), words, 38, (30, 40, 90), 'segoepr')
    # a calendar that nobody has turned
    x0, y0, x1, y1 = R['calendar']
    d.rectangle(R['calendar'], fill=(246, 244, 236))
    d.rectangle((x0, y0, x1, y0 + 62), fill=(140, 36, 32))
    text((x0, y0, x1, y0 + 62), 'SEPTEMBER 1958', 30, (250, 245, 235))
    for k in range(30):
        cx, cy = x0 + 30 + (k + 1) % 7 * 43, y0 + 90 + (k + 1) // 7 * 36
        d.text((cx, cy), str(k + 1), font=font(20), fill=dark, anchor='mm')
    d.ellipse((x0 + 30 + 5 * 43 - 19, y0 + 90 - 19, x0 + 30 + 5 * 43 + 19, y0 + 90 + 19), outline=(190, 30, 30), width=4)
    # a clock
    x0, y0, x1, y1 = R['clock']
    d.rectangle(R['clock'], fill=(58, 40, 30))
    d.ellipse((x0 + 8, y0 + 8, x1 - 8, y1 - 8), fill=(244, 238, 220), outline=(200, 160, 80), width=10)
    cx, cy = x0 + 128, y0 + 128
    for h in range(1, 13):
        v = math.radians(30 * h)
        d.text((cx + 90 * math.sin(v), cy - 90 * math.cos(v)), str(h), font=font(24, 'georgiab'), fill=dark, anchor='mm')
    for length, v, wide in ((60, math.radians(298), 9), (92, math.radians(84), 5)):
        d.line((cx, cy, cx + length * math.sin(v), cy - length * math.cos(v)), fill=dark, width=wide)
    x0, y0, x1, y1 = R['label']
    d.rectangle(R['label'], fill=(246, 242, 232))
    text((x0, y0, x1, y0 + 64), 'LINEN', 44, dark)
    text((x0, y0 + 64, x1, y1), 'staff only', 30, dark)
    x0, y0, x1, y1 = R['cleaning']
    d.rectangle(R['cleaning'], fill=(235, 196, 60))
    text(R['cleaning'], 'WET FLOOR', 44, dark)
    return im


p.texture('ar_hs_art', art())

# photographs from the game: the hotel long ago, the bridge and the town
PHOTO_SIZE = (512, 384)
hotel_photo = pictures.photo((-1545, 776, 24), (-1615, 778, 20), (512, 256), radius=140, fov=62, old=True)
bridge_photo = pictures.photo((-2860, 1180, 75), (-2680, 1500, 100), (512, 256), radius=800, fov=40, old=True, lod=True)
sheet_of_photos = Image.new('RGB', (512, 512))
sheet_of_photos.paste(hotel_photo, (0, 0))
sheet_of_photos.paste(bridge_photo.resize((384, 256)), (0, 256))


def june():
    """June as a young woman: the head of a woman of the game, printed in brown."""
    woman = scene.Thing('wfyst', 'wfyst', (0, 0, 0), collision=False)
    points = np.vstack([q.v for q in woman.parts])
    face = (points.min(0) + points.max(0)) / 2
    face[2] = points[:, 2].max() - 0.14
    grey = np.array(scene.picture([woman], face + (1.0, 0, 0), face, (384, 640), 17, up=(0, 0, 1)).convert('L'), float)
    grey[grey == grey[0, 0]] = 190          # the sky behind her becomes the wall of a studio
    return Image.fromarray((grey[..., None] * (1.06, 0.93, 0.76)).clip(0, 255).astype(np.uint8)).resize((128, 213), Image.LANCZOS)


sheet_of_photos.paste(june(), (384, 256))
p.texture('ar_hs_photo', sheet_of_photos)
town_photos = Image.new('RGB', (512, 512))
town_photos.paste(pictures.photo((-1945, 1090, 62), (-1990, 1117, 62), (512, 256), radius=150, fov=65, old=True, lod=True), (0, 0))
town_photos.paste(pictures.photo((-1560, 1190, 22), (-1640, 1340, 8), (512, 256), radius=250, fov=60, old=True, lod=True), (0, 256))
p.texture('ar_hs_town', town_photos)


# the glass of the arcade: the picture of the building, but one can look through the panes
def glass_texture():
    a = np.array(Image.fromarray(txd.image(B.archive, 'sfe_nicearch4')).convert('RGBA').resize((512, 512), Image.LANCZOS))
    a[..., 3] = 255
    for y0, y1 in ((12, 108), (158, 446)):
        for x0, x1 in ((34, 82), (100, 410), (430, 478)):
            a[y0:y1, x0:x1, 3] = 55
    return Image.fromarray(a, 'RGBA')


p.texture('ar_hs_win', glass_texture(), plain=True)

# ---------------------------------------------------------------------------------------------------- the building
rows_of_frame = sets.turn(YAW)
panes, parts = [], []
for q in B.parts:
    v = (q.v - ARCADE) @ rows_of_frame.T
    mine = []
    for i in range(len(q.t)):
        if q.texture(i) != 'sfe_nicearch4':
            continue
        c = v[q.t[i]]
        x = c[:, 0].mean()
        if c[:, 2].max() < 6.9 and abs(c[:, 1]).max() < 0.6 and 7.0 < x < 27.4:
            mine.append(i)
    if mine:
        g = q.keep(mine)
        g.materials = [dict(m, texture='ar_hs_win', colour=(255, 255, 255, 255)) for m in g.materials]
        g.extension = b''
        panes.append(cut.part(g, (DOOR[0] - 0.02, -0.6, -0.3), (DOOR[1] + 0.02, 0.6, DOOR[2]), rows=rows_of_frame, origin=ARCADE))
    parts.append(q.keep([i for i in range(len(q.t)) if i not in mine]))
solid = cut.collision(B.collision, (X0, -0.3, -0.4), (X1, Y1 + 0.1, C1 + 0.2), rows=rows_of_frame, origin=ARCADE)
# The cut takes away what is over the room for 60 m, so the floor above the room gets its own collision.
lid = np.array([L(x, y, C1 + 0.15) for x, y in ((X0, -0.3), (X1, -0.3), (X1, Y1 + 0.1), (X0, Y1 + 0.1))])
for order in (((0, 1, 2), (0, 2, 3)), ((2, 1, 0), (3, 2, 0))):
    solid.add(lid, order, 0, 0)
p.change_building(parts, solid)

pane_col = col.Collision('new', 0)
for q in panes:
    pane_col.add_faces(q.v, q.t, 45)
    pane_col.add_faces(q.v, q.t[:, ::-1], 45)
pane = p.make(panes, (0, 0, 0), pane_col, rows=B.rows, name='ar_hs_glass')
pane.flags = 0x200004


# ---------------------------------------------------------------------------------------------------- helpers
def mesh():
    return sets.Mesh(frame)


def model(m, name):
    return p.make([m.part()], ARCADE, m.collision, rows=frame.rows, name=name)


def rects(u0, u1, v0, v1, holes):
    us = sorted({u0, u1, *(min(max(q, u0), u1) for h in holes for q in h[:2])})
    vs = sorted({v0, v1, *(min(max(q, v0), v1) for h in holes for q in h[2:])})
    for a, b in zip(us, us[1:]):
        for c, d in zip(vs, vs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                yield a, b, c, d


def wall(m, axis, at, facing, u0, u1, z0, z1, texture=PLAIN, holes=(), tile=2.0, colour=(255, 255, 255), deep=0.12):
    """An upright face at x=at (axis 0) or y=at (axis 1), seen towards facing, solid behind for `deep` metres."""
    for a, b, c, d in rects(u0, u1, z0, z1, holes):
        pts = [(at, u, z) if axis == 0 else (u, at, z) for u, z in ((a, c), (b, c), (b, d), (a, d))]
        m.face(pts, (facing, 0, 0) if axis == 0 else (0, facing, 0), texture, colour, tile)
        if deep:
            lo, hi = sorted((at, at - facing * deep))
            m.solid((lo, a, c), (hi, b, d)) if axis == 0 else m.solid((a, lo, c), (b, hi, d))


def flat(m, x0, x1, y0, y1, z, up, texture, tile=2.0, colour=(255, 255, 255), light=None):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, up), texture, colour, tile, light=light)


def uv_of(region):
    x0, y0, x1, y1 = np.array(R[region] if not isinstance(region, tuple) else region, float) / 1024
    return [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]


def sign(m, middle, normal, width, height, region, texture='ar_hs_art'):
    """An upright picture with its middle at `middle`, seen from the side of `normal`."""
    n = np.array(normal, float)
    right = np.cross((0, 0, 1), n)
    c, up = np.array(middle, float), np.array((0, 0, height / 2))
    r = right * width / 2
    m.face([c - r - up, c + r - up, c + r + up, c - r + up], n, texture, uv=uv_of(region), light=1.15)


def lying(m, x, y, z, width, height, region, read_from=270, texture='ar_hs_art'):
    """A paper flat on a table. read_from: the direction from the paper to its reader, in degrees."""
    a = math.radians(read_from)
    down = np.array((math.cos(a), math.sin(a), 0))
    right = np.cross((0, 0, 1), down)
    c, r, d = np.array((x, y, z), float), right * width / 2, down * height / 2
    uv = uv_of(region) if region != 'csnewspaper' else [(0, 1), (1, 1), (1, 0), (0, 0)]
    m.face([c - r + d, c + r + d, c + r - d, c - r - d], (0, 0, 1), texture, uv=uv, light=1.15)


DARK, MID, LIGHT = (105, 72, 55), (165, 122, 92), (225, 196, 160)
BRASS = (222, 180, 92)
CREAM = (238, 224, 188)
SAGE = (150, 160, 130)
PAPER = (168, 160, 118)                      # the old green-gold wallpaper of the lobby


def framed(m, middle, normal, width, height, photo, rim=0.05):
    """A photograph in a dark frame on a wall. photo: 0 the old hotel, 1 the bridge, 2 the church, 3 the street by the piers."""
    n = np.array(normal, float)
    right = np.cross((0, 0, 1), n)
    c = np.array(middle, float)
    lo, hi = c - right * (width / 2 + rim) - (0, 0, height / 2 + rim), c + right * (width / 2 + rim) + (0, 0, height / 2 + rim) + n * 0.025
    m.box(np.minimum(lo, hi), np.maximum(lo, hi), WOOD, DARK)
    region, texture = (((0, 0, 1024, 512), 'ar_hs_photo'), ((0, 512, 768, 1024), 'ar_hs_photo'),
                       ((0, 0, 1024, 512), 'ar_hs_town'), ((0, 512, 1024, 1024), 'ar_hs_town'))[photo]
    sign(m, c + n * 0.028, n, width, height, region, texture)


def table_low(m, x, y, z, wide=0.8, deep=0.55, high=0.46):
    m.box((x - wide / 2, y - deep / 2, z + high - 0.04), (x + wide / 2, y + deep / 2, z + high), WOOD, DARK)
    for dx in (-1, 1):
        for dy in (-1, 1):
            a, b = x + dx * (wide / 2 - 0.05), y + dy * (deep / 2 - 0.05)
            m.box((a - 0.025, b - 0.025, z), (a + 0.025, b + 0.025, z + high - 0.04), WOOD, DARK, skip='zZ')
    m.solid((x - wide / 2, y - deep / 2, z), (x + wide / 2, y + deep / 2, z + high))


def cup(m, x, y, z):
    m.rod((x, y, z), (x, y, z + 0.085), 0.038, PLAIN, (240, 238, 230), sides=7)
    m.rod((x, y, z + 0.086), (x, y, z + 0.087), 0.03, PLAIN, (80, 46, 26), sides=7)


def lamp_desk(m, x, y, z):
    m.rod((x, y, z), (x, y, z + 0.03), 0.09, METAL, BRASS, sides=8)
    m.rod((x, y, z + 0.03), (x, y, z + 0.34), 0.014, METAL, BRASS, sides=5, caps=False)
    m.rod((x, y, z + 0.28), (x, y, z + 0.44), 0.15, PLAIN, (240, 206, 130), sides=9, caps=False, end_radius=0.07, inside=True)


def closed_door(m, x, y, facing, number, z=F1):
    """A shut door with its frame, two panels, a brass knob and a number, on a wall y=const. It does not move."""
    s = facing
    box = lambda a, b, c, d, z0, z1, *k, **kw: m.box((a, min(y + s * c, y + s * d), z + z0), (b, max(y + s * c, y + s * d), z + z1), *k, **kw)
    skip = 'y' if s > 0 else 'Y'
    for a, b, z0, z1 in ((x - 0.55, x - 0.47, 0, 2.14), (x + 0.47, x + 0.55, 0, 2.14), (x - 0.55, x + 0.55, 2.14, 2.22)):
        box(a, b, 0, 0.045, z0, z1, WOOD, DARK, skip=skip + 'z')
    box(x - 0.47, x + 0.47, 0, 0.018, 0, 2.14, WOOD, MID, skip=skip + 'z')
    for z0, z1 in ((0.2, 0.92), (1.12, 1.62)):
        box(x - 0.33, x + 0.33, 0.018, 0.03, z0, z1, WOOD, (190, 146, 112), skip=skip)
    knob = x + 0.36
    m.rod((knob, y + s * 0.02, z + 1.02), (knob, y + s * 0.08, z + 1.02), 0.028, METAL, BRASS, sides=7)
    sign(m, (x, y + s * 0.034, z + 1.82), (0, s, 0), 0.26, 0.13, number)


# ---------------------------------------------------------------------------------------------------- the shell downstairs
g = mesh()
flat(g, X0, X1, FRONT, Y1, F, 1, 'ar_hs_floor', 1.6)
g.solid((X0, FRONT, -0.2), (X1, Y1, F))
# the threshold: a stone step through the doorway to the pavement
flat(g, DOOR[0], DOOR[1], -0.35, FRONT, F, 1, PLAIN, 1.0, (190, 180, 165))
g.face([(DOOR[0], -0.35, -0.05), (DOOR[1], -0.35, -0.05), (DOOR[1], -0.35, F), (DOOR[0], -0.35, F)], (0, -1, 0), PLAIN, (150, 140, 128))
for x, n in ((DOOR[0], -1), (DOOR[1], 1)):
    g.face([(x, -0.35, -0.05), (x, 0.0, -0.05), (x, 0.0, F), (x, -0.35, F)], (n, 0, 0), PLAIN, (150, 140, 128))
g.solid((DOOR[0], -0.35, -0.2), (DOOR[1], FRONT, F))


def panelled(m, axis, at, facing, u0, u1, z0, z1, holes=()):
    """A wall of the lobby: dark wood up to 1.1 m, cream plaster above, with a rail between and a cornice."""
    rail = z0 + 1.1
    wall(m, axis, at, facing, u0, u1, z0, rail, WOOD, holes, 1.2, DARK)
    wall(m, axis, at, facing, u0, u1, rail, z1, 'ah_wpaper12', holes, 1.6, PAPER)
    for z, high, out, colour in ((rail - 0.03, 0.07, 0.03, MID), (z1 - 0.16, 0.16, 0.05, (250, 240, 215)), (z0, 0.12, 0.025, DARK)):
        for a, b, c, d in rects(u0, u1, 0, 1, [(h[0], h[1], 0, 1) for h in holes if h[2] < z + high and h[3] > z]):
            lo, hi = sorted((at, at + facing * out))
            low, top = ((lo, a, z), (hi, b, z + high)) if axis == 0 else ((a, lo, z), (b, hi, z + high))
            m.box(low, top, WOOD if colour != (250, 240, 215) else PLAIN, colour, skip=('x' if facing > 0 else 'X') if axis == 0 else ('y' if facing > 0 else 'Y'))


ground_holes = [(a, b, *GROUND_WINDOW) for a, b in BAYS] + [(DOOR[0], DOOR[1], F, DOOR[2])]
panelled(g, 1, FRONT, 1, X0, X1, F, C0, ground_holes)
panelled(g, 1, Y1, -1, X0, X1, F, C0)
panelled(g, 0, X0, 1, FRONT, Y1, F, C0)
panelled(g, 0, X1, -1, FRONT, Y1, F, C0)


def reveal(m, a, b, z0, z1, bottom=True):
    """The faces inside a window, from the glass to the face of our wall."""
    for x, n in ((a, 1), (b, -1)):
        m.face([(x, 0.01, z0), (x, FRONT, z0), (x, FRONT, z1), (x, 0.01, z1)], (n, 0, 0), WOOD, MID)
        m.solid((x - (0.06 if n > 0 else 0), 0.01, z0), (x + (0 if n > 0 else 0.06), FRONT, z1))
    for z, n in ((z0, 1), (z1, -1)):
        if z == z0 and not bottom:
            continue
        m.face([(a, 0.01, z), (b, 0.01, z), (b, FRONT, z), (a, FRONT, z)], (0, 0, n), WOOD, MID)
        if z == z0:
            m.solid((a, 0.01, z - 0.06), (b, FRONT, z))


for i, (a, b) in enumerate(BAYS):
    if i == 1:
        reveal(g, a, b, *GROUND_WINDOW, bottom=False)
        for x0, x1 in ((a, DOOR[0]), (DOOR[1], b)):
            flat(g, x0, x1, 0.01, FRONT, GROUND_WINDOW[0], 1, WOOD, 1.0, MID)
    else:
        reveal(g, a, b, *GROUND_WINDOW)
    # brass bar in front of the lower pane
    if i != 1:
        g.rod((a, 0.16, 1.02), (b, 0.16, 1.02), 0.022, METAL, BRASS, sides=6)
# the frame of the double door
for x0, x1 in ((DOOR[0] - 0.12, DOOR[0]), (DOOR[1], DOOR[1] + 0.12)):
    g.box((x0, -0.04, -0.02), (x1, FRONT + 0.02, DOOR[2] + 0.12), WOOD, DARK, solid=True)
g.box((DOOR[0], -0.04, DOOR[2]), (DOOR[1], FRONT + 0.02, DOOR[2] + 0.12), WOOD, DARK, solid=True)

# the ceiling, without the well of the stair, with beams
for a, b, c, d in rects(X0, X1, FRONT, Y1, [(STAIR_TOP, WELL_END, STAIR_Y, Y1)]):
    flat(g, a, b, c, d, C0, -1, PLAIN, 2.5, (246, 238, 214))
flat(g, X0, X1, 0.01, FRONT, C0, -1, WOOD, 1.0, DARK)
for x in (10.4, 13.8, 20.6, 24.0):
    g.box((x - 0.12, FRONT, C0 - 0.2), (x + 0.12, STAIR_Y if STAIR_TOP - 0.2 < x < WELL_END + 0.2 else Y1, C0), WOOD, DARK, skip='Z')
g.box((X0, 4.9, C0 - 0.19), (X1, 5.14, C0), WOOD, DARK, skip='Z')
# two pillars that carry the floor above
for x in (13.8, 20.6):
    g.box((x - 0.2, 4.82, F), (x + 0.2, 5.22, C0 - 0.2), PLAIN, CREAM, solid=True, skip='zZ')
    for z0, z1, grow, colour in ((F, F + 0.5, 0.05, DARK), (C0 - 0.45, C0 - 0.2, 0.08, BRASS)):
        g.box((x - 0.2 - grow, 4.82 - grow, z0), (x + 0.2 + grow, 5.22 + grow, z1), WOOD if colour == DARK else METAL, colour, skip='z')
model(g, 'ar_hs_shell')

# ---------------------------------------------------------------------------------------------------- the stair
s = mesh()
RED = (190, 100, 90)
WORN = (245, 170, 150)
for k in range(1, STEPS):
    x0, x1, top = STAIR_FOOT - k * TREAD, STAIR_FOOT - (k - 1) * TREAD, F + k * RISE
    flat(s, x0, x1 + 0.02, STAIR_Y, Y1, top, 1, WOOD, 1.0, MID)
    s.face([(x1, STAIR_Y, top - RISE), (x1, Y1, top - RISE), (x1, Y1, top), (x1, STAIR_Y, top)], (1, 0, 0), WOOD, DARK)
    # the runner, worn pale in the middle
    for y0, y1, colour in ((8.05, 8.3, RED), (8.3, 8.6, WORN), (8.6, 8.85, RED)):
        flat(s, x0, x1 + 0.022, y0, y1, top + 0.004, 1, 'mp_motel_carpet1', 1.0, colour)
        s.face([(x1 + 0.004, y0, top - RISE), (x1 + 0.004, y1, top - RISE), (x1 + 0.004, y1, top), (x1 + 0.004, y0, top)], (1, 0, 0),
               'mp_motel_carpet1', colour, 1.0)
s.face([(STAIR_TOP, STAIR_Y, F1 - RISE), (STAIR_TOP, Y1, F1 - RISE), (STAIR_TOP, Y1, F1), (STAIR_TOP, STAIR_Y, F1)], (1, 0, 0), WOOD, DARK)
RAMP_LOW, RAMP_HIGH = STAIR_FOOT + TREAD / 2 + TREAD, STAIR_TOP + TREAD / 2


def ramp_z(x):
    return F + (F1 - F) * min(1.0, max(0.0, (RAMP_LOW - x) / (RAMP_LOW - RAMP_HIGH)))


ramp = np.array([(RAMP_LOW, STAIR_Y, F), (RAMP_LOW, Y1, F), (RAMP_HIGH, Y1, F1), (RAMP_HIGH, STAIR_Y, F1),
                 (STAIR_TOP, Y1, F1), (STAIR_TOP, STAIR_Y, F1)])
tri = []
for a, b, c, d in ((0, 1, 2, 3), (3, 2, 4, 5)):
    for t in ((a, b, c), (a, c, d)):
        n = np.cross(ramp[t[1]] - ramp[t[0]], ramp[t[2]] - ramp[t[0]])
        tri.append(t if n[2] > 0 else t[::-1])
s.collision.add_faces(ramp, np.array(tri), 0)


def two_sided(m, ring):
    v = np.array(ring, float)
    t = np.array([(0, i, i + 1) for i in range(1, len(v) - 1)])
    m.collision.add_faces(v, t, 0)
    m.collision.add_faces(v, t[:, ::-1], 0)


# the side of the stair: panelled wood from the floor to the steps
side = [(RAMP_LOW, F), (RAMP_LOW, F + 0.08), (RAMP_HIGH, F1 + 0.06), (STAIR_TOP, F1 + 0.06), (STAIR_TOP, F)]
# wood up to the rail of the lobby walls, the same wallpaper above
DADO = F + 1.1
CROSS = RAMP_LOW - (DADO - F - 0.08) / (F1 - F - 0.02) * (RAMP_LOW - RAMP_HIGH)
s.face([(x, STAIR_Y, z) for x, z in ((RAMP_LOW, F), (RAMP_LOW, F + 0.08), (CROSS, DADO), (STAIR_TOP, DADO), (STAIR_TOP, F))],
       (0, -1, 0), WOOD, DARK, 1.2)
s.face([(x, STAIR_Y, z) for x, z in ((CROSS, DADO), (RAMP_HIGH, F1 + 0.06), (STAIR_TOP, F1 + 0.06), (STAIR_TOP, DADO))],
       (0, -1, 0), 'ah_wpaper12', PAPER, 1.6)
s.box((STAIR_TOP, STAIR_Y - 0.03, DADO - 0.03), (CROSS, STAIR_Y, DADO + 0.04), WOOD, MID, skip='Y')
# the door of the broom cupboard under the stair
s.box((14.25, STAIR_Y - 0.025, F), (15.0, STAIR_Y, F + 1.0), WOOD, (135, 95, 72), skip='Yz')
s.rod((14.88, STAIR_Y - 0.03, F + 0.62), (14.88, STAIR_Y - 0.07, F + 0.62), 0.022, METAL, BRASS, sides=6)
framed(s, (15.3, STAIR_Y - 0.005, F + 2.4), (0, -1, 0), 1.0, 0.5, 1)
framed(s, (17.0, STAIR_Y - 0.005, F + 1.75), (0, -1, 0), 0.8, 0.4, 2, 0.035)
s.face([(STAIR_TOP, STAIR_Y, F), (STAIR_TOP, Y1, F), (STAIR_TOP, Y1, C0), (STAIR_TOP, STAIR_Y, C0)], (-1, 0, 0), WOOD, MID, 1.2)
s.solid((STAIR_TOP - 0.02, STAIR_Y, F), (STAIR_TOP, Y1, F1 - RISE))
RAIL_Y = STAIR_Y + 0.05
s.rod((RAMP_LOW, RAIL_Y, F + 0.95), (RAMP_HIGH, RAIL_Y, F1 + 0.95), 0.04, WOOD, DARK, sides=7)
for x in np.arange(RAMP_LOW - 0.3, RAMP_HIGH, -0.3):
    s.rod((x, RAIL_Y, ramp_z(x)), (x, RAIL_Y, ramp_z(x) + 0.93), 0.016, METAL, (60, 52, 44), sides=4, caps=False)
for x in (RAMP_LOW, RAMP_HIGH):
    s.box((x - 0.07, RAIL_Y - 0.07, ramp_z(x)), (x + 0.07, RAIL_Y + 0.07, ramp_z(x) + 1.1), WOOD, DARK)
    s.rod((x, RAIL_Y, ramp_z(x) + 1.1), (x, RAIL_Y, ramp_z(x) + 1.18), 0.06, METAL, BRASS, sides=8, end_radius=0.02)
two_sided(s, [(RAMP_LOW, RAIL_Y, F), (RAMP_LOW, RAIL_Y, F + 1.0), (RAMP_HIGH, RAIL_Y, F1 + 1.0), (RAMP_HIGH, RAIL_Y, F)])
# the edge of the opening in the ceiling
s.face([(STAIR_TOP, STAIR_Y, C0), (WELL_END, STAIR_Y, C0), (WELL_END, STAIR_Y, F1), (STAIR_TOP, STAIR_Y, F1)], (0, 1, 0), WOOD, DARK)
s.face([(WELL_END, STAIR_Y, C0), (WELL_END, Y1, C0), (WELL_END, Y1, F1), (WELL_END, STAIR_Y, F1)], (-1, 0, 0), WOOD, DARK)
wall(s, 1, Y1, -1, STAIR_TOP, WELL_END, C0, F1, PLAIN, colour=CREAM)
# the rail upstairs
for x in np.arange(STAIR_TOP + 0.3, WELL_END, 0.22):
    s.rod((x, STAIR_Y - 0.04, F1), (x, STAIR_Y - 0.04, F1 + 0.98), 0.016, METAL, (60, 52, 44), sides=4, caps=False)
s.rod((STAIR_TOP, STAIR_Y - 0.04, F1 + 1.0), (WELL_END, STAIR_Y - 0.04, F1 + 1.0), 0.04, WOOD, DARK, sides=7)
s.box((STAIR_TOP - 0.07, STAIR_Y - 0.11, F1), (STAIR_TOP + 0.07, STAIR_Y + 0.03, F1 + 1.1), WOOD, DARK)
s.solid((STAIR_TOP, STAIR_Y - 0.07, F1), (WELL_END, STAIR_Y - 0.01, F1 + 1.04))
model(s, 'ar_hs_stair')

# ---------------------------------------------------------------------------------------------------- the desk, the lift, the bar
d = mesh()
# reception desk with panels and a brass rail for the feet
DX0, DX1, DY0, DY1 = 23.5, 26.3, 7.0, 7.62
d.box((DX0, DY0 + 0.08, F), (DX1, DY0 + 0.2, F + 1.06), WOOD, MID, skip='z')
for x in (DX0, DX1 - 0.08):
    d.box((x, DY0 + 0.2, F), (x + 0.08, DY1, F + 1.06), WOOD, MID, skip='z')
d.box((DX0 - 0.06, DY0, F + 1.06), (DX1 + 0.06, DY1 + 0.02, F + 1.12), WOOD, (125, 78, 52))
for k in range(3):
    x = DX0 + 0.14 + k * 0.9
    d.box((x, DY0 + 0.05, F + 0.22), (x + 0.74, DY0 + 0.08, F + 0.92), WOOD, DARK, skip='Y')
d.rod((DX0, DY0 - 0.02, F + 0.16), (DX1, DY0 - 0.02, F + 0.16), 0.022, METAL, BRASS, sides=6)
d.solid((DX0, DY0, F), (DX1, DY1, F + 1.12))
TOPD = F + 1.121
sign(d, ((DX0 + DX1) / 2, DY0 + 0.045, F + 0.58), (0, -1, 0), 0.66, 0.11, 'reception')
# guest book, open, to be read by the guest
d.box((24.02, 7.1, TOPD), (24.58, 7.5, TOPD + 0.02), WOOD, (120, 40, 36))
lying(d, 24.3, 7.3, TOPD + 0.022, 0.52, 0.34, 'book')
d.rod((24.62, 7.16, TOPD + 0.008), (24.76, 7.34, TOPD + 0.008), 0.007, METAL, (40, 36, 36), sides=4)
# bell
d.rod((25.05, 7.22, TOPD), (25.05, 7.22, TOPD + 0.015), 0.055, METAL, (60, 50, 40), sides=8)
d.rod((25.05, 7.22, TOPD + 0.015), (25.05, 7.22, TOPD + 0.06), 0.05, METAL, BRASS, sides=8, end_radius=0.015)
d.rod((25.05, 7.22, TOPD + 0.06), (25.05, 7.22, TOPD + 0.08), 0.007, METAL, BRASS, sides=4)
lamp_desk(d, 25.9, 7.34, TOPD)
# the pigeonholes on the back wall: 6 by 4, with letters and keys
PX0, PX1, PZ0 = 23.6, 26.4, 1.35
CW, CH = (PX1 - PX0) / 7, 0.3
d.box((PX0 - 0.05, Y1 - 0.02, F + PZ0 - 0.05), (PX1 + 0.05, Y1, F + PZ0 + 4 * CH + 0.05), WOOD, (80, 54, 40), skip='Y')
for i in range(8):
    x = PX0 + i * CW
    d.box((x - 0.012, Y1 - 0.2, F + PZ0), (x + 0.012, Y1 - 0.02, F + PZ0 + 4 * CH), WOOD, MID, skip='Y')
for j in range(5):
    z = F + PZ0 + j * CH
    d.box((PX0 - 0.03, Y1 - 0.21, z - 0.012), (PX1 + 0.03, Y1 - 0.02, z + 0.012), WOOD, MID, skip='Y')
rng = np.random.default_rng(7)
for i in range(7):
    for j in range(4):
        x, z = PX0 + i * CW + CW / 2, F + PZ0 + j * CH
        if (i, j) == (3, 1):
            continue
        if rng.random() < 0.55:    # a key on its brass tag
            d.box((x - 0.012, Y1 - 0.19, z + 0.012), (x + 0.012, Y1 - 0.08, z + 0.024), METAL, BRASS)
            d.box((x - 0.035, Y1 - 0.205, z + 0.012), (x + 0.035, Y1 - 0.19, z + 0.075), METAL, BRASS)
        if rng.random() < 0.35:    # some post
            lean = float(rng.uniform(-0.05, 0.05))
            d.face([(x - 0.14, Y1 - 0.1, z + 0.013), (x + 0.02 + lean, Y1 - 0.1, z + 0.013), (x + 0.02 + lean * 2, Y1 - 0.05, z + 0.13),
                    (x - 0.14 + lean, Y1 - 0.05, z + 0.13)], (0, -1, 0), PLAIN, (232, 226, 208))
# the letter for Mr. Finch, in the hole of room 7: it leans out, so that one can read it
x, z = PX0 + 3 * CW + CW / 2, F + PZ0 + CH
d.face([(x - 0.15, Y1 - 0.215, z + 0.014), (x + 0.15, Y1 - 0.215, z + 0.014), (x + 0.15, Y1 - 0.14, z + 0.2), (x - 0.15, Y1 - 0.14, z + 0.2)],
       (0, -1, 0.35), 'ar_hs_art', uv=uv_of('envelope'), light=1.2)
# a clock over the pigeonholes
sign(d, ((PX0 + PX1) / 2, Y1 - 0.03, F + 3.05), (0, -1, 0), 0.6, 0.6, 'clock')
d.solid((PX0, Y1 - 0.22, F + PZ0), (PX1, Y1, F + PZ0 + 4 * CH))
# the lift: two brass doors in a stone frame, a dial above, and the card
LX0, LX1 = 21.5, 23.1
for x0, x1 in ((LX0 - 0.14, LX0), (LX1, LX1 + 0.14)):
    d.box((x0, Y1 - 0.1, F), (x1, Y1, F + 2.45), PLAIN, (190, 176, 150), skip='Y', solid=True)
d.box((LX0 - 0.14, Y1 - 0.12, F + 2.45), (LX1 + 0.14, Y1, F + 2.7), PLAIN, (190, 176, 150), skip='Y')
mid = (LX0 + LX1) / 2
for x0, x1 in ((LX0, mid - 0.006), (mid + 0.006, LX1)):
    d.box((x0, Y1 - 0.04, F), (x1, Y1, F + 2.45), METAL, (196, 160, 92), skip='Yz')
    for k in range(3):
        x = x0 + 0.14 + k * 0.26
        d.box((x, Y1 - 0.052, F + 0.25), (x + 0.04, Y1 - 0.04, F + 2.2), METAL, BRASS, skip='Y')
d.solid((LX0, Y1 - 0.05, F), (LX1, Y1, F + 2.45))
ring = [(mid + 0.34 * math.cos(a), Y1 - 0.125, F + 2.72 + 0.34 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
d.face(ring, (0, -1, 0), METAL, (210, 170, 90))
d.rod((mid, Y1 - 0.135, F + 2.73), (mid - 0.24, Y1 - 0.135, F + 2.93), 0.012, METAL, (30, 28, 26), sides=4)
sign(d, (mid, Y1 - 0.06, F + 1.45), (0, -1, 0), 0.51, 0.34, 'lift')
# the telephone booth of wood, at the right wall
TX0, TY0, TY1 = 26.4, 4.3, 5.4
for y0, y1 in ((TY0, TY0 + 0.07), (TY1 - 0.07, TY1)):
    d.box((TX0, y0, F), (X1, y1, F + 2.3), WOOD, DARK, solid=True, skip='zX')
d.face([(X1 - 0.005, TY0, F), (X1 - 0.005, TY1, F), (X1 - 0.005, TY1, F + 2.3), (X1 - 0.005, TY0, F + 2.3)], (-1, 0, 0), WOOD, DARK, 1.2)
for y0, y1, z0, z1 in ((TY0 + 0.07, TY0 + 0.17, 0, 2.3), (TY1 - 0.17, TY1 - 0.07, 0, 2.3), (TY0 + 0.17, TY1 - 0.17, 2.1, 2.3)):
    d.box((TX0, y0, F + z0), (TX0 + 0.04, y1, F + z1), WOOD, MID, skip='z')
d.box((TX0 - 0.04, TY0 - 0.03, F + 2.3), (X1, TY1 + 0.03, F + 2.42), WOOD, MID, skip='X')
sign(d, (TX0 - 0.043, (TY0 + TY1) / 2, F + 2.36), (-1, 0, 0), 0.66, 0.11, 'phone')
d.box((X1 - 0.16, 4.68, F + 1.1), (X1 - 0.02, 5.02, F + 1.6), METAL, (44, 44, 48), skip='X')
d.box((X1 - 0.19, 4.72, F + 1.4), (X1 - 0.16, 4.82, F + 1.56), METAL, (190, 190, 195), skip='X')
d.rod((X1 - 0.2, 4.93, F + 1.24), (X1 - 0.2, 4.93, F + 1.5), 0.028, PLAIN, (30, 30, 32), sides=6)
d.rod((X1 - 0.2, 4.93, F + 1.24), (X1 - 0.1, 4.82, F + 1.1), 0.008, PLAIN, (30, 30, 32), sides=4, caps=False)
d.box((X1 - 0.34, 4.62, F + 0.9), (X1, 5.08, F + 0.93), WOOD, MID, skip='X')
d.box((26.75, 4.62, F + 0.5), (27.05, 5.08, F + 0.56), PLAIN, (150, 40, 36))
d.rod((26.9, 4.85, F), (26.9, 4.85, F + 0.5), 0.035, METAL, (60, 55, 50), sides=6)
d.solid((TX0 + 0.3, 4.55, F), (X1, 5.15, F + 1.0))
# the tiny bar at the back left
BX0, BX1, BY = 8.1, 11.0, 7.45
d.box((BX0, BY + 0.06, F), (BX1, BY + 0.45, F + 1.02), WOOD, MID, skip='z')
d.box((BX0 - 0.08, BY - 0.06, F + 1.02), (BX1 + 0.08, BY + 0.5, F + 1.08), WOOD, (120, 70, 48))
for k in range(4):
    x = BX0 + 0.1 + k * 0.7
    d.box((x, BY + 0.035, F + 0.18), (x + 0.56, BY + 0.06, F + 0.9), WOOD, DARK, skip='Y')
d.rod((BX0, BY - 0.04, F + 0.2), (BX1, BY - 0.04, F + 0.2), 0.022, METAL, BRASS, sides=6)
d.solid((BX0 - 0.08, BY - 0.06, F), (BX1 + 0.08, BY + 0.5, F + 1.08))
# bottles on two shelves and a cupboard under them
d.box((8.0, Y1 - 0.4, F), (11.2, Y1, F + 0.92), WOOD, DARK, skip='Yz', solid=True)
d.box((8.0, Y1 - 0.02, F + 1.15), (11.2, Y1, F + 2.35), METAL, (130, 140, 140), skip='Y')
GLASSES = ((60, 110, 60), (140, 74, 30), (190, 170, 120), (90, 40, 40), (200, 200, 190))
for j, z in enumerate((F + 1.3, F + 1.8)):
    d.box((8.0, Y1 - 0.2, z - 0.03), (11.2, Y1, z), WOOD, MID, skip='Y')
    for i in range(15):
        x = 8.15 + i * 0.205 + 0.02 * ((i * 7 + j) % 3)
        colour = GLASSES[(i * 3 + j * 2) % 5]
        high = 0.2 + 0.03 * ((i + j) % 3)
        d.rod((x, Y1 - 0.11, z), (x, Y1 - 0.11, z + high), 0.038, PLAIN, colour, sides=5, caps=False)
        d.rod((x, Y1 - 0.11, z + high), (x, Y1 - 0.11, z + high + 0.09), 0.038, PLAIN, colour, sides=5, caps=False, end_radius=0.012)
        d.rod((x, Y1 - 0.11, z + high + 0.085), (x, Y1 - 0.11, z + high + 0.11), 0.015, PLAIN, (60, 40, 30), sides=5)  # its cap
        for low, tall, band, radius in ((0.05, 0.08, (232, 224, 200), 0.04), (0.075, 0.018, (140, 36, 30), 0.041)):    # its label
            d.rod((x, Y1 - 0.11, z + low), (x, Y1 - 0.11, z + low + tall), radius, PLAIN, band, sides=5, caps=False)
# Clean glasses on the cupboard under the shelves: wider at the mouth, seen from inside too.
for i in range(10):
    x, y = 8.25 + 0.13 * (i % 5) + 1.9 * (i // 5), Y1 - 0.24
    d.rod((x, y, F + 0.92), (x, y, F + 0.935), 0.028, PLAIN, (196, 214, 220), sides=6)
    d.rod((x, y, F + 0.92), (x, y, F + 1.04), 0.028, PLAIN, (196, 214, 220), sides=6, caps=False, end_radius=0.04, inside=True)
sign(d, (9.6, Y1 - 0.03, F + 2.75), (0, -1, 0), 0.8, 0.4, 'bar')
for x in (8.6, 9.3, 10.3):
    cup(d, x, BY + 0.2, F + 1.081)
model(d, 'ar_hs_desk')

# ---------------------------------------------------------------------------------------------------- the lobby furniture
o = mesh()
# the runner from the door to the stair and the desk
RUG_Z = F + 0.008
for x0, x1, y0, y1 in ((16.4, 18.0, FRONT + 0.05, 6.9), (18.0, 23.2, 6.0, 6.9)):
    flat(o, x0, x1, y0, y1, RUG_Z, 1, 'mp_motel_carpet1', 1.2, (200, 110, 100))
    for a, b, c, e in ((x0, x1, y0, y0 + 0.07), (x0, x1, y1 - 0.07, y1)):
        if x0 > 17:
            flat(o, a, b, c, e, RUG_Z + 0.002, 1, PLAIN, 1.0, BRASS)
for x in (16.4, 17.93):
    flat(o, x, x + 0.07, FRONT + 0.05, 6.0, RUG_Z + 0.002, 1, PLAIN, 1.0, BRASS)


def rug(x0, x1, y0, y1):
    flat(o, x0, x1, y0, y1, F + 0.006, 1, 'mp_motel_carpet1', 1.4, (96, 60, 60))
    flat(o, x0 + 0.14, x1 - 0.14, y0 + 0.14, y1 - 0.14, F + 0.009, 1, 'mp_motel_carpet1', 1.4, (170, 120, 110))


rug(8.0, 11.6, 1.7, 4.7)
rug(22.6, 26.0, 1.4, 3.9)
table_low(o, 10.05, 3.2, F, 0.62, 0.55)
table_low(o, 24.3, 2.65, F, 0.65, 0.65)
TT = F + 0.461
lying(o, 9.98, 3.15, TT, 0.42, 0.3, (0, 512, 768, 1024), 180, 'ar_hs_photo')
cup(o, 10.25, 3.35, TT)
cup(o, 24.45, 2.8, TT)
o.rod((24.15, 2.55, TT), (24.15, 2.55, TT + 0.025), 0.07, METAL, (170, 170, 175), sides=8)


def chandelier(x, y):
    o.rod((x, y, C0 - 0.75), (x, y, C0), 0.015, METAL, BRASS, sides=4, caps=False)
    o.rod((x, y, C0 - 0.82), (x, y, C0 - 0.72), 0.06, METAL, BRASS, sides=8)
    for k in range(6):
        a = k * math.pi / 3
        u, v = x + 0.45 * math.cos(a), y + 0.45 * math.sin(a)
        o.rod((x, y, C0 - 0.8), (u, v, C0 - 0.86), 0.014, METAL, BRASS, sides=4, caps=False)
        o.rod((u, v, C0 - 0.86), (u, v, C0 - 0.82), 0.045, METAL, BRASS, sides=6)
        o.rod((u, v, C0 - 0.82), (u, v, C0 - 0.66), 0.05, PLAIN, (255, 232, 170), sides=6, end_radius=0.09, inside=True)


chandelier(17.2, 3.2)
chandelier(9.8, 3.4)
chandelier(24.4, 3.2)
# the porter's trolley: a brass frame on four wheels with two cases
CX, CY = 19.85, 1.75
o.box((CX - 0.55, CY - 0.3, F + 0.2), (CX + 0.55, CY + 0.3, F + 0.26), PLAIN, (130, 34, 34))
for dx in (-0.5, 0.5):
    for dy in (-0.25, 0.25):
        o.rod((CX + dx, CY + dy - 0.02, F + 0.08), (CX + dx, CY + dy + 0.02, F + 0.08), 0.08, METAL, (40, 38, 36), sides=8)
        o.rod((CX + dx, CY + dy, F + 0.12), (CX + dx, CY + dy, F + 0.2), 0.02, METAL, BRASS, sides=4)
for dx in (-0.53, 0.53):
    for dy in (-0.27, 0.27):
        o.rod((CX + dx, CY + dy, F + 0.26), (CX + dx, CY + dy, F + 1.5), 0.018, METAL, BRASS, sides=5, caps=False)
    o.rod((CX + dx, CY - 0.27, F + 1.5), (CX + dx, CY + 0.27, F + 1.5), 0.018, METAL, BRASS, sides=5)
o.rod((CX - 0.53, CY, F + 1.5), (CX + 0.53, CY, F + 1.5), 0.018, METAL, BRASS, sides=5)


def case(m, x, y, z, w, dp, h, colour):
    m.box((x - w / 2, y - dp / 2, z), (x + w / 2, y + dp / 2, z + h), WOOD, colour)
    for u in (-w / 4, w / 4):
        m.box((x + u - 0.025, y - dp / 2 - 0.004, z), (x + u + 0.025, y + dp / 2 + 0.004, z + h + 0.004), PLAIN, (70, 44, 30), skip='z')
    m.box((x - 0.07, y - 0.015, z + h), (x + 0.07, y + 0.015, z + h + 0.04), PLAIN, (50, 34, 24), skip='z')


case(o, CX, CY, F + 0.26, 0.8, 0.46, 0.3, (170, 110, 70))
case(o, CX - 0.05, CY, F + 0.56, 0.6, 0.4, 0.22, (110, 130, 120))
o.solid((CX - 0.58, CY - 0.32, F), (CX + 0.58, CY + 0.32, F + 1.5))
# pictures on the side walls and the front piers
framed(o, (X0 + 0.02, 3.2, F + 2.35), (1, 0, 0), 2.0, 1.0, 0)
framed(o, (X1 - 0.02, 2.5, F + 2.35), (-1, 0, 0), 1.6, 0.8, 1)
framed(o, (13.6, FRONT + 0.02, F + 2.2), (0, 1, 0), 1.5, 0.75, 2)
framed(o, (20.9, FRONT + 0.02, F + 2.2), (0, 1, 0), 1.5, 0.75, 3)
# a writing table at the front, for guests: chair, paper, lamp
table_low(o, 21.0, 0.7, F, 1.1, 0.6, 0.75)
lamp_desk(o, 20.65, 0.62, F + 0.751)
flat(o, 20.95, 21.16, 0.58, 0.86, F + 0.752, 1, PLAIN, 1.0, (250, 248, 238))
# a table with the newspapers of the town before the sofa
table_low(o, 13.0, 1.95, F, 1.0, 0.55)
for k, (x, y) in enumerate(((12.78, 1.93), (13.25, 1.98))):
    lying(o, x, y, F + 0.462 + 0.002 * k, 0.42, 0.3, 'csnewspaper', 90 + 12 * k, 'csnewspaper')
# a sideboard under the big picture, with a lamp
o.box((X0, 2.3, F), (X0 + 0.45, 4.1, F + 0.82), WOOD, DARK, solid=True, skip='xz')
for y0 in (2.38, 3.24):
    o.box((X0 + 0.45, y0, F + 0.14), (X0 + 0.47, y0 + 0.78, F + 0.68), WOOD, MID, skip='x')
lamp_desk(o, X0 + 0.24, 2.6, F + 0.82)
lamp_desk(o, X0 + 0.24, 3.8, F + 0.82)
model(o, 'ar_hs_lobby')

# ---------------------------------------------------------------------------------------------------- upstairs: shell
u = mesh()
floor_hole = [(STAIR_TOP, WELL_END, STAIR_Y, Y1)]


def upper_floor(x0, x1, y0, y1, texture, tile, colour):
    for a, b, c, e in rects(x0, x1, y0, y1, floor_hole):
        flat(u, a, b, c, e, F1, 1, texture, tile, colour)
        u.solid((a, c, C0), (b, e, F1))


upper_floor(X0, X1, FRONT, COR[0] - 0.12, WOOD, 1.6, (200, 160, 125))
upper_floor(X0, X1, COR[0] - 0.12, Y1, WOOD, 1.6, (165, 125, 100))
# the runner of the corridor, and the same in the two doorways
flat(u, X0 + 0.1, X1 - 0.1, COR[0] + 0.3, COR[1] - 0.3, F1 + 0.006, 1, 'mp_motel_carpet1', 1.2, (180, 90, 80))
flat(u, ROOM_A[0], ROOM_A[1], FRONT, COR[0] - 0.12, C1, -1, PLAIN, 2.5, (240, 234, 214))
flat(u, ROOM_B[0], ROOM_B[1], FRONT, COR[0] - 0.12, C1, -1, PLAIN, 2.5, (240, 234, 214))
flat(u, X0, X1, COR[0] - 0.12, Y1, C1, -1, PLAIN, 2.5, (232, 224, 200))
u.solid((X0, FRONT, C1), (X1, Y1, C1 + 0.1))


def papered(axis, at, facing, u0, u1, holes=(), colour=(255, 255, 255), deep=0.06):
    wall(u, axis, at, facing, u0, u1, F1, C1, 'ah_wpaper12', holes, 1.4, colour, deep)


upper_holes = [(a, b, *UPPER_WINDOW) for a, b in BAYS]
door_hole = lambda dd: (dd[0], dd[1], F1, F1 + 2.07)
SOUTH_FACE = COR[0] - 0.12
for (x0, x1), colour, dd in ((ROOM_A, (214, 190, 160), A_DOOR), (ROOM_B, (190, 208, 214), B_DOOR)):
    papered(1, FRONT, 1, x0, x1, upper_holes, colour, 0.1)
    papered(0, x0, 1, FRONT, SOUTH_FACE, (), colour, 0.1)
    papered(0, x1, -1, FRONT, SOUTH_FACE, (), colour, 0.1)
    papered(1, SOUTH_FACE, -1, x0, x1, [door_hole(dd)], colour)
    for x, n in ((dd[0], 1), (dd[1], -1)):
        u.face([(x, SOUTH_FACE, F1), (x, COR[0], F1), (x, COR[0], F1 + 2.07), (x, SOUTH_FACE, F1 + 2.07)], (n, 0, 0), WOOD, DARK)
    u.face([(dd[0], SOUTH_FACE, F1 + 2.07), (dd[1], SOUTH_FACE, F1 + 2.07), (dd[1], COR[0], F1 + 2.07), (dd[0], COR[0], F1 + 2.07)], (0, 0, -1), WOOD, DARK)
for i in (0, 1):
    reveal(u, *BAYS[i], *UPPER_WINDOW)
# the third bay belongs to a shut room: its curtain is closed
a, b = BAYS[2]
reveal(u, a, b, *UPPER_WINDOW)
n = 16
for k in range(n):
    x0, x1 = a - 0.02 + k * (b - a + 0.04) / n, a - 0.02 + (k + 1) * (b - a + 0.04) / n
    y0, y1 = (0.17, 0.23) if k % 2 else (0.23, 0.17)
    for facing in (1, -1):
        u.face([(x0, y0, UPPER_WINDOW[0] - 0.05), (x1, y1, UPPER_WINDOW[0] - 0.05), (x1, y1, UPPER_WINDOW[1] + 0.02), (x0, y0, UPPER_WINDOW[1] + 0.02)],
               (0, facing, 0), PLAIN, (186, 150, 100) if k % 2 else (160, 126, 84), light=1.0)


def corridor_wall(axis, at, facing, u0, u1, holes=()):
    """Wood below, wallpaper above."""
    wall(u, axis, at, facing, u0, u1, F1, F1 + 0.95, WOOD, holes, 1.2, DARK, 0.06)
    wall(u, axis, at, facing, u0, u1, F1 + 0.95, C1, 'ah_wpaper12', holes, 1.4, (222, 196, 150), 0.06)
    for a, b, _, _ in rects(u0, u1, 0, 1, [(h[0], h[1], 0, 1) for h in holes]):
        lo, hi = sorted((at, at + facing * 0.025))
        low, high = ((lo, a, F1 + 0.93), (hi, b, F1 + 0.99)) if axis == 0 else ((a, lo, F1 + 0.93), (b, hi, F1 + 0.99))
        u.box(low, high, WOOD, MID, skip=('x' if facing > 0 else 'X') if axis == 0 else ('y' if facing > 0 else 'Y'))


corridor_wall(1, COR[0], 1, X0, X1, [door_hole(A_DOOR), door_hole(B_DOOR)])
corridor_wall(0, X0, 1, COR[0], COR[1])
corridor_wall(0, X1, -1, COR[0], COR[1])
# the back side: closed rooms left of the landing, the stair, closed rooms, the linen closet
LAND = 12.6
corridor_wall(1, COR[1], -1, X0, LAND)
corridor_wall(0, LAND, 1, COR[1], Y1)
corridor_wall(1, Y1, -1, LAND, STAIR_TOP)
corridor_wall(0, WELL_END, -1, STAIR_Y, Y1)
wall(u, 1, Y1, -1, STAIR_TOP, WELL_END, F1, C1, 'ah_wpaper12', (), 1.4, (222, 196, 150))
corridor_wall(1, COR[1], -1, WELL_END, X1, [door_hole(LINEN)])
u.face([(WELL_END, COR[1], F1), (WELL_END, STAIR_Y, F1), (WELL_END, STAIR_Y, C1), (WELL_END, COR[1], C1)], (-1, 0, 0), WOOD, DARK)
u.solid((LAND - 0.1, COR[1], F1), (LAND, Y1, C1))
# the linen closet
CL0, CL1, CL_Y = 21.3, 23.5, 8.9
wall(u, 0, CL0, 1, COR[1] + 0.06, CL_Y, F1, C1, PLAIN, (), 2.0, SAGE)
wall(u, 0, CL1, -1, COR[1] + 0.06, CL_Y, F1, C1, PLAIN, (), 2.0, SAGE)
wall(u, 1, CL_Y, -1, CL0, CL1, F1, C1, PLAIN, (), 2.0, SAGE)
wall(u, 1, COR[1] + 0.06, 1, CL0, CL1, F1, C1, PLAIN, [door_hole(LINEN)], 2.0, SAGE, 0)
for x, n in ((LINEN[0], 1), (LINEN[1], -1)):
    u.face([(x, COR[1], F1), (x, COR[1] + 0.06, F1), (x, COR[1] + 0.06, F1 + 2.07), (x, COR[1], F1 + 2.07)], (n, 0, 0), WOOD, DARK)
u.face([(LINEN[0], COR[1], F1 + 2.07), (LINEN[1], COR[1], F1 + 2.07), (LINEN[1], COR[1] + 0.06, F1 + 2.07), (LINEN[0], COR[1] + 0.06, F1 + 2.07)], (0, 0, -1), WOOD, DARK)
for z in (0.35, 0.8, 1.25, 1.7):
    u.box((CL0, CL_Y - 0.42, F1 + z), (CL1, CL_Y, F1 + z + 0.03), WOOD, LIGHT, skip='Y')
    x = CL0 + 0.06
    k = 0
    while x < CL1 - 0.45:
        high = 0.08 + 0.05 * ((k + int(z * 4)) % 4)
        colour = ((245, 245, 238), (245, 245, 238), (190, 210, 225), (235, 215, 205))[(k + int(z * 3)) % 4]
        u.box((x, CL_Y - 0.38, F1 + z + 0.03), (x + 0.4, CL_Y - 0.03, F1 + z + 0.03 + high), PLAIN, colour, skip='zY')
        x, k = x + 0.45, k + 1
u.solid((CL0, CL_Y - 0.42, F1), (CL1, CL_Y, F1 + 1.9))
sign(u, (LINEN[1] + 0.36, COR[1] - 0.03, F1 + 1.55), (0, -1, 0), 0.4, 0.16, 'label')
# the closed doors with their numbers
for x, y, facing, number in ((8.4, COR[1], -1, 209), (11.0, COR[1], -1, 210), (20.1, COR[1], -1, 206), (25.4, COR[1], -1, 207),
                             (21.9, COR[0], 1, 203), (25.0, COR[0], 1, 204)):
    closed_door(u, x, y, facing, number)
sign(u, (A_DOOR[1] + 0.3, COR[0] + 0.035, F1 + 1.65), (0, 1, 0), 0.24, 0.12, 201)
sign(u, (B_DOOR[1] + 0.3, COR[0] + 0.035, F1 + 1.65), (0, 1, 0), 0.24, 0.12, 202)
# lamps of the corridor and the rooms: a glass bowl under the ceiling
for x, y in ((9.5, 6.75), (15.5, 6.6), (21.0, 6.75), (25.5, 6.75), (10.2, 3.0), (17.4, 3.0), (22.4, 8.3)):
    u.rod((x, y, C1 - 0.14), (x, y, C1), 0.1, PLAIN, (255, 238, 190), sides=8, end_radius=0.2)
framed(u, (X0 + 0.02, (COR[0] + COR[1]) / 2, F1 + 1.6), (1, 0, 0), 0.9, 0.45, 2)
framed(u, (X1 - 0.02, (COR[0] + COR[1]) / 2, F1 + 1.6), (-1, 0, 0), 0.9, 0.45, 3)
framed(u, (16.3, Y1 - 0.02, F1 + 1.7), (0, -1, 0), 1.4, 0.7, 0)
model(u, 'ar_hs_upper')

# ---------------------------------------------------------------------------------------------------- the rooms upstairs
r = mesh()
# the room of Mr. Finch: the bed with its head at the left wall
r.box((7.0, 0.75, F1 + 0.001), (7.06, 2.85, F1 + 1.15), WOOD, DARK, skip='x')
# table with a hot plate and a kettle, beside the bed at the back
def table(m, x0, x1, y0, y1, z, high=0.74, colour=MID):
    m.box((x0, y0, z + high - 0.035), (x1, y1, z + high), WOOD, colour)
    for x in (x0 + 0.03, x1 - 0.08):
        for y in (y0 + 0.03, y1 - 0.08):
            m.box((x, y, z), (x + 0.05, y + 0.05, z + high - 0.035), WOOD, DARK, skip='zZ')
    m.solid((x0, y0, z), (x1, y1, z + high))


table(r, 9.3, 10.4, SOUTH_FACE - 0.6, SOUTH_FACE - 0.02, F1)
T = F1 + 0.741
r.box((9.4, 5.3, T), (9.8, 5.66, T + 0.07), METAL, (90, 90, 95))
r.rod((9.6, 5.48, T + 0.07), (9.6, 5.48, T + 0.08), 0.12, METAL, (40, 30, 30), sides=10)
r.rod((9.6, 5.48, T + 0.085), (9.6, 5.48, T + 0.26), 0.09, METAL, (200, 205, 210), sides=8, end_radius=0.06)
r.rod((9.6, 5.39, T + 0.16), (9.6, 5.32, T + 0.24), 0.012, METAL, (200, 205, 210), sides=4)
cup(r, 10.0, 5.4, T)
r.rod((10.2, 5.45, T), (10.2, 5.45, T + 0.14), 0.05, PLAIN, (150, 60, 40), sides=7)
# his desk at the right wall, with the note, a photograph of June and a lamp
table(r, ROOM_A[1] - 0.62, ROOM_A[1] - 0.02, 1.5, 2.8, F1, colour=DARK)
lying(r, 12.95, 2.15, T + 0.002, 0.24, 0.16, 'note', 180)
lamp_desk(r, 13.05, 2.6, T)
r.box((13.0, 1.61, T), (13.08, 1.77, T + 0.23), METAL, BRASS)
sign(r, (12.997, 1.69, T + 0.11), (-1, 0, 0), 0.13, 0.2, (768, 512, 1024, 938), 'ar_hs_photo')
for k, colour in enumerate(((120, 44, 40), (50, 70, 100), (70, 90, 60))):
    r.box((12.75, 2.38, T + 0.035 * k), (12.95, 2.66, T + 0.035 * (k + 1)), PLAIN, colour)
# the calendar that nobody has turned, over the desk, and pictures of a long life
sign(r, (ROOM_A[1] - 0.015, 3.05, F1 + 1.5), (-1, 0, 0), 0.5, 0.4, 'calendar')
framed(r, (ROOM_A[1] - 0.02, 2.0, F1 + 1.55), (-1, 0, 0), 0.6, 0.3, 3, 0.03)
framed(r, (7.02, 1.8, F1 + 1.75), (1, 0, 0), 0.9, 0.45, 0, 0.04)
for k, (y, z, w) in enumerate(((3.5, 1.75, 0.5), (4.2, 1.45, 0.4), (4.2, 1.95, 0.36))):
    framed(r, (7.02, y, F1 + z), (1, 0, 0), w, w * 0.6, (1, 2, 3)[k], 0.03)
# cases that he never unpacked
case(r, 7.4, 5.35, F1, 0.7, 0.42, 0.26, (150, 100, 66))
case(r, 7.38, 5.35, F1 + 0.3, 0.62, 0.38, 0.2, (110, 76, 52))
r.solid((7.0, 5.1, F1), (7.8, SOUTH_FACE, F1 + 0.55))
# a small radio that is silent, on a stool beside his chair
r.box((9.6, 0.45, F1 + 0.5), (10.0, 0.75, F1 + 0.54), WOOD, DARK)
r.rod((9.8, 0.6, F1), (9.8, 0.6, F1 + 0.5), 0.035, WOOD, DARK, sides=6)
r.rod((9.8, 0.6, F1), (9.8, 0.6, F1 + 0.03), 0.17, WOOD, DARK, sides=8)
r.box((9.66, 0.52, F1 + 0.541), (9.94, 0.68, F1 + 0.72), WOOD, (170, 116, 74))
r.box((9.69, 0.68, F1 + 0.57), (9.82, 0.684, F1 + 0.69), METAL, (80, 70, 60), skip='y')
r.solid((9.6, 0.45, F1), (10.0, 0.75, F1 + 0.7))
flat(r, 8.6, 12.0, 1.0, 4.2, F1 + 0.008, 1, 'mp_motel_carpet1', 1.4, (150, 130, 100))
# thirty years of newspapers, tied with string
for x, y, high in ((11.15, 5.45, 0.55), (11.6, 5.4, 0.38), (12.75, 0.6, 0.7), (12.25, 0.55, 0.3)):
    for k in range(int(high / 0.09)):
        dx, dy = 0.02 * ((k * 5) % 3 - 1), 0.02 * ((k * 3) % 3 - 1)
        z = F1 + 0.09 * k
        r.box((x - 0.21 + dx, y - 0.15 + dy, z), (x + 0.21 + dx, y + 0.15 + dy, z + 0.082), PLAIN,
              ((214, 204, 170), (188, 176, 140))[k % 2], skip='zZ')
        r.face([(x - 0.21 + dx, y - 0.15 + dy, z + 0.082), (x + 0.21 + dx, y - 0.15 + dy, z + 0.082), (x + 0.21 + dx, y + 0.15 + dy, z + 0.082),
                (x - 0.21 + dx, y + 0.15 + dy, z + 0.082)], (0, 0, 1), 'csnewspaper', (228, 218, 186), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    top = F1 + 0.09 * int(high / 0.09)
    r.box((x - 0.012, y - 0.175, F1), (x + 0.012, y + 0.175, top), PLAIN, (110, 84, 50), skip='z')
    r.solid((x - 0.23, y - 0.17, F1), (x + 0.23, y + 0.17, F1 + high))
# his coat and hat on hooks beside the desk
X = ROOM_A[1]
r.box((X - 0.05, 3.6, F1 + 1.72), (X - 0.002, 4.85, F1 + 1.8), WOOD, DARK, skip='X')
COAT, SIDE = (176, 136, 88), (138, 106, 68)
shape = ((0.62, 0.27), (1.15, 0.2), (1.5, 0.23), (1.66, 0.19), (1.74, 0.07))       # height and half width, from the hem up
for (z0, w0), (z1, w1) in zip(shape, shape[1:]):
    front = [(X - 0.17, 3.92 - w0, F1 + z0), (X - 0.17, 3.92 + w0, F1 + z0), (X - 0.14, 3.92 + w1, F1 + z1), (X - 0.14, 3.92 - w1, F1 + z1)]
    r.face(front, (-1, 0, 0), PLAIN, COAT, 0.6)
    for k, (a, b) in enumerate(((0, 3), (1, 2))):
        side = [front[a], front[b], (X - 0.01, front[b][1], front[b][2]), (X - 0.01, front[a][1], front[a][2])]
        r.face(side, (0, -1 if k == 0 else 1, 0), PLAIN, SIDE, 0.6)
for away in (-1, 1):                                                                 # the sleeves hang beside it
    r.rod((X - 0.11, 3.92 + away * 0.2, F1 + 1.63), (X - 0.12, 3.92 + away * 0.33, F1 + 0.98), 0.075, PLAIN, SIDE, sides=7,
          end_radius=0.055)
    r.face([(X - 0.172, 3.92 + away * 0.012, F1 + 1.36), (X - 0.15, 3.92 + away * 0.15, F1 + 1.6), (X - 0.145, 3.92 + away * 0.05, F1 + 1.73)],
           (-1, 0, 0), PLAIN, (110, 82, 50), 0.6)                                      # the collar
for z in (0.95, 1.12, 1.29):
    r.box((X - 0.176, 3.93, F1 + z), (X - 0.17, 3.96, F1 + z + 0.03), PLAIN, (60, 44, 28), skip='X')

r.rod((X - 0.14, 4.6, F1 + 1.72), (X - 0.14, 4.6, F1 + 1.74), 0.18, PLAIN, (90, 76, 56), sides=10)
r.rod((X - 0.14, 4.6, F1 + 1.74), (X - 0.14, 4.6, F1 + 1.86), 0.105, PLAIN, (90, 76, 56), sides=10, end_radius=0.085)
r.rod((X - 0.14, 4.6, F1 + 1.755), (X - 0.14, 4.6, F1 + 1.785), 0.11, PLAIN, (40, 30, 24), sides=10, caps=False)

# a wall shelf with what he has collected: tins, a model of a boat, a vase
r.box((8.7, SOUTH_FACE - 0.24, F1 + 1.45), (10.9, SOUTH_FACE - 0.01, F1 + 1.49), WOOD, MID)
for k, (x, rad, high, colour) in enumerate(((8.85, 0.06, 0.16, (170, 60, 50)), (9.02, 0.06, 0.12, (70, 100, 130)), (9.2, 0.05, 0.22, (200, 170, 90)),
                                            (10.55, 0.07, 0.3, (60, 110, 100)), (10.75, 0.05, 0.14, (180, 180, 170)))):
    r.rod((x, SOUTH_FACE - 0.12, F1 + 1.49), (x, SOUTH_FACE - 0.12, F1 + 1.49 + high), rad, PLAIN, colour, sides=7)
r.box((9.45, SOUTH_FACE - 0.18, F1 + 1.49), (10.25, SOUTH_FACE - 0.08, F1 + 1.57), WOOD, DARK)
r.rod((9.85, SOUTH_FACE - 0.13, F1 + 1.57), (9.85, SOUTH_FACE - 0.13, F1 + 1.95), 0.008, WOOD, LIGHT, sides=4)
r.face([(9.86, SOUTH_FACE - 0.13, F1 + 1.63), (10.18, SOUTH_FACE - 0.13, F1 + 1.63), (9.86, SOUTH_FACE - 0.13, F1 + 1.92)], (0, -1, 0), PLAIN, (240, 236, 220))
r.face([(9.84, SOUTH_FACE - 0.13, F1 + 1.66), (9.56, SOUTH_FACE - 0.13, F1 + 1.66), (9.84, SOUTH_FACE - 0.13, F1 + 1.86)], (0, -1, 0), PLAIN, (240, 236, 220))
# slippers by the bed
for y in (3.0, 3.18):
    r.box((8.3, y, F1), (8.56, y + 0.11, F1 + 0.06), PLAIN, (120, 40, 40), skip='z')
framed(r, (10.0, SOUTH_FACE - 0.012, F1 + 2.35), (0, -1, 0), 1.0, 0.5, 1, 0.04)
framed(r, (7.02, 2.9, F1 + 2.1), (1, 0, 0), 0.4, 0.3, 0, 0.03)

# the room that the maid is cleaning: a stripped bed, the sheets on the floor, a bucket and a mop
x0, x1, y0, y1 = 18.3, 20.38, 1.2, 2.75
r.box((x0, y0, F1 + 0.18), (x1, y1, F1 + 0.3), WOOD, DARK)
for k in range(11):
    a, b = y0 + 0.03 + k * (y1 - y0 - 0.06) / 11, y0 + 0.03 + (k + 1) * (y1 - y0 - 0.06) / 11
    r.box((x0 + 0.03, a, F1 + 0.3), (x1 - 0.08, b, F1 + 0.5), PLAIN, (236, 230, 212) if k % 2 else (150, 164, 190),
          skip='z' + ('y' if k else '') + ('Y' if k < 10 else ''))
r.box((x1 - 0.06, y0, F1), (x1, y1, F1 + 1.05), WOOD, DARK)
for x, y in ((x0 + 0.04, y0 + 0.04), (x0 + 0.04, y1 - 0.1)):
    r.box((x, y, F1), (x + 0.06, y + 0.06, F1 + 0.18), WOOD, DARK)
r.solid((x0, y0, F1), (x1, y1, F1 + 0.55))
r.box((19.2, 1.45, F1 + 0.521), (19.75, 1.95, F1 + 0.66), PLAIN, (250, 250, 245))


def bundle(m, x, y, z, rad, high, colour):
    """A heap of linen, thrown down: two uneven rings and a top."""
    turn = np.arange(9) * math.pi / 4.5
    low = [(x + rad * (1 + 0.25 * math.sin(3 * a)) * math.cos(a), y + rad * (1 + 0.25 * math.cos(2 * a)) * math.sin(a), z + 0.01) for a in turn]
    mid = [(x + rad * (0.66 + 0.2 * math.cos(5 * a)) * math.cos(a + 0.3), y + rad * (0.66 + 0.2 * math.sin(4 * a)) * math.sin(a + 0.3),
            z + high * (0.62 + 0.3 * math.sin(2 * a + 1))) for a in turn]
    top = (x + 0.05, y - 0.03, z + high * 0.75)
    for k in range(9):
        j = (k + 1) % 9
        out = (math.cos(turn[k] + 0.4), math.sin(turn[k] + 0.4), 0.7)
        shade = lambda f: tuple(int(c * f) for c in colour)
        m.face([low[k], low[j], mid[j]], out, PLAIN, shade(0.86 + 0.06 * (k % 3)))
        m.face([low[k], mid[j], mid[k]], out, PLAIN, shade(0.95 - 0.05 * (k % 2)))
        m.face([mid[k], mid[j], top], (0, 0, 1), PLAIN, shade(1.0 - 0.09 * (k % 3)))


bundle(r, 18.0, 3.6, F1, 0.45, 0.34, (240, 240, 232))
bundle(r, 18.5, 4.0, F1, 0.3, 0.24, (195, 212, 228))
r.rod((16.9, 1.7, F1), (16.9, 1.7, F1 + 0.3), 0.14, METAL, (150, 160, 170), sides=9, end_radius=0.17)
r.rod((17.0, 1.75, F1 + 0.05), (17.45, 2.15, F1 + 1.3), 0.015, WOOD, LIGHT, sides=5)
r.rod((17.0, 1.75, F1 + 0.04), (16.93, 1.68, F1 + 0.2), 0.04, PLAIN, (210, 206, 190), sides=6, end_radius=0.09)
r.face([(16.3, 4.15, F1), (16.75, 4.15, F1), (16.75, 4.3, F1 + 0.55), (16.3, 4.3, F1 + 0.55)], (0, -1, 0.3), 'ar_hs_art', uv=uv_of('cleaning'))
r.face([(16.75, 4.45, F1), (16.3, 4.45, F1), (16.3, 4.3, F1 + 0.55), (16.75, 4.3, F1 + 0.55)], (0, 1, 0.3), 'ar_hs_art', uv=uv_of('cleaning'))
r.solid((16.3, 4.15, F1), (16.75, 4.45, F1 + 0.55))
framed(r, (14.42, 2.5, F1 + 1.6), (1, 0, 0), 0.8, 0.4, 2, 0.03)
# the door of this room stands open against the wall
r.box((B_DOOR[0] - 0.04, SOUTH_FACE - 0.9, F1 + 0.02), (B_DOOR[0], SOUTH_FACE - 0.01, F1 + 2.04), WOOD, MID, solid=True)
r.rod((B_DOOR[0], SOUTH_FACE - 0.82, F1 + 1.02), (B_DOOR[0] + 0.06, SOUTH_FACE - 0.82, F1 + 1.02), 0.025, METAL, BRASS, sides=6)
# the maid's cart in the corridor
MX0, MX1, MY0, MY1 = 16.6, 17.8, COR[1] - 0.55, COR[1] - 0.1
for z in (0.18, 0.55, 0.92):
    r.box((MX0, MY0, F1 + z), (MX1, MY1, F1 + z + 0.03), METAL, (150, 155, 160))
for x in (MX0, MX1 - 0.03):
    for y in (MY0, MY1 - 0.03):
        r.box((x, y, F1 + 0.1), (x + 0.03, y + 0.03, F1 + 0.92), METAL, (120, 124, 130), skip='zZ')
        r.rod((x + 0.015, y - 0.005, F1 + 0.05), (x + 0.015, y + 0.035, F1 + 0.05), 0.05, PLAIN, (35, 35, 38), sides=7)
for k, (x, z) in enumerate(((16.65, 0.58), (17.05, 0.58), (17.42, 0.58), (16.65, 0.95), (17.02, 0.95))):
    r.box((x, MY0 + 0.05, F1 + z), (x + 0.33, MY1 - 0.05, F1 + z + 0.11 + 0.03 * (k % 2)), PLAIN, ((245, 245, 238), (190, 212, 228))[k % 2], skip='z')
for k, colour in enumerate(((60, 130, 80), (200, 70, 60), (220, 180, 50))):
    r.rod((17.45 + 0.11 * k, MY0 + 0.2, F1 + 0.95), (17.45 + 0.11 * k, MY0 + 0.2, F1 + 1.15), 0.04, PLAIN, colour, sides=6, end_radius=0.02)
r.box((MX1, MY0 + 0.04, F1 + 0.2), (MX1 + 0.04, MY1 - 0.04, F1 + 0.85), 'mp_motel_carpet1', (190, 190, 200), 0.6)
r.solid((MX0, MY0, F1), (MX1 + 0.04, MY1, F1 + 1.15))
model(r, 'ar_hs_rooms')

# ---------------------------------------------------------------------------------------------------- furniture of the game
FRONTS = {'-y': 270, '-x': 180, '+y': 90}


def put(number, x, y, z, look, front='-y', solid=True):
    """A model of the game with its middle at (x, y), whose front looks to `look` degrees of the room."""
    t = frame.game(number, x, y, z, spin=(look - FRONTS[front]) % 360)
    if solid:
        w, dp, h = t.size
        if t.collision is None or not (len(t.collision.boxes) or len(t.collision.t) or len(t.collision.spheres)):
            extra.solid((x - w / 2, y - dp / 2, z), (x + w / 2, y + dp / 2, z + min(h, 1.0)))
    return t


extra = mesh()
# two armchairs that face each other on the left, two on the right
put(2369, 8.45, BY + 0.24, F + 1.08, 270, solid=False)  # the till of the bar, with its keys to the barman
put(1711, 8.5, 3.2, F, 0)
put(1711, 11.3, 3.2, F, 180)
put(1729, 23.3, 2.65, F, 0)
put(1729, 25.35, 2.65, F, 180)
# palms and plants
put(2011, 15.2, 1.0, F, 270, solid=False)
put(2010, 19.0, 1.0, F, 270, solid=False)
put(2011, 26.7, 0.95, F, 270, solid=False)
put(2001, 7.6, 1.0, F, 270, solid=False)
for x, y in ((15.2, 1.0), (19.0, 1.0), (26.7, 0.95), (7.6, 1.0)):
    extra.solid((x - 0.2, y - 0.2, F), (x + 0.2, y + 0.2, F + 1.2))
# bar stools
for x in (8.6, 9.55, 10.5):
    extra.rod((x, 6.95, F), (x, 6.95, F + 0.04), 0.19, METAL, BRASS, sides=9)
    extra.rod((x, 6.95, F + 0.04), (x, 6.95, F + 0.7), 0.035, METAL, BRASS, sides=6, caps=False)
    extra.rod((x, 6.95, F + 0.25), (x, 6.95, F + 0.27), 0.13, METAL, BRASS, sides=8)
    extra.rod((x, 6.95, F + 0.7), (x, 6.95, F + 0.79), 0.17, PLAIN, (130, 30, 30), sides=9)
    extra.solid((x - 0.17, 6.78, F), (x + 0.17, 7.12, F + 0.79))
# the sofa by the front pier looks into the lobby, and the chair of the writing table looks at it
put(1757, 13.0, 0.95, F, 90)
put(1720, 21.0, 1.4, F, 270)
# the chair of the night porter behind the desk
put(1720, 26.95, 8.65, F, 180)
# Mr. Finch: bed, wardrobe, shelf, the chair by the window and the chair at his desk
frame.game(1794, 8.24, 1.8, F1, spin=90)
extra.solid((7.05, 0.85, F1), (9.45, 2.75, F1 + 0.6))
put(1735, 10.4, 1.75, F1, 270)
put(1720, 12.2, 2.15, F1, 0)
put(1742, 8.2, SOUTH_FACE - 0.22, F1, 270, solid=False)
extra.solid((7.48, SOUTH_FACE - 0.42, F1), (8.92, SOUTH_FACE, F1 + 1.9))
# the maid's room: a wardrobe and a chair
put(1741, 19.45, SOUTH_FACE - 0.42, F1, 270)
put(1720, 15.2, 0.95, F1, 0)
model(extra, 'ar_hs_extra')

# ---------------------------------------------------------------------------------------------------- outside
w = mesh()
w.box((DOOR[0] - 0.75, -0.16, DOOR[2] + 0.14), (DOOR[1] + 0.75, -0.06, DOOR[2] + 0.66), WOOD, DARK)
sign(w, (MIDDLE, -0.163, DOOR[2] + 0.4), (0, -1, 0), 2.9, 0.48, 'hotel')
p.wall_sign([w.part()], ARCADE, name='ar_hs_sign').rows = frame.rows

# ---------------------------------------------------------------------------------------------------- doors
p.door('portal', L(MIDDLE - 0.95, 0.12, F), YAW)
p.door('portal', L(MIDDLE + 0.95, 0.12, F), YAW + 180)
p.door('panel', L(A_DOOR[0] - 0.03, COR[0] - 0.06, F1), YAW)

# ---------------------------------------------------------------------------------------------------- the checks
stairs.add(p, L(RAMP_LOW, (STAIR_Y + Y1) / 2, F), L(RAMP_HIGH, (STAIR_Y + Y1) / 2, F1), Y1 - STAIR_Y, STEPS)
for a, b in BAYS:
    p.opening((a, -0.02, GROUND_WINDOW[0]), (b, FRONT, GROUND_WINDOW[1]), axis=1, degrees=YAW, around=ARCADE)
    p.opening((a, -0.02, UPPER_WINDOW[0]), (b, FRONT, UPPER_WINDOW[1]), axis=1, degrees=YAW, around=ARCADE)
p.opening((DOOR[0], -0.36, F), (DOOR[1], FRONT, DOOR[2]), axis=1, degrees=YAW, around=ARCADE)

GOALS = {'inside the door': (17.2, 1.3, F), 'in the lobby': (17.2, 4.0, F), 'at the left chairs': (9.8, 4.6, F),
         'at the right chairs': (24.3, 4.1, F), 'at the bar': (9.5, 6.3, F), 'behind the bar': (9.5, 8.4, F),
         'before the desk': (24.6, 6.4, F), 'behind the desk': (24.6, 8.4, F), 'at the lift': (22.2, 8.4, F),
         'at the telephone': (25.8, 4.85, F), 'at the big picture': (7.9, 4.8, F), 'under the stair': (15.0, 6.6, F),
         'top of the stair': (13.3, 8.4, F1), 'in the corridor': (18.5, 6.4, F1), 'the far end': (26.5, 6.7, F1),
         'at the linen': (22.4, 8.1, F1), 'the room of Mr. Finch': (11.6, 3.6, F1), 'at his desk': (11.5, 2.6, F1),
         'the room being cleaned': (15.8, 3.0, F1), 'by the stripped bed': (17.6, 1.0, F1)}
p.goals = {n: W(x, y, z + 0.2) for n, (x, y, z) in GOALS.items()}
EYES = [W(x, y, z) for x, y, z in ((17.2, 1.2, 1.8), (17.2, 4.5, 1.8), (9.5, 2.0, 1.8), (9.5, 6.2, 1.8), (13.0, 8.4, 1.8),
                                   (24.3, 4.2, 1.8), (24.5, 1.2, 1.8), (26.6, 6.3, 1.8), (22.3, 7.4, 1.8), (12.0, 3.0, 1.8), (20.5, 3.0, 1.8),
                                   (11.5, 4.0, F1 + 1.65), (8.6, 4.0, F1 + 1.65), (16.0, 3.0, F1 + 1.65), (17.5, 1.2, F1 + 1.65), (12.4, 6.7, F1 + 1.65),
                                   (19.5, 6.7, F1 + 1.65), (25.0, 6.7, F1 + 1.65), (13.2, 8.4, F1 + 1.65), (22.4, 8.0, F1 + 1.65))]
p.street = W(MIDDLE, -2.5, 0.3)

# ---------------------------------------------------------------------------------------------------- the zone and the people
def point(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(W(x, y, z))


def zone_box(x):
    """An upright box of the world inside the turned room: the largest square that fits between the front and back walls, at x."""
    half = (Y1 - FRONT) / 2 / (abs(math.cos(math.radians(YAW))) + abs(math.sin(math.radians(YAW))))
    middle = W(x, (FRONT + Y1) / 2, 0)
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (middle[0] - half, middle[1] - half, middle[2] - 0.2, middle[0] + half, middle[1] + half,
                                                middle[2] + C1)


# several boxes that overlap, from one end of the room to the other
BOXES = [zone_box(x) for x in np.linspace(X0 + 4.5, X1 - 4.5, 6)]
p.ini = '''[Indoor.HotelSF]
%s
Out1=%s
Out2=%s
NameText=Hotel Palisade
Sky=4
Windows=1
''' % ('\n'.join('Box%s=%s' % (i + 1 if i else '', box) for i, box in enumerate(BOXES)), point(X0, FRONT, 0), point(X1, Y1, C1))

h = life.Home(p)


def walkpoint(name, x, y, z=F):
    h.point(name, *L(x, y, z))


def spot(name, at_point, x, y, look, action, z=F, up=0.0):
    a = math.radians(look + YAW)
    h.spot(name, at_point, tuple(L(x, y, 0)[:2]), (math.cos(a), math.sin(a)), action, L(0, 0, z)[2], up=up)


walkpoint('street', MIDDLE, -1.6, 0.0)
walkpoint('door', MIDDLE, 1.6)
walkpoint('lobby', MIDDLE, 6.3)
walkpoint('left', 12.6, 5.6)
walkpoint('chair', 9.35, 4.6)
walkpoint('bar', 12.4, 6.4)
walkpoint('right', 26.85, 6.2)
walkpoint('gap', 26.85, 7.8)
walkpoint('gap back', 26.35, 8.2)
walkpoint('desk', 24.6, 8.3)
walkpoint('east', 22.4, 6.6)
walkpoint('foot', 22.4, 8.45)
walkpoint('top', 13.2, 8.45, F1)
walkpoint('landing', 13.2, 6.7, F1)
walkpoint('a door', 12.45, 6.7, F1)
walkpoint('a in', 12.45, 5.0, F1)
walkpoint('a room', 11.4, 3.9, F1)
walkpoint('a side', 11.3, 1.4, F1)
walkpoint('a window', 11.15, 0.9, F1)
walkpoint('b door', 15.48, 6.6, F1)
walkpoint('b room', 15.5, 3.6, F1)
walkpoint('cart', 18.6, 6.45, F1)
walkpoint('linen', 22.4, 6.7, F1)
walkpoint('in linen', 22.4, 7.95, F1)
h.link('street', 'door', 'lobby', 'left', 'chair')
h.link('left', 'bar')
h.link('lobby', 'east', 'right', 'gap', 'gap back', 'desk')
h.link('east', 'foot', 'top', 'landing', 'a door', 'a in', 'a room', 'a side', 'a window')
h.link('landing', 'b door', 'b room')
h.link('b door', 'cart', 'linen', 'in linen')
spot('clerk', 'desk', 24.3, 8.1, 270, 'stand')
spot('porter', 'gap back', 26.95, 8.65, 180, 'sit', up=0.08)
spot('armchair', 'chair', 8.55, 3.2, 0, 'lounge', up=-0.05)
spot('window chair', 'a window', 10.4, 1.72, 270, 'sit', F1, 0.08)
spot('bar', 'bar', 11.55, 7.1, 140, 'talk')
spot('sheets', 'b room', 17.9, 2.0, 0, 'wash', F1)
spot('linen', 'in linen', 22.4, 8.1, 90, 'look', F1)
spot('sleep', 'a room', 8.24, 1.95, 90, 'sleep_left', F1, -0.11)
spot('cart', 'cart', 18.25, 7.05, 180, 'stand', F1)
h.away_during('SCRASH3')
h.away(*L(-0.8, -3.0, 0.0))
h.away(*L(33.5, -2.0, 0.0))
h.person(17, 'man', {7: 'clerk', 19: 'out'})
h.person(9, 'woman', {8: 'sheets', 10: ('linen', 'cart'), 11: 'sheets', 13: ('cart', 'linen'), 16: 'out'})
h.person(15, 'man', {8: 'window chair', 11: 'armchair', 13: 'window chair', 17: 'bar', 19: 'armchair', 23: 'sleep'})
h.person(57, 'man', {0: 'porter', 7: 'out', 19: 'porter'})


def look(eye, target, size=(800, 500), fov=80, **kw):
    return scene.picture(p.things(), W(*eye), W(*target), size, fov, **kw)


def plan(cut_z, size=(1600, 1000)):
    """From straight above, with the arcade at the bottom."""
    centre = (17.2, 4.6)
    up = W(0, 1, 0) - W(0, 0, 0)
    return scene.picture(p.things(), W(*centre, 30.0 + cut_z), W(*centre, 0.0), size, 40, cut=W(0, 0, cut_z)[2], up=tuple(up), swings=p)


def write(image, name):
    path = os.path.join(p.save(), name)
    image.save(path + '.new.png')
    os.replace(path + '.new.png', path)


VIEWS = {'front_out': ((17.2, -13.0, 2.2), (17.2, 0.0, 3.4), 75), 'out_left': ((5.0, -8.0, 2.0), (16.0, 0.0, 3.5), 75),
         'out_door': ((17.6, -5.0, 1.7), (17.0, 1.0, 1.8), 70), 'out_window': ((10.2, -2.6, 1.7), (9.0, 3.0, 1.0), 75),
         'out_upper': ((14.0, -11.0, 2.0), (12.0, 0.5, 6.0), 70),
         'in': ((17.2, 0.8, 1.9), (17.6, 9.0, 1.6), 95), 'lobby_left': ((15.5, 6.6, 2.0), (8.0, 1.5, 0.9), 85),
         'lobby_right': ((18.8, 5.8, 2.0), (26.0, 2.0, 0.9), 85), 'desk': ((22.6, 4.6, 1.9), (25.4, 9.0, 1.4), 70),
         'letter': ((24.95, 7.9, 2.1), (24.8, 9.25, 1.75), 60), 'desk_top': ((24.7, 6.35, 2.1), (24.6, 7.3, 1.2), 70),
         'bar': ((11.9, 4.6, 1.9), (8.8, 9.0, 1.2), 70), 'stair': ((23.5, 5.0, 2.0), (15.5, 8.6, 2.6), 85),
         'lift': ((22.3, 6.4, 1.8), (22.3, 9.25, 1.6), 70), 'phone': ((24.0, 5.6, 1.8), (27.4, 4.7, 1.2), 70),
         'back_to_door': ((17.0, 6.8, 2.0), (17.5, 0.0, 1.6), 100),
         'top': ((13.0, 8.4, F1 + 1.7), (20.0, 6.6, F1 + 0.8), 90), 'corridor': ((8.0, 6.7, F1 + 1.7), (20.0, 6.6, F1 + 1.1), 85),
         'corridor_back': ((26.8, 6.6, F1 + 1.7), (16.0, 6.9, F1 + 1.0), 85), 'cart': ((19.4, 6.2, F1 + 1.7), (16.0, 7.2, F1 + 0.7), 80),
         'finch': ((12.6, 5.0, F1 + 1.8), (8.4, 1.4, F1 + 0.6), 90), 'finch_desk': ((10.2, 4.2, F1 + 1.75), (13.3, 1.9, F1 + 0.9), 75),
         'finch_note': ((12.1, 2.2, F1 + 1.45), (13.1, 2.1, F1 + 0.8), 60), 'finch_back': ((12.2, 0.8, F1 + 1.75), (8.4, 5.4, F1 + 0.7), 90),
         'maid': ((14.8, 4.3, F1 + 1.8), (18.8, 1.8, F1 + 0.6), 90), 'linen': ((22.4, 6.1, F1 + 1.7), (22.4, 9.0, F1 + 1.0), 75)}


def seats_from_above(name, x, y, z):
    up = W(0, 1, 0) - W(0, 0, 0)
    return scene.picture(p.things(), W(x, y, z + 3.2), W(x, y, z), (800, 500), 55, cut=W(0, 0, z + 1.9)[2], up=tuple(up))


def views(which):
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name), exist_ok=True)
    for name in which:
        if name == 'plans':
            write(plan(3.9), 'plan_ground.png')
            write(plan(F1 + 2.4), 'plan_upper.png')
        elif name == 'seats':
            out = Image.new('RGB', (1600, 1500))
            for i, (x, y, z) in enumerate(((9.9, 3.2, F), (24.3, 2.7, F), (13.0, 1.4, F), (26.4, 8.5, F), (11.3, 2.0, F1), (21.0, 1.1, F))):
                out.paste(seats_from_above(str(i), x, y, z), (800 * (i % 2), 500 * (i // 2)))
            write(out, 'seats.png')
        else:
            eye, target, fov = VIEWS[name]
            write(look(eye, target, (1600, 1000), fov), 'view_%s.png' % name)


def progress():
    out = Image.new('RGB', (1600, 900), (20, 20, 20))
    for i, name in enumerate(('out_left', 'lobby_left', 'desk', 'finch')):
        eye, target, fov = VIEWS[name]
        out.paste(look(eye, target, (400, 360), fov), (400 * i, 0))
    out.paste(plan(3.9, (800, 540)), (0, 360))
    out.paste(plan(F1 + 2.4, (800, 540)), (800, 360))
    write(out, 'progress.png')


if __name__ == '__main__':
    # The kit's pictures take "draw both sides" from the models of the game only. The game also does it for ours.
    assets.models()[pane.number] = (pane.name, pane.archive, 300.0, 0x200004, '')
    for thing in p.things():     # txd fails when two threads unpack the same new texture
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])
    if '--views' in sys.argv:
        p.save()
        views(sys.argv[sys.argv.index('--views') + 1].split(','))
    else:
        problems = p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save(), 'numbers used:', p.used)
        if '--quick' not in sys.argv:
            progress()
