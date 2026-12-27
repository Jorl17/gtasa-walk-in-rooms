"""The fuel station on the highway in Flint County: a shop with a cashier behind bullet-proof glass, a coffee island, hot dogs on a
roller, coolers, a pay phone and a toilet, and the tyre bay behind the two garage doors.

The teleport leads to the 24/7 room X7_11S, which is far too large for the building and has no shop script for it, so the room is
built here. The clerk, the mechanic and three guests are a [Crowd]: they are inside before CJ comes. More customers come in from
the street ([Shop])."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import dff
import people as people_
import pictures
import scene
import sets
import txd
from place import Place

p = Place('StationFlint', 'cw2_garage', (-78, -1170), 18740)
B = p.building
# The ground belongs to a large model with its middle far away. The checks and pictures need it.
p.context += [t for t in scene.around(-78, -1170, 150) if t.name == 'cuntwland49b']

# Frame of the building: x to the right for someone who looks at the front, y to the back. The front is at y -4.14.
F = 0.27                                   # floor, just above the ground that runs through the building
C, CG = F + 3.0, F + 3.18                  # ceilings of the shop and of the tyre bay; the roof block ends at 3.506
X0, X1 = -10.69, 10.75                     # inner faces of the end walls
Y0, Y1 = -3.83, 3.83                       # inner faces of the front and back wall
PART = (0.45, 0.59)                        # the wall between shop and tyre bay
WIN_X, WIN_Y = (-10.89, -4.23), (-4.04, -2.28)  # the painted window: in front, and around the corner
SILL, HEAD = 0.63, 2.42
FRONT = (-3.57, -2.68)                     # front door opening; the painted recess is -3.63..-2.62
SERVICE = (6.33, 7.22)                     # service door opening; the painted one is 6.29..7.26
GLAZED = (7.45, 10.15, 3.13)               # the glazed garage door
ROLL = (0.77, 6.14, 3.13)                  # the closed roll door
TOP = F + 2.07                             # top of the door openings
WC_X, WC_Y = -1.55, 2.15                   # outer faces of the toilet
WC_DOOR = (-1.05, -0.16)
STAFF = (0.08, 0.97)                       # staff door from the tyre bay into the booth, as y
BOOTH_X, BOOTH_Y = -1.50, (-1.65, 1.15)    # the glass front of the booth, and its two ends

# ---------------------------------------------------------------- textures

FONTS = 'C:/Windows/Fonts/'


def font(size, name='arialbd.ttf'):
    return ImageFont.truetype(FONTS + name, size)


def aged(im, amount=10):
    a = np.asarray(im.convert('RGB')).astype(float)
    noise = np.random.default_rng(a.shape[0] + a.shape[1]).normal(0, amount / 2, a.shape[:2])
    small = Image.fromarray(np.random.default_rng(5).integers(0, 255, (8, 8)).astype(np.uint8)).resize(im.size, Image.BICUBIC)
    a += (noise + (np.asarray(small).astype(float) - 128) / 128 * amount)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def write_line(d, width, y, text, height, colour, face='arialbd.ttf'):
    f = font(height, face)
    while d.textlength(text, font=f) > width * 0.88:
        height -= 1
        f = font(height, face)
    d.text(((width - d.textlength(text, font=f)) / 2, y), text, font=f, fill=colour)


def sign(size, paper, lines, frame=None):
    """lines: (y, text, height, colour, font file)."""
    im = Image.new('RGB', size, paper)
    d = ImageDraw.Draw(im)
    for y, text, height, colour, *face in lines:
        write_line(d, size[0], y, text, height, colour, *face)
    if frame:
        d.rectangle((3, 3, size[0] - 4, size[1] - 4), outline=frame, width=4)
    # The sides of a texture are powers of two. The panel that shows it has the form that we drew.
    return aged(im).resize(tuple(2 ** math.ceil(math.log2(n)) for n in size), Image.LANCZOS)


def price_list(title, rows, paper, ink, head):
    im = Image.new('RGB', (256, 256), paper)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 256, 54), fill=head)
    write_line(d, 256, 8, title, 34, paper, 'impact.ttf')
    for i, (name, price) in enumerate(rows):
        y = 66 + i * 180 // len(rows)
        f = font(21)
        d.text((16, y), name, font=f, fill=ink)
        d.text((240 - d.textlength(price, font=f), y), price, font=f, fill=ink)
    return aged(im, 8)


def see_through(archive, name, panes):
    """A painted window of the building with see-through panes (left, top, right, bottom in its 128 pixels)."""
    a = np.asarray(Image.fromarray(np.asarray(txd.image(archive, name))[..., :3].astype(np.uint8)).resize((256, 256), Image.LANCZOS))
    alpha = np.full((256, 256), 255, np.uint8)
    for x0, y0, x1, y1 in panes:
        alpha[y0 * 2:y1 * 2, x0 * 2:x1 * 2] = 50
    return Image.fromarray(np.dstack([a, alpha]))


def flecked(base, fleck):
    """A painted or metal surface: soft flecks between two colours, without lines that would look like ribs."""
    mix = Image.fromarray(np.random.default_rng(1).integers(0, 150, (32, 32)).astype(np.uint8)).resize((64, 64), Image.BICUBIC)
    return Image.composite(Image.new('RGB', (64, 64), fleck), Image.new('RGB', (64, 64), base), mix)


p.texture('sf_window', see_through(B.archive, 'des_dinerwall', ((0, 14, 60, 87), (69, 14, 128, 87))), plain=True)
p.texture('sf_bay', see_through(B.archive, 'des_garagedoor1', [(x0, y0, x1, y1) for x0, x1 in ((4, 41), (46, 82), (87, 123))
                                                               for y0, y1 in ((4, 25), (30, 51), (56, 78), (84, 104))]), plain=True)
p.texture('sf_pane', Image.new('RGBA', (64, 64), (175, 200, 205, 42)), plain=True)

for name, picture in (
        ('sf_pay', sign((512, 96), (28, 66, 140), ((14, 'CASHIER - PAY HERE', 58, (255, 255, 255), 'impact.ttf'),))),
        ('sf_thanks', sign((512, 96), (222, 118, 24), ((14, 'THANK YOU - DRIVE SAFE', 58, (255, 250, 235), 'impact.ttf'),))),
        ('sf_coffee', sign((512, 160), (92, 48, 26), ((10, 'FRESH COFFEE', 80, (250, 232, 190), 'impact.ttf'),
                                                     (106, 'SMALL 35c   BIG 55c   REFILL 20c', 32, (240, 212, 140))), (240, 212, 140))),
        ('sf_dogs', price_list('HOT OFF THE ROLLER', (('HOT DOG', '$0.89'), ('TWO DOGS', '$1.59'), ('CHILLI ON TOP', '$0.25'),
                                                      ('CHEESE', '$0.25'), ('ONIONS', 'FREE')), (244, 236, 214), (60, 30, 20), (170, 45, 30))),
        ('sf_fuel', price_list('PAY BEFORE YOU PUMP', (('REGULAR', '$1.14'), ('UNLEADED', '$1.21'), ('PREMIUM', '$1.33'), ('DIESEL', '$1.17'),
                                                       ('NO CHECKS', '')), (236, 236, 230), (20, 30, 55), (28, 66, 140))),
        ('sf_glass', sign((256, 128), (232, 228, 214), ((10, 'ATTENDANT CANNOT', 30, (30, 30, 35)), (48, 'OPEN THE SAFE', 30, (30, 30, 35)),
                                                         (90, 'NO BILLS OVER $20', 24, (160, 35, 25))), (60, 60, 60))),
        ('sf_phone', sign((256, 64), (28, 66, 140), ((8, 'TELEPHONE', 40, (255, 255, 255), 'impact.ttf'),))),
        ('sf_cans', sign((256, 64), (240, 200, 40), ((8, 'GAS CANS $4.99', 36, (30, 30, 35)),), (60, 60, 60))),
        ('sf_toilet', sign((256, 96), (232, 228, 214), ((8, 'RESTROOM', 42, (30, 30, 35)), (62, 'KEY AT THE CASHIER', 22, (30, 30, 35))),
                           (60, 60, 60))),
        ('sf_note', sign((256, 128), (240, 226, 130), ((14, 'Bring back the key', 34, (35, 35, 70), 'Inkfree.ttf'),
                                                       (62, 'AND the wood!', 40, (35, 35, 70), 'Inkfree.ttf')))),
        ('sf_keywood', sign((256, 64), (168, 122, 74), ((6, 'TOILET', 44, (52, 24, 8), 'Inkfree.ttf'),))),
        ('sf_air', sign((256, 64), (200, 40, 40), ((8, 'PINE FRESH 99c', 38, (255, 255, 255), 'impact.ttf'),))),
        ('sf_shades', sign((256, 64), (30, 30, 34), ((8, 'SHADES $4.99', 38, (255, 205, 60), 'impact.ttf'),))),
        ('sf_maps', sign((256, 64), (38, 110, 70), ((8, 'ROAD MAPS $1.95', 38, (255, 255, 255), 'impact.ttf'),))),
        ('sf_tyres', sign((256, 128), (232, 228, 214), ((8, 'TIRES', 52, (30, 30, 35), 'impact.ttf'), (74, 'FITTED $5 EACH', 30, (160, 35, 25))),
                          (60, 60, 60))),
        ('sf_oil', sign((256, 192), (240, 200, 40), ((14, 'MOTOR OIL', 40, (30, 30, 35), 'impact.ttf'), (66, '$1.29', 70, (170, 35, 25), 'impact.ttf'),
                                                     (152, 'A QUART', 28, (30, 30, 35))), (30, 30, 35))),
        ('sf_staff', sign((256, 96), (150, 40, 30), ((26, 'STAFF ONLY', 40, (245, 238, 220)),)))):
    p.texture(name, picture)

for name, picture in (
        ('sf_blue', flecked((34, 74, 146), (30, 68, 136))), ('sf_orange', flecked((226, 124, 28), (214, 116, 24))),
        ('sf_red', flecked((168, 36, 30), (152, 30, 26))), ('sf_steel', flecked((150, 154, 158), (138, 142, 146))),
        ('sf_dark', flecked((52, 52, 54), (44, 44, 46))), ('sf_rubber', flecked((30, 30, 31), (24, 24, 25))),
        ('sf_lamp', flecked((255, 255, 244), (248, 248, 234))), ('sf_cream', flecked((232, 226, 208), (226, 220, 202))),
        ('sf_yellow', flecked((214, 170, 34), (200, 158, 30)))):
    p.texture(name, picture, plain=True)

for name, archive in (('mp_gs_pooltiles', 'dr_gsnew'), ('ceilingtile1_128', 'genintintfasta'), ('cj_white_wall2', 'genintint711_1'),
                      ('concretebigc256', 'genintintcarint3'), ('bigbrick', 'cj_airprt'), ('motel_bathfloor', 'savegenmotel'),
                      ('toolwall1', 'genintintcarint3'), ('tool_store', 'genintintcarint3'), ('tool_store2', 'genintintcarint3'),
                      ('tyretread_64h', 'genintintcarint3'), ('metal2_256128', 'genintintcarint3'), ('sh_tins1', 'new_cabinets2'),
                      ('sh_tins2', 'new_cabinets2'), ('cj_sweets', 'cj_commercial'), ('gb_magazine07', 'gb_books01'),
                      ('gb_magazine02', 'gb_books01'), ('cj_chromepipe', 'cj_ff_acc1')):
    p.texture(name, like=(archive, name), plain=True)
p.texture('alleydoor9b', like=(B.archive, 'alleydoor9b'), plain=True)
p.texture('sf_payphone', like=('papaerchaseoffice', 'ab_payphone1'))
p.texture('sf_chilli', like=('foodkarts', 'chillidog_sign'))
p.texture('sf_ices', like=('foodkarts', 'iceysign'))
p.texture('sf_can', like=('juice', 'sprunk2dirty2'), plain=True)
p.texture('sf_news', like=('cuntcuts', 'csnewspaper'))
p.texture('sf_stdcal', like=('hubint1_sfse', 'ws_stdcalendar'))
p.texture('sf_meat', flecked((150, 62, 40), (128, 48, 30)), plain=True)

# Maps: the map of the game, as a large sheet for the wall and as the covers of folded maps.
AREA = ((-3000, -3000), (3000, 3000))
wall_map = pictures.state_map(*AREA, size=(512, 512)).convert('RGB')
d = ImageDraw.Draw(wall_map)
for x, y, text in ((-700, -900, 'FLINT COUNTY'), (1700, -1700, 'LOS SANTOS'), (-2300, 300, 'SAN FIERRO'), (1800, 1900, 'LAS VENTURAS'),
                   (-1900, -2350, 'WHETSTONE'), (450, 150, 'RED COUNTY')):
    u, v = pictures.on_map(x, y, *AREA, wall_map.size)
    f = font(19)
    u = min(max(u - d.textlength(text, font=f) / 2, 8), wall_map.size[0] - d.textlength(text, font=f) - 8)
    d.text((u, v), text, font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(20, 20, 30))
u, v = pictures.on_map(-78, -1170, *AREA, wall_map.size)
d.ellipse((u - 6, v - 6, u + 6, v + 6), fill=(220, 30, 30), outline=(255, 255, 255), width=2)
p.texture('sf_wallmap', wall_map)
for i, (title, low, high, colour) in enumerate((('SAN ANDREAS', (-3000, -3000), (3000, 3000), (190, 40, 35)),
                                                ('LOS SANTOS', (500, -2800), (2900, -400), (30, 70, 150)),
                                                ('FLINT COUNTY', (-1300, -2200), (300, -600), (40, 110, 70)))):
    cover = Image.new('RGB', (128, 256), (236, 230, 212))
    d = ImageDraw.Draw(cover)
    d.rectangle((0, 0, 128, 66), fill=colour)
    write_line(d, 128, 6, title, 24, (255, 255, 255), 'impact.ttf')
    write_line(d, 128, 40, 'ROAD MAP', 18, (255, 255, 255))
    cover.paste(pictures.state_map(low, high, size=(112, 150)).convert('RGB'), (8, 76))
    write_line(d, 128, 232, '$1.95', 18, (40, 30, 20))
    p.texture('sf_map%d' % i, cover)

# Air fresheners: the pine of the game on a card, in three colours.
tree = txd.decode(txd.load('gta_tree_pine')['tree19mi']).convert('RGBA').resize((64, 128), Image.LANCZOS)
for i, tint in enumerate(((0.75, 1.15, 0.7), (1.7, 0.6, 0.55), (0.55, 0.95, 1.8))):
    a = np.asarray(tree).astype(float)
    a[..., :3] = np.clip(a[..., :3] * np.array(tint) * 1.25, 0, 255)
    a[..., 3] = np.where(a[..., 3] > 70, 255, 0)
    p.texture('sf_tree%d' % i, Image.fromarray(a.astype(np.uint8)), plain=True)

# ---------------------------------------------------------------- shapes

own = sets.Set(p, 'station', (0, 0, 0), 270, 7)  # its frame is the frame of the building
solid_mesh, glass = own.mesh, sets.Mesh(own)
m = solid_mesh
NX, PX, NY, PY, UPW, DOWNW = (-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)


def panel(x0, z0, x1, z1, y, facing, texture, light=1.0, tile=1.0, fit=True, mesh=None):
    """An upright rectangle in the plane y, seen from facing (NY or PY)."""
    (mesh or m).face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], facing, texture, fit=fit, tile=tile, light=light)


def side(y0, z0, y1, z1, x, facing, texture, light=1.0, tile=1.0, fit=True, mesh=None):
    """An upright rectangle in the plane x, seen from facing (NX or PX)."""
    (mesh or m).face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], facing, texture, fit=fit, tile=tile, light=light)


def wall(axis, at, facing, a0, a1, z0, z1, texture, holes=(), tile=1.0, light=1.0):
    """A wall in the plane x (axis 0) or y (axis 1), with holes (from, to, bottom, top)."""
    xs = sorted({a0, a1} | {v for h in holes for v in h[:2] if a0 < v < a1})
    zs = sorted({z0, z1} | {v for h in holes for v in h[2:] if z0 < v < z1})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                (side if axis == 0 else panel)(a, c, b, d, at, facing, texture, light, tile, False)


def banded(axis, at, facing, a0, a1, top, holes=()):
    """The walls of the shop: white, with the orange and blue bands of the pumps."""
    for z0, z1, texture in ((F, 1.02, 'sf_cream'), (1.02, 1.07, 'sf_red'), (1.07, 2.52, 'cj_white_wall2'),
                            (2.52, 2.66, 'sf_orange'), (2.66, 2.80, 'sf_blue'), (2.80, top, 'cj_white_wall2')):
        wall(axis, at, facing, a0, a1, z0, z1, texture, holes, 1.5)


def floor(x0, y0, x1, y1, z, texture, tile, light=1.0):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], UPW, texture, tile=tile, light=light)


def ceiling(x0, y0, x1, y1, z, texture, tile, light=1.0):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], DOWNW, texture, tile=tile, light=light)


def box(low, high, texture='sf_steel', solid=False, skip='', **kw):
    m.box(low, high, texture, skip=skip, solid=solid, **kw)


def rod(start, end, radius, texture='sf_steel', sides=8, **kw):
    m.rod(start, end, radius, texture, sides=sides, **kw)


def game(number, x, y, z=F, yaw=0):
    """A model of the game with the middle of its outline at (x, y) and its lowest point at z, turned by yaw degrees."""
    thing = own.game(number, x, y, z, spin=yaw)
    return thing


def ring(centre, axis, outer, inner, width, turns=12):
    """A tyre: a thick ring around `axis` with tread outside and dark rubber on its sides."""
    a, b = [k for k in range(3) if k != axis]

    def at(angle, radius, s):
        q = np.array(centre, float)
        q[a] += radius * math.cos(angle)
        q[b] += radius * math.sin(angle)
        q[axis] += s * width / 2
        return q

    for i in range(turns):
        s, t = 2 * math.pi * i / turns, 2 * math.pi * (i + 1) / turns
        out = at((s + t) / 2, 1.0, 0) - np.array(centre, float)
        out[axis] = 0
        m.face([at(s, outer, -1), at(t, outer, -1), at(t, outer, 1), at(s, outer, 1)], out, 'tyretread_64h', fit=True, light=0.75)
        m.face([at(s, inner, -1), at(t, inner, -1), at(t, inner, 1), at(s, inner, 1)], -out, 'sf_dark', light=0.5)
        for way in (-1, 1):
            n = np.zeros(3)
            n[axis] = way
            m.face([at(s, inner, way), at(s, outer, way), at(t, outer, way), at(t, inner, way)], n, 'sf_rubber', light=0.9)


# ---------------------------------------------------------------- the shell

front_hole = (*FRONT, 0, TOP)
window_hole = (X0, -4.24, SILL, HEAD)
side_hole = (Y0, WIN_Y[1], SILL, HEAD)
toilet_hole = (*WC_DOOR, 0, TOP)
staff_hole = (*STAFF, 0, TOP)

# The shop.
banded(1, Y0, PY, X0, PART[0], C, [window_hole, front_hole])
banded(0, X0, PX, Y0, Y1, C, [side_hole])
banded(1, Y1, NY, X0, WC_X, C)
banded(0, PART[0], NX, Y0, WC_Y, C, [staff_hole])
# The toilet from outside, and from inside with tiles.
banded(1, WC_Y, NY, WC_X, PART[0], C, [toilet_hole])
banded(0, WC_X, NX, WC_Y, Y1, C)
for axis, at, facing, a0, a1, holes in ((0, WC_X + 0.08, PX, WC_Y + 0.08, Y1, []), (1, Y1, NY, WC_X + 0.08, PART[0], []),
                                        (0, PART[0], NX, WC_Y + 0.08, Y1, []), (1, WC_Y + 0.08, PY, WC_X + 0.08, PART[0], [toilet_hole])):
    wall(axis, at, facing, a0, a1, F, C, 'cj_white_wall2', holes, 1.5, 0.93)
# Its south edge is 2 cm higher, clear of the ground, which rises there to the floor.
m.face([(X0, Y0, F + 0.02), (PART[0], Y0, F + 0.01), (PART[0], WC_Y + 0.08, F), (X0, WC_Y + 0.08, F)], UPW, 'mp_gs_pooltiles', tile=1.6, light=0.95)
floor(X0, WC_Y + 0.08, WC_X + 0.08, Y1, F, 'mp_gs_pooltiles', 1.6, 0.95)
floor(WC_X + 0.08, WC_Y + 0.08, PART[0], Y1, F, 'motel_bathfloor', 1.2)
ceiling(X0, Y0, PART[0], Y1, C, 'ceilingtile1_128', 1.2, 1.1)

# The tyre bay: painted blocks and a concrete floor.
bay_holes = [(*SERVICE, 0, TOP), (GLAZED[0], GLAZED[1], 0, GLAZED[2])]
wall(1, Y0, PY, PART[1], X1, F, CG, 'bigbrick', bay_holes, 1.6, 0.95)
wall(1, Y1, NY, PART[1], X1, F, CG, 'bigbrick', (), 1.6, 0.95)
wall(0, PART[1], PX, Y0, Y1, F, CG, 'bigbrick', [staff_hole], 1.6, 0.95)
wall(0, X1, NX, Y0, Y1, F, CG, 'bigbrick', (), 1.6, 0.95)
floor(PART[1], Y0, X1, Y1, F, 'concretebigc256', 2.6, 0.82)
ceiling(PART[1], Y0, X1, Y1, CG, 'metal2_256128', 1.6, 0.8)
panel(ROLL[0], F, ROLL[1], CG - 0.04, Y0 + 0.012, PY, 'alleydoor9b', 0.85)          # the inside of the roll door
box((ROLL[0] - 0.1, Y0 + 0.012, CG - 0.3), (ROLL[1] + 0.1, Y0 + 0.3, CG - 0.02), 'sf_dark', skip='y')
for x in (ROLL[0] - 0.1, ROLL[1] + 0.04):
    box((x, Y0, F), (x + 0.06, Y0 + 0.05, CG - 0.3), 'sf_steel', skip='y')

# The openings. The faces from the painted door or window to the wall of the room.
# Front door: an aluminium frame in the recess.
for x, facing in ((FRONT[0], PX), (FRONT[1], NX)):
    side(-3.94, F, Y0, TOP, x, facing, 'sf_steel', 0.95)
ceiling(FRONT[0], -3.94, FRONT[1], Y0, TOP, 'sf_steel', 1.0, 0.9)
floor(FRONT[0], -3.94, FRONT[1], Y0, F, 'sf_steel', 1.0, 0.8)
for x0, z0, x1, z1 in ((-3.645, 0, FRONT[0], 2.46), (FRONT[1], 0, -2.605, 2.46), (FRONT[0], TOP, FRONT[1], 2.45), (FRONT[0], 0, FRONT[1], F)):
    panel(x0, z0, x1, z1, -3.94, NY, 'sf_steel', 0.9, fit=False)
# Service door: a steel frame.
for x, facing in ((SERVICE[0], PX), (SERVICE[1], NX)):
    side(-3.90, F, Y0, TOP, x, facing, 'sf_steel', 0.8)
ceiling(SERVICE[0], -3.90, SERVICE[1], Y0, TOP, 'sf_steel', 1.0, 0.8)
floor(SERVICE[0], -3.90, SERVICE[1], Y0, F, 'sf_steel', 1.0, 0.7)
for x0, z0, x1, z1 in ((6.29, 0, SERVICE[0], 2.45), (SERVICE[1], 0, 7.26, 2.45), (SERVICE[0], TOP, SERVICE[1], 2.45), (SERVICE[0], 0, SERVICE[1], F)):
    panel(x0, z0, x1, z1, -3.90, NY, 'sf_steel', 0.75, fit=False)
# Glazed garage door: the centimetre between the painted reveal of the building and the inner wall.
for x, facing in ((GLAZED[0], PX), (GLAZED[1], NX)):
    side(-3.85, F, Y0, GLAZED[2], x, facing, 'sf_steel', 0.8)
ceiling(GLAZED[0], -3.85, GLAZED[1], Y0, GLAZED[2], 'sf_steel', 1.0, 0.8)
# Window: the reveals in the thickness of the wall, with a sill.
for z, facing, texture in ((SILL, UPW, 'sf_steel'), (HEAD, DOWNW, 'sf_steel')):
    m.face([(-10.89, WIN_Y[0], z), (-4.24, WIN_Y[0], z), (-4.24, Y0, z), (X0, Y0, z), (X0, WIN_Y[1], z), (-10.89, WIN_Y[1], z)], facing, texture, light=0.9)
side(WIN_Y[0], SILL, Y0, HEAD, -4.24, NX, 'sf_steel', 0.9)
panel(-10.89, SILL, X0, HEAD, WIN_Y[1], NY, 'sf_steel', 0.9)
# Lining of the two inner doors and of the toilet door.
for x0, x1, y0, y1, along in ((PART[0], PART[1], *STAFF, 0), (*WC_DOOR, WC_Y, WC_Y + 0.08, 1)):
    if along == 0:
        panel(x0, F, x1, TOP, y0, PY, 'sf_dark')
        panel(x0, F, x1, TOP, y1, NY, 'sf_dark')
    else:
        side(y0, F, y1, TOP, x0, PX, 'sf_dark')
        side(y0, F, y1, TOP, x1, NX, 'sf_dark')
    ceiling(x0, y0, x1, y1, TOP, 'sf_dark', 1.0)
    floor(x0, y0, x1, y1, F, 'sf_dark', 1.0)

# Skirting.
box((X0, -2.2, F), (X0 + 0.02, Y1, F + 0.09), 'sf_dark', skip='x')
box((X0, Y1 - 0.02, F), (WC_X, Y1, F + 0.09), 'sf_dark', skip='Y')

# Collision of floor and walls.
m.solid((X0, Y0, 0.0), (X1, Y1, F))
for x0, x1 in ((FRONT[0], FRONT[1]), (SERVICE[0], SERVICE[1])):
    m.solid((x0, -3.94, 0.0), (x1, Y0, F))
m.solid((PART[0], Y0, F), (PART[1], STAFF[0], CG))
m.solid((PART[0], STAFF[1], F), (PART[1], Y1, CG))
m.solid((PART[0], STAFF[0], TOP), (PART[1], STAFF[1], CG))
m.solid((WC_X, WC_Y, F), (WC_X + 0.08, Y1, C))
m.solid((WC_X + 0.08, WC_Y, F), (WC_DOOR[0], WC_Y + 0.08, C))
m.solid((WC_DOOR[1], WC_Y, F), (PART[0], WC_Y + 0.08, C))
m.solid((WC_DOOR[0], WC_Y, TOP), (WC_DOOR[1], WC_Y + 0.08, C))

# ---------------------------------------------------------------- the window and the glazed garage door


def window_uv(x, z):
    u = -1.496 + (x + 10.88) * 3.007 / 6.65
    v = np.interp(z, [0.01, 0.54, 2.45], [0.999, 0.745, 0.0])
    return (u, float(v))


for z0, z1 in ((0.01, 0.54), (0.54, 2.45)):
    q = [(WIN_X[0], WIN_Y[0], z0), (WIN_X[1], WIN_Y[0], z0), (WIN_X[1], WIN_Y[0], z1), (WIN_X[0], WIN_Y[0], z1)]
    glass.face(q, NY, 'sf_window', uv=[window_uv(x, z) for x, _, z in q], light=0.85)
    q = [(WIN_X[0], WIN_Y[1], z0), (WIN_X[0], WIN_Y[0], z0), (WIN_X[0], WIN_Y[0], z1), (WIN_X[0], WIN_Y[1], z1)]
    glass.face(q, NX, 'sf_window', uv=[(-0.502 + (-2.28 - y) * 1.025 / 1.76, window_uv(0, z)[1]) for _, y, z in q], light=0.85)
glass.solid((WIN_X[0], WIN_Y[0] - 0.02, 0.0), (WIN_X[1], WIN_Y[0] + 0.02, 2.45))
glass.solid((WIN_X[0] - 0.02, WIN_Y[0], 0.0), (WIN_X[0] + 0.02, WIN_Y[1], 2.45))

for z0, z1, v0, v1 in ((0.01, 2.45, 0.999, 0.328), (2.45, 3.13, 0.328, 0.0)):
    q = [(GLAZED[0], -3.84, z0), (GLAZED[1], -3.84, z0), (GLAZED[1], -3.84, z1), (GLAZED[0], -3.84, z1)]
    glass.face(q, NY, 'sf_bay', uv=[(0, v0), (0.999, v0), (0.999, v1), (0, v1)], light=0.85)
glass.solid((GLAZED[0], -3.86, 0.0), (GLAZED[1], -3.82, GLAZED[2]))

# A low rack of gas cans and oil cartons below the window. The flower pickup of the game is outside, at (-5.9, -4.9) here,
# and it reaches through glass. The rack keeps CJ 1.9 m from it. It ends below his eyes.
RX0, RX1, RY = -7.05, -4.75, -3.18
for x in (RX0, (RX0 + RX1) / 2 - 0.02, RX1 - 0.04):
    box((x, Y0, F), (x + 0.04, RY, F + 0.86), 'sf_steel')
for z in (F + 0.06, F + 0.44, F + 0.82):
    box((RX0, Y0, z), (RX1, RY, z + 0.03), 'sf_steel')
for z in (F + 0.09, F + 0.47):
    for i in range(6):                                       # one picture for each 0.36 m, so that nothing is stretched
        x = RX0 + 0.07 + 0.36 * i
        panel(x, z, x + 0.35, z + 0.27, RY - 0.06, PY, 'sh_tins2', 0.95)
    for i in range(6):                                       # one picture for each 0.36 m, so that nothing is stretched
        x = RX0 + 0.07 + 0.36 * i
        panel(x, z, x + 0.35, z + 0.27, Y0 + 0.06, NY, 'sh_tins2', 0.85)
    box((RX0 + 0.06, Y0 + 0.06, z), (RX1 - 0.06, RY - 0.06, z + 0.27), 'sf_dark', skip='YyzZ')
    box((RX0 + 0.06, Y0 + 0.06, z + 0.269), (RX1 - 0.06, RY - 0.06, z + 0.27), 'sf_dark', skip='xXyYz')
for x in (-6.45, -5.35):
    game(1650, x, -3.48, F + 0.85, 0)
side_of_sign = ((RX0 + RX1) / 2 - 0.45, F + 0.86, (RX0 + RX1) / 2 + 0.45, F + 1.08)
panel(*side_of_sign, RY - 0.01, PY, 'sf_cans', 1.05)
panel(*side_of_sign, RY - 0.012, NY, 'sf_cream')
# The collision goes up to the head of the window, so that nobody climbs onto the rack and comes close again.
m.solid((RX0, Y0, F), (RX1, RY, HEAD))

# ---------------------------------------------------------------- the cashier behind glass

H0, H1 = F + 1.06, F + 2.30                # the glass, from the top of the counter
B0, B1 = BOOTH_Y
# The counter and the two low ends.
box((BOOTH_X, B0, F), (-0.80, B1, F + 1.0), 'sf_blue', skip='z')
side(B0 + 0.06, F + 0.66, B1 - 0.06, F + 0.80, BOOTH_X - 0.004, NX, 'sf_orange', fit=False)
box((BOOTH_X - 0.02, B0, F), (BOOTH_X, B1, F + 0.10), 'sf_dark', skip='X')
box((BOOTH_X - 0.14, B0 - 0.02, F + 1.0), (-0.72, B1, F + 1.06), 'sf_steel')
for y0, y1 in ((B0, B0 + 0.06), (B1 - 0.06, B1)):
    box((-0.78, y0, F), (PART[0], y1, F + 1.0), 'sf_blue', skip='z')
    box((-0.72, y0, F + 1.0), (PART[0], y1, F + 1.06), 'sf_steel', skip='x')
# The frame of the glass, and the panes.
posts = [B0, -0.75, 0.25, B1 - 0.05]
for y in posts:
    box((-1.270, y, F + 1.06), (-1.220, y + 0.05, H1), 'sf_steel', skip='z')
box((-1.270, B0, H1), (-1.220, B1, H1 + 0.06), 'sf_steel')
for i, (y0, y1) in enumerate(zip(posts, posts[1:])):
    low = H0 + 0.10 if i == 1 else H0          # the slot under the window of the cashier
    side(y0 + 0.05, low, y1, H1, -1.245, NX, 'sf_pane', mesh=glass)
    if i == 1:
        box((-1.260, y0 + 0.05, low - 0.03), (-1.230, y1, low), 'sf_steel')
for y in (B0 + 0.03, B1 - 0.03):
    box((-0.2, y - 0.025, F + 1.06), (-0.15, y + 0.025, H1), 'sf_steel', skip='z')
    box((-1.220, y - 0.025, H1), (PART[0], y + 0.025, H1 + 0.06), 'sf_steel')
    panel(-1.220, H0, PART[0], H1, y, NY, 'sf_pane', mesh=glass)
glass.solid((-1.270, B0, F + 1.0), (-1.220, B1, H1))
glass.solid((-1.220, B0, F + 1.0), (PART[0], B0 + 0.06, H1))
glass.solid((-1.220, B1 - 0.06, F + 1.0), (PART[0], B1, H1))
m.solid((BOOTH_X - 0.14, B0, F), (-0.72, B1, F + 1.06))
for y0, y1 in ((B0, B0 + 0.06), (B1 - 0.06, B1)):
    m.solid((-0.78, y0, F), (PART[0], y1, F + 1.06))
# The speaking hole: a steel ring in the glass with small holes in the middle.
for i in range(12):
    u, w = i * math.pi / 6, (i + 1) * math.pi / 6
    rod((-1.262, -0.25 + 0.085 * math.cos(u), F + 1.55 + 0.085 * math.sin(u)), (-1.262, -0.25 + 0.085 * math.cos(w), F + 1.55 + 0.085 * math.sin(w)),
        0.012, 'sf_steel', 4, caps=False)
for dy, dz in ((0, 0), (0.035, 0), (-0.035, 0), (0.018, 0.03), (-0.018, 0.03), (0.018, -0.03), (-0.018, -0.03)):
    for x, facing in ((-1.272, NX), (-1.252, PX)):
        side(-0.25 + dy - 0.007, F + 1.55 + dz - 0.007, -0.25 + dy + 0.007, F + 1.55 + dz + 0.007, x, facing, 'sf_dark', fit=False)
# The tray under the glass.
box((-1.50, -0.62, F + 1.06), (-1.12, -0.24, F + 1.072), 'sf_dark')
# Above the glass, to the ceiling: the sign and a closed bulkhead.
box((-1.290, B0, H1 + 0.06), (-1.200, B1, C), 'sf_blue', skip='Z')
side(-1.35, H1 + 0.14, 0.85, H1 + 0.56, -1.295, NX, 'sf_pay', 1.1)
for y0, y1 in ((B0, B0 + 0.06), (B1 - 0.06, B1)):
    box((-1.200, y0, H1 + 0.06), (PART[0], y1, C), 'sf_blue', skip='Zx')
m.solid((-1.290, B0, H1), (-1.200, B1, C))
side(0.42, F + 1.55, 0.90, F + 1.79, -1.252, NX, 'sf_glass', 1.05)        # taped to the glass
side(0.42, F + 1.55, 0.90, F + 1.79, -1.250, PX, 'sf_cream')                # the back of the paper
side(-1.55, F + 1.45, -0.98, F + 2.02, -1.252, NX, 'sf_fuel', 1.05)
side(-1.55, F + 1.45, -0.98, F + 2.02, -1.250, PX, 'sf_cream')
# Behind the glass: the till, its keys to the cashier, sweets and tobacco on shelves, the safe.
game(2369, -0.92, 0.55, F + 1.06, -90)
for i in range(4):
    z = F + 0.95 + i * 0.36
    box((0.15, -1.55, z), (PART[0], -0.05, z + 0.025), 'sf_steel', skip='X')
    for k in range(5):
        y = -1.52 + 0.29 * k
        side(y, z + 0.025, y + 0.26, z + 0.27, 0.2, NX, 'cj_sweets' if (i + k) % 3 == 0 else 'sh_tins2', 0.95)
        box((0.2, y, z + 0.025), (0.42, y + 0.26, z + 0.27), 'sf_dark', skip='xXz')
box((0.12, -1.57, F), (PART[0], -0.05, F + 0.92), 'sf_dark', skip='X')
m.solid((0.12, -1.57, F), (PART[0], -0.05, F + 2.3))
panel(-0.55, F + 1.25, 0.15, F + 2.15, B1 - 0.062, NY, 'sf_stdcal')        # a calendar on the low end wall
panel(-0.55, F + 1.25, 0.15, F + 2.15, B1 - 0.061, PY, 'sf_cream')         # the back of its paper
# Outside the glass, on the counter: the toilet key on its piece of wood, and the newspapers.
box((-1.60, 0.62, F + 1.062), (-1.50, 1.04, F + 1.09), 'cj_wood1')
m.face([(-1.60, 0.62, F + 1.092), (-1.60, 1.04, F + 1.092), (-1.50, 1.04, F + 1.092), (-1.50, 0.62, F + 1.092)], UPW, 'sf_keywood',
       uv=[(1, 1), (0, 1), (0, 0), (1, 0)])
rod((-1.55, 0.55, F + 1.07), (-1.55, 0.62, F + 1.075), 0.006)
for i in range(8):
    u, w = (i * math.pi / 4, (i + 1) * math.pi / 4)
    rod((-1.55 + 0.04 * math.cos(u), 0.55 + 0.04 * math.sin(u), F + 1.068), (-1.55 + 0.04 * math.cos(w), 0.55 + 0.04 * math.sin(w), F + 1.068),
        0.005, 'sf_steel', 3, caps=False)
box((-1.575, 0.45, F + 1.062), (-1.525, 0.51, F + 1.072), 'sf_yellow')
box((-1.557, 0.36, F + 1.062), (-1.543, 0.46, F + 1.072), 'sf_yellow')
box((-1.543, 0.37, F + 1.062), (-1.525, 0.39, F + 1.072), 'sf_yellow')
m.face([(-1.58, -1.52, F + 1.064), (-1.58, -1.12, F + 1.064), (-1.30, -1.12, F + 1.064), (-1.30, -1.52, F + 1.064)], UPW, 'sf_news', fit=True)

# ---------------------------------------------------------------- the coffee island

CI = (-8.1, -0.05, -5.7, 0.79)
box((CI[0] + 0.04, CI[1] + 0.04, F), (CI[2] - 0.04, CI[3] - 0.04, F + 0.88), 'sf_cream', skip='z')
for y, facing in ((CI[1] + 0.036, NY), (CI[3] - 0.036, PY)):
    panel(CI[0] + 0.06, F + 0.58, CI[2] - 0.06, F + 0.72, y, facing, 'sf_orange', fit=False)
    panel(CI[0] + 0.06, F + 0.74, CI[2] - 0.06, F + 0.80, y, facing, 'sf_blue', fit=False)
box((CI[0], CI[1], F + 0.88), (CI[2], CI[3], F + 0.93), 'sf_dark')
m.solid((CI[0], CI[1], F), (CI[2], CI[3], F + 0.93))
TOP_I = F + 0.93
for x in (-7.75, -6.05):                                     # two machines on each side
    game(2500, x, CI[1] + 0.2, TOP_I, 0)
    game(2500, x, CI[3] - 0.2, TOP_I, 180)
for y in (CI[1] + 0.17, CI[3] - 0.17):
    for k, x in enumerate((-7.3, -7.17, -7.04)):             # stacks of cups
        rod((x, y, TOP_I), (x, y, TOP_I + 0.2 + 0.05 * (k % 2)), 0.042, 'cj_white_wall2', 8)
    rod((-6.78, y, TOP_I), (-6.78, y, TOP_I + 0.16), 0.055, 'sf_steel', 8)         # sugar
    rod((-6.62, y, TOP_I), (-6.62, y, TOP_I + 0.13), 0.05, 'sf_red', 8)            # powdered milk
    box((-6.48, y - 0.08, TOP_I), (-6.32, y + 0.08, TOP_I + 0.07), 'sf_cream')      # stirrers and napkins
for x in (-7.62, -6.22):                                      # the sign on two posts, read from both sides
    rod((x, 0.37, TOP_I), (x, 0.37, F + 1.72), 0.015)
box((-7.72, 0.355, F + 1.70), (-6.12, 0.385, F + 2.14), 'sf_dark', skip='yY')
panel(-7.72, F + 1.70, -6.12, F + 2.14, 0.353, NY, 'sf_coffee', 1.05)
panel(-7.72, F + 1.70, -6.12, F + 2.14, 0.387, PY, 'sf_coffee', 1.05)

# ---------------------------------------------------------------- the hot dogs

HX = (-6.30, -4.05)
box((HX[0] + 0.03, 3.27, F), (HX[1] - 0.03, Y1, F + 0.86), 'sf_red', skip='zY')
for k in range(3):
    x = HX[0] + 0.10 + k * 0.70
    panel(x, F + 0.12, x + 0.62, F + 0.76, 3.266, NY, 'sf_cream', fit=False)
    box((x + 0.27, 3.245, F + 0.66), (x + 0.35, 3.265, F + 0.69), 'sf_steel', skip='Y')
box((HX[0], 3.22, F + 0.86), (HX[1], Y1, F + 0.91), 'sf_steel', skip='Y')
m.solid((HX[0], 3.22, F), (HX[1], Y1, F + 0.91))
TOP_H = F + 0.91
RX = (-6.12, -5.22)
box((RX[0], 3.30, TOP_H), (RX[1], 3.74, TOP_H + 0.10), 'sf_steel', skip='z')
for x in (RX[0], RX[1] - 0.04):
    box((x, 3.30, TOP_H + 0.10), (x + 0.04, 3.74, TOP_H + 0.19), 'sf_steel', skip='z')
for k in range(7):
    y = 3.34 + 0.06 * k
    rod((RX[0] + 0.04, y, TOP_H + 0.135), (RX[1] - 0.04, y, TOP_H + 0.135), 0.022, 'cj_chromepipe', 6, caps=False)
for k in range(5):
    y = 3.37 + 0.06 * k + (0.06 if k > 2 else 0)
    for x0 in (RX[0] + 0.09 + 0.02 * (k % 2), RX[0] + 0.47):
        rod((x0, y, TOP_H + 0.175), (x0 + 0.27, y, TOP_H + 0.175), 0.022, 'sf_meat', 6, caps=False)
        for end, way in ((x0, -1), (x0 + 0.27, 1)):           # round ends
            rod((end, y, TOP_H + 0.175), (end + 0.022 * way, y, TOP_H + 0.175), 0.022, 'sf_meat', 6, caps=False, end_radius=0.006)
for x in (RX[0] + 0.01, RX[1] - 0.02):                        # the sneeze guard
    box((x, 3.30, TOP_H + 0.19), (x + 0.012, 3.32, TOP_H + 0.37), 'sf_steel', skip='z')
panel(RX[0] + 0.01, TOP_H + 0.20, RX[1] - 0.01, TOP_H + 0.37, 3.30, NY, 'sf_pane', mesh=glass)
game(2421, -4.45, 3.55, TOP_H, 0)                             # microwave for the buns
box((-5.12, 3.50, TOP_H), (-4.84, 3.74, TOP_H + 0.12), 'sf_cream', skip='z')         # buns
for x, tex in ((-5.14, 'sf_red'), (-5.02, 'sf_yellow'), (-4.90, 'sf_cream')):
    rod((x, 3.36, TOP_H), (x, 3.36, TOP_H + 0.17), 0.035, tex, 8)
    rod((x, 3.36, TOP_H + 0.17), (x, 3.36, TOP_H + 0.23), 0.012, tex, 6)
panel(-5.98, F + 1.55, -5.02, F + 2.03, Y1 - 0.02, NY, 'sf_chilli', 1.05)
panel(-4.82, F + 1.28, -4.18, F + 1.92, Y1 - 0.02, NY, 'sf_dogs', 1.05)

# ---------------------------------------------------------------- the pay phone, the maps, the air fresheners

PX0 = -2.20
box((PX0, Y0, F + 1.06), (PX0 + 0.40, Y0 + 0.13, F + 1.66), 'sf_steel', skip='y')
panel(PX0 + 0.02, F + 1.08, PX0 + 0.38, F + 1.64, Y0 + 0.132, PY, 'sf_payphone')
for x in (PX0 - 0.06, PX0 + 0.43):                            # the two sides of the hood
    box((x, Y0, F + 1.00), (x + 0.03, Y0 + 0.30, F + 1.78), 'sf_blue', skip='y')
box((PX0 - 0.06, Y0, F + 1.78), (PX0 + 0.46, Y0 + 0.30, F + 1.82), 'sf_blue', skip='y')
panel(PX0 - 0.06, F + 1.82, PX0 + 0.46, F + 1.95, Y0 + 0.30, PY, 'sf_phone', 1.05)
box((PX0, Y0, F + 0.92), (PX0 + 0.40, Y0 + 0.22, F + 0.95), 'sf_steel', skip='y')  # the shelf for the phone book
box((PX0 + 0.06, Y0 + 0.02, F + 0.95), (PX0 + 0.32, Y0 + 0.20, F + 1.01), 'sf_yellow')

# The map of the state on the wall, and the folded maps in a rack below it.
MX = -1.45
panel(MX + 0.08, F + 1.43, MX + 0.92, F + 2.27, Y0 + 0.016, PY, 'sf_wallmap', 1.05)
box((MX + 0.02, Y0, F), (MX + 0.98, Y0 + 0.06, F + 1.30), 'sf_dark', skip='y')
for k, z in enumerate((F + 0.35, F + 0.68, F + 1.01)):
    box((MX + 0.02, Y0 + 0.06, z), (MX + 0.98, Y0 + 0.18, z + 0.02), 'sf_steel', skip='y')
    for i in range(5):
        x = MX + 0.06 + 0.18 * i
        panel(x, z + 0.02, x + 0.15, z + 0.30, Y0 + 0.11 + 0.008 * (i % 2), PY, 'sf_map%d' % ((i + k) % 3))
    box((MX + 0.02, Y0 + 0.17, z), (MX + 0.98, Y0 + 0.18, z + 0.07), 'sf_steel', skip='z')
panel(MX + 0.14, F + 1.31, MX + 0.86, F + 1.41, Y0 + 0.07, PY, 'sf_maps', 1.05)
m.solid((MX, Y0, F), (MX + 1.0, Y0 + 0.19, F + 1.3))

# Air fresheners on a board on the wall beside the booth.
side(-3.25, F + 0.95, -2.15, F + 2.10, PART[0] - 0.015, NX, 'sf_dark')
side(-3.20, F + 1.92, -2.20, F + 2.08, PART[0] - 0.02, NX, 'sf_air', 1.05)
for row in range(3):
    for i in range(5):
        y, z = -3.17 + 0.2 * i, F + 1.02 + 0.29 * row
        side(y, z, y + 0.13, z + 0.25, PART[0] - 0.03, NX, 'sf_tree%d' % ((i + row) % 3), 1.1, mesh=glass)

panel(-0.08, F + 1.45, 0.40, F + 1.63, WC_Y - 0.012, NY, 'sf_toilet', 1.05)
panel(-1.46, F + 1.42, -1.12, F + 1.59, WC_Y - 0.012, NY, 'sf_note', 1.05)
panel(-3.55, F + 2.12, -2.70, F + 2.28, Y0 + 0.012, PY, 'sf_thanks', 1.05)

# The stand with sunglasses: a post with four sides of glasses, a mirror strip and a sign.
SUN = (-4.55, 1.25)
rod((SUN[0], SUN[1], F), (SUN[0], SUN[1], F + 0.05), 0.22, 'sf_dark', 10)
rod((SUN[0], SUN[1], F + 0.05), (SUN[0], SUN[1], F + 1.78), 0.02)
box((SUN[0] - 0.09, SUN[1] - 0.09, F + 0.82), (SUN[0] + 0.09, SUN[1] + 0.09, F + 1.66), 'sf_cream')
box((SUN[0] - 0.17, SUN[1] - 0.17, F + 1.78), (SUN[0] + 0.17, SUN[1] + 0.17, F + 1.90), 'sf_dark')
panel(SUN[0] - 0.17, F + 1.78, SUN[0] + 0.17, F + 1.90, SUN[1] - 0.171, NY, 'sf_shades', 1.05)
panel(SUN[0] - 0.17, F + 1.78, SUN[0] + 0.17, F + 1.90, SUN[1] + 0.171, PY, 'sf_shades', 1.05)
side(SUN[1] - 0.17, F + 1.78, SUN[1] + 0.17, F + 1.90, SUN[0] - 0.171, NX, 'sf_shades', 1.05)
side(SUN[1] - 0.17, F + 1.78, SUN[1] + 0.17, F + 1.90, SUN[0] + 0.171, PX, 'sf_shades', 1.05)
m.solid((SUN[0] - 0.2, SUN[1] - 0.2, F), (SUN[0] + 0.2, SUN[1] + 0.2, F + 1.9))


def sunglasses():
    """The glasses that CJ can buy, from player.img, standing on the four sides of the stand."""
    archive = assets.Files.__new__(assets.Files)
    archive.found = {}
    archive._archive(assets.GAME + 'models/player.img')
    kinds = (('glasses01', 'glasses01'), ('glasses03', 'glasses03blue'), ('glasses04', 'glasses04'), ('glasses03', 'glasses03red'))
    loaded = []
    for i, (model, texture) in enumerate(kinds):
        key = '_sf_%s.txd' % texture
        assets.files().found[key] = archive.found[texture + '.txd']
        image = txd.decode(next(iter(txd.load(key[:-4]).values()))).convert('RGBA')
        # Opaque lenses, or one sees only thin wire on the stand.
        image = Image.alpha_composite(Image.new('RGBA', image.size, (26, 24, 30, 255)), image)
        name = p.texture('sf_shade%d' % i, image, plain=True)
        q = dff.read(archive.get(model + '.dff'))[0]
        # In the model of the game, y goes up and z goes to the front of the head.
        v = np.asarray(q.v)
        middle = (v.min(0) + v.max(0)) / 2
        v = (v - middle) * 1.15
        v = np.stack([-v[:, 0], -v[:, 2], v[:, 1]], 1)
        normal = None if q.normal is None else np.stack([-q.normal[:, 0], -q.normal[:, 2], q.normal[:, 1]], 1)
        loaded.append((name, v, normal, np.asarray(q.t), np.asarray(q.uv)))
    parts = []
    for i, (name, v, normal, t, uv) in enumerate(loaded):
        points, faces, coords, normals = [], [], [], []
        for turn in range(4):
            a = turn * math.pi / 2
            rot = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
            for row in (0, 1):
                z = F + 0.92 + 0.10 * ((i + turn) % 4) + 0.40 * row
                base = len(points)
                points += list((v + (0, -0.19, 0)) @ rot + (SUN[0], SUN[1], z))
                normals += list((normal if normal is not None else np.tile((0, -1.0, 0), (len(v), 1))) @ rot)
                coords += list(uv)
                faces += list(t + base)
        day = np.tile(np.array((190, 188, 182, 255), np.uint8), (len(points), 1))
        night = np.tile(np.array((150, 140, 120, 255), np.uint8), (len(points), 1))
        parts.append(dff.Part(np.array(points), np.array(faces), np.zeros(len(faces), int), [dff.material(name)], np.array(coords),
                              np.array(normals), day, night))
    thing = p.make(parts, (0, 0, 0))
    thing.flags = 0x200004
    return thing


sunglasses()

# ---------------------------------------------------------------- coolers, shelves, the cold chest


def cooler(number, y, x=X0 + 0.45):
    """A cooler of the game as a model of ours: the game draws its own only from 50 m."""
    model = p.model(game(number, x, y, F, 90))
    p.explain('plain: %s has' % model.name, 'a copy of a cooler of the game: its plain parts are the ones the game has')


cooler(2452, -1.12)
cooler(2452, 0.50)
cooler(2443, 1.80, X0 + 0.43)
# The drinks in the coolers: rows of cans.
for y0, y1 in ((-1.85, -0.40), (-0.23, 1.22), (1.45, 2.15)):
    # On the three shelves of the model. The small cooler has them a little lower.
    for k, z in enumerate((0.55, 1.00, 1.49) if y0 > 1.3 else (0.56, 1.04, 1.55)):
        for j in range(int((y1 - y0) / 0.125)):
            y = y0 + 0.125 * j + 0.07
            rod((X0 + 0.55, y, F + z), (X0 + 0.55, y, F + z + 0.17), 0.048, 'sf_can' if (k + j // 3) % 3 else 'sf_red', 6, caps=False)
            m.face([(X0 + 0.55 + 0.046 * np.cos(a), y + 0.046 * np.sin(a), F + z + 0.17) for a in np.arange(6) * np.pi / 3],
                   (0, 0, 1), 'sf_steel', uv=[(0, 0)] * 6)

sets.shelves(p, (-6.9, -1.32, F), 270, units=3, levels=3, height=1.3, double=True, goods=('tools', 'sweets', 'tools', 'tins'),
             colour=(225, 225, 220), empty=0.16, seed=31)

# Chest freezer for ice cream, beside the toilet.
freezer = game(2361, -2.62, Y1 - 0.52, F, 0)
# The chilled wall with milk and sandwiches.
game(1887, -8.35, Y1 - 0.56, F, 0)

panel(-3.02, F + 1.25, -2.22, F + 2.05, Y1 - 0.02, NY, 'sf_ices', 1.05)
# Cards on the ends of the shelves in the middle.
side(-2.02, F + 0.70, -1.44, F + 1.12, -5.385, PX, 'sf_oil', 1.05)
side(-2.02, F + 0.70, -1.44, F + 1.12, -8.415, NX, 'sf_oil', 1.05)
# The toilet.
sets.bathroom(p, ((WC_X + 0.08 + PART[0]) / 2, Y1, F), 270, width=PART[0] - WC_X - 0.08, mirror='real', basin=2739, tiles='mp_gs_kitchwall', seed=4)  # the flat basin: the room is only 1.6 m deep
sets.tap(p, (-0.96, Y1 - 0.08, F + 0.94), 270)      # on the rim behind the bowl

# In the toilet: a lamp, a box of paper towels by the basin and a bin.
sets.ceiling_lamps(p, ((WC_X + 0.08 + PART[0]) / 2, (WC_Y + Y1) / 2, F), 270, C - F, rows=1, columns=1, style='panel')
wx = WC_X + 0.08
box((wx, 3.05, F + 1.15), (wx + 0.11, 3.37, F + 1.55), 'sf_steel', skip='x')
box((wx + 0.02, 3.13, F + 1.13), (wx + 0.09, 3.29, F + 1.15), 'sf_lamp', skip='Z')        # the end of a towel
rod((wx + 0.16, 3.2, F), (wx + 0.16, 3.2, F + 0.38), 0.13, 'sf_dark', 8)

# Newspapers by the door, and a waste bin beside the coffee.
rod((-5.35, 0.37, F), (-5.35, 0.37, F + 0.72), 0.2, 'sf_blue', 10)
rod((-5.35, 0.37, F + 0.72), (-5.35, 0.37, F + 0.75), 0.215, 'sf_dark', 10)
m.solid((-5.57, 0.15, F), (-5.13, 0.59, F + 0.75))

sets.ceiling_lamps(p, (-5.0, -0.2, F), 270, C - F, rows=2, columns=4, spacing=(3.0, 3.4), style='panel')

# ---------------------------------------------------------------- the tyre bay

# The bench under the tools.
box((1.2, 3.22, F + 0.84), (3.8, Y1, F + 0.90), 'sf_steel', skip='Y')
for x in (1.24, 2.5, 3.70):
    box((x, 3.27, F), (x + 0.06, 3.33, F + 0.84), 'sf_dark', skip='z')
box((2.56, 3.30, F + 0.28), (3.70, Y1, F + 0.84), 'sf_dark', skip='Y', faces={'y': dict(texture='tool_store2', fit=True)})
box((1.4, 3.50, F + 0.90), (1.72, 3.72, F + 1.06), 'sf_red', skip='z')
box((1.52, 3.38, F + 0.97), (1.60, 3.50, F + 1.02), 'sf_dark')
m.solid((1.2, 3.22, F), (3.8, Y1, F + 0.90))
panel(1.35, F + 1.10, 3.65, F + 2.20, Y1 - 0.02, NY, 'toolwall1')
panel(4.05, F + 1.45, 4.75, F + 2.30, Y1 - 0.02, NY, 'sf_stdcal')
# The red tool chest.
box((4.05, 3.38, F + 0.08), (4.85, Y1, F + 1.10), 'sf_red', skip='Y', faces={'y': dict(texture='tool_store', fit=True)})
for x in (4.10, 4.72):
    box((x, 3.46, F), (x + 0.08, 3.56, F + 0.08), 'sf_rubber', skip='z')
m.solid((4.05, 3.38, F), (4.85, Y1, F + 1.10))
# The air compressor: a tank on wheels with its motor.
rod((5.35, 3.45, F + 0.38), (6.25, 3.45, F + 0.38), 0.24, 'sf_red', 10)
box((5.55, 3.33, F + 0.62), (5.88, 3.57, F + 0.86), 'sf_dark')
rod((6.05, 3.45, F + 0.62), (6.05, 3.45, F + 0.88), 0.09, 'sf_steel', 8)
for x in (5.45, 6.15):
    box((x - 0.05, 3.30, F), (x + 0.05, 3.60, F + 0.16), 'sf_rubber', skip='z')
m.solid((5.1, 3.2, F), (6.5, Y1, F + 0.9))
# Stock on a rack, with the oil and the spare parts.
sets.shelves(p, (8.0, Y1, F), 270, units=3, levels=4, height=2.0, goods=('tools', 'sweets', 'paint'), empty=0.18, seed=8)
# Tyres in a rack on the end wall, in two rows.
for z in (F + 0.62, F + 1.50):
    for y in (-2.45, -1.75, -1.05, -0.35):
        ring((X1 - 0.36, y, z), 1, 0.31, 0.18, 0.22)
    box((X1 - 0.62, -2.72, z - 0.34), (X1, -0.08, z - 0.28), 'sf_dark', skip='X')
for y in (-2.74, -0.10):
    box((X1 - 0.62, y, F), (X1 - 0.56, y + 0.05, F + 1.86), 'sf_dark', skip='z')
m.solid((X1 - 0.68, -2.75, F), (X1, -0.05, F + 1.86))
side(0.35, F + 1.45, 1.25, F + 1.90, X1 - 0.02, NX, 'sf_tyres', 1.05)
# Stacks of tyres.
for x, y, count in ((5.55, -3.3, 4), (4.78, -3.32, 3)):
    for i in range(count):
        ring((x, y, F + 0.11 + 0.22 * i), 2, 0.34, 0.20, 0.21)
    m.solid((x - 0.34, y - 0.34, F), (x + 0.34, y + 0.34, F + 0.22 * count))
# The machine that takes tyres off their rims, with a wheel on its plate.
TM = (8.35, -0.6)
box((TM[0] - 0.36, TM[1] - 0.36, F), (TM[0] + 0.36, TM[1] + 0.36, F + 0.52), 'sf_blue', skip='z')
rod((TM[0], TM[1], F + 0.52), (TM[0], TM[1], F + 0.60), 0.30, 'sf_steel', 12)
ring((TM[0], TM[1], F + 0.72), 2, 0.34, 0.20, 0.22)
box((TM[0] - 0.05, TM[1] + 0.40, F), (TM[0] + 0.05, TM[1] + 0.50, F + 1.35), 'sf_yellow', skip='z')
box((TM[0] - 0.03, TM[1] + 0.05, F + 1.27), (TM[0] + 0.03, TM[1] + 0.50, F + 1.35), 'sf_yellow')
rod((TM[0], TM[1] + 0.08, F + 1.27), (TM[0], TM[1] + 0.08, F + 0.90), 0.018)
m.solid((TM[0] - 0.36, TM[1] - 0.36, F), (TM[0] + 0.36, TM[1] + 0.50, F + 1.35))
# A trolley jack and two stands, ready for the next car behind the roll door.
for x in (2.64, 2.96):                                       # the two side plates and their wheels
    box((x, -1.95, F + 0.06), (x + 0.04, -1.10, F + 0.17), 'sf_red')
    for y, radius in ((-1.88, 0.05), (-1.17, 0.065)):
        rod((x - 0.02, y, F + radius), (x + 0.06, y, F + radius), radius, 'sf_rubber', 8)
box((2.68, -1.55, F + 0.08), (2.96, -1.10, F + 0.11), 'sf_dark')
rod((2.82, -1.75, F + 0.12), (2.82, -1.25, F + 0.22), 0.045, 'sf_red', 8)        # the lifting arm and its saddle
rod((2.82, -1.25, F + 0.22), (2.82, -1.25, F + 0.27), 0.085, 'sf_dark', 10)
for x in (2.74, 2.90):                                       # the handle
    rod((x, -1.92, F + 0.14), (x, -2.65, F + 0.72), 0.016, 'sf_steel', 6)
rod((2.72, -2.65, F + 0.72), (2.92, -2.65, F + 0.72), 0.024, 'sf_rubber', 6)
m.solid((2.6, -2.0, F), (3.05, -1.0, F + 0.23))
for x in (2.05, 3.55):
    rod((x, -1.35, F), (x, -1.35, F + 0.06), 0.17, 'sf_dark', 6)
    rod((x, -1.35, F + 0.06), (x, -1.35, F + 0.40), 0.05, 'sf_yellow', 6)
    box((x - 0.08, -1.39, F + 0.40), (x + 0.08, -1.31, F + 0.46), 'sf_dark')
    m.solid((x - 0.17, -1.52, F), (x + 0.17, -1.18, F + 0.46))
# The hose reel and the fuse box on the wall to the shop.
rod((PART[1], -1.9, F + 1.55), (PART[1] + 0.14, -1.9, F + 1.55), 0.30, 'sf_red', 12)
rod((PART[1] + 0.14, -1.9, F + 1.55), (PART[1] + 0.17, -1.9, F + 1.55), 0.08, 'sf_dark', 8)
rod((PART[1] + 0.10, -1.62, F + 1.55), (PART[1] + 0.10, -1.62, F + 0.75), 0.016, 'sf_rubber', 6)
box((PART[1], -1.0, F + 1.35), (PART[1] + 0.10, -0.55, F + 1.95), 'sf_steel', skip='x')
# Lamps: tubes under the ceiling.
for x, y in ((3.0, -1.2), (3.0, 1.8), (8.0, -1.2), (8.0, 1.8)):
    box((x - 0.65, y - 0.14, CG - 0.07), (x + 0.65, y + 0.14, CG), 'sf_steel', skip='Zz')
    box((x - 0.62, y - 0.11, CG - 0.09), (x + 0.62, y + 0.11, CG - 0.06), 'sf_lamp', skip='Z', light=1.38)
side(1.12, F + 1.55, 1.62, F + 1.74, PART[1] + 0.015, PX, 'sf_staff', 1.05)

game(2062, 10.25, 3.35, F)                 # oil drums in the back corner
game(2062, 10.28, 2.55, F)
m.solid((9.9, 2.2, F), (X1, Y1, F + 1.15))

solid_mesh.make()
glass.make(glass=True)

# ---------------------------------------------------------------- the building

parts = [q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('des_door2', 'des_dinerwall', 'comptdoor4', 'des_garagedoor1')])
         for q in B.parts]

# The building was one solid block. Now it has walls with openings and a roof that people can stand on.
old = B.collision
blocks = [b for b in old.boxes if b[3] - b[0] > 20 and b[2] < 1]
assert len(blocks) == 1
solid = col.Collision(old.name, old.model)
solid.boxes = [b for b in old.boxes if b not in blocks]
solid.spheres = list(old.spheres)
if len(old.t):
    solid.add(old.v, old.t, old.mat, old.light)


def block(x0, y0, z0, x1, y1, z1):
    if x1 - x0 > 0.001 and y1 - y0 > 0.001 and z1 - z0 > 0.001:
        solid.boxes.append((x0, y0, z0, x1, y1, z1) + tuple(blocks[0][6:]))


def run(axis, across, start, end, height, gaps):
    """A wall along x (axis 0) or y, `across` its two faces, with gaps (from, to, bottom, top)."""
    def part(a, b, z0, z1):
        if axis == 0:
            block(a, across[0], z0, b, across[1], z1)
        else:
            block(across[0], a, z0, across[1], b, z1)
    at = start
    for a, b, low, top in gaps:
        part(at, a, 0, height)
        part(a, b, 0, low)
        part(a, b, top, height)
        at = b
    part(at, end, 0, height)


ROOF = 3.506
# The front wall. Before the door recesses it is open, so that people stand where the painted doors are.
run(0, (-4.14, Y0), -10.99, 10.98, ROOF, [(-10.99, -4.23, 0, 2.45), (-3.63, -2.62, 0, 2.45), (6.29, 7.26, 0, 2.45),
                                          (GLAZED[0], GLAZED[1], 0, GLAZED[2])])
# Behind each door the wall goes on up to the door itself.
for (a, b), y in (((-3.63, -2.62), -3.94), ((6.29, 7.26), -3.90)):
    door = FRONT if a < 0 else SERVICE
    block(a, y, 0, door[0], Y0, ROOF)
    block(door[1], y, 0, b, Y0, ROOF)
    block(door[0], y, TOP, door[1], Y0, ROOF)
    block(door[0], y, 0, door[1], Y0, F)
run(1, (-10.99, X0), Y0, Y1, ROOF, [(Y0, WIN_Y[1], 0, 2.45)])
run(1, (X1, 10.98), Y0, Y1, ROOF, [])
run(0, (Y1, 4.13), -10.99, 10.98, ROOF, [])
block(X0, Y0, C + 0.01, PART[1], Y1, ROOF)
block(PART[1], Y0, CG + 0.01, X1, Y1, ROOF)
p.change_building(parts, solid)

# ---------------------------------------------------------------- the doors

front = p.door('shop_narrow', (FRONT[1] + 0.03, -3.89, F), 180)
service = p.door('worn', (SERVICE[0] - 0.03, -3.875, F), 0)
staff = p.door('steel', ((PART[0] + PART[1]) / 2, STAFF[1] + 0.03, F), 270)
toilet = p.door('panel', (WC_DOOR[1] + 0.03, WC_Y + 0.04, F), 180)

# ---------------------------------------------------------------- the shop for the game

p.remove_door('X7_11S', -78.5, -1169.9)

at = lambda x, y, z=F: p.world((x, y, z))[0]
corners = np.array([at(x, y) for x in (X0, X1) for y in (Y0, Y1)])
box_ = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*corners.min(0)[:2], at(0, 0, 0)[2] - 0.5, *corners.max(0)[:2], at(0, 0, 3.6)[2])


def heading(dx, dy):
    """The heading of the game for a direction in the frame of the building."""
    v = np.array((dx, dy, 0.0)) @ B.rows
    return round(math.degrees(math.atan2(-v[0], v[1]))) % 360


def spot(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(at(x, y, z))


CLERK = (-0.3, -0.25)
# model, place in the building, height of the person's middle, the way they look, animation
CROWD = [(133, CLERK, F + 1.0, (-1, 0), 'INT_SHOP, shop_cashier'),                  # the cashier behind the glass
         (202, (-8.5, 0.35), F + 1.0, (1, 0), 'BAR, dnk_stndM_loop'),            # a driver with a coffee
         (158, (-4.3, 2.75), F + 1.0, (-1, 1), 'FOOD, EAT_Burger'),                # eats beside the hot dogs
         (93, (-2.0, -3.15), F + 1.0, (0, -1), 'PED, phone_talk'),                 # on the pay phone
         (50, (8.35, -1.4), F + 1.0, (0, 1), 'COP_AMBIENT, Copbrowse_loop')]                # the mechanic at the tyre machine

# Customers from the street, through the front door. Nodes are in the frame of the building.
NODES = [(-3.12, -4.9), (-3.12, -3.0), (-3.12, -0.9), (-2.2, -0.25), (-4.75, -0.65), (-6.9, -0.65), (-9.2, -0.65), (-3.3, 1.7),
         (-5.6, 2.4), (-2.6, 2.1), (-4.0, 1.25), (-9.2, 1.4), (-6.9, 1.7)]
LINKS = [(1, 2), (2, 3), (3, 4), (3, 5), (5, 6), (6, 7), (3, 8), (8, 9), (8, 10), (8, 11), (7, 12), (9, 13), (13, 12)]
SPOTS = [(6, (0, 1)), (7, (-1, 0)), (9, (0, 1)), (11, (-1, 0)), (10, (0, 1)), (5, (0, -1))]  # coffee, drinks, hot dogs, shades, ice, shelves
PAY = (4, (1, 0))
EXITS = [(13.0, -8.0), (15.0, -9.0)]


def customers():
    lines = ['[Shop.StationFlint]', 'Center=' + spot(-4.0, 0, 1.2), 'Radius=45', 'PickRadius=30', 'Max=3', 'Interval=10,30', 'Outside=1']
    lines += ['Exit%d=%s' % (i + 1, spot(*x, 1.2)) for i, x in enumerate(EXITS)]
    lines += ['Node%d=%s' % (i + 1, spot(*x, 1.2)) for i, x in enumerate(NODES)]
    lines += ['Links=' + ','.join('%d-%d' % x for x in LINKS)]
    lines += ['Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)]
    lines += ['Pay=%d, %d' % (PAY[0], heading(*PAY[1]))]
    return '\n'.join(lines) + '\n'


p.ini = '''[Indoor.StationFlint]
Box=%s
NameText=Gas Station
Audio=seven11
Sky=4
Windows=1
Street=1

%s
[Crowd.StationFlint]
Center=%s
Radius=45
%s
''' % (box_, customers(), spot(-4, 0, 1.2),
       '\n'.join('Ped%d=%d, %s, %d\nPed%dAnim=%s' % (i + 1, model, spot(*xy, z), heading(*look), i + 1, anim)
                 for i, (model, xy, z, look, anim) in enumerate(CROWD)))

# As in the 24/7 shops of the game with Busy Pedestrians, a customer has a basket.
p.script('AR Basket Flint', people_.basket(at(-5.0, 0.0, F + 1.0), 7.0))

# ---------------------------------------------------------------- what must work

p.street = at(-3.12, -5.3, 0.45)
p.opening((FRONT[0], -3.94, -0.3), (FRONT[1], Y0, TOP))
p.opening((SERVICE[0], -4.14, -0.3), (SERVICE[1], Y0, TOP))
p.opening((WIN_X[0], WIN_Y[0], SILL - 0.1), (-4.23, Y0, 2.45))
p.opening((WIN_X[0], WIN_Y[0], SILL - 0.1), (X0, WIN_Y[1], 2.45), axis=0)
p.opening((GLAZED[0], -4.14, -0.3), (GLAZED[1], Y0, GLAZED[2]))
p.goals = {name: at(x, y, F + 0.3) for name, x, y in (
    ('inside the front door', -3.12, -2.8), ('at the cashier', -2.2, -0.25), ('the coffee, front', -6.9, -0.65),
    ('the coffee, back', -6.9, 1.5), ('the coolers', -9.2, 0.4), ('the shelves by the window', -6.9, -2.5),
    ('the hot dogs', -5.6, 2.5), ('the ice cream', -2.6, 2.1), ('the toilet', -0.6, 2.9), ('the pay phone', -2.0, -3.0),
    ('the maps', -0.95, -3.0), ('the sunglasses', -4.0, 1.25), ('the cashier in the booth', *CLERK),
    ('inside the service door', 6.77, -2.8), ('the workbench', 2.5, 2.6), ('the tyre machine', 8.35, -1.6))}
EYES = [at(x, y, z) for x, y, z in ((-3.1, -2.6, 1.9), (-9.0, -2.8, 1.9), (-9.1, 0.4, 1.9), (-6.9, 2.0, 1.9), (-3.0, 1.6, 1.9),
                                    (-2.0, -0.4, 1.9), (-0.45, -0.25, 1.9), (-1.0, -2.6, 1.9), (-0.6, 2.9, 1.9),
                                    (6.77, -2.8, 1.9), (2.5, 0.5, 1.9), (8.6, 1.4, 1.9), (3.0, -2.4, 1.9))]
DOORS = ()

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'StationFlint')


def view(eye, target, size=(800, 450), fov=75, things=None, **kw):
    return scene.picture(things or p.things(), at(*eye), at(*target), size, fov, **kw)


def save_sheet(path, views, size=(800, 450)):
    out = Image.new('RGB', (size[0] * 2, size[1] * ((len(views) + 1) // 2)))
    for i, v in enumerate(views):
        out.paste(v, (size[0] * (i % 2), size[1] * (i // 2)))
    out.save(path + '.tmp.png')
    os.replace(path + '.tmp.png', path)


def overhead(height, **kw):
    return view((-0.3, -6.0, 19), (-0.3, -0.2, 0), fov=65, cut=B.position[2] + height, **kw)


def progress():
    os.makedirs(OUT, exist_ok=True)
    save_sheet(os.path.join(OUT, 'progress.png'), [
        view((-8.0, -9.0, 2.2), (-4.5, -2.0, 1.3), fov=65), view((-3.4, -3.3, 2.1), (-6.0, 1.0, 1.0), fov=90),
        view((-4.6, -1.4, 2.1), (-0.6, -0.4, 1.2), fov=85), overhead(2.7)])


SHEETS = {
    'views': [((-8.0, -9.0, 2.2), (-4.5, -2.0, 1.3), 65), ((13.0, -11.0, 2.4), (4.0, -1.0, 1.4), 60), ((-15.0, -8.0, 2.2), (-8.0, -2.0, 1.3), 60),
              ((-3.4, -3.3, 2.1), (-6.0, 1.0, 1.0), 90), ((-4.6, -1.4, 2.1), (-0.6, -0.4, 1.2), 85), ((-3.6, 0.6, 2.1), (-1.0, -3.4, 0.9), 90),
              ((-3.2, 0.2, 2.1), (-4.6, 3.6, 0.9), 90), ((-4.4, 2.6, 2.1), (-10.4, -0.4, 0.9), 90), ((-9.6, 2.0, 2.1), (-4.0, -2.0, 0.9), 90),
              ((1.2, -2.8, 2.2), (6.0, 2.5, 0.9), 95), ((5.2, -2.6, 2.2), (10.4, 1.0, 0.9), 95), ((-0.6, 2.45, 2.2), (-0.5, 3.8, 0.4), 100)],
    'close': [((-3.1, -5.6, 1.7), (-3.1, -3.9, 1.3), 65), ((-3.1, -2.4, 1.7), (-3.1, -3.9, 1.2), 70), ((6.77, -5.6, 1.7), (6.77, -3.9, 1.3), 65),
              ((6.77, -2.4, 1.7), (6.77, -3.9, 1.2), 75), ((-5.0, -5.6, 1.7), (-4.3, -3.9, 1.2), 70), ((-12.6, -3.4, 1.7), (-10.8, -3.4, 1.3), 75),
              ((-9.6, -2.6, 1.8), (-10.9, -4.0, 1.2), 75), ((8.8, -6.0, 1.9), (8.8, -3.8, 1.5), 70), ((-2.2, 0.6, 1.8), (-0.5, -0.3, 1.2), 75),
              ((-1.9, 0.75, 1.9), (-1.2, 0.7, 1.3), 60), ((-5.6, 2.2, 1.9), (-5.3, 3.7, 1.1), 65), ((-0.45, -0.25, 1.9), (-1.6, -0.4, 1.4), 90),
              ((-2.0, -1.9, 1.9), (-1.2, -3.8, 1.3), 75), ((-1.2, -2.7, 1.8), (0.4, -2.7, 1.5), 75), ((-5.4, 1.2, 1.6), (-4.55, 1.25, 1.3), 60),
              ((-2.0, 1.2, 1.9), (-0.4, 2.2, 1.3), 80)],
}

if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'tmp'), exist_ok=True)
    if 'look' in sys.argv:
        for name, shots in SHEETS.items():
            save_sheet(os.path.join(OUT, 'tmp', name + '.png'), [view(e, t, fov=f) for e, t, f in shots])
        progress()
        sys.exit()
    for t in p.things():  # read every texture once before the checks draw in several threads
        for q in t.parts:
            for material in q.materials:
                if material['texture']:
                    txd.image(t.archive, material['texture'])
    problems = sets.clashes(p) + p.check(EYES, DOORS)
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
    save_sheet(os.path.join(OUT, 'views.png'), [view(e, t, fov=f) for e, t, f in SHEETS['views']]
               + [overhead(2.7), overhead(1.4, collision=True)])
    progress()
