"""Santa Maria Beach Patrol Post in veropolice_law2 (528, -1813, Los Santos).

A used, believable 1992 beach patrol pavilion with sea-green ceramic tiles from floor to ceiling, a sandy concrete
floor, painted coastal louvre windows (four flanking the angled glass bays plus the west dispatch pass-through window),
a radio dispatch desk facing the beach entrance, wall-mounted rescue boards and red lifeguard cans, a life ring buoy,
a first-aid treatment bench with medical cabinet and supply cart, a lost-property shelf crammed with beach gear, a
briefing table with a coastline map, a slowly turning ceiling fan, and patrol officers and lifeguards coming and going.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import life
import moving
import pictures
import scene
import sets
import txd
from place import Place

p = Place('BeachPoliceLS', 'veropolice_law2', (528, -1813), 101980, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of veropolice_law2 (aligned with world axes, center at 528.266, -1812.984, 7.688):
# Ground terrace (beach02_law2) is completely flat at local z = -2.1094 (highest vertex -2.106).
# Inner pavilion roof deck starts at z = +0.602; central booths (avenpol2) end at z = +0.586.
F, H = -2.05, 0.56                 # 5.6 cm above highest ground face; 2.61 m ceiling height
X0, X1 = -3.38, 3.42               # inner faces of west and east walls (6.80 m wide)
Y0, Y1 = -4.90, 4.90               # inner faces of south and north walls (9.80 m long)

# East main beach door centered in the east avenpol2 booth (y = -0.930..+0.938, x = +4.031)
# Clear opening 0.89 x 2.06 m so the 0.95 x 2.10 m shop_narrow door overlaps jambs by 3 cm (left/right) and 4 cm (top).
DOOR_E_W = 0.89
DOOR_E_Y0, DOOR_E_Y1 = -DOOR_E_W / 2, DOOR_E_W / 2
DOOR_E_H = F + 2.06                # +0.01 (2.06 m clear opening)

# Real louvre windows matching the exterior bays (avenpol1) and west service window (avenpol2)
WIN_SILL, WIN_HEAD = F + 0.90, F + 2.22            # -1.15 .. +0.17 (1.32 m tall)
SIDE_WINDOWS = ((-2.65, -1.45), (1.45, 2.65))      # both east and west flanking bays
WEST_DISP = (-0.80, 0.80, F + 0.80, F + 2.18)      # west service pass-through window (-1.25 .. +0.13)

EAST_OUT, WEST_OUT = 4.031, -3.953                 # outer faces of avenpol2 booths
EAST_GLASS, WEST_GLASS = 3.74, -3.70               # plane for flanking bay louvre windows

# ---------------------------------------------------------------------------------------------------- colours & textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


NAVY = (26, 52, 74)
SEA = (64, 126, 118)
SEA_DARK = (44, 92, 86)
CREAM = (242, 238, 224)
INK = (34, 38, 42)
RED = (196, 48, 40)
ORANGE = (232, 108, 36)
YELLOW = (236, 198, 52)
BLUE = (48, 104, 168)
WHITE = (238, 240, 236)
WOOD_COL = (206, 174, 126)
OAK_DARK = (118, 82, 52)
STEEL = sets.STEEL
DARK = sets.DARK


def make_sign(name, size, bg, texts, border=None, stripe=None, face='arialbd'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if stripe:
        sy, sh, scol = stripe
        d.rectangle((0, int(sy * h), w, int((sy + sh) * h)), fill=scol)
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=max(3, h // 32))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


# 1. Sea-green ceramic wall tiles (floor to ceiling, worn 1992 grout & subtle shade variation)
rng = np.random.RandomState(401)
tile = np.zeros((128, 128, 3), dtype=float)
tile[:, :] = (132, 176, 164)
for ry in range(4):
    for rx in range(4):
        y0, x0 = ry * 32, rx * 32
        dv = rng.uniform(-11, 11)
        dg = rng.uniform(-4, 5)
        tile[y0:y0 + 32, x0:x0 + 32, 0] += dv * 0.9
        tile[y0:y0 + 32, x0:x0 + 32, 1] += dv + dg
        tile[y0:y0 + 32, x0:x0 + 32, 2] += dv * 0.95
        # faint top highlight and bottom edge wear on each glazed tile
        tile[y0 + 2:y0 + 4, x0 + 2:x0 + 30] += 10
        tile[y0 + 28:y0 + 30, x0 + 2:x0 + 30] -= 10
for g in (0, 32, 64, 96):
    tile[g:g + 2, :] = (196, 198, 190)
    tile[:, g:g + 2] = (196, 198, 190)
tile += rng.normal(0, 3.5, (128, 128, 1))
TILE_T = p.texture('bp_tile', Image.fromarray(np.clip(tile, 0, 255).astype(np.uint8)), plain=True)

# 2. Sandy concrete floor (NOT checked — warm beach concrete with expansion seams & faint sand dust)
rng_f = np.random.RandomState(402)
conc = np.zeros((256, 256, 3), dtype=float)
conc[:, :] = (186, 178, 156)
yy, xx = np.mgrid[0:256, 0:256]
sand_drift = 10.0 * np.sin(xx / 34.0) * np.cos(yy / 41.0) + 6.0 * np.sin((xx + yy) / 23.0)
conc[:, :, 0] += sand_drift + 4
conc[:, :, 1] += sand_drift + 1
conc[:, :, 2] += sand_drift * 0.6 - 5
# subtle fine grit + darker salt spots
conc += rng_f.normal(0, 7.5, (256, 256, 1))
for g in (0, 128):
    conc[g:g + 2, :] -= 34
    conc[:, g:g + 2] -= 34
FLOOR_T = p.texture('bp_floor', Image.fromarray(np.clip(conc, 0, 255).astype(np.uint8)), plain=True)

# 3. Whitewashed painted coastal ceiling planks (NOT gun_ceiling1128)
rng_c = np.random.RandomState(403)
ceil_arr = np.zeros((128, 128, 3), dtype=float)
ceil_arr[:, :] = (232, 232, 224)
for x in range(0, 128, 16):
    ceil_arr[:, x:x + 16] += rng_c.uniform(-5, 5)
    ceil_arr[:, x:x + 1] -= 28
ceil_arr += rng_c.normal(0, 2.5, (128, 128, 1))
CEIL_T = p.texture('bp_ceil', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)

# 4. Sun-bleached coastal timber & desk oak
rng_w = np.random.RandomState(404)
wood_arr = np.zeros((128, 128, 3), dtype=float)
wood_arr[:, :] = (194, 158, 114)
for y in range(0, 128, 16):
    wood_arr[y:y + 16, :] += rng_w.uniform(-8, 8)
    wood_arr[y:y + 1, :] -= 24
wood_arr += rng_w.normal(0, 4, (128, 128, 1))
WOOD_T = p.texture('bp_wood', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# 5. Solid paintable noise base for coloured fittings & props
PAINT = p.texture('bp_paint', Image.fromarray(
    np.clip(np.random.RandomState(405).normal(238, 3, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)
), plain=True)

# 6. Ribbed rubber/coir beach doormat
mat = Image.new('RGB', (64, 64), (108, 90, 68))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(68, 56, 42))
m_arr = np.asarray(mat, float) + np.random.RandomState(406).normal(0, 8, (64, 64, 1))
MAT_T = p.texture('bp_mat', Image.fromarray(np.clip(m_arr, 0, 255).astype(np.uint8)), plain=True)

# 7. Exterior & interior enamel signs
make_sign('bp_ext_sign', (512, 128), NAVY,
          [(0.38, 'BEACH PATROL', .38, CREAM), (0.76, 'SANTA MARIA BEACH  -  POST 4', .17, (176, 224, 212))],
          border=CREAM, stripe=(0.58, 0.06, SEA), face='arialbd')
make_sign('bp_banner', (512, 128), NAVY,
          [(0.50, 'SANTA MARIA BEACH PATROL', .38, CREAM)],
          border=(148, 206, 194), stripe=(0.82, 0.12, SEA))
make_sign('bp_lost_hdr', (512, 128), SEA_DARK,
          [(0.50, 'LOST PROPERTY  -  HELD 30 DAYS', .32, CREAM)], border=CREAM)
make_sign('bp_hours', (256, 256), CREAM, [
    (0.18, 'POST #4', .20, NAVY),
    (0.38, 'HOURS', .14, SEA_DARK),
    (0.55, 'Daily  6 AM - 8 PM', .11, INK),
    (0.71, 'Radio Ch. 16 / 9', .10, BLUE),
    (0.86, 'Emergencies: 911', .10, RED),
], border=NAVY)
make_sign('bp_lost_note', (256, 256), (242, 232, 196), [
    (0.14, 'DESK LOG - NOTE', .12, NAVY),
    (0.32, 'FOUND: 1 left flipper,', .095, INK),
    (0.45, 'green. Owner left 1989?', .095, SEA_DARK),
    (0.66, 'SUNGLASSES IN BOX:', .095, INK),
    (0.80, '37 pairs. All black.', .10, RED),
], border=OAK_DARK)

# 8. Beach Warning Flag Chart
flags = Image.new('RGB', (256, 512), CREAM)
df = ImageDraw.Draw(flags)
df.rectangle((0, 0, 255, 76), fill=NAVY)
df.text((128, 28), 'WARNING FLAGS', font=font(24), fill=CREAM, anchor='mm')
df.text((128, 56), 'SURF CONDITIONS', font=font(13), fill=(176, 224, 212), anchor='mm')
flag_rows = [
    ((46, 158, 76), 'GREEN', 'Low Hazard - Calm'),
    ((236, 198, 44), 'YELLOW', 'Moderate surf'),
    ((204, 46, 40), 'RED', 'Strong currents'),
    ((180, 32, 32), 'DOUBLE RED', 'Water Closed'),
    ((128, 72, 156), 'PURPLE', 'Marine Life'),
]
for i, (fcol, title, desc) in enumerate(flag_rows):
    y = 104 + i * 78
    df.line((18, y + 8, 18, y + 58), fill=INK, width=4)
    if title == 'DOUBLE RED':
        df.polygon([(20, y + 8), (68, y + 20), (20, y + 32)], fill=fcol)
        df.polygon([(20, y + 34), (68, y + 46), (20, y + 58)], fill=fcol)
    else:
        df.polygon([(20, y + 10), (70, y + 28), (20, y + 48)], fill=fcol)
    df.text((84, y + 22), title, font=font(18), fill=NAVY, anchor='lm')
    df.text((84, y + 44), desc, font=font(13, 'arial'), fill=INK, anchor='lm')
    df.line((16, y + 70, 240, y + 70), fill=(208, 204, 192), width=1)
df.rectangle((3, 3, 252, 508), outline=NAVY, width=5)
FLAGS_T = p.texture('bp_flags', flags)

# 9. Tide Chart - August 1992
tide = Image.new('RGB', (512, 512), (238, 240, 232))
dt = ImageDraw.Draw(tide)
dt.rectangle((0, 0, 511, 86), fill=SEA_DARK)
dt.text((256, 32), 'TIDE & SURF TABLE', font=font(32), fill=CREAM, anchor='mm')
dt.text((256, 65), 'SANTA MARIA BEACH  -  AUG 1992', font=font(18), fill=(220, 236, 190), anchor='mm')
# simple sine wave graph
pts = []
for x in range(36, 476, 4):
    val = 202 - int(50 * math.sin((x - 36) / 69.0))
    pts.append((x, val))
dt.polygon([(36, 280)] + pts + [(476, 280)], fill=(168, 212, 208))
dt.line(pts, fill=NAVY, width=5)
dt.text((256, 118), 'High: 6:14 AM (5.2 ft)  |  7:02 PM (5.8 ft)', font=font(20), fill=NAVY, anchor='mm')
dt.text((256, 310), 'Low: 12:28 PM (0.6 ft)  |  Swell: 3-4 ft WSW', font=font(20), fill=SEA_DARK, anchor='mm')
rows = [('Water Temp', '67 F'), ('Wind', 'SW 9 kt'), ('UV / Visibility', 'High / 8 mi'), ('Sunset', '7:44 PM')]
for i, (k, v) in enumerate(rows):
    y = 352 + i * 35
    dt.text((48, y), k, font=font(21), fill=INK, anchor='lm')
    dt.text((464, y), v, font=font(21), fill=BLUE, anchor='rm')
dt.rectangle((4, 4, 507, 507), outline=NAVY, width=5)
TIDE_T = p.texture('bp_tides', tide)

# 10. First-Aid / CPR Poster
cpr = Image.new('RGB', (256, 256), (246, 246, 242))
dc = ImageDraw.Draw(cpr)
dc.rectangle((0, 0, 255, 50), fill=RED)
dc.text((128, 18), 'FIRST AID', font=font(22), fill=WHITE, anchor='mm')
dc.text((128, 38), 'RESCUE BREATHING', font=font(12), fill=WHITE, anchor='mm')
# Red cross emblem
dc.rectangle((112, 64, 144, 128), fill=RED)
dc.rectangle((96, 80, 160, 112), fill=RED)
for i, line in enumerate(['1. Check scene & airway', '2. Call Ch. 16 / 911', '3. 2 slow breaths', '4. 15 chest compressions', '5. Treat for shock']):
    dc.text((18, 148 + i * 21), line, font=font(14), fill=INK, anchor='lm')
dc.rectangle((3, 3, 252, 252), outline=RED, width=4)
CPR_T = p.texture('bp_cpr', cpr)

# 11. Round enamel wall clock (10:15)
clk = Image.new('RGB', (256, 256), (132, 176, 164))
dk = ImageDraw.Draw(clk)
dk.ellipse((8, 8, 248, 248), fill=CREAM, outline=NAVY, width=10)
for h in range(12):
    a = math.radians(h * 30 - 90)
    dk.line((128 + 88 * math.cos(a), 128 + 88 * math.sin(a),
             128 + 104 * math.cos(a), 128 + 104 * math.sin(a)), fill=NAVY, width=6 if h % 3 == 0 else 3)
# hands at 10:15
a_hr = math.radians((10 + 15 / 60) * 30 - 90)
a_mn = math.radians(15 * 6 - 90)
dk.line((128, 128, 128 + 56 * math.cos(a_hr), 128 + 56 * math.sin(a_hr)), fill=INK, width=9)
dk.line((128, 128, 128 + 82 * math.cos(a_mn), 128 + 82 * math.sin(a_mn)), fill=INK, width=6)
dk.ellipse((118, 118, 138, 138), fill=RED)
CLOCK_T = p.texture('bp_clock', clk)

# 12. Lifeguard rescue board texture (yellow with red center band & stencil)
brd = Image.new('RGB', (512, 128), (240, 198, 42))
dbr = ImageDraw.Draw(brd)
dbr.rectangle((0, 0, 511, 14), fill=RED)
dbr.rectangle((0, 114, 511, 127), fill=RED)
dbr.text((256, 64), 'LIFEGUARD  -  SMBP', font=font(38), fill=RED, anchor='mm')
BOARD_T = p.texture('bp_board', brd)

# 13. Small striped beach ball texture
bball = Image.new('RGB', (128, 128), WHITE)
db2 = ImageDraw.Draw(bball)
for i, col in enumerate((RED, WHITE, YELLOW, WHITE, BLUE, WHITE, (46, 174, 112), WHITE)):
    db2.rectangle((i * 16, 0, i * 16 + 15, 127), fill=col)
BBALL_T = p.texture('bp_ball', bball, plain=True)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    """Full-height sea-green ceramic tile wall from floor F to ceiling H (zero dado/wainscot!)."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                pt = lambda u, hh: (at, u, hh) if axis == 0 else (u, at, hh)
                m.face([pt(u0, z), pt(u1, z), pt(u1, g0), pt(u0, g0)], normal, TILE_T, (255, 255, 255), 0.72)
            z = max(z, g1)
    # Dark rubber cove baseboard (0.10 m) along the floor edge — typical tiled beach patrol post
    for u0, u1 in zip(cuts, cuts[1:]):
        if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < F + 0.06 < h[3] for h in holes):
            v0, v1 = sorted((at, at + 0.018 * facing))
            low, high = ((v0, u0, F), (v1, u1, F + 0.10)) if axis == 0 else ((u0, v0, F), (u1, v1, F + 0.10))
            m.box(low, high, PAINT, (58, 72, 72))


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.09 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.8)
# East front threshold extending seamlessly through the doorway out to the outer booth plane
flat(X1, DOOR_E_Y0, EAST_OUT + 0.02, DOOR_E_Y1, F, True, FLOOR_T, 1.8)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.15, light=1.18)
m.solid((X0 - 0.12, Y0 - 0.12, F - 0.14), (EAST_OUT + 0.02, Y1 + 0.12, F))

east_holes = [(DOOR_E_Y0, DOOR_E_Y1, F, DOOR_E_H)] + [(a, b, WIN_SILL, WIN_HEAD) for a, b in SIDE_WINDOWS]
west_holes = [(WEST_DISP[0], WEST_DISP[1], WEST_DISP[2], WEST_DISP[3])] + [(a, b, WIN_SILL, WIN_HEAD) for a, b in SIDE_WINDOWS]

wall(0, X1, Y0, Y1, -1, east_holes)
wall(0, X0, Y0, Y1, 1, west_holes)
wall(1, Y1, X0, X1, -1)
wall(1, Y0, X0, X1, 1)

solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(1, Y1, X0, X1, 1)
solid_wall(1, Y0, X0, X1, -1)

# Clean interior structural corner pilasters (breaks up long tiled runs subtly without dado/wainscot)
for sx, sy in ((X0 + 0.09, Y0 + 0.09), (X1 - 0.09, Y0 + 0.09), (X0 + 0.09, Y1 - 0.09), (X1 - 0.09, Y1 - 0.09)):
    m.box((sx - 0.09, sy - 0.09, F), (sx + 0.09, sy + 0.09, H), PAINT, (198, 206, 202))
m.make()

# ---------------------------------------------------------------------------------------------------- louvre windows & door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
W_FRAME = (224, 228, 222)     # weathered white coastal aluminium/timber frame
W_REVEAL = (118, 152, 144)    # tiled window reveal bridging wall thickness


def build_louvre_window(a0, a1, z0, z1, inner_x, outer_x, facing_in):
    """Real louvre/jalousie window spanning from inner_x to outer_x with angled slats and clear glass."""
    mid_x = (inner_x + outer_x) / 2
    lo_x, hi_x = sorted((inner_x - 0.04 * facing_in, outer_x + 0.02 * facing_in))
    # Deep painted reveals overlapping 4 cm past inner wall plane to seal all corner slits completely
    frames.mesh.box((lo_x, a0 - 0.05, z0 - 0.04), (hi_x, a0 + 0.02, z1 + 0.04), PAINT, W_REVEAL, solid=True)
    frames.mesh.box((lo_x, a1 - 0.02, z0 - 0.04), (hi_x, a1 + 0.05, z1 + 0.04), PAINT, W_REVEAL, solid=True)
    frames.mesh.box((lo_x, a0 - 0.02, z1 - 0.02), (hi_x, a1 + 0.02, z1 + 0.05), PAINT, W_REVEAL, solid=True)
    frames.mesh.box((lo_x, a0 - 0.02, z0 - 0.05), (hi_x, a1 + 0.02, z0 + 0.02), PAINT, (194, 204, 198), solid=True)
    # Interior overhanging sill ledge
    s0, s1 = sorted((inner_x - 0.02 * facing_in, inner_x + 0.08 * facing_in))
    frames.mesh.box((s0, a0 - 0.06, z0 - 0.045), (s1, a1 + 0.06, z0 + 0.015), PAINT, (218, 222, 214))

    # Crisp outer window frame & central mullion at mid_x
    fw = 0.04
    frames.mesh.box((mid_x - 0.04, a0, z0), (mid_x + 0.04, a1, z0 + fw), PAINT, W_FRAME)
    frames.mesh.box((mid_x - 0.04, a0, z1 - fw), (mid_x + 0.04, a1, z1), PAINT, W_FRAME)
    frames.mesh.box((mid_x - 0.04, a0, z0), (mid_x + 0.04, a0 + fw, z1), PAINT, W_FRAME)
    frames.mesh.box((mid_x - 0.04, a1 - fw, z0), (mid_x + 0.04, a1, z1), PAINT, W_FRAME)
    mid_y = (a0 + a1) / 2
    frames.mesh.box((mid_x - 0.035, mid_y - 0.022, z0 + fw), (mid_x + 0.035, mid_y + 0.022, z1 - fw), PAINT, W_FRAME)
    # Thin angled louvre slats spaced generously so light and view pass cleanly through!
    n_slats = 6
    for i in range(n_slats):
        sz = z0 + fw + (z1 - z0 - 2 * fw) * (i + 0.5) / n_slats
        for ya, yb in ((a0 + fw, mid_y - 0.022), (mid_y + 0.022, a1 - fw)):
            off = -0.022 * facing_in
            q = [(mid_x - off, ya, sz - 0.014), (mid_x - off, yb, sz - 0.014),
                 (mid_x + off, yb, sz + 0.014), (mid_x + off, ya, sz + 0.014)]
            frames.mesh.face(q, (facing_in, 0, 0), PAINT, W_FRAME, 0.5)
            frames.mesh.face(list(reversed(q)), (-facing_in, 0, 0), PAINT, W_FRAME, 0.5)
    # Small crank handle on bottom inner corner
    frames.mesh.rod((mid_x + 0.05 * facing_in, a0 + 0.07, z0 + 0.07),
                    (mid_x + 0.09 * facing_in, a0 + 0.07, z0 + 0.07), 0.016, STEEL, (186, 190, 194), sides=6)

    # Clear glass pane
    q = [(mid_x, a0 + fw, z0 + fw), (mid_x, a1 - fw, z0 + fw),
         (mid_x, a1 - fw, z1 - fw), (mid_x, a0 + fw, z1 - fw)]
    glass.mesh.face(q, (facing_in, 0, 0), 'a51_glass', (214, 228, 226),
                    uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((mid_x - 0.02, a0, z0), (mid_x + 0.02, a1, z1))


for a, b in SIDE_WINDOWS:
    build_louvre_window(a, b, WIN_SILL, WIN_HEAD, X1, EAST_GLASS + 0.16, -1)
    build_louvre_window(a, b, WIN_SILL, WIN_HEAD, X0, WEST_GLASS - 0.16, 1)
build_louvre_window(WEST_DISP[0], WEST_DISP[1], WEST_DISP[2], WEST_DISP[3], X0, WEST_OUT + 0.03, 1)

# Clean jamb reveals framing the East main door (inset from EAST_OUT and ±0.930 to avoid coplanar faces)
frames.mesh.box((X1 + 0.03, -0.90, F - 0.01), (EAST_OUT - 0.03, DOOR_E_Y0, DOOR_E_H + 0.05), PAINT, (124, 152, 146), solid=True)
frames.mesh.box((X1 + 0.03, DOOR_E_Y1, F - 0.01), (EAST_OUT - 0.03, 0.90, DOOR_E_H + 0.05), PAINT, (124, 152, 146), solid=True)
frames.mesh.box((X1 + 0.03, DOOR_E_Y0, DOOR_E_H + 0.01), (EAST_OUT - 0.03, DOOR_E_Y1, H + 0.01), PAINT, (124, 152, 146), solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# Main beach entrance door: slim glass aluminium shop_narrow (0.95 x 2.10 m) hinged at (3.90, -0.475, F)
east_door = p.door('shop_narrow', (3.90, -0.475, F), 90)

# Exterior navy enamel sign mounted on the east booth wall just above the front door
_sw, _sh, _sd = 1.66, 0.40, 0.03
_sv = np.array([
    [_sd, -_sw / 2, 2.14], [_sd, _sw / 2, 2.14], [_sd, _sw / 2, 2.14 + _sh], [_sd, -_sw / 2, 2.14 + _sh],
    [-0.005, -_sw / 2, 2.14], [-0.005, _sw / 2, 2.14], [-0.005, _sw / 2, 2.14 + _sh], [-0.005, -_sw / 2, 2.14 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 3, 7], [0, 7, 4],
                [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('bp_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*NAVY, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (EAST_OUT + 0.005, 0.0, F))

# ---------------------------------------------------------------------------------------------------- cut veropolice_law2
parts = []
vis_holes = [
    ((X1 - 0.02, DOOR_E_Y0, F - 0.02), (EAST_OUT + 0.06, DOOR_E_Y1, DOOR_E_H)),
    ((WEST_OUT - 0.06, WEST_DISP[0], WEST_DISP[2]), (X0 + 0.02, WEST_DISP[1], WEST_DISP[3])),
]
vis_holes += [((X1 - 0.02, a, WIN_SILL), (EAST_OUT + 0.06, b, WIN_HEAD)) for a, b in SIDE_WINDOWS]
vis_holes += [((WEST_OUT - 0.06, a, WIN_SILL), (X0 + 0.02, b, WIN_HEAD)) for a, b in SIDE_WINDOWS]

col_holes = [
    ((X1 - 0.04, DOOR_E_Y0, F - 0.06), (EAST_OUT + 0.12, DOOR_E_Y1, DOOR_E_H + 0.02)),
    ((WEST_OUT - 0.12, WEST_DISP[0], WEST_DISP[2]), (X0 + 0.04, WEST_DISP[1], WEST_DISP[3])),
]
col_holes += [((X1 - 0.04, a, WIN_SILL), (EAST_OUT + 0.12, b, WIN_HEAD)) for a, b in SIDE_WINDOWS]
col_holes += [((WEST_OUT - 0.12, a, WIN_SILL), (X0 + 0.04, b, WIN_HEAD)) for a, b in SIDE_WINDOWS]

ROOM = ((X0 - 0.02, Y0 - 0.02, F + 0.005), (X1 + 0.02, Y1 + 0.02, H + 0.02))
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
# Remove redundant cut.frame calls: frames.mesh already wraps every opening cleanly with sea-green painted reveals!
solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- helper
def prop(number, x, y, facing, z=F, collide=True, spin=0):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def prop_full_solid(number, x, y, facing, z=F):
    """Place a game prop with a solid box covering its exact full visual bounding box."""
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    wv = np.vstack([thing.world(q.v) for q in thing.parts])
    lv = B.local(wv)
    col_s = sets.Set(p, 'col %d' % number, (0, 0, 0), 270, number)
    col_s.mesh.solid(lv.min(0), lv.max(0))
    col_s.mesh.make()
    return thing


def rescue_board(mesh, cx, cy, cz, length=2.20, width=0.44, thickness=0.075, facing_y=-1):
    """Horizontal lifeguard rescue board mounted on wall brackets."""
    # tapered yellow board with beveled nose/tail blocks
    hw, hl = width / 2, length / 2
    mesh.box((cx - hl * 0.72, cy - thickness / 2, cz - hw), (cx + hl * 0.72, cy + thickness / 2, cz + hw),
             BOARD_T, (255, 255, 255), fit=True)
    # nose & tail rounded caps in lifeguard red
    for sx in (-1, 1):
        mesh.box((cx + sx * hl * 0.72, cy - thickness / 2, cz - hw * 0.80) if sx > 0
                 else (cx - hl * 0.90, cy - thickness / 2, cz - hw * 0.80),
                 (cx + hl * 0.90, cy + thickness / 2, cz + hw * 0.80) if sx > 0
                 else (cx - hl * 0.72, cy + thickness / 2, cz + hw * 0.80), PAINT, RED)
        mesh.box((cx + sx * hl * 0.90, cy - thickness / 2 + 0.005, cz - hw * 0.50) if sx > 0
                 else (cx - hl, cy - thickness / 2 + 0.005, cz - hw * 0.50),
                 (cx + hl, cy + thickness / 2 - 0.005, cz + hw * 0.50) if sx > 0
                 else (cx - hl * 0.90, cy + thickness / 2 - 0.005, cz + hw * 0.50), PAINT, YELLOW)
    # wall rack timber arms behind board
    for bx in (-hl * 0.48, hl * 0.48):
        y_wall = cy - facing_y * 0.14
        mesh.box((cx + bx - 0.035, min(cy, y_wall), cz - hw - 0.04),
                 (cx + bx + 0.035, max(cy, y_wall), cz - hw), WOOD_T, WOOD_COL)
        mesh.box((cx + bx - 0.035, y_wall - 0.02, cz - hw - 0.22),
                 (cx + bx + 0.035, y_wall + 0.02, cz - hw + 0.06), WOOD_T, WOOD_COL)


def rescue_can(mesh, cx, cy, cz):
    """Bright red/orange lifeguard Bay Can rescue torpedo hanging vertically on a brass wall peg."""
    # brass peg
    mesh.rod((cx, cy + 0.02, cz + 0.26), (cx, cy - 0.08, cz + 0.26), 0.015, STEEL, (198, 168, 84), sides=6)
    # molded red torpedo body
    mesh.rod((cx, cy - 0.06, cz - 0.34), (cx, cy - 0.06, cz + 0.24), 0.068, PAINT, RED, sides=8, end_radius=0.056)
    mesh.rod((cx, cy - 0.06, cz - 0.44), (cx, cy - 0.06, cz - 0.34), 0.032, PAINT, RED, sides=8, end_radius=0.068)
    # top/bottom black molded grip bands & nylon strap
    mesh.rod((cx, cy - 0.06, cz + 0.18), (cx, cy - 0.06, cz + 0.22), 0.072, PAINT, (36, 40, 44), sides=8)
    mesh.rod((cx, cy - 0.06, cz - 0.32), (cx, cy - 0.06, cz - 0.28), 0.072, PAINT, (36, 40, 44), sides=8)
    mesh.box((cx - 0.012, cy - 0.125, cz - 0.12), (cx + 0.012, cy - 0.105, cz + 0.18), PAINT, (34, 38, 42))
    mesh.rod((cx, cy - 0.08, cz + 0.24), (cx, cy - 0.08, cz + 0.32), 0.010, PAINT, WHITE, sides=6)


# ---------------------------------------------------------------------------------------------------- WEST: radio dispatch desk
# Desk centered at (-1.45, 0.0), facing +x (east, toward main beach door!).
# Behind the desk: x = -3.38 .. -1.83 (1.55 m clear!) for officer chair & easy walk-behind access.
DESK_X, DESK_Y = -1.45, 0.0
ds = sets.Set(p, 'radio desk', (DESK_X, DESK_Y, F), 270, 10)
dm = ds.mesh
# Oak top (0.76 m deep along x, 2.20 m long along y, 0.75 m high)
dm.box((-0.38, -1.10, 0.71), (0.38, 1.10, 0.75), WOOD_T, (226, 200, 162))
# Sea-slate steel front modesty panel & twin drawer pedestals
dm.box((0.28, -1.04, 0.14), (0.34, 1.04, 0.71), PAINT, NAVY)
dm.box((-0.35, -1.06, 0.0), (0.35, -0.58, 0.71), PAINT, (64, 84, 96))
dm.box((-0.35, 0.58, 0.0), (0.35, 1.06, 0.71), PAINT, (64, 84, 96))
# Drawer fronts & chrome pulls on officer side (-x)
for dy in (-0.82, 0.82):
    for dz in (0.14, 0.34, 0.54):
        dm.box((-0.365, dy - 0.21, dz), (-0.345, dy + 0.21, dz + 0.15), PAINT, (80, 104, 118))
        dm.box((-0.38, dy - 0.06, dz + 0.065), (-0.36, dy + 0.06, dz + 0.085), STEEL, (206, 210, 214))

# Dual-band Marine VHF Base Radio (north end of desk, facing officer at -x!)
dm.box((-0.18, 0.34, 0.75), (0.24, 0.88, 0.94), STEEL, (54, 58, 64))
dm.box((-0.195, 0.38, 0.84), (-0.18, 0.66, 0.91), PAINT, (42, 198, 118), light=1.4)    # glowing green freq display
for ky in (0.72, 0.80):
    dm.rod((-0.20, ky, 0.86), (-0.18, ky, 0.86), 0.022, STEEL, (192, 196, 200), sides=8)
dm.box((-0.195, 0.38, 0.77), (-0.18, 0.84, 0.82), PAINT, (34, 38, 42))               # speaker grille
# Tall whip antenna rising cleanly from back of radio
dm.rod((0.18, 0.80, 0.94), (0.18, 0.80, 1.48), 0.008, STEEL, (212, 216, 220), sides=6)
# Secondary scanner box stacked on left side
dm.box((-0.12, 0.38, 0.94), (0.20, 0.72, 1.05), STEEL, (68, 72, 78))
dm.box((-0.13, 0.42, 0.97), (-0.12, 0.56, 1.02), PAINT, (232, 152, 48), light=1.2)
# Black radio handset mic resting on desk beside radio
dm.box((-0.22, 0.16, 0.75), (-0.10, 0.25, 0.80), PAINT, (32, 34, 38))

# Open Patrol Logbook in center of desk
dm.box((-0.26, -0.34, 0.75), (0.04, 0.08, 0.768), PAINT, (238, 234, 218))
dm.box((-0.26, -0.35, 0.748), (0.04, 0.09, 0.754), PAINT, NAVY)
# Clipboard & pencil cup on south end
dm.box((-0.16, -0.82, 0.75), (0.16, -0.58, 0.765), WOOD_T, (186, 146, 98))
dm.box((-0.12, -0.78, 0.765), (0.12, -0.62, 0.772), PAINT, WHITE)
dm.rod((0.16, -0.92, 0.75), (0.16, -0.92, 0.85), 0.042, PAINT, SEA_DARK, sides=8)
for dx, dy in ((-0.015, 0.01), (0.015, -0.01), (0.0, 0.02)):
    dm.rod((0.16 + dx, -0.92 + dy, 0.82), (0.17 + dx, -0.91 + dy, 0.93), 0.006, PAINT, YELLOW, sides=5)
# Binoculars on corner facing beach
dm.rod((0.18, -0.36, 0.78), (0.28, -0.36, 0.78), 0.028, PAINT, (38, 42, 46), sides=8)
dm.rod((0.18, -0.29, 0.78), (0.28, -0.29, 0.78), 0.028, PAINT, (38, 42, 46), sides=8)
# Articulated desk lamp on south-east corner
dm.rod((0.20, -0.60, 0.75), (0.20, -0.60, 0.775), 0.08, STEEL, SEA_DARK, sides=8)
dm.rod((0.20, -0.60, 0.775), (0.10, -0.52, 1.06), 0.012, STEEL, (180, 184, 188), sides=6)
dm.rod((0.10, -0.52, 1.06), (-0.04, -0.44, 1.02), 0.065, PAINT, SEA_DARK, sides=8, end_radius=0.042)

dm.solid((-0.38, -1.10, 0), (0.38, 1.10, 0.75))
ds.occupies((-0.38, -1.10, 0), (0.38, 1.10, 1.10))
dm.make()

sets.telephone(p, (DESK_X + 0.06, DESK_Y + 0.14, F + 0.75), 180, (44, 48, 52), seed=11)
sets.cup(p, (DESK_X - 0.14, DESK_Y - 0.44, F + 0.75), 40, (68, 128, 152), mug=True, seed=12)

# Police office chair behind the desk (2356 front is +y -> facing 180 puts front at +x toward desk!)
prop(2356, DESK_X - 0.80, DESK_Y - 0.08, 180)

# West pass-through dispatch ledge (flush under the west service window, keeping walk-behind aisle wide open!)
wledge = sets.Set(p, 'west ledge', (X0, 0.0, F), 270, 14)
wledge.mesh.box((0.0, -0.84, 0.76), (0.09, 0.84, 0.81), WOOD_T, (226, 204, 168))
wledge.mesh.solid((0.0, -0.84, 0.76), (0.09, 0.84, 0.81))
wledge.mesh.make()

# Two police filing cabinets on west pier (clear of NW window y=+1.45..+2.65!)
# s.game grounds to z automatically, so pass z=F!
prop(2610, X0 + 0.36, 3.55, 0, z=F)
prop(2609, X0 + 0.36, 4.25, 0, z=F)
# Water cooler on west pier (clear of SW window y=-2.65..-1.45!)
prop(1808, X0 + 0.32, -3.35, 0, z=F)
# Wastebin beside the radio desk
prop(2613, DESK_X - 0.15, -1.32, 0, collide=False)

# ---------------------------------------------------------------------------------------------------- NORTH WALL: rescue boards & lifeguard cans
north = sets.Set(p, 'rescue wall', (0.0, Y1, F), 270, 20)
nm = north.mesh
# Two long horizontal yellow/red lifeguard rescue boards on timber wall racks!
rescue_board(nm, -0.35, -0.18, 1.18, length=2.45, width=0.44, facing_y=-1)
rescue_board(nm, -0.10, -0.18, 1.72, length=2.30, width=0.42, facing_y=-1)
# Three bright red/orange lifeguard Bay Cans hanging on brass pegs on the NW side of the north wall
rescue_can(nm, -2.18, -0.02, 1.38)
rescue_can(nm, -2.56, -0.02, 1.38)
# Classic white-and-red life ring buoy hanging on the NE side of the north wall
_bx, _by, _bz, _r = 1.68, -0.08, 1.56, 0.31
for i in range(12):
    a0 = math.radians(i * 30)
    a1 = math.radians((i + 1) * 30)
    col = RED if (i // 2) % 2 == 0 else WHITE
    nm.rod((_bx + _r * math.cos(a0), _by, _bz + _r * math.sin(a0)),
           (_bx + _r * math.cos(a1), _by, _bz + _r * math.sin(a1)),
           0.072, PAINT, col, sides=6)
# Slatted coastal cypress Gear Bench underneath the rescue boards (x = -1.65..+1.35)
nm.box((-1.52, -0.50, 0.42), (1.32, -0.06, 0.47), WOOD_T, WOOD_COL)
for lx in (-1.40, -0.10, 1.20):
    nm.box((lx - 0.04, -0.46, 0.0), (lx + 0.04, -0.10, 0.42), STEEL, (54, 64, 70))
# Red waterproof rescue crate & orange/yellow swim fins tucked under/on the gear bench
nm.box((-1.26, -0.44, 0.0), (-0.72, -0.10, 0.30), PAINT, RED)
nm.box((-1.28, -0.45, 0.28), (-0.70, -0.09, 0.32), PAINT, (158, 34, 28))
nm.box((0.18, -0.42, 0.47), (0.36, -0.16, 0.50), PAINT, (36, 98, 178))       # swim fin 1
nm.box((0.40, -0.40, 0.47), (0.58, -0.14, 0.50), PAINT, (36, 98, 178))       # swim fin 2
# White/red megaphone resting on the gear bench
nm.rod((0.86, -0.28, 0.54), (1.16, -0.28, 0.58), 0.032, PAINT, WHITE, sides=8, end_radius=0.095)
nm.box((0.86, -0.30, 0.47), (0.91, -0.26, 0.54), PAINT, RED)
# Solid covers full bench, red crate, and wall-mounted rescue boards/cans
nm.solid((-1.54, -0.52, 0), (1.34, 0, 0.58))
nm.solid((-1.58, -0.26, 0.90), (1.35, 0, 1.98))
north.occupies((-1.54, -0.52, 0), (1.34, 0, 2.05))
nm.make()

# Vertical GTA SA rescue/surfboards leaning cleanly in the NE corner rack (s.game grounds to z=F!)
prop(2404, 2.75, Y1 - 0.28, 270, z=F)
prop(2405, 2.12, Y1 - 0.28, 255, z=F)

# ---------------------------------------------------------------------------------------------------- SOUTH WALL: first-aid bench & lost property shelf
# First-aid treatment bench + red cross wall cabinet + rolling medical supply cart (SW corner: x = -3.10..-0.40)
aid = sets.Set(p, 'first aid', (-1.85, Y0, F), 270, 30)
am = aid.mesh
# Steel frame + sea-green padded vinyl treatment bench (1.88 x 0.66 m, 0.50 m seat height)
am.box((-0.94, 0.08, 0.41), (0.94, 0.74, 0.50), PAINT, (72, 140, 126))
# Raised head cushion & white paper roll at west end
am.box((-0.92, 0.10, 0.50), (-0.54, 0.72, 0.56), PAINT, (58, 122, 110))
am.rod((-0.90, 0.14, 0.59), (-0.90, 0.68, 0.59), 0.048, PAINT, WHITE, sides=8)
for lx in (-0.86, 0.80):
    for ly in (0.14, 0.64):
        am.rod((lx, ly, 0.0), (lx, ly, 0.41), 0.025, STEEL, (186, 190, 194), sides=8)
# White enamel first-aid wall cabinet with red cross, door seam & chrome knobs above bench
am.box((-0.44, 0.02, 1.38), (0.44, 0.24, 2.02), PAINT, WHITE)
am.box((-0.46, 0.22, 1.36), (0.46, 0.25, 2.04), PAINT, (218, 222, 218))
am.box((-0.008, 0.25, 1.38), (0.008, 0.256, 2.02), PAINT, (166, 172, 170))
am.box((-0.06, 0.256, 1.56), (0.06, 0.264, 1.84), PAINT, RED)
am.box((-0.14, 0.256, 1.64), (0.14, 0.264, 1.76), PAINT, RED)
for kx in (-0.04, 0.04):
    am.rod((kx, 0.255, 1.47), (kx, 0.275, 1.47), 0.012, STEEL, (192, 196, 200), sides=6)
# Small medical supply cart right beside bench (east end)
am.box((1.06, 0.12, 0.0), (1.54, 0.56, 0.05), STEEL, (188, 192, 196))
am.box((1.06, 0.12, 0.36), (1.54, 0.56, 0.40), STEEL, (188, 192, 196))
am.box((1.06, 0.12, 0.72), (1.54, 0.56, 0.76), STEEL, (188, 192, 196))
for lx in (1.08, 1.52):
    for ly in (0.14, 0.54):
        am.rod((lx, ly, 0.0), (lx, ly, 0.76), 0.015, STEEL, (172, 176, 180), sides=6)
# Red tackle-style first-aid kit + saline & gauze bottles on top of cart
am.box((1.12, 0.20, 0.76), (1.42, 0.48, 0.90), PAINT, RED)
am.box((1.22, 0.30, 0.90), (1.32, 0.38, 0.93), PAINT, WHITE)
am.rod((1.46, 0.26, 0.76), (1.46, 0.26, 0.90), 0.036, PAINT, WHITE, sides=8)
am.rod((1.46, 0.42, 0.76), (1.46, 0.42, 0.86), 0.032, PAINT, (232, 224, 196), sides=8)
# Exact solid boxes matching bench top (0.56 m), supply cart (0.76 m), and wall cabinet (1.36..2.04 m)
am.solid((-0.94, 0.08, 0), (0.94, 0.74, 0.56))
am.solid((1.06, 0.12, 0), (1.54, 0.56, 0.76))
am.solid((-0.46, 0.0, 1.36), (0.46, 0.26, 2.04))
aid.occupies((-0.94, 0.08, 0), (1.54, 0.74, 2.04))
am.make()

# Lost-Property Shelf crammed full of believable beach gear (SE wall: x = +0.18..+2.66)
lost = sets.Set(p, 'lost property', (1.42, Y0, F), 270, 35)
lm = lost.mesh
SL_W = 1.24          # half-width -> 2.48 m wide!
SL_D = 0.48
SL_ZS = (0.10, 0.56, 1.00, 1.44, 1.88)
# Painted sea-blue timber uprights & shelves (3 bays)
for ux in (-SL_W, -0.44, 0.44, SL_W):
    lm.box((ux - 0.025, 0.02, 0.0), (ux + 0.025, SL_D, 1.94), WOOD_T, (108, 146, 144))
for sz in SL_ZS:
    lm.box((-SL_W, 0.02, sz), (SL_W, SL_D, sz + 0.032), WOOD_T, (196, 174, 142))
lm.box((-SL_W, 0.02, 0.0), (SL_W, 0.05, 1.94), WOOD_T, (96, 132, 130))

# Shelf level 0 (z = 0.132): canvas duffel bag, blue cooler, flip-flops, yellow bucket
lm.box((-1.18, 0.10, 0.132), (-0.64, 0.42, 0.36), PAINT, (74, 96, 72))            # olive duffel bag
lm.box((-0.26, 0.10, 0.132), (0.28, 0.40, 0.42), PAINT, BLUE)                     # blue cooler box
lm.box((-0.28, 0.09, 0.38), (0.30, 0.41, 0.44), PAINT, WHITE)                     # cooler lid
lm.rod((0.68, 0.26, 0.132), (0.68, 0.26, 0.36), 0.11, PAINT, YELLOW, sides=10, end_radius=0.14)  # beach bucket
lm.rod((0.76, 0.26, 0.22), (0.94, 0.26, 0.42), 0.012, PAINT, RED, sides=6)        # spade handle
lm.box((0.94, 0.16, 0.132), (1.06, 0.42, 0.165), PAINT, ORANGE)                   # flip-flop 1
lm.box((1.09, 0.16, 0.132), (1.21, 0.42, 0.165), PAINT, ORANGE)                   # flip-flop 2

# Shelf level 1 (z = 0.592): rolled striped beach towels, plastic tote crate, sunglasses box
towel_cols = ((214, 78, 68), (56, 148, 148), (236, 198, 64), (48, 86, 142))
for i, tc in enumerate(towel_cols):
    lm.rod((-1.14 + i * 0.16, 0.08, 0.67), (-1.14 + i * 0.16, 0.42, 0.67), 0.072, PAINT, tc, sides=8)
for i, tc in enumerate(((226, 128, 64), (242, 238, 224))):
    lm.rod((-1.06 + i * 0.16, 0.08, 0.79), (-1.06 + i * 0.16, 0.42, 0.79), 0.068, PAINT, tc, sides=8)
lm.box((-0.34, 0.08, 0.592), (0.34, 0.44, 0.78), PAINT, (158, 166, 162))          # grey sunglasses bin!
# Tiny frames poking out of sunglasses bin
for sx in (-0.22, -0.06, 0.12, 0.24):
    lm.box((sx - 0.05, 0.22, 0.77), (sx + 0.05, 0.34, 0.80), PAINT, (28, 30, 32))
# Yellow/blue swim flippers on right bay
lm.box((0.56, 0.12, 0.592), (0.74, 0.42, 0.63), PAINT, YELLOW)
lm.box((0.78, 0.12, 0.592), (0.96, 0.42, 0.63), PAINT, YELLOW)
lm.box((1.02, 0.14, 0.592), (1.22, 0.42, 0.68), PAINT, (214, 88, 52))             # rolled wetsuit/bag

# Shelf level 2 (z = 1.032): straw sunhats, sunscreen bottles, mini striped beach balls, boombox
# Two straw sunhats with navy/coral ribbons
for hx, rcol in ((-0.98, NAVY), (-0.64, RED)):
    lm.rod((hx, 0.26, 1.032), (hx, 0.26, 1.046), 0.16, WOOD_T, (228, 206, 152), sides=10)
    lm.rod((hx, 0.26, 1.046), (hx, 0.26, 1.15), 0.095, WOOD_T, (224, 198, 142), sides=10)
    lm.rod((hx, 0.26, 1.046), (hx, 0.26, 1.072), 0.10, PAINT, rcol, sides=10)
# Sunscreen & thermos bottles in middle bay
for bx, h, col in ((-0.32, 0.18, WHITE), (-0.20, 0.21, YELLOW), (-0.08, 0.17, (238, 134, 54)), (0.08, 0.24, RED), (0.24, 0.19, BLUE)):
    lm.rod((bx, 0.26, 1.032), (bx, 0.26, 1.032 + h), 0.042, PAINT, col, sides=8)
# Mini striped beach balls & vintage portable radio in right bay
lm.rod((0.68, 0.26, 1.14), (0.68, 0.26, 1.14 + 0.001), 0.105, BBALL_T, (255, 255, 255), sides=10)
lm.box((0.58, 0.16, 1.032), (0.78, 0.36, 1.24), BBALL_T, (255, 255, 255), fit=True)
lm.box((0.88, 0.16, 1.032), (1.24, 0.34, 1.22), STEEL, (62, 66, 72))              # lost boombox

# Shelf level 3 (z = 1.472): folded beach towels, snorkel masks, cardboard lost-box labeled
lm.box((-1.14, 0.12, 1.472), (-0.66, 0.42, 1.72), WOOD_T, (206, 178, 138))        # archive box
lm.box((-0.34, 0.12, 1.472), (0.14, 0.40, 1.56), PAINT, (64, 158, 152))           # folded towel
lm.box((-0.32, 0.14, 1.56), (0.12, 0.38, 1.64), PAINT, (236, 198, 72))
lm.box((0.60, 0.14, 1.472), (1.16, 0.40, 1.70), WOOD_T, (196, 168, 128))          # second box

lm.solid((-SL_W, 0.02, 0), (SL_W, SL_D, 1.94))
lost.occupies((-SL_W, 0.02, 0), (SL_W, SL_D, 2.00))
lm.make()

# One full-size game beachball tucked cleanly beside the lost-property shelf end (no overlap!)
prop_full_solid(1598, 3.04, Y0 + 0.68, 25, z=F)

# ---------------------------------------------------------------------------------------------------- BRIEFING TABLE & WAITING BENCH
# Briefing / Tide Map table on north-east open floor: (0.85, 2.25), clear 1.8m from east wall & door!
TBL_X, TBL_Y = 0.85, 2.25
tb = sets.Set(p, 'briefing table', (TBL_X, TBL_Y, F), 270, 40)
tbm = tb.mesh
tbm.box((-0.56, -0.38, 0.70), (0.56, 0.38, 0.745), WOOD_T, (226, 202, 164))
for lx in (-0.48, 0.44):
    for ly in (-0.30, 0.26):
        tbm.box((lx, ly, 0.0), (lx + 0.045, ly + 0.045, 0.70), STEEL, (54, 64, 70))
# Unrolled coastline chart map & notepad on table
tbm.box((-0.34, -0.24, 0.745), (0.28, 0.20, 0.752), PAINT, (238, 232, 212))
tbm.box((0.32, -0.18, 0.745), (0.48, 0.06, 0.758), PAINT, (242, 232, 146))
tbm.solid((-0.56, -0.38, 0), (0.56, 0.38, 0.745))
tb.occupies((-0.56, -0.38, 0), (0.56, 0.38, 0.85))
tbm.make()
sets.cup(p, (TBL_X - 0.38, TBL_Y + 0.24, F + 0.745), 140, (236, 232, 220), mug=True, seed=41)
sets.cup(p, (TBL_X + 0.38, TBL_Y - 0.24, F + 0.745), 310, (74, 134, 148), mug=True, seed=42)
# Two steel-frame office/briefing chairs (1721 front is +y -> facing 90 looks -y at table, facing 270 looks +y at table!)
prop_full_solid(1721, TBL_X, TBL_Y + 0.82, 90)
prop_full_solid(1721, TBL_X, TBL_Y - 0.82, 270)

# Coastal slatted waiting bench on south-east open floor facing the dispatch desk (-x)!
wb = sets.Set(p, 'waiting bench', (0.78, -2.20, F), 270, 45)
wbm = wb.mesh
wbm.box((-0.26, -0.78, 0.41), (0.26, 0.78, 0.46), WOOD_T, WOOD_COL)
wbm.box((0.20, -0.78, 0.46), (0.26, 0.78, 0.84), WOOD_T, WOOD_COL)
for ly in (-0.68, 0.62):
    wbm.box((-0.22, ly, 0.0), (0.22, ly + 0.05, 0.41), STEEL, (48, 56, 62))
wbm.solid((-0.26, -0.78, 0), (0.26, 0.78, 0.84))
wb.occupies((-0.26, -0.78, 0), (0.26, 0.78, 0.90))
wbm.make()

# ---------------------------------------------------------------------------------------------------- ceiling fan (spinning!) & lamps
# Fixed downrod & brass canopy mounted to ceiling H + warm globe light underneath fan
fan_hub = sets.Set(p, 'fan mount', (0.20, 0.0, H), 270, 50)
fan_hub.mesh.rod((0, 0, -0.025), (0, 0, 0.0), 0.12, STEEL, (186, 158, 92), sides=10)
fan_hub.mesh.rod((0, 0, -0.34), (0, 0, -0.025), 0.022, STEEL, (176, 148, 86), sides=8)
fan_hub.mesh.rod((0, 0, -0.49), (0, 0, -0.41), 0.085, PAINT, (248, 240, 212), sides=10, end_radius=0.105)
fan_hub.mesh.make()

# Spinning 4-blade ceiling fan as its OWN model with origin right on its rotation axis!
_fv, _ft, _fmat, _fuv, _fn, _fday = [], [], [], [], [], []
_fmats = [dff.material(PAINT, (168, 128, 78, 255), (1.0, 0.0, 1.0)),
          dff.material(PAINT, (188, 158, 90, 255), (1.0, 0.0, 1.0))]
def _fan_box(lo, hi, mat_i):
    base = len(_fv)
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    quads = [
        ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)),
        ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], (0, 0, -1)),
        ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
        ([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], (0, 1, 0)),
        ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
        ([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], (-1, 0, 0)),
    ]
    for pts, nrm in quads:
        k = len(_fv)
        _fv.extend(pts)
        _fn.extend([nrm] * 4)
        _fuv.extend([(0, 0), (1, 0), (1, 1), (0, 1)])
        _fday.extend([(230, 230, 224, 255)] * 4)
        _ft.extend([[k, k + 1, k + 2], [k, k + 2, k + 3]])
        _fmat.extend([mat_i, mat_i])

# Center motor hub + 4 symmetric blades along ±x, ±y (radius 0.62 m -> super realistic!)
_fan_box((-0.11, -0.11, -0.055), (0.11, 0.11, 0.045), 1)
_fan_box((0.11, -0.075, -0.015), (0.62, 0.075, 0.008), 0)
_fan_box((-0.62, -0.075, -0.015), (-0.11, 0.075, 0.008), 0)
_fan_box((-0.075, 0.11, -0.015), (0.075, 0.62, 0.008), 0)
_fan_box((-0.075, -0.62, -0.015), (0.075, -0.11, 0.008), 0)
fan_part = dff.Part(np.array(_fv, float), np.array(_ft, int), np.array(_fmat, int), _fmats,
                    np.array(_fuv, float), np.array(_fn, float),
                    np.array(_fday, np.uint8), np.array(_fday, np.uint8))
fan_blades = p.make([fan_part], (0.20, 0.0, H - 0.36), name='ar_bp_fanblades')
moving.turn(p, fan_blades, 'z', 195, hours=(6, 22))

# Flush panel ceiling lamps (NOT kb_lightshade!)
sets.ceiling_lamps(p, (0.0, 0.0, F), 270, H - F, rows=2, columns=2, spacing=(3.0, 4.6), style='panel', colour=(244, 248, 240))

# ---------------------------------------------------------------------------------------------------- signs, charts, clock, doormat
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 60)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.025, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# North wall signs (front face normal is -y -> facing 270 looks south into the room!)
hang(-0.35, Y1 - 0.01, F + 2.26, 270, 'bp_banner', 2.00, 0.44, 'banner')
hang(-2.36, Y1 - 0.01, F + 2.12, 270, FLAGS_T, 0.42, 0.78, 'flags')
# South wall signs (facing 90 looks north into the room!)
hang(1.42, Y0 + 0.01, F + 2.24, 90, 'bp_lost_hdr', 1.80, 0.40, 'lost_hdr')
hang(-0.18, Y0 + 0.01, F + 1.56, 90, 'bp_lost_note', 0.44, 0.44, 'lost_note', tilt=2.0)
hang(-2.82, Y0 + 0.01, F + 1.62, 90, CPR_T, 0.48, 0.48, 'cpr')
# East interior piers (left and right of door, facing 180 looks west into the room!)
hang(X1 - 0.01, -1.06, F + 1.58, 180, 'bp_hours', 0.44, 0.44, 'hours')
hang(X1 - 0.01, 1.06, F + 1.72, 180, CLOCK_T, 0.42, 0.42, 'clock')
# West pier tide table & framed Los Santos coast map (raised cleanly above the 1.66 m filing cabinets!)
hang(X0 + 0.01, -4.05, F + 1.58, 0, TIDE_T, 0.58, 0.58, 'tides')
sets.picture(p, (X0, 4.02, F), 0, image=pictures.state_map((100, -2100), (1100, -1350), (512, 384)),
             width=0.78, height=0.54, z=2.06, mount=0.028, frame=NAVY)

# Ribbed sandy entrance mat inside east door
mats = sets.Set(p, 'doormat', (0, 0, 0), 270, 65)
mats.mesh.face([(2.58, -0.58, F + 0.006), (3.36, -0.58, F + 0.006),
                (3.36, 0.58, F + 0.006), (2.58, 0.58, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# ---------------------------------------------------------------------------------------------------- people (life.Home)
h = life.Home(p)
h.away_during('MUSIC1')
G = -2.109  # terrace outside
h.point('street', 6.00, 0.0, G)
h.point('door_out', 4.65, 0.0, G)
h.point('door_in', 2.40, 0.0, F)
h.point('center', -0.25, 0.0, F)
h.point('desk_n', -0.25, 1.65, F)
h.point('desk_nw', -2.93, 1.65, F)
h.point('desk_back', -2.93, -0.08, F)
h.point('north_mid', -0.25, 2.35, F)
h.point('boards_pt', -0.35, 3.65, F)
h.point('south_mid', -0.25, -2.20, F)
h.point('aid_pt', -1.85, -3.55, F)
h.point('lost_pt', 1.42, -3.60, F)
h.point('lost_mid', -0.25, -3.60, F)
h.point('table_n', 0.85, 3.65, F)
h.point('table_s', 0.85, 0.80, F)
h.point('bench_pt', -0.05, -2.20, F)

h.link('street', 'door_out', 'door_in', 'center')
h.link('center', 'desk_n', 'desk_nw', 'desk_back')
h.link('center', 'north_mid', 'boards_pt')
h.link('boards_pt', 'table_n')
h.link('center', 'table_s')
h.link('center', 'south_mid', 'bench_pt')
h.link('south_mid', 'aid_pt')
h.link('south_mid', 'lost_mid', 'lost_pt')

h.away(6.60, -10.5, G)
h.away(6.60, 10.5, G)

# Spots (officers & lifeguards sit on benches, stand/look/talk at radio desk, briefing table, rescue rack, lost shelf!)
h.spot('radio_desk', 'desk_back', (-2.93, -0.08), (1, 0), 'stand', F)
h.spot('brief_n', 'table_n', (TBL_X, 3.65), (0, -1), 'look', F)
h.spot('brief_s', 'table_s', (TBL_X, 0.80), (0, 1), 'talk', F)
h.spot('check_boards', 'boards_pt', (-0.35, 3.95), (0, 1), 'look', F)
h.spot('check_lost', 'lost_pt', (1.42, -3.95), (0, -1), 'look', F)
h.spot('check_aid', 'aid_pt', (-1.85, -4.35), (0, 1), 'sit', F, up=0.10)
h.spot('talk_desk', 'center', (-0.25, 0.25), (-1, 0), 'talk', F)
h.spot('wait_bench', 'bench_pt', (0.78, -2.20), (-1, 0), 'sit', F, up=0.08)

# 3 officers & lifeguards coming and going on beach patrol shifts (zero overlapping single-variant actions!)
h.person(280, 'man', {0: 'out', 6: 'radio_desk', 10: 'brief_s', 12: 'out', 14: 'radio_desk', 18: 'talk_desk', 20: 'out'})
h.person(154, 'man', {0: 'out', 7: 'check_boards', 10: 'brief_n', 11: 'out', 15: 'check_lost', 17: 'out'})
h.person(138, 'woman', {0: 'out', 8: 'check_aid', 11: 'wait_bench', 13: 'out', 16: 'check_boards', 19: 'out'})

# ---------------------------------------------------------------------------------------------------- zone, openings & goals
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.2), *local(X1, Y1, H + 0.2))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.BeachPoliceLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.street = local(6.00, 0.0, G + 0.4)
p.opening((X1, DOOR_E_Y0, F), (EAST_OUT, DOOR_E_Y1, DOOR_E_H), axis=0)
p.opening((WEST_OUT, WEST_DISP[0], WEST_DISP[2]), (X0, WEST_DISP[1], WEST_DISP[3]), axis=0)
for a, b in SIDE_WINDOWS:
    p.opening((X1, a, WIN_SILL), (EAST_GLASS + 0.16, b, WIN_HEAD), axis=0)
    p.opening((WEST_GLASS - 0.16, a, WIN_SILL), (X0, b, WIN_HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'east door inside': (2.40, 0.0),
    'radio desk front': (-0.50, 0.0),
    'radio desk behind': (-2.93, -0.08),
    'rescue boards': (-0.35, 3.65),
    'first aid bench': (-1.85, -3.55),
    'lost property': (1.42, -3.60),
    'briefing table': (0.05, 2.25),
    'waiting bench': (-0.05, -2.20),
}.items()}

EYES = [local(*q) for q in (
    (2.40, 0.0, F + 1.65), (-0.25, 0.0, F + 1.65), (-0.50, 0.0, F + 1.65),
    (-2.93, -0.08, F + 1.65), (-0.25, 2.35, F + 1.65), (-0.35, 3.65, F + 1.65),
    (-0.25, -2.20, F + 1.65), (-1.85, -3.55, F + 1.65), (1.42, -3.60, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((16.5, -1.2, 0.4), (3.8, 0.0, -0.6), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, -0.05, 13.0), (0.0, 0.0, -2.0), (1280, 800), 52, cut=B.position[2] + 0.35)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((2.90, 0.35, F + 1.62), (-2.10, -0.35, F + 1.05), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-2.75, 2.25, F + 1.68), (1.45, -3.45, F + 0.95), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    north_v = look((0.40, -1.80, F + 1.62), (-0.20, 4.70, F + 1.25), (1280, 800), 78)
    north_v.save(os.path.join(folder, 'north.png'))
    west_ext = look((-16.5, 0.5, 0.4), (-3.8, 0.0, -0.6), (1280, 800), 58)
    west_ext.save(os.path.join(folder, 'west.png'))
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
