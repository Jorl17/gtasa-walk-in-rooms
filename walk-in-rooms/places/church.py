"""The white wooden chapel of Palomino Creek (model sw_church01), which people can walk into.

A tall nave with pews, a low platform with the altar table and the lectern, an old reed organ, a porch with the notice
board, and the pastor's small room behind the nave, with its own back door. Both painted doors become open doors with the
same wood, and all eight windows are real. The building is not turned, so its frame is the world moved to its origin:
+y is the front with the porch, -y the back."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

import col
import cut
import pictures
import scene
import sets
import txd
from place import Place

p = Place('ChurchPalomino', 'sw_church01', (2257, -52), 18660)
B = p.building


def local(x, y, z):
    return p.world((x, y, z))[0]


# ---- the measures
F = 0.06                              # floor, over the origin of the building; the ground is at -0.4
XL, XR, MID = -2.85, 2.87, 0.01       # inner faces of the side walls, 14 cm inside the outer faces
BACK, FRONT = -4.86, 4.86             # inner faces of the two ends of the nave
EAVE, RIDGE = 3.93, 5.90              # our ceiling, just under the roof
HALF = XR - MID
V0, V1, VTOP = -6.80, -5.0, 2.55      # the pastor's room
PX0, PX1, P1, PTOP = -1.22, 1.24, 6.80, 2.60   # the porch
DOOR = (-0.60, 0.62)                  # the painted doors, one leaf of 1.22 x 2.06 m at each end
DOOR_TOP = 2.06
ARCH, ARCH_TOP = (-0.75, 0.75), 2.42
VDOOR = (-2.645, -1.755)
STEP = F + 0.18                       # the platform
SILL, HEAD = 1.29, 2.71               # the glass of the windows
SIDE_WINDOWS = (-3.325, 0.005, 3.335)  # y of the middle, 0.84 m wide, the shutters stay outside
FRONT_WINDOWS = (-2.18, 2.195)        # x, 0.68 m wide


def slope(x):
    """The height of the ceiling over x."""
    return RIDGE - (RIDGE - EAVE) * abs(x - MID) / HALF


# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, amount=5, seed=1):
    a = np.asarray(image.convert('RGB')).astype(float)
    a += np.random.default_rng(seed).normal(0, amount, a.shape[:2] + (1,))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def centred(d, width, y, text, f, fill):
    w = d.textlength(text, font=f)
    assert w <= width * 0.9, 'too wide: ' + text
    d.text(((width - w) / 2, y), text, font=f, fill=fill)


for name, archive in (('mp_apt1_roomfloor', 'rylounge'), ('mp_diner_woodwall', 'rybath'), ('cj_wood5', 'cj_office'),
                      ('ws_vic_wood1', 'sw_church'), ('ws_wood_doors2', 'sw_church'), ('mp_motel_carpet1', 'dr_gsnew')):
    p.texture(name, like=(archive, name))


def stained():
    """The glass of a window with 3 x 4 panes, as the building has them: coloured above, where the light comes in, and clear
    below, so that people see in and out."""
    w, h = 256, 512
    im = Image.new('RGBA', (w, h), (208, 214, 190, 50))
    d = ImageDraw.Draw(im)
    lead = (38, 34, 30, 235)
    colours = (((222, 156, 30), (34, 74, 160), (222, 156, 30)), ((46, 120, 66), (176, 34, 30), (46, 120, 66)))
    for k in range(-6, 12):  # leaded diamonds, which the coloured panes then cover above
        d.line((0, h / 2 + k * 64, w, h / 2 + k * 64 + w), fill=(70, 66, 60, 150), width=2)
        d.line((w, h / 2 + k * 64, 0, h / 2 + k * 64 + w), fill=(70, 66, 60, 150), width=2)
    for row in range(2):
        for column in range(3):
            x0, y0 = column * w / 3, row * h / 4
            d.rectangle((x0, y0, x0 + w / 3, y0 + h / 4), fill=colours[row][column] + (140,), outline=lead, width=5)
            cx, cy = x0 + w / 6, y0 + h / 8
            d.polygon(((cx, cy - 50), (cx + 30, cy), (cx, cy + 50), (cx - 30, cy)), fill=(236, 214, 150, 140), outline=lead, width=4)
    return im


def cover(colour, seed):
    """The back of a book: cloth, with two gilt lines."""
    im = grain(Image.new('RGB', (64, 64), colour), 7, seed)
    d = ImageDraw.Draw(im)
    for y in (10, 52):
        d.line((0, y, 63, y), fill=(172, 140, 74), width=2)
    return im


def hymn_board(title, rows):
    im = Image.new('RGB', (128, 256), (70, 44, 26))
    im = grain(im, 6)
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, 124, 252), outline=(120, 84, 48), width=4)
    centred(d, 128, 16, title, font(21, 'timesbd'), (235, 222, 180))
    for i, row in enumerate(rows):
        y = 58 + 46 * i
        d.rectangle((22, y, 106, y + 36), fill=(236, 230, 212))
        centred(d, 128, y + 3, row, font(27, 'timesbd'), (30, 24, 20))
    return im


def notice_board():
    im = grain(Image.new('RGB', (1024, 768), (160, 118, 74)), 16, 3)
    d = ImageDraw.Draw(im)

    def paper(x, y, w, h, angle, colour, lines, pin=(170, 30, 30)):
        w, h, x, y = 2 * w, 2 * h, 2 * x, 2 * y
        sheet = Image.new('RGBA', (w, h), colour + (255,))
        s = ImageDraw.Draw(sheet)
        for text, ty, size, name, fill in lines:
            f, ty = font(2 * size, name), 2 * ty
            assert s.textlength(text, font=f) <= w * 0.92, 'too wide: ' + text
            s.text(((w - s.textlength(text, font=f)) / 2, ty), text, font=f, fill=fill)
        s.ellipse((w / 2 - 12, 6, w / 2 + 12, 30), fill=pin)
        sheet = sheet.rotate(angle, expand=True, resample=Image.BICUBIC)
        im.paste(sheet, (x, y), sheet)

    ink, pen = (28, 26, 24), (28, 40, 100)
    paper(12, 12, 250, 176, 1.5, (236, 232, 216), [('PALOMINO CREEK', 22, 24, 'timesbd', ink), ('CHAPEL', 50, 24, 'timesbd', ink),
          ('Sunday service  10:00', 90, 20, 'times', ink), ('Wednesday prayer  7:00', 115, 20, 'times', ink),
          ('All are welcome.', 144, 20, 'timesi', ink)])
    paper(272, 10, 224, 150, -3, (232, 214, 140), [('HARVEST SUPPER', 24, 22, 'arialbd', ink), ('Saturday at six', 58, 21, 'segoepr', pen),
          ('Bring a dish to share', 92, 17, 'segoepr', pen)])
    paper(14, 206, 232, 160, -2, (238, 238, 232), [('Choir practice', 24, 24, 'segoepr', pen), ('Thursdays 6:30', 62, 23, 'segoepr', pen),
          ('We need a tenor.', 104, 22, 'segoepr', pen)], (40, 90, 60))
    paper(256, 172, 244, 100, 2, (236, 232, 216), [('MONTGOMERY MARKET BUS', 24, 14, 'arialbd', ink),
          ('Fridays 9 a.m. from the library', 56, 14, 'arial', ink)], (30, 60, 140))
    paper(262, 274, 236, 102, -1, (244, 240, 228), [('Whoever has the ladder:', 20, 15, 'segoepr', pen),
          ('the bell rope is still', 46, 15, 'segoepr', pen), ('up there.', 70, 15, 'segoepr', pen)])
    return im


def guest_book():
    im = grain(Image.new('RGB', (256, 192), (238, 232, 214)), 3)
    d = ImageDraw.Draw(im)
    d.line((128, 4, 128, 188), fill=(160, 150, 130), width=3)
    for y in range(34, 186, 25):
        d.line((8, y, 120, y), fill=(170, 182, 196))
        d.line((136, y, 248, y), fill=(170, 182, 196))
    d.text((34, 6), 'Visitors', font=font(17, 'timesi'), fill=(40, 34, 30))
    d.text((150, 6), 'From', font=font(17, 'timesi'), fill=(40, 34, 30))
    for i, (who, where) in enumerate((('E. Harlan', 'Palomino'), ('J. & P. Moss', 'Dillimore'), ('R. Tate', 'Blueberry'),
                                       ('the Coopers', 'Flint Co.'), ('D. Whitlow', 'Los Santos'))):
        d.text((10, 36 + 25 * i), who, font=font(13, 'segoepr'), fill=(28, 36, 90))
        d.text((138, 36 + 25 * i), where, font=font(13, 'segoepr'), fill=(28, 36, 90))
    return im


def keys():
    im = Image.new('RGB', (256, 32), (232, 224, 200))
    d = ImageDraw.Draw(im)
    for i in range(33):
        x = i * 256 / 32
        d.line((x, 0, x, 31), fill=(90, 80, 66))
        if i % 7 not in (2, 6) and i < 31:
            d.rectangle((x + 5, 0, x + 11, 19), fill=(24, 20, 18))
    return im


def page():
    im = grain(Image.new('RGB', (128, 128), (234, 226, 204)), 3)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(7)
    for x0 in (10, 70):
        for y in range(14, 118, 7):
            d.line((x0, y, x0 + int(rng.integers(34, 48)), y), fill=(90, 80, 70), width=2)
    d.line((64, 0, 64, 127), fill=(150, 138, 116), width=3)
    return im


p.texture('ar_stained', stained(), plain=True)
p.texture('ar_hymns', hymn_board('HYMNS', ('214', '37', '402', '96')))
p.texture('ar_record', hymn_board('PSALM', ('23', '100', '121')))
p.texture('ar_news', notice_board().resize((1024, 1024), Image.LANCZOS))
p.texture('ar_guest', guest_book().resize((256, 256), Image.LANCZOS))
p.texture('ar_keys', keys(), plain=True)
p.texture('ar_page', page(), plain=True)
BOOKS = ('ar_book_red', 'ar_book_blue')
for seed, (name, colour) in enumerate(zip(BOOKS, ((96, 26, 22), (32, 42, 72)))):
    p.texture(name, cover(colour, seed), plain=True)
p.texture('ar_white', grain(Image.new('RGB', (64, 64), (232, 228, 216)), 4), plain=True)
p.texture('ar_brass', grain(Image.new('RGB', (64, 64), (186, 148, 66)), 12), plain=True)

# ---------------------------------------------------------------------------------------------------- the building
# The painted doors go. The reveals that are around them stay, and our walls end in their plane.
# The glass of every window goes; the shutters beside it stay.
HOLES = [((-3.06, y - 0.42, SILL), (-2.92, y + 0.42, HEAD)) for y in SIDE_WINDOWS] \
    + [((2.94, y - 0.42, SILL), (3.08, y + 0.42, HEAD)) for y in SIDE_WINDOWS] \
    + [((x - 0.34, 4.93, SILL), (x + 0.34, 5.07, HEAD)) for x in FRONT_WINDOWS] \
    + [((ARCH[0], 4.93, -0.05), (ARCH[1], 5.07, ARCH_TOP)),
       # the front wall of the nave inside the porch, where our own wall is
       ((-1.34, 4.93, -0.05), (1.36, 5.07, PTOP))]
parts = []
for q in B.parts:
    for low, high in HOLES:
        q = cut.part(q, low, high)
    painted = {i for i in range(len(q.t)) if q.texture(i) == 'ws_wood_doors2' and abs(q.v[q.t[i]][:, 0]).max() < 2}
    assert len(painted) == 4 or not painted
    parts.append(q.keep([i for i in range(len(q.t)) if i not in painted]))
solid = B.collision
for low, high in (((XL, BACK, -0.1), (XR, FRONT, 7.0)), ((XL, V0, -0.1), (XR, V1 + 0.2, VTOP + 0.3)), ((PX0, V1, -0.1), (PX1, P1, 3.2)),
                  ((DOOR[0], P1 - 0.3, F - 0.02), (DOOR[1], 7.02, DOOR_TOP)), ((DOOR[0], -7.02, F - 0.02), (DOOR[1], V0 + 0.3, DOOR_TOP)),
                  ((XL, -5.05, -0.1), (XR, -4.8, 4.5)), ((ARCH[0], 4.8, -0.1), (ARCH[1], 5.06, ARCH_TOP))):
    solid = cut.collision(solid, low, high)
for low, high in HOLES[:8]:
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------- the shell
base = sets.Set(p, 'shell', (0, 0, 0), -90, 1)   # facing -90: the frame of the set is the frame of the building
for name in ('cj_wood1', 'ar_leather'):  # textures that faces of ours use by these names
    base.texture(name)
g = sets.Mesh(base)
BOARD = (244, 232, 208)      # the white boards of the walls, a little warm
DARKWOOD = 'cj_wood5'
PANEL = 'mp_diner_woodwall'
FLOORWOOD = 'mp_apt1_roomfloor'
CARPET = 'mp_motel_carpet1'


def rects(u0, u1, v0, v1, holes):
    us = sorted({u0, u1, *(min(max(q, u0), u1) for h in holes for q in h[:2])})
    vs = sorted({v0, v1, *(min(max(q, v0), v1) for h in holes for q in h[2:])})
    for a, b in zip(us, us[1:]):
        for c, d in zip(vs, vs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                yield a, b, c, d


def wall(axis, at, facing, u0, u1, z1, holes=(), deep=0.13, wainscot=True):
    """An upright wall at `at` along `axis`, seen towards `facing`, with dark boards up to 1 m, and solid behind it."""
    q = lambda d, u, z: (d, u, z) if axis == 0 else (u, d, z)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    bands = [(F, 1.0, PANEL, (150, 126, 108), 0.0), (1.0, z1, 'ws_vic_wood1', BOARD, 0.0)] if wainscot else [(F, z1, 'ws_vic_wood1', BOARD, 0.0)]
    for z0, top, texture, colour, _ in bands:
        for a, b, c, d in rects(u0, u1, z0, top, holes):
            g.face([q(at, a, c), q(at, b, c), q(at, b, d), q(at, a, d)], normal, texture, colour, 1.0 if texture == PANEL else 2.0)
    for a, b, c, d in rects(u0, u1, F, z1, holes):
        lo, hi = sorted((at, at - facing * deep))
        g.solid((lo, a, c), (hi, b, d)) if axis == 0 else g.solid((a, lo, c), (b, hi, d))
    if wainscot:
        for z0, z1_, thick, tint in ((1.0, 1.05, 0.03, (190, 160, 130)), (F, F + 0.1, 0.018, (160, 130, 105))):
            for a, b, c, d in rects(u0, u1, z0, z1_, holes):
                lo, hi = sorted((at, at + facing * thick))
                low, high = ((lo, a, c), (hi, b, d)) if axis == 0 else ((a, lo, c), (b, hi, d))
                g.box(low, high, DARKWOOD, tint, skip=('x' if facing > 0 else 'X') if axis == 0 else ('y' if facing > 0 else 'Y'))


def floor(x0, x1, y0, y1, texture=FLOORWOOD, z=F, colour=(215, 195, 175), tile=2.0):
    g.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1), texture, colour, tile)


AISLE = (-0.55, 0.57)
# Floors. The carpet runner is the floor of the aisle itself.
floor(XL, AISLE[0], BACK, FRONT)
floor(AISLE[1], XR, BACK, FRONT)
floor(*AISLE, -3.35, FRONT, CARPET, colour=(190, 150, 150), tile=1.1)
floor(*AISLE, BACK, -3.35)
floor(*ARCH, FRONT, 5.0)
floor(PX0, PX1, 5.0, P1)
floor(*DOOR, P1, 7.0, DARKWOOD, colour=(170, 140, 115), tile=1.0)
floor(XL, XR, V0, V1)
floor(*VDOOR, V1, BACK)
floor(*DOOR, -7.0, V0, DARKWOOD, colour=(170, 140, 115), tile=1.0)
for x0, x1, y0, y1 in ((XL, XR, BACK, FRONT), (ARCH[0], ARCH[1], FRONT, 5.0), (PX0, PX1, 5.0, P1), (DOOR[0], DOOR[1], P1, 7.0),
                       (XL, XR, V0, V1), (VDOOR[0], VDOOR[1], V1, BACK), (DOOR[0], DOOR[1], -7.0, V0)):
    g.solid((x0, y0, -0.1), (x1, y1, F))

# The walls of the nave.
for at, facing in ((XL, 1), (XR, -1)):
    wall(0, at, facing, BACK, FRONT, EAVE, holes=[(y - 0.42, y + 0.42, SILL, HEAD) for y in SIDE_WINDOWS])
wall(1, BACK, 1, XL, XR, EAVE, holes=[(*VDOOR, F, F + 2.07)])
wall(1, FRONT, -1, XL, XR, EAVE, holes=[(*ARCH, F, ARCH_TOP)] + [(x - 0.34, x + 0.34, SILL, HEAD) for x in FRONT_WINDOWS])
for y, n in ((BACK, 1), (FRONT, -1)):  # the gables
    g.face([(XL, y, EAVE), (XR, y, EAVE), (MID, y, RIDGE)], (0, n, 0), 'ws_vic_wood1', BOARD, 2.0)
# The ceiling: boards along the slopes of the roof.
for xa, xb in ((XL, MID), (MID, XR)):
    n = np.array((slope(xa) - slope(xb), 0, xb - xa))
    n = -n / np.linalg.norm(n)
    ring = [(xa, BACK, slope(xa)), (xb, BACK, slope(xb)), (xb, FRONT, slope(xb)), (xa, FRONT, slope(xa))]
    g.face(ring, n, PANEL, (178, 160, 138), 2.0, light=0.95)
    q = np.array(ring, float)
    t = np.array([(0, 1, 2), (0, 2, 3)])
    if np.cross(q[1] - q[0], q[2] - q[0]) @ n < 0:
        t = t[:, ::-1]
    g.collision.add_faces(q, t, 0)

# The roof beams: five trusses, a ridge beam, and a post in the wall under each end of a tie beam.
TRUSSES = (-3.1, -1.4, 0.3, 2.0, 3.7)
BEAM = (165, 135, 112)
for y in TRUSSES:
    g.box((XL, y - 0.08, 3.74), (XR, y + 0.08, 3.92), DARKWOOD, BEAM, skip='xX')
    g.box((MID - 0.07, y - 0.065, 3.92), (MID + 0.07, y + 0.065, RIDGE - 0.02), DARKWOOD, BEAM, skip='zZ')
    for side, end in ((-1, XL), (1, XR)):
        g.rod((MID + side * 0.02, y, 4.22), (MID + side * HALF * 0.52, y, slope(MID + side * HALF * 0.52) - 0.1), 0.06, DARKWOOD, BEAM,
              sides=4, caps=False)
        g.rod((end, y, 3.87), (MID, y, RIDGE - 0.08), 0.075, DARKWOOD, BEAM, sides=4, caps=False)
        g.box((min(end, end - side * 0.07), y - 0.06, 2.90), (max(end, end - side * 0.07), y + 0.06, 3.74), DARKWOOD, BEAM, skip='Z')
        g.rod((end - side * 0.04, y, 3.00), (end - side * 0.62, y, 3.76), 0.045, DARKWOOD, BEAM, sides=4)
g.box((MID - 0.07, BACK, RIDGE - 0.17), (MID + 0.07, FRONT, RIDGE - 0.03), DARKWOOD, BEAM, skip='yY')

# The arch into the porch.
for x, n in ((ARCH[0], 1), (ARCH[1], -1)):
    g.face([(x, FRONT, F), (x, 5.0, F), (x, 5.0, ARCH_TOP), (x, FRONT, ARCH_TOP)], (n, 0, 0), DARKWOOD, (180, 150, 125))
g.face([(ARCH[0], FRONT, ARCH_TOP), (ARCH[1], FRONT, ARCH_TOP), (ARCH[1], 5.0, ARCH_TOP), (ARCH[0], 5.0, ARCH_TOP)], (0, 0, -1),
       DARKWOOD, (180, 150, 125))
for y, out in ((FRONT, -1), (5.0, 1)):  # the casing on both sides
    lo, hi = sorted((y, y + out * 0.025))
    g.box((ARCH[0] - 0.09, lo, F), (ARCH[0], hi, ARCH_TOP + 0.09), DARKWOOD, BEAM)
    g.box((ARCH[1], lo, F), (ARCH[1] + 0.09, hi, ARCH_TOP + 0.09), DARKWOOD, BEAM)
    g.box((ARCH[0], lo, ARCH_TOP), (ARCH[1], hi, ARCH_TOP + 0.09), DARKWOOD, BEAM)

# The porch.
wall(0, PX0, 1, 5.0, P1, PTOP)
wall(0, PX1, -1, 5.0, P1, PTOP)
wall(1, 5.0, 1, PX0, PX1, PTOP, holes=[(*ARCH, F, ARCH_TOP)], deep=0.07)
wall(1, P1, -1, PX0, PX1, PTOP, holes=[(*DOOR, F, DOOR_TOP)], deep=0.19)
g.face([(PX0, 5.0, PTOP), (PX1, 5.0, PTOP), (PX1, P1, PTOP), (PX0, P1, PTOP)], (0, 0, -1), PANEL, (178, 160, 138), 2.0, light=0.95)
# The pastor's room.
wall(0, XL, 1, V0, V1, VTOP, wainscot=False)
wall(0, XR, -1, V0, V1, VTOP, wainscot=False)
wall(1, V1, -1, XL, XR, VTOP, holes=[(*VDOOR, F, F + 2.07)], deep=0.07, wainscot=False)
wall(1, V0, 1, XL, XR, VTOP, holes=[(*DOOR, F, DOOR_TOP)], deep=0.19, wainscot=False)
g.face([(XL, V0, VTOP), (XR, V0, VTOP), (XR, V1, VTOP), (XL, V1, VTOP)], (0, 0, -1), PANEL, (178, 160, 138), 2.0, light=0.95)
# The top and the sides of the opening to the pastor's room. The building already has them for its two painted doors.
for x, n in ((VDOOR[0], 1), (VDOOR[1], -1)):
    g.face([(x, V1, F), (x, BACK, F), (x, BACK, F + 2.07), (x, V1, F + 2.07)], (n, 0, 0), DARKWOOD, (180, 150, 125))
g.face([(VDOOR[0], V1, F + 2.07), (VDOOR[1], V1, F + 2.07), (VDOOR[1], BACK, F + 2.07), (VDOOR[0], BACK, F + 2.07)], (0, 0, -1), DARKWOOD,
       (180, 150, 125))
# A plain lamp on the ceiling of the porch and of the pastor's room.
for x, y, z in ((MID, 5.9, PTOP), (0.5, -5.9, VTOP)):
    g.box((x - 0.17, y - 0.17, z - 0.03), (x + 0.17, y + 0.17, z), DARKWOOD, BEAM, skip='Z')
    g.box((x - 0.11, y - 0.11, z - 0.11), (x + 0.11, y + 0.11, z - 0.03), 'ar_white', (255, 236, 180), skip='Z', light=1.35)
shell = p.make([g.part()], (0, 0, 0), g.collision, rows=B.rows, name='ar_chapel_shell')

# ---------------------------------------------------------------------------------------------------- windows
glass = sets.Mesh(base)
bars = sets.Mesh(base)
SASH = (228, 224, 212)


def muntins(axis, at, middle, half):
    """The white bars of a sash window with 3 x 4 panes, on a plane across `axis`."""
    z0, z1 = SILL + 0.085, HEAD - 0.085

    def bar(u0, u1, a, b, thick):
        low, high = (at - thick, u0, a), (at + thick, u1, b)
        if axis == 1:
            low, high = (u0, at - thick, a), (u1, at + thick, b)
        bars.box(low, high, 'ar_white', SASH)
    for k in (1, 2):
        u = middle - half + 2 * half * k / 3
        bar(u - 0.01, u + 0.01, z0, z1, 0.012)
    for k in (1, 2, 3):
        z = z0 + (z1 - z0) * k / 4
        wide = 0.028 if k == 2 else 0.01
        bar(middle - half, middle + half, z - wide, z + wide, 0.016 if k == 2 else 0.01)


panes = []          # (the two ends of each pane, the direction into the hall)
for y in SIDE_WINDOWS:
    for at, facing, outward in ((XL, 0, -1), (XR, 180, 1)):
        sets.window(p, (at, y, F), facing, width=0.84, sill=SILL - F, height=HEAD - SILL, wall=0.14, panes=1, drapes=None, glass=False)
        x = at + outward * 0.09
        panes.append(([(x, y - 0.335), (x, y + 0.335)], (-outward, 0, 0)))
        muntins(0, x, y, 0.335)
for x in FRONT_WINDOWS:
    sets.window(p, (x, FRONT, F), 270, width=0.68, sill=SILL - F, height=HEAD - SILL, wall=0.14, panes=1, drapes=None, glass=False)
    panes.append(([(x - 0.255, FRONT + 0.09), (x + 0.255, FRONT + 0.09)], (0, -1, 0)))
    muntins(1, FRONT + 0.09, x, 0.255)


def pane(ends, facing, shift=0.0):
    (a, b), (dx, dy) = ends, (shift * facing[0], shift * facing[1])
    glass.face([(x + dx, y + dy, z) for x, y, z in ((*a, SILL + 0.085), (*b, SILL + 0.085), (*b, HEAD - 0.085), (*a, HEAD - 0.085))],
               facing, 'ar_stained', fit=True, light=1.3)


# Each window has two panes, each seen from its own side: one for the hall, and one for the yard just behind it.
for ends, inward in panes:
    pane(ends, inward)
for ends, inward in panes:
    pane(ends, (-inward[0], -inward[1], 0), 0.006)
glass.make(glass=True)
windows = p.set_models[True][0]
windows.flags = 0x4         # drawn last, and each face seen from one side only
outside = slice(4 * len(panes), None)
assert len(windows.parts[0].v) == 8 * len(panes), 'something else is in the model of the window glass'
# From the yard: darker than the wall by day, and warm at night, when the lamps of the hall shine through.
windows.parts[0].day[outside, :3] = (150, 152, 160)
windows.parts[0].night[outside, :3] = (255, 196, 112)
bars.make()

# ---------------------------------------------------------------------------------------------------- the doors, open
# Each leaf is the painted door itself: its wood, its arched glass and its handle. Both stand open into the building: the
# front one along the west side of the porch, the back one flat against the wall of the pastor's room.
LEAVES = (('ar_chapel_door1', (DOOR[0] + 0.025, P1), (DOOR[0] + 0.025, P1 - 1.21)),
          ('ar_chapel_door2', (DOOR[1], V0 + 0.04), (DOOR[1] + 1.21, V0 + 0.04)))     # (name, hinge, free edge)
for name, hinge, free in LEAVES:
    m = sets.Mesh(base)
    z0, z1 = F + 0.01, DOOR_TOP - 0.015
    hinge, free = np.array(hinge), np.array(free)
    along = (free - hinge) / np.linalg.norm(free - hinge)
    side = np.array((-along[1], along[0])) * 0.025

    def at(q, z):
        return (q[0], q[1], z)
    for sign in (1, -1):
        d = side * sign
        normal = (d[0], d[1], 0)
        m.face([at(hinge + d, z0), at(free + d, z0), at(free + d, z1), at(hinge + d, z1)], normal, 'ws_wood_doors2',
               uv=[(0, 0.999), (0.5, 0.999), (0.5, 0.001), (0, 0.001)])
        knob = free - along * 0.11 + d
        low, high = np.minimum(knob - along * 0.025, knob + d * 2 + along * 0.025), np.maximum(knob - along * 0.025, knob + d * 2 + along * 0.025)
        m.box((*low, 1.0), (*high, 1.05), 'ar_brass')
    for end, n in ((hinge, -along), (free, along)):
        m.face([at(end - side, z0), at(end + side, z0), at(end + side, z1), at(end - side, z1)], (n[0], n[1], 0), DARKWOOD, (190, 160, 130))
    m.face([at(hinge - side, z1), at(hinge + side, z1), at(free + side, z1), at(free - side, z1)], (0, 0, 1), DARKWOOD, (190, 160, 130))
    corners = np.array([hinge - side, hinge + side, free - side, free + side])
    m.solid((*corners.min(0), z0), (*corners.max(0), z1))
    p.make([m.part()], (0, 0, 0), m.collision, rows=B.rows, name=name)

# ---------------------------------------------------------------------------------------------------- furniture
f = sets.Mesh(base)
PEW = (205, 170, 140)


def pew(x0, x1, back):
    """A wooden bench that looks towards -y. back: the y of the front face of its backrest."""
    f.box((x0 + 0.05, back - 0.44, F + 0.40), (x1 - 0.05, back, F + 0.45), DARKWOOD, PEW)
    f.box((x0 + 0.05, back, F + 0.36), (x1 - 0.05, back + 0.045, F + 0.90), DARKWOOD, PEW)
    f.box((x0 + 0.05, back - 0.012, F + 0.90), (x1 - 0.05, back + 0.06, F + 0.95), DARKWOOD, (170, 138, 112))
    f.box((x0 + 0.05, back + 0.045, F + 0.66), (x1 - 0.05, back + 0.13, F + 0.685), DARKWOOD, PEW)       # the ledge for books
    for x in (x0, x1 - 0.05):
        f.box((x, back - 0.46, F), (x + 0.05, back + 0.075, F + 0.66), DARKWOOD, (185, 150, 122))
        f.box((x, back - 0.12, F + 0.66), (x + 0.05, back + 0.075, F + 1.0), DARKWOOD, (185, 150, 122))
    middle = (x0 + x1) / 2
    f.box((middle - 0.025, back - 0.40, F), (middle + 0.025, back - 0.02, F + 0.40), DARKWOOD, (160, 130, 105))
    f.solid((x0, back - 0.46, F), (x1, back + 0.07, F + 0.45))
    f.solid((x0, back - 0.02, F), (x1, back + 0.07, F + 0.95))


def book(x, y, z, texture):
    f.box((x - 0.07, y - 0.022, z), (x + 0.07, y + 0.022, z + 0.15), texture, fit=True)


PEWS = [-1.9 + 1.05 * k for k in range(6)]
rng = np.random.default_rng(4)
for k, back in enumerate(PEWS):
    pew(XL + 0.09, -0.62, back)
    pew(0.64, XR - 0.09, back)
    for x in rng.choice(np.arange(-2.4, -0.9, 0.3), 2, replace=False).tolist() + rng.choice(np.arange(0.95, 2.45, 0.3), 2, replace=False).tolist():
        book(x, back + 0.09, F + 0.685, BOOKS[0] if k % 2 else BOOKS[1])

# The platform, with the carpet and one step all round.
f.box((-1.3, BACK, F), (1.3, -3.35, STEP), DARKWOOD, (175, 140, 115), skip='yZ')
f.face([(-1.3, BACK, STEP), (1.3, BACK, STEP), (1.3, -3.35, STEP), (-1.3, -3.35, STEP)], (0, 0, 1), FLOORWOOD, (200, 178, 160), 2.0)
f.face([(-0.55, -4.0, STEP + 0.004), (0.57, -4.0, STEP + 0.004), (0.57, -3.35, STEP + 0.004), (-0.55, -3.35, STEP + 0.004)], (0, 0, 1),
       CARPET, (190, 150, 150), 1.1)
f.face([(-0.55, -3.348, F), (0.57, -3.348, F), (0.57, -3.348, STEP + 0.004), (-0.55, -3.348, STEP + 0.004)], (0, 1, 0), CARPET,
       (170, 135, 135), 1.1)
f.solid((-1.3, BACK, F), (1.3, -3.35, STEP))


def candle(x, y, z, tall=0.24):
    f.rod((x, y, z), (x, y, z + 0.015), 0.055, 'ar_brass', sides=8)
    f.rod((x, y, z + 0.015), (x, y, z + 0.09), 0.014, 'ar_brass', sides=6)
    f.rod((x, y, z + 0.09), (x, y, z + 0.11), 0.038, 'ar_brass', sides=8)
    f.rod((x, y, z + 0.11), (x, y, z + 0.11 + tall), 0.018, 'ar_white', sides=8)
    top = z + 0.11 + tall
    f.rod((x, y, top + 0.005), (x, y, top + 0.065), 0.014, 'ar_white', (255, 205, 105), sides=6, end_radius=0.001)


# The altar table with its cloth, the open Bible and two candles.
TOP = STEP + 0.93
for x in (-0.66, 0.60):
    for y in (-4.74, -4.30):
        f.box((x, y, STEP), (x + 0.06, y + 0.06, STEP + 0.89), DARKWOOD, PEW)
f.box((-0.72, -4.80, STEP + 0.89), (0.72, -4.20, TOP), 'ar_white')
f.face([(-0.72, -4.198, STEP + 0.45), (0.72, -4.198, STEP + 0.45), (0.72, -4.198, STEP + 0.89), (-0.72, -4.198, STEP + 0.89)], (0, 1, 0),
       'ar_white')
for x, n in ((-0.721, -1), (0.721, 1)):
    f.face([(x, -4.80, STEP + 0.55), (x, -4.198, STEP + 0.55), (x, -4.198, STEP + 0.89), (x, -4.80, STEP + 0.89)], (n, 0, 0), 'ar_white')
f.face([(-0.17, -4.195, STEP + 0.40), (0.17, -4.195, STEP + 0.40), (0.17, -4.195, TOP), (-0.17, -4.195, TOP)], (0, 1, 0), CARPET,
       (170, 120, 125), 0.8)
f.face([(-0.17, -4.80, TOP + 0.003), (0.17, -4.80, TOP + 0.003), (0.17, -4.195, TOP + 0.003), (-0.17, -4.195, TOP + 0.003)], (0, 0, 1),
       CARPET, (170, 120, 125), 0.8)
f.box((-0.20, -4.55, TOP + 0.003), (0.20, -4.28, TOP + 0.045), 'ar_leather', (70, 34, 30), skip='Z', fit=True)
f.face([(-0.19, -4.54, TOP + 0.047), (0.19, -4.54, TOP + 0.047), (0.19, -4.29, TOP + 0.047), (-0.19, -4.29, TOP + 0.047)], (0, 0, 1),
       'ar_page', uv=[(1, 1), (0, 1), (0, 0), (1, 0)])
for x in (-0.52, 0.52):
    candle(x, -4.45, TOP)
f.solid((-0.72, -4.80, STEP), (0.72, -4.20, TOP))
# Two tall candle stands.
for x in (-1.08, 1.10):
    f.rod((x, -4.55, STEP), (x, -4.55, STEP + 0.04), 0.14, 'ar_brass', sides=10)
    f.rod((x, -4.55, STEP + 0.04), (x, -4.55, STEP + 1.12), 0.022, 'ar_brass', sides=8)
    candle(x, -4.55, STEP + 1.12, 0.30)
    f.solid((x - 0.11, -4.66, STEP), (x + 0.11, -4.44, STEP + 1.1))
# The cross on the gable.
CROSS = (190, 155, 122)
f.box((MID - 0.07, BACK, 1.92), (MID + 0.07, BACK + 0.07, 3.62), DARKWOOD, CROSS, skip='y')
f.box((MID - 0.47, BACK, 3.02), (MID + 0.47, BACK + 0.075, 3.16), DARKWOOD, CROSS, skip='y')
# Hymn boards on both sides of the altar.
for x, texture in ((-1.08, 'ar_hymns'), (1.10, 'ar_record')):
    f.box((x - 0.25, BACK, 1.68), (x + 0.25, BACK + 0.035, 2.62), DARKWOOD, PEW, skip='y')
    f.face([(x - 0.22, BACK + 0.037, 1.71), (x + 0.22, BACK + 0.037, 1.71), (x + 0.22, BACK + 0.037, 2.59), (x - 0.22, BACK + 0.037, 2.59)],
           (0, 1, 0), texture, fit=True, light=1.05)
# The lectern: the pastor stands behind it, at -y.
LX, LY = -0.92, -3.66
f.box((LX - 0.24, LY - 0.18, STEP), (LX + 0.24, LY + 0.18, STEP + 0.07), DARKWOOD, PEW)
f.box((LX - 0.19, LY - 0.05, STEP + 0.07), (LX + 0.19, LY + 0.09, STEP + 1.04), DARKWOOD, PEW)
top = [(LX - 0.30, LY - 0.21, STEP + 1.05), (LX + 0.30, LY - 0.21, STEP + 1.05), (LX + 0.30, LY + 0.17, STEP + 1.19),
       (LX - 0.30, LY + 0.17, STEP + 1.19)]
f.face(top, (0, -0.35, 0.94), DARKWOOD, PEW)
f.face([(x, y, z - 0.035) for x, y, z in top], (0, 0.35, -0.94), DARKWOOD, (150, 120, 100))
for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
    mid = (np.array(top[a]) + top[b]) / 2 - np.mean(top, axis=0)
    f.face([top[a], top[b], (top[b][0], top[b][1], top[b][2] - 0.035), (top[a][0], top[a][1], top[a][2] - 0.035)],
           (mid[0], mid[1], 0), DARKWOOD, PEW)
f.face([(LX - 0.19, LY - 0.14, STEP + 1.081), (LX + 0.19, LY - 0.14, STEP + 1.081), (LX + 0.19, LY + 0.10, STEP + 1.17),
        (LX - 0.19, LY + 0.10, STEP + 1.17)], (0, -0.35, 0.94), 'ar_page', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
cy = LY + 0.092  # a small cross on the front
f.box((LX - 0.018, cy - 0.004, STEP + 0.52), (LX + 0.018, cy + 0.012, STEP + 0.86), 'ar_brass')
f.box((LX - 0.09, cy - 0.004, STEP + 0.72), (LX + 0.09, cy + 0.013, STEP + 0.755), 'ar_brass')
f.solid((LX - 0.24, LY - 0.18, STEP), (LX + 0.24, LY + 0.18, STEP + 1.1))

# The old reed organ against the gable, right of the altar. Its player sits with the back to the church.
OX, ORG = 2.14, (150, 112, 92)
x0, x1, y0 = OX - 0.66, OX + 0.66, BACK
f.box((x0, y0, F), (x1, y0 + 0.46, F + 0.72), DARKWOOD, ORG)                  # the lower case
for x in (x0, x1 - 0.07):
    f.box((x, y0 + 0.46, F + 0.60), (x + 0.07, y0 + 0.70, F + 0.82), DARKWOOD, ORG)  # the cheeks beside the keys
    f.box((x, y0 + 0.62, F), (x + 0.07, y0 + 0.69, F + 0.60), DARKWOOD, ORG)
f.box((x0 + 0.07, y0 + 0.46, F + 0.70), (x1 - 0.07, y0 + 0.68, F + 0.745), DARKWOOD, ORG)
f.face([(x0 + 0.09, y0 + 0.46, F + 0.747), (x1 - 0.09, y0 + 0.46, F + 0.747), (x1 - 0.09, y0 + 0.66, F + 0.747),
        (x0 + 0.09, y0 + 0.66, F + 0.747)], (0, 0, 1), 'ar_keys', uv=[(1, 0), (0, 0), (0, 1), (1, 1)])
f.box((x0, y0, F + 0.72), (x1, y0 + 0.34, F + 1.42), DARKWOOD, ORG)           # the upper case
f.face([(x0 + 0.12, y0 + 0.343, F + 0.92), (x1 - 0.12, y0 + 0.343, F + 0.92), (x1 - 0.12, y0 + 0.343, F + 1.34),
        (x0 + 0.12, y0 + 0.343, F + 1.34)], (0, 1, 0), 'ar_leather', (125, 92, 62), 0.5)    # the cloth behind the fretwork
for x in np.arange(x0 + 0.12, x1 - 0.1, 0.108):
    f.box((x, y0 + 0.34, F + 0.92), (x + 0.028, y0 + 0.36, F + 1.34), DARKWOOD, ORG, skip='y')
for x in np.arange(x0 + 0.18, x1 - 0.14, 0.137):
    f.rod((x, y0 + 0.34, F + 0.82), (x, y0 + 0.385, F + 0.82), 0.022, 'ar_white', sides=8)       # the stops
f.box((x0 - 0.04, y0, F + 1.42), (x1 + 0.04, y0 + 0.39, F + 1.48), DARKWOOD, (125, 92, 74))
f.box((OX - 0.30, y0 + 0.36, F + 0.88), (OX + 0.30, y0 + 0.385, F + 0.91), DARKWOOD, ORG)        # the music rest
f.face([(OX - 0.20, y0 + 0.39, F + 0.912), (OX + 0.20, y0 + 0.39, F + 0.912), (OX + 0.20, y0 + 0.362, F + 1.17),
        (OX - 0.20, y0 + 0.362, F + 1.17)], (0, 1, 0.1), 'ar_page', uv=[(1, 1), (0, 1), (0, 0), (1, 0)])
for x in (OX - 0.22, OX + 0.08):  # the two pedals
    f.face([(x, y0 + 0.66, F + 0.03), (x + 0.14, y0 + 0.66, F + 0.03), (x + 0.14, y0 + 0.47, F + 0.14), (x, y0 + 0.47, F + 0.14)],
           (0, 0.5, 0.87), CARPET, (150, 110, 110), 0.5)
for x in (x0 + 0.1, x1 - 0.1):
    candle(x, y0 + 0.2, F + 1.48, 0.14)
f.solid((x0, y0, F), (x1, y0 + 0.69, F + 1.48))
# The organ stool.
SY = BACK + 1.02
f.rod((OX, SY, F + 0.44), (OX, SY, F + 0.52), 0.17, 'ar_leather', (105, 40, 34), sides=14)
f.rod((OX, SY, F + 0.10), (OX, SY, F + 0.44), 0.035, DARKWOOD, ORG)
for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
    f.rod((OX, SY, F + 0.14), (OX + dx * 0.14, SY + dy * 0.14, F), 0.025, DARKWOOD, ORG, sides=6)
f.solid((OX - 0.17, SY - 0.17, F), (OX + 0.17, SY + 0.17, F + 0.52))

# Beside the entrance: a small stand with the guest book, on the left.
GX, GY = -1.45, 4.55
f.box((GX - 0.2, GY - 0.14, F), (GX + 0.2, GY + 0.14, F + 0.05), DARKWOOD, PEW)
f.box((GX - 0.05, GY - 0.05, F + 0.05), (GX + 0.05, GY + 0.05, F + 0.96), DARKWOOD, PEW)
f.box((GX - 0.28, GY - 0.20, F + 0.96), (GX + 0.28, GY + 0.20, F + 1.0), DARKWOOD, PEW)
f.face([(GX - 0.24, GY - 0.17, F + 1.003), (GX + 0.24, GY - 0.17, F + 1.003), (GX + 0.24, GY + 0.17, F + 1.003),
        (GX - 0.24, GY + 0.17, F + 1.003)], (0, 0, 1), 'ar_guest', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
f.rod((GX - 0.1, GY - 0.19, F + 1.01), (GX + 0.06, GY - 0.19, F + 1.01), 0.006, 'ar_brass', sides=5)
f.solid((GX - 0.28, GY - 0.2, F), (GX + 0.28, GY + 0.2, F + 1.0))
# On the right: a low case for the hymn books.
f.box((0.98, 4.56, F), (1.76, FRONT, F + 0.05), DARKWOOD, PEW)
for x in (0.98, 1.72):
    f.box((x, 4.56, F + 0.05), (x + 0.04, FRONT, F + 0.95), DARKWOOD, PEW)
for z in (0.46, 0.91):
    f.box((1.02, 4.56, F + z), (1.72, FRONT, F + z + 0.04), DARKWOOD, PEW)
for z in (0.05, 0.50):
    for x in np.arange(1.07, 1.66 if z < 0.3 else 1.45, 0.062):
        f.box((x, 4.62, F + z), (x + 0.052, 4.80, F + z + 0.23), BOOKS[0] if rng.random() < 0.7 else BOOKS[1], fit=True)
f.solid((0.98, 4.56, F), (1.76, FRONT, F + 0.95))
# The porch: the notice board, and pegs for coats.
f.box((PX1 - 0.035, 5.28, 1.10), (PX1, 6.56, 2.08), DARKWOOD, PEW, skip='X')
f.face([(PX1 - 0.037, 5.32, 1.14), (PX1 - 0.037, 6.52, 1.14), (PX1 - 0.037, 6.52, 2.04), (PX1 - 0.037, 5.32, 2.04)], (-1, 0, 0),
       'ar_news', fit=True, light=1.08)
f.box((PX0, 5.08, F + 1.62), (PX0 + 0.025, 5.9, F + 1.74), DARKWOOD, PEW, skip='x')
for y in (5.18, 5.38, 5.58, 5.78):
    f.rod((PX0 + 0.02, y, F + 1.68), (PX0 + 0.09, y, F + 1.71), 0.012, 'ar_brass', sides=6)

# The pastor's room: a desk at the east end, books, and papers. The pastor sits facing +x.
DY = -5.95
for y in (DY - 0.55, DY + 0.19):
    f.box((2.22, y, F), (XR - 0.02, y + 0.36, F + 0.72), DARKWOOD, PEW)
    for z in (0.12, 0.34, 0.56):  # drawer handles on the side of the person who sits
        f.box((2.195, y + 0.11, F + z), (2.22, y + 0.25, F + z + 0.025), 'ar_brass')
f.box((2.18, DY - 0.62, F + 0.72), (XR, DY + 0.62, F + 0.76), DARKWOOD, (185, 150, 122))
for x, y, turn in ((2.45, DY - 0.05, 0.1), (2.5, DY + 0.33, -0.25)):
    c, s = math.cos(turn), math.sin(turn)
    ring = [(x + c * a - s * b, y + s * a + c * b, F + 0.763) for a, b in ((-0.12, -0.15), (0.12, -0.15), (0.12, 0.15), (-0.12, 0.15))]
    f.face(ring, (0, 0, 1), 'ar_page', uv=[(0, 1), (0, 0), (1, 0), (1, 1)])
candle(2.7, DY - 0.45, F + 0.76, 0.16)
f.solid((2.18, DY - 0.62, F), (XR, DY + 0.62, F + 0.76))
# A telephone with a cord on the desk.
f.box((2.62, DY + 0.36, F + 0.76), (2.80, DY + 0.56, F + 0.82), 'cj_wood1', (42, 40, 40))
f.box((2.66, DY + 0.34, F + 0.835), (2.72, DY + 0.58, F + 0.87), 'cj_wood1', (30, 30, 30))
for y in (DY + 0.36, DY + 0.53):
    f.box((2.66, y, F + 0.82), (2.72, y + 0.03, F + 0.835), 'cj_wood1', (30, 30, 30))
# A rug between the desk and the door, and a small table with the coffee for after the service.
f.face([(-0.9, -6.45, F + 0.006), (1.35, -6.45, F + 0.006), (1.35, -5.3, F + 0.006), (-0.9, -5.3, F + 0.006)], (0, 0, 1), 'mp_motel_carpet1',
       (150, 160, 130), 1.1)
for x in (-2.81, -2.53):
    for y in (-6.75, -6.27):
        f.box((x, y, F), (x + 0.04, y + 0.04, F + 0.70), DARKWOOD, PEW)
f.box((-2.84, -6.78, F + 0.70), (-2.46, -6.20, F + 0.74), DARKWOOD, (185, 150, 122))
f.rod((-2.68, -6.62, F + 0.74), (-2.68, -6.62, F + 0.96), 0.075, 'ar_brass', (190, 190, 195), sides=10, end_radius=0.05)
f.rod((-2.62, -6.62, F + 0.88), (-2.52, -6.62, F + 0.96), 0.012, 'ar_brass', sides=5)
for x, y in ((-2.72, -6.40), (-2.58, -6.32), (-2.55, -6.46)):
    f.rod((x, y, F + 0.74), (x, y, F + 0.82), 0.032, 'ar_white', sides=8)
f.solid((-2.84, -6.78, F), (-2.46, -6.20, F + 0.74))
# A bookcase against the back wall.
f.box((-1.95, V0, F), (-0.75, V0 + 0.3, F + 0.06), DARKWOOD, PEW)
for x in (-1.95, -0.79):
    f.box((x, V0, F + 0.06), (x + 0.04, V0 + 0.3, F + 1.8), DARKWOOD, PEW)
f.face([(-1.91, V0 + 0.012, F), (-0.79, V0 + 0.012, F), (-0.79, V0 + 0.012, F + 1.8), (-1.91, V0 + 0.012, F + 1.8)], (0, 1, 0), DARKWOOD,
       (120, 92, 75))
for z in (0.46, 0.90, 1.34, 1.76):
    f.box((-1.91, V0, F + z), (-0.79, V0 + 0.3, F + z + 0.035), DARKWOOD, PEW)
for z in (0.06, 0.495, 0.935, 1.375):
    x = -1.90
    while x < -0.85:
        wide, tall = rng.uniform(0.025, 0.06), rng.uniform(0.24, 0.34)
        if rng.random() < 0.88:
            f.box((x, V0 + 0.05, F + z), (x + wide, V0 + 0.24, F + z + tall), BOOKS[rng.integers(len(BOOKS))], fit=True)
        x += wide + 0.004
f.solid((-1.95, V0, F), (-0.75, V0 + 0.3, F + 1.8))
furniture = p.make([f.part()], (0, 0, 0), f.collision, rows=B.rows, name='ar_chapel_things')

# Chairs of the game.
room = sets.Set(p, 'vestry', (0, 0, F), -90, 3)


def put(number, u, v, z=0.0, spin=0):
    thing = room.game(number, u, v, z, spin)
    room.solid_game(thing, u, v)
    return thing


put(1811, 1.82, DY + 0.02, spin=180)     # the pastor's chair. Its front, which is at the -x of the model, is to the desk.
put(1811, 0.3, -6.4, spin=196)            # a second chair by the south wall, for who comes to talk. It looks at the pastor.
room.mesh.make()

# Old photos of the chapel and of the county, taken from the game.
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'ChurchPalomino')


def photo(name, eye, target):
    """An old brown photo of the chapel as the game builds it, without the trees, which hide it."""
    saved = os.path.join(OUT, name + '.png')
    if not os.path.exists(saved):
        os.makedirs(OUT, exist_ok=True)
        things = [t for t in scene.around(2257, -52, 110) if t.parts and not any(k in t.name for k in ('tree', 'veg', 'bush', 'elm', 'pole', 'lamp'))]
        im = scene.picture(things, eye, target, (1024, 768), 50).resize((512, 384), Image.LANCZOS)
        ImageOps.colorize(ImageOps.grayscale(im), (45, 30, 18), (242, 226, 190)).save(saved)
    return Image.open(saved).convert('RGB')


sets.picture(p, (XR, -5.95, F), 180, image=photo('old_chapel', (2238, -28, 34), (2257, -52, 30)), name='ar_chapel_old', width=0.62,
             height=0.46, z=1.55, mount=0.03, seed=5)
sets.picture(p, (XL, 4.35, F), 0, image=photo('old_front', (2263, -30, 29), (2256.5, -49, 29.5)), name='ar_chapel_front', width=0.52,
             height=0.40, z=1.62, mount=0.03, seed=6)
sets.picture(p, (XL, -5.95, F), 0, image=pictures.state_map((1200, -1000), (2900, 500), (512, 450)), name='ar_chapel_map', width=0.8,
             height=0.7, z=1.6, seed=7)

# Bare bulbs on long cords from the tie beams.
sets.ceiling_lamps(p, (MID, 0.3, F), 270, 3.40 - F, rows=2, columns=2, spacing=(2.9, 3.4), style='bulb', seed=8)
cords = sets.Mesh(base)
for x in (MID - 1.45, MID + 1.45):
    for y in (-1.4, 2.0):
        cords.rod((x, y, 3.36), (x, y, 3.76), 0.008, 'cj_wood1', (50, 45, 40), sides=4)
        cords.rod((x, y, 3.04), (x, y, 3.18), 0.21, 'ar_white', (52, 86, 62), sides=12, caps=False, end_radius=0.045, inside=True)
cords.make()

# ---- the door of the pastor's room
door = p.door('panel', (VDOOR[1] + 0.03, -4.95, F), 180)

# ---------------------------------------------------------------------------------------------------- the zone and the people
def point(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z))


def heading(dx, dy):
    return round(math.degrees(math.atan2(-dx, dy))) % 360


def box(x0, y0, x1, y1, z0, z1):
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (*local(x0, y0, z0), *local(x1, y1, z1))


p.ini = '''[Indoor.ChurchPalomino]
Box=%s
Out1=%s
Out2=%s
NameText=Palomino Creek Chapel
Sky=4
Windows=1
''' % (box(XL, -6.9, XR, 6.9, -0.3, 6.0), box(XL, 5.02, -1.36, 6.9, -0.3, 2.9), box(1.38, 5.02, XR, 6.9, -0.3, 2.9))

# (model, place, direction it looks in, animation, what they do). PED, SEAT_idle holds the body half a metre behind the point.
ROW = PEWS[1]
PEOPLE = [(197, (1.55, ROW - 0.72), (0, -1), 'PED, SEAT_idle', F, 'an old woman who sits and thinks, second bench; all day'),
          (31, (1.35, 4.17), (0, 1), 'INT_SHOP, shop_shelf', F, 'puts the hymn books back; best 8 to 11 and after a service'),
          (68, (LX, LY - 0.46), (0, 1), 'GRAVEYARD, prst_loopa', STEP, 'the pastor at the lectern; 9 to 12 and 18 to 20')]
p.ini += '\n[Crowd.ChurchPalomino]\nCenter=%s\nRadius=45\n' % point(0, 0, 1.0) + ''.join(
    'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, m, point(x, y, z + 1.0), heading(*d), i + 1, anim)
    for i, (m, (x, y), d, anim, z, _) in enumerate(PEOPLE))
# Somebody who comes in from the street now and then: up the path, through the porch, down the aisle.
NODES = [(MID, 9.4), (MID, 7.4), (0.2, 5.9), (MID, 4.0), (MID, 0.9), (MID, -2.85), (-1.45, 4.0), (MID, 12.6), (MID, 14.6)]
LINKS = [(9, 8), (8, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (4, 7)]
SPOTS = [(6, (0, -1), 'stands before the altar'), (7, (0, 1), 'writes in the guest book'), (3, (1, 0), 'reads the notice board')]
EXITS = [(-16.0, 14.6), (4.0, 14.6)]   # behind the churchyard wall, out of sight of the room
p.ini += '''
[Shop.ChurchPalomino]
Center=%s
Radius=45
PickRadius=30
Max=1
Interval=40,120
Outside=9
Exit1=%s
Exit2=%s
%s
Links=%s
%s
''' % (point(0, 0, 1.0), *[point(x, y, 0.6) for x, y in EXITS],
       '\n'.join('Node%d=%s' % (i + 1, point(x, y, F + 1.0 if abs(y) < 7 else 0.6)) for i, (x, y) in enumerate(NODES)),
       ','.join('%d-%d' % q for q in LINKS), '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d, _) in enumerate(SPOTS)))

# ---------------------------------------------------------------------------------------------------- what must work
p.explain('window: sw_winshutr', 'what is left of this texture are the wooden shutters beside each window; the painted glass between them is cut out')
p.street = local(0.0, 10.0, -0.2)
p.opening((DOOR[0], P1, F), (DOOR[1], 7.0, DOOR_TOP))
p.opening((DOOR[0], -7.0, F), (DOOR[1], V0, DOOR_TOP))
p.opening((ARCH[0], FRONT, F), (ARCH[1], 5.0, ARCH_TOP))
p.opening((VDOOR[0], V1, F), (VDOOR[1], BACK, F + 2.07))
GOALS = {'in the porch': (0.3, 5.8), 'inside the nave': (0.0, 4.2), 'the aisle': (0.0, 0.5), 'before the altar': (0.0, -2.8),
         'at the lectern': (-0.3, -3.8), 'at the organ stool': (1.55, -3.75), 'at the guest book': (-1.45, 4.0),
         'the window side of the front': (-2.3, -3.0), 'the pastor room': (-0.3, -5.6), 'at the desk': (1.4, -5.95),
         'behind the back door': (0.0, -9.2)}
p.goals = {n: local(x, y, (STEP if n == 'at the lectern' else -0.4 if y < -8 else F) + 0.2) for n, (x, y) in GOALS.items()}
EYES = [local(x, y, F + 1.65) for x, y in ((0.3, 6.2), (0.0, 4.2), (0.0, 1.5), (0.0, -1.3), (0.0, -2.9), (-2.2, -3.1), (2.3, -2.9),
                                          (1.9, 4.1), (-2.0, 3.9), (-1.9, -5.6), (0.3, -6.0), (1.6, -5.7))]
STEREOS = {'the reed organ (quiet music, from its fretwork)': (OX, BACK + 0.3, F + 1.1)}


def look(eye, target, size=(800, 500), fov=80, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def plan_view(z, size, **kw):
    return scene.picture(p.things(), local(9.0, 2.0, 19.0), local(0.2, -0.2, 0.0), size, 42, cut=B.position[2] + z, **kw)


def grid(views, cell, columns, name):
    out = Image.new('RGB', (cell[0] * columns, cell[1] * ((len(views) + columns - 1) // columns)), (20, 20, 20))
    for i, v in enumerate(views):
        out.paste(v, (cell[0] * (i % columns), cell[1] * (i // columns)))
    path = os.path.join(p.save(), name)
    out.save(path + '.new.png')
    os.replace(path + '.new.png', path)


def progress():
    a = F + 2.0
    out = Image.new('RGB', (1600, 900), (20, 20, 20))
    out.paste(look((0.2, 4.4, 2.5), (0.0, -4.8, 1.9), (800, 450), 78), (0, 0))
    out.paste(look((-2.3, -3.0, a), (1.6, 4.0, 1.4), (800, 450), 82), (800, 0))
    out.paste(look((13.0, 14.0, 3.5), (0.0, 0.0, 3.0), (533, 450), 62), (0, 450))
    out.paste(plan_view(3.5, (533, 450)), (533, 450))
    out.paste(look((-1.9, -5.3, F + 1.8), (2.6, -6.4, 0.7), (534, 450), 90), (1066, 450))
    path = os.path.join(p.save(), 'progress.png')
    out.save(path + '.new.png')
    os.replace(path + '.new.png', path)


def sheet():
    a = F + 1.7
    outside = [((13.0, 14.0, 3.0), (0.0, 0.0, 3.0), 65), ((-13.0, -14.0, 3.0), (0.0, 0.0, 3.0), 65), ((0.3, 11.0, 1.4), (0.0, 5.0, 1.4), 60),
               ((0.3, -11.0, 1.4), (0.0, -5.0, 1.4), 60), ((-9.0, 1.0, 1.6), (0.0, -0.5, 1.8), 75), ((9.0, -1.0, 1.6), (0.0, 0.5, 1.8), 75),
               ((2.6, 8.8, 1.6), (-0.6, 5.5, 1.0), 75), ((-2.2, -9.0, 1.6), (0.6, -6.4, 0.9), 75)]
    inside = [((0.2, 4.5, a + 0.5), (0.0, -4.8, 2.0)), ((0.0, -3.0, a + 0.4), (0.0, 5.0, 1.9)), ((0.9, -1.9, a), (-1.0, -4.8, 1.0)),
              ((-0.6, -2.4, a), (2.3, -4.8, 0.8)), ((2.4, 3.9, a), (-2.0, -1.0, 0.8)), ((0.0, 0.0, a), (-3.0, 1.0, 2.0)),
              ((0.0, 3.0, a), (-1.9, 4.9, 0.9)), ((-0.4, 3.2, a), (2.0, 4.9, 0.9)), ((-0.6, 5.3, a), (1.3, 6.1, 1.4)),
              ((0.3, 4.6, a), (-0.2, 6.9, 1.0)), ((0.7, 6.3, a), (-1.0, 4.9, 1.2)), ((-1.9, -5.2, a), (2.6, -6.4, 0.7)),
              ((2.0, -5.2, a), (-2.4, -6.5, 0.8)), ((0.0, -5.3, a), (0.0, -8.0, 0.8)), ((0.0, 1.0, a), (0.0, -3.0, 5.6)),
              ((-1.8, -0.8, a), (3.0, 0.0, 1.9))]
    views = [look(e, t, fov=f_) for e, t, f_ in outside] + [look(e, t, fov=85) for e, t in inside]
    grid(views[:8], (800, 500), 2, 'views_outside.png')
    grid(views[8:16], (800, 500), 2, 'views1.png')
    grid(views[16:], (800, 500), 2, 'views2.png')
    top = lambda **kw: scene.picture(p.things(), local(0.0, -0.1, 24.0), local(0.0, 0.0, 0.0), (800, 1000), 48, cut=B.position[2] + 1.6, **kw)
    grid([top(), top(collision=True)], (800, 1000), 2, 'views_plan.png')


if __name__ == '__main__':
    for thing in p.things():     # txd fails when two threads unpack the same new texture
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])
    progress()
    if '--quick' not in sys.argv:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    print('\n'.join('%s: %s' % (n, point(*q)) for n, q in STEREOS.items()))
    print('people: ' + '; '.join('%s at %s heading %d' % (what, point(*at, z), heading(*d)) for _, at, d, _, z, what in PEOPLE))
    print('spots for guests: ' + '; '.join('%s at %s heading %d' % (what, point(*NODES[n - 1], F), heading(*d)) for n, d, what in SPOTS))
    print(p.save(), 'numbers used:', p.used, 'zone box from', box(XL, -6.9, XR, 6.9, -0.3, 6.0))
    sheet()
