"""Last Drop Warehouse Services in Blueberry: the central sandstone front office of sw_lastdrop.

A 1992 rural freight, parcel drop-off, and unclaimed goods depot built directly behind the recessed
sandstone entrance bay and giant 'LAST DROP Warehouse Services - IT ALL ENDS UP HERE!' sign.
Features:
- Real swinging double glass storefront doors with glazed transom window, matching the exact steps.
- Two real flanking multi-pane industrial windows looking straight into and out of the office.
- Warm terrazzo-concrete floor, walls of wooden boards, and ribbed concrete ceiling with duct and pipes.
- Heavy oak-and-slate parcel service counter with retro register, coffee maker, service bell, and ledger.
- Sorting cubbies, heavy steel parcel racks loaded with taped shipping boxes & stenciled crates,
  and one dry joke on the middle shelf ('UNCLAIMED > 90 DAYS: Box of left boots (1989)').
- Manager's CRT dispatch desk & swivel chair, double steel filing cabinets, closed steel rear
  warehouse door ('WAREHOUSE FLOOR - STAFF ONLY'), wooden freight pallet, mechanical floor parcel
  scale, hand truck, water cooler, oak waiting bench, San Andreas route map, dispatch board, and
  1992 August calendar.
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

p = Place('LastDropBlueberry', 'sw_lastdrop', (208, -47), 101440, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of sw_lastdrop (world-aligned, rotation 0 deg):
# Recessed sandstone entrance bay: outer wall at y = -14.391, piers at x = -4.477..-3.000 and +3.000..+4.484.
# Concrete steps (sw_stairs1) rise from z = 0.00 to z = 0.398 at y = -14.492..-14.391, x = -1.133..+1.141.
F, H = 0.40, 3.65
X0, X1 = -4.25, 4.25        # 8.50 m wide (cleanly behind the sandstone facade bay)
Y0, Y1 = -14.22, -7.22      # 7.00 m deep (59.5 m^2 bustling front office)
OUTER_Y = -14.391

# Exact painted door and window bounds measured from sw_lastdrop (doorkb_1_256):
DOOR_RAW = (-1.133, 1.141, 0.398, 3.133)
DOOR_LEAF_W = 0.95
DOOR_OPEN_H = 2.10
DOOR_CLEAR = (-0.955, 0.955, F, F + DOOR_OPEN_H)   # two 0.95 m shop_narrow leaves meeting at x = 0.00
TRANSOM_Z = (F + DOOR_OPEN_H + 0.045, DOOR_RAW[3])

WIN_L = (-2.594, -1.469, 1.266, 3.133)
WIN_R = (1.477, 2.602, 1.266, 3.133)
WIN_GLASS_Y = -14.32

# ---------------------------------------------------------------------------------------------------- textures


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign_tex(name, size, bg, texts, border=None, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (238, 234, 220)
INK = (34, 36, 38)
SLATE = (48, 72, 86)
SLATE_LT = (94, 114, 122)
AMBER = (196, 126, 44)
RUST = (148, 56, 40)
OAK_DARK = (102, 70, 44)
STEEL_DARK = (52, 58, 64)
STEEL = sets.STEEL
DARK = sets.DARK

# Warm speckled industrial terrazzo-concrete floor tile (clean, realistic, NOT dirt)
rng = np.random.RandomState(21)
fl_arr = np.full((128, 128, 3), (178, 174, 164), dtype=float)
fl_arr += rng.normal(0, 4.5, (128, 128, 1))
# Subtle terrazzo stone flecks
for _ in range(260):
    px, py = rng.randint(2, 125), rng.randint(2, 125)
    c = rng.choice([0, 1, 2])
    col = ((132, 130, 124), (206, 200, 188), (156, 146, 132))[c]
    fl_arr[py:py + 2, px:px + 2] = col
fl_img = Image.fromarray(np.clip(fl_arr, 0, 255).astype(np.uint8))
dfl = ImageDraw.Draw(fl_img)
for g in (0, 64, 127):
    dfl.line((0, g, 127, g), fill=(122, 118, 110), width=1)
    dfl.line((g, 0, g, 127), fill=(122, 118, 110), width=1)
FLOOR_T = p.texture('ld_floor', fl_img, plain=True)

# Subtle cream industrial plaster wall paint
paint_arr = np.random.RandomState(22).normal(232, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('ld_paint', Image.fromarray(np.clip(paint_arr, 0, 255).astype(np.uint8)), plain=True)

# Slate-blue painted lower wainscoting with vertical bead seams
dado_arr = np.zeros((128, 128, 3), dtype=float)
dado_arr[:, :] = (92, 112, 120)
drng = np.random.RandomState(23)
for x in range(0, 128, 16):
    dado_arr[:, x:x + 16] += drng.uniform(-6, 6)
    dado_arr[:, x:x + 1] -= 22
dado_arr += drng.normal(0, 3, (128, 128, 1))
DADO_T = p.texture('ld_dado', Image.fromarray(np.clip(dado_arr, 0, 255).astype(np.uint8)), plain=True)

# Smooth warm walnut countertop texture (no vertical plank grooves)
top_arr = np.full((64, 64, 3), (168, 126, 82), dtype=float)
top_arr += np.random.RandomState(241).normal(0, 2.5, (64, 64, 1))
TOP_T = p.texture('ld_top', Image.fromarray(np.clip(top_arr, 0, 255).astype(np.uint8)), plain=True)

# Warm oak/walnut wood grain for counter panels, bench, sorting cubbies, sills
orng = np.random.RandomState(24)
oak_arr = np.zeros((128, 128, 3), dtype=float)
oak_arr[:, :] = (154, 112, 72)
for x in range(0, 128, 16):
    oak_arr[:, x:x + 16] += orng.uniform(-9, 9)
    oak_arr[:, x:x + 1] -= 32
oak_arr += orng.normal(0, 3.5, (128, 128, 1))
OAK_T = p.texture('ld_oak', Image.fromarray(np.clip(oak_arr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed charcoal entrance doormat
mat_img = Image.new('RGB', (64, 64), (54, 56, 58))
dm = ImageDraw.Draw(mat_img)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(36, 38, 40))
MAT_T = p.texture('ld_mat', mat_img, plain=True)

# Corrugated kraft shipping box with packing tape & generic white shipping label
box_img = Image.new('RGB', (256, 256), (186, 148, 102))
b_arr = np.asarray(box_img, float) + np.random.RandomState(25).normal(0, 5.5, (256, 256, 1))
box_img = Image.fromarray(np.clip(b_arr, 0, 255).astype(np.uint8))
dbx = ImageDraw.Draw(box_img)
dbx.rectangle((0, 0, 255, 22), fill=(156, 118, 76))       # top tape seam
dbx.rectangle((114, 0, 142, 255), fill=(166, 128, 82))    # vertical packing tape
dbx.rectangle((22, 42, 102, 104), fill=(242, 238, 228), outline=(92, 86, 78), width=2)  # shipping label
dbx.text((62, 56), 'LAST DROP', font=font(11, 'arialbd'), fill=INK, anchor='mm')
dbx.line((30, 70, 94, 70), fill=INK, width=2)
dbx.line((30, 82, 86, 82), fill=(90, 90, 90), width=2)
dbx.line((30, 92, 74, 92), fill=(90, 90, 90), width=2)
# Up arrows stencil
for ax in (188, 214):
    dbx.polygon([(ax, 180), (ax - 9, 198), (ax + 9, 198)], fill=(66, 52, 36))
    dbx.rectangle((ax - 3, 198, ax + 3, 214), fill=(66, 52, 36))
dbx.line((174, 220, 228, 220), fill=(66, 52, 36), width=4)
BOX_T = p.texture('ld_box', box_img)

# Slatted wooden shipping crate with diagonal brace & FRAGILE stencil
crate_img = Image.new('RGB', (256, 256), (196, 162, 114))
dc_t = ImageDraw.Draw(crate_img)
for y in range(0, 256, 32):
    dc_t.line((0, y, 255, y), fill=(134, 102, 66), width=3)
dc_t.polygon([(0, 22), (22, 0), (255, 234), (234, 255)], fill=(178, 144, 96), outline=(120, 90, 56))
dc_t.rectangle((0, 0, 255, 255), outline=(146, 114, 72), width=22)
dc_t.rectangle((48, 104, 208, 152), fill=(212, 178, 128), outline=RUST, width=3)
dc_t.text((128, 128), 'FRAGILE', font=font(28, 'arialbd'), fill=RUST, anchor='mm')
c_arr = np.asarray(crate_img, float) + np.random.RandomState(26).normal(0, 4.5, (256, 256, 1))
CRATE_T = p.texture('ld_crate', Image.fromarray(np.clip(c_arr, 0, 255).astype(np.uint8)))

# Rear warehouse steel double door panel (dark slate steel, portholes, yellow-black hazard stripe)
wh_img = Image.new('RGB', (256, 256), (68, 76, 82))
dw = ImageDraw.Draw(wh_img)
dw.rectangle((4, 4, 251, 251), outline=(42, 48, 52), width=6)
dw.line((128, 0, 128, 255), fill=(28, 32, 36), width=6)
# Porthole windows
for wx in (64, 192):
    dw.rectangle((wx - 22, 42, wx + 22, 92), fill=(42, 52, 58), outline=(112, 118, 124), width=4)
    dw.rectangle((wx - 16, 48, wx + 16, 86), fill=(116, 134, 142))
# Push bars
for wx in (64, 192):
    dw.rectangle((wx - 42, 134, wx + 42, 144), fill=(182, 186, 190))
# Yellow/charcoal hazard band at bottom
for sx in range(-32, 288, 28):
    dw.polygon([(sx, 255), (sx + 14, 255), (sx + 28, 224), (sx + 14, 224)], fill=(214, 168, 42))
    dw.polygon([(sx + 14, 255), (sx + 28, 255), (sx + 42, 224), (sx + 28, 224)], fill=(38, 40, 42))
dw.rectangle((4, 222, 251, 251), outline=(42, 48, 52), width=3)
WH_DOOR_T = p.texture('ld_whdoor', wh_img)

# Freight Dispatch Whiteboard / Schedule
board = Image.new('RGB', (512, 256), (34, 48, 54))
db = ImageDraw.Draw(board)
db.rectangle((8, 8, 503, 247), outline=(168, 124, 68), width=6)
db.text((256, 36), "TODAY'S DISPATCH  -  BLUEBERRY", font=font(24, 'georgiab'), fill=(242, 206, 112), anchor='mm')
db.line((36, 56, 476, 56), fill=(212, 184, 108), width=2)
routes = [
    ('Route 1  -  Los Santos Docks', '08:30  DEPARTED'),
    ('Route 2  -  San Fierro Bay', '11:00  LOADING'),
    ('Route 3  -  Las Venturas', '14:15  SCHEDULED'),
    ('Route 4  -  Palomino Creek', '16:00  SCHEDULED'),
    ('Route 5  -  Dillimore Loop', '17:30  SCHEDULED'),
]
for i, (r, st) in enumerate(routes):
    y = 84 + i * 26
    db.text((44, y), r, font=font(18, 'arialbd'), fill=CREAM, anchor='lm')
    st_col = (146, 212, 152) if 'DEPART' in st else ((242, 206, 112) if 'LOAD' in st else (196, 208, 214))
    db.text((468, y), st, font=font(16, 'arialbd'), fill=st_col, anchor='rm')
db.text((256, 224), 'Have claim slip ready  -  Signature required on freight', font=font(14, 'arial'), fill=(188, 204, 206), anchor='mm')
BOARD_T = p.texture('ld_board', board)

# Clean 1992 August wall calendar
cal = Image.new('RGB', (256, 256), (240, 236, 224))
dcl = ImageDraw.Draw(cal)
dcl.rectangle((0, 0, 255, 74), fill=SLATE)
dcl.text((128, 30), 'BLUEBERRY DEPOT', font=font(20, 'georgiab'), fill=CREAM, anchor='mm')
dcl.text((128, 56), 'AUGUST 1992', font=font(18, 'arialbd'), fill=(242, 206, 112), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dcl.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=RUST if i == 0 else SLATE, anchor='mm')
dcl.line((10, 105, 246, 105), fill=(176, 170, 158), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 19:
            dcl.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RUST, width=2)
        dcl.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dcl.rectangle((2, 2, 253, 253), outline=OAK_DARK, width=4)
CAL_T = p.texture('ld_cal', cal)

# Mechanical floor parcel scale dial (0-200 lb)
dial = Image.new('RGB', (256, 256), (240, 236, 224))
ddl = ImageDraw.Draw(dial)
ddl.ellipse((8, 8, 248, 248), fill=(246, 242, 232), outline=STEEL_DARK, width=10)
for i in range(0, 20):
    ang = math.radians(-225 + i * (270 / 19))
    r0 = 90 if i % 5 == 0 else 98
    ddl.line((128 + r0 * math.cos(ang), 128 + r0 * math.sin(ang),
              128 + 110 * math.cos(ang), 128 + 110 * math.sin(ang)), fill=INK, width=4 if i % 5 == 0 else 2)
# Needle pointing to ~45 lb
nang = math.radians(-225 + 4.3 * (270 / 19))
ddl.line((128, 128, 128 + 86 * math.cos(nang), 128 + 86 * math.sin(nang)), fill=RUST, width=6)
ddl.ellipse((118, 118, 138, 138), fill=STEEL_DARK)
ddl.text((128, 184), 'MAX 200 LB', font=font(20, 'arialbd'), fill=SLATE, anchor='mm')
DIAL_T = p.texture('ld_dial', dial)

# Signs
sign_tex('ld_sign_ctr', (512, 128), SLATE, [
    (0.35, 'LAST DROP', .36, (244, 212, 124)),
    (0.73, 'PARCEL PICK-UP & DROP-OFF', .22, CREAM),
], border=AMBER, face='georgiab')
sign_tex('ld_sign_bk', (512, 128), SLATE, [
    (0.50, 'LAST DROP  -  BLUEBERRY DEPOT', .26, CREAM),
], border=(122, 134, 142), face='arialbd')
sign_tex('ld_sign_wh', (512, 128), (42, 46, 50), [
    (0.5, 'WAREHOUSE FLOOR  -  STAFF ONLY', .32, (242, 198, 64)),
], border=(242, 198, 64), face='arialbd')
sign_tex('ld_hours', (256, 256), CREAM, [
    (0.18, 'LAST DROP', .17, SLATE),
    (0.36, 'HOURS', .14, AMBER),
    (0.54, 'Mon - Fri  7 - 6', .11, INK),
    (0.69, 'Saturday  8 - 2', .11, INK),
    (0.84, 'Sunday  Closed', .10, RUST),
], border=SLATE, face='arialbd')
sign_tex('ld_unclaim', (256, 128), (236, 224, 186), [
    (0.32, 'UNCLAIMED > 90 DAYS', .20, RUST),
    (0.70, 'Box of left boots (1989)', .18, INK),
], border=OAK_DARK, face='arialbd')
sign_tex('ld_tip', (256, 128), CREAM, [
    (0.34, 'PARCEL CHECK-IN', .22, SLATE),
    (0.68, 'Ring bell for service', .19, INK),
], border=AMBER, face='arialbd')

# Wall clock face
clk = Image.new('RGB', (128, 128), (242, 238, 228))
dck = ImageDraw.Draw(clk)
dck.ellipse((4, 4, 123, 123), fill=(246, 244, 236), outline=STEEL_DARK, width=6)
for i in range(12):
    a = math.radians(i * 30 - 90)
    dck.line((64 + 44 * math.cos(a), 64 + 44 * math.sin(a), 64 + 52 * math.cos(a), 64 + 52 * math.sin(a)), fill=INK, width=3)
dck.line((64, 64, 64 + 28 * math.cos(math.radians(30)), 64 + 28 * math.sin(math.radians(30))), fill=INK, width=4)   # ~4:00
dck.line((64, 64, 64 + 40 * math.cos(math.radians(-60)), 64 + 40 * math.sin(math.radians(-60))), fill=INK, width=3) # :05
dck.ellipse((59, 59, 69, 69), fill=RUST)
CLOCK_T = p.texture('ld_clock', clk)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'ld_walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    bands = ((F, H, 'ah_yelplnks', 1.6, (232, 214, 186)),)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for low, high, texture, tile_sz, colour in bands:
        for u0, u1 in zip(cuts, cuts[1:]):
            gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
            z = low
            for g0, g1 in gaps + [(high, high)]:
                z1 = min(g0, high)
                if z1 - z > 0.005:
                    pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                    m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, texture, colour, tile_sz)
                z = max(z, g1)
    # Dark steel skirting and ceiling cornice (no hip-height wainscot break)
    for z0, z1, col, thick in ((F, F + 0.11, STEEL_DARK, 0.02), (H - 0.09, H, (206, 208, 202), 0.025)):
        for u0, u1 in zip(cuts, cuts[1:]):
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
                w0, w1 = sorted((at, at + 0.12 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.15)
# Threshold slab extending cleanly to outer wall plane so zero slit shows at the top step
flat(DOOR_RAW[0] + 0.005, OUTER_Y + 0.005, DOOR_RAW[1] - 0.005, Y0, F, True, FLOOR_T, 1.15)
m.solid((X0 - 0.10, OUTER_Y + 0.01, F - 0.16), (X1 + 0.10, Y1 + 0.10, F))
# Solid step-to-threshold bridge so walking from sw_stairs1 into the room is seamless
m.solid((DOOR_RAW[0], -14.58, F - 0.16), (DOOR_RAW[1], OUTER_Y + 0.04, F))
# Lower step collision tread matching the visible concrete step (z = 0.203) so customers step smoothly up from sidewalk
m.solid((DOOR_RAW[0], -15.62, 0.0), (DOOR_RAW[1], -15.05, 0.20))

south_holes = [(DOOR_RAW[0], DOOR_RAW[1], F, DOOR_RAW[3]), WIN_L, WIN_R]
wall(1, Y0, X0, X1, 1, south_holes)
wall(1, Y1, X0, X1, -1)
wall(0, X0, Y0, Y1, 1)
wall(0, X1, Y0, Y1, -1)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(1, Y1, X0, X1, 1)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(0, X1, Y0, Y1, 1)
m.make()

# ---------------------------------------------------------------------------------------------------- storefront frame, windows & double doors
sets.glass(p)
frames = sets.Set(p, 'ld_windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'ld_panes', (0, 0, 0), 270, 0)


def build_window(x0, x1, z0, z1, pane_y=WIN_GLASS_Y, inner_y=Y0):
    def box(u0, u1, w0, w1, deep=0.035, colour=STEEL_DARK):
        frames.mesh.box((u0, pane_y - deep, w0), (u1, pane_y + deep, w1), PAINT, colour)

    box(x0, x1, z0, z0 + 0.045)
    box(x0, x1, z1 - 0.045, z1)
    box(x0, x0 + 0.045, z0, z1)
    box(x1 - 0.045, x1, z0, z1)
    # Outer architectural steel trim casing sealing the sandstone bevel cleanly (no hairline slits)
    frames.mesh.box((x0 - 0.035, OUTER_Y - 0.025, z0 - 0.035), (x0 + 0.03, OUTER_Y + 0.02, z1 + 0.035), PAINT, STEEL_DARK)
    frames.mesh.box((x1 - 0.03, OUTER_Y - 0.025, z0 - 0.035), (x1 + 0.035, OUTER_Y + 0.02, z1 + 0.035), PAINT, STEEL_DARK)
    frames.mesh.box((x0 - 0.035, OUTER_Y - 0.025, z0 - 0.035), (x1 + 0.035, OUTER_Y + 0.02, z0 + 0.03), PAINT, STEEL_DARK)
    frames.mesh.box((x0 - 0.035, OUTER_Y - 0.025, z1 - 0.03), (x1 + 0.035, OUTER_Y + 0.02, z1 + 0.035), PAINT, STEEL_DARK)
    # Industrial steel muntin grid matching the original painted panes
    mx = (x0 + x1) / 2
    box(mx - 0.018, mx + 0.018, z0 + 0.04, z1 - 0.04, deep=0.024)
    for fz in (0.33, 0.67):
        hz = z0 + fz * (z1 - z0)
        box(x0 + 0.04, x1 - 0.04, hz - 0.015, hz + 0.015, deep=0.024)
    glass.mesh.face([(x0, pane_y, z0), (x1, pane_y, z0), (x1, pane_y, z1), (x0, pane_y, z1)],
                    (0, 1, 0), 'a51_glass', (214, 224, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((x0, pane_y - 0.02, z0), (x1, pane_y + 0.02, z1))
    # Oak interior windowsill
    frames.mesh.box((x0 - 0.05, inner_y, z0 - 0.045), (x1 + 0.05, inner_y + 0.06, z0 + 0.005), OAK_T, (218, 194, 160))


build_window(*WIN_L)
build_window(*WIN_R)

# Dark-steel storefront double door frame & glazed transom window filling DOOR_RAW cleanly around the two shop_narrow leaves
frames.mesh.box((DOOR_RAW[0], OUTER_Y + 0.002, F - 0.01), (DOOR_CLEAR[0], Y0 - 0.002, DOOR_RAW[3]), PAINT, STEEL_DARK, solid=True)
frames.mesh.box((DOOR_CLEAR[1], OUTER_Y + 0.002, F - 0.01), (DOOR_RAW[1], Y0 - 0.002, DOOR_RAW[3]), PAINT, STEEL_DARK, solid=True)
frames.mesh.box((DOOR_CLEAR[0], OUTER_Y + 0.002, F + DOOR_OPEN_H - 0.01), (DOOR_CLEAR[1], Y0 - 0.002, TRANSOM_Z[0]), PAINT, STEEL_DARK, solid=True)
frames.mesh.box((DOOR_CLEAR[0], OUTER_Y + 0.002, DOOR_RAW[3] - 0.05), (DOOR_CLEAR[1], Y0 - 0.002, DOOR_RAW[3] + 0.004), PAINT, STEEL_DARK, solid=True)
# Outer architectural steel trim casing sealing the recessed sandstone bevel cleanly (eliminates hairline corner slits)
frames.mesh.box((DOOR_RAW[0] - 0.04, OUTER_Y - 0.028, F - 0.01), (DOOR_RAW[0] + 0.03, OUTER_Y + 0.015, DOOR_RAW[3] + 0.03), PAINT, STEEL_DARK)
frames.mesh.box((DOOR_RAW[1] - 0.03, OUTER_Y - 0.028, F - 0.01), (DOOR_RAW[1] + 0.04, OUTER_Y + 0.015, DOOR_RAW[3] + 0.03), PAINT, STEEL_DARK)
frames.mesh.box((DOOR_RAW[0] - 0.04, OUTER_Y - 0.028, DOOR_RAW[3] - 0.03), (DOOR_RAW[1] + 0.04, OUTER_Y + 0.015, DOOR_RAW[3] + 0.04), PAINT, STEEL_DARK)
frames.mesh.box((-0.02, WIN_GLASS_Y - 0.025, TRANSOM_Z[0]), (0.02, WIN_GLASS_Y + 0.025, TRANSOM_Z[1] - 0.04), PAINT, STEEL_DARK)
glass.mesh.face([(DOOR_CLEAR[0], WIN_GLASS_Y, TRANSOM_Z[0]), (DOOR_CLEAR[1], WIN_GLASS_Y, TRANSOM_Z[0]),
                 (DOOR_CLEAR[1], WIN_GLASS_Y, TRANSOM_Z[1] - 0.04), (DOOR_CLEAR[0], WIN_GLASS_Y, TRANSOM_Z[1] - 0.04)],
                (0, 1, 0), 'a51_glass', (214, 224, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((DOOR_CLEAR[0], WIN_GLASS_Y - 0.02, TRANSOM_Z[0]), (DOOR_CLEAR[1], WIN_GLASS_Y + 0.02, TRANSOM_Z[1]))

# Closed rear steel warehouse double access door mounted on north wall (x = 0.65..2.85, z = F..F+2.45)
WH_X0, WH_X1, WH_H = 0.65, 2.85, 2.45
frames.mesh.box((WH_X0 - 0.08, Y1 - 0.07, F), (WH_X0, Y1, F + WH_H + 0.08), PAINT, STEEL_DARK)
frames.mesh.box((WH_X1, Y1 - 0.07, F), (WH_X1 + 0.08, Y1, F + WH_H + 0.08), PAINT, STEEL_DARK)
frames.mesh.box((WH_X0 - 0.08, Y1 - 0.07, F + WH_H), (WH_X1 + 0.08, Y1, F + WH_H + 0.08), PAINT, STEEL_DARK)
frames.mesh.box((WH_X0, Y1 - 0.04, F), (WH_X1, Y1, F + WH_H), WH_DOOR_T, (255, 255, 255), fit=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# Two real swinging glass storefront doors meeting cleanly in the center (push bar across whole leaf!)
door_l = p.door('shop_narrow', (-0.955, WIN_GLASS_Y, F), 0)
door_r = p.door('shop_narrow', (0.955, WIN_GLASS_Y, F), 180)

# ---------------------------------------------------------------------------------------------------- cut sw_lastdrop
parts = []
vis_holes = [
    ((DOOR_RAW[0], OUTER_Y - 0.02, DOOR_RAW[2]), (DOOR_RAW[1], Y0 + 0.02, DOOR_RAW[3])),
    ((WIN_L[0], OUTER_Y - 0.02, WIN_L[2]), (WIN_L[1], Y0 + 0.02, WIN_L[3])),
    ((WIN_R[0], OUTER_Y - 0.02, WIN_R[2]), (WIN_R[1], Y0 + 0.02, WIN_R[3])),
]
col_holes = [
    ((DOOR_RAW[0], -14.56, F + 0.01), (DOOR_RAW[1], Y0 + 0.02, DOOR_RAW[3])),
    ((WIN_L[0], -14.56, WIN_L[2]), (WIN_L[1], Y0 + 0.02, WIN_L[3])),
    ((WIN_R[0], -14.56, WIN_R[2]), (WIN_R[1], Y0 + 0.02, WIN_R[3])),
]

ROOM = ((X0 - 0.02, Y0 - 0.02, 0.005), (X1 + 0.02, Y1 + 0.02, H + 0.12))
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
STONE_UV = 0.25
door_frame = cut.frame((DOOR_RAW[0], OUTER_Y, DOOR_RAW[2] - 0.02), (DOOR_RAW[1], Y0, DOOR_RAW[3]), 1, 'ws_sandstone2', uv=STONE_UV)
# Remove the doorway bottom sill face sitting 0.022 m below our threshold slab to prevent floor z-fighting
door_frame = cut.part(door_frame, (DOOR_RAW[0] - 0.01, OUTER_Y - 0.01, DOOR_RAW[2] - 0.04), (DOOR_RAW[1] + 0.01, Y0 + 0.01, DOOR_RAW[2] - 0.005))
parts.append(door_frame)
parts.append(cut.frame((WIN_L[0], OUTER_Y, WIN_L[2]), (WIN_L[1], Y0, WIN_L[3]), 1, 'ws_sandstone2', uv=STONE_UV))
parts.append(cut.frame((WIN_R[0], OUTER_Y, WIN_R[2]), (WIN_R[1], Y0, WIN_R[3]), 1, 'ws_sandstone2', uv=STONE_UV))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
# sw_lastdrop occluder covers the whole building and would hide the interior in-game
p.map_lines.append('NoOccluder=208.0, -48.3354, -0.68824')
p.explain('sw_warewinx4 is still painted glass',
          'these industrial windows belong to the closed warehouse wings beside and behind the front sandstone office bay')

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'prop %d %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def shipping_box(mesh, cx, cy, z, w, d, h, tex=BOX_T, col=(255, 255, 255)):
    mesh.box((cx - w / 2, cy - d / 2, z), (cx + w / 2, cy + d / 2, z + h), tex, col, fit=True)


# ---------------------------------------------------------------------------------------------------- main parcel counter
# Runs E-W from x = -2.25 to +2.25 (4.50 m wide!), centered at y = -10.50 (front customer face at -10.88, clerk at -10.12)
# In kit/sets.py, facing=270 leaves Set axes aligned with building axes (-y faces south toward customers).
CTR_X, CTR_Y = 0.0, -10.50
cs = sets.Set(p, 'ld_counter', (CTR_X, CTR_Y, F), 270, 10)
cm = cs.mesh
cm.box((-2.25, -0.36, 0.0), (2.25, 0.34, 0.89), DADO_T, (186, 200, 206))
cm.box((-2.26, -0.38, 0.0), (2.26, -0.35, 0.11), PAINT, STEEL_DARK)
for ux in (-1.75, -0.90, -0.05, 0.80, 1.65):
    cm.box((ux - 0.34, -0.385, 0.18), (ux + 0.34, -0.355, 0.80), OAK_T, (194, 152, 104))
cm.box((-2.30, -0.42, 0.89), (2.30, 0.38, 0.94), TOP_T, (226, 206, 176))
# Low privacy/parcel lip on right half (x = 0.45..2.18) with amber edge trim
cm.box((0.42, -0.42, 0.94), (2.20, -0.36, 1.00), PAINT, STEEL_DARK)
# Parcel check-in brass bell + counter sign facing customers (-y)
cm.rod((-0.88, -0.22, 0.94), (-0.88, -0.22, 0.995), 0.048, STEEL, (214, 178, 82), sides=10)
cm.rod((-0.88, -0.22, 0.995), (-0.88, -0.22, 1.01), 0.014, STEEL, (226, 192, 96), sides=8)
cm.box((-0.72, -0.34, 0.94), (-0.36, -0.31, 1.12), PAINT, STEEL_DARK,
       faces={'y': dict(texture='ld_tip', colour=(255, 255, 255), fit=True)})
# Two parcels waiting for pickup on the left end of the counter
shipping_box(cm, -1.78, -0.04, 0.94, 0.42, 0.32, 0.24)
shipping_box(cm, -1.32, 0.02, 0.94, 0.28, 0.26, 0.16, col=(242, 238, 228))
# Clipboard & manifest ledger in front of clerk
cm.box((0.02, -0.24, 0.94), (0.34, 0.02, 0.96), TOP_T, (186, 146, 98))
cm.box((0.05, -0.21, 0.96), (0.31, -0.01, 0.97), PAINT, CREAM)
# Tape dispenser & rubber stamp pad
cm.box((1.22, -0.18, 0.94), (1.38, -0.02, 1.01), PAINT, STEEL_DARK)
cm.rod((1.30, -0.10, 1.01), (1.30, -0.10, 1.025), 0.045, PAINT, (216, 186, 118), sides=8)
cm.solid((-2.28, -0.42, 0), (2.28, 0.38, 0.94))
cs.occupies((-2.28, -0.42, 0), (2.28, 0.38, 1.16))
cm.make()

# Retro 1980s/90s register (facing 90 puts keys toward +y north / clerk!)
sets.till(p, (0.95, CTR_Y + 0.14, F + 0.94), 90, kind='retro', seed=10)
# Office coffee brewer on the east end of counter (facing=90 puts carafe toward clerk +y north!) + 2 mugs
prop(2500, 1.98, CTR_Y + 0.10, 90, z=F + 0.94, collide=False)
sets.cup(p, (1.52, CTR_Y + 0.06, F + 0.94), 270, (242, 236, 224), mug=True, seed=11)
sets.cup(p, (1.66, CTR_Y - 0.14, F + 0.94), 270, (86, 118, 134), mug=True, seed=12)

# ---------------------------------------------------------------------------------------------------- west wall: heavy parcel racks + waiting bench
# Heavy 3-bay industrial parcel rack along west wall (x = -4.25..-3.65, y = -10.50..-7.35)
rack = sets.Set(p, 'ld_rack', (X0, -8.92, F), 270, 20)
rm = rack.mesh
RW = 3.00   # along y (-1.50..+1.50)
RD = 0.58   # along x (0..0.58)
for py in (-1.48, -0.50, 0.50, 1.48):
    for px in (0.04, RD - 0.04):
        rm.box((px - 0.025, py - 0.025, 0.0), (px + 0.025, py + 0.025, 2.15), STEEL, STEEL_DARK)
for sz in (0.14, 0.78, 1.38, 1.98):
    rm.box((0.02, -1.50, sz), (RD, 1.50, sz + 0.035), OAK_T, (192, 158, 114))
# Loaded boxes & stenciled crates across all 4 tiers (resting cleanly ON shelf tops!)
# Tier 0 (z = 0.175): heavy wooden crates & large cartons
shipping_box(rm, 0.30, -1.04, 0.175, 0.48, 0.56, 0.50, CRATE_T)
shipping_box(rm, 0.30, -0.02, 0.175, 0.48, 0.62, 0.48)
shipping_box(rm, 0.30, 0.98, 0.175, 0.46, 0.58, 0.52, CRATE_T)
# Tier 1 (z = 0.815): taped cartons + the ONE joke label ("Box of left boots (1989)")
shipping_box(rm, 0.30, -1.10, 0.815, 0.42, 0.44, 0.38)
shipping_box(rm, 0.30, -0.02, 0.815, 0.44, 0.52, 0.34, col=(238, 224, 198))
rm.box((0.52, -0.26, 0.91), (0.535, 0.22, 1.09), PAINT, (236, 224, 186),
       faces={'x': dict(texture='ld_unclaim', colour=(255, 255, 255), fit=True)})
shipping_box(rm, 0.30, 0.92, 0.815, 0.42, 0.40, 0.44)
# Tier 2 (z = 1.415): smaller parcels & bundles
shipping_box(rm, 0.29, -1.14, 1.415, 0.38, 0.36, 0.32)
shipping_box(rm, 0.29, -0.74, 1.415, 0.34, 0.34, 0.24, col=(226, 206, 174))
shipping_box(rm, 0.29, -0.02, 1.415, 0.40, 0.48, 0.40, CRATE_T)
shipping_box(rm, 0.29, 0.82, 1.415, 0.36, 0.36, 0.30)
shipping_box(rm, 0.29, 1.24, 1.415, 0.36, 0.34, 0.38)
# Tier 3 (z = 2.015): top overflow boxes
shipping_box(rm, 0.30, -0.96, 2.015, 0.44, 0.56, 0.44)
shipping_box(rm, 0.30, 0.14, 2.015, 0.42, 0.50, 0.42)
shipping_box(rm, 0.30, 1.02, 2.015, 0.44, 0.56, 0.38, CRATE_T)
rm.solid((0.0, -1.50, 0.0), (RD, 1.50, 2.15))
rack.occupies((0.0, -1.50, 0.0), (RD, 1.50, 2.48))
rm.make()

# Oak & steel waiting bench along the front-west wall (x = -4.25..-3.65, y = -13.05..-11.25), clear of WIN_L!
bench = sets.Set(p, 'ld_bench', (X0 + 0.34, -12.15, F), 270, 25)
bm = bench.mesh
for ly in (-0.82, 0.0, 0.82):
    bm.box((-0.24, ly - 0.03, 0.0), (0.24, ly + 0.03, 0.42), STEEL, STEEL_DARK)
    bm.box((-0.26, ly - 0.03, 0.42), (-0.18, ly + 0.03, 0.90), STEEL, STEEL_DARK)
for sx in (-0.14, -0.02, 0.10, 0.22):
    bm.box((sx - 0.045, -0.90, 0.42), (sx + 0.045, 0.90, 0.46), TOP_T, (206, 168, 122))
for sz in (0.58, 0.72, 0.86):
    bm.box((-0.22, -0.90, sz - 0.045), (-0.16, 0.90, sz + 0.045), TOP_T, (198, 160, 114))
bm.solid((-0.26, -0.90, 0.0), (0.27, 0.90, 0.90))
bench.occupies((-0.26, -0.90, 0.0), (0.27, 0.90, 0.95))
bm.make()

# Small oak side table beside the bench with shipping forms & coffee mug
stab = sets.Set(p, 'ld_sidetab', (X0 + 0.30, -10.90, F), 270, 26)
sm_t = stab.mesh
sm_t.box((-0.22, -0.24, 0.48), (0.22, 0.24, 0.52), TOP_T, (216, 182, 138))
for lx in (-0.19, 0.15):
    for ly in (-0.21, 0.17):
        sm_t.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.48), STEEL, STEEL_DARK)
sm_t.box((-0.14, -0.14, 0.52), (0.12, 0.10, 0.55), PAINT, CREAM)
sm_t.solid((-0.22, -0.24, 0.0), (0.22, 0.24, 0.52))
stab.occupies((-0.22, -0.24, 0.0), (0.22, 0.24, 0.65))
sm_t.make()
sets.cup(p, (X0 + 0.40, -10.76, F + 0.52), 270, (186, 118, 48), mug=True, seed=27)

# Potted plant tucked cleanly in the front-west corner (clear of WIN_L)
prop(2253, X0 + 0.42, Y0 + 0.42, 270)

# ---------------------------------------------------------------------------------------------------- east wall: scale, hand truck, water cooler, filings & pallet
# Mechanical industrial floor parcel scale near front-right corner (x = 3.45, y = -13.20, clear of WIN_R!)
scale = sets.Set(p, 'ld_scale', (3.45, -13.20, F), 270, 30)
scm = scale.mesh
scm.box((-0.38, -0.38, 0.0), (0.38, 0.38, 0.11), STEEL, (76, 82, 88))
scm.box((-0.33, -0.33, 0.11), (0.33, 0.33, 0.13), STEEL, (164, 168, 172))
# Upright dial column on east side (+x), dial face looking WEST (-x) toward customers
scm.box((0.28, -0.07, 0.11), (0.38, 0.07, 1.32), STEEL, SLATE)
scm.box((0.21, -0.24, 1.24), (0.39, 0.24, 1.72), STEEL, STEEL_DARK,
        faces={'-x': dict(texture='ld_dial', colour=(255, 255, 255), fit=True)})
# Parcel sitting on the scale being weighed!
shipping_box(scm, -0.04, 0.0, 0.13, 0.40, 0.36, 0.30)
scm.solid((-0.38, -0.38, 0.0), (0.39, 0.38, 1.72))
scale.occupies((-0.38, -0.38, 0.0), (0.39, 0.38, 1.75))
scm.make()

# Steel two-wheel hand truck / dolly leaning against east wall with a strapped box
dolly = sets.Set(p, 'ld_dolly', (X1 - 0.32, -12.25, F), 270, 31)
dm_t = dolly.mesh
dm_t.box((-0.24, -0.22, 0.0), (0.16, 0.22, 0.03), STEEL, (162, 62, 42))         # steel nose plate
for wy in (-0.23, 0.23):
    dm_t.rod((0.18, wy - 0.03, 0.11), (0.18, wy + 0.03, 0.11), 0.11, PAINT, (36, 36, 38), sides=10)
    dm_t.rod((0.18, wy, 0.03), (0.24, wy, 1.22), 0.02, STEEL, (162, 62, 42), sides=6)
for hz in (0.35, 0.68, 1.00):
    dm_t.box((0.18, -0.23, hz), (0.23, 0.23, hz + 0.035), STEEL, (162, 62, 42))
shipping_box(dm_t, -0.02, 0.0, 0.03, 0.34, 0.38, 0.42)
dm_t.solid((-0.24, -0.26, 0.0), (0.26, 0.26, 1.22))
dolly.occupies((-0.24, -0.26, 0.0), (0.26, 0.26, 1.25))
dm_t.make()

# Office water cooler (2002 water_coolnu: y=[0.01,0.51] -> facing 180 puts +y back against +x east wall!)
prop(2002, X1 - 0.54, -11.40, 180)

# Small office wastebin next to water cooler
bin_s = sets.Set(p, 'ld_bin', (X1 - 0.24, -10.82, F), 270, 32)
bin_s.mesh.rod((0, 0, 0), (0, 0, 0.46), 0.16, STEEL, STEEL_DARK, sides=10, end_radius=0.19)
bin_s.mesh.rod((0, 0, 0.44), (0, 0, 0.47), 0.16, PAINT, (32, 34, 38), sides=10)
bin_s.mesh.solid((-0.19, -0.19, 0), (0.19, 0.19, 0.47))
bin_s.occupies((-0.19, -0.19, 0), (0.19, 0.19, 0.50))
bin_s.mesh.make()

# Double & single steel filing cabinets along mid-east wall (y=[0,0.50] -> facing 180 puts back at +x east wall!)
prop(2007, X1 - 0.53, -9.85, 180)
prop(2000, X1 - 0.53, -9.00, 180)

# Stacked wooden freight pallet in north-east corner (x = 3.55, y = -7.98)
pallet = sets.Set(p, 'ld_pallet', (3.55, -7.98, F), 270, 35)
plm = pallet.mesh
for py in (-0.54, 0.0, 0.54):
    plm.box((-0.60, py - 0.05, 0.0), (0.60, py + 0.05, 0.10), OAK_T, (176, 138, 92))
for px in (-0.48, -0.24, 0.0, 0.24, 0.48):
    plm.box((px - 0.09, -0.60, 0.10), (px + 0.09, 0.60, 0.135), OAK_T, (192, 152, 102))
shipping_box(plm, -0.24, -0.22, 0.135, 0.56, 0.56, 0.54, CRATE_T)
shipping_box(plm, 0.30, -0.18, 0.135, 0.44, 0.52, 0.46)
shipping_box(plm, -0.08, 0.30, 0.135, 0.64, 0.44, 0.40)
shipping_box(plm, -0.22, -0.20, 0.675, 0.44, 0.42, 0.36)
shipping_box(plm, 0.22, 0.22, 0.535, 0.38, 0.38, 0.34, col=(238, 224, 198))
plm.solid((-0.60, -0.60, 0.0), (0.60, 0.60, 1.05))
pallet.occupies((-0.60, -0.60, 0.0), (0.60, 0.60, 1.08))
plm.make()

# ---------------------------------------------------------------------------------------------------- behind counter: dispatcher desk, chair & sorting cubbies
# Dispatcher desk with CRT computer (2008 officedesk1: screen at -y -> facing 90 puts screen toward +y north / chair!)
# Placed at (-1.03, -8.58) -> x in [-2.53, -0.55], y in [-9.10, -8.23]: >1.0 m aisle to counter AND >1.0 m behind!
prop(2008, -1.03, -8.58, 90)
# Swivel chair (1714 kb_swivelchair1: front at -y -> facing 270 faces the desk CRT screen!)
# Placed at (-1.55, -7.65) — clear of desk (-8.23) and north wall (-7.22)!
prop(1714, -1.55, -7.65, 270)

# Compact wall-mounted mail/parcel sorting cubby shelf on north wall behind desk (x = -3.15..-0.45, z = 1.48..2.22)
cubby = sets.Set(p, 'ld_cubby', (-1.80, Y1 - 0.18, F), 270, 40)
cbm = cubby.mesh
for cz in (1.48, 1.82, 2.16):
    cbm.box((-1.35, -0.18, cz), (1.35, 0.18, cz + 0.03), OAK_T, (198, 162, 118))
for cx in (-1.35, -0.68, 0.0, 0.68, 1.35):
    cbm.box((cx - 0.02, -0.175, 1.48), (cx + 0.02, 0.18, 2.19), OAK_T, (186, 148, 104))
# Small folded parcels & mail stacks inside cubbies
for cx, cz, w, h, col in (
    (-1.05, 1.51, 0.36, 0.22, (242, 236, 222)), (-0.34, 1.51, 0.42, 0.18, (186, 148, 102)),
    (0.34, 1.51, 0.34, 0.24, (226, 214, 188)), (1.00, 1.51, 0.44, 0.20, (192, 152, 106)),
    (-0.98, 1.85, 0.40, 0.16, (186, 148, 102)), (0.34, 1.85, 0.40, 0.22, (240, 234, 218)),
):
    cbm.box((cx - w / 2, -0.14, cz), (cx + w / 2, 0.12, cz + h), BOX_T if col[0] < 200 else PAINT, col, fit=True)
cbm.solid((-1.37, -0.18, 1.48), (1.37, 0.18, 2.19))
cbm.make()

# ---------------------------------------------------------------------------------------------------- signs, map, dispatch board, clock, calendar, doormat
def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'ld_s_' + name, (x, y, F), facing, 16)
    q = [(-width / 2, -0.02, z - F - height / 2), (width / 2, -0.02, z - F - height / 2),
         (width / 2, -0.02, z - F + height / 2), (-width / 2, -0.02, z - F + height / 2)]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# Overhead depot sign facing south above the parcel counter (raised so rear warehouse door sign stays legible!)
hang(0.0, CTR_Y, 3.06, 270, 'ld_sign_ctr', 2.20, 0.48, 'ctr')
# Back-side panel + subtle rear sign so workers behind the counter see a finished sign
back_s = sets.Set(p, 'ld_s_ctrb', (0.0, CTR_Y, F), 270, 17)
back_s.mesh.box((-1.11, -0.015, 2.81 - F), (1.11, 0.03, 3.31 - F), PAINT, STEEL_DARK)
back_s.mesh.face([(-1.10, 0.032, 2.82 - F), (1.10, 0.032, 2.82 - F), (1.10, 0.032, 3.30 - F), (-1.10, 0.032, 3.30 - F)],
                 (0, 1, 0), 'ld_sign_bk', uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.0)
for rx in (-0.85, 0.85):
    back_s.mesh.rod((rx, 0.005, 3.31 - F), (rx, 0.005, H - F), 0.018, STEEL, STEEL_DARK, sides=6)
back_s.mesh.make()

# Sign above rear steel warehouse door (facing south: 270)
hang((WH_X0 + WH_X1) / 2, Y1 - 0.02, F + WH_H + 0.24, 270, 'ld_sign_wh', 1.96, 0.34, 'wh')
# Dispatch whiteboard on east wall above filing cabinets (facing west: 180 -> -y faces -x!)
hang(X1 - 0.01, -9.45, 2.38, 180, BOARD_T, 1.54, 0.78, 'board')
# Entrance hours sign on south inner wall beside right window (facing north: 90 -> -y faces +y!)
hang(3.42, Y0 + 0.02, 2.15, 90, 'ld_hours', 0.48, 0.48, 'hours')
# 1992 August calendar on west wall beside the waiting bench (facing east: 0 -> -y faces +x!)
hang(X0 + 0.01, -10.85, 2.05, 0, CAL_T, 0.52, 0.52, 'cal')
# Wall clock centered high on north wall between desk and door (facing south: 270)
hang(0.05, Y1 - 0.02, 3.05, 270, CLOCK_T, 0.42, 0.42, 'clock')

# Real San Andreas route map mounted on the west wall above the oak waiting bench (facing east: 0!)
sets.picture(p, (X0, -12.15, F), 0, image=pictures.state_map((-200, -1100), (1600, 300), (512, 384)),
             width=1.28, height=0.92, z=1.78, mount=0.04, frame=OAK_DARK)

# Wide ribbed doormat inside the double glass doors (flat, zero collision)
mats = sets.Set(p, 'ld_mats', (0, 0, 0), 270, 70)
mats.mesh.face([(-1.05, Y0 + 0.04, F + 0.005), (1.05, Y0 + 0.04, F + 0.005),
                (1.05, Y0 + 0.92, F + 0.005), (-1.05, Y0 + 0.92, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Bare poured concrete warehouse ceiling with shallow ribs, galvanized duct and steel utility pipes
sets.ceiling(p, (X0, Y0), (X1, Y1), H, style='concrete', colour=(236, 232, 224), seed=14)
# Twin fluorescent industrial strip lamps centered neatly in the bays between the ceiling ribs (x = -1.425, +1.425)
sets.ceiling_lamps(p, (0.0, -10.65, F), 270, H - F, rows=2, columns=2, spacing=(2.85, 3.40), style='tube', colour=(242, 248, 238))

# ---------------------------------------------------------------------------------------------------- people (3 regulars + 1 visiting customer)
# Clerk: 101, a man in everyday clothes, standing behind counter facing south (180)
CLERK = (0.20, -9.60)
PAY = (0.20, -11.45)
NODES = [
    (0.0, -16.20),    # 1 outside steps on sidewalk
    (0.0, -13.10),    # 2 just inside double doors
    (0.0, -11.85),    # 3 main lobby center
    (0.20, -11.45),   # 4 pay / pickup spot at counter
    (2.15, -12.80),   # 5 browse near parcel scale
    (-2.15, -12.10),  # 6 browse near route map / bench
    (-1.60, -11.50),  # 7 counter pickup end
]
LINKS = '1-2,2-3,3-4,3-5,3-6,3-7,4-7'
EXITS = [(-14.5, -16.2), (14.5, -16.2)]   # out of sight down the sidewalk past the building corners
SPOTS = [(5, 90), (6, 270), (7, 0)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y, z=F + 1.0):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, -0.4), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.LastDropBlueberry]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.LastDropBlueberry]
Center=%s
Radius=45
PickRadius=30
Max=1
Interval=25,50
Clerk=101, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (box, ANGLE % 360, node(0.0, -10.8), *local(*CLERK, F + 1.0), turn(180), node(*EXITS[0], 1.0), node(*EXITS[1], 1.0),
       '\n'.join('Node%d=%s' % (i + 1, node(*q, 1.0 if i == 0 else F + 1.0)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(0))

CROWD = [
    # Local farmer waiting for his parcel on the oak bench (facing east into lobby)
    (158, (X0 + 0.56, -12.15), 270, 'PED, SEAT_idle'),
    # Warehouse worker in coveralls checking the parcel pallet in the east back corner
    (50, (2.60, -8.35), 290, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.LastDropBlueberry]\nRadius=45\nCenter=%s\n' % node(0.0, -10.8) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(0.0, -16.8, 0.4)
p.opening((DOOR_CLEAR[0] + 0.03, OUTER_Y, F), (DOOR_CLEAR[1] - 0.03, Y0, F + DOOR_OPEN_H - 0.03), axis=1)
p.opening((DOOR_CLEAR[0], OUTER_Y, TRANSOM_Z[0]), (DOOR_CLEAR[1], Y0, TRANSOM_Z[1]), axis=1)
p.opening((WIN_L[0], OUTER_Y, WIN_L[2]), (WIN_L[1], Y0, WIN_L[3]), axis=1)
p.opening((WIN_R[0], OUTER_Y, WIN_R[2]), (WIN_R[1], Y0, WIN_R[3]), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (0.0, -13.10),
    'counter front': PAY,
    'parcel pickup': (-1.55, -11.45),
    'behind counter': CLERK,
    'west rack': (-3.10, -8.90),
    'waiting bench': (-3.00, -12.15),
    'parcel scale': (2.45, -13.15),
    'water cooler': (3.15, -11.40),
    'east pallet': (2.55, -8.50),
    'dispatcher desk': (-1.20, -9.60),
    'warehouse door': (1.75, -8.10),
}.items()}

EYES = [local(*q) for q in (
    (0.0, -13.1, F + 1.65), (0.0, -11.6, F + 1.65), (-2.2, -12.4, F + 1.65), (2.2, -12.4, F + 1.65),
    (-2.8, -10.5, F + 1.65), (2.8, -10.5, F + 1.65), (0.2, -9.5, F + 1.65), (1.8, -8.8, F + 1.65),
    (-2.8, -8.9, F + 1.65), (2.8, -8.9, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((0.0, -25.0, 2.5), (0.0, -14.3, 2.2), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, -10.75, 16.5), (0.0, -10.72, 0.0), (1280, 800), 46, cut=B.position[2] + 2.85)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-1.80, -13.45, F + 1.65), (1.10, -8.40, F + 1.20), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((3.10, -8.30, F + 1.72), (-1.40, -12.80, F + 1.05), (1280, 800), 82)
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
