"""The main building of the truck stop east of Angel Pine: a 24/7 shop, a diner, a lobby and two toilets.

The building is 25 x 7 m inside, with an annex of 11.5 x 3.8 m at the back. Every 24/7 room of the game is too deep for it, so the
shop is a room of its own with the walls, floor and shelves of the game. The till, the seller and the point in front of it have the
arrangement of the X7_11S shop of OSA (Roboi's Food Mart)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import people as people_
import scene
from flat import Model
from place import Place
import sets

p = Place('TruckStopShop', 'cw_tsblock', (-1562, -2730), 12280)
B = p.building
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))


def local(*q):
    return p.world(q)[0]


# Frame of the building: x to the east along the front, y to the back. Floor of all rooms at z 0.
X0, X1 = -12.38, 12.42          # inner faces of the end walls
Y0, Y1 = -3.37, 3.43            # inner faces of the front and back wall
H = 3.0                         # ceiling of the main hall
F = 0.016                       # floor, just above the flat faces of the building
AY0, AY1, AH = 3.55, 7.29, 2.45  # the annex
AX0 = 1.21                       # inner face of the thick west wall of the annex, at the back door
DINER_X, SHOP_X = -4.6, 2.4     # the two partitions of the main hall

# ---------------------------------------------------------------------------------------------------- textures
for name, archive in (('ws_stationfloor', 'genintint711_1'), ('711_walltemp', 'genintint711_1'), ('cj_white_wall2', 'genintint711_1'),
                      ('gun_ceiling1128', 'genintint711_1'), ('gun_ceiling3', 'genintint711_1'), ('bwtilebroth', 'genintint711_1'),
                      ('cj_sheetmetal', 'genintint711_1'), ('mp_diner_woodwall', 'rybath'), ('mp_apt1_bathfloor1', 'rybath'),
                      ('tiletop', 'rybath'), ('mp_apt1_ceiling', 'rybath'), ('cw2_logwall', 'cw_truckstopcs_t'),
                      ('des_ghotwood1', 'cw_truckstopcs_t'), ('a51_glass', 'a51_alpha'), ('cokopops_1', '7_11_posters'), ('cos_liqbots', 'ufo_bar'), ('cj_sweets', 'cj_commercial'), ('shelf5', 'shop_shelf1'),
                      ('ah_mirror', 'whorebar'),
                      ('munkyjuice_2', '7_11_posters'), ('cj_7_11_post', '7_11_posters'), ('diner_tbl1', 'dinerseat1')):
    p.texture(name, like=(archive, name))
sets.glass(p)  # clear glass, not the wavy one of the game


def font(size, bold=True):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % ('arialbd' if bold else 'arial'), size)


def sign(name, size, background, texts, border=None):
    """texts: (y as a share of the height, text, letter height as a share, colour)."""
    w, h = size
    picture = Image.new('RGB', size, background)
    d = ImageDraw.Draw(picture)
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=max(3, h // 30))
    margin = max(h // 20, max(3, h // 30) + 7 if border else 4)
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while d.textlength(text, font=font(s)) > w - 2 * margin - w // 20:
            s -= 1
        left, top, right, bottom = d.textbbox((w / 2, y * h), text, font=font(s), anchor='mm')
        assert left >= margin and right <= w - margin and top >= margin and bottom <= h - margin, (name, text, 'runs over the border')
        d.text((w / 2, y * h), text, font=font(s), fill=colour, anchor='mm')
    return p.texture(name, picture)


CREAM, RED, BLUE, INK = (236, 228, 204), (168, 36, 30), (38, 62, 120), (40, 34, 30)
sign('ts_menu', (512, 256), (32, 44, 36), [(0.16, "THE LONG HAUL DINER", .14, (240, 220, 150)), (0.34, "TRUCKER'S BREAKFAST ..... $4", .10, CREAM),
     (0.48, "HAMBURGER AND FRIES ..... $3", .10, CREAM), (0.62, "COW PIE (IT'S CHOCOLATE) . $2", .10, CREAM),
     (0.76, "CHILI ........................ $3", .10, CREAM), (0.88, "COFFEE, BOTTOMLESS ...... 50c", .09, CREAM)], border=(150, 110, 60))
sign('ts_men', (256, 64), BLUE, [(0.5, "MEN", .55, CREAM)], border=CREAM)
sign('ts_women', (256, 64), BLUE, [(0.5, "WOMEN", .55, CREAM)], border=CREAM)
sign('ts_restroom', (256, 64), BLUE, [(0.5, "TOILETS", .55, CREAM)], border=CREAM)
sign('ts_diner', (256, 64), RED, [(0.5, "DINER", .7, CREAM)], border=CREAM)
sign('ts_shop', (256, 64), CREAM, [(0.5, "24-7 SHOP", .65, RED)], border=BLUE)
sign('ts_board', (256, 256), (176, 136, 92), [(0.11, "DRIVERS' BOARD", .10, INK)], border=(90, 60, 36))
# Notes on the board, written by hand.
hand = ImageFont.truetype('C:/Windows/Fonts/Inkfree.ttf', 13)
board = Image.fromarray(np.asarray(__import__('txd').decode(__import__('txd').own[p.archive]['ts_board']).convert('RGB')).copy())
d = ImageDraw.Draw(board)
for x, y, w, h, colour, lines in ((18, 44, 104, 66, (244, 240, 226), ("LOAD WANTED", "to Las Venturas", "Mondays")),
                                  (134, 50, 104, 58, (240, 224, 130), ("FOR SALE", "CB radio, loud", "$40 o.n.o.")),
                                  (26, 126, 92, 80, (226, 236, 240), ("MISSING", "one trailer", "blue, full of", "toilet seats")),
                                  (132, 122, 106, 70, (240, 200, 190), ("ROOMS", "in Angel Pine", "by the week")),
                                  (60, 212, 140, 34, (244, 240, 226), ("Darts: Fridays",))):
    d.rectangle((x, y, x + w, y + h), fill=colour)
    for i, line in enumerate(lines):
        assert d.textlength(line, font=hand) <= w - 6 and 12 + 16 * i + 9 <= h, (line, 'runs over its note')
        d.text((x + w / 2, y + 12 + 16 * i), line, font=hand, fill=INK, anchor='mm', stroke_width=int(i == 0), stroke_fill=INK)
    d.ellipse((x + w / 2 - 3, y - 2, x + w / 2 + 3, y + 4), fill=RED)
p.texture('ts_board', board)
sign('ts_counter', (512, 128), CREAM, [(0.34, "TOBACCO - LOTTO - FUSES", .36, RED), (0.75, "We check I.D. under 27", .24, INK)], border=BLUE)
sign('ts_shoprules', (256, 256), (240, 224, 130), [(0.14, "NOTICE", .17, RED), (0.36, "NO CHECKS", .13, INK), (0.52, "NO CREDIT", .13, INK),
     (0.68, "NO DOGS", .13, INK), (0.86, "Shoplifters are reported", .08, INK)], border=INK)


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


# ---------------------------------------------------------------------------------------------------- the rooms
shell = Model(p)
WINDOW_HOLES_FRONT = [(X0, -5.234, 0.8, 2.5), (7.492, 11.945, 0.0, 2.5)]
ENTRY = (3.75, 6.65, 0.0, 2.39)                   # the glass doors of the shop
VESTIBULE = (-2.797, 0.508, 0.0, 2.5)              # the porch of the building, open to the lobby
ANNEX_WAY = (1.27, 2.32, 0.0, 2.3)                 # from the lobby to the toilets and showers
WOOD, LOG, SHOPWALL, WHITE, TILE = 'mp_diner_woodwall', 'cw2_logwall', '711_walltemp', 'cj_white_wall2', 'tiletop'

# Front wall, three rooms with their own wall covering.
shell.wall(1, Y0, (X0, DINER_X), H, 1, WOOD, WINDOW_HOLES_FRONT, solid=False)
shell.wall(1, Y0, (DINER_X, SHOP_X), H, 1, LOG, [VESTIBULE], uv=0.3, solid=False)
shell.wall(1, Y0, (SHOP_X, X1), H, 1, SHOPWALL, [ENTRY] + WINDOW_HOLES_FRONT, v=(0.0, 3.0), uv=0.33, solid=False)
for x0, x1 in ((X0, VESTIBULE[0]), (VESTIBULE[1], ENTRY[0]), (ENTRY[1], 7.492), (11.945, X1)):
    for face in (Y0,):
        shell.collide(np.array([(x0, face, 0), (x1, face, 0), (x1, face, H), (x0, face, H)]), both=True)
# Back wall.
shell.wall(1, Y1, (X0, DINER_X), H, -1, WOOD)
shell.wall(1, Y1, (DINER_X, SHOP_X), H, -1, LOG, [ANNEX_WAY], uv=0.3)
shell.wall(1, Y1, (SHOP_X, X1), H, -1, SHOPWALL, v=(0.0, 3.0), uv=0.33)
# End walls.
shell.wall(0, X0, (Y0, Y1), H, 1, WOOD, [(Y0, 0.8, 0.8, 2.5)])
shell.wall(0, X1, (Y0, Y1), H, -1, SHOPWALL, v=(0.0, 3.0), uv=0.33)
# Partitions.
shell.partition(0, DINER_X - 0.06, (Y0, Y1), H, (WOOD, LOG), [(-1.6, 0.8, 0.0, 2.4)])
shell.partition(0, SHOP_X - 0.06, (Y0, Y1), H, (LOG, SHOPWALL), [(-2.0, 1.4, 0.0, 2.5)], v=(None, (0.0, 3.0)))
# Floors and ceilings.
for x0, x1, floor, k, ceiling in ((X0, DINER_X, 'bwtilebroth', 1.0, 'mp_apt1_ceiling'), (DINER_X, SHOP_X, 'des_ghotwood1', 0.45, 'cj_white_wall2'),
                                  (SHOP_X, X1, 'ws_stationfloor', 0.5, 'gun_ceiling1128')):
    shell.rect(2, F, (x0, Y0), (x1, Y1), 1, floor, k, solid=True)
    shell.rect(2, H, (x0, Y0), (x1, Y1), -1, ceiling, 0.5, light=(160, 118))
# Floor of the porch and of the step into it.
shell.rect(2, F, (VESTIBULE[0], -6.14), (VESTIBULE[1], Y0), 1, 'des_ghotwood1', 0.45, solid=True)
# The floor goes on inside the thick walls beside the doorways of the porch, which the collision of the building leaves hollow.
for x0, x1 in ((-3.41, VESTIBULE[0]), (VESTIBULE[1], 0.8)):
    for y0, y1 in ((-6.14, -5.60), (-4.18, Y0)):
        shell.rect(2, F, (x0, y0), (x1, y1), 1, 'des_ghotwood1', 0.45, solid=True)
# The last bit of the side walls of the porch is solid too.
for x in VESTIBULE[:2]:
    shell.collide(np.array([(x, -3.55, 0), (x, Y0, 0), (x, Y0, 2.5), (x, -3.55, 2.5)]), both=True)
# Floors of the doorways through the outer walls.
for low, high in (((-3.41, -5.60), (VESTIBULE[0], -4.18)), ((VESTIBULE[1], -5.60), (0.8, -4.18)), ((ENTRY[0], -3.49), (ENTRY[1], Y0)),
                  ((0.8, 4.86), (AX0, 6.30))):
    shell.rect(2, F, low, high, 1, 'mp_apt1_bathfloor1', 1.0, solid=True)
shell.rect(2, F, (ANNEX_WAY[0], Y1), (ANNEX_WAY[1], AY0), 1, 'mp_apt1_bathfloor1', 1.0, solid=True)
# The way to the annex through the back wall.
for x, f in ((ANNEX_WAY[0], 1), (ANNEX_WAY[1], -1)):
    shell.rect(0, x, (Y1, 0.0), (AY0, ANNEX_WAY[3]), f, 'des_ghotwood1', 0.5, solid=True)
shell.rect(2, ANNEX_WAY[3], (ANNEX_WAY[0], Y1), (ANNEX_WAY[1], AY0), -1, 'des_ghotwood1', 0.5)

# The annex: a hall with the back door, a corridor and the two toilets.
HALL_X, MID_Y, WC_X = 3.4, 4.85, 7.9
MEN_DOOR, WOMEN_DOOR = (3.65, 4.65, 0.0, 2.2), (8.15, 9.15, 0.0, 2.2)
shell.wall(1, AY0, (AX0, X1), AH, 1, WHITE, [ANNEX_WAY])
shell.wall(1, AY1, (AX0, HALL_X), AH, -1, WHITE)
shell.wall(1, AY1, (HALL_X + 0.12, X1), AH, -1, TILE, uv=1.0)
shell.wall(0, AX0, (AY0, AY1), AH, 1, WHITE, [(4.86, 6.30, 0.0, 2.48)])
shell.wall(0, X1, (AY0, MID_Y), AH, -1, WHITE)
shell.wall(0, X1, (MID_Y + 0.12, AY1), AH, -1, TILE, uv=1.0)
shell.partition(1, MID_Y, (HALL_X, X1), AH, (WHITE, TILE), [MEN_DOOR, WOMEN_DOOR], jamb='cj_sheetmetal')
shell.partition(0, HALL_X, (MID_Y + 0.12, AY1), AH, (WHITE, TILE))
shell.rect(0, HALL_X, (MID_Y, 0.0), (MID_Y + 0.12, AH), -1, WHITE, solid=True)   # the end of the corridor wall
shell.partition(0, WC_X, (MID_Y + 0.12, AY1), AH, (TILE, TILE))
for low, high, floor in (((AX0, AY0), (X1, MID_Y), 'mp_apt1_bathfloor1'), ((AX0, MID_Y), (X1, AY1), 'mp_apt1_bathfloor1')):
    shell.rect(2, F, low, high, 1, floor, 0.8, solid=True)
    shell.rect(2, AH, low, high, -1, 'mp_apt1_ceiling', 0.5, light=(160, 118))
# The frames of the doorways through the outer walls. Each goes from the outer face of the building to the wall of the room.
for low, high, axis in (((-3.31, -5.60, 0.0), (VESTIBULE[0], -4.18, 2.39), 0), ((VESTIBULE[1], -5.60, 0.0), (0.8, -4.18, 2.37), 0),
                        ((ENTRY[0], -3.49, 0.0), (ENTRY[1], Y0, ENTRY[3]), 1), ((0.8, 4.86, 0.0), (AX0, 6.30, 2.48), 0)):
    side = 1 - axis
    for s, f in ((low[side], 1), (high[side], -1)):
        shell.rect(side, s, (low[axis], 0.0), (high[axis], high[2]), f, 'cj_sheetmetal', 1.0, solid=True)
    shell.rect(2, high[2], (low[0], low[1]), (high[0], high[1]), -1, 'cj_sheetmetal', 1.0)

# Ceiling lamps: bright panels.
for x in (-10.4, -6.9, -3.0, 0.6, 4.5, 7.5, 10.5):
    for y in (-1.6, 1.6):
        shell.rect(2, H - 0.012, (x - 0.6, y - 0.3), (x + 0.6, y + 0.3), -1, 'gun_ceiling3', fit=True, light=(255, 235))
for x, y in ((2.1, 5.4), (5.6, 4.2), (10.0, 4.2), (5.6, 6.1), (10.2, 6.1)):
    shell.rect(2, AH - 0.012, (x - 0.45, y - 0.25), (x + 0.45, y + 0.25), -1, 'gun_ceiling3', fit=True, light=(255, 235))
# The side walls of the porch: the ones of the building have a stretched picture and do not meet the lobby exactly. Logs
# replace them, at the same place as the edges of the doorway to the lobby.
for x, out, top in ((VESTIBULE[0], 1, 2.39), (VESTIBULE[1], -1, 2.37)):
    for y0, y1, z0 in ((-6.14, -5.60, 0.0), (-5.60, -4.18, top), (-4.18, Y0, 0.0)):
        shell.rect(0, x, (y0, z0), (y1 + 0.01 * (y1 == Y0), VESTIBULE[3] + 0.01), out, LOG, 0.5)
shell_thing = shell.make('ar_tsshell')

# ---------------------------------------------------------------------------------------------------- furniture of our own
own = Model(p)


def poster(axis, at, centre, z, width, height, facing, texture):
    own.rect(axis, at, (centre - width / 2, z - height / 2), (centre + width / 2, z + height / 2), facing, texture, fit=True, light=(215, 160))


# Diner: the counter with its footrest, the back worktop, and the menu.
own.box((-11.4, 1.5, 0.0), (-6.0, 2.0, 1.02), WOOD, 0.8)
own.box((-11.48, 1.38, 1.02), (-5.92, 2.04, 1.08), 'diner_tbl1', 1.0, light=(200, 150))
own.box((-11.4, 1.36, 0.16), (-6.0, 1.42, 0.21), 'cj_sheetmetal', 1.0, solid=False)
own.box((-11.4, 2.95, 0.0), (-6.0, Y1, 0.9), WOOD, 0.8)
own.box((-11.45, 2.9, 0.9), (-5.95, Y1, 0.95), 'diner_tbl1', 1.0)
poster(1, Y1 - 0.02, -8.7, 2.1, 2.4, 1.2, -1, 'ts_menu')
# Booths of the game have no collision: the two benches and the table of each.
BOOTHS = (-11.12, -8.57, -6.02)
for x in BOOTHS:
    for x0, x1, top in ((x - 1.23, x - 0.55, 1.1), (x + 0.55, x + 1.23, 1.1), (x - 0.45, x + 0.45, 0.82)):
        for q in (((x0, -3.15, top), (x1, -3.15, top), (x1, -1.5, top), (x0, -1.5, top)),):
            own.collide(np.array(q))
        for a, b in (((x0, -3.15), (x1, -3.15)), ((x1, -3.15), (x1, -1.5)), ((x1, -1.5), (x0, -1.5)), ((x0, -1.5), (x0, -3.15))):
            own.collide(np.array([(*a, 0), (*b, 0), (*b, top), (*a, top)]), both=True)
# Signs above the ways into the rooms, on the side from which people come.
poster(0, DINER_X + 0.08, -0.4, 2.68, 1.6, 0.4, 1, 'ts_diner')
poster(0, SHOP_X - 0.08, -0.3, 2.74, 1.6, 0.4, -1, 'ts_shop')
poster(1, Y1 - 0.02, 1.62, 2.62, 1.3, 0.34, -1, 'ts_restroom')
poster(1, MID_Y - 0.02, 5.2, 1.75, 0.8, 0.22, -1, 'ts_men')
poster(1, MID_Y - 0.02, 9.75, 1.75, 0.8, 0.22, -1, 'ts_women')
# Lobby: the board of the drivers at the front, a bench below them.
poster(1, Y0 + 0.02, -3.75, 1.65, 0.95, 0.95, 1, 'ts_board')
# the hall and the corridor to the toilets
poster(1, AY1 - 0.02, 2.35, 1.6, 1.2, 0.6, -1, 'cokopops_1')
for x, width, height, texture in ((3.2, 0.6, 1.1, 'munkyjuice_2'), (5.9, 0.95, 0.95, 'ts_shoprules'), (8.6, 0.8, 0.8, 'cj_7_11_post')):
    poster(1, AY0 + 0.02, x, 1.6, width, height, 1, texture)
own.box((-4.45, Y0, 0.42), (-3.05, Y0 + 0.45, 0.5), WOOD, 1.0)
for x in (-4.35, -3.15):
    own.box((x - 0.04, Y0 + 0.05, 0.0), (x + 0.04, Y0 + 0.4, 0.42), 'cj_sheetmetal', 1.0)
# Shop: tobacco behind the till, posters, a coffee stand.
own.box((X1 - 0.3, -3.0, 0.0), (X1, 0.6, 0.9), WOOD, 1.0)
own.box((X1 - 0.34, -3.02, 0.9), (X1, 0.62, 0.95), 'diner_tbl1', 1.0)
# Goods behind the till, on three boards along the wall: from the left, bottles of drink, then packets.
behind = sets.Set(p, 'behind the till', (X1, -1.2, 0.0), 180, 7)  # u to the right of the seller's back, fronts towards -x
for z, kinds in ((1.15, ('sweets', 'bread', 'preserves')), (1.55, ('preserves', 'soup', 'sweets')), (1.95, ('paper', 'cleaning'))):
    behind.mesh.box((-1.8, -0.24, z - 0.035), (1.8, -0.03, z), sets.WOOD, (170, 140, 115))
    x, k = -0.65, 0
    while x <= 1.75:
        x = sets._own_row(behind, kinds[k % len(kinds)], x, 1.75, -0.22, z, 0.34, 1, 0.05)
        k += 1
    sets._bottles(behind, -1.75, -1.2, -0.13, z, 0.3)
behind.mesh.make()
poster(0, X1 - 0.03, -1.2, 2.6, 1.9, 0.42, -1, 'ts_counter')
poster(0, X1 - 0.03, 2.5, 1.9, 1.0, 1.0, -1, 'ts_shoprules')
poster(0, X1 - 0.02, 1.38, 1.75, 1.2, 0.6, -1, 'cokopops_1')
poster(0, SHOP_X + 0.08, 2.5, 2.0, 0.6, 1.1, 1, 'munkyjuice_2')
poster(0, SHOP_X + 0.08, -2.7, 1.9, 0.8, 0.8, 1, 'cj_7_11_post')
own.box((SHOP_X + 0.06, 1.55, 0.0), (SHOP_X + 0.56, 2.35, 0.95), WHITE, 1.0)
# Toilets: an open doorway, a wall behind it that blocks the view, two basins with mirrors and two stalls.
TOILETS = ((4.75, (5.25, 5.85), (6.15, 7.0)), (9.25, (9.75, 10.35), (10.65, 11.52)))     # screen, basins, stall walls
for screen, basins, stalls in TOILETS:
    own.box((screen, MID_Y + 0.12, 0.0), (screen + 0.1, 5.7, AH), TILE, 1.0)
    for x in stalls:
        own.box((x - 0.025, 6.1, 0.18), (x + 0.025, AY1, 1.95), 'cj_sheetmetal', 1.0)
    # The doors of the stalls: the left one is shut, and the right one stands open towards the basins, along the outer wall.
    # A toilet reaches almost to the front of its stall, so a door cannot open inwards.
    door = dict(texture='cj_sheetmetal', uv=1.0, light=(215, 160))
    wall = WC_X if screen < WC_X else X1
    own.box((stalls[0] + 0.035, 6.09, 0.2), (stalls[1] - 0.035, 6.12, 1.9), **door)
    own.box((wall - 0.07, 5.3, 0.2), (wall - 0.04, 6.08, 1.9), **door)
    for low, high in (((stalls[1] - 0.14, 6.065, 1.0), (stalls[1] - 0.09, 6.09, 1.08)), ((wall - 0.095, 5.36, 1.0), (wall - 0.07, 5.41, 1.08))):
        own.box(low, high, 'cj_sheetmetal', 1.0, light=(120, 90), solid=False)
    for z in (0.35, 1.65):      # the hinges of the open door
        own.box((wall - 0.04, 6.04, z), (wall, 6.08, z + 0.12), 'cj_sheetmetal', 1.0, light=(120, 90), solid=False)
# The jambs that make the painted east doorway of the porch fit its door.
for y0, y1 in ((-5.64, -5.60), (-4.18, -4.14)):
    own.box((0.62, y0, 0.0), (0.8, y1, 2.5), 'cj_sheetmetal', 1.0, solid=False)
own.box((0.62, -5.60, 2.37), (0.8, -4.18, 2.5), 'cj_sheetmetal', 1.0, solid=False)
poster(1, -3.51, 5.2, 2.75, 1.6, 0.4, -1, 'ts_shop')
# The pane behind the real mirror, which is seen when the mirror is off.
poster(1, AY1 - 0.005, 5.55, 1.55, 1.0, 0.65, -1, 'ah_mirror')
own_thing = own.make('ar_tsfurn')

# ---------------------------------------------------------------------------------------------------- furniture of the game
# Shop. Back wall: a row of coolers. Middle: two rows of shelves back to back. The till stands as in the shop of OSA.
for i in range(10):
    add(1991 if i == 0 else 1996 if i == 9 else 1981, (2.96 + i, 2.9, 0.0))
for i in range(5):
    add(1987 if i == 0 else 1988 if i == 4 else 1983, (4.2 + i * 0.99, -0.05, 0.0))
    add(1988 if i == 0 else 1987 if i == 4 else 1983, (4.2 + i * 0.99, 0.92, 0.0), 180)
TILL = np.array((10.6, -0.2, 0.0))
# The keys and the screen of the register face the seller, so the unit is turned end for end, in the same place.
add(1984, TILL + (0, -2.01, 0), 90)
CLERK, PAY = TILL + (1.15, -0.98, 0), TILL + (-1.05, -0.98, 0)
add(2361, (8.15, -2.8, 0.0), 180)            # ice cream chest under the windows
add(1885, (3.15, -2.9, 0.0))            # baskets at the door
add(2500, (SHOP_X + 0.55, 1.95, 0.95), 90)
# Lobby: drinks, pay phones, two arcade machines.
def machine(number, at):
    """A vending machine of the game. Its file also has the broken machine, which the game shows only after damage."""
    thing = add(number, at)
    thing.parts = thing.parts[1:]


machine(1775, (-1.9, 2.95, 1.09))           # drinks and candy, as in the room of the game
machine(1776, (-0.65, 2.99, 1.11))
add(1216, (1.45, Y0 + 0.26, 0.7), 180)      # a pay phone with its back to the wall
add(2779, (DINER_X + 0.56, 1.35, 0.0), 90)
add(2872, (DINER_X + 0.56, 2.35, 0.0), 90)
# Diner.
for x in BOOTHS:
    add(2027, (x, -2.33, 0.55))
for i in range(6):
    add(1805, (-10.95 + i * 0.9, 1.0, 0.25))
add(2500, (-10.6, 3.15, 0.95), 0)
add(2500, (-10.0, 3.15, 0.95), 0)
add(2149, (-6.6, 3.12, 1.1), 0)
for x in (-10.3, -8.5, -6.7):
    add(2342, (x, 1.75, 1.19))
# Toilets.
for screen, basins, stalls in TOILETS:
    for x in basins:
        add(2523, (x - 0.505, 6.75, 0.0))     # the origin of the basin is at its left
    for x in (stalls[0] + 0.43, stalls[1] + 0.43):
        add(2514, (x, 6.77, 0.0))
# Doors. The door at the east side of the porch is already in the game, and gets glass like the others.
p.door('shop', (3.72, -3.42, 0.0))
p.door('shop', (6.68, -3.42, 0.0), 180)
p.door('shop', (-3.12, -4.14, 0.0), -90)
p.swap_door('gen_doorshop3')
add(1533, (0.9, 4.82, 0.0), 90)

# ---------------------------------------------------------------------------------------------------- windows
# The glass of the painted windows is cut out of the building, so that the painted frames stay. Behind it: the inner side of the
# frames and a solid pane that people see through.
RIGHT_PANES = [(7.49 + a * 4.46 / 512, 7.49 + b * 4.46 / 512, 0.16, 2.3) for a, b in ((33, 128), (155, 245), (270, 362), (385, 481))]
FRONT_PANES = [(a, b, 0.87, 2.36) for a, b in ((-12.34, -10.11), (-9.99, -7.72), (-7.60, -5.29))]
WEST_PANES = [(a, b, 0.87, 2.36) for a, b in ((-3.31, -1.32), (-1.20, 0.74))]


def pane_box(pane, axis, at):
    s0, s1, z0, z1 = pane
    low, high = [0, 0, z0], [0, 0, z1]
    low[1 - axis], high[1 - axis] = s0, s1
    low[axis], high[axis] = at - 0.2, at + 0.2
    return tuple(low), tuple(high)


ALL_PANES = [(q, 1, -3.39, 1) for q in RIGHT_PANES + FRONT_PANES] + [(q, 0, -12.4, 1) for q in WEST_PANES]
inner_frames, glass = Model(p), Model(p)
window_parts = []
parts = []
for q in B.parts:
    faces = [i for i in range(len(q.t)) if q.texture(i) in ('sw_storewin02', 'des_dinerwall')]
    rest = q.keep([i for i in range(len(q.t)) if i not in faces])
    panes = q.keep(faces)
    for pane, axis, at, _ in ALL_PANES:
        panes = cut.part(panes, *pane_box(pane, axis, at))
    # The painted pieces of the shop front where the two doors are now.
    panes = cut.part(panes, (ENTRY[0] - 0.02, -3.6, -0.1), (ENTRY[1] + 0.02, -3.2, ENTRY[3] + 0.02))
    panes.extension = b""                     # the effects stay with the rest
    window_parts.append(panes)
    parts += [rest, panes]
# The inner side of the frames: the same faces, turned around and 1.5 cm into the room.
for panes in window_parts:
    for f in panes.t:
        v = panes.v[f]
        n = np.cross(v[1] - v[0], v[2] - v[0])
        n /= np.linalg.norm(n)
        inner_frames.face(v - n * 0.012, -n, 'cj_sheetmetal', lambda c: np.stack([c[:, 0] + c[:, 1], -c[:, 2]], 1))
for pane, axis, at, facing in ALL_PANES:
    s0, s1, z0, z1 = pane
    side = 1 - axis
    c = np.full((4, 3), at + 0.02, float)
    c[:, side] = [s0, s1, s1, s0]
    c[:, 2] = [z0, z0, z1, z1]
    for f in (1, -1):
        n = np.zeros(3)
        n[axis] = f
        glass.face(c, n, 'a51_glass', lambda pts, s=side: np.stack([(pts[:, s] - s0) / (s1 - s0), (z1 - pts[:, 2]) / (z1 - z0)], 1), light=(200, 120))
    glass.collide(c, both=True)
    # The sides of the hole between the glass and the wall of the room.
    wall = Y0 if axis == 1 else X0
    for s, f in ((s0, 1), (s1, -1)):
        inner_frames.rect(side, s, (at, z0) if side == 0 else (at, z0), (wall, z1), f, 'cj_sheetmetal', 1.0)
    for z, f, texture in ((z0, 1, 'mp_diner_woodwall'), (z1, -1, 'cj_sheetmetal')):
        lo = (s0, at) if axis == 1 else (at, s0)
        hi = (s1, wall) if axis == 1 else (wall, s1)
        inner_frames.rect(2, z, lo, hi, f, texture, 1.0)
# The thin slot between each painted window and the wall of the room is closed all around.
for low, high, z0, z1 in ((X0, -5.234, 0.8, 2.5), (7.492, 11.945, 0.0, 2.5)):
    for x, f in ((low, 1), (high, -1)):
        inner_frames.rect(0, x, (-3.39, z0), (Y0, z1), f, 'cj_sheetmetal', 1.0)
    for z, f in ((z0, 1), (z1, -1)):
        inner_frames.rect(2, z, (low, -3.39), (high, Y0), f, 'cj_sheetmetal', 1.0)
for y, f in ((Y0, 1), (0.8, -1)):
    inner_frames.rect(1, y, (-12.4, 0.8), (X0, 2.5), f, 'cj_sheetmetal', 1.0)
for z, f in ((0.8, 1), (2.5, -1)):
    inner_frames.rect(2, z, (-12.4, Y0), (X0, 0.8), f, 'cj_sheetmetal', 1.0)
frames_thing = inner_frames.make('ar_tsframes')

# ---------------------------------------------------------------------------------------------------- the building
OPEN = [((-3.41, -5.60, 0.0), (VESTIBULE[0] + 0.02, -4.18, 2.39)),      # west door of the porch, with its painted inner side
        ((ENTRY[0], -3.6, 0.0), (ENTRY[1], -3.3, ENTRY[3])),
        ((0.75, 4.86, 0.0), (AX0 + 0.03, 6.30, 2.48))]
done = []
for q in parts:
    for low, high in OPEN:
        if len(q.t):
            q = cut.part(q, low, high)
    # The old north wall of the porch gives way to the lobby, with the ends of its side walls behind the wall of the lobby.
    for low, high in (((VESTIBULE[0] + 0.03, -3.6, 0.0), (VESTIBULE[1] - 0.03, Y0, 2.495)), ((-2.9, Y0, -0.05), (0.6, -3.08, 2.52))):
        if len(q.t):
            q = cut.part(q, low, high)
    for x0, x1 in ((VESTIBULE[0] - 0.015, VESTIBULE[0] + 0.04), (VESTIBULE[1] - 0.04, VESTIBULE[1] + 0.015)):
        if len(q.t):
            q = cut.part(q, (x0, -6.13, -0.05), (x1, Y0 + 0.05, 2.498))
    done.append(q)
solid = B.collision
for low, high in ((( X0, Y0, 0.0), (X1, Y1, H)), ((AX0, Y1, 0.0), (X1, AY1, AH)), ((ANNEX_WAY[0], Y1 - 0.1, 0.0), (ANNEX_WAY[1], AY0 + 0.1, 2.3)),
                  ((VESTIBULE[0], -6.14, 0.0), (VESTIBULE[1], Y0 + 0.02, 2.5)), ((-3.45, -5.60, 0.0), (-2.78, -4.18, 2.39)),
                  ((0.5, -5.60, 0.0), (0.85, -4.18, 2.37)), ((ENTRY[0], -3.7, 0.0), (ENTRY[1], -3.3, ENTRY[3])),
                  ((0.75, 4.86, 0.0), (AX0 + 0.03, 6.30, 2.48))) + tuple(pane_box(q, a, at) for q, a, at, _ in ALL_PANES):
    solid = cut.collision(solid, low, high)
p.change_building(done, solid)
glass_thing = glass.make('ar_tsglass')
glass_thing.flags = 0x200004                     # seen from both sides, and drawn last

# ---------------------------------------------------------------------------------------------------- shop, teleport, zone
p.remove_door('X7_11S', -1562.63, -2732.98)
low, high = p.box()
pts = p.world([(SHOP_X - 0.1, -3.55, -0.5), (X1 + 0.1, AY1 + 0.1, 3.5), (X0 - 0.1, -3.55, -0.5), (X0 - 0.1, AY1 + 0.1, 3.5),
               (X1 + 0.1, -3.55, -0.5), (-3.45, -6.3, 0)])
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*pts.min(0), *pts.max(0))


def node(x, y, z=0.1):
    q = local(x, y, z)
    return '%.2f,%.2f,%.2f' % tuple(q)


NODES = [(2.6, -4.9), (1.9, -4.9), (-1.2, -4.6), (-1.2, -2.2), (1.4, -0.6), (3.2, -0.6),            # 1-6: outside, porch, way in
         (5.2, -4.6), (5.2, -2.4),                                                                    # 7-8: the shop doors
         (3.2, -2.0), (5.2, 1.9), (6.4, 1.9), (8.4, 1.9), (9.4, 1.8), (6.0, -1.6), (8.4, -1.5), tuple(PAY[:2]),   # 9-16
         (15.0, -6.4, -0.2), (9.4, -1.0)]                                                                   # 17: the corner of the building, 18
LINKS = '1-2,2-3,3-4,4-5,5-6,7-8,6-9,8-9,9-14,8-14,10-11,11-12,12-13,13-18,18-15,14-15,15-16,7-17'
# heading: the game counts counter-clockwise from north; in the building, 0 faces +y.
SPOTS = [(11, 0), (12, 0), (14, 0), (15, 0), (13, 0), (10, 0)]
turn = lambda h: (h + ANGLE) % 360
p.ini = '''[Indoor.TruckStopShop]
Box=%s
Rotation=%.4f
Name=X7_11S
Audio=seven11
Sky=4
Windows=1

[Shop.TruckStopShop]
Center=%s
PickRadius=30
Max=3
Interval=12,35
Clerk=48, %.2f,%.2f,%.2f, %.0f
Outside=17
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=16, %.0f
''' % (box, ANGLE % 360, node(6.5, 0.4), *local(*(CLERK + (0, 0, 1.0))), turn(90), node(17.6, -1.0, -0.2), node(20.2, 4.4, -0.3),  # behind the corner, where nobody in the shop sees them come
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(270))
# People who are inside already when CJ arrives: in the diner, the lobby and the shop. No two have the same pose.
CROWD = [(31, (-8.6, 2.45), 180, 'BAR, Barserve_loop'),             # waitress
         (202, (-10.5, 0.85), 0, 'BAR, dnk_stndM_loop'),             # driver with a drink at the counter
         (158, (-7.3, -0.7), 180, 'FOOD, EAT_Burger'),               # guest with a burger beside a booth
         (34, (-3.05, 2.35), 90, 'CASINO, Slot_Plyr'),               # at an arcade machine
         (94, (-3.75, -2.45), 180, 'COP_AMBIENT, Coplook_loop'),     # reads the board
         (93, (5.6, -0.95), 0, 'COP_AMBIENT, Copbrowse_loop'),       # looks along the shelves
         (31, (4.1, 1.9), 0, 'PED, XPRESSscratch')]                  # in front of the coolers
p.ini += '\n[Crowd.TruckStopShop]\nCenter=%s\n' % node(-2.0, 0.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))
p.mirror('TruckStop', p.world([(x, AY1 - 0.025, z) for x, z in ((5.05, 1.23), (6.05, 1.23), (6.05, 1.87), (5.05, 1.87))]))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)

# ---------------------------------------------------------------------------------------------------- what must work
p.street = local(2.6, -4.9, 0.3)
for low, high, axis in (((-3.31, -5.60, 0.0), (VESTIBULE[0], -4.18, 2.39), 0), ((VESTIBULE[1], -5.60, 0.0), (0.8, -4.18, 2.37), 0),
                        ((ENTRY[0], -3.49, 0.0), (ENTRY[1], -3.23, ENTRY[3]), 1), ((0.8, 4.86, 0.0), (AX0, 6.30, 2.48), 0)):
    p.opening(low, high, axis)
# Each window as one opening, from the outer face of the log walls to the wall of the room. The panes are recessed in it.
p.opening((X0, -3.49, 0.87), (-5.234, Y0, 2.36))
p.opening((7.492, -3.49, 0.16), (11.945, Y0, 2.3))
p.opening((-12.5, -3.37, 0.87), (X0, 0.8, 2.36), 0)
p.goals = {name: local(*q) for name, q in {
    'porch': (-1.2, -4.9, 0.3), 'west of the porch': (-5.6, -4.9, 0.3), 'lobby': (-1.5, 0.0, 0.3), 'diner': (-6.0, -0.3, 0.3),
    'far end of the diner': (-11.6, 0.0, 0.3), 'behind the diner counter': (-8.5, 2.45, 0.3), 'shop': (3.3, -1.5, 0.3),
    'outside the shop doors': (5.2, -5.0, 0.3), 'at the coolers': (6.0, 1.9, 0.3), 'in front of the seller': tuple(PAY + (0, 0, 0.3)),
    'behind the till': tuple(CLERK + (0, 0, 0.3)), 'annex hall': (2.0, 5.5, 0.3), 'behind the back door': (-0.8, 5.6, 0.3),
    'men': (5.5, 5.6, 0.3), 'a stall': (7.43, 6.3, 0.3), 'women': (10.0, 5.6, 0.3)}.items()}
EYES = [local(*q) for q in ((-10.0, 0.2, 1.7), (-6.0, -0.5, 1.7), (-1.2, -0.3, 1.7), (-1.6, -4.9, 1.7), (-0.7, -4.9, 1.7),
                            (5.2, -2.3, 1.7), (9.6, -2.0, 1.7), (9.6, 1.8, 1.7), (3.2, 1.0, 1.7), (-10.8, -0.8, 1.6), (-7.5, -1.0, 1.6),
                            (2.0, 5.6, 1.7), (6.0, 4.25, 1.7), (5.5, 5.9, 1.7), (10.0, 5.6, 1.7), (1.6, 2.6, 1.7))]
p.explain('sw_storewin02 is still painted glass', 'All its glass is cut out and replaced by real panes. What is left of the texture '
          'are the painted frames.')
p.explain('clips: dinerseat_4', 'The booths end 23 cm before the front wall (y -3.14, wall -3.37). The check takes the sides of their own collision, '
          'which we add because the game gives them none, for a wall.')
p.explain('slit: the wall is open near (-1557.3, -2734.8', 'This is the right leaf of the glass shop door: people see through it into the shop, where the '
          'original had a painted door.')
for spot in ('slit: the wall is open near (-1562.1',):
    p.explain(spot, 'False alarm: one of the three eyes of this check, 1.6 m beside the east door of the porch, stands inside the '
              'building behind its front wall, so it looks at the lobby and not at the street.')
p.explain('gap: one sees outside through a gap near (-1563.1', 'False alarm: this eye looks exactly along the east wall of the '
          'porch, and what it sees there is the grey frame of the east door.')
DOORS = ('ar_door_shop', 'gen_doorshop3', 'gen_doorext12', 'gen_doorext7_11l', 'gen_doorext7_11r', 'gen_doorint01')


def look(eye, target, size=(800, 500), fov=75, things=None, **kw):
    return scene.picture(things or p.things(), local(*eye), local(*target), size, fov, **kw)


def progress(eye=(3.0, -13.5, 3.4), target=(1.0, 0.0, 1.0), cutaway=True):
    """One picture of the room in the building, for the owner: the house without its roof."""
    path = os.path.join(p.save(), 'progress.png')
    picture = look((-3, -12.0, 17.0), (-0.3, 0.3, 0.0), (1600, 900), 68, cut=B.position[2] + 2.42)
    picture.save(path + '.new.png')
    os.replace(path + '.new.png', path)


# As in the 24/7 shops of the game with Busy Pedestrians, a customer has a basket.
p.script('AR Basket', people_.basket(local(6.5, 0.4, 1.0), 6.5))

if __name__ == '__main__':
    print(p.save(), 'zone box:', box)
    progress()
    if '--quick' not in sys.argv:
        problems = p.check(EYES, DOORS)
        print('\n'.join(problems) or 'every check passed')
