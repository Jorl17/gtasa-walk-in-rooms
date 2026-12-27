"""The General Store of Dillimore: dry goods, canned food, work clothes, boots and seeds, with a feed room and a store room.

The building is 20 x 21 m with windows on all four sides. An old couple run the store: she stands at the till and he sits by the
stove in the middle of the floor, where people talk. The sales floor is the eastern two thirds. Behind a board wall are the feed
room, the office of the couple, where they also eat, and the store room with the two back doors. The teleport led to the 24/7 room X7_11C, which no script
uses."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import pictures
import scene
import sets
import txd
from place import Place

p = Place('ShopDillimore', 'sw_block10', (822, -557), 18760, shared=True)
building = p.building

# Frame of the building: it is not turned. +x is the main street with the door, z is the height over the pavement.
F = 0.03                                   # the floor of the rooms
H = 3.5 - F                                # the ceiling, over the floor. The roof is at 4.0
X0, X1, Y0, Y1 = -9.70, 9.25, -9.95, 9.95  # inner faces of the outer walls
PART, THICK = -3.975, 0.15                 # the board wall behind the counter
SPLIT = 1.60                               # between the office (south) and the store room (north)
OFFICE = -2.35                             # between the feed room (south) and the office
OFFICE_WAY = (-5.75, -4.65)                # the open way from the feed room to the office
# Outer faces of the building behind which each opening ends.
FACE_E, FACE_W, FACE_N, FACE_S = 9.65, -10.01, 10.32, -10.32
# The openings that the building shows, as (from, to) along the wall. Heights are over the floor.
FRONT_WINDOWS = ((-4.70, -1.93), (1.93, 7.82))
SIDE_WINDOW = (0.45, 7.21)                 # north and south
WEST_WINDOWS = ((-8.44, -5.65), (-1.78, 1.01))
SILL, HEAD = 0.53 - F, 2.75 - F
WEST_SILL, WEST_HEAD = 1.23 - F, 2.77 - F
FRONT_DOOR = (-7.075, -5.235)              # two leaves of 0.95 m, which cover 3 cm on each side
FREIGHT_DOOR = (4.415, 6.255)              # the double door at the back
SIDE_DOOR = (-5.44, -4.55)                 # the small door at the north
ROOM_WAY = (6.72, 7.76)                    # the open way from the sales floor to the store room
FEED_WAY = (-9.30, -7.60)                  # the open way to the feed room
LEAF = 2.07                                # the height of an opening for a door of 2.10 m


# ---------------------------------------------------------------------------------------------------- textures
for archive, names in (('sw_farm1', ('boardwalk_la', 'sw_barnwood1')), ('cj_barb', ('ab_panel_woodgrime',)),
                       ('cj_ammo', ('cj_darkwood', 'cj_canvas2')), ('ab_trukstpa', ('mp_diner_wood', 'knot_wood128')),
                       ('contachou1_lae2', ('cj_floral', 'curtain_sink2', 'ah_cheapredcarpet')),
                       ('dr_gsnew', ('mp_cloth_subwall', 'mp_motel_carpet1')), ('svcunthoose', ('ah_carpet5kb',))):
    for name in names:
        p.texture(name, like=(archive, name))
FLOOR, BOARDS, PANEL, BEAM, CANVAS = 'boardwalk_la', 'sw_barnwood1', 'ab_panel_woodgrime', 'cj_darkwood', 'cj_canvas2'
CLOTHS = ('cj_floral', 'mp_cloth_subwall', 'mp_motel_carpet1', 'curtain_sink2', 'ah_cheapredcarpet', 'cj_canvas2', 'ah_carpet5kb')


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def aged(image, seed):
    noise = np.random.default_rng(seed).normal(0, 6, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image.convert('RGB')) + noise, 0, 255).astype(np.uint8))


def sign(name, size, background, texts, border=None, face='arialbd', seed=1):
    """texts: (middle of the line as a share of the height, text, letter height as a share, colour)."""
    w, h = size
    picture = Image.new('RGB', size, background)
    d = ImageDraw.Draw(picture)
    inset = max(3, h // 40)
    if border:
        d.rectangle((inset, inset, w - 1 - inset, h - 1 - inset), outline=border, width=inset)
    margin = max(w // 20, 3 * inset)
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while d.textlength(text, font=font(s, face)) > w - 2 * margin:
            s -= 1
        left, top, right, bottom = d.textbbox((w / 2, y * h), text, font=font(s, face), anchor='mm')
        assert left >= margin - 1 and top >= 2 * inset and bottom <= h - 2 * inset, (name, text, 'runs over the border')
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, aged(picture, seed))


SLATE, CHALK, GOLD = (38, 46, 42), (230, 228, 214), (232, 200, 120)
CREAM, RED, INK, GREEN = (234, 224, 196), (136, 38, 28), (44, 34, 28), (40, 74, 52)
sign('sd_board', (1024, 512), SLATE, [(0.14, 'DILLIMORE GENERAL STORE', .15, GOLD), (0.34, 'FLOUR 25 lb  $6      SUGAR 5 lb  $2', .11, CHALK),
     (0.50, 'COFFEE  $3          BEANS  45c', .11, CHALK), (0.66, 'LAMP OIL  $2        NAILS 30c a lb', .11, CHALK),
     (0.85, 'EGGS FROM FERN RIDGE', .11, GOLD)], border=(128, 90, 52), seed=2)
sign('sd_yard', (512, 128), CREAM, [(0.36, 'YARD GOODS', .46, RED), (0.76, 'cotton $1.25 a yard', .22, INK)], border=RED)
sign('sd_boots', (512, 128), GREEN, [(0.36, 'WORK BOOTS', .46, CREAM), (0.76, 'all sizes  $24', .22, GOLD)], border=CREAM)
sign('sd_feed', (512, 128), CREAM, [(0.36, 'FEED & SEED', .48, GREEN), (0.76, 'we deliver on Fridays', .20, INK)], border=GREEN)
sign('sd_staff', (256, 64), CREAM, [(0.5, 'STORE ROOM', .46, RED)], border=RED)
sign('sd_stove', (256, 128), (244, 238, 214), [(0.24, 'Please do not', .19, INK), (0.48, 'spit on the stove.', .19, INK),
     (0.76, 'IT HISSES.', .22, RED)], face='Inkfree')
sign('sd_checkers', (256, 128), (244, 238, 214), [(0.24, 'CHECKERS', .22, INK), (0.52, 'leave the pieces', .17, INK),
     (0.76, 'as they are', .17, INK)], face='Inkfree', seed=3)
sign('sd_cat', (256, 128), (244, 238, 214), [(0.24, 'Do not feed', .22, INK), (0.50, 'the cat.', .22, INK),
     (0.77, 'She helps herself.', .19, RED)], face='Inkfree', seed=4)
sign('sd_tally', (512, 256), SLATE, [(0.20, 'FRIDAY DELIVERY', .15, GOLD), (0.45, 'sent:  12 cases', .15, CHALK),
     (0.66, 'counted:  11', .15, CHALK), (0.87, 'HAROLD ??', .14, CHALK)], border=(128, 90, 52), face='Inkfree', seed=5)
for name, text, under, seed in (('sd_oats', 'OATS', '8c a lb', 6), ('sd_corn', 'CRACKED CORN', '7c a lb', 7), ('sd_rye', 'WINTER RYE', 'seed  12c', 9)):
    sign(name, (256, 128), (222, 196, 140), [(0.32, text, .28, INK), (0.73, under, .24, RED)], border=INK, seed=seed)
sign('sd_tag', (256, 128), (222, 196, 140), [(0.30, 'LAYER MASH', .30, INK), (0.72, '50 lb   $5', .30, RED)], border=INK)
sign('sd_tag2', (256, 128), (222, 196, 140), [(0.30, 'SWEET FEED', .30, INK), (0.72, '50 lb   $6', .30, RED)], border=INK)
sign('sd_aisle', (256, 128), (222, 196, 140), [(0.30, 'CANNED SOUP', .28, INK), (0.72, '3 for $1', .30, RED)], border=INK)
sign('sd_aisle2', (256, 128), (222, 196, 140), [(0.30, 'PRESERVES', .30, INK), (0.72, 'home made  $2', .24, RED)], border=INK)
sign('sd_boot_box', (256, 128), (164, 126, 82), [(0.28, 'STOCKMAN', .30, INK), (0.57, 'work boot', .20, INK), (0.80, 'size 10', .18, INK)], border=INK)
sign('sd_boot_box2', (256, 128), (164, 126, 82), [(0.28, 'STOCKMAN', .30, INK), (0.57, 'work boot', .20, INK), (0.80, 'size 8', .18, INK)], border=INK)
sign('sd_seed_head', (512, 128), GREEN, [(0.5, 'GARDEN SEEDS  15c', .46, CREAM)], border=CREAM)


def bulletin():
    """The cork board by the door, with notes that people pinned on it."""
    board = aged(Image.new('RGB', (512, 384), (160, 120, 76)), 5)
    d = ImageDraw.Draw(board)
    d.rectangle((0, 0, 511, 383), outline=(92, 62, 40), width=14)
    for (x, y, w, h), paper, lines, face, angle in (
            ((34, 30, 210, 150), (240, 236, 220), ('HAY FOR SALE', 'first cutting', '$3 a bale', 'ask at the till'), 'arialbd', 3),
            ((270, 24, 206, 130), (238, 222, 140), ('LOST DOG', 'brown, one ear', 'answers to Duke'), 'Inkfree', -4),
            ((40, 204, 220, 150), (214, 228, 236), ('CHURCH SUPPER', 'Saturday 6 pm', 'bring a dish'), 'arialbd', -2),
            ((282, 182, 196, 166), (240, 236, 220), ('QUILT CIRCLE', 'Tuesdays', 'at the store', 'by the stove'), 'Inkfree', 4)):
        note = Image.new('RGBA', (w, h), paper + (255,))
        n = ImageDraw.Draw(note)
        for i, text in enumerate(lines):
            size = 26
            while n.textlength(text, font=font(size, face)) > 0.86 * w:
                size -= 1
            n.text((w / 2, 30 + i * (h - 44) / len(lines)), text, font=font(size, face), fill=INK, anchor='mm')
        n.ellipse((w / 2 - 6, 4, w / 2 + 6, 16), fill=RED)
        note = note.rotate(angle, expand=True, resample=Image.BICUBIC)
        board.paste(note, (x, y), note)
    return board


p.texture('sd_bulletin', bulletin().resize((512, 512), Image.LANCZOS))


def packets():
    """A rack of seed packets: each has a picture of the flowers of the game and its name."""
    flowers = txd.decode(txd.load('dr_gsnew')['mp_flowerbush']).convert('RGB')
    names = ('ZINNIA', 'ASTER', 'POPPY', 'PHLOX', 'COSMOS', 'DAHLIA')
    sheet = Image.new('RGB', (512, 512), (104, 74, 48))
    d = ImageDraw.Draw(sheet)
    for row in range(4):
        for i in range(6):
            x, y = 6 + i * 84, 6 + row * 126
            k = (i + row * 2) % 6
            crop = flowers.crop((20 + 30 * k, 10 + 24 * ((k + row) % 4), 140 + 30 * k, 130 + 24 * ((k + row) % 4))).resize((68, 66))
            r, g, b = crop.split()
            crop = Image.merge('RGB', ((r, g, b), (r, r, b), (r, b, g))[k % 3])
            d.rectangle((x, y, x + 76, y + 114), fill=CREAM)
            sheet.paste(crop, (x + 4, y + 26))
            d.text((x + 38, y + 13), names[k], font=font(14), fill=INK, anchor='mm')
            d.text((x + 38, y + 103), '15c', font=font(14), fill=RED, anchor='mm')
        d.rectangle((0, 122 + row * 126, 511, 130 + row * 126), fill=(70, 48, 30))
    return aged(sheet, 6)


p.texture('sd_packets', packets())


def pressed_tin():
    """One square of a painted tin ceiling."""
    tile = Image.new('RGB', (128, 128), (214, 205, 178))
    d = ImageDraw.Draw(tile)
    for inset, light, dark in ((2, (236, 228, 204), (170, 160, 134)), (14, (232, 224, 198), (180, 170, 144)), (40, (238, 230, 206), (172, 162, 136))):
        d.line((inset, 127 - inset, inset, inset, 127 - inset, inset), fill=light, width=4)
        d.line((inset, 127 - inset, 127 - inset, 127 - inset, 127 - inset, inset), fill=dark, width=4)
    d.ellipse((52, 52, 76, 76), outline=(170, 160, 134), width=4)
    return aged(tile, 7)


p.texture('sd_tin', pressed_tin(), plain=True)
checks = Image.new('RGB', (64, 64), (52, 46, 42))
for i in range(8):
    for j in range(8):
        if (i + j) % 2:
            ImageDraw.Draw(checks).rectangle((8 * i, 8 * j, 8 * i + 7, 8 * j + 7), fill=(170, 60, 44))
p.texture('sd_squares', checks, plain=True)
p.texture('sd_iron', aged(Image.new('RGB', (64, 64), (46, 44, 42)), 8), plain=True)

def old_photo(name, caption, eye, target):
    """An old photo of the county, from the map of the game."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'ShopDillimore', name + '.png')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pictures.photo(eye, target, (480, 400), radius=200, fov=58, old=True).save(path)
    card = Image.new('RGB', (512, 512), (232, 224, 204))
    card.paste(Image.open(path).convert('RGB'), (16, 16))
    d = ImageDraw.Draw(card)
    size = 40
    while d.textlength(caption, font=font(size, 'segoepr')) > 460:
        size -= 1
    d.text((256, 462), caption, font=font(size, 'segoepr'), fill=(70, 46, 28), anchor='mm')
    return p.texture(name, card)


old_photo('sd_photo1', 'Main Street, Dillimore', (850, -520, 24), (806, -560, 17))
old_photo('sd_photo2', 'The road out of town', (760, -500, 30), (700, -540, 17))

# ---------------------------------------------------------------------------------------------------- the rooms
shell = sets.Set(p, 'shell', (0, 0, F), -90, 1)     # its mesh has x and y of the building and z over the floor
m = shell.mesh
IRON, TAN, WOODEN = 'sd_iron', (222, 200, 160), 'mp_diner_wood'
LOWER = 1.0                                          # the height of the panelling


def wall(axis, at, start, end, side, holes=(), top=H, solid=True):
    """A face across `axis` at `at`, from start to end on the other axis. side: 1 or -1, where the room is. holes: (from, to,
    low, high). Panelling below, whitewashed boards above."""
    normal = np.zeros(3)
    normal[axis] = side

    def point(s, z):
        q = [0.0, 0.0, z]
        q[axis], q[1 - axis] = at, s
        return q

    stops = sorted({start, end} | {x for h in holes for x in h[:2] if start < x < end})
    layers = ((0.0, LOWER, PANEL, 1.4, (255, 235, 220)), (LOWER, LOWER + 0.07, BEAM, 1.0, (215, 180, 150)),
              (LOWER + 0.07, top, BOARDS, 2.4, (255, 242, 214)))
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for low, high, texture, tile, colour in layers:
            for z0, z1 in ([(low, high)] if not hole else [(low, min(high, hole[2])), (max(low, hole[3]), high)]):
                if z1 - z0 > 0.002:
                    m.face([point(s, z0), point(e, z0), point(e, z1), point(s, z1)], normal, texture, colour, tile=tile,
                           light=0.93 if axis else 0.86)
        if solid:
            for z0, z1 in ([(0, top)] if not hole else [(0, hole[2]), (hole[3], top)]):
                if z1 - z0 > 0.002:
                    low, high = point(s, z0), point(e, z1)
                    low[axis], high[axis] = sorted((at, at - side * 0.06))
                    m.solid(low, high)


def windows(spans, low=SILL, high=HEAD):
    return [(a, b, low, high) for a, b in spans]


# The outer walls. The sales floor and the back rooms have their own lengths of the north and south walls.
wall(0, X1, Y0, Y1, -1, windows(FRONT_WINDOWS) + [(*FRONT_DOOR, 0.0, LEAF)])
wall(0, X0, Y0, Y1, 1, windows(WEST_WINDOWS, WEST_SILL, WEST_HEAD) + [(*FREIGHT_DOOR, 0.0, LEAF)])
wall(1, Y1, X0, X1, -1, windows((SIDE_WINDOW,)) + [(*SIDE_DOOR, 0.0, LEAF)])
wall(1, Y0, X0, X1, 1, windows((SIDE_WINDOW,)))
# The board wall behind the counter, and the wall between the two back rooms.
BOARD_HOLES = [(*FEED_WAY, 0.0, 2.45), (*ROOM_WAY, 0.0, 2.2)]
wall(0, PART + THICK, Y0, Y1, 1, BOARD_HOLES)
wall(0, PART, Y0, Y1, -1, BOARD_HOLES)
wall(1, SPLIT + 0.06, X0, PART, 1)
wall(1, SPLIT - 0.06, X0, PART, -1)
OFFICE_HOLE = [(*OFFICE_WAY, 0.0, 2.2)]
wall(1, OFFICE + 0.05, X0, PART, 1, OFFICE_HOLE)
wall(1, OFFICE - 0.05, X0, PART, -1, OFFICE_HOLE)
for x, face in zip(OFFICE_WAY, (1, -1)):
    m.face([(x, OFFICE - 0.05, 0), (x, OFFICE + 0.05, 0), (x, OFFICE + 0.05, 2.2), (x, OFFICE - 0.05, 2.2)], (face, 0, 0), BEAM, (215, 180, 150))
m.face([(OFFICE_WAY[0], OFFICE - 0.05, 2.2), (OFFICE_WAY[1], OFFICE - 0.05, 2.2), (OFFICE_WAY[1], OFFICE + 0.05, 2.2),
        (OFFICE_WAY[0], OFFICE + 0.05, 2.2)], (0, 0, -1), BEAM, (215, 180, 150))
for a, b, z0, z1 in BOARD_HOLES:
    for y in (a, b):
        face = 1 if y == a else -1
        m.face([(PART, y, 0), (PART + THICK, y, 0), (PART + THICK, y, z1), (PART, y, z1)], (0, face, 0), BEAM, (215, 180, 150))
    m.face([(PART, a, z1), (PART + THICK, a, z1), (PART + THICK, b, z1), (PART, b, z1)], (0, 0, -1), BEAM, (215, 180, 150))
    for x in (PART - 0.025, PART + THICK):
        for y0, y1, low, high in ((a - 0.09, a, 0, z1 + 0.1), (b, b + 0.09, 0, z1 + 0.1), (a, b, z1, z1 + 0.1)):
            m.box((x, y0, low), (x + 0.025, y1, high), BEAM, (200, 160, 130))


def floor(x0, x1, y0, y1, texture=FLOOR, colour=(255, 232, 196), tile=2.2):
    m.face([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], (0, 0, 1), texture, colour, tile=tile)
    m.solid((x0, y0, -0.12), (x1, y1, 0))


floor(PART + THICK, X1, Y0, Y1)
floor(X0, PART, Y0, Y1, colour=(190, 172, 148))
floor(PART, PART + THICK, FEED_WAY[0], FEED_WAY[1])
floor(PART, PART + THICK, *ROOM_WAY)
for x0, x1, texture, colour in ((X0, PART, BOARDS, (200, 178, 140)), (PART + THICK, X1, 'sd_tin', (255, 252, 240))):
    m.face([(x0, Y0, H), (x1, Y0, H), (x1, Y1, H), (x0, Y1, H)], (0, 0, -1), texture, colour, tile=1.2 if texture == 'sd_tin' else 2.4, light=1.05)
# Beams across the sales floor, on posts.
for y in (-4.8, 0.0, 4.8):
    m.box((PART + THICK, y - 0.11, H - 0.24), (X1, y + 0.11, H), BEAM, (205, 170, 135), skip='Z')
POSTS = [(x, y) for x in (0.2, 5.9) for y in (-4.8, 4.8)]
for x, y in POSTS:
    m.box((x - 0.09, y - 0.09, 0), (x + 0.09, y + 0.09, H - 0.24), BEAM, (225, 190, 150), solid=True)


def lining(axis, inner, outer, span, painted, height):
    """The frame of a door from the wall of the room to the face of the building, with a floor. axis: across the wall. span: our
    opening. painted: the edges of the door that the building shows, which the frame reaches."""
    a, b = sorted((inner, outer))
    for s0, s1, z0, z1 in ((painted[0] - 0.01, span[0], 0, height), (span[1], painted[1] + 0.01, 0, height),
                           (painted[0] - 0.01, painted[1] + 0.01, height, height + 0.04)):
        low, high = [0, 0, z0 - F if z0 == 0 else z0], [0, 0, z1]
        low[axis], high[axis] = a, b
        low[1 - axis], high[1 - axis] = s0, s1
        m.box(low, high, BEAM, (215, 180, 150), solid=True)
    low, high = [0, 0, -F], [0, 0, 0]
    low[axis], high[axis] = a, b
    low[1 - axis], high[1 - axis] = span[0], span[1]
    m.box(low, high, BEAM, (200, 170, 140), skip='z')      # the threshold, down to the pavement
    m.solid(low, high)


lining(0, X1 - 0.012, 9.565, FRONT_DOOR, (-7.14, -5.17), LEAF)
lining(0, X0 + 0.012, -9.795, FREIGHT_DOOR, (4.33, 6.34), LEAF)
lining(1, Y1 - 0.012, 10.575, SIDE_DOOR, (-5.55, -4.44), LEAF)
# Over the two large doors a steel panel, up to the top of the painted doors.
for x0, x1, span, top, sides in ((9.44, 9.565, (-7.16, -5.16), 2.39 - F, (-1, 1)), (-9.86, -9.795, (4.32, 6.35), 2.41 - F, (-1, 1))):
    m.box((x0, span[0], LEAF + 0.03), (x1, span[1], top), sets.STEEL, (165, 170, 176))
    m.solid((x0, span[0], LEAF + 0.03), (x1, span[1], top))

# ---------------------------------------------------------------------------------------------------- what we build ourselves


def board(axis, at, side, along, z, width, height, texture, frame=True, light=1.15):
    """A sign on a wall across `axis` at `at`, facing to `side`."""
    a0, a1, z0, z1 = along - width / 2, along + width / 2, z - height / 2, z + height / 2

    def point(s, h, depth):
        q = [0.0, 0.0, h]
        q[axis], q[1 - axis] = at + side * depth, s
        return q

    low, high = point(a0 - 0.04, z0 - 0.04, 0.0), point(a1 + 0.04, z1 + 0.04, 0.025)
    if frame:
        low[axis], high[axis] = sorted((low[axis], high[axis]))
        m.box(low, high, BEAM, (210, 170, 135))
    depth = 0.028 if frame else 0.006
    normal = [0, 0, 0]
    normal[axis] = side
    m.face([point(a0, z0, depth), point(a1, z0, depth), point(a1, z1, depth), point(a0, z1, depth)], normal, texture, fit=True, light=light)


def table(x0, y0, x1, y1, height, top=WOODEN, colour=(255, 230, 200)):
    m.box((x0, y0, height - 0.06), (x1, y1, height), top, colour)
    for x in (x0 + 0.04, x1 - 0.11):
        for y in (y0 + 0.04, y1 - 0.11):
            m.box((x, y, 0), (x + 0.07, y + 0.07, height - 0.06), BEAM, (210, 170, 135))
    m.solid((x0, y0, 0), (x1, y1, height))


def bench(x0, y0, x1, y1, back):
    """A plank bench. back: the side of the back rest, 'x', 'X', 'y' or 'Y'."""
    m.box((x0, y0, 0.40), (x1, y1, 0.46), WOODEN, (255, 225, 190))
    for x in (x0 + 0.05, x1 - 0.13):
        for y in (y0 + 0.05, y1 - 0.13):
            m.box((x, y, 0), (x + 0.08, y + 0.08, 0.40), BEAM, (200, 165, 130))
    low, high = [x0, y0, 0.66], [x1, y1, 0.92]
    axis, side = 'xy'.index(back.lower()), back.isupper()
    if side:
        low[axis] = high[axis] - 0.05
    else:
        high[axis] = low[axis] + 0.05
    m.box(low, high, WOODEN, (235, 205, 170))
    other = 1 - axis
    for s in ((x0, y0)[other] + 0.08, (x1, y1)[other] - 0.13):
        a, b = list(low), list(high)
        a[other], b[other], a[2], b[2] = s, s + 0.05, 0.46, 0.66
        m.box(a, b, BEAM, (200, 165, 130))
    m.solid((x0, y0, 0), (x1, y1, 0.46))
    m.solid((low[0], low[1], 0.46), (high[0], high[1], 0.92))


def barrel(x, y, height=0.86, radius=0.30):
    for z0, z1, r0, r1 in ((0, height * 0.3, radius * 0.86, radius), (height * 0.3, height * 0.7, radius, radius),
                           (height * 0.7, height, radius, radius * 0.86)):
        m.rod((x, y, z0), (x, y, z1), r0, PANEL, (240, 205, 170), sides=8, caps=False, end_radius=r1)
    for z, r in ((0.12, radius * 0.95), (height - 0.16, radius * 0.95)):
        m.rod((x, y, z), (x, y, z + 0.04), r, IRON, (120, 118, 114), sides=8, caps=False)
    m.face([(x + radius * 0.86 * math.cos(a), y + radius * 0.86 * math.sin(a), height) for a in np.arange(8) * math.pi / 4], (0, 0, 1),
           WOODEN, (235, 205, 170))
    m.solid((x - radius, y - radius, 0), (x + radius, y + radius, height))


# The pot-bellied stove in the middle of the floor, on a plate of iron, with its pipe to the ceiling.
STOVE = (2.6, 0.6)
sx, sy = STOVE
m.box((sx - 0.65, sy - 0.65, 0), (sx + 0.65, sy + 0.65, 0.02), IRON, (150, 146, 138))
for dx, dy in ((-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)):
    m.rod((sx + dx, sy + dy, 0.02), (sx + dx * 0.7, sy + dy * 0.7, 0.20), 0.03, IRON, sides=6)
for z0, z1, r0, r1 in ((0.18, 0.24, 0.27, 0.27), (0.24, 0.45, 0.24, 0.34), (0.45, 0.68, 0.34, 0.31), (0.68, 0.90, 0.31, 0.19),
                       (0.90, 0.98, 0.19, 0.19), (0.98, 1.03, 0.25, 0.25)):
    m.rod((sx, sy, z0), (sx, sy, z1), r0, IRON, sides=8, end_radius=r1)
m.rod((sx, sy, 1.03), (sx, sy, H), 0.085, IRON, (210, 205, 200), sides=10, caps=False)
m.rod((sx, sy, H - 0.04), (sx, sy, H), 0.16, IRON, sides=12)
# its door, on the east side, with the glow of the fire behind three slots
m.box((sx + 0.30, sy - 0.13, 0.42), (sx + 0.35, sy + 0.13, 0.64), IRON, (190, 186, 180))
for z in (0.47, 0.52, 0.57):
    m.face([(sx + 0.352, sy - 0.08, z), (sx + 0.352, sy + 0.08, z), (sx + 0.352, sy + 0.08, z + 0.022), (sx + 0.352, sy - 0.08, z + 0.022)],
           (1, 0, 0), 'ah_carpet5kb', (255, 170, 60), light=1.38)
m.solid((sx - 0.34, sy - 0.34, 0), (sx + 0.36, sy + 0.34, 1.03))
# a coal scuttle and split logs beside it
for k, (dx, dy) in enumerate(((-0.56, 0.38), (-0.56, 0.52), (-0.55, 0.45))):
    z = 0.02 + 0.07 + (0.11 if k == 2 else 0)
    m.rod((sx + dx - 0.2, sy + dy, z), (sx + dx + 0.12, sy + dy, z), 0.065, 'knot_wood128', (200, 165, 125), sides=7)
board(0, sx + 0.09, 1, sy, 1.75, 0.34, 0.17, 'sd_stove', frame=False)   # the note, tied to the pipe
m.face([(sx + 0.094, sy - 0.17, 1.665), (sx + 0.094, sy + 0.17, 1.665), (sx + 0.094, sy + 0.17, 1.835), (sx + 0.094, sy - 0.17, 1.835)], (-1, 0, 0),
       'sd_tin')                                           # the back of the note
# Two benches, and a barrel with a checkerboard between two of the seats.
EAST_BENCH, NORTH_BENCH = (4.20, -0.35, 4.70, 1.55), (1.55, 2.35, 3.45, 2.85)
bench(*EAST_BENCH, 'X')
bench(*NORTH_BENCH, 'Y')
BARREL = (1.05, 1.95)
barrel(*BARREL, height=0.66, radius=0.27)
m.face([(BARREL[0] + a * 0.22, BARREL[1] + b * 0.22, 0.672) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 0, 1), 'sd_squares', fit=True,
       light=1.15)
for i, j in ((0, 0), (2, 0), (4, 0), (1, 1), (5, 1), (3, 3), (2, 6), (6, 6), (7, 7), (5, 7)):
    x, y = BARREL[0] - 0.1925 + 0.055 * i, BARREL[1] - 0.1925 + 0.055 * j
    m.rod((x, y, 0.672), (x, y, 0.688), 0.022, IRON if j < 4 else 'sd_tin', sides=6)

# The bolts of cloth on their rack against the board wall, and the cutting table.
WALL = PART + THICK
for z in (0.55, 1.05, 1.55, 2.05):
    m.box((WALL, 3.10, z), (WALL + 0.42, 6.60, z + 0.04), WOODEN, (225, 195, 160))
for y in (3.10, 4.25, 5.40, 6.55):
    m.box((WALL, y, 0), (WALL + 0.42, y + 0.05, 2.09), BEAM, (210, 170, 135))
rng = np.random.default_rng(4)
for level, z in enumerate((0.59, 1.09, 1.59, 2.09)):
    y, k = 3.18, level * 2
    while y < 6.42:
        if not (4.20 < y + 0.07 < 4.34 or 5.35 < y + 0.07 < 5.49):
            thick, long = rng.uniform(0.09, 0.14), rng.uniform(0.32, 0.40)
            if y + thick < 6.53 and not (y < 4.25 < y + thick or y < 5.40 < y + thick):
                cloth = CLOTHS[k % len(CLOTHS)]
                m.box((WALL + 0.02, y, z), (WALL + long, y + thick, z + thick * 1.5), cloth, (255, 255, 255), tile=0.5, skip='xz')
                k += 3
            y += thick + 0.015
        else:
            y += 0.1
m.solid((WALL, 3.10, 0), (WALL + 0.42, 6.60, 2.09))
board(0, WALL, 1, 4.85, 2.68, 1.5, 0.375, 'sd_yard')
TABLE = (-1.75, 3.50, -0.85, 6.10)
table(*TABLE, 0.90)
for y, cloth in ((3.65, 'cj_floral'), (3.95, 'mp_cloth_subwall'), (4.25, 'curtain_sink2')):
    m.box((TABLE[0] + 0.08, y, 0.90), (TABLE[2] - 0.08, y + 0.22, 0.98), cloth, tile=0.5, skip='z')
m.box((TABLE[0] + 0.12, 5.05, 0.90), (TABLE[2] - 0.12, 5.80, 0.905), 'mp_motel_carpet1', tile=0.5, skip='z')   # cloth, unrolled
m.box((TABLE[0] + 0.05, 5.80, 0.90), (TABLE[2] - 0.05, 5.98, 0.99), 'mp_motel_carpet1', tile=0.5, skip='z')
m.box((TABLE[2] - 0.08, 4.75, 0.90), (TABLE[2] - 0.04, 5.68, 0.915), 'knot_wood128', (255, 230, 150))           # the yardstick

# The boots, in their boxes, on a low stand. The sizes are in two stacks.
BOOTS = (1.50, 8.05, 4.70, 8.55)
table(*BOOTS, 0.45)
for i in range(8):
    x = BOOTS[0] + 0.05 + 0.40 * i
    for level in range((3, 2, 3, 3, 2, 3, 2, 3)[i]):
        z = 0.45 + 0.155 * level
        face = {'y': dict(texture='sd_boot_box' if i < 4 else 'sd_boot_box2', fit=True, colour=(255, 255, 255)),
                'Y': dict(texture='sd_boot_box' if i < 4 else 'sd_boot_box2', fit=True, colour=(255, 255, 255))}
        m.box((x, 8.10, z), (x + 0.32, 8.50, z + 0.15), 'chipboard_256128', (215, 180, 140), skip='z', faces=face)
m.solid((BOOTS[0], 8.10, 0.45), (BOOTS[2], 8.50, 0.93))
for x in (BOOTS[0] + 0.02, BOOTS[2] - 0.06):
    m.box((x, 8.28, 0.45), (x + 0.04, 8.32, 1.55), BEAM)
m.box((BOOTS[0] + 0.55, 8.27, 1.20), (BOOTS[2] - 0.55, 8.33, 1.55), BEAM)
for y, side in ((8.265, -1), (8.335, 1)):
    xs = (BOOTS[0] + 0.62, BOOTS[2] - 0.62)
    m.face([(xs[0], y, 1.22), (xs[1], y, 1.22), (xs[1], y, 1.53), (xs[0], y, 1.53)], (0, side, 0), 'sd_boots', fit=True, light=1.15)
m.box((BOOTS[0] + 0.02, 8.28, 1.36), (BOOTS[0] + 0.55, 8.32, 1.40), BEAM)
m.box((BOOTS[2] - 0.55, 8.28, 1.36), (BOOTS[2] - 0.02, 8.32, 1.40), BEAM)

# The seed rack on the wall between the front windows, and the board where people pin their notes.
m.box((X1 - 0.10, -0.95, 0.55), (X1, 0.05, 1.75), BEAM, (210, 170, 135))
m.face([(X1 - 0.102, -0.90, 0.60), (X1 - 0.102, 0.0, 0.60), (X1 - 0.102, 0.0, 1.70), (X1 - 0.102, -0.90, 1.70)], (-1, 0, 0), 'sd_packets', fit=True,
       light=1.15)
board(0, X1, -1, -0.45, 2.02, 1.2, 0.30, 'sd_seed_head')
board(0, X1, -1, 1.00, 1.65, 1.04, 0.78, 'sd_bulletin')
# The signs on the walls.
board(0, WALL, 1, -4.0, 2.60, 2.2, 1.10, 'sd_board')
board(0, WALL, 1, FEED_WAY[1] - 0.85, 2.85, 1.6, 0.40, 'sd_feed')
board(0, WALL, 1, sum(ROOM_WAY) / 2, 2.48, 0.72, 0.18, 'sd_staff', frame=False)
board(1, NORTH_BENCH[3] + 0.001, -1, 3.0, 0.78, 0.30, 0.15, 'sd_checkers', frame=False)

# Barrels: in the corners, at the ends of the islands, and flour in the south east.
for x, y in ((8.65, 9.30), (8.65, -9.35), (8.65, -8.45), (0.45, -8.35), (7.70, -8.55)):
    barrel(x, y)
# The feed room: sacks on pallets along the west and the south wall, with price cards, and the platform scale by the door.
SACKS = ((-8.95, -3.15), (-8.95, -4.65), (-8.95, -6.15), (-8.70, -9.30), (-7.15, -9.30))
for x, y in SACKS:
    m.box((x - 0.70, y - 0.60, 0), (x + 0.70, y + 0.60, 0.12), 'knot_wood128', (170, 140, 105), skip='z', solid=True)
for i, (x, y) in enumerate(SACKS[:2]):
    m.box((x + 0.71, y - 0.02, 0), (x + 0.75, y + 0.02, 1.02), BEAM, skip='z', solid=True)
    m.box((x + 0.73, y - 0.22, 0.82), (x + 0.77, y + 0.22, 1.04), BEAM, solid=True, faces={'X': dict(texture=('sd_tag', 'sd_tag2')[i], fit=True, colour=(255, 255, 255))})
SCALE = (-5.55, -9.55)
x, y = SCALE
m.box((x - 0.40, y - 0.30, 0), (x + 0.25, y + 0.30, 0.10), IRON, (160, 150, 130), skip='z', solid=True)
m.box((x + 0.25, y - 0.05, 0), (x + 0.33, y + 0.05, 1.15), IRON, (170, 150, 120), skip='z', solid=True)
m.box((x + 0.17, y - 0.28, 1.10), (x + 0.33, y + 0.28, 1.16), IRON, (210, 190, 140), solid=True)
m.rod((x + 0.17, y + 0.10, 1.18), (x + 0.17, y + 0.20, 1.18), 0.035, IRON, (240, 205, 120), sides=6)

# The bins for loose grain and seed against the board wall, each with a lid that lifts from the front.
BINS = (PART - 0.66, -6.70, PART, -4.30)
m.box((BINS[0], BINS[1], 0), (BINS[2], BINS[3], 0.78), PANEL, (225, 195, 165), skip='zZX', solid=True)
for i, label in enumerate(('sd_oats', 'sd_corn', 'sd_rye')):
    a, b = BINS[1] + 0.8 * i, BINS[1] + 0.8 * (i + 1)
    m.face([(BINS[0] - 0.02, a + 0.01, 0.78), (BINS[0] - 0.02, b - 0.01, 0.78), (PART, b - 0.01, 0.98), (PART, a + 0.01, 0.98)], (-0.3, 0, 1),
           WOODEN, (235, 205, 170))
    m.face([(BINS[0] - 0.003, a + 0.22, 0.40), (BINS[0] - 0.003, b - 0.22, 0.40), (BINS[0] - 0.003, b - 0.22, 0.58),
            (BINS[0] - 0.003, a + 0.22, 0.58)], (-1, 0, 0), label, fit=True, light=1.15)
for y, face in ((BINS[1], -1), (BINS[3], 1)):              # the ends, up to the slope of the lids
    m.face([(BINS[0], y, 0), (PART, y, 0), (PART, y, 0.97), (BINS[0], y, 0.78)], (0, face, 0), PANEL, (200, 170, 145))
# Salt blocks for cattle, stacked, two galvanized cans and fence posts for the farms, at the wall to the office.
for k, (x, y, z) in enumerate(((-4.30, -3.30, 0), (-4.30, -2.92, 0), (-4.66, -2.95, 0), (-4.30, -3.11, 0.28))):
    m.box((x - 0.15, y - 0.15, z), (x + 0.15, y + 0.15, z + 0.28), 'cj_white_wall2', (245, 232, 224) if k % 2 else (214, 200, 196), skip='z')
m.solid((-4.82, -3.47, 0), (-4.13, -2.75, 0.56))
for x in (-7.55, -6.85):
    m.rod((x, -2.74, 0), (x, -2.74, 0.95), 0.31, sets.STEEL, (175, 180, 186), sides=8)
    m.solid((x - 0.31, -3.05, 0), (x + 0.31, -2.43, 0.95))
for k in range(6):
    x = -9.45 + 0.17 * (k % 3) + 0.05 * (k // 3)
    m.rod((x, -2.95 - 0.16 * (k // 3), 0), (x + 0.02, -2.47 - 0.05 * (k // 3), 1.65), 0.05, 'knot_wood128', (190, 160, 125), sides=5, caps=False)
m.solid((-9.55, -3.2, 0), (-8.95, -2.4, 1.65))
# the saucer of the cat, and the card over it
m.rod((-6.15, -2.52, 0), (-6.15, -2.52, 0.04), 0.09, 'cj_white_wall2', (235, 235, 230), sides=8)
board(1, OFFICE - 0.05, -1, -6.15, 1.35, 0.34, 0.17, 'sd_cat', frame=False)

# The office: the desk where the books are done, at the wall to the store room, and the table where the two eat at the window.
def chair(x, y, facing):
    """A kitchen chair. facing: 'x', 'X', 'y' or 'Y', the way that the person on it looks."""
    axis, ahead = 'xy'.index(facing.lower()), 1 if facing.isupper() else -1
    m.box((x - 0.22, y - 0.22, 0.43), (x + 0.22, y + 0.22, 0.47), WOODEN, (225, 190, 150))
    for s in (-0.20, 0.17):                                 # two side boards in place of legs
        low, high = [x - 0.19, y - 0.19, 0], [x + 0.19, y + 0.19, 0.43]
        low[1 - axis], high[1 - axis] = (x, y)[1 - axis] + s, (x, y)[1 - axis] + s + 0.03
        m.box(low, high, BEAM, (200, 165, 130), skip='zZ')
    low, high = [x - 0.22, y - 0.22, 0.66], [x + 0.22, y + 0.22, 0.92]
    edge = (x, y)[axis] - ahead * 0.22
    low[axis], high[axis] = sorted((edge, edge + ahead * 0.04))
    m.box(low, high, WOODEN, (215, 180, 140))
    for s in (-0.20, 0.16):
        a, b = list(low), list(high)
        a[1 - axis], b[1 - axis], a[2], b[2] = (x, y)[1 - axis] + s, (x, y)[1 - axis] + s + 0.04, 0.47, 0.66
        m.box(a, b, BEAM, (200, 165, 130), skip='zZ')
    m.solid((x - 0.22, y - 0.22, 0), (x + 0.22, y + 0.22, 0.47))


DESK = (-7.60, 0.83, -6.20, 1.54)
table(*DESK, 0.76)
chair(-6.90, 0.42, 'Y')
for i, (dx, cloth) in enumerate(((0.12, 'mp_motel_carpet1'), (0.19, 'curtain_sink2'), (0.26, 'ah_carpet5kb'))):
    m.box((DESK[0] + dx, 1.20, 0.76), (DESK[0] + dx + 0.055, 1.45, 1.05), cloth, skip='z')   # account books
for dx in (0.52, 0.73):                                     # the ledger, left open
    m.box((DESK[0] + dx, 0.98, 0.76), (DESK[0] + dx + 0.20, 1.24, 0.775), 'cj_white_wall2', (240, 236, 220), skip='z')
m.box((-4.80, 0.75, 0), (-4.05, 1.50, 0.85), IRON, (105, 122, 108), skip='z', solid=True)      # the safe
m.box((-4.72, 0.72, 0.08), (-4.13, 0.75, 0.77), IRON, (130, 148, 132), skip='Y')
m.rod((-4.42, 0.72, 0.45), (-4.42, 0.69, 0.45), 0.07, IRON, (210, 190, 130), sides=8)
LUNCH = (-9.55, -1.05, -8.75, -0.25)
table(*LUNCH, 0.74)
chair(-9.15, -1.45, 'Y')
chair(-9.15, 0.15, 'y')
for y in (-0.82, -0.48):
    m.rod((-9.15, y, 0.74), (-9.15, y, 0.83), 0.042, 'cj_white_wall2', (228, 220, 200) if y < -0.6 else (150, 170, 190), sides=6)

# The store room: a table for the delivery beside the freight door, a work bench in the north, and what came on Friday.
PACKING = (X0, 2.35, X0 + 0.70, 3.85)
table(*PACKING, 0.86)
for k in range(3):
    m.box((X0 + 0.15, 2.55 + 0.03 * k, 0.86 + 0.004 * k), (X0 + 0.45, 2.85 + 0.03 * k, 0.864 + 0.004 * k), 'cj_white_wall2', skip='z')
m.box((X0 + 0.12, 3.20, 0.86), (X0 + 0.55, 3.65, 1.10), 'chipboard_256128', (225, 195, 160), skip='z')
BENCH_TOP = (-8.90, Y1 - 0.62, -7.00, Y1 - 0.02)
table(*BENCH_TOP, 0.90)
m.box((-8.65, Y1 - 0.45, 0.90), (-8.30, Y1 - 0.25, 1.06), IRON, (150, 70, 60), skip='z')      # a tool box
m.box((-7.75, Y1 - 0.48, 0.90), (-7.30, Y1 - 0.36, 0.95), 'knot_wood128', (215, 180, 130), skip='z')
m.box((-7.36, Y1 - 0.55, 0.95), (-7.24, Y1 - 0.29, 1.01), IRON, (170, 170, 175))              # a mallet
# a hand truck by the freight door
for y in (6.55, 6.85):
    m.box((X0 + 0.08, y, 0.05), (X0 + 0.11, y + 0.03, 1.25), IRON, (175, 60, 50), skip='z')
m.box((X0 + 0.08, 6.55, 1.22), (X0 + 0.11, 6.88, 1.25), IRON, (175, 60, 50))
m.box((X0 + 0.10, 6.53, 0.02), (X0 + 0.40, 6.90, 0.04), IRON, (150, 140, 135))
for y in (6.50, 6.89):
    m.rod((X0 + 0.14, y, 0.10), (X0 + 0.14, y + 0.04, 0.10), 0.09, IRON, (80, 78, 76), sides=6)
m.solid((X0, 6.45, 0), (X0 + 0.42, 6.95, 1.25))
# The delivery on its pallet, not yet opened.
m.box((-7.75, 3.25, 0), (-6.35, 4.45, 0.12), 'knot_wood128', (170, 140, 105), skip='z', solid=True)
for x, y, w, d, h, z, shade in ((-7.40, 3.55, 0.62, 0.52, 0.45, 0.12, (225, 195, 160)), (-6.72, 3.58, 0.62, 0.55, 0.45, 0.12, (210, 180, 145)),
                                (-7.38, 4.14, 0.66, 0.52, 0.38, 0.12, (200, 175, 140)), (-6.70, 4.16, 0.58, 0.50, 0.52, 0.12, (225, 195, 160)),
                                (-7.33, 3.60, 0.55, 0.48, 0.36, 0.57, (215, 190, 150))):
    m.box((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h), 'chipboard_256128', shade, skip='z', solid=True)
board(1, SPLIT + 0.06, 1, -8.75, 1.65, 0.90, 0.45, 'sd_tally')
# Barrels of molasses and vinegar, and flour on a pallet, along the board wall.
for x, y in ((-4.34, 2.05), (-4.34, 2.70)):
    barrel(x, y)
m.box((PART - 0.85, 3.30, 0), (PART - 0.02, 5.90, 0.12), 'knot_wood128', (170, 140, 105), skip='z', solid=True)
# Old photos over the counter side and by the desk.
board(0, WALL, 1, -6.75, 1.80, 0.72, 0.72, 'sd_photo1')
board(0, WALL, 1, -1.20, 1.85, 0.72, 0.72, 'sd_photo2')
board(1, SPLIT - 0.06, -1, -7.0, 1.75, 0.62, 0.62, 'sd_photo2')
# Display tables in the middle of the floor: work clothes near the counter, and crockery and lamp oil in the north.
CLOTHES_TABLE, WARE_TABLE = (-1.05, -0.45, 0.25, 1.45), (5.90, 5.45, 8.05, 6.55)
table(*CLOTHES_TABLE, 0.72)
table(*WARE_TABLE, 0.78)
# A runner of carpet from the door to the counter, and a rug by the stove.
m.face([(0.6, -6.75, 0.006), (8.9, -6.75, 0.006), (8.9, -5.55, 0.006), (0.6, -5.55, 0.006)], (0, 0, 1), 'ah_carpet5kb', tile=1.2)
m.face([(1.2, -1.0, 0.004), (4.1, -1.0, 0.004), (4.1, 2.3, 0.004), (1.2, 2.3, 0.004)], (0, 0, 1), 'mp_motel_carpet1', (215, 190, 170), tile=1.0)
m.make()

# ---------------------------------------------------------------------------------------------------- shared parts
sets.counter(p, (-2.40, -4.0, F), 0, width=3.8, front='ab_panel_woodgrime', front_colour=(255, 232, 214), top='knot_wood128',
             top_colour=(225, 195, 160), style='panels', till=True, items=('jar', 'papers', 'bell'), seed=18)
sets.shelves(p, (WALL, -4.0, F), 0, units=4, levels=3, goods=('preserves', 'bread', 'tools'), frame='cj_wood1', colour=(150, 120, 90),
             height=1.95, empty=0.15, seed=31)
# Two islands of canned and dry food.
sets.shelves(p, (2.6, -2.75, F), 90, units=3, levels=2, goods=('soup', 'bread', 'bread'), double=True, frame='cj_wood1',
             colour=(170, 140, 105), height=1.15, empty=0.31, seed=32)
sets.shelves(p, (2.6, -7.75, F), 90, units=3, levels=2, goods=('bread', 'preserves'), double=True, frame='cj_wood1',
             colour=(170, 140, 105), height=1.15, empty=0.31, seed=33)
sets.shelves(p, (WALL, 8.35, F), 0, units=1, levels=4, goods=('parcels', 'tools', 'preserves'), frame='cj_wood1', colour=(150, 120, 90),
             height=1.95, seed=34)
sets.shelves(p, (-1.55, Y1, F), 270, units=2, levels=4, goods=('parcels', 'preserves', 'soup'), frame='cj_wood1', colour=(150, 120, 90),
             height=1.95, seed=35)
sets.shelves(p, (-0.45, Y0, F), 90, units=1, levels=4, goods=('preserves',), frame='cj_wood1', colour=(150, 120, 90), height=1.8, seed=36)
# the store room
sets.shelves(p, (-6.75, SPLIT + 0.06, F), 90, units=2, levels=3, goods=('cleaning', 'paper', 'soup'), frame=sets.STEEL, height=2.0,
             empty=0.2, seed=38)
sets.drinks_machine(p, (-2.75, Y0, F), 90, kinds=('sprunk',), waste_bin=True, seed=3)
sets.ceiling_lamps(p, (2.9, 0.0, F), 0, ceiling=H, columns=3, rows=2, spacing=(5.6, 5.8), style='shade', colour=(120, 165, 130), seed=7)
sets.ceiling_lamps(p, (-6.8, -0.2, F), 0, ceiling=H, columns=2, rows=1, spacing=(11.6, 2.0), style='shade', colour=(200, 190, 160), seed=8)

# ---- the windows, in the holes of the building
FRAME = (228, 224, 212)
for n, (a, b) in enumerate(FRONT_WINDOWS):
    sets.window(p, (X1, (a + b) / 2, F), 180, width=b - a, sill=SILL, height=HEAD - SILL, wall=FACE_E - X1, panes=(2, 4)[n], frame=FRAME,
                drapes=None, seed=11 + n)
for at, facing, far, n in (((sum(SIDE_WINDOW) / 2, Y1, F), 270, FACE_N - Y1, 0), ((sum(SIDE_WINDOW) / 2, Y0, F), 90, Y0 - FACE_S, 1)):
    sets.window(p, at, facing, width=SIDE_WINDOW[1] - SIDE_WINDOW[0], sill=SILL, height=HEAD - SILL, wall=far, panes=4, frame=FRAME,
                drapes=None, seed=13 + n)
for n, (a, b) in enumerate(WEST_WINDOWS):
    sets.window(p, (X0, (a + b) / 2, F), 0, width=b - a, sill=WEST_SILL, height=WEST_HEAD - WEST_SILL, wall=X0 - FACE_W, panes=4,
                frame=(120, 130, 140), drapes=None, seed=15 + n)
# ---------------------------------------------------------------------------------------------------- things of the game
items = sets.Set(p, 'things', (0, 0, F), -90, 2)


sacks = items.mesh


def stand(number, x, y, z=0.0, spin=0, solid=False, height=None):
    thing = items.game(number, x, y, z, spin)
    if solid:
        items.solid_game(thing, x, y, height)
    return thing


ROCKER = (1.05, 0.15)
stand(2096, *ROCKER, spin=90, solid=True)                  # the rocking chair of the old man
# work clothes on two rails
for x, hangers in ((2.7, (2377, 2374, 2377)), (4.5, (2374, 2399, 2378))):
    stand(2371, x, 5.75, solid=True)
    for number, y in zip(hangers, (5.15, 5.75, 6.35)):
        stand(number, x, y, 0.10, spin=90)
for number, x, y in ((2384, -1.45, 4.65), (2386, -1.10, 4.68)):
    stand(number, x, y, 0.90)                               # folded jeans on the cutting table
# tools in the corner by the front, barrels and crates
for number, x, y, spin in ((2228, 7.95, 9.72, 0), (2237, 7.55, 9.72, 0), (2228, 7.15 + 1.9, 8.55, 90)):
    stand(number, x, y, 0.02, spin)
stand(2713, 7.85, -9.55)
stand(1736, X1 - 0.33, -0.45, 2.45, 270)                    # the head of a stag over the seeds
# things on the display tables
for n, x, y in ((2384, -0.70, -0.05), (2384, -0.10, -0.05), (2384, -0.10, 0.55), (2384, -0.70, 1.05), (2384, -0.10, 1.10)):
    stand(n, x, y, 0.72, 180)
for x, y in ((6.45, 5.90), (7.05, 6.10), (7.65, 5.95)):
    stand(1650, x, y, 0.78, 90)
ISLANDS = (-2.33, -7.33)                      # the middle line of each island
# parcels on top of the islands
for y in ISLANDS:
    for x, wide, tall in ((1.45, 0.45, 0.22), (2.55, 0.32, 0.30), (3.50, 0.50, 0.18)):
        items.mesh.box((x - wide / 2, y - 0.20, 1.15), (x + wide / 2, y + 0.20, 1.15 + tall), 'chipboard_256128', (215, 185, 150), skip='z', solid=True)
# All sacks are one model, so that they are drawn at once.
p.texture('sd_sack', like=('cj_ammo', 'cj_canvas2'))
bags, rows = [], [sets.turn(a) for a in (0, 8, -6)]
for x, y in SACKS:
    for level, n in enumerate((2, 1)):
        for k in range(n):
            bags.append((x, y + (k - (n - 1) / 2) * 0.55, 0.12 + 0.27 * level, rows[level]))
flour = sets.turn(92)
bags += [(PART - 0.44, y, z, flour) for y, z in ((3.75, 0.12), (4.65, 0.12), (5.45, 0.12), (4.15, 0.39))]
for x, y, z, turned in bags:
    w, d, top = 0.62 if x < -5 else 0.42, 0.25, 0.27
    ring = [(-w, 0), (-w * 0.8, -d), (w * 0.8, -d), (w, 0), (w * 0.8, d), (-w * 0.8, d)]
    low = [np.array((a, b, 0.0)) @ turned + (x, y, z) for a, b in ring]
    mid = [np.array((a * 1.08, b * 1.12, top * 0.5)) @ turned + (x, y, z) for a, b in ring]
    up = [np.array((a * 0.9, b * 0.8, top)) @ turned + (x, y, z) for a, b in ring]
    for lower, upper, z_ in ((low, mid, -0.3), (mid, up, 0.6)):
        for i in range(6):
            j = (i + 1) % 6
            out = (lower[i] + lower[j]) / 2 - (x, y, z + top / 2)
            sacks.face([lower[i], lower[j], upper[j], upper[i]], (out[0], out[1], z_ * 0.2), 'sd_sack', (255, 240, 210), tile=0.6, light=0.95)
    sacks.face(up, (0, 0, 1), 'sd_sack', (255, 240, 210), tile=0.6)
for x, y in SACKS:
    sacks.solid((x - 0.65, y - 0.55, 0.12), (x + 0.65, y + 0.55, 0.66))
sacks.solid((PART - 0.75, 3.35, 0.12), (PART - 0.10, 5.85, 0.66))
# The file cabinet of the office.
stand(2000, -8.05, 1.25, 0.0, 0, solid=True)
stand(2237, -8.55, Y1 - 0.12, 0.02)                       # a shovel behind the work bench


def carton(x, y, z=0.0, wide=0.72, deep=0.56, tall=0.52, shade=(225, 195, 160)):
    """A closed carton with a strip of tape. All cartons are part of one model."""
    items.mesh.box((x - wide / 2, y - deep / 2, z), (x + wide / 2, y + deep / 2, z + tall), 'chipboard_256128', shade, skip='z',
                   solid=True)
    items.mesh.face([(x - 0.05, y - deep / 2, z + tall + 0.002), (x + 0.05, y - deep / 2, z + tall + 0.002),
                     (x + 0.05, y + deep / 2, z + tall + 0.002), (x - 0.05, y + deep / 2, z + tall + 0.002)], (0, 0, 1),
                    'chipboard_256128', (150, 120, 90))


# Stock at the ends of the islands.
for x, y in ((0.55, -2.45), (4.85, -7.45)):
    carton(x, y)
# A board on each end of the islands, with a price card. It covers the edge of the back of the shelves, which shows there.
for y in ISLANDS:
    for x, out in ((1.1, -1), (4.1, 1)):
        for half, texture, colour, lift, z0, z1 in ((0.42, BEAM, (200, 165, 135), 0.004, 0.0, 1.15), (0.20, ('sd_aisle', 'sd_aisle2')[ISLANDS.index(y)], (255, 255, 255), 0.008, 0.70, 0.95)):
            items.mesh.face([(x + out * lift, y - half * out, z0), (x + out * lift, y + half * out, z0), (x + out * lift, y + half * out, z1),
                             (x + out * lift, y - half * out, z1)], (out, 0, 0), texture, colour, fit=texture.startswith('sd_aisle'))

sacks.make()

# ---------------------------------------------------------------------------------------------------- the building
PAINTED = ('sw_storewin01', 'sw_door17', 'was_scrpyd_door_dbl_grey', 'sw_warewinx4')
ROOM = ((X0 - 0.02, Y0 - 0.02, F - 0.01), (X1 + 0.02, Y1 + 0.02, H + F + 0.05))
parts = []
for q in building.parts:
    def painted(i, q=q):
        return q.texture(i) in PAINTED

    q = cut.part(q, (-10.2, -11.0, -0.1), (10.0, 10.9, 3.2), only=painted)
    parts.append(cut.part(q, *ROOM))
solid = building.collision
OUTWARD = [((X1 - 0.1, FRONT_DOOR[0], F + 0.02), (10.02, FRONT_DOOR[1], LEAF + F)),
           ((-10.05, FREIGHT_DOOR[0], F + 0.02), (X0 + 0.1, FREIGHT_DOOR[1], LEAF + F)),
           ((SIDE_DOOR[0], Y1 - 0.1, F + 0.02), (SIDE_DOOR[1], 10.70, LEAF + F))]
OUTWARD += [((X1 - 0.01, a, SILL + F), (10.02, b, HEAD + F)) for a, b in FRONT_WINDOWS]
OUTWARD += [((-10.05, a, WEST_SILL + F), (X0 + 0.01, b, WEST_HEAD + F)) for a, b in WEST_WINDOWS]
OUTWARD += [((SIDE_WINDOW[0], Y1 - 0.01, SILL + F), (SIDE_WINDOW[1], 10.70, HEAD + F)),
            ((SIDE_WINDOW[0], -10.70, SILL + F), (SIDE_WINDOW[1], Y0 + 0.01, HEAD + F))]
for low, high in [((X0, Y0, F + 0.02), (X1, Y1, H + F + 0.05))] + OUTWARD:
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------- doors
DOORS = []
for style, hinge, degrees, limits in (('shop_narrow', (9.45, -7.105, F), 90, (-90, 90)), ('shop_narrow', (9.45, -5.205, F), 270, (-90, 90)),
                                      ('steel', (-9.84, 4.385, F), 90, (-90, 90)), ('steel', (-9.84, 6.285, F), 270, (-90, 90)),
                                      ('steel', (-5.47, 10.50, F), 0, (-90, 90))):
    DOORS.append(p.door(style, hinge, degrees, limits).name)
p.remove_door('X7_11C', 822.065, -557.284)
p.map_lines.append('NoOccluder=811.428, -551.303, 14.6398')  # an occluder of the game under this building would hide the room
# Tall things of the game as models of our own, so that they are seen from as far as the room.
for thing in [t for t in p.room if t.name in ('cj_sprunk1', 'clothes_rail')]:
    own = p.__dict__.setdefault('far_models', {})
    if thing.name not in own:
        name = thing.name
        own[name] = p.model(thing), thing.position.copy()
    else:
        first, origin = own[thing.name]
        p.room[p.room.index(thing)] = scene.Thing(first.name, first.archive, first.position + thing.position - origin, thing.rows, first.parts,
                                                  first.collision, first.number)
p.explain('the front of cj_8_jeans_dark', 'folded jeans lie flat on a table in the middle of the floor, so no side of them is a front')

# The openings, from the outside of the building to the wall of the room. The windows gave theirs themselves.
p.opening((X1, FRONT_DOOR[0], F), (9.65, FRONT_DOOR[1], F + LEAF), 0)
p.opening((-10.03, FREIGHT_DOOR[0], F), (X0, FREIGHT_DOOR[1], F + LEAF), 0)
p.opening((SIDE_DOOR[0], Y1, F), (SIDE_DOOR[1], 10.67, F + LEAF))


def W(x, y, z=0.0):
    return p.world((x, y, z + F))[0]


def at(x, y, z=0.0):
    return '%.2f,%.2f,%.2f' % tuple(W(x, y, z))


# ---------------------------------------------------------------------------------------------------- people and Open San Andreas
# heading: counter-clockwise from north, so 0 faces +y, 90 faces -x, 180 faces -y and 270 faces +x.
CLERK = (-2.75, -4.0)                                   # the old woman, behind the till
PEOPLE = [(158, ROCKER, 270, 'INT_OFFICE, OFF_Sit_Idle_Loop', 'the old man in his rocking chair'),
          (161, (4.40, 0.20), 90, 'INT_OFFICE, OFF_Sit_Bored_Loop', 'a farmer on the bench'),
          (197, (-0.35, 5.30), 90, 'INT_SHOP, shop_lookA', 'a woman at the cloth')]
NODES = [(11.1, -6.15), (7.9, -6.15), (5.2, -6.15), (-0.75, -6.15), (-1.25, -4.0), (5.2, -1.35), (7.4, -1.35), (7.4, -0.45),
         (7.4, 3.4), (3.6, 4.0), (3.6, 7.0), (1.0, 7.0), (0.0, -1.35), (2.6, -1.35)]
LINKS = '1-2,2-3,3-4,4-5,3-6,6-7,7-8,7-9,9-10,10-11,11-12,6-14,14-13,13-4'
SPOTS = [(8, 270), (14, 180), (11, 90), (12, 0)]          # seeds, cans, clothes, boots
EXITS = [(11.1, -24.0), (10.95, -20.0)]   # south, where the alley and the next building hide them
p.ini = '''[Indoor.ShopDillimore]
Box=%s
Rotation=0.0000
Name=X7_11C
Sky=4
Windows=1

[Shop.ShopDillimore]
Center=%s
Radius=50
PickRadius=30
Max=2
Interval=15,40
Clerk=196, %s, 270
Outside=1
%s
%s
Links=%s
%s
Pay=5, 90
''' % ('%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*p.world((X0, Y0, -0.4))[0], *p.world((X1, Y1, H + 0.3))[0]), at(0, 0, 1.0), at(*CLERK, 1.0),
       '\n'.join('Exit%d=%s' % (i + 1, at(*q)) for i, q in enumerate(EXITS)),
       '\n'.join('Node%d=%s' % (i + 1, at(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %d' % (i + 1, n, h) for i, (n, h) in enumerate(SPOTS)))
p.ini += '\n[Crowd.ShopDillimore]\nCenter=%s\nRadius=45\n' % at(0, 0, 1.0) + ''.join(
    'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, model, at(*where, 1.0), heading, i + 1, anim)
    for i, (model, where, heading, anim, _) in enumerate(PEOPLE))
p.zone_numbers = 'Rotation=0.000'

# ---------------------------------------------------------------------------------------------------- what must work
p.street = W(11.1, -6.15, 0.3)
p.goals = {name: W(x, y, 0.3) for name, (x, y) in {
    'inside the door': (8.2, -6.15), 'before the till': (-1.25, -4.0), 'behind the till': CLERK, 'by the stove': (3.6, -0.9),
    'the seeds': (8.3, -0.45), 'the cloth': (-0.4, 4.0), 'the boots': (1.0, 7.4), 'the clothes': (3.6, 6.0), 'north aisle': (7.0, 7.0),
    'south aisle': (6.5, -8.9), 'the drinks': (-1.55, -8.5), 'the feed room': (-6.0, -6.0), 'the desk': (-5.8, 0.3),
    'the lunch table': (-8.2, -0.4), 'the work bench': (-7.9, 8.6),
    'the store room': (-6.5, 5.3), 'outside the freight door': (-11.2, 5.3), 'outside the side door': (-5.0, 11.8)}.items()}
EYES = [W(x, y, 1.65) for x, y in ((8.6, -6.2), (5.0, -6.2), (-0.7, -4.0), (-3.0, -2.6), (7.0, -1.5), (4.0, -1.0), (0.5, -1.0), (7.5, 4.0),
                                   (0.0, 7.0), (5.0, 9.2), (5.0, -9.2), (-1.0, -8.8), (8.3, 8.0), (-5.0, -8.5), (-6.5, -1.0), (-7.0, -6.0),
                                   (-5.0, 4.0), (-8.9, 5.3), (-5.0, 8.6), (-7.5, 7.0))]
p.context += [t for t in scene.around(*p.street[:2], 110) if t.parts and t.name not in {c.name for c in p.context}
              and np.min(np.linalg.norm(np.vstack([t.world(q.v) for q in t.parts])[:, :2] - p.street[:2], axis=1)) < 12]

# ---------------------------------------------------------------------------------------------------- pictures
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)


def outside():
    near = {(t.name, tuple(t.position.round(1))) for t in p.context}
    return [t for t in scene.around(822, -555, 90) if (t.name, tuple(t.position.round(1))) not in near and t.name != p.building.name]


def sheet(name, shots, size, columns, things):
    image = Image.new('RGB', (size[0] * columns, size[1] * ((len(shots) + columns - 1) // columns)))
    for i, (eye, target, *more) in enumerate(shots):
        options = dict(more[0]) if more else {}
        image.paste(scene.picture(things, eye, target, size, options.pop('fov', 78), **options), (size[0] * (i % columns), size[1] * (i // columns)))
    os.makedirs(OUT, exist_ok=True)
    image.save(os.path.join(OUT, name))


def I(x, y, height):
    return W(x, y, height)


def progress():
    sheet('progress.png', [(W(34.0, -14.0, 4.0), W(9.0, -2.0, 1.5), {'fov': 62}), (I(8.8, -7.6, 2.2), I(-2.0, 1.0, 0.8)),
                           (I(7.8, -2.4, 2.0), I(0.0, 4.0, 0.8)), (I(0.0, 0.0, 30.0), I(0.0, 0.01, 0.0), {'cut': p.building.position[2] + 2.6, 'fov': 46})],
          (800, 450), 2, p.things() + outside())


def views():
    things = p.things() + outside()
    top = p.building.position[2]
    sheet('views.png', [(W(32.0, -6.0, 2.0), W(9.0, -3.0, 1.6), {'fov': 60}), (W(3.0, 30.0, 3.0), W(0.0, 10.0, 1.5), {'fov': 60}),
                        (W(-30.0, 2.0, 3.0), W(-10.0, 0.0, 1.5), {'fov': 60}), (I(8.7, -6.2, 1.7), I(-2.0, -3.5, 1.0)),
                        (I(5.2, -3.0, 1.8), I(0.0, 2.5, 0.8)), (I(-0.5, -1.2, 1.7), I(-3.8, -5.0, 1.3)),
                        (I(1.0, 2.8, 1.7), I(-3.5, 6.5, 0.9)), (I(8.0, 2.5, 1.8), I(2.0, 8.5, 0.6)),
                        (I(8.0, -2.5, 1.7), I(9.2, 0.4, 1.4)), (I(2.0, -4.6, 1.8), I(8.5, -9.0, 0.7)),
                        (I(5.0, -5.0, 1.8), I(-3.0, -9.8, 0.8)), (I(7.5, 6.0, 1.9), I(9.0, 9.8, 0.6)),
                        (I(-4.4, -8.7, 1.8), I(-9.3, -3.0, 0.6)), (I(-8.9, -5.5, 1.8), I(-5.0, 1.5, 0.7)),
                        (I(-4.4, 8.9, 1.9), I(-9.5, 3.5, 0.8)), (I(-8.8, 3.0, 1.8), I(-5.0, 10.0, 0.8)),
                        (I(5.0, 0.6, 1.3), I(1.0, 1.2, 0.7)), (I(3.0, 7.0, 1.8), I(9.0, -6.0, 1.0)),
                        (I(0.0, 0.0, 30.0), I(0.0, 0.01, 0.0), {'cut': top + 2.6, 'fov': 46}),
                        (I(0.0, 0.0, 30.0), I(0.0, 0.01, 0.0), {'cut': top + 1.4, 'collision': True, 'fov': 46})], (800, 500), 2, things)
    sheet('back_above.png', [(I(-6.8, 0.0, 22.0), I(-6.8, 0.01, 0.0), {'cut': top + 3.0, 'fov': 52})], (1600, 1000), 1, things)
    sheet('back_feed.png', [(I(-4.2, -8.7, 1.8), I(-9.3, -3.6, 0.5), {'fov': 85})], (1600, 1000), 1, things)
    sheet('back_feed2.png', [(I(-5.0, -3.0, 2.0), I(-7.0, -9.6, 0.2), {'fov': 90})], (1600, 1000), 1, things)
    sheet('back_office.png', [(I(-4.3, -1.9, 1.8), I(-9.3, 0.3, 0.5), {'fov': 90})], (1600, 1000), 1, things)
    sheet('back_store.png', [(I(-4.3, 8.6, 2.0), I(-9.0, 3.0, 0.4), {'fov': 90})], (1600, 1000), 1, things)
    sheet('back_store2.png', [(I(-9.2, 3.2, 2.0), I(-5.0, 8.5, 0.4), {'fov': 90})], (1600, 1000), 1, things)
    close = []
    for y in FRONT_DOOR:
        close += [(W(11.3, y + 0.15, 1.4), W(9.5, y, 1.1)), (I(8.0, y - 0.15, 1.4), I(9.5, y, 1.1))]
    close += [(W(11.4, -6.15, 2.0), W(9.5, -6.15, 2.2)), (W(11.0, -6.15, 1.0), W(9.5, -6.15, 0.0))]
    close += [(W(-11.8, FREIGHT_DOOR[0] - 0.2, 1.6), W(-9.9, FREIGHT_DOOR[0], 1.2)), (I(-8.4, FREIGHT_DOOR[1] + 0.2, 1.6), I(-9.8, FREIGHT_DOOR[1], 1.2)),
              (W(-11.8, 5.3, 2.3), W(-9.9, 5.3, 2.2)), (W(SIDE_DOOR[0] - 0.3, 12.3, 1.6), W(-5.0, 10.5, 1.1)),
              (I(-5.2, 8.4, 1.6), I(-5.0, 10.2, 1.0))]
    for y in (FRONT_WINDOWS[0][0], FRONT_WINDOWS[1][1]):
        close.append((W(11.8, y - 0.3, 1.8), W(9.4, y, 1.4)))
    close += [(W(SIDE_WINDOW[0] - 0.4, 12.4, 1.8), W(SIDE_WINDOW[0], 10.0, 1.4)), (W(SIDE_WINDOW[1] + 0.4, -12.4, 1.8), W(SIDE_WINDOW[1], -10.0, 1.4)),
              (W(-12.0, WEST_WINDOWS[0][0] - 0.3, 2.2), W(-9.9, WEST_WINDOWS[0][0], 1.9))]
    sheet('doors.png', close, (400, 400), 4, things)


def unpack_textures():
    """Unpack every texture once before the checks. Their threads fail when two unpack the same new texture."""
    for thing in p.things():
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])


if __name__ == '__main__':
    unpack_textures()
    if 'look' in sys.argv:
        p.save()
        progress()
        views()
        sys.exit()
    problems = sets.clashes(p) + p.check(EYES, DOORS)
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
    progress()
    views()
