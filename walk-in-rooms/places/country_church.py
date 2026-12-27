"""Angel Pine Parish Hall: the tiny wooden church (cuntw_weechurch_) at -2214, -2296 in Angel Pine, Whetstone.

A used, lived-in 1992 wooden church parish hall with whitewashed tongue-and-groove boards floor-to-gable,
an open pitched timber roof with exposed king-post trusses, three wrought-iron wheel chandeliers,
a cast-iron pot-bellied stove on a slate hearth with firewood and kettle, long trestle tables with a
quilting circle at work over a patchwork star quilt, a painted hymn number board, an out-of-tune upright
piano with sheet music and crooked tuning wrench, home-made cakes and pies under translucent mesh nets
beside a coffee urn, corkboards of children's crayon drawings, and eleven real plain-glass 6-over-6
windows letting in the Angel Pine forest light.

Both the recessed front double door (des_thfdoor -> pair of worn white leaves) and the west side door
(des_backdoor1 -> worn white leaf) open freely to both sides.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import scene
import sets
import txd
from place import Place

p = Place('CountryChurch', 'cuntw_weechurch_', (-2214, -2296), 102680, shared=True)
B = p.building


def local(*q):
    return np.asarray(p.world(q)).reshape(3)


# Frame of cuntw_weechurch_ (rotated 140 deg on the map):
# Outer main walls: x = -4.65 (west) to +4.64 (east), y = -8.01 (front/south) to +8.02 (back/north)
# Eave underside z = 2.87; exterior roof slopes up from z~3.15 at x=+-5.19 to peak z~5.50 at x=0.01
# Ground cs_landbit_50c is dead flat at rel +0.008 m under the entire building.
F = 0.08            # 7.2 cm above ground everywhere; cozy wooden threshold step
EAVE = 2.86         # interior wall plate / top of side walls
PEAK = 5.14         # interior ridge height, safely below outer roof peak (~5.50)
X0, X1 = -4.42, 4.41
Y0, Y1 = -7.56, 7.78
RIDGE_X = 0.0

# Exact painted door and window measurements from cuntw_weechurch_:
# Front double door (des_thfdoor): x = 0.508..2.508, y = -7.609, z = 0.008..2.102
DOOR_F_RAW = (0.508, 2.508, 2.102)
DOOR_F_MID = (DOOR_F_RAW[0] + DOOR_F_RAW[1]) / 2.0  # 1.508
# Two 0.95 m leaves hinged 1.916 m apart (gap = 1.6 cm between leaves -> zero clash)
DOOR_F_H1 = 0.550
DOOR_F_H2 = 2.466
DOOR_F_HOLE = (0.578, 2.438, F + 2.065)

# West side door (des_backdoor1): x = -4.445, y = -5.50..-4.50, z = 0.008..2.102
DOOR_S_RAW = (-5.500, -4.500, 2.102)
DOOR_S_MID = -5.000
DOOR_S_HOLE = (DOOR_S_MID - 0.445, DOOR_S_MID + 0.445, F + 2.065)

# Windows (des_whitewin1): all 1.00 m wide, sill 0.578 to head 2.102
SILL, HEAD = 0.578, 2.102
WEST_WINDOWS = ((-6.680, -5.680), (-1.266, -0.266), (-0.094, 0.906), (4.664, 5.664), (5.984, 6.977))
EAST_WINDOWS = ((-6.680, -5.680), (-5.500, -4.500), (-1.266, -0.266), (-0.094, 0.906), (4.805, 5.805), (5.984, 6.977))
WEST_GLASS, EAST_GLASS = -4.56, 4.55

# ---------------------------------------------------------------------------------------------------- fonts & textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


CREAM = (242, 236, 222)
WHITEWASH = (232, 227, 214)
INK = (36, 32, 28)
FOREST = (44, 68, 52)
BURGUNDY = (122, 46, 48)
NAVY = (44, 58, 86)
MUSTARD = (196, 152, 68)
WALNUT = (96, 68, 46)
OAK = (146, 108, 70)
IRON = (44, 44, 48)
BRASS = (194, 154, 72)
SLATE = (74, 78, 82)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK


# 1) Whitewashed horizontal wooden boards (used floor-to-gable, avoiding wainscot+plaster recipe)
def make_washboards():
    rng = np.random.RandomState(101)
    h, w = 256, 256
    arr = np.zeros((h, w, 3), dtype=float)
    arr[:, :] = (232, 226, 212)
    board_h = 32
    for row in range(h // board_h):
        y0, y1 = row * board_h, (row + 1) * board_h
        tint = rng.uniform(-7, 7)
        warm = rng.uniform(-3, 3)
        arr[y0:y1, :, 0] += tint + warm
        arr[y0:y1, :, 1] += tint
        arr[y0:y1, :, 2] += tint - warm * 0.8
        # soft horizontal brush & grain streaks
        for yy in range(y0, y1):
            arr[yy, :, :] += rng.uniform(-2.5, 2.5)
        # aged faint grey seam + subtle wood peek along tongue-and-groove shadow
        arr[y0:y0 + 2, :, :] -= (36, 34, 30)
        arr[y0 + 2:y0 + 4, :, :] -= (12, 12, 10)
        arr[y1 - 1:y1, :, :] += 8
        # occasional subtle butt joint
        if row % 2 == 0:
            jx = int(rng.randint(36, 220))
            arr[y0:y1, jx:jx + 2, :] -= 24
        # subtle warm wood grain knot
        if row in (1, 5):
            kx, ky = int(rng.randint(40, 210)), y0 + 16
            yy, xx = np.ogrid[y0:y1, 0:w]
            dist = ((xx - kx) / 14.0) ** 2 + ((yy - ky) / 5.0) ** 2
            knot = np.clip(1.0 - dist, 0, 1) * 18.0
            arr[y0:y1, :, 0] -= knot * 0.7
            arr[y0:y1, :, 1] -= knot * 1.0
            arr[y0:y1, :, 2] -= knot * 1.4
    arr += rng.normal(0, 3.0, (h, w, 1))
    return p.texture('cc_washboards', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 2) Worn wide pine floorboards (amber-brown aged church hall planks)
def make_pinefloor():
    rng = np.random.RandomState(102)
    h, w = 256, 256
    arr = np.zeros((h, w, 3), dtype=float)
    arr[:, :] = (146, 106, 68)
    plank_w = 32
    for col in range(w // plank_w):
        x0, x1 = col * plank_w, (col + 1) * plank_w
        tone = rng.uniform(-16, 14)
        arr[:, x0:x1, 0] += tone * 1.05
        arr[:, x0:x1, 1] += tone * 0.90
        arr[:, x0:x1, 2] += tone * 0.70
        # longitudinal wood grain
        xs = np.linspace(0, 1, plank_w)
        grain = np.sin(xs * 22 + rng.uniform(0, 6)) * 5.0 + np.sin(xs * 47 + rng.uniform(0, 6)) * 2.5
        arr[:, x0:x1, :] += grain[None, :, None]
        # dark board seam
        arr[:, x0:x0 + 2, :] -= 52
        # staggered end joint with tiny nail heads
        jy = int((col * 97 + 41) % (h - 24) + 12)
        arr[jy:jy + 2, x0:x1, :] -= 46
        for nx in (x0 + 7, x1 - 8):
            arr[jy + 5:jy + 8, nx:nx + 3, :] = (46, 36, 28)
            arr[jy - 6:jy - 3, nx:nx + 3, :] = (46, 36, 28)
    arr += rng.normal(0, 4.0, (h, w, 1))
    return p.texture('cc_pinefloor', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 3) Aged honey-brown pitched roof decking boards
def make_roofboards():
    rng = np.random.RandomState(103)
    h, w = 128, 128
    arr = np.zeros((h, w, 3), dtype=float)
    arr[:, :] = (168, 134, 96)
    for row in range(8):
        y0, y1 = row * 16, (row + 1) * 16
        arr[y0:y1, :, :] += rng.uniform(-12, 12)
        arr[y0:y0 + 1, :, :] -= 48
    arr += rng.normal(0, 4.0, (h, w, 1))
    return p.texture('cc_roofboards', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 4) Patchwork star/square quilt in progress (warm vintage cotton calico colors)
def make_quilt(name, seed, palette):
    rng = np.random.RandomState(seed)
    img = Image.new('RGB', (256, 256), CREAM)
    d = ImageDraw.Draw(img)
    cell = 32
    for gy in range(8):
        for gx in range(8):
            x0, y0 = gx * cell, gy * cell
            c1 = palette[(gx + gy) % len(palette)]
            c2 = CREAM if (gx + gy) % 2 == 0 else palette[(gx * 2 + gy + 1) % len(palette)]
            d.rectangle((x0, y0, x0 + cell, y0 + cell), fill=c1)
            # Half-square triangles / pinwheel diamond motif
            if (gx + gy) % 2 == 0:
                d.polygon([(x0, y0 + cell // 2), (x0 + cell // 2, y0), (x0 + cell, y0 + cell // 2), (x0 + cell // 2, y0 + cell)], fill=c2)
            else:
                d.rectangle((x0 + 8, y0 + 8, x0 + cell - 8, y0 + cell - 8), fill=c2)
            # tiny dotted hand-stitching lines
            for k in range(2, cell, 6):
                d.point((x0 + k, y0 + 2), fill=(246, 240, 224))
                d.point((x0 + 2, y0 + k), fill=(246, 240, 224))
    arr = np.asarray(img, float) + rng.normal(0, 5.5, (256, 256, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 5) Clean woven braided hall runner (forest green & cream stripes — never looks like dirt!)
def make_runner():
    img = Image.new('RGB', (128, 128), (62, 86, 68))
    d = ImageDraw.Draw(img)
    for y in range(0, 128, 16):
        col = (138, 62, 58) if (y // 16) % 2 == 0 else (216, 204, 178)
        d.rectangle((0, y + 5, 127, y + 9), fill=col)
    for x in (6, 12, 115, 121):
        d.rectangle((x, 0, x + 2, 127), fill=(224, 212, 186))
    arr = np.asarray(img, float) + np.random.RandomState(105).normal(0, 4.5, (128, 128, 1))
    return p.texture('cc_runner', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 6) White lace-trimmed cotton tablecloth
def make_tablecloth():
    img = Image.new('RGB', (128, 128), (242, 238, 228))
    d = ImageDraw.Draw(img)
    for x in range(0, 128, 16):
        d.line((x, 0, x, 127), fill=(228, 220, 208), width=1)
        d.line((0, x, 127, x), fill=(228, 220, 208), width=1)
    # subtle embroidered blue edge stripe
    d.rectangle((0, 0, 127, 4), fill=(116, 138, 164))
    d.rectangle((0, 123, 127, 127), fill=(116, 138, 164))
    return p.texture('cc_cloth', img, plain=True)


# 7) Translucent fine gauze / wire-mesh net texture for covering homemade cakes
def make_net_tex():
    img = Image.new('RGBA', (64, 64), (248, 246, 240, 38))
    d = ImageDraw.Draw(img)
    for i in range(0, 64, 4):
        d.line((i, 0, i, 63), fill=(242, 238, 228, 115), width=1)
        d.line((0, i, 63, i), fill=(242, 238, 228, 115), width=1)
    # thin steel wire rim on bottom edge
    d.rectangle((0, 60, 63, 63), fill=(168, 172, 178, 220))
    return p.texture('cc_cakenet', img, plain=True)


# 8) Dark slate hearth stone
def make_slate():
    rng = np.random.RandomState(106)
    img = Image.new('RGB', (128, 128), (74, 78, 82))
    d = ImageDraw.Draw(img)
    for y in range(0, 128, 32):
        for x in range(0, 128, 64):
            ox = 32 if (y // 32) % 2 else 0
            c = int(68 + rng.randint(-8, 10))
            d.rectangle((x + ox - 64 + 1, y + 1, x + ox - 1, y + 30), fill=(c, c + 3, c + 6))
            d.rectangle((x + ox + 1, y + 1, x + ox + 62, y + 30), fill=(c, c + 3, c + 6))
    arr = np.asarray(img, float) + rng.normal(0, 4.0, (128, 128, 1))
    return p.texture('cc_slate', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 9) Painted hymn number board
def make_hymn_board():
    img = Image.new('RGB', (256, 512), (34, 30, 28))
    d = ImageDraw.Draw(img)
    d.rectangle((6, 6, 249, 505), outline=(128, 92, 58), width=12)
    d.rectangle((18, 18, 237, 493), outline=(168, 128, 76), width=2)
    d.text((128, 60), 'HYMNS', font=font(36, 'georgiab'), fill=(238, 222, 178), anchor='mm')
    d.line((32, 92, 224, 92), fill=(196, 162, 92), width=3)
    rows = [
        ('OPENING', '142'),
        ('PSALM', ' 23'),
        ('OFFERING', ' 88'),
        ('CHORUS', '204'),
        ('CLOSING', '319'),
    ]
    for i, (label, num) in enumerate(rows):
        y = 148 + i * 70
        d.text((28, y), label, font=font(18, 'arialbd'), fill=(224, 214, 194), anchor='lm')
        # White slotted plastic number cards
        for k, ch in enumerate(num):
            cx = 162 + k * 24
            if ch != ' ':
                d.rectangle((cx - 10, y - 20, cx + 10, y + 20), fill=(242, 238, 226), outline=(80, 74, 68))
                d.text((cx, y), ch, font=font(24, 'arialbd'), fill=(24, 22, 20), anchor='mm')
    return p.texture('cc_hymns', img)


# 10) Children's crayon drawings corkboard
def make_drawings_board(name, variant=0):
    img = Image.new('RGB', (512, 256), (176, 134, 88))
    rng = np.random.RandomState(200 + variant)
    arr = np.asarray(img, float) + rng.normal(0, 8.0, (256, 512, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle((3, 3, 508, 252), outline=(92, 64, 40), width=8)
    d.text((256, 22), 'SUNDAY SCHOOL ART' if variant == 0 else 'ANGEL PINE KIDS', font=font(15, 'arialbd'), fill=(46, 32, 20), anchor='mm')

    def card(x0, y0, x1, y1, bg=(250, 246, 234)):
        d.rectangle((x0 + 2, y0 + 2, x1 + 2, y1 + 2), fill=(134, 98, 62))
        d.rectangle((x0, y0, x1, y1), fill=bg, outline=(196, 188, 174), width=1)
        # tiny piece of masking tape on top
        mx = (x0 + x1) // 2
        d.rectangle((mx - 14, y0 - 4, mx + 14, y0 + 6), fill=(238, 228, 182))

    # Drawing 1: Little white church with steeple & yellow sun
    card(26, 40, 166, 214)
    d.ellipse((128, 50, 156, 78), fill=(246, 208, 56))
    d.rectangle((28, 172, 164, 212), fill=(104, 176, 86))
    d.rectangle((64, 128, 126, 182), fill=(232, 224, 206), outline=(72, 62, 54), width=3)
    d.polygon([(56, 128), (95, 92), (134, 128)], fill=(176, 72, 58), outline=(72, 62, 54))
    d.rectangle((86, 62, 104, 96), fill=(232, 224, 206), outline=(72, 62, 54), width=2)
    d.line((95, 48, 95, 62), fill=(72, 62, 54), width=3)
    d.line((89, 54, 101, 54), fill=(72, 62, 54), width=3)
    d.rectangle((86, 150, 104, 182), fill=(138, 90, 52))
    d.text((95, 198), 'TIMMY, 6', font=font(12, 'arialbd'), fill=(58, 78, 148), anchor='mm')

    # Drawing 2: Rainbow over green pine trees
    card(186, 48, 326, 224)
    for r, col in ((56, (218, 66, 56)), (48, (238, 146, 48)), (40, (242, 214, 62)), (32, (86, 174, 82)), (24, (74, 128, 206))):
        d.arc((256 - r, 148 - r, 256 + r, 148 + r), 180, 360, fill=col, width=7)
    d.rectangle((188, 174, 324, 222), fill=(98, 168, 78))
    for tx in (212, 298):
        d.rectangle((tx - 4, 160, tx + 4, 182), fill=(116, 76, 46))
        d.polygon([(tx - 18, 166), (tx, 124), (tx + 18, 166)], fill=(48, 118, 56))
    d.text((256, 208), 'SARA, 7', font=font(12, 'arialbd'), fill=(168, 52, 86), anchor='mm')

    # Drawing 3: Stick family holding hands / flower garden
    card(346, 38, 486, 216)
    d.rectangle((348, 172, 484, 214), fill=(112, 182, 88))
    for fx, h, col in ((378, 108, (64, 108, 184)), (416, 116, (198, 68, 86)), (452, 134, (226, 152, 44))):
        d.ellipse((fx - 10, h - 10, fx + 10, h + 10), fill=(244, 214, 182), outline=INK, width=2)
        d.line((fx, h + 10, fx, 158), fill=col, width=4)
        d.line((fx - 12, h + 28, fx + 12, h + 28), fill=col, width=3)
        d.line((fx, 158, fx - 8, 178), fill=INK, width=3)
        d.line((fx, 158, fx + 8, 178), fill=INK, width=3)
    d.text((416, 198), 'MATT, 5', font=font(12, 'arialbd'), fill=(142, 72, 42), anchor='mm')
    return p.texture(name, img)


# 11) Exterior & interior signs
def make_sign(name, size, bg, lines, border=CREAM, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    for y, txt, tall, col in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(txt, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), txt, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, img)


def make_sheet_music():
    img = Image.new('RGB', (256, 128), (240, 232, 206))
    d = ImageDraw.Draw(img)
    d.line((128, 6, 128, 122), fill=(182, 168, 140), width=3)
    for page_x in (14, 142):
        d.text((page_x + 50, 16), 'HYMN 142' if page_x < 100 else 'ABIDE', font=font(12, 'georgiab'), fill=(48, 42, 34), anchor='mm')
        for sy in (30, 62, 94):
            for k in range(5):
                d.line((page_x, sy + k * 4, page_x + 98, sy + k * 4), fill=(72, 64, 54), width=1)
            for nx in range(page_x + 10, page_x + 92, 14):
                ny = sy + ((nx * 3) % 16)
                d.ellipse((nx - 3, ny - 2, nx + 3, ny + 2), fill=(36, 32, 28))
                d.line((nx + 3, ny, nx + 3, ny - 10), fill=(36, 32, 28), width=1)
    return p.texture('cc_music', img)


WASH_T = make_washboards()
FLOOR_T = make_pinefloor()
ROOF_T = make_roofboards()
QUILT_1 = make_quilt('cc_quilt1', 110, [BURGUNDY, NAVY, MUSTARD, (76, 118, 92)])
QUILT_2 = make_quilt('cc_quilt2', 111, [(64, 96, 126), (176, 118, 64), (132, 74, 86), (104, 134, 94)])
QUILT_3 = make_quilt('cc_quilt3', 112, [(142, 78, 56), (206, 168, 84), (72, 102, 84), (92, 74, 112)])
RUNNER_T = make_runner()
CLOTH_T = make_tablecloth()
NET_T = make_net_tex()
SLATE_T = make_slate()
HYMN_T = make_hymn_board()
DRAW_1 = make_drawings_board('cc_draw1', 0)
DRAW_2 = make_drawings_board('cc_draw2', 1)
MUSIC_T = make_sheet_music()

EXT_SIGN = make_sign('cc_extsign', (512, 128), FOREST, [
    (0.38, 'ANGEL PINE PARISH HALL', 0.34, CREAM),
    (0.73, 'Fellowship - Quilting - All Welcome', 0.18, (222, 208, 164)),
], border=CREAM, face='georgiab')
NOTICE_T = make_sign('cc_notice', (256, 256), (242, 236, 218), [
    (0.16, 'PARISH HALL', 0.14, FOREST),
    (0.34, 'Quilting Circle', 0.11, BURGUNDY),
    (0.49, 'Wed & Sat, 2 pm', 0.10, INK),
    (0.68, 'Bake Sale Coffee', 0.10, FOREST),
    (0.84, 'Ask Ruth inside', 0.10, INK),
], border=WALNUT, face='arialbd')
CAKE_SIGN = make_sign('cc_cakesign', (256, 128), CREAM, [
    (0.33, 'HOME-MADE CAKES', 0.22, BURGUNDY),
    (0.68, 'Donations for the Roof', 0.17, INK),
], border=FOREST, face='georgiab')
ORGAN_SIGN = make_sign('cc_organ', (256, 128), CREAM, [
    (0.34, 'ORGAN FUND', 0.26, NAVY),
    (0.70, '$14.35 / $4,000', 0.20, BURGUNDY),
], border=WALNUT, face='arialbd')

# ---------------------------------------------------------------------------------------------------- room shell & pitched roof
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def roof_z(x):
    """Interior pitched roof underside height at local x."""
    return PEAK - (PEAK - EAVE) * abs(x - RIDGE_X) / max(RIDGE_X - X0, X1 - RIDGE_X)


def wall_rect(axis, at, a0, a1, facing, holes=(), z_top=EAVE):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(z_top, z_top)]:
            z1 = min(g0, z_top)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, WASH_T, (248, 244, 236), tile=1.6)
            z = max(z, g1)
    # Dark-walnut skirting board and top wall-plate beam
    for z0, z1, col, thick in ((F, F + 0.11, WALNUT, 0.022), (EAVE - 0.09, EAVE, (132, 98, 66), 0.045)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, WOOD, col)


def solid_wall(axis, at, a0, a1, out, holes=(), z_top=EAVE):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(z_top, z_top)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.08 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Pine plank floor + doorway thresholds extended cleanly to outer wall planes
m.face([(X0, Y0, F), (X1, Y0, F), (X1, Y1, F), (X0, Y1, F)], (0, 0, 1), FLOOR_T, (255, 255, 255), tile=1.6)
m.face([(DOOR_F_RAW[0], -8.03, F), (DOOR_F_RAW[1], -8.03, F), (DOOR_F_RAW[1], Y0, F), (DOOR_F_RAW[0], Y0, F)],
       (0, 0, 1), FLOOR_T, (255, 255, 255), tile=1.6)
m.face([(-4.67, DOOR_S_RAW[0], F), (X0, DOOR_S_RAW[0], F), (X0, DOOR_S_RAW[1], F), (-4.67, DOOR_S_RAW[1], F)],
       (0, 0, 1), FLOOR_T, (255, 255, 255), tile=1.6)
m.solid((X0 - 0.25, -8.04, F - 0.14), (X1 + 0.25, Y1 + 0.25, F))

# Flat floor-to-eave walls with exact door & window holes
front_holes = [(DOOR_F_HOLE[0], DOOR_F_HOLE[1], F, DOOR_F_HOLE[2])]
west_holes = [(DOOR_S_HOLE[0], DOOR_S_HOLE[1], F, DOOR_S_HOLE[2])] + [(a, b, SILL, HEAD) for a, b in WEST_WINDOWS]
east_holes = [(a, b, SILL, HEAD) for a, b in EAST_WINDOWS]

wall_rect(1, Y0, X0, X1, 1, front_holes)
wall_rect(1, Y1, X0, X1, -1)
wall_rect(0, X0, Y0, Y1, 1, west_holes)
wall_rect(0, X1, Y0, Y1, -1, east_holes)

# Gable triangles (whitewashed boards all the way to the ridge!)
m.face([(X0, Y0, EAVE), (X1, Y0, EAVE), (RIDGE_X, Y0, PEAK)], (0, 1, 0), WASH_T, (246, 242, 234), tile=1.6)
m.face([(X1, Y1, EAVE), (X0, Y1, EAVE), (RIDGE_X, Y1, PEAK)], (0, -1, 0), WASH_T, (246, 242, 234), tile=1.6)

# Sloped interior timber plank roof deck
n_west = (PEAK - EAVE, 0, -(RIDGE_X - X0))
n_east = (-(PEAK - EAVE), 0, -(X1 - RIDGE_X))
m.face([(X0, Y0, EAVE), (RIDGE_X, Y0, PEAK), (RIDGE_X, Y1, PEAK), (X0, Y1, EAVE)], n_west, ROOF_T, (238, 224, 200), tile=1.8, light=0.78)
m.face([(RIDGE_X, Y0, PEAK), (X1, Y0, EAVE), (X1, Y1, EAVE), (RIDGE_X, Y1, PEAK)], n_east, ROOF_T, (238, 224, 200), tile=1.8, light=0.78)

# Ridge beam + purlins + 4 exposed dark-walnut king-post trusses!
m.box((RIDGE_X - 0.08, Y0, PEAK - 0.18), (RIDGE_X + 0.08, Y1, PEAK), WOOD, (124, 90, 58))
for frac in (0.36, 0.70):
    lz = EAVE + (PEAK - EAVE) * frac
    for px in (X0 + (RIDGE_X - X0) * frac, X1 - (X1 - RIDGE_X) * frac):
        m.box((px - 0.05, Y0, lz - 0.10), (px + 0.05, Y1, lz), WOOD, (132, 96, 64))

for ty in (-4.20, -1.20, 1.80, 4.80):
    # Horizontal tie beam at z=3.55? No, high collar tie at z=3.65 keeps tall airy church ceiling + clear chandelier hanging!
    m.box((X0, ty - 0.075, EAVE - 0.08), (X1, ty + 0.075, EAVE + 0.10), WOOD, (118, 86, 56))
    m.box((RIDGE_X - 0.065, ty - 0.065, EAVE + 0.10), (RIDGE_X + 0.065, ty + 0.065, PEAK - 0.10), WOOD, (118, 86, 56))
    m.rod((X0 + 0.02, ty, EAVE + 0.04), (RIDGE_X, ty, PEAK - 0.10), 0.075, WOOD, (118, 86, 56), sides=4)
    m.rod((X1 - 0.02, ty, EAVE + 0.04), (RIDGE_X, ty, PEAK - 0.10), 0.075, WOOD, (118, 86, 56), sides=4)
    # Angled king-post braces
    m.rod((RIDGE_X, ty, EAVE + 0.18), (X0 * 0.48, ty, (EAVE + PEAK) / 2 - 0.05), 0.048, WOOD, (118, 86, 56), sides=4)
    m.rod((RIDGE_X, ty, EAVE + 0.18), (X1 * 0.48, ty, (EAVE + PEAK) / 2 - 0.05), 0.048, WOOD, (118, 86, 56), sides=4)
    # Black iron strap bracket at center of truss
    m.box((RIDGE_X - 0.12, ty - 0.09, EAVE - 0.05), (RIDGE_X + 0.12, ty + 0.09, EAVE + 0.18), 'cj_black_metal', IRON)

solid_wall(1, Y0, X0, X1, -1, front_holes)
solid_wall(1, Y1, X0, X1, 1)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
m.solid((X0, Y0, PEAK), (X1, Y1, PEAK + 0.15))
m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
WHITE_TRIM = (238, 234, 224)


def build_window(a0, a1, pane_at, inner, facing_in):
    def box(u0, u1, w0, w1, deep=0.036, at=pane_at, col=WHITE_TRIM):
        frames.mesh.box((at - deep, u0, w0), (at + deep, u1, w1), WASH_T, col)

    # Outer sash frame + center meeting rail + thin 6-over-6 muntins matching des_whitewin1 outside
    box(a0, a1, SILL, SILL + 0.045)
    box(a0, a1, HEAD - 0.045, HEAD)
    box(a0, a0 + 0.045, SILL, HEAD)
    box(a1 - 0.045, a1, SILL, HEAD)
    mid_z = (SILL + HEAD) / 2.0
    box(a0, a1, mid_z - 0.022, mid_z + 0.022, deep=0.032)
    mid_u = (a0 + a1) / 2.0
    box(mid_u - 0.012, mid_u + 0.012, SILL + 0.04, HEAD - 0.04, deep=0.018)
    for fz in (SILL + (HEAD - SILL) * 0.25, SILL + (HEAD - SILL) * 0.75):
        box(a0 + 0.04, a1 - 0.04, fz - 0.010, fz + 0.010, deep=0.016)
    # Clear glass pane
    q = [(pane_at, a0, SILL), (pane_at, a1, SILL), (pane_at, a1, HEAD), (pane_at, a0, HEAD)]
    glass.mesh.face(q, (facing_in, 0, 0), 'a51_glass', (224, 232, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((pane_at - 0.02, a0, SILL), (pane_at + 0.02, a1, HEAD))
    # Interior white timber windowsill
    low_x, high_x = sorted((inner, inner + 0.065 * facing_in))
    frames.mesh.box((low_x, a0 - 0.05, SILL - 0.042), (high_x, a1 + 0.05, SILL + 0.004), WASH_T, WHITE_TRIM)
    # Window reveal casing lining the full wall thickness (inset 2 mm from raw cut edge so zero z-fighting)
    rx0, rx1 = sorted((inner + 0.005 * (-facing_in), pane_at))
    outer_end = -4.648 if facing_in > 0 else 4.638
    ox0, ox1 = sorted((outer_end, pane_at))
    frames.mesh.box((min(rx0, ox0), a0 - 0.01, SILL), (max(rx1, ox1), a0 + 0.01, HEAD), WASH_T, WHITE_TRIM)
    frames.mesh.box((min(rx0, ox0), a1 - 0.01, SILL), (max(rx1, ox1), a1 + 0.01, HEAD), WASH_T, WHITE_TRIM)
    frames.mesh.box((min(rx0, ox0), a0, HEAD - 0.01), (max(rx1, ox1), a1, HEAD + 0.01), WASH_T, WHITE_TRIM)
    frames.mesh.box((min(rx0, ox0), a0, SILL - 0.01), (max(rx1, ox1), a1, SILL + 0.01), WASH_T, WHITE_TRIM)


for a, b in WEST_WINDOWS:
    build_window(a, b, WEST_GLASS, X0, 1)
for a, b in EAST_WINDOWS:
    build_window(a, b, EAST_GLASS, X1, -1)

# Clean dark-trim jambs filling the exact gap around front double doors (0.508..2.508, clear opening 0.578..2.438)
DOOR_TRIM = (108, 102, 96)
frames.mesh.box((DOOR_F_RAW[0] - 0.005, -8.005, 0.0), (DOOR_F_HOLE[0], Y0 - 0.005, DOOR_F_RAW[2] + 0.015), WASH_T, DOOR_TRIM, solid=True)
frames.mesh.box((DOOR_F_HOLE[1], -8.005, 0.0), (DOOR_F_RAW[1] + 0.005, Y0 - 0.005, DOOR_F_RAW[2] + 0.015), WASH_T, DOOR_TRIM, solid=True)
frames.mesh.box((DOOR_F_RAW[0] - 0.005, -8.005, DOOR_F_HOLE[2]), (DOOR_F_RAW[1] + 0.005, Y0 - 0.005, DOOR_F_RAW[2] + 0.02), WASH_T, DOOR_TRIM, solid=True)
# Slate doorsill under front double doors (clean dark threshold instead of bare thin plank edge)
frames.mesh.box((DOOR_F_RAW[0] - 0.01, -8.03, 0.005), (DOOR_F_RAW[1] + 0.01, -7.60, F + 0.003), SLATE_T, (152, 156, 160), solid=True)

# Clean jamb trims around west side door (-5.50..-4.50, clear opening -5.445..-4.555)
frames.mesh.box((-4.648, DOOR_S_RAW[0] - 0.005, 0.0), (X0 - 0.005, DOOR_S_HOLE[0], DOOR_S_RAW[2] + 0.015), WASH_T, DOOR_TRIM, solid=True)
frames.mesh.box((-4.648, DOOR_S_HOLE[1], 0.0), (X0 - 0.005, DOOR_S_RAW[1] + 0.005, DOOR_S_RAW[2] + 0.015), WASH_T, DOOR_TRIM, solid=True)
frames.mesh.box((-4.648, DOOR_S_HOLE[0], DOOR_S_HOLE[2]), (X0 - 0.005, DOOR_S_HOLE[1], DOOR_S_RAW[2] + 0.02), WASH_T, DOOR_TRIM, solid=True)
frames.mesh.box((-4.665, DOOR_S_RAW[0] - 0.01, 0.005), (X0, DOOR_S_RAW[1] + 0.01, F + 0.003), SLATE_T, (152, 156, 160), solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# Swinging wooden panel doors (warm 4-panel timber fits a welcoming country parish hall)
front_door_l = p.door('panel', (DOOR_F_H1, -7.65, F), 0)
front_door_r = p.door('panel', (DOOR_F_H2, -7.65, F), 180)
side_door = p.door('panel', (-4.52, DOOR_S_MID - 0.475, F), 90)

# Exterior timber noticeboard mounted left of the front porch on the south wall
_sw, _sh, _sd = 1.90, 0.48, 0.04
_sv = np.array([
    [-_sw / 2, -_sd, 1.56], [_sw / 2, -_sd, 1.56], [_sw / 2, -_sd, 1.56 + _sh], [-_sw / 2, -_sd, 1.56 + _sh],
    [-_sw / 2, 0.005, 1.56], [_sw / 2, 0.005, 1.56], [_sw / 2, 0.005, 1.56 + _sh], [-_sw / 2, 0.005, 1.56 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, -1, 0], [0, -1, 0], [0, -1, 0], [0, -1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('cc_extsign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(WOOD, (*WALNUT, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (-2.42, -8.02, F))

# ---------------------------------------------------------------------------------------------------- cut cuntw_weechurch_
parts = []
ROOM = ((X0 - 0.02, Y0 - 0.02, 0.005), (X1 + 0.02, Y1 + 0.02, 5.20))
vis_holes = [
    ((DOOR_F_RAW[0], -8.04, 0.002), (DOOR_F_RAW[1], Y0 + 0.02, DOOR_F_RAW[2])),
    ((-4.68, DOOR_S_RAW[0], 0.002), (X0 + 0.02, DOOR_S_RAW[1], DOOR_S_RAW[2])),
]
vis_holes += [((-4.68, a, SILL), (X0 + 0.02, b, HEAD)) for a, b in WEST_WINDOWS]
vis_holes += [((X1 - 0.02, a, SILL), (4.68, b, HEAD)) for a, b in EAST_WINDOWS]

col_holes = [
    ((DOOR_F_RAW[0], -8.12, -0.05), (DOOR_F_RAW[1], Y0 + 0.02, DOOR_F_RAW[2] + 0.01)),
    ((-4.75, DOOR_S_RAW[0], -0.05), (X0 + 0.02, DOOR_S_RAW[1], DOOR_S_RAW[2] + 0.01)),
]
col_holes += [((-4.75, a, SILL), (X0 + 0.02, b, HEAD)) for a, b in WEST_WINDOWS]
col_holes += [((X1 - 0.02, a, SILL), (4.75, b, HEAD)) for a, b in EAST_WINDOWS]

for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Skip duplicate cut.frame on openings: frames.mesh already lines every window and door reveal cleanly.

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- furniture helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def make_chandelier(cx, cy, seed=0):
    """Simple wrought-iron wheel chandelier suspended cleanly between timber trusses."""
    s = sets.Set(p, 'iron chandelier %d' % seed, (cx, cy, F), 270, seed)
    cm = s.mesh
    ceil_h = PEAK - 0.16 - F
    ring_h = 2.66 - F   # hangs neatly below the 2.78 m tie beam height, high above headroom
    R = 0.62
    # Main vertical suspension chain/rod down from ridge beam
    cm.rod((0, 0, ceil_h - 0.06), (0, 0, ceil_h), 0.08, 'cj_black_metal', IRON, sides=8)
    cm.rod((0, 0, ring_h + 0.56), (0, 0, ceil_h - 0.06), 0.016, 'cj_black_metal', IRON, sides=6)
    cm.rod((0, 0, ring_h + 0.50), (0, 0, ring_h + 0.60), 0.055, 'cj_black_metal', IRON, sides=8)
    # 12-segment iron wheel hoop
    segs = 12
    for i in range(segs):
        a0 = 2 * math.pi * i / segs
        a1 = 2 * math.pi * (i + 1) / segs
        p0 = (R * math.cos(a0), R * math.sin(a0), ring_h)
        p1 = (R * math.cos(a1), R * math.sin(a1), ring_h)
        cm.rod(p0, p1, 0.022, 'cj_black_metal', IRON, sides=6)
    # 4 diagonal suspension rods meeting the hub
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        cm.rod((0, 0, ring_h + 0.54), (R * math.cos(a), R * math.sin(a), ring_h + 0.01), 0.011, 'cj_black_metal', IRON, sides=5)
    # 6 brass cups & warm frosted candle-style bulbs
    for i in range(6):
        a = i * math.pi / 3
        bx, by = R * math.cos(a), R * math.sin(a)
        cm.rod((bx, by, ring_h + 0.01), (bx, by, ring_h + 0.055), 0.048, 'ab_goldpipe', BRASS, sides=8, end_radius=0.062)
        cm.rod((bx, by, ring_h + 0.055), (bx, by, ring_h + 0.14), 0.018, WASH_T, CREAM, sides=6)
        cm.rod((bx, by, ring_h + 0.14), (bx, by, ring_h + 0.215), 0.036, WASH_T, (255, 240, 198), sides=8, end_radius=0.016)
    cm.make()


# Centered between king-post trusses (trusses sit at -4.20, -1.20, +1.80, +4.80)
make_chandelier(0.0, -2.70, seed=1)
make_chandelier(0.0, 0.30, seed=2)
make_chandelier(0.0, 3.30, seed=3)

# Two bracketed wrought-iron wall lanterns flanking the front double door inside
sets.wall_lamp(p, (0.08, Y0, F), 90, z=2.05, style='lantern', colour=(255, 224, 162), seed=4)
sets.wall_lamp(p, (2.94, Y0, F), 90, z=2.05, style='lantern', colour=(255, 224, 162), seed=5)

# ---------------------------------------------------------------------------------------------------- pot-bellied cast-iron stove
STOVE_X, STOVE_Y = 3.68, -2.90
st = sets.Set(p, 'pot-bellied stove', (STOVE_X, STOVE_Y, F), 180, 10)
sm = st.mesh
# Slate fireproof hearth pad (1.26 x 1.32 m, 3 cm thick)
sm.box((-0.66, -0.63, 0.0), (0.66, 0.63, 0.032), SLATE_T, (230, 232, 236), tile=0.7)
# Brass edge trim around hearth
sm.box((-0.67, -0.64, 0.0), (0.67, -0.62, 0.036), 'ab_goldpipe', BRASS)
sm.box((-0.67, 0.62, 0.0), (0.67, 0.64, 0.036), 'ab_goldpipe', BRASS)
sm.box((-0.67, -0.64, 0.0), (-0.65, 0.64, 0.036), 'ab_goldpipe', BRASS)
sm.box((0.65, -0.64, 0.0), (0.67, 0.64, 0.036), 'ab_goldpipe', BRASS)

# 4 curved iron legs lifting the stove base
for lx in (-0.20, 0.20):
    for ly in (-0.20, 0.20):
        sm.rod((lx, ly, 0.032), (lx * 0.72, ly * 0.72, 0.22), 0.032, 'cj_black_metal', IRON, sides=6)
# Ash tray base, rounded pot belly, collared upper drum & cast-iron flat top plate
sm.rod((0, 0, 0.20), (0, 0, 0.30), 0.27, 'cj_black_metal', (52, 52, 56), sides=12, end_radius=0.29)
sm.rod((0, 0, 0.30), (0, 0, 0.60), 0.28, 'cj_black_metal', IRON, sides=12, end_radius=0.35)
sm.rod((0, 0, 0.60), (0, 0, 0.90), 0.35, 'cj_black_metal', (48, 48, 52), sides=12, end_radius=0.25)
sm.rod((0, 0, 0.90), (0, 0, 1.18), 0.25, 'cj_black_metal', IRON, sides=12, end_radius=0.27)
sm.rod((0, 0, 1.18), (0, 0, 1.24), 0.29, 'cj_black_metal', (56, 56, 60), sides=12)
# Cast-iron firebox door facing room (-y in local facing 180 -> -x west!) with glowing grate & bars
sm.box((-0.14, -0.35, 0.44), (0.14, -0.26, 0.72), 'cj_black_metal', (62, 62, 66))
sm.box((-0.09, -0.356, 0.50), (0.09, -0.348, 0.64), WASH_T, (242, 118, 36), light=1.55)
for gx in (-0.04, 0.0, 0.04):
    sm.rod((gx, -0.362, 0.50), (gx, -0.362, 0.64), 0.006, 'cj_black_metal', IRON, sides=4)
sm.rod((0.10, -0.37, 0.56), (0.10, -0.37, 0.64), 0.012, 'ab_goldpipe', BRASS, sides=6)
# Enamel tea kettle warming right on top of the stove!
sm.rod((0.06, -0.04, 1.24), (0.06, -0.04, 1.38), 0.095, STEEL, (168, 72, 64), sides=10, end_radius=0.072)
sm.rod((0.06, -0.04, 1.38), (0.06, -0.04, 1.41), 0.032, 'cj_black_metal', IRON, sides=8)
sm.rod((0.06, -0.04, 1.41), (0.06, -0.04, 1.47), 0.008, 'cj_black_metal', IRON, sides=5)
# Matte black stovepipe rising straight up to interior roof deck collar (never pierces outside!)
pipe_top = roof_z(STOVE_X) - F - 0.04
sm.rod((0, 0.14, 1.24), (0, 0.14, pipe_top), 0.075, 'cj_black_metal', IRON, sides=10)
sm.rod((0, 0.14, pipe_top - 0.12), (0, 0.14, pipe_top + 0.02), 0.14, 'cj_black_metal', (58, 58, 62), sides=10)

# Stacked split firewood basket beside the stove (+x in local facing 180 -> south)
sm.box((0.36, -0.22, 0.032), (0.62, 0.34, 0.07), WOOD, WALNUT)
for rx in (0.37, 0.60):
    for ry in (-0.21, 0.32):
        sm.rod((rx, ry, 0.06), (rx, ry, 0.42), 0.012, 'cj_black_metal', IRON, sides=5)
for row_z in (0.12, 0.22, 0.32):
    for fy in (-0.12, 0.04, 0.20):
        sm.rod((0.38, fy, row_z), (0.60, fy + 0.02, row_z), 0.048, WOOD, (148, 108, 70), sides=7)
# Coal scuttle bucket on the other side
sm.rod((-0.44, -0.10, 0.032), (-0.44, -0.10, 0.32), 0.105, 'cj_black_metal', IRON, sides=10, end_radius=0.135)

sm.solid((-0.66, -0.63, 0), (0.66, 0.63, 1.26))
st.occupies((-0.66, -0.63, 0), (0.66, 0.63, 1.50))
sm.make()

# ---------------------------------------------------------------------------------------------------- quilting circle long table
QT_X, QT_Y = -1.30, -0.20
qt = sets.Set(p, 'quilting table', (QT_X, QT_Y, F), 270, 20)
qm = qt.mesh
# Long sturdy oak trestle table: 1.32 m wide (x=-0.66..0.66) x 3.80 m long (y=-1.90..1.90), height 0.74 m
qm.box((-0.66, -1.90, 0.70), (0.66, 1.90, 0.74), WOOD, (206, 174, 134))
qm.box((-0.58, -1.82, 0.64), (0.58, 1.82, 0.70), WOOD, OAK)
# Three pairs of trestle legs with stretcher bar
for ty in (-1.50, 0.0, 1.50):
    for tx in (-0.50, 0.50):
        qm.box((tx - 0.04, ty - 0.04, 0.0), (tx + 0.04, ty + 0.04, 0.66), WOOD, WALNUT)
    qm.box((-0.56, ty - 0.04, 0.18), (0.56, ty + 0.04, 0.24), WOOD, WALNUT)
qm.box((-0.035, -1.52, 0.18), (0.035, 1.52, 0.24), WOOD, WALNUT)

# Large colorful patchwork quilt draped across the table top with slight overhang on edges!
qm.box((-0.69, -1.48, 0.742), (0.69, 1.48, 0.758), QUILT_1, (255, 255, 255), tile=0.95)
qm.box((-0.71, -1.48, 0.56), (-0.68, 1.48, 0.754), QUILT_1, (242, 240, 236), tile=0.95)
qm.box((0.68, -1.48, 0.56), (0.71, 1.48, 0.754), QUILT_1, (242, 240, 236), tile=0.95)

# Raised wooden quilting hoop lying in front of west quilter + folded quilt scraps + wooden sewing box
ring_cx, ring_cy = -0.34, 0.02
for i in range(12):
    a0, a1 = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
    qm.rod((ring_cx + 0.22 * math.cos(a0), ring_cy + 0.22 * math.sin(a0), 0.772),
           (ring_cx + 0.22 * math.cos(a1), ring_cy + 0.22 * math.sin(a1), 0.772), 0.014, WOOD, (206, 174, 128), sides=5)
# Wooden sewing box & colorful thread spools
qm.box((0.18, 0.92, 0.758), (0.46, 1.24, 0.88), WOOD, (158, 110, 68))
qm.rod((0.32, 0.96, 0.88), (0.32, 1.20, 0.88), 0.012, WOOD, WALNUT, sides=6)
for sx, sy, col in ((0.16, -0.45, BURGUNDY), (0.24, -0.40, NAVY), (0.22, -0.52, MUSTARD), (0.30, -0.46, FOREST)):
    qm.rod((sx, sy, 0.758), (sx, sy, 0.806), 0.022, WASH_T, col, sides=8)
# Tomato pincushion
qm.rod((0.12, 0.36, 0.758), (0.12, 0.36, 0.802), 0.042, WASH_T, (192, 46, 46), sides=8)
# Folded extra cloth stacks at the south end of table
qm.box((-0.44, -1.78, 0.74), (-0.06, -1.54, 0.81), QUILT_2, (255, 255, 255), tile=0.5)
qm.box((0.08, -1.76, 0.74), (0.46, -1.54, 0.79), QUILT_3, (255, 255, 255), tile=0.5)
# Small porcelain teacup on coaster & second mug on east side
qm.rod((0.40, 0.05, 0.758), (0.40, 0.05, 0.768), 0.058, WOOD, WALNUT, sides=8)
qm.rod((-0.38, 1.68, 0.74), (-0.38, 1.68, 0.750), 0.058, WOOD, WALNUT, sides=8)

qm.solid((-0.66, -1.90, 0), (0.66, 1.90, 0.75))
qt.occupies((-0.66, -1.90, 0), (0.66, 1.90, 0.90))
qm.make()

sets.cup(p, (QT_X + 0.40, QT_Y + 0.05, F + 0.768), 270, (240, 236, 224), mug=True, seed=21)
sets.cup(p, (QT_X - 0.38, QT_Y + 1.68, F + 0.750), 90, (98, 128, 112), mug=True, seed=22)

# Six wooden dining chairs (1720 front is -y: facing=0 faces -y south, facing=90 faces +x east, facing=180 faces +y north, facing=270 faces -x west)
# Let's check exact facing convention of Set/prop: facing=90 -> local -y points +x (east)!
# Wait: in village_dillimore.py: prop(1720, cx, cy+0.72, 270) looked south (-y). Wait!
# Let's double check! SET.md: "facing=0 is +x, 90 is +y" means local -y points toward `facing`!
# Wait: let's verify in game/seats check right when we run country_church.py!
# West side chairs (x = QT_X - 0.96 -> face +x east = facing 0)
for cy in (-1.35, -0.20, 0.95):
    prop(1720, QT_X - 1.00, QT_Y + cy, 0)
# East side chairs (x = QT_X + 1.00 -> face -x west = facing 180)
for cy in (-1.35, -0.20, 0.95):
    prop(1720, QT_X + 1.00, QT_Y + cy, 180)

# ---------------------------------------------------------------------------------------------------- cake & coffee fellowship table
CK_X, CK_Y = 2.60, 2.75
ck = sets.Set(p, 'cake table', (CK_X, CK_Y, F), 180, 30)
cm = ck.mesh
# With facing=180: local -y points west (customer side), local +y points east (clerk side), local x goes south/north
# Long table: 3.00 m long (local x=-1.50..1.50) x 0.80 m wide (local y=-0.40..0.40)
cm.box((-1.50, -0.40, 0.71), (1.50, 0.40, 0.75), WOOD, (206, 174, 134))
for lx in (-1.38, 1.38):
    for ly in (-0.32, 0.32):
        cm.box((lx - 0.035, ly - 0.035, 0.0), (lx + 0.035, ly + 0.035, 0.71), WOOD, WALNUT)
# White cotton tablecloth overhanging edges
cm.box((-1.54, -0.44, 0.75), (1.54, 0.44, 0.768), CLOTH_T, (250, 248, 242), tile=0.7)
cm.box((-1.55, -0.45, 0.50), (1.55, -0.43, 0.76), CLOTH_T, (242, 238, 230), tile=0.7)
cm.box((-1.55, 0.43, 0.50), (1.55, 0.45, 0.76), CLOTH_T, (242, 238, 230), tile=0.7)
cm.box((-1.55, -0.45, 0.50), (-1.53, 0.45, 0.76), CLOTH_T, (242, 238, 230), tile=0.7)
cm.box((1.53, -0.45, 0.50), (1.55, 0.45, 0.76), CLOTH_T, (242, 238, 230), tile=0.7)

# Three home-made cakes & berry pie on raised plates!
cakes = [
    (-0.98, -0.02, 0.14, 0.11, (242, 232, 212), (212, 118, 132)),   # vanilla sponge with strawberry glaze
    (-0.42, 0.02, 0.135, 0.105, (98, 66, 44), (226, 194, 138)),    # chocolate devil's food with cream swirl
    (0.14, -0.02, 0.135, 0.075, (206, 154, 88), (138, 44, 52)),    # lattice cherry pie
]
for kx, ky, r, h, body, top in cakes:
    # Ceramic cake plate
    cm.rod((kx, ky, 0.768), (kx, ky, 0.785), r * 1.24, WASH_T, (242, 240, 232), sides=12)
    cm.rod((kx, ky, 0.785), (kx, ky, 0.785 + h), r, WASH_T, body, sides=12)
    cm.rod((kx, ky, 0.785 + h), (kx, ky, 0.800 + h), r * 0.90, WASH_T, top, sides=12)

# Vintage slim stainless coffee percolator urn + stacked plates & charity brass cash box
cm.rod((0.92, 0.06, 0.768), (0.92, 0.06, 0.83), 0.095, 'cj_black_metal', IRON, sides=10)
cm.rod((0.92, 0.06, 0.83), (0.92, 0.06, 1.12), 0.115, STEEL, (214, 218, 222), sides=12)
cm.rod((0.92, 0.06, 1.12), (0.92, 0.06, 1.18), 0.115, STEEL, (198, 202, 206), sides=12, end_radius=0.032)
cm.rod((0.92, 0.06, 1.18), (0.92, 0.06, 1.21), 0.018, 'cj_black_metal', IRON, sides=6)
cm.rod((0.92, -0.09, 0.89), (0.92, -0.15, 0.89), 0.014, 'ab_goldpipe', BRASS, sides=6)
# Stack of small porcelain dessert plates & folded cream napkins
for i in range(4):
    cm.rod((0.54, 0.12, 0.768 + i * 0.014), (0.54, 0.12, 0.780 + i * 0.014), 0.105, WASH_T, (244, 240, 232), sides=10)
cm.box((0.44, -0.10, 0.768), (0.64, 0.02, 0.81), WASH_T, (246, 242, 232))
# Donation cash box (instead of a till 2369!)
cm.box((1.16, -0.22, 0.768), (1.38, -0.06, 0.868), 'cj_black_metal', (56, 78, 62))
cm.box((1.24, -0.15, 0.868), (1.30, -0.13, 0.874), 'cj_black_metal', BRASS)
# Standing table card sign (bold & legible from the hall)
cm.box((0.40, -0.34, 0.768), (0.82, -0.315, 0.98), WOOD, WALNUT,
       faces={'y': dict(texture=CAKE_SIGN, colour=(255, 255, 255), fit=True)})

cm.solid((-1.54, -0.44, 0), (1.54, 0.44, 0.90))
ck.occupies((-1.54, -0.44, 0), (1.54, 0.44, 1.30))
cm.make()

# Translucent mesh gauze food-cover domes over the three homemade cakes!
net = sets.Set(p, 'cake nets', (CK_X, CK_Y, F), 180, 31)
nm = net.mesh
for kx, ky, r, h, _, _ in cakes:
    nr = r * 1.36
    # Bottom flared mesh wall + tapered dome crown
    nm.rod((kx, ky, 0.772), (kx, ky, 0.90), nr, NET_T, (255, 255, 255), sides=10, caps=False, end_radius=nr * 0.84, inside=True)
    nm.rod((kx, ky, 0.90), (kx, ky, 0.96), nr * 0.84, NET_T, (255, 255, 255), sides=10, caps=False, end_radius=0.04, inside=True)
    nm.face([(kx + 0.04 * math.cos(a), ky + 0.04 * math.sin(a), 0.96) for a in np.arange(10) * math.pi / 5],
            (0, 0, 1), NET_T, (255, 255, 255), fit=True)
nm.make(glass=True)

for k in range(3):
    sets.cup(p, (CK_X - 0.14, CK_Y - 1.24 + k * 0.11, F + 0.768), 180, (242, 238, 226), mug=True, seed=32 + k)

# ---------------------------------------------------------------------------------------------------- out-of-tune upright piano
PN_X, PN_Y = -1.65, Y1 - 0.04
pn = sets.Set(p, 'upright piano', (PN_X, PN_Y, F), 270, 40)
pm = pn.mesh
# Facing 270: local -y faces south (-y) into the hall!
# Dark walnut upright case: 1.52 m wide x 0.62 m deep x 1.28 m high
pm.box((-0.76, -0.30, 0.0), (0.76, 0.0, 1.28), WOOD, (86, 56, 38))          # upper body
pm.box((-0.76, -0.60, 0.64), (0.76, -0.30, 0.75), WOOD, (86, 56, 38))       # keybed projection
pm.box((-0.76, -0.60, 0.75), (-0.68, -0.30, 0.84), WOOD, (72, 46, 30))      # left cheek block
pm.box((0.68, -0.60, 0.75), (0.76, -0.30, 0.84), WOOD, (72, 46, 30))        # right cheek block
# Decorative front recessed panels & side legs
for px in (-0.42, 0.0, 0.42):
    pm.box((px - 0.18, -0.315, 0.88), (px + 0.18, -0.30, 1.18), WOOD, (112, 76, 48))
for lx in (-0.70, 0.62):
    pm.box((lx, -0.58, 0.0), (lx + 0.08, -0.46, 0.64), WOOD, (72, 46, 30))
# Cream ivory white keys + ebony black keys
pm.box((-0.66, -0.58, 0.75), (0.66, -0.35, 0.785), WASH_T, (248, 244, 228), light=1.18)
for i in range(18):
    bx = -0.60 + i * 0.070
    if i % 7 not in (2, 6):
        pm.box((bx - 0.014, -0.50, 0.785), (bx + 0.014, -0.35, 0.806), 'cj_black_metal', (26, 26, 28))
# Tiny brass candle sconces flanking the music desk
for cx in (-0.54, 0.54):
    pm.rod((cx, -0.32, 0.98), (cx, -0.40, 0.98), 0.010, 'ab_goldpipe', BRASS, sides=5)
    pm.rod((cx, -0.40, 0.98), (cx, -0.40, 1.01), 0.032, 'ab_goldpipe', BRASS, sides=8)
    pm.rod((cx, -0.40, 1.01), (cx, -0.40, 1.11), 0.012, WASH_T, CREAM, sides=6)
# Two brass foot pedals
for fx in (-0.11, 0.11):
    pm.box((fx - 0.025, -0.36, 0.04), (fx + 0.025, -0.29, 0.068), 'ab_goldpipe', BRASS)
# Angled music desk with open yellowed hymn sheet music
pm.box((-0.34, -0.34, 0.84), (0.34, -0.32, 1.07), WASH_T, (240, 232, 206),
       faces={'y': dict(texture=MUSIC_T, colour=(255, 255, 255), fit=True)})
# Story detail: slightly crooked steel tuning wrench left resting on top of the piano!
pm.rod((0.36, -0.18, 1.29), (0.58, -0.12, 1.29), 0.012, STEEL, (168, 172, 176), sides=6)
pm.rod((0.46, -0.24, 1.29), (0.49, -0.06, 1.29), 0.014, WOOD, WALNUT, sides=6)
# Matching upright wooden piano bench pulled out cleanly in front (clear of keys)
pm.box((-0.44, -1.10, 0.44), (0.44, -0.74, 0.48), WOOD, (92, 60, 40))
for bx in (-0.38, 0.34):
    for by in (-1.06, -0.80):
        pm.box((bx, by, 0.0), (bx + 0.045, by + 0.045, 0.44), WOOD, (72, 46, 30))

pm.solid((-0.76, -0.60, 0), (0.76, 0.0, 1.28))
pm.solid((-0.44, -1.10, 0), (0.44, -0.74, 0.48))
pn.occupies((-0.76, -1.15, 0), (0.76, 0.0, 1.35))
pm.make()

# ---------------------------------------------------------------------------------------------------- north gable: hymn board & cross
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'board ' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.024, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# Large hymn number board right at the center-east of the north wall (clearly visible from the door!)
hang(0.90, Y1, 1.88, 270, HYMN_T, 0.96, 1.44, 'hymns')

# Simple understated wooden cross centered above the hymn board, clear below the roof ridge
cr = sets.Set(p, 'wooden cross', (0.90, Y1, F), 270, 42)
cr.mesh.box((-0.06, -0.06, 2.74 - F), (0.06, 0.0, 3.86 - F), WOOD, (108, 76, 48))
cr.mesh.box((-0.38, -0.06, 3.44 - F), (0.38, 0.0, 3.55 - F), WOOD, (108, 76, 48))
cr.mesh.make()

# Children's crayon drawings corkboards (north-east wall & west solid wall section)
hang(3.05, Y1, 1.62, 270, DRAW_1, 1.68, 0.84, 'drawings1')
hang(X0, -2.90, 1.62, 0, DRAW_2, 1.68, 0.84, 'drawings2')
hang(X0, -7.08, 1.65, 0, NOTICE_T, 0.56, 0.56, 'notice', tilt=-1.5)

# ---------------------------------------------------------------------------------------------------- side walls: quilts, bookcase, welcome table
# Hanging display quilts on the big blank east wall behind the cake table (y=0.91..4.80)
for qy, tex, seed in ((1.90, QUILT_2, 50), (3.65, QUILT_3, 51)):
    qs = sets.Set(p, 'wall quilt %d' % seed, (X1, qy, F), 180, seed)
    qs.mesh.rod((-0.66, -0.06, 2.38 - F), (0.66, -0.06, 2.38 - F), 0.022, WOOD, WALNUT, sides=6)
    qs.mesh.box((-0.60, -0.05, 1.24 - F), (0.60, -0.03, 2.36 - F), tex, (255, 255, 255), tile=0.9)
    qs.mesh.make()

# Hymnal & fabric bookcase in north-west corner (real back/side panels, NO skip='y' -> zero one-sided faces!)
bk = sets.Set(p, 'hymnal bookcase', (-3.55, Y1, F), 270, 52)
bm = bk.mesh
bm.box((-0.68, -0.04, 0.0), (0.68, 0.0, 1.92), WOOD, (92, 62, 40))       # back panel
bm.box((-0.68, -0.34, 0.0), (-0.64, -0.04, 1.92), WOOD, (112, 78, 50))  # left side
bm.box((0.64, -0.34, 0.0), (0.68, -0.04, 1.92), WOOD, (112, 78, 50))    # right side
bm.box((-0.68, -0.34, 0.0), (0.68, -0.04, 0.06), WOOD, (108, 74, 48))   # plinth bottom
for sz in (0.12, 0.54, 0.96, 1.38, 1.88):
    bm.box((-0.64, -0.33, sz), (0.64, -0.04, sz + 0.035), WOOD, (132, 94, 62))
# Stacked hymnals & rolled fabric bolts
for i, col in enumerate((BURGUNDY, NAVY, FOREST, BURGUNDY, NAVY, (88, 62, 48))):
    bm.box((-0.56 + i * 0.14, -0.26, 0.575), (-0.45 + i * 0.14, -0.08, 0.80), WASH_T, col)
    bm.box((-0.44 + i * 0.14, -0.26, 0.995), (-0.33 + i * 0.14, -0.08, 1.22), WASH_T, col)
for i, tex in enumerate((QUILT_1, QUILT_2, QUILT_3)):
    bm.rod((-0.46 + i * 0.42, -0.20, 1.48), (-0.46 + i * 0.42, -0.20, 1.80), 0.08, tex, (255, 255, 255), sides=8)
bm.solid((-0.68, -0.34, 0), (0.68, 0.0, 1.92))
bk.occupies((-0.68, -0.34, 0), (0.68, 0.0, 1.95))
bm.make()

# Small Sunday-school / kids' craft table in the north-west bay (fills the hall gracefully!)
KT_X, KT_Y = -1.65, 4.45
kt = sets.Set(p, 'craft table', (KT_X, KT_Y, F), 270, 56)
km = kt.mesh
km.box((-0.82, -0.42, 0.68), (0.82, 0.42, 0.72), WOOD, (198, 168, 128))
for lx in (-0.74, 0.70):
    for ly in (-0.36, 0.32):
        km.box((lx, ly, 0.0), (lx + 0.045, ly + 0.045, 0.68), WOOD, WALNUT)
# Crayon drawings laid flat, coffee jar of coloured crayons & a folded quilt square
km.box((-0.62, -0.22, 0.72), (-0.28, 0.18, 0.728), WASH_T, (250, 246, 232))
km.box((-0.10, -0.28, 0.72), (0.28, 0.10, 0.728), DRAW_1, (255, 255, 255), fit=True)
km.rod((0.46, 0.08, 0.72), (0.46, 0.08, 0.84), 0.055, STEEL, (196, 204, 200), sides=8)
for dx, col in ((-0.02, BURGUNDY), (0.01, MUSTARD), (0.03, NAVY)):
    km.rod((0.46 + dx, 0.08, 0.84), (0.46 + dx * 1.6, 0.10, 0.90), 0.008, WASH_T, col, sides=5)
km.solid((-0.82, -0.42, 0), (0.82, 0.42, 0.72))
kt.occupies((-0.82, -0.42, 0), (0.82, 0.42, 0.95))
km.make()
prop(1720, KT_X - 0.36, KT_Y - 0.78, 90)
prop(1720, KT_X + 0.36, KT_Y + 0.78, 270)

# Stack of extra folded parish chairs neatly against the north-east wall under the drawings board
fc = sets.Set(p, 'folded chairs', (3.00, Y1, F), 270, 57)
for k in range(3):
    oy = -0.10 - k * 0.09
    fc.mesh.box((-0.24, oy - 0.025, 0.0), (0.24, oy + 0.025, 0.94), WOOD, (124, 92, 64))
    fc.mesh.box((-0.20, oy - 0.04, 0.44), (0.20, oy - 0.01, 0.48), WOOD, OAK)
fc.mesh.solid((-0.26, -0.36, 0), (0.26, 0.0, 0.96))
fc.occupies((-0.26, -0.36, 0), (0.26, 0.0, 1.0))
fc.mesh.make()

# Craft & fabric sideboard against west blank wall (y = +0.91..+4.66)
sb = sets.Set(p, 'craft sideboard', (X0, 2.75, F), 0, 53)
sbm = sb.mesh
sbm.box((-0.95, -0.46, 0.0), (0.95, 0.0, 0.84), WOOD, (196, 178, 148))
sbm.box((-0.98, -0.48, 0.84), (0.98, 0.0, 0.88), WOOD, OAK)
for dx in (-0.48, 0.48):
    sbm.box((dx - 0.36, -0.47, 0.12), (dx + 0.36, -0.45, 0.74), WASH_T, (226, 218, 202))
    sbm.rod((dx, -0.49, 0.44), (dx, -0.47, 0.44), 0.022, 'ab_goldpipe', BRASS, sides=6)
# Folded quilt bolt stacks & vintage wicker basket
sbm.box((-0.78, -0.38, 0.88), (-0.28, -0.10, 1.06), QUILT_2, (255, 255, 255), tile=0.5)
sbm.box((0.28, -0.36, 0.88), (0.76, -0.10, 1.04), QUILT_3, (255, 255, 255), tile=0.5)
sbm.rod((0.0, -0.24, 0.88), (0.0, -0.24, 1.08), 0.13, WOOD, (176, 134, 82), sides=10, end_radius=0.15)
sbm.solid((-0.98, -0.48, 0), (0.98, 0.0, 0.88))
sb.occupies((-0.98, -0.48, 0), (0.98, 0.0, 1.15))
sbm.make()

# Small welcome & tract table near south wall west of the front double door (clear of door swing!)
wt = sets.Set(p, 'welcome table', (-1.85, Y0, F), 90, 54)
wm = wt.mesh
wm.box((-0.68, -0.44, 0.70), (0.68, -0.02, 0.74), WOOD, (142, 102, 66))
for lx in (-0.62, 0.56):
    for ly in (-0.40, -0.08):
        wm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.70), WOOD, WALNUT)
# Stacked hymnals + "ORGAN FUND: $14.35 / $4,000" donation jar & card
wm.box((-0.48, -0.34, 0.74), (-0.24, -0.14, 0.90), WASH_T, BURGUNDY)
wm.box((-0.18, -0.34, 0.74), (0.06, -0.14, 0.86), WASH_T, NAVY)
wm.rod((0.36, -0.22, 0.74), (0.36, -0.22, 0.94), 0.075, STEEL, (196, 206, 204), sides=10)
wm.box((0.18, -0.36, 0.74), (0.54, -0.34, 0.92), WOOD, WALNUT,
       faces={'y': dict(texture=ORGAN_SIGN, colour=(255, 255, 255), fit=True)})
# Wooden coat rail with pegs & hanging jackets/scarf above welcome table
wm.box((-0.78, -0.06, 1.56), (0.78, 0.0, 1.68), WOOD, WALNUT)
for px in (-0.60, -0.30, 0.0, 0.30, 0.60):
    wm.rod((px, -0.12, 1.62), (px, -0.05, 1.62), 0.015, WOOD, OAK, sides=6)
# Muted wool jacket, cardigan & scarf hanging naturally on pegs
wm.box((-0.68, -0.14, 0.96), (-0.50, -0.04, 1.60), WASH_T, (64, 78, 66))   # olive/forest coat
wm.box((-0.09, -0.14, 1.06), (0.09, -0.05, 1.60), WASH_T, (118, 68, 66))   # burgundy cardigan
wm.box((0.26, -0.14, 1.12), (0.34, -0.06, 1.60), QUILT_2, (255, 255, 255), tile=0.3)  # patterned scarf
wm.solid((-0.68, -0.44, 0), (0.68, 0.0, 0.75))
wt.occupies((-0.68, -0.44, 0), (0.68, 0.0, 1.0))
wm.make()

# Clean woven forest-green & cream hall runners + cozy rug under quilting circle (never looks like dirt!)
mats = sets.Set(p, 'hall runners', (0, 0, 0), 270, 60)
mats.mesh.face([(DOOR_F_MID - 0.85, -7.42, F + 0.005), (DOOR_F_MID + 0.85, -7.42, F + 0.005),
                (DOOR_F_MID + 0.85, -6.32, F + 0.005), (DOOR_F_MID - 0.85, -6.32, F + 0.005)],
               (0, 0, 1), RUNNER_T, fit=True)
mats.mesh.face([(-4.34, DOOR_S_MID - 0.56, F + 0.005), (-3.44, DOOR_S_MID - 0.56, F + 0.005),
                (-3.44, DOOR_S_MID + 0.56, F + 0.005), (-4.34, DOOR_S_MID + 0.56, F + 0.005)],
               (0, 0, 1), RUNNER_T, fit=True)
mats.mesh.face([(QT_X - 1.50, QT_Y - 2.30, F + 0.004), (QT_X + 1.50, QT_Y - 2.30, F + 0.004),
                (QT_X + 1.50, QT_Y + 2.30, F + 0.004), (QT_X - 1.50, QT_Y + 2.30, F + 0.004)],
               (0, 0, 1), RUNNER_T, fit=True)
mats.mesh.make()

# Potted green church ferns / plants (game model 2253) flanking the far north corners & south-east corner
prop(2253, 3.85, 7.15, 0)
prop(2253, 3.85, -6.95, 90)

# ---------------------------------------------------------------------------------------------------- people (4 locals)
# Clerk: Ruth (196, older country woman) behind the bake-sale/coffee table
# Crowd: 2 quilters seated at the quilting circle (88, 129) + older man (158) seated at the piano bench
CLERK = (3.55, 2.75)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


# Customer path along wide open central aisle (Node 1 is outside on the porch, hidden exits far west/east around church)
NODES = [
    (DOOR_F_MID, -10.80),   # 1: front porch outside
    (DOOR_F_MID, -6.10),    # 2: inside front double doors
    (1.30, -3.20),          # 3: center-south aisle near stove
    (1.35, 2.75),           # 4: right in front of cake & coffee table (Pay)
    (1.05, 5.20),           # 5: looking at hymn board & piano
    (-2.90, -4.90),         # 6: near side door inside
]
LINKS = '1-2,2-3,3-4,4-5,2-6'
# Exits tucked right behind the solid front corner walls (invisible from front door AND side windows!)
EXITS = [(5.20, -10.80), (-3.20, -10.80)]
SPOTS = [(4, 90), (5, 0), (3, 90)]

box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, -0.4), *local(X1, Y1, PEAK + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.CountryChurch]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.CountryChurch]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=25,50
Clerk=196, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (box, ANGLE % 360, node(0.5, 0.0), *local(*CLERK, F + 1.0), turn(90),
       node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(270))

CROWD = [
    (88, (QT_X - 1.00, QT_Y - 0.20), 270, 'PED, SEAT_idle'),              # seated west quilter facing east (+x)
    (129, (QT_X + 1.15, QT_Y + 2.55), 270, 'COP_AMBIENT, Copbrowse_loop'), # admiring quilt table & kids' table
    (158, (PN_X, PN_Y - 1.65), 0, 'COP_AMBIENT, Coplook_loop'),           # reading hymn sheet music by the piano
]
p.ini += '\n[Crowd.CountryChurch]\nRadius=45\nCenter=%s\n' % node(0.5, 0.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_F_MID, -11.5, 0.4)
p.opening((DOOR_F_HOLE[0], -8.01, F), (DOOR_F_HOLE[1], Y0, DOOR_F_HOLE[2]), axis=1)
p.opening((-4.65, DOOR_S_HOLE[0], F), (X0, DOOR_S_HOLE[1], DOOR_S_HOLE[2]), axis=0)
for a, b in WEST_WINDOWS:
    p.opening((-4.65, a, SILL), (X0, b, HEAD), axis=0)
for a, b in EAST_WINDOWS:
    p.opening((X1, a, SILL), (4.64, b, HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (DOOR_F_MID, -5.80),
    'side door inside': (-3.15, DOOR_S_MID),
    'side door outside': (-6.20, DOOR_S_MID),
    'pot-bellied stove': (2.35, -2.90),
    'quilting circle east': (0.65, -0.20),
    'quilting circle west': (-3.20, -0.20),
    'cake table front': (1.35, 2.75),
    'behind cake table': CLERK,
    'piano front': (PN_X, PN_Y - 1.75),
    'hymn board view': (0.90, 5.40),
    'drawings west': (-3.50, -2.90),
    'drawings north': (3.05, 6.20),
    'welcome table': (-1.85, -6.30),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_F_MID, -6.0, 1.68), (-3.1, -5.0, 1.68), (1.3, -3.5, 1.68), (1.3, 0.2, 1.68),
    (1.3, 3.2, 1.68), (0.8, 5.5, 1.68), (-3.2, 0.0, 1.68), (-3.2, 4.5, 1.68),
    (3.4, 0.2, 1.68), (3.4, 4.8, 1.68),
)]


def look(eye, target, size=(1280, 800), fov=74, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((1.5, -20.5, 2.4), (1.5, -7.8, 2.0), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, 0.0, 19.5), (0.0, 0.05, 0.0), (1280, 800), 54, cut=B.position[2] + 2.75)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((1.50, -6.40, 1.72), (-0.45, 3.80, 1.48), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-2.85, 6.20, 1.72), (1.80, -2.50, 1.20), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    prog = Image.new('RGB', (1600, 900))
    for i, img in enumerate((front, above, inside_1, inside_2)):
        prog.paste(img.resize((800, 450), Image.Resampling.LANCZOS), (800 * (i % 2), 450 * (i // 2)))
    prog.save(os.path.join(folder, 'progress.png'))


if __name__ == '__main__':
    for thing in p.things():
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])
    if '--quick' not in sys.argv:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    folder = p.save()
    print(folder)
    pictures_out()
