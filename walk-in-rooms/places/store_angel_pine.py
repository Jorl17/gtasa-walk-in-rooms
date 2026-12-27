"""The liquor store and deli of Angel Pine ("Phat Liquor"), in the left half of cuntw_liquor01.

The building is 10 x 17 m: a sales floor behind a shop front with real windows, and a store room with the back door. The right
half of the building is another business with closed grilles and is not changed. The shelves, coolers and beer boxes are pieces
of the game's own liquor store (cos_liqinsidebits), the till is that of its 24/7 shops."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

import assets
import col
import cut
import dff
import people as people_
import scene
import txd
from flat import GLASS, Model
from place import Place

p = Place('StoreAngelPine', 'cuntw_liquor01', (-2104, -2432), 12400)
B = p.building
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
# The ground under the building is one large model whose middle is too far away to be in the context. The checks need it.
p.context += [t for t in scene.around(B.position[0], B.position[1], 400) if t.name.startswith('cs_landbit')
              and t.name not in {c.name for c in p.context}]


def local(*q):
    return p.world(q)[0]


# Frame of the building: x along the front (the street is at -y), y to the back. The ground is at z 0.
X0, X1 = -9.75, -0.25           # inner faces of the side walls
Y0, Y1 = -4.65, 11.70           # inner faces of the front and back wall
PART, THICK = 6.80, 0.25        # the wall between the shop and the store room
H = 3.2                         # ceiling; the roof is at 4.3
F = 0.06                        # floor
# The painted shop front of the building: a recess from x -9.3 to -0.7, 2.38 high, with its back at y -4.8.
R0, R1, RTOP, FACE = -9.3, -0.7, 2.38, -4.80
DOOR = (-3.49, -2.60, 0.0, F + 2.07)          # the front door, where the painted door is
BACK = (-5.39, -3.96, F, 2.49)              # the back door, in the painted one
STAFF = (-3.89, -3.00, F, F + 2.07)           # the door to the store room

# ---------------------------------------------------------------------------------------------------- textures
for name, archive in (('b_wtilesreflect', 'cos_liquorstore'), ('ws_cleanblock', 'cos_liquorstore'),                       ('vgs_whitewall_128', 'cos_liquorstore'), ('board64_law', 'cos_liquorstore'), ('mp_diner_woodwall', 'rybath'),
                      ('gun_ceiling1128', 'genintint711_1'), ('tiletop', 'rybath'), ('gun_ceiling3', 'genintint711_1'),
                      ('cj_sheetmetal', 'genintint711_1'), ('des_ghotwood1', 'cw_truckstopcs_t')):
    p.texture(name, like=(archive, name))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='arialbd'):
    """texts: (y as a share of the height, text, letter height as a share, colour)."""
    w, h = size
    picture = Image.new('RGB', size, background)
    d = ImageDraw.Draw(picture)
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=max(3, h // 30))
    margin = max(h // 20, max(3, h // 30) + 8 if border else 4)
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while d.textlength(text, font=font(s, face)) > w - 2 * margin - w // 20:
            s -= 1
        left, top, right, bottom = d.textbbox((w / 2, y * h), text, font=font(s, face), anchor='mm')
        assert left >= margin and right <= w - margin and top >= margin and bottom <= h - margin, (name, text, 'runs over the border')
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, picture)


CREAM, RED, GREEN, INK = (232, 224, 200), (150, 36, 28), (34, 62, 44), (40, 34, 30)
p.texture('st_alu', Image.new('RGB', (32, 32), (150, 154, 156)), plain=True)
p.texture('st_dark', Image.new('RGB', (32, 32), (52, 52, 54)), plain=True)
sign('st_deli', (512, 512), GREEN, [(0.12, "PHAT DELI", .14, (240, 214, 130)), (0.31, "HAM AND CHEESE ...... $2", .08, CREAM),
     (0.43, "TURKEY ON RYE ...... $3", .08, CREAM), (0.55, "ROAST BEEF ......... $3", .08, CREAM),
     (0.67, "MEATBALL SUB ....... $3", .08, CREAM), (0.79, "PICKLE ............ 25c", .08, CREAM),
     (0.90, "COFFEE ............ 50c", .08, CREAM)], border=(150, 112, 60))
sign('st_spirits', (512, 128), CREAM, [(0.34, "SPIRITS & SNACKS", .34, RED), (0.74, "I.D. required for liquor", .22, INK)], border=RED)
sign('st_whiskey', (256, 256), (36, 34, 36), [(0.24, "WHISKEY", .22, CREAM), (0.55, "$8", .36, (240, 214, 130)), (0.82, "a bottle", .13, CREAM)], border=CREAM)
# A carton of beer, with the label of the game's bottles.
carton_face = Image.new('RGB', (256, 128), (150, 36, 28))
label = txd.decode(txd.load('cj_bar')['cj_bar_bottle1']).convert('RGB').crop((2, 150, 66, 232))
carton_face.paste(label.resize((90, 112), Image.LANCZOS), (10, 8))
d = ImageDraw.Draw(carton_face)
for y, text, size in ((34, 'PISSH', 46), (76, 'DRAFT BEER', 22), (104, '24 BOTTLES', 18)):
    d.text((176, y), text, font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', size), fill=(240, 232, 208), anchor='mm')
p.texture('st_case', carton_face)
p.texture('st_card', Image.new('RGB', (32, 32), (140, 40, 32)), plain=True)
p.texture('st_shelf', Image.new('RGB', (32, 32), (168, 164, 154)), plain=True)
p.texture('st_back', Image.new('RGB', (32, 32), (92, 82, 70)), plain=True)
p.texture('st_rail', Image.new('RGB', (32, 32), (214, 196, 120)), plain=True)
sign('st_beer', (512, 128), RED, [(0.5, "COLD BEER", .62, CREAM)], border=CREAM)
sign('st_wine', (512, 128), GREEN, [(0.5, "WINE & SPIRITS", .50, CREAM)], border=CREAM)
sign('st_staff', (256, 64), CREAM, [(0.5, "STAFF ONLY", .46, RED)], border=RED)
sign('st_note', (256, 128), (244, 240, 226), [(0.22, "NO, we don't", .26, INK), (0.49, "sell BAIT.", .30, INK),
     (0.74, "Stop asking.", .22, INK)], face='Inkfree')
sign('st_sixpack', (256, 256), (222, 196, 72), [(0.24, "6 PACK", .22, INK), (0.55, "$4", .36, RED), (0.82, "ice cold", .13, INK)], border=INK)
sign('st_chips', (256, 256), CREAM, [(0.24, "CHIPS", .22, INK), (0.55, "25c", .34, RED), (0.82, "3 for 60c", .13, INK)], border=RED)
sign('st_wineday', (256, 256), (116, 30, 40), [(0.24, "WINE", .22, CREAM), (0.55, "$3", .36, (240, 214, 130)), (0.82, "a bottle", .13, CREAM)], border=CREAM)
sign('st_list', (256, 256), (240, 236, 222), [(0.14, "DELIVERIES", .14, INK), (0.30, "Mon - beer", .14, INK), (0.46, "Tue - bread", .14, INK),
     (0.62, "Thu - liquor", .14, INK), (0.78, "Fri - ice", .14, INK), (0.89, "count the crates!", .10, RED)], face='Inkfree')


# ---------------------------------------------------------------------------------------------------- building blocks
def rows_turn(degrees):
    """Rotation of a thing against the building."""
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])




def add(number, at, turn=0):
    """A model of the game at a local point, turned against the building."""
    thing = p.add(number, at)
    thing.rows = rows_turn(turn) @ B.rows
    return thing


def block(low, high):
    """An invisible box of collision, for a piece that has none."""
    solid = col.Collision('new', 0)
    v = np.array([[x, y, z] for z in (low[2], high[2]) for x, y in ((low[0], low[1]), (high[0], low[1]), (high[0], high[1]), (low[0], high[1]))])
    t = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    solid.add_faces(v, np.array(t), 4)
    return solid


# The pieces of the game's liquor store: a box in the coordinates of its model, around the faces of one piece.
LIQUOR = scene.Thing('cos_liqinsidebits', assets.models()[12845][1], (0, 0, 0), number=12845)
PIECES = {'table': ((-4.15, 0.2, -2.2), (-2.25, 1.1, -1.1))}


def piece_parts(kind, keep=None):
    """(parts centred on the floor, size) of one piece."""
    low, high = map(np.array, PIECES[kind])
    parts = []
    for q in LIQUOR.parts:
        v = q.v[q.t]
        inside = ((v >= low - 0.02).all((1, 2))) & ((v <= high + 0.02).all((1, 2)))
        faces = [i for i in range(len(q.t)) if inside[i] and (not keep or q.texture(i) in keep)]
        if faces:
            parts.append(q.keep(faces))
    v = np.vstack([q.v[q.t.ravel()] for q in parts])
    a, b = v.min(0), v.max(0)
    middle = (*((a + b) / 2)[:2], a[2])
    for q in parts:
        q.v = q.v - middle
        q.extension = b''
        q.day = np.tile(np.array((158, 152, 140, 255), np.uint8), (len(q.v), 1))
        q.night = np.tile(np.array((118, 110, 96, 255), np.uint8), (len(q.v), 1))
    return parts, b - a


made = {}


def piece(kind, x, y, turn=0, keep=None):
    """A piece of the liquor store with its middle at (x, y) on the floor. Several of one kind share a model."""
    if kind not in made:
        parts, size = piece_parts(kind, keep)
        low, high = (-size[0] / 2, -size[1] / 2, 0), (size[0] / 2, size[1] / 2, size[2])
        made[kind] = p.make([dff.merge(parts)], (x, y, F), block(low, high), rows=rows_turn(turn) @ B.rows, name='ar_st_' + kind)
        return made[kind]
    first = made[kind]
    thing = scene.Thing(first.name, first.archive, local(x, y, F), rows_turn(turn) @ B.rows, first.parts, first.collision, first.number)
    thing.flags = first.flags
    p.room.append(thing)
    return thing


# ---------------------------------------------------------------------------------------------------- the rooms
WALLTOP, WOOD, FLOOR, BLOCK, CEIL, ALU = 'ws_cleanblock', 'mp_diner_woodwall', 'b_wtilesreflect', 'vgs_whitewall_128', 'gun_ceiling1128', 'st_alu'
# The panes of the shop front, where the painted ones are: (from, to, z from, z to). Two have a metal panel below them.
PANES = [(-9.22, -7.66, 0.82, 2.29), (-7.57, -6.11, 0.82, 2.29), (-5.87, -4.86, 0.18, 2.29), (-4.74, -3.61, 0.18, 2.29),
         (DOOR[0], DOOR[1], DOOR[3] + 0.08, 2.29), (-2.46, -0.78, 0.82, 2.29)]
HOLES = PANES + [DOOR]
# The collision of the doorways is 8 cm wider on each side than what is seen, so that the doors can swing and nobody gets caught.
wide = lambda o: (o[0] - 0.08, o[1] + 0.08, o[2], o[3] + 0.05)
SOLID_HOLES = PANES + [wide(DOOR)]

shell = Model(p)
DADO = 1.0
# Sales floor: a wooden dado and painted block above it.
for base, top, texture, uv in ((F, DADO, WOOD, 0.8), (DADO, H, WALLTOP, 0.45)):
    shell.wall(1, Y0, (X0, X1), top, 1, texture, HOLES, uv=uv, base=base, solid=False)
    shell.wall(0, X0, (Y0, PART), top, 1, texture, uv=uv, base=base)
    shell.wall(0, X1, (Y0, PART), top, -1, texture, uv=uv, base=base)
    shell.wall(1, PART, (X0, X1), top, -1, texture, [STAFF], uv=uv, base=base, solid=False)
# Collision of the front wall and of the partition, around their holes.
shell.wall(1, Y0 - 0.001, (X0, X1), H, 1, BLOCK, SOLID_HOLES, base=F)
del shell.faces[BLOCK]
for y in (PART, PART + THICK):
    shell.wall(1, y - 0.001 if y == PART else y + 0.001, (X0, X1), H, 1, BLOCK, [wide(STAFF)], base=F)
    del shell.faces[BLOCK]
# Store room: bare painted walls.
shell.wall(1, PART + THICK, (X0, X1), H, 1, BLOCK, [STAFF], uv=0.4, base=F, solid=False)
shell.wall(0, X0, (PART + THICK, Y1), H, 1, BLOCK, uv=0.4, base=F)
shell.wall(0, X1, (PART + THICK, Y1), H, -1, BLOCK, uv=0.4, base=F)
shell.wall(1, Y1, (X0, X1), H, -1, BLOCK, [BACK], uv=0.4, base=F, solid=False)
shell.wall(1, Y1 + 0.001, (X0, X1), H, -1, 'st_dark', [wide(BACK)], base=F)
del shell.faces['st_dark']
shell.reveal(1, STAFF, PART, PART + THICK, WOOD, floor='des_ghotwood1', solid=False)
shell.reveal(1, BACK, Y1, 11.96, 'cj_sheetmetal', floor='tiletop', solid=False)
# Floors and ceilings.
shell.rect(2, F, (X0, Y0), (X1, PART), 1, FLOOR, 0.5, solid=True)
shell.rect(2, F, (X0, PART + THICK), (X1, Y1), 1, 'tiletop', 0.7, solid=True, light=(140, 100))
shell.rect(2, H, (X0, Y0), (X1, PART), -1, CEIL, 0.5, light=(160, 118))
shell.rect(2, H, (X0, PART + THICK), (X1, Y1), -1, CEIL, 0.5, light=(140, 100))
for x in (-7.6, -4.6, -1.7):
    for y in (-2.6, 0.9, 4.6):
        shell.rect(2, H - 0.012, (x - 0.6, y - 0.22), (x + 0.6, y + 0.22), -1, 'gun_ceiling3', fit=True, light=(255, 235))
for x, y in ((-7.0, 9.3), (-2.6, 9.3)):
    shell.rect(2, H - 0.012, (x - 0.6, y - 0.15), (x + 0.6, y + 0.15), -1, 'gun_ceiling3', fit=True, light=(255, 225))
shell.make('ar_st_shell')

# ---------------------------------------------------------------------------------------------------- the shop front
front = Model(p)
# The sheet of metal in the recess of the building, seen from the street, around the panes and the door.
SILL = 0.04     # just above the ground, so that nothing of ours is below the building
front.wall(1, FACE, (R0, R1), RTOP, -1, 'cj_sheetmetal', HOLES, uv=0.8, base=SILL, solid=False, light=(150, 90))
front.wall(1, FACE + 0.001, (R0, R1), RTOP, -1, BLOCK, SOLID_HOLES)
del front.faces[BLOCK]
for hole in PANES:
    front.reveal(1, hole, FACE, Y0, ALU)
front.reveal(1, DOOR[:2] + (F, DOOR[3]), FACE, Y0, ALU, floor='tiletop', solid=False)
# Aluminium bars around every pane, a little in front of the sheet, and the posts and the top rail.
for s0, s1, z0, z1 in PANES:
    for low, high in (((s0 - 0.05, z0 - 0.05), (s0, z1 + 0.05)), ((s1, z0 - 0.05), (s1 + 0.05, z1 + 0.05)),
                      ((s0, z0 - 0.05), (s1, z0)), ((s0, z1), (s1, z1 + 0.04))):
        front.box((low[0], FACE - 0.025, low[1]), (high[0], FACE, high[1]), ALU, 1.0, solid=False)
for x in (R0 + 0.03, -6.0, R1 - 0.03):
    front.box((x - 0.03, FACE - 0.04, SILL), (x + 0.03, FACE, RTOP - 0.005), ALU, 1.0, solid=False)
front.make('ar_st_front')

glass = Model(p)
for s0, s1, z0, z1 in PANES:
    c = np.array([(s0, FACE + 0.04, z0), (s1, FACE + 0.04, z0), (s1, FACE + 0.04, z1), (s0, FACE + 0.04, z1)])
    for f in (1, -1):
        glass.face(c, (0, f, 0), GLASS, lambda pts, s0=s0, s1=s1, z0=z0, z1=z1:
                   np.stack([(pts[:, 0] - s0) / (s1 - s0), (z1 - pts[:, 2]) / (z1 - z0)], 1), light=(200, 120))
    glass.collide(c, both=True)

# ---------------------------------------------------------------------------------------------------- furniture of our own
own = Model(p)


def poster(axis, at, centre, z, width, height, facing, texture, light=(205, 155)):
    own.rect(axis, at, (centre - width / 2, z - height / 2), (centre + width / 2, z + height / 2), facing, texture, fit=True, light=light)


# Behind the till: a shallow counter. The boards with the bottles above it come with the other shelves.
own.box((X1 - 0.24, -3.5, F), (X1, 0.0, 0.92), WOOD, 0.8)
own.box((X1 - 0.27, -3.52, 0.92), (X1, 0.02, 0.96), WOOD, 1.6, light=(150, 105))
poster(0, X1 - 0.02, -1.75, 2.55, 1.9, 0.45, -1, 'st_spirits')
# The signs of the departments, and the deli menu.
poster(0, X0 + 0.715, 1.3, F + 2.255, 1.4, 0.35, 1, 'st_beer')
poster(0, X1 - 0.02, 1.35, 2.3, 2.0, 0.5, -1, 'st_wine')
poster(0, X1 - 0.02, 4.75, 2.32, 1.4, 1.4, -1, 'st_deli')
# The deli worktop behind the case.
own.box((X1 - 0.5, 3.3, F), (X1, 6.3, 0.92), WOOD, 0.8)
own.box((X1 - 0.53, 3.27, 0.92), (X1, 6.33, 0.96), 'tiletop', 1.0, light=(200, 150))
# The front windows: a low wooden display inside the two windows at the left.
own.box((-9.1, Y0 + 0.14, F), (-6.3, Y0 + 0.6, 0.62), WOOD, 0.8)
# Posters in the windows, towards the street, with a plain back.
for x, texture, w, h in ((-8.45, 'st_sixpack', 0.5, 0.5), (-6.85, 'st_wineday', 0.5, 0.5)):
    poster(1, FACE + 0.055, x, 1.78, w, h, -1, texture, light=(190, 140))
    poster(1, FACE + 0.062, x, 1.78, w, h, 1, ALU, light=(190, 140))
# Signs on the wall of the store room.
poster(1, PART - 0.02, (STAFF[0] + STAFF[1]) / 2, 2.35, 0.8, 0.2, -1, 'st_staff')
poster(1, PART - 0.02, -1.45, 1.6, 0.8, 0.4, -1, 'st_note')
poster(1, Y1 - 0.02, -2.9, 1.55, 0.75, 0.75, -1, 'st_list')
# Price cards on the ends of the shelves, towards the door and towards the back.
for x, texture in ((-7.0, 'st_sixpack'), (-4.6, 'st_wineday')):
    poster(1, -1.145, x, 0.98, 0.62, 0.62, -1, texture)
for x, texture in ((-7.0, 'st_chips'), (-4.6, 'st_whiskey')):
    poster(1, 2.955, x, 0.98, 0.62, 0.62, 1, texture)
# A pallet for the crates in the store room.
for y in (9.95, 10.45, 10.95):
    own.box((-9.3, y, F), (-7.0, y + 0.12, F + 0.1), 'des_ghotwood1', 1.0, solid=False)
own.box((-9.35, 9.9, F + 0.1), (-6.95, 11.12, F + 0.14), 'des_ghotwood1', 1.0)
# ---------------------------------------------------------------------------------------------------- the shop
# The bottles and the bags of chips are cheap models of our own, all with one texture: a picture of each bottle of the game
# from the front, a strip of each for the row behind, and the fronts of the bags.
# The bottles: green wine, whiskey, two beers, KBeer and dark wine.
BOTTLES = (1509, 1520, 1543, 1544, 1950, 1664)
GREEN_WINE, SPIRIT, RED_BEER, GOLD_BEER, K_BEER, DARK_WINE = range(6)
# Beer, wine and whiskey in the order in which they stand on a board.
BEER, BIG = (GOLD_BEER,) * 3 + (RED_BEER,) * 3, (K_BEER,)
WINE, WHISKEY = (GREEN_WINE,) * 3 + (DARK_WINE,) * 2, (SPIRIT,) * 3 + (GREEN_WINE,)
CHIPS = 'bags'
STEP = 0.19                     # from one bottle to the next
ATLAS = 1024
TILE, TILE_HIGH, STRIP_HIGH, IN_STRIP = 80, 384, 104, 8
BAG_WIDE, BAG_HIGH = 256, 170
SHAPES = []                     # for each bottle: (width, height, radius of the body and of the neck, height of the shoulder and of the neck)


def bottle_picture(number):
    """The bottle of the game, seen straight from the front, as (picture, where the bottle is, width, height)."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, np.zeros(3), np.eye(3), number=number)
    v = np.vstack([q.v for q in thing.parts])
    low, high = v.min(0), v.max(0)
    wide, tall, middle = high[0] - low[0], high[2] - low[2], (low + high) / 2
    size = (256, int(round(256 * tall / wide)))
    small = txd.image                       # the pictures of the kit use textures of 128; a label needs the whole one
    txd.image = lambda archive, texture, size=256: small(archive, texture, 256)
    try:
        picture = scene.picture([thing], middle - (0, 6.0, 0), middle, size, math.degrees(2 * math.atan(wide / 2 / 6.0)))
    finally:
        txd.image = small
    a = np.asarray(picture.convert('RGB')).astype(float)
    there = ~(abs(a - (150, 185, 215)) <= 3).all(2)
    # Beside the bottle: the colour of its edge, so that the sides of our model have no other colour.
    for row_ in range(a.shape[0]):
        inside = np.flatnonzero(there[row_])
        if len(inside):
            a[row_, :inside[0]], a[row_, inside[-1] + 1:] = a[row_, inside[0]], a[row_, inside[-1]]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)), there, wide, tall


def chips_front(name, taste, ground, ink, art=None):
    """The front of a bag of chips: a brand, a taste, and a picture of the game."""
    bag_ = Image.new('RGB', (BAG_WIDE, BAG_HIGH), ground)
    d = ImageDraw.Draw(bag_)
    for y in (0, BAG_HIGH - 12):           # the crimped ends
        d.rectangle((0, y, BAG_WIDE, y + 11), fill=(196, 196, 188))
        for x in range(4, BAG_WIDE, 10):
            d.line((x, y, x, y + 11), fill=(140, 140, 134), width=3)
    middle = 92 if art else BAG_WIDE // 2
    for y, text, tall in ((48, name[0], 46), (92, name[1], 46), (134, taste, 24)):
        size = tall
        while d.textlength(text, font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf', size)) > (168 if art else 236):
            size -= 1
        d.text((middle, y), text, font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf', size), fill=ink, anchor='mm',
               stroke_width=2, stroke_fill=ground)
    if art:
        bag_.paste(art.resize((76, 122), Image.LANCZOS), (176, 22))
    return bag_


def poster_part(texture, box):
    return txd.decode(txd.load('7_11_posters')[texture]).convert('RGB').crop(box)


BAGS = [(('PHAT', 'CHIPS'), 'SEA SALT', (236, 188, 40), (130, 24, 18), None),
        (('PHAT', 'CHIPS'), 'HOT BBQ', (140, 30, 24), (250, 214, 90), None),
        (('24-7', 'CRISPS'), 'SOUR CREAM', (226, 230, 218), (22, 110, 60), None),
        (('CORN', 'CURLS'), 'BIGLOGS', (232, 118, 28), (255, 244, 214), ('cokopops_1', (10, 10, 190, 200))),
        (('MUNKY', 'NUTS'), 'ROASTED', (30, 96, 52), (246, 232, 180), ('munkyjuice_2', (30, 90, 230, 400))),
        (('PRETZEL', 'TWISTS'), '24-7 SAVINGS', (40, 74, 150), (244, 244, 236), None)]

atlas = Image.new('RGB', (ATLAS, ATLAS), (92, 82, 70))
for i, number in enumerate(BOTTLES):
    picture, there, wide, tall = bottle_picture(number)
    atlas.paste(picture.resize((TILE, TILE_HIGH), Image.LANCZOS), (TILE * i, 0))
    # The shape: how wide the picture of the bottle is at each height, from the foot up.
    widths = there[::-1].sum(1) / there.shape[1] * wide / 2
    heights = (np.arange(len(widths)) + 0.5) / len(widths) * tall
    body, neck = np.percentile(widths[:len(widths) // 2], 80), np.median(widths[int(len(widths) * 0.8):int(len(widths) * 0.95)])
    shoulder = heights[np.flatnonzero((widths < 0.9 * body) & (heights > 0.3 * tall))[0]]
    narrow = heights[np.flatnonzero((widths < neck + 0.25 * (body - neck)) & (heights > shoulder))[0]]
    SHAPES.append((wide, tall, body, neck, shoulder, max(narrow, shoulder + 0.02)))
    # The row behind: the same bottles side by side, a little darker.
    mask = Image.fromarray((there * 255).astype(np.uint8)).resize((30, STRIP_HIGH - 4), Image.LANCZOS)
    small = ImageEnhance.Brightness(picture.resize((30, STRIP_HIGH - 4), Image.LANCZOS)).enhance(0.72)
    atlas.paste((34, 28, 24), (0, TILE_HIGH + STRIP_HIGH * i, 512, TILE_HIGH + STRIP_HIGH * (i + 1)))  # shadow between the bottles
    for k in range(IN_STRIP):
        atlas.paste(small, (k * 512 // IN_STRIP + 17, TILE_HIGH + STRIP_HIGH * i + 3), mask)
for i, (name, taste, ground, ink, art) in enumerate(BAGS):
    atlas.paste(chips_front(name, taste, ground, ink, art and poster_part(*art)), (512 + BAG_WIDE * (i % 2), BAG_HIGH * (i // 2)))
p.texture('st_goods', atlas)

stocked = []                    # the goods of the fixture that is being filled


def stock(v, uv, t, facing, light=(190, 138)):
    """Faces with the texture of the goods, turned so that their front is towards facing."""
    v, t = np.asarray(v, float), [list(q) for q in t]
    front = np.array((*facing, 0.0))
    for q in t:
        a, b, c = v[q]
        if np.cross(b - a, c - a) @ front < 0:
            q.reverse()
    colour = lambda k: np.tile(np.array((k, k - 3, k - 8, 255), np.uint8), (len(v), 1))
    stocked.append(dff.Part(v, t, np.zeros(len(t), int), [dff.material('st_goods')], np.asarray(uv, float) / ATLAS,
                            np.tile(front, (len(v), 1)), colour(light[0]), colour(light[1])))


def stand(kind, x, y, z, facing, light=(190, 138)):
    """One bottle on a board at (x, y, z), its label towards facing = (x, y). It has only the three sides that are seen."""
    wide, tall, body, neck, shoulder, narrow = SHAPES[kind]
    front, right = np.array((*facing, 0.0)), np.array((-facing[1], facing[0], 0.0))
    v, uv = [], []
    for high, radius in ((0.0, body), (shoulder, body), (narrow, neck), (tall, neck)):
        for angle in (-90, -30, 30, 90):
            across, out = radius * math.sin(math.radians(angle)), radius * math.cos(math.radians(angle))
            v.append(np.array((x, y, z + high)) + right * across + front * out)
            uv.append((TILE * kind + TILE * min(max(0.5 + across / wide, 0.02), 0.98), TILE_HIGH * (1 - 0.996 * high / tall) - 1))
    t = [q for ring in range(3) for i in range(4 * ring, 4 * ring + 3) for q in ((i, i + 1, i + 5), (i, i + 5, i + 4))]
    stock(v, uv, t, facing, light)


def behind(kind, x, y0, y1, z, facing, light=(190, 138)):
    """The row behind the bottles: one flat strip with a picture of them, from y0 to y1."""
    tall, long_ = SHAPES[kind][1], IN_STRIP * STEP
    right = -facing[1], facing[0]           # where the picture runs to, for someone who looks at it
    top = TILE_HIGH + STRIP_HIGH * kind
    for k in range(int(math.ceil((y1 - y0) / long_))):
        a, b = y0 + k * long_, min(y0 + (k + 1) * long_, y1)
        first, last = (a, b) if right[1] > 0 else (b, a)
        share = (b - a) / long_
        v = [(x, first, z), (x, last, z), (x, last, z + tall), (x, first, z + tall)]
        uv = [(0, top + STRIP_HIGH - 1), (512 * share, top + STRIP_HIGH - 1), (512 * share, top + 1), (0, top + 1)]
        stock(v, uv, [(0, 1, 2), (0, 2, 3)], facing, light)


def bag(design, x, y, z, facing):
    """A bag of chips on a board, full in the middle and flat at its closed ends, its picture towards facing."""
    front, right = np.array((*facing, 0.0)), np.array((-facing[1], facing[0], 0.0))
    v, uv = [], []
    def point(u, high, out):
        v.append(np.array((x, y, z + high)) + right * (u - 0.5) * 0.21 + front * out)
        uv.append((512 + BAG_WIDE * (design % 2) + 1 + (BAG_WIDE - 2) * u,
                   BAG_HIGH * (design // 2) + BAG_HIGH - 1 - (BAG_HIGH - 2) * high / 0.128))

    for u, high, out in ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.064, 0.0), (0.5, 0.064, 0.065), (1.0, 0.064, 0.0), (0.0, 0.128, 0.0),
                         (1.0, 0.128, 0.0)):
        point(u, high, out)
    stock(v, uv, [(0, 1, 3), (0, 3, 2), (1, 4, 3), (2, 3, 5), (3, 4, 6), (3, 6, 5)], facing, (215, 160))


def row(kinds, x, y0, y1, z, facing, start=0, light=(190, 138)):
    """A row along y from y0 to y1."""
    step = 0.23 if kinds == CHIPS else STEP
    count = int((y1 - y0) / step)
    for i in range(count):
        y = y0 + (y1 - y0 - (count - 1) * step) / 2 + i * step
        if kinds == CHIPS:
            for k in range(2):
                bag((i + start + 3 * k) % len(BAGS), x, y, z + 0.13 * k, facing)
        else:
            stand(kinds[(i + start) % len(kinds)], x, y, z, facing, light)


def put_goods(name):
    """Make one model of the goods that were stocked since the last one. A model for each fixture is culled better."""
    goods = dff.merge(stocked)
    # All have the same material. One entry for it, or the kit draws every bottle by itself and the checks take much longer.
    goods.materials, goods.mat = goods.materials[:1], np.zeros(len(goods.t), int)
    p.make([goods], (0, 0, 0), name=name)
    stocked.clear()


def carton(x0, x1, y0, y1, z0, z1, light=(185, 135)):
    """A carton of beer."""
    for axis, at, low, high, side in ((0, x0, (y0, z0), (y1, z1), -1), (0, x1, (y0, z0), (y1, z1), 1),
                                      (1, y0, (x0, z0), (x1, z1), -1), (1, y1, (x0, z0), (x1, z1), 1)):
        own.rect(axis, at, low, high, side, 'st_case', fit=True, light=light)
    own.rect(2, z1, (x0, y0), (x1, y1), 1, 'st_card', light=light)


def solid_box(low, high):
    """Collision only."""
    part = block(low, high)
    own.solid.add(part.v, part.t, 4)


def board(x0, x1, y0, y1, top, front):
    """A board of a shelf with its top at `top`, and the strip for the prices on its front edge (at x = front)."""
    own.box((x0, y0, top - 0.035), (x1, y1, top), 'st_shelf', 1.0, light=(170, 122), solid=False)
    own.rect(2, top - 0.035, (x0, y0), (x1, y1), -1, 'st_shelf', 1.0, light=(120, 90))
    edge = (front - 0.012, front) if front == x1 else (front, front + 0.012)
    own.box((edge[0], y0, top - 0.045), (edge[1], y1, top + 0.012), 'st_rail', 1.0, light=(180, 130), solid=False)


LEVELS = (F + 0.14, F + 0.58, F + 1.02)


def island(name, x, y0, y1, halves):
    """A free shelf unit along y, with goods on both sides. halves: the goods of the front and of the back half."""
    own.box((x - 0.38, y0, F), (x + 0.38, y1, F + 0.14), 'st_back', 1.0, light=(150, 105), solid=False)
    own.box((x - 0.02, y0, F + 0.14), (x + 0.02, y1, F + 1.45), 'st_back', 1.0, light=(160, 112), solid=False)
    for a, b in ((y0, y0 + 0.04), (y1 - 0.04, y1)):
        own.box((x - 0.4, a, F), (x + 0.4, b, F + 1.45), WOOD, 0.8, solid=False)
    own.box((x - 0.4, y0, F + 1.45), (x + 0.4, y1, F + 1.485), WOOD, 0.8, solid=False)
    own.rect(2, F + 1.45, (x - 0.4, y0), (x + 0.4, y1), -1, WOOD, 0.8)
    middle = (y0 + y1) / 2
    for side in (-1, 1):
        for level, z in enumerate(LEVELS):
            inner, outer = x + side * 0.02, x + side * 0.39
            if level:
                board(min(inner, outer), max(inner, outer), y0 + 0.04, y1 - 0.04, z, outer)
            for (a, b), kinds in zip(((y0 + 0.05, middle - 0.03), (middle + 0.03, y1 - 0.05)), halves):
                wanted = kinds[level]
                row(wanted, x + side * 0.31, a, b, z, (side, 0), start=2 * level)
                if wanted != CHIPS:
                    behind(wanted[0], x + side * 0.17, a, b, z, (side, 0))
        put_goods(name + ('_w' if side < 0 else '_e'))       # one model for each side of the back panel
    solid_box((x - 0.4, y0, F), (x + 0.4, y1, F + 1.485))


def wall_unit(side, y0, y1, levels):
    """Shelves against the side wall: side -1 on the left, 1 on the right. levels: the goods from the floor up."""
    wall, out = (X0, 1) if side < 0 else (X1, -1)
    at = lambda d: wall + out * d
    span = lambda a, b: (min(at(a), at(b)), max(at(a), at(b)))
    for low, high, texture, z0, z1 in (((0.0, 0.34), (y0, y1), 'st_back', F, F + 0.14), ((0.005, 0.03), (y0, y1), 'st_back', F + 0.14, F + 1.9),
                                       ((0.0, 0.36), (y0 - 0.04, y0), WOOD, F, F + 1.9), ((0.0, 0.36), (y1, y1 + 0.04), WOOD, F, F + 1.9),
                                       ((0.0, 0.36), (y0 - 0.04, y1 + 0.04), WOOD, F + 1.9, F + 1.935)):
        x0, x1 = span(*low)
        own.box((x0, high[0], z0), (x1, high[1], z1), texture, 0.8, light=(160, 112), solid=False)
    for level, models in enumerate(levels):
        z = F + 0.14 + 0.44 * level
        if level:
            board(*span(0.03, 0.35), y0, y1, z, at(0.35))
        row(models, at(0.27), y0 + 0.02, y1 - 0.02, z, (out, 0), start=level)
        if models != CHIPS:
            behind(models[0], at(0.13), y0 + 0.02, y1 - 0.02, z, (out, 0))
    x0, x1 = span(0.0, 0.36)
    solid_box((x0, y0 - 0.04, F), (x1, y1 + 0.04, F + 1.93))


def coolers(y0, y1, doors):
    """Beer coolers on the left wall, with glass doors."""
    x = lambda d: X0 + d
    white = (215, 180)
    own.box((x(0.0), y0, F), (x(0.04), y1, F + 2.05), 'st_alu', 1.0, light=white, solid=False)
    own.box((x(0.0), y0, F), (x(0.66), y1, F + 0.2), 'cj_sheetmetal', 1.0, light=(160, 112), solid=False)
    own.box((x(0.0), y0, F + 2.05), (x(0.7), y1, F + 2.46), 'cj_sheetmetal', 1.0, light=(170, 122), solid=False)
    own.rect(2, F + 2.05, (x(0.0), y0), (x(0.7), y1), -1, 'st_alu', 1.0, light=(255, 245))
    for a, b in ((y0, y0 + 0.05), (y1 - 0.05, y1)):
        own.box((x(0.0), a, F), (x(0.7), b, F + 2.46), 'cj_sheetmetal', 1.0, light=(170, 122), solid=False)
    for z in (F + 0.66, F + 1.12, F + 1.58):
        board(x(0.04), x(0.6), y0 + 0.05, y1 - 0.05, z, x(0.6))
    wide = (y1 - y0 - 0.1) / doors
    for i in range(doors):
        a = y0 + 0.05 + i * wide
        for level, z in enumerate((F + 0.66, F + 1.12, F + 1.58)):
            models = BIG if (i + level) % 5 == 4 else BEER
            row(models, x(0.52), a + 0.02, a + wide - 0.02, z, (1, 0), start=i * 3 + level, light=white)
        # cartons at the bottom
        for k in range(2):
            b = a + 0.04 + k * (wide - 0.08) / 2
            carton(x(0.2), x(0.56), b, b + (wide - 0.12) / 2, F + 0.2, F + 0.46, light=(200, 160))
        for u, v in ((a, a + 0.035), (a + wide - 0.035, a + wide)):
            own.box((x(0.65), u, F + 0.2), (x(0.7), v, F + 2.05), 'st_alu', 1.0, light=(190, 140), solid=False)
        for u, v in ((F + 0.2, F + 0.25), (F + 2.0, F + 2.05)):
            own.box((x(0.65), a + 0.035, u), (x(0.7), a + wide - 0.035, v), 'st_alu', 1.0, light=(190, 140), solid=False)
        own.box((x(0.7), a + wide - 0.12, F + 0.95), (x(0.73), a + wide - 0.085, F + 1.45), 'st_dark', 1.0, solid=False)
        c = np.array([(x(0.675), a, F + 0.2), (x(0.675), a + wide, F + 0.2), (x(0.675), a + wide, F + 2.05), (x(0.675), a, F + 2.05)])
        glass.face(c, (1, 0, 0), GLASS, lambda pts: pts[:, 1:] * 0.5, light=(200, 150))
    for level, z in enumerate((F + 0.66, F + 1.12, F + 1.58)):
        behind((RED_BEER, GOLD_BEER)[level % 2], x(0.3), y0 + 0.06, y1 - 0.06, z, (1, 0), light=white)  # from end to end
    solid_box((x(0.0), y0, F), (x(0.72), y1, F + 2.46))


# Beer coolers along the left wall, chips at its far end, and two free shelf units in the middle.
coolers(-1.2, 3.8, 5)
put_goods('ar_st_beers')
wall_unit(-1, 4.35, 6.25, (CHIPS, CHIPS, CHIPS, CHIPS))
put_goods('ar_st_chips')
island('ar_st_beer', -7.0, -1.14, 2.95, ((BIG, BEER, BEER), (CHIPS, CHIPS, CHIPS)))     # the cards: 6 PACK in front, CHIPS behind
island('ar_st_wine', -4.6, -1.14, 2.95, ((WINE, WINE, WINE), (WHISKEY, WHISKEY, WHISKEY)))
for y in (-1.05, -0.62, -0.19, 0.24):                                     # cartons of beer on top of the beer half
    carton(-7.17, -6.83, y, y + 0.4, F + 1.485, F + 1.72)
# Wine and whiskey along the right wall, past the till, under their sign.
wall_unit(1, 0.4, 2.3, (WINE, WINE, WHISKEY, WHISKEY))
put_goods('ar_st_spirits')
# Cartons stacked by the window: three, two and one high.
for level, count in enumerate((4, 3, 2)):
    for i in range(count):
        y = -3.75 + 0.21 * level + 0.43 * i
        carton(X0 + 0.04, X0 + 0.42, y, y + 0.4, F + 0.24 * level, F + 0.24 * (level + 1))
        carton(X0 + 0.45, X0 + 0.83, y, y + 0.4, F + 0.24 * level, F + 0.24 * (level + 1))
solid_box((X0, -3.78, F), (X0 + 0.85, -2.0, F + 0.72))
# The boards behind the till: whiskey and wine, and chips at the far end.
TILL_LEVELS = (F + 1.08, F + 1.49, F + 1.90)
for level, z in enumerate(TILL_LEVELS):
    board(X1 - 0.2, X1, -3.45, -0.02, z, X1 - 0.2)
    row(WHISKEY if level < 2 else WINE, X1 - 0.1, -3.42, -0.85, z, (-1, 0), start=level)
    behind(SPIRIT if level < 2 else GREEN_WINE, X1 - 0.02, -3.42, -0.85, z, (-1, 0))
put_goods('ar_st_till')                   # one model for each side of the upright
for level, z in enumerate(TILL_LEVELS):
    row(CHIPS, X1 - 0.1, -0.82, -0.04, z, (-1, 0), start=level)
put_goods('ar_st_bags')
for y in (-3.47, -0.84, -0.03):
    own.box((X1 - 0.2, y, F + 0.96), (X1, y + 0.02, F + 1.9), WOOD, 0.8, solid=False)
# Cartons of beer on the two metal shelves of the store room, at the heights of their boards, and on the pallet.
for level, ys, xs in ((0, (7.4, 8.0, 8.9), (-9.1, -8.3, -7.2)), (1, (7.7, 9.1), (-8.9, -7.6)), (2, (7.5, 8.4), (-8.0, -7.0))):
    z = F + (0.36, 0.84, 1.28)[level]
    for y in ys:
        carton(X0 + 0.1, X0 + 0.5, y, y + 0.45, z, z + 0.26, light=(150, 105))
    for x in xs:
        carton(x, x + 0.45, Y1 - 0.5, Y1 - 0.1, z, z + 0.26, light=(150, 105))
for level, count in enumerate((5, 4, 3, 2)):
    for i in range(count):
        for y in (10.0, 10.56):
            x = -9.25 + 0.22 * level + 0.44 * i
            carton(x, x + 0.42, y, y + 0.5, F + 0.14 + 0.25 * level, F + 0.39 + 0.25 * level, light=(150, 105))
solid_box((-9.27, 9.98, F + 0.14), (-7.0, 11.08, F + 1.1))
own.make('ar_st_furn')
glass_thing = glass.make('ar_st_glass')
glass_thing.flags = 0x200004                     # seen from both sides, and drawn last
# The till of the 24/7 shops: the keys and the screen face the seller.
TILL = np.array((-2.0, -1.0, F))
add(1984, TILL + (0, -2.01, 0), 90)
CLERK, PAY = TILL + (1.02, -0.1, 0), TILL + (-1.05, -0.1, 0)   # at the register, at the far end of the counter
# The deli case, its front to the shop, and coffee on the worktop behind it.
add(1845, (-2.0, 4.75, F), -90)
add(2500, (-0.62, 3.7, 0.96), -90)
add(2500, (-0.62, 4.15, 0.96), -90)
# What the room of the game had: drinks, snacks and the two arcade machines.


def machine(number, at, turn=0):
    """A vending machine of the game. Its file also has the broken machine, which the game shows only after damage."""
    thing = add(number, at, turn)
    thing.parts = thing.parts[1:]


machine(1775, (-8.55, PART - 0.46, F + 1.09))
machine(1776, (-7.2, PART - 0.42, F + 1.11))
add(2779, (-5.75, PART - 0.5, F))
add(2872, (-4.75, PART - 0.5, F))
# Baskets by the door.
add(1885, (-1.45, Y0 + 0.4, F))
add(1885, (-0.75, Y0 + 0.4, F))
# Bottles on the display in the windows, with their labels to the street.
for i, x in enumerate((-9.0, -8.82, -8.64, -8.2, -8.02, -7.84, -7.45, -7.3, -7.12, -6.75, -6.57, -6.42)):
    for facing in ((0, -1), (0, 1)):        # they are seen from the shop too
        stand((DARK_WINE, GOLD_BEER, GREEN_WINE, RED_BEER)[(i // 3 + i) % 4], x, Y0 + 0.30 + 0.12 * (i % 3 == 1), 0.62, facing)
put_goods('ar_st_display')
# Store room.
# The metal shelves of the store room are a copy of a model of the game. The one of the game is only seen from 30 m,
# so people would see it appear.
SHELVES = assets.models()[2063]
shelf = scene.Thing(SHELVES[0], SHELVES[1], local(0, 0, 0), B.rows, number=2063)
for name in {m['texture'].lower() for q in shelf.parts for m in q.materials if m['texture']}:
    p.texture(name, like=(SHELVES[1], name))
first = p.make(shelf.parts, (X0 + 0.32, 8.45, F + 0.91), shelf.collision, rows=rows_turn(90) @ B.rows, name='ar_st_metal')
p.room.append(scene.Thing(first.name, first.archive, local(-8.0, Y1 - 0.31, F + 0.91), B.rows, first.parts, first.collision, first.number))
# Stock in cardboard boxes: (model, x, y, height of its middle).
for number, x, y, z in ((1221, -0.85, 11.1, 0.46), (1221, -1.9, 11.1, 0.46), (1230, -1.3, 11.1, 1.32), (1220, -0.7, 10.1, 0.34),
                        (1230, -2.85, 11.2, 0.40)):
    add(number, (x, y, F + z))
piece('table', -1.45, 7.5, 0, keep=('board64_law',))
add(2852, (-1.0, 7.55, F + 0.72))
add(2894, (-1.85, 7.5, F + 0.72), 200)
add(1721, (-1.45, 8.3, F), 180).collision = block((-0.25, -0.25, 0.0), (0.25, 0.25, 0.95))
# Doors. Front: a glass door where the painted one is. Store room: a plain door. Back: the metal door of the game in its painted place.
p.door('shop_narrow', (-3.52, FACE + 0.074, F), 0)
p.door('panel', (STAFF[0] - 0.03, PART + THICK / 2, F), 0)
add(1533, (-5.428, 11.89, F - 0.02))

# ---------------------------------------------------------------------------------------------------- the building
PAINTED = ('711shop1', 'sw_backdoor02')
parts = [q.keep([i for i in range(len(q.t)) if q.texture(i) not in PAINTED]) for q in B.parts]
solid = B.collision
# The building keeps its collision in the painted front, except where the door and the panes are.
FRONT_CUTS = tuple(((s0, -5.3, z0), (s1, Y0 + 0.05, z1)) for s0, s1, z0, z1 in SOLID_HOLES)
for low, high in (((X0, Y0 + 0.01, 0.0), (X1, Y1, H)),                                  # the rooms
                  ((-5.43, Y1 - 0.1, 0.0), (-3.89, 12.45, 2.51))) + FRONT_CUTS:         # the back door, the front
    solid = cut.collision(solid, low, high)
# The sides of the recess of the back door.
for x, f in ((BACK[0] - 0.08, 1), (BACK[1] + 0.08, -1)):
    c = np.array([(x, 11.9, 0.0), (x, 12.36, 0.0), (x, 12.36, 2.51), (x, 11.9, 2.51)])
    t = np.array([(0, 1, 2), (0, 2, 3)])
    solid.add_faces(c, t, int(solid.mat[0]))
    solid.add_faces(c, t[:, ::-1], int(solid.mat[0]))
p.change_building(parts, solid)

# The frame of the back door, in the plane of the painted door, from the sides of the recess to the doorway.
jamb = Model(p)
for low, high in (((-5.43, F), (BACK[0], 2.51)), ((BACK[1], F), (-3.89, 2.51)), ((BACK[0], BACK[3]), (BACK[1], 2.51))):
    jamb.rect(1, 11.96, low, high, 1, 'cj_sheetmetal', 1.0, light=(120, 70))
jamb.make('ar_st_jamb')

# ---------------------------------------------------------------------------------------------------- shop, teleport, zone
p.remove_door('X7_11S', -2103.73, -2432.19)
pts = p.world([(x, y, z) for x in (-10.1, 0.1) for y in (-5.3, 12.1) for z in (-0.5, 3.6)])
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*pts.min(0), *pts.max(0))


def node(x, y, z=F + 0.04):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z))


NODES = [(-3.05, -6.4), (-3.05, -3.9), (-3.35, -2.3), (-3.2, 3.7), (-5.9, -2.3), (-5.9, 3.7), (-8.25, -2.2), (-8.25, 3.9),
         (-3.0, 4.75), (-5.75, 5.3), (-5.9, -0.6), (-8.25, 2.6), tuple(PAY[:2])]
LINKS = '1-2,2-3,3-4,2-5,5-11,11-6,5-7,7-12,12-8,4-9,4-6,6-8,6-10,3-13'
turn = lambda h: (h + ANGLE) % 360      # the game counts counter-clockwise from north; in the building 0 faces +y
SPOTS = [(9, 270), (10, 0), (11, 90), (12, 90)]
CLERK_HEADING = 90
p.ini = '''[Indoor.StoreAngelPine]
Box=%s
Rotation=%.4f
Name=X7_11S
Audio=seven11
Sky=4
Windows=1

[Shop.StoreAngelPine]
Center=%s
PickRadius=30
Max=2
Interval=15,40
Clerk=48, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=13, %.0f
''' % (box, ANGLE % 360, node(-4.0, 1.0), *local(*(CLERK + (0, 0, 1.0))), turn(CLERK_HEADING), node(-22, -8.5), node(14, -8.5),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(270))
# Two customers who are inside already when CJ arrives: (model, place, heading in the building, animation).
CROWD = [(161, (-8.35, 0.5), 90, 'COP_AMBIENT, Coplook_loop'),          # chooses beer at the coolers
         (31, (-5.9, 1.6), 270, 'COP_AMBIENT, Copbrowse_loop')]        # looks along the bottles
p.ini += '\n[Crowd.StoreAngelPine]\nCenter=%s\n' % node(-4.0, 1.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 0.04), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
# As in the 24/7 shops of the game with Busy Pedestrians, a customer has a basket.
p.script('AR Basket Store', people_.basket(local(-4.0, 1.0, F + 1.0), 7.0))

# ---------------------------------------------------------------------------------------------------- what must work
p.street = local(-3.05, -7.0, 0.3)
p.opening((DOOR[0], FACE, F), (DOOR[1], Y0, DOOR[3]))
for s0, s1, z0, z1 in PANES:
    p.opening((s0, FACE, z0), (s1, Y0, z1))
p.opening((BACK[0], Y1, F), (BACK[1], 11.96, BACK[3]))
p.opening((STAFF[0], PART, F), (STAFF[1], PART + THICK, STAFF[3]))
p.goals = {name: local(*q) for name, q in {
    'inside the door': (-3.05, -3.9, 0.3), 'in front of the seller': tuple(PAY + (0, 0, 0.25)), 'behind the till': tuple(CLERK + (0, 0, 0.25)),
    'window display': (-7.5, -3.4, 0.3), 'beer coolers': (-8.3, 1.0, 0.3), 'middle aisle': (-5.9, 1.0, 0.3), 'deli': (-3.0, 4.75, 0.3),
    'arcade': (-5.75, 5.5, 0.3), 'drinks machine': (-8.55, 5.3, 0.3), 'store room': (-3.4, 7.8, 0.3), 'store room shelves': (-8.6, 8.5, 0.3),
    'desk': (-2.7, 8.3, 0.3), 'behind the back door': (-4.6, 13.2, 0.3)}.items()}
EYES = [local(*q) for q in ((-3.1, -3.6, 1.7), (-5.9, -3.0, 1.7), (-8.3, -3.0, 1.7), (-8.3, 4.4, 1.7), (-5.9, 4.4, 1.7), (-3.2, 1.0, 1.7),
                            (-3.0, 5.6, 1.7), (-0.8, -1.9, 1.7), (-0.9, -4.2, 1.7), (-3.4, 7.8, 1.7), (-4.7, 11.0, 1.7), (-8.5, 7.6, 1.7),
                            (-1.0, 9.6, 1.7), (-4.7, 7.8, 1.7))]
DOORS = ('gen_doorext12',)


def look(eye, target, size=(800, 500), fov=75, things=None, **kw):
    return scene.picture(things or p.things(), local(*eye), local(*target), size, fov, **kw)


def progress():
    """One picture of the room in the building, without its roof."""
    path = os.path.join(p.save(), 'progress.png')
    picture = look((-5.0, -12.0, 16.0), (-5.0, 1.5, 0.0), (1600, 900), 68, cut=B.position[2] + 2.6)
    picture.save(path + '.new.png')
    os.replace(path + '.new.png', path)


def sheet():
    views = [look((-5.0, -14.0, 2.4), (-5.0, 0.0, 1.4), fov=55), look((8.0, 22.0, 3.0), (-4.0, 11.0, 1.2), fov=55),
             look((-3.1, -4.3, 1.75), (-7.0, 2.0, 1.1), fov=85), look((-6.0, -3.5, 1.75), (-1.0, -0.5, 1.1), fov=85),
             look((-3.3, 1.2, 1.75), (-1.0, 5.2, 1.0), fov=85), look((-3.2, 2.6, 1.75), (-7.5, 6.6, 1.0), fov=85),
             look((-8.4, -3.3, 1.75), (-9.3, 3.0, 1.0), fov=85), look((-8.5, 4.6, 1.75), (-4.5, -4.5, 1.1), fov=85),
             look((-0.9, -4.0, 1.75), (-4.5, -3.5, 1.1), fov=85), look((-3.0, 7.3, 1.75), (-8.5, 11.0, 0.9), fov=85),
             look((-6.5, 7.3, 1.75), (-1.0, 9.5, 0.9), fov=85), look((-4.6, 8.2, 1.75), (-4.6, 11.7, 1.2), fov=85),
             look((-5.0, -0.5, 22.0), (-5.0, 3.0, 0.0), fov=55, cut=B.position[2] + 2.6),
             look((-5.0, -0.5, 22.0), (-5.0, 3.0, 0.0), fov=55, cut=B.position[2] + 1.3, collision=True)]
    out = Image.new('RGB', (1600, 500 * ((len(views) + 1) // 2)))
    for i, v in enumerate(views):
        out.paste(v, (800 * (i % 2), 500 * (i // 2)))
    out.save(os.path.join(p.save(), 'views.png'))


def unpack_textures():
    """Unpack every texture once before the checks. Their four threads fail when two unpack the same new texture (kit/txd.py)."""
    for thing in p.things():
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])


if __name__ == '__main__':
    unpack_textures()
    if '--quick' not in sys.argv:
        problems = p.check(EYES, DOORS)
        print('\n'.join(problems) or 'every check passed')
    print(p.save(), 'zone box:', box)
    progress()
    sheet()
