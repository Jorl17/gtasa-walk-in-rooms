"""Fort Carson Sheriff's Substation (cn2_polis): Bone County Sheriff's Office in Fort Carson, 1992.

A lived-in small-town desert sheriff's station inside the two-story brick building behind the SHERIFF sign.
Features:
- East double glass entrance opening onto the covered porch with clear door swings both ways.
- Reception & dispatch counter facing the front doors, with waiting chairs, water cooler, and wanted board.
- Sunlit north wing Sheriff's office with a police computer desk, visitor chairs, Bone County map, and 4 real cut windows.
- West records/evidence wall with police filing cabinets, gear shelf, heavy safe, and a coffee nook (with a Ring King box).
- Windowless southwest holding cell behind vertical iron bars with a swinging steel door, bunk, and stainless toilet/sink.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import pictures
import scene
import sets
import txd
from place import Place

p = Place('StationFortCarson', 'cn2_polis', (-219, 981), 101320, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- geometry
# Frame of cn2_polis is aligned with world axes (rotation 0.0 deg).
# Main brick block outer:  x = -4.000..4.000, y = -4.000..4.000, ground floor z = 1.305..4.078
# North brick wing outer:  x = -2.641..2.641, y =  4.000..7.805, ground floor z = 1.305..4.078
# Ground terrain s_bit_06_3 slopes from 1.46 (SE) to 1.585 (NW wing); porch outside east door is 1.466.
F, H = 1.61, 4.02                  # 14 cm step from porch (1.466); 2.41 m ceiling under cornice (4.078)
X0, X1 = -3.82, 3.82               # main block inner west/east walls (7.64 m wide)
Y0, Y1 = -3.82, 3.82               # main block inner south/north walls (7.64 m deep)
WX0, WX1 = -2.46, 2.46             # north wing inner west/east walls (4.92 m wide)
WY1 = 7.62                         # north wing inner north wall (extends 3.80 m beyond Y1)

# Recessed east front doorway (des_door2): x = 3.75..4.00, y = -1.273..1.117, z = 1.305..3.750
DOOR_RAW = (-1.273, 1.117, 3.750)
DOOR_C = -0.078
DOOR_W = 0.95                      # each 'shop_narrow' leaf
DOOR_H = 2.10                      # 1.61..3.71 m (0.04 m transom below 3.750)
DOOR_Y0 = DOOR_C - DOOR_W          # -1.028
DOOR_Y1 = DOOR_C + DOOR_W          # +0.872

# Exact painted window bounds measured from tex_des_thwin2 on cn2_polis:
EW_WIN_Y = (5.331, 6.134)
EW_WIN_Z = (1.727, 3.270)
N_WIN_L = (-1.405, -0.777)
N_WIN_R = (0.778, 1.407)
N_WIN_Z = (1.756, 3.280)

# Holding cell in windowless SW corner of main block:
CELL_X = -1.15                     # east bar wall of cell (x = -3.82..-1.15, 2.67 m wide)
CELL_Y = -1.15                     # north bar wall of cell (y = -3.82..-1.15, 2.67 m deep)
CELL_DOOR_Y0, CELL_DOOR_Y1 = -2.18, -1.23   # 0.95 m wide swinging steel door on east bar wall

# ---------------------------------------------------------------------------------------------------- textures
p.texture('gun_ceiling1128', like=('genintint711_1', 'gun_ceiling1128'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (238, 231, 212)
SAND = (224, 212, 186)
INK = (36, 32, 28)
NAVY = (34, 52, 74)
SLATE = (66, 82, 98)
BRASS = (196, 162, 76)
GOLD = (226, 190, 88)
RUST = (138, 52, 42)
OAK = (122, 84, 50)
WALNUT = (86, 58, 36)
IRON = (44, 48, 54)
CELL_PAINT = (168, 174, 176)
STEEL = sets.STEEL

# Clean speckled cream-and-sandstone terrazzo floor tiles (bright, welcoming, zero dirt look)
rng = np.random.RandomState(21)
tile = np.full((128, 128, 3), (206, 198, 182), dtype=float)
# Checker subtly with slightly warmer sandstone tile
tile[:64, 64:] = (188, 180, 166)
tile[64:, :64] = (188, 180, 166)
# Terrazzo mineral flecks
for _ in range(180):
    px, py = rng.randint(0, 128), rng.randint(0, 128)
    col = rng.choice([0, 1, 2])
    c = [(146, 138, 126), (228, 222, 208), (112, 118, 124)][col]
    tile[py:py + 2, px:px + 2] = c
for g in (0, 63, 64, 127):
    tile[g, :] = (138, 132, 120)
    tile[:, g] = (138, 132, 120)
FLOOR_T = p.texture('sc_tile', Image.fromarray(np.clip(tile, 0, 255).astype(np.uint8)), plain=True)

# Cool grey concrete floor for the holding cell
cell_fl = np.full((128, 128, 3), (138, 142, 144), dtype=float) + rng.normal(0, 5, (128, 128, 1))
CELL_FL_T = p.texture('sc_cellfl', Image.fromarray(np.clip(cell_fl, 0, 255).astype(np.uint8)), plain=True)

# Painted concrete block wall for holding cell
block = Image.new('RGB', (128, 128), (144, 150, 152))
db = ImageDraw.Draw(block)
for r in range(8):
    y0 = r * 16
    off = 16 if r % 2 else 0
    for c in range(-1, 5):
        x0 = c * 32 + off
        sh = int(172 + rng.randint(-6, 6))
        db.rectangle((x0 + 1, y0 + 1, x0 + 30, y0 + 14), fill=(sh, sh + 4, sh + 5))
BLOCK_T = p.texture('sc_block', Image.fromarray(np.clip(np.asarray(block, float) + rng.normal(0, 3, (128, 128, 1)), 0, 255).astype(np.uint8)), plain=True)

# Warm cream-sandstone painted plaster wall
plaster = np.full((64, 64, 1), 234.0) + rng.normal(0, 3, (64, 64, 1))
PAINT = p.texture('sc_paint', Image.fromarray(np.clip(plaster.repeat(3, 2), 0, 255).astype(np.uint8)), plain=True)

# Warm honey-walnut wood paneling wainscot
panel = np.full((128, 128, 3), (136, 94, 58), dtype=float)
for x in range(0, 128, 16):
    panel[:, x:x + 16] += rng.uniform(-10, 10)
    panel[:, x:x + 1] -= 42
    panel[:, x + 15:x + 16] -= 20
panel += rng.normal(0, 3, (128, 128, 1))
PANEL_T = p.texture('sc_panel', Image.fromarray(np.clip(panel, 0, 255).astype(np.uint8)), plain=True)

# Woven navy-and-burgundy sheriff's office rug (clearly a rug, never like dirt!)
rug = Image.new('RGB', (256, 256), NAVY)
dr = ImageDraw.Draw(rug)
dr.rectangle((10, 10, 245, 245), outline=GOLD, width=5)
dr.rectangle((22, 22, 233, 233), outline=RUST, width=10)
dr.rectangle((38, 38, 217, 217), outline=(218, 206, 178), width=3)
dr.polygon([(128, 66), (168, 128), (128, 190), (88, 128)], fill=RUST, outline=GOLD)
dr.polygon([(128, 92), (148, 128), (128, 164), (108, 128)], fill=NAVY, outline=GOLD)
r_arr = np.asarray(rug, float) + rng.normal(0, 5, (256, 256, 1))
RUG_T = p.texture('sc_rug', Image.fromarray(np.clip(r_arr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed dark-slate entrance mat
mat = Image.new('RGB', (64, 64), (48, 56, 66))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(32, 36, 42))
MAT_T = p.texture('sc_mat', mat, plain=True)

# Bone County Sheriff's six-point star wall seal
seal = Image.new('RGB', (256, 256), CREAM)
ds = ImageDraw.Draw(seal)
ds.ellipse((10, 10, 246, 246), fill=NAVY, outline=GOLD, width=8)
ds.ellipse((24, 24, 232, 232), outline=GOLD, width=2)
pts = []
for i in range(12):
    ang = math.radians(i * 30 - 90)
    rad = 68 if i % 2 == 0 else 36
    pts.append((128 + rad * math.cos(ang), 124 + rad * math.sin(ang)))
ds.polygon(pts, fill=GOLD, outline=(146, 114, 38))
ds.ellipse((102, 98, 154, 150), fill=NAVY, outline=GOLD, width=3)
ds.text((128, 124), 'BC', font=font(24, 'georgiab'), fill=GOLD, anchor='mm')
ds.text((128, 50), 'BONE COUNTY', font=font(18, 'georgiab'), fill=CREAM, anchor='mm')
ds.text((128, 206), 'SHERIFF DEPT.', font=font(17, 'georgiab'), fill=CREAM, anchor='mm')
SEAL_T = p.texture('sc_seal', seal)

# Wanted / Public notices corkboard
board = Image.new('RGB', (512, 256), (168, 128, 86))
b_arr = np.asarray(board, float) + rng.normal(0, 7, (256, 512, 1))
board = Image.fromarray(np.clip(b_arr, 0, 255).astype(np.uint8))
db2 = ImageDraw.Draw(board)
db2.rectangle((0, 0, 511, 255), outline=WALNUT, width=10)
# Header strip
db2.rectangle((16, 16, 495, 48), fill=NAVY)
db2.text((256, 32), 'FORT CARSON SUBSTATION  -  BULLETINS & NOTICES', font=font(16, 'arialbd'), fill=GOLD, anchor='mm')
# 3 flyers pinned on cork
flyers = [
    (28, 64, 174, 236, (242, 234, 214), 'WANTED', 'Copper Wire Theft', 'Reward: $250', RUST),
    (190, 66, 332, 232, (238, 240, 232), 'LOST CATTLE', '3 Herefords - N. Road', 'Call Ext. 104', NAVY),
    (348, 64, 486, 238, (244, 238, 216), 'DUTY ROSTER', 'Shift A: 06-14', 'Shift B: 14-22', SLATE),
]
for fx0, fy0, fx1, fy1, bg, title, l1, l2, col in flyers:
    db2.rectangle((fx0, fy0, fx1, fy1), fill=bg, outline=(120, 112, 98), width=2)
    db2.ellipse(((fx0 + fx1) // 2 - 5, fy0 + 5, (fx0 + fx1) // 2 + 5, fy0 + 15), fill=RUST)
    db2.text(((fx0 + fx1) // 2, fy0 + 34), title, font=font(16, 'arialbd'), fill=col, anchor='mm')
    db2.rectangle((fx0 + 28, fy0 + 52, fx1 - 28, fy0 + 114), fill=(214, 208, 196), outline=col, width=2)
    # Simple head/shoulders silhouette on Wanted flyer
    cx = (fx0 + fx1) // 2
    if title == 'WANTED':
        db2.ellipse((cx - 12, fy0 + 62, cx + 12, fy0 + 86), fill=(62, 58, 54))
        db2.pieslice((cx - 22, fy0 + 84, cx + 22, fy0 + 124), 180, 360, fill=(62, 58, 54))
    else:
        db2.line((fx0 + 36, fy0 + 70, fx1 - 36, fy0 + 70), fill=(90, 90, 90), width=2)
        db2.line((fx0 + 36, fy0 + 86, fx1 - 36, fy0 + 86), fill=(90, 90, 90), width=2)
        db2.line((fx0 + 36, fy0 + 102, fx1 - 44, fy0 + 102), fill=(90, 90, 90), width=2)
    db2.text((cx, fy0 + 132), l1, font=font(11, 'arialbd'), fill=INK, anchor='mm')
    db2.text((cx, fy0 + 152), l2, font=font(12, 'arialbd'), fill=col, anchor='mm')
BOARD_T = p.texture('sc_board', board)

# August 1992 Fort Carson wall calendar
cal = Image.new('RGB', (256, 256), (244, 240, 228))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 74), fill=NAVY)
dc.text((128, 30), 'FORT CARSON', font=font(22, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 56), 'AUGUST 1992', font=font(17, 'arialbd'), fill=GOLD, anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=RUST if i == 0 else NAVY, anchor='mm')
dc.line((10, 105, 246, 105), fill=(180, 174, 162), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 12:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RUST, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=WALNUT, width=4)
CAL_T = p.texture('sc_cal', cal)

# Donut box lid (one tiny Fort Carson nod to Ring King Donuts right down the street)
dbox = Image.new('RGB', (256, 128), (244, 198, 206))
dd = ImageDraw.Draw(dbox)
dd.rectangle((6, 6, 249, 121), outline=RUST, width=4)
dd.text((128, 48), 'RING KING', font=font(32, 'georgiab'), fill=RUST, anchor='mm')
dd.text((128, 88), 'FRESH DONUTS - FORT CARSON', font=font(12, 'arialbd'), fill=INK, anchor='mm')
DBOX_T = p.texture('sc_donutbox', dbox)

# Crisp signs
sign('sc_hours', (256, 256), CREAM, [
    (0.16, 'SHERIFF DEPT.', .15, NAVY),
    (0.32, 'SUBSTATION #2', .11, RUST),
    (0.50, 'Desk: Mon - Fri', .11, INK),
    (0.64, '8:00 am - 5:00 pm', .10, INK),
    (0.82, 'Emergency: Dial 911', .10, RUST),
], border=NAVY, face='arialbd')
sign('sc_cell', (512, 128), IRON, [(0.5, 'HOLDING CELL 1', .46, GOLD)], border=GOLD, face='arialbd')
sign('sc_name', (512, 128), WALNUT, [(0.5, 'BONE COUNTY SHERIFF', .42, GOLD)], border=GOLD, face='georgiab')
sign('sc_ext', (512, 128), NAVY, [(0.36, 'FORT CARSON', .32, CREAM), (0.72, 'SUBSTATION  #2', .26, GOLD)], border=GOLD, face='georgiab')

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=(), cell_span=None):
    """Wall with walnut wainscoting + warm sandstone plaster, or painted concrete block inside the cell."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2]), *(cell_span or ())})
    for u0, u1 in zip(cuts, cuts[1:]):
        mid = (u0 + u1) / 2
        in_cell = cell_span is not None and cell_span[0] <= mid <= cell_span[1]
        if in_cell:
            bands = ((F, H, BLOCK_T, 1.1, (226, 232, 234)),)
        else:
            bands = ((F, F + 1.02, PANEL_T, 1.1, (226, 208, 184)), (F + 1.02, H, PAINT, 1.0, (242, 236, 220)))
        for low, high, texture, tile_sz, colour in bands:
            gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
            z = low
            for g0, g1 in gaps + [(high, high)]:
                z1 = min(g0, high)
                if z1 - z > 0.005:
                    pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                    m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, texture, colour, tile_sz)
                z = max(z, g1)
        # Dado rail, skirting, and cornice
        trims = ((F, F + 0.10, IRON, 0.018),) if in_cell else (
            (F + 1.00, F + 1.06, WALNUT, 0.025),
            (F, F + 0.11, SLATE, 0.02),
            (H - 0.07, H, (222, 214, 198), 0.025),
        )
        for z0, z1, col, thick in trims:
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT, col)


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.10 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Main floor (split so holding cell has cool grey concrete floor)
flat(X0, CELL_Y, X1, Y1, F, True, FLOOR_T, 0.90)
flat(CELL_X, Y0, X1, CELL_Y, F, True, FLOOR_T, 0.90)
flat(X0, Y0, CELL_X, CELL_Y, F, True, CELL_FL_T, 1.0)
# North wing floor
flat(WX0, Y1, WX1, WY1, F, True, FLOOR_T, 0.90)
# Door threshold slab extended cleanly to the porch outer plane x = 4.01
flat(X1, DOOR_RAW[0], 4.01, DOOR_RAW[1], F, True, FLOOR_T, 0.90)
m.box((3.99, DOOR_RAW[0], 1.45), (4.02, DOOR_RAW[1], F), PAINT, (124, 122, 118))  # concrete step riser outside

# Ceilings
flat(X0, Y0, X1, Y1, H, False, 'gun_ceiling1128', 1.2, light=1.18)
flat(WX0, Y1, WX1, WY1, H, False, 'gun_ceiling1128', 1.2, light=1.18)

# Solid floor slab underneath both rooms (reaches down to porch ground)
m.solid((X0 - 0.18, Y0 - 0.18, F - 0.18), (X1 + 0.20, Y1 + 0.18, F))
m.solid((WX0 - 0.18, Y1 - 0.05, F - 0.18), (WX1 + 0.18, WY1 + 0.18, F))

# Main block walls
east_holes = [(DOOR_Y0, DOOR_Y1, F, F + DOOR_H)]
wall(0, X1, Y0, Y1, -1, east_holes)
wall(0, X0, Y0, Y1, 1, cell_span=(Y0, CELL_Y))
wall(1, Y0, X0, X1, 1, cell_span=(X0, CELL_X))
# North wall of main block, left & right of the open wing entry
wall(1, Y1, X0, WX0, -1)
wall(1, Y1, WX1, X1, -1)
# Overhead lintel beam framing the transition into the north wing
m.box((WX0, Y1 - 0.04, H - 0.22), (WX1, Y1 + 0.18, H), PAINT, (226, 218, 202))
m.box((WX0, Y1 - 0.06, H - 0.26), (WX1, Y1 + 0.20, H - 0.22), PAINT, WALNUT)

# North wing walls with real cut windows
ew_holes = [(EW_WIN_Y[0], EW_WIN_Y[1], EW_WIN_Z[0], EW_WIN_Z[1])]
n_holes = [
    (N_WIN_L[0], N_WIN_L[1], N_WIN_Z[0], N_WIN_Z[1]),
    (N_WIN_R[0], N_WIN_R[1], N_WIN_Z[0], N_WIN_Z[1]),
]
wall(0, WX1, Y1, WY1, -1, ew_holes)
wall(0, WX0, Y1, WY1, 1, ew_holes)
wall(1, WY1, WX0, WX1, -1, n_holes)

# Solid backing walls
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(1, Y0, X0, X1, -1)
solid_wall(1, Y1, X0, WX0, 1)
solid_wall(1, Y1, WX1, X1, 1)
solid_wall(0, WX1, Y1, WY1, 1, ew_holes)
solid_wall(0, WX0, Y1, WY1, -1, ew_holes)
solid_wall(1, WY1, WX0, WX1, 1, n_holes)
m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, sign_in):
    def box(u0, u1, w0, w1, deep=0.03, at=pane_at, colour=IRON):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT, colour)

    box(a0, a1, z0, z0 + 0.04)
    box(a0, a1, z1 - 0.04, z1)
    box(a0, a0 + 0.04, z0, z1)
    box(a1 - 0.04, a1, z0, z1)
    # Cross mullions matching des_thwin2 brick exterior window grid
    mid_u = (a0 + a1) / 2
    box(mid_u - 0.015, mid_u + 0.015, z0, z1, deep=0.02, colour=SLATE)
    for frac in (0.33, 0.67):
        mz = z0 + (z1 - z0) * frac
        box(a0, a1, mz - 0.015, mz + 0.015, deep=0.02, colour=SLATE)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (sign_in, 0, 0) if axis == 0 else (0, sign_in, 0)
    glass.mesh.face(q, normal, 'a51_glass', (215, 224, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Warm oak interior sill
    low, high = [0, 0, z0 - 0.04], [0, 0, z0 + 0.01]
    low[axis], high[axis] = sorted((inner, inner + 0.06 * sign_in))
    low[1 - axis], high[1 - axis] = a0 - 0.04, a1 + 0.04
    frames.mesh.box(low, high, PANEL_T, (196, 166, 128))


build_window(0, EW_WIN_Y[0], EW_WIN_Y[1], EW_WIN_Z[0], EW_WIN_Z[1], 2.58, WX1, -1)
build_window(0, EW_WIN_Y[0], EW_WIN_Y[1], EW_WIN_Z[0], EW_WIN_Z[1], -2.58, WX0, 1)
build_window(1, N_WIN_L[0], N_WIN_L[1], N_WIN_Z[0], N_WIN_Z[1], 7.73, WY1, -1)
build_window(1, N_WIN_R[0], N_WIN_R[1], N_WIN_Z[0], N_WIN_Z[1], 7.73, WY1, -1)

# Aluminium/iron sidelights & transom framing around the two double glass doors inside des_door2
# Extend jambs 3 cm past leaf edges and top transom 3 cm below leaf top so doors overlap openings by >= 2.5 cm.
frames.mesh.box((3.82, DOOR_RAW[0] - 0.02, 1.45), (4.00, DOOR_Y0 + 0.03, DOOR_RAW[2] + 0.03), PAINT, IRON, solid=True)
frames.mesh.box((3.82, DOOR_Y1 - 0.03, 1.45), (4.00, DOOR_RAW[1] + 0.02, DOOR_RAW[2] + 0.03), PAINT, IRON, solid=True)
frames.mesh.box((3.81, DOOR_RAW[0] - 0.02, F + DOOR_H - 0.03), (4.01, DOOR_RAW[1] + 0.02, DOOR_RAW[2] + 0.03), PAINT, IRON, solid=True)
frames.mesh.make()
glass.mesh.make(glass=True)

# Double clear glass entrance doors (hinges at outer jambs, handles meet cleanly in the center)
door_s = p.door('shop_narrow', (3.90, DOOR_Y0, F), 90)
door_n = p.door('shop_narrow', (3.90, DOOR_Y1, F), 270)

# Small neat substation plaque mounted cleanly on the east brick wall north of the front doors (clear of porch columns)
_sw, _sh, _sd = 1.06, 0.24, 0.025
_sv = np.array([
    [_sd, -_sw / 2, 1.48], [_sd, _sw / 2, 1.48], [_sd, _sw / 2, 1.48 + _sh], [_sd, -_sw / 2, 1.48 + _sh],
    [-0.005, -_sw / 2, 1.48], [-0.005, _sw / 2, 1.48], [-0.005, _sw / 2, 1.48 + _sh], [-0.005, -_sw / 2, 1.48 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('sc_ext', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*IRON, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (4.01, 1.85, F))

p.explain('ros_thwin1 is still painted glass',
          'on cn2_polis ros_thwin1 is used only for the five solid stone porch columns and upper cornice trim, not painted windows')
p.explain('des_thwin2 is still painted glass',
          'all four exterior painted windows in des_thwin2 are cut and glazed; the remaining des_thwin2 faces are solid brick around them or hidden inside the main block')

# ---------------------------------------------------------------------------------------------------- cut cn2_polis
parts = []
# Cut both the main room and the north wing (also removes interior portion of crencouwall1!)
ROOM_MAIN = ((X0 - 0.04, Y0 - 0.04, 1.25), (X1 + 0.04, Y1 + 0.04, 4.04))
ROOM_WING = ((WX0 - 0.04, Y1 - 0.04, 1.25), (WX1 + 0.04, WY1 + 0.04, 4.04))

# Exterior openings cut tightly to painted des_door2 / des_thwin2 bounds
vis_holes = [
    ((3.72, DOOR_RAW[0], 1.30), (4.04, DOOR_RAW[1], DOOR_RAW[2] + 0.01)),
    ((WX1 - 0.02, EW_WIN_Y[0], EW_WIN_Z[0]), (2.68, EW_WIN_Y[1], EW_WIN_Z[1])),
    ((-2.68, EW_WIN_Y[0], EW_WIN_Z[0]), (WX0 + 0.02, EW_WIN_Y[1], EW_WIN_Z[1])),
    ((N_WIN_L[0], WY1 - 0.02, N_WIN_Z[0]), (N_WIN_L[1], 7.84, N_WIN_Z[1])),
    ((N_WIN_R[0], WY1 - 0.02, N_WIN_Z[0]), (N_WIN_R[1], 7.84, N_WIN_Z[1])),
]
col_holes = [
    ((3.70, DOOR_RAW[0], 1.25), (4.20, DOOR_RAW[1], DOOR_RAW[2] + 0.02)),
    ((WX1 - 0.04, EW_WIN_Y[0], EW_WIN_Z[0]), (2.86, EW_WIN_Y[1], EW_WIN_Z[1])),
    ((-2.86, EW_WIN_Y[0], EW_WIN_Z[0]), (WX0 + 0.04, EW_WIN_Y[1], EW_WIN_Z[1])),
    ((N_WIN_L[0], WY1 - 0.04, N_WIN_Z[0]), (N_WIN_L[1], 8.00, N_WIN_Z[1])),
    ((N_WIN_R[0], WY1 - 0.04, N_WIN_Z[0]), (N_WIN_R[1], 8.00, N_WIN_Z[1])),
]

for q in B.parts:
    q = cut.part(q, *ROOM_MAIN, **p.in_building(B))
    q = cut.part(q, *ROOM_WING, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Brick reveal frames so wall thickness looks solid from outside & inside
parts.append(cut.frame((X1, DOOR_RAW[0], 1.30), (4.00, DOOR_RAW[1], DOOR_RAW[2]), 0, 'des_brick1', uv=0.35))
parts.append(cut.frame((WX1, EW_WIN_Y[0], EW_WIN_Z[0]), (2.641, EW_WIN_Y[1], EW_WIN_Z[1]), 0, 'des_brick1', uv=0.35))
parts.append(cut.frame((-2.641, EW_WIN_Y[0], EW_WIN_Z[0]), (WX0, EW_WIN_Y[1], EW_WIN_Z[1]), 0, 'des_brick1', uv=0.35))
parts.append(cut.frame((N_WIN_L[0], WY1, N_WIN_Z[0]), (N_WIN_L[1], 7.805, N_WIN_Z[1]), 1, 'des_brick1', uv=0.35))
parts.append(cut.frame((N_WIN_R[0], WY1, N_WIN_Z[0]), (N_WIN_R[1], 7.805, N_WIN_Z[1]), 1, 'des_brick1', uv=0.35))

solid = cut.collision(B.collision, *ROOM_MAIN, **p.in_building(B))
solid = cut.collision(solid, *ROOM_WING, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    s.mesh.box((-width / 2, -0.028, z - F - height / 2), (width / 2, -0.002, z - F + height / 2),
               PAINT, WALNUT, faces={'y': dict(texture=texture, colour=(255, 255, 255), fit=True)})
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- holding cell (SW corner)
cell = sets.Set(p, 'holding cell', (0, 0, F), 270, 10)
cm = cell.mesh
CH = H - F  # 2.41 m

# East bar wall at x = CELL_X (-1.15), y = -3.82..-1.15, with doorway at y = -2.18..-1.23 (0.95 m wide!)
# Solid low concrete curb & steel header around south bar section (y = -3.82..-2.18)
cm.box((CELL_X - 0.05, Y0, 0.0), (CELL_X + 0.05, CELL_DOOR_Y0, 0.24), BLOCK_T, (164, 170, 172))
cm.box((CELL_X - 0.05, Y0, 2.08), (CELL_X + 0.05, CELL_Y + 0.05, CH), BLOCK_T, (164, 170, 172))
cm.box((CELL_X - 0.05, Y0, 0.24), (CELL_X + 0.05, CELL_DOOR_Y0, 0.28), STEEL, IRON)
cm.box((CELL_X - 0.05, Y0, 2.04), (CELL_X + 0.05, CELL_DOOR_Y0, 2.08), STEEL, IRON)
cm.box((CELL_X - 0.05, CELL_DOOR_Y0 - 0.05, 0.0), (CELL_X + 0.05, CELL_DOOR_Y0, 2.12), STEEL, IRON)  # hinge/south jamb
cm.box((CELL_X - 0.05, CELL_DOOR_Y1, 0.0), (CELL_X + 0.05, CELL_Y + 0.05, 2.12), STEEL, IRON)         # north corner post
# Cross-rail & vertical iron bars along east section
cm.box((CELL_X - 0.025, Y0, 1.12), (CELL_X + 0.025, CELL_DOOR_Y0, 1.16), STEEL, IRON)
for by in np.arange(Y0 + 0.14, CELL_DOOR_Y0 - 0.05, 0.14):
    cm.rod((CELL_X, float(by), 0.28), (CELL_X, float(by), 2.04), 0.016, STEEL, IRON, sides=6)
# Solid collision wall for east barred section (doorway left open!)
cm.solid((CELL_X - 0.05, Y0, 0.0), (CELL_X + 0.05, CELL_DOOR_Y0, CH))
cm.solid((CELL_X - 0.05, CELL_DOOR_Y1, 0.0), (CELL_X + 0.05, CELL_Y + 0.05, CH))

# North bar wall at y = CELL_Y (-1.15), x = -3.82..-1.15
cm.box((X0, CELL_Y - 0.05, 0.0), (CELL_X + 0.05, CELL_Y + 0.05, 0.24), BLOCK_T, (164, 170, 172))
cm.box((X0, CELL_Y - 0.05, 2.08), (CELL_X + 0.05, CELL_Y + 0.05, CH), BLOCK_T, (164, 170, 172))
cm.box((X0, CELL_Y - 0.05, 0.24), (CELL_X, CELL_Y + 0.05, 0.28), STEEL, IRON)
cm.box((X0, CELL_Y - 0.05, 2.04), (CELL_X, CELL_Y + 0.05, 2.08), STEEL, IRON)
cm.box((X0, CELL_Y - 0.025, 1.12), (CELL_X, CELL_Y + 0.025, 1.16), STEEL, IRON)
for bx in np.arange(X0 + 0.14, CELL_X - 0.05, 0.14):
    cm.rod((float(bx), CELL_Y, 0.28), (float(bx), CELL_Y, 2.04), 0.016, STEEL, IRON, sides=6)
cm.solid((X0, CELL_Y - 0.05, 0.0), (CELL_X + 0.05, CELL_Y + 0.05, CH))

# Official GTA SA police cell bunk and stainless steel combo toilet/sink inside the holding cell
cell.mesh.make()
prop(2603, -2.60, -3.22, 0, z=F + 0.45)       # steel cell bunk along south wall (2.30 x 1.08 m)
prop(2602, -3.44, -1.96, 0, z=F + 0.52)       # stainless combo toilet/sink flat against west wall, facing east

# Swinging steel cell door hinged at south jamb (-1.15, -2.18), leaf runs along +y to -1.23 (fits ±100 deg clear!)
cell_door = p.door('steel', (CELL_X, CELL_DOOR_Y0, F), 90)
hang(CELL_X + 0.055, -1.70, F + 2.24, 0, 'sc_cell', 0.84, 0.16, 'cell_sign')

# ---------------------------------------------------------------------------------------------------- reception & dispatch counter
# Centered facing EAST toward the double front doors (x = 0.60, y = -1.70..1.30 -> 3.00 m long north-south!)
# Set facing=0 puts local -y toward EAST (+x public lobby) and local +y toward WEST (-x staff side), +x toward NORTH.
CTR_X, CTR_Y = 0.60, -0.20
rs = sets.Set(p, 'dispatch counter', (CTR_X, CTR_Y, F), 0, 20)
rm = rs.mesh
# Front paneled oak desk body (3.00 m long, 0.72 m deep, 0.96 m high top for public counter)
rm.box((-1.50, -0.34, 0.0), (1.50, 0.34, 0.88), PANEL_T, (214, 184, 142))
rm.box((-1.52, -0.36, 0.0), (1.52, -0.32, 0.10), PAINT, IRON)
for u in (-1.10, -0.36, 0.36, 1.10):
    rm.box((u - 0.30, -0.36, 0.16), (u + 0.30, -0.33, 0.78), PANEL_T, (176, 138, 96))
# Countertop + raised public writing ledge on front edge
rm.box((-1.54, -0.38, 0.88), (1.54, 0.38, 0.93), PANEL_T, (226, 198, 158))
rm.box((-1.54, -0.38, 0.93), (1.54, -0.10, 1.06), PANEL_T, (186, 148, 104))
rm.box((-1.56, -0.40, 1.06), (1.56, -0.06, 1.10), PANEL_T, (232, 206, 168))
# Desk items: service bell, open duty logbook, stack of forms, dispatch radio box with antenna
rm.rod((0.72, -0.22, 1.10), (0.72, -0.22, 1.15), 0.048, STEEL, BRASS, sides=10)
rm.rod((0.72, -0.22, 1.15), (0.72, -0.22, 1.168), 0.014, STEEL, GOLD, sides=8)
rm.box((-0.18, -0.32, 1.10), (0.16, -0.10, 1.116), PAINT, (242, 238, 226))       # open logbook
rm.box((-0.16, -0.30, 1.116), (-0.02, -0.12, 1.122), PAINT, (216, 212, 200))
rm.box((-1.10, -0.28, 1.10), (-0.82, -0.12, 1.125), PAINT, (238, 234, 220))      # report forms
# 1992 dispatch base radio on staff side
rm.box((0.92, 0.02, 0.93), (1.28, 0.28, 1.09), STEEL, (64, 68, 72))
rm.box((0.95, -0.005, 0.98), (1.16, 0.02, 1.05), PAINT, (42, 92, 68))            # amber/green freq readout
rm.rod((1.22, 0.22, 1.09), (1.22, 0.22, 1.48), 0.008, STEEL, (186, 190, 196), sides=6)  # whip antenna
# Nameplate on top facing lobby
rm.box((-0.64, -0.38, 1.10), (-0.32, -0.35, 1.21), PAINT, WALNUT,
       faces={'y': dict(texture='sc_name', colour=(255, 255, 255), fit=True)})
rm.solid((-1.54, -0.38, 0.0), (1.54, 0.38, 1.10))
rs.occupies((-1.54, -0.38, 0.0), (1.54, 0.38, 1.50))
rm.make()

# Telephone on counter (staff side facing clerk at west) + coffee mug
sets.telephone(p, (CTR_X - 0.14, CTR_Y + 0.55, F + 0.93), 180, (54, 58, 62), seed=22)
sets.cup(p, (CTR_X - 0.14, CTR_Y - 0.72, F + 0.93), 180, (240, 234, 222), mug=True, seed=23)

# ---------------------------------------------------------------------------------------------------- lobby (east side, clear of door swing!)
# Front door leaves swing inward from x=3.90 down to x=2.95, sweeping y=-1.98..+1.82.
# Rubber entrance mat inside the doors
mats = sets.Set(p, 'doormat', (0, 0, 0), 270, 30)
mats.mesh.face([(2.72, -1.04, F + 0.005), (3.74, -1.04, F + 0.005),
                (3.74, 0.88, F + 0.005), (2.72, 0.88, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Two steel waiting chairs (1722 off_chairnu, box collision, front is +y -> facing=0 turns +y to -x west toward counter!)
prop(1722, 3.38, -2.55, 0)
prop(1722, 3.38, -3.28, 0)
prop(2613, 3.45, -2.02, 0)                      # police wastebin clear of door swing!
# Water cooler on NE wall (y=[0,0.51] in model space; facing=180 puts front spigot facing WEST into lobby, back cleanly against X1!)
prop(2002, 3.26, 2.38, 180)
# Potted office plant tucked in NE corner of main block
prop(2001, 3.26, 3.28, 20)

# ---------------------------------------------------------------------------------------------------- coffee & donut nook (south wall, east of cell)
coffee = sets.Set(p, 'coffee bar', (1.15, Y0, F), 90, 40)
km = coffee.mesh
km.box((-0.78, -0.54, 0.0), (0.78, -0.02, 0.80), PANEL_T, (206, 176, 134))
km.box((-0.80, -0.56, 0.0), (0.80, -0.52, 0.09), PAINT, IRON)
for dx in (-0.38, 0.38):
    km.box((dx - 0.33, -0.555, 0.14), (dx + 0.33, -0.53, 0.72), PANEL_T, (176, 140, 100))
    km.box((dx - 0.02, -0.57, 0.42), (dx + 0.02, -0.55, 0.56), STEEL, BRASS)
km.box((-0.82, -0.58, 0.80), (0.82, -0.02, 0.84), PAINT, (228, 224, 214))
# Ring King Donuts box (one cute Fort Carson local detail!)
km.box((0.12, -0.46, 0.84), (0.64, -0.14, 0.94), PAINT, (244, 198, 206),
       faces={'z': dict(texture='sc_donutbox', colour=(255, 255, 255), fit=True)})
km.solid((-0.82, -0.58, 0.0), (0.82, 0.0, 0.84))
coffee.occupies((-0.82, -0.58, 0.0), (0.82, 0.0, 1.35))
km.make()

prop(2500, 0.72, Y0 + 0.28, 90, z=F + 0.84, collide=False)   # coffee brewer
sets.cup(p, (1.02, Y0 + 0.36, F + 0.84), 0, (242, 238, 226), mug=True, seed=41)
sets.cup(p, (1.14, Y0 + 0.22, F + 0.84), 30, (62, 86, 114), mug=True, seed=42)

# ---------------------------------------------------------------------------------------------------- west records & evidence wall
# All oriented facing=0 (front faces EAST +x into the room), spaced cleanly with zero wall clip!
prop(2608, X0 + 0.30, 0.52, 0)          # police evidence/gear shelf (y = -0.42..1.46)
prop(2610, X0 + 0.40, 1.92, 0)          # tall police filing cabinet (y = 1.67..2.17)
prop(2609, X0 + 0.40, 2.52, 0)          # police filing cabinet (y = 2.29..2.75)
prop(2332, X0 + 0.46, 3.30, 0)          # heavy steel evidence safe (y = 2.86..3.74)
prop(2613, X0 + 0.26, -0.78, 0)         # wastebin

# ---------------------------------------------------------------------------------------------------- sunlit north wing (Sheriff's office)
# Navy-and-burgundy woven rug centered under the Sheriff's desk (clear of walls & windows)
rug_s = sets.Set(p, 'office rug', (0.0, 5.85, F), 270, 50)
rug_s.mesh.face([(-1.45, -1.25, 0.005), (1.45, -1.25, 0.005),
                 (1.45, 1.25, 0.005), (-1.45, 1.25, 0.005)],
                (0, 0, 1), RUG_T, fit=True)
rug_s.mesh.make()

# Sheriff's police desk with monitor (2605 polce_desk1: facing=90 puts kneehole/drawers/monitor facing NORTH toward Sheriff!)
prop(2605, 0.0, 6.02, 90, z=F + 0.40, drop_first=False)
# Sheriff's swivel chair (2356 police_off_chair, front is +y -> facing=90 faces -y south toward desk!)
prop(2356, 0.05, 6.80, 90)
# Two visitor chairs in front of desk (1722 off_chairnu, box collision, front is +y -> facing=270 faces +y north toward Sheriff!)
prop(1722, -0.58, 4.62, 270)
prop(1722, 0.58, 4.62, 270)
# Small filing cabinet in NE corner of wing (y=[0,0.50]; facing=270 puts front south toward room, clear of both windows!)
prop(2000, WX1 - 0.30, WY1 - 0.54, 270)
# Wastebin in NW corner of wing (clear of west & north windows!)
prop(2613, WX0 + 0.25, WY1 - 0.25, 0)
# Small telephone + coffee mug on Sheriff's desk (open west side, clear of computer monitor)
sets.telephone(p, (-0.62, 5.96, F + 0.82), 90, (44, 48, 54), seed=52)
sets.cup(p, (-0.34, 6.12, F + 0.82), 40, (240, 234, 222), mug=True, seed=53)

# ---------------------------------------------------------------------------------------------------- wall signs, seal, map, calendar
# Set local normal is (0, -1, 0), which points to `facing`!
hang(X1 - 0.005, 2.52, F + 1.98, 180, SEAL_T, 0.74, 0.74, 'seal')
hang(X1 - 0.005, -2.55, F + 1.62, 180, 'sc_hours', 0.48, 0.48, 'hours')
hang(3.14, Y1 - 0.005, F + 1.56, 270, BOARD_T, 1.12, 0.56, 'board')
hang(1.15, Y0 + 0.005, F + 1.62, 90, CAL_T, 0.52, 0.52, 'calendar')
sets.picture(p, (0.0, WY1, F), 270, image=pictures.state_map((-800, 400), (800, 1800), (512, 384)),
             width=1.24, height=0.86, z=1.52, mount=0.04, frame=WALNUT)
hang(-3.14, Y1 - 0.005, F + 1.56, 270, SEAL_T, 0.62, 0.62, 'seal_w')

# ---------------------------------------------------------------------------------------------------- ceiling lamps
sets.ceiling_lamps(p, (1.15, 0.25, F), 270, H - F, rows=2, columns=2, spacing=(3.2, 3.6), style='panel', colour=(255, 246, 224))
sets.ceiling_lamps(p, (0.0, 5.75, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='shade', colour=(255, 242, 212))
sets.ceiling_lamps(p, (-2.50, -2.50, F), 270, H - F, rows=1, columns=1, spacing=(1.6, 1.6), style='bulb', colour=(236, 232, 210))

# ---------------------------------------------------------------------------------------------------- people (3)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.4), *local(X1, WY1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.StationFortCarson]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

# 1. Country Sheriff (283) seated behind his desk in the north wing, facing south (180)
# 2. Desert Deputy (288) standing behind the reception/dispatch counter, facing east (270)
# 3. Local desert resident (158) seated in the north waiting chair, facing west (90)
CROWD = [
    (283, (0.05, 6.80 - 0.08), 180, 'PED, SEAT_idle'),
    (288, (-0.22, -0.20), 270, 'COP_AMBIENT, Coplook_loop'),
    (158, (3.38 - 0.08, -2.55), 90, 'PED, SEAT_idle'),
]
p.ini += '\n[Crowd.StationFortCarson]\nRadius=45\nCenter=%s\n' % node(0.5, 1.5) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(7.6, DOOR_C, 1.46)
p.opening((X1, DOOR_Y0 + 0.03, F), (4.00, DOOR_Y1 - 0.03, F + DOOR_H - 0.03), axis=0)
p.opening((WX1, EW_WIN_Y[0], EW_WIN_Z[0]), (2.641, EW_WIN_Y[1], EW_WIN_Z[1]), axis=0)
p.opening((-2.641, EW_WIN_Y[0], EW_WIN_Z[0]), (WX0, EW_WIN_Y[1], EW_WIN_Z[1]), axis=0)
p.opening((N_WIN_L[0], WY1, N_WIN_Z[0]), (N_WIN_L[1], 7.805, N_WIN_Z[1]), axis=1)
p.opening((N_WIN_R[0], WY1, N_WIN_Z[0]), (N_WIN_R[1], 7.805, N_WIN_Z[1]), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (2.60, DOOR_C),
    'dispatch counter': (1.40, -0.25),
    'behind counter': (-0.36, -0.25),
    'waiting chairs': (2.30, -2.90),
    'water cooler': (2.65, 2.52),
    'coffee bar': (1.15, -2.55),
    'records shelves': (-2.65, 0.55),
    'filing cabinets': (-2.65, 2.30),
    'cell door outside': (-0.50, -1.70),
    'cell inside': (-2.15, -1.85),
    'sheriff desk front': (0.0, 4.15),
    'sheriff chair': (1.65, 6.40),
}.items()}

EYES = [local(*q) for q in (
    (2.60, DOOR_C, F + 1.65),
    (1.90, -0.25, F + 1.65),
    (1.90, 2.20, F + 1.65),
    (1.90, -2.50, F + 1.65),
    (-0.55, -1.70, F + 1.65),
    (-0.55, 1.50, F + 1.65),
    (-2.30, 0.55, F + 1.65),
    (-2.30, 2.50, F + 1.65),
    (-2.15, -1.85, F + 1.65),
    (0.0, 3.80, F + 1.65),
    (-1.55, 5.75, F + 1.65),
    (1.55, 5.75, F + 1.65),
    (0.0, 6.95, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((16.5, 2.2, 3.1), (4.0, 0.0, 2.9), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.2, 1.4, 20.5), (0.2, 1.42, 1.6), (1280, 800), 54, cut=B.position[2] + 3.55)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((3.35, 0.25, F + 1.62), (-1.80, -0.80, F + 1.05), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-1.40, 2.85, F + 1.62), (0.45, 6.20, F + 1.05), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    cell_view = look((0.55, -2.10, F + 1.55), (-3.10, -2.55, F + 0.90), (1280, 800), 80)
    cell_view.save(os.path.join(folder, 'cell.png'))
    north_out = look((0.0, 15.5, 3.2), (0.0, 7.6, 2.7), (1280, 800), 60)
    north_out.save(os.path.join(folder, 'north_out.png'))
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
