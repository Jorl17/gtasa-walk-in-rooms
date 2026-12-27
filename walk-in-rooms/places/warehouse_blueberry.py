"""Blueberry Freight & Crating: converted east shipping container (Unit 69) of sw_cont03 in Blueberry.

A working 1992 freight dispatch office and packing/crating bay built inside the single-height east steel container
(4.0 x 14.0 x 4.0 m) facing the loading-yard gate. Divided by a steel-and-plywood partition with an open doorway into:
  - South Dispatch Office: corrugated olive-steel wainscot & warm painted panels, dispatch counter with till and
    manifest board, clerk's desk with computer terminal, waiting bench under the yard window, water cooler, lockers,
    filing cabinet, San Andreas freight map, and 1992 calendar.
  - North Packing & Crating Bay: heavy bolted steel pallet rack, stacked stenciled wooden shipping crates,
    55-gallon steel drums, packing workbench with scale and parcel under the north yard window, hand truck, and
    fire extinguisher.

Three real swinging steel doors match the yard gate (east) and both painted container ends (south and north),
and three framed industrial windows let daylight and sightlines into both zones.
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

p = Place('WarehouseBlueberry', 'sw_cont03', (172, -317), 101580, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of sw_cont03 (aligned with world axes, position [173.516, -323.820, 0.516]):
# East single-height container ("69"): outer x = 2.00..6.00, y = -7.00..7.00, z = 0.00..4.00.
# Concrete yard ground (cunteground09b) sits at local z = 0.0625, so floor F = 0.14 sits 7.75 cm above the yard.
F, H = 0.14, 3.34                  # 3.20 m clear ceiling height beneath the 4.0 m container roof
X0, X1 = 2.18, 5.82                # inner faces of west and east walls (3.64 m wide)
Y0, Y1 = -6.82, 6.82               # inner faces of south and north walls (13.64 m long)
Y_DIV0, Y_DIV1 = 0.92, 1.06        # interior partition wall separating office (south) from packing bay (north)
DIV_X0, DIV_X1, DIV_H = 3.25, 4.55, F + 2.24   # 1.30 m wide open doorway between the two zones

# Real steel doors (0.95 x 2.10 m model) placed over 0.89 x 2.07 m clear openings so each leaf overlaps left, right & top by 3.0 cm
DOOR_E_C = -1.60
DOOR_E = (DOOR_E_C - 0.445, DOOR_E_C + 0.445, F + 2.07)    # east yard-gate entrance

DOOR_S_C = 4.00
DOOR_S = (DOOR_S_C - 0.445, DOOR_S_C + 0.445, F + 2.07)    # south painted container door

DOOR_N_C = 4.00
DOOR_N = (DOOR_N_C - 0.445, DOOR_N_C + 0.445, F + 2.07)    # north loading-bay container door

# Real framed industrial windows along the east yard-facing wall (clear sightlines inside and out)
EAST_WINDOWS = (
    (-5.40, -3.30, F + 0.94, F + 2.12),   # office south window (above waiting bench)
    (-0.70, 0.55, F + 0.94, F + 2.12),    # office north window (above parcel shelf)
    (2.60, 4.75, F + 0.98, F + 2.12),     # packing bay window (above workbench)
)
EAST_GLASS = 5.93

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='arialbd', pad=0.86):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 28))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > pad * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


# Palette echoing the weathered olive-grey container outside, safety yellow accents, and warm plywood/oak
OLIVE = (84, 96, 86)
OLIVE_DARK = (56, 66, 58)
CREAM = (232, 228, 214)
YELLOW = (224, 178, 52)
RUST = (154, 66, 46)
SLATE = (64, 78, 92)
INK = (32, 34, 34)
STEEL = sets.STEEL
OAK_DARK = (112, 78, 48)
FRAME_COL = (48, 54, 52)
CHALK = (34, 40, 38)

# Sealed industrial concrete floor tile with subtle joint lines (clean, NOT dirt-like)
rng = np.random.RandomState(69)
fl = np.full((128, 128, 3), (124, 126, 122), dtype=float)
fl += rng.normal(0, 4.5, (128, 128, 1))
fl[0:2, :] -= 22
fl[:, 0:2] -= 22
fl[63:65, :] -= 16
fl[:, 63:65] -= 16
FLOOR_T = p.texture('bf_floor', Image.fromarray(np.clip(fl, 0, 255).astype(np.uint8)), plain=True)

# Warm off-white painted interior drywall/insulated panel
pw = np.random.RandomState(70).normal(224, 3.0, (64, 64, 1)).repeat(3, 2)
pw[:, :, 0] += 4
pw[:, :, 2] -= 6
WALL_T = p.texture('bf_wall', Image.fromarray(np.clip(pw, 0, 255).astype(np.uint8)), plain=True)

# Ribbed corrugated olive steel wainscoting for lower container walls & counter front
corr = np.zeros((128, 128, 3), dtype=float)
corr[:, :] = (118, 128, 118)
for x in range(128):
    wave = math.sin(x * 2 * math.pi / 16) * 14
    corr[:, x, :] += wave
corr += np.random.RandomState(71).normal(0, 3.2, (128, 128, 1))
CORR_T = p.texture('bf_corr', Image.fromarray(np.clip(corr, 0, 255).astype(np.uint8)), plain=True)

# Light industrial ceiling panel grid
ceil = np.full((128, 128, 3), (218, 220, 214), dtype=float)
ceil += np.random.RandomState(72).normal(0, 2.5, (128, 128, 1))
ceil[0:2, :] -= 30
ceil[:, 0:2] -= 30
ceil[63:65, :] -= 26
ceil[:, 63:65] -= 26
CEIL_T = p.texture('bf_ceil', Image.fromarray(np.clip(ceil, 0, 255).astype(np.uint8)), plain=True)

# Warm plywood / shipping crate wood with plank seams
ply = np.zeros((128, 128, 3), dtype=float)
ply[:, :] = (182, 146, 98)
p_rng = np.random.RandomState(73)
for y in range(0, 128, 16):
    ply[y:y + 16, :, :] += p_rng.uniform(-9, 9)
    ply[y:y + 1, :, :] -= 34
ply += p_rng.normal(0, 4.0, (128, 128, 1))
PLY_T = p.texture('bf_ply', Image.fromarray(np.clip(ply, 0, 255).astype(np.uint8)), plain=True)

# Stenciled wooden crate face
crate_img = Image.fromarray(np.clip(ply, 0, 255).astype(np.uint8)).resize((256, 256))
dc = ImageDraw.Draw(crate_img)
dc.rectangle((4, 4, 251, 251), outline=(124, 92, 54), width=14)
dc.line((18, 18, 238, 238), fill=(134, 100, 60), width=10)
dc.rectangle((38, 76, 218, 180), fill=(182, 146, 98), outline=(58, 46, 32), width=3)
dc.text((128, 108), 'BLUEBERRY', font=font(24), fill=(44, 38, 30), anchor='mm')
dc.text((128, 138), 'FREIGHT #69', font=font(22), fill=(128, 48, 34), anchor='mm')
dc.text((128, 162), 'THIS SIDE UP', font=font(14), fill=(44, 38, 30), anchor='mm')
CRATE_T = p.texture('bf_crate', crate_img)

# Corrugated kraft cardboard parcel
card = np.full((128, 128, 3), (176, 136, 94), dtype=float)
card += np.random.RandomState(74).normal(0, 4.5, (128, 128, 1))
c_img = Image.fromarray(np.clip(card, 0, 255).astype(np.uint8))
dci = ImageDraw.Draw(c_img)
dci.rectangle((56, 0, 72, 127), fill=(144, 114, 78))
dci.rectangle((14, 22, 50, 48), fill=(238, 234, 222), outline=(92, 74, 52))
dci.line((18, 30, 46, 30), fill=(52, 48, 44), width=2)
dci.line((18, 38, 42, 38), fill=(52, 48, 44), width=2)
CARD_T = p.texture('bf_card', c_img, plain=True)

# Ribbed black rubber entrance mat
mat = Image.new('RGB', (64, 64), (42, 44, 46))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(26, 28, 30))
MAT_T = p.texture('bf_mat', mat, plain=True)

# Shipping Dispatch Manifest Board (with one small joke: unlabeled crate from the bayou)
board = Image.new('RGB', (512, 256), CHALK)
db = ImageDraw.Draw(board)
db.rectangle((6, 6, 505, 249), outline=(120, 88, 56), width=8)
db.rectangle((14, 14, 497, 241), outline=(88, 102, 92), width=2)
db.text((256, 36), 'BLUEBERRY FREIGHT  -  DAILY DISPATCH', font=font(22), fill=YELLOW, anchor='mm')
db.line((32, 54, 480, 54), fill=YELLOW, width=2)
rows = [
    ('LS Docks', '14 crates', '06:30 OUT', CREAM),
    ('Palomino Creek', '6 drums', '09:00 OUT', CREAM),
    ('Angel Pine', 'Timber load', '11:15 HOLD', CREAM),
    ('San Fierro Pier', '8 pallets', '14:00 OUT', CREAM),
    ('Fort Carson', 'Machine parts', '16:30 DUE', CREAM),
    ('Bayou (?)', '1 unlab. crate', 'DO NOT SHAKE', (244, 168, 96)),
]
for i, (dest, load, status, col) in enumerate(rows):
    y = 78 + i * 27
    db.text((38, y), dest, font=font(18), fill=col, anchor='lm')
    db.text((226, y), load, font=font(17), fill=col, anchor='lm')
    db.text((472, y), status, font=font(16), fill=YELLOW if i < 5 else (244, 128, 86), anchor='rm')
MANIFEST_T = p.texture('bf_manifest', board)

# 1992 wall calendar
cal = Image.new('RGB', (256, 256), (238, 234, 224))
dcal = ImageDraw.Draw(cal)
dcal.rectangle((0, 0, 255, 72), fill=OLIVE_DARK)
dcal.text((128, 28), 'BLUEBERRY FREIGHT', font=font(20), fill=YELLOW, anchor='mm')
dcal.text((128, 54), 'OCTOBER 1992', font=font(18), fill=CREAM, anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dcal.text((22 + i * 35, 90), ch, font=font(15), fill=RUST if i == 0 else SLATE, anchor='mm')
dcal.line((10, 103, 246, 103), fill=(170, 166, 156), width=2)
# October 1992 began on Thursday (index 4)
day = 1
for r in range(5):
    for c in range(7):
        if r == 0 and c < 4:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 25
        if day == 19:
            dcal.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RUST, width=2)
        dcal.text((x, y), str(day), font=font(14), fill=INK, anchor='mm')
        day += 1
dcal.rectangle((2, 2, 253, 253), outline=FRAME_COL, width=4)
CAL_T = p.texture('bf_calendar', cal)

# Exterior & interior industrial stencil signs
sign('bf_ext_main', (512, 128), OLIVE_DARK, [
    (0.38, 'BLUEBERRY FREIGHT', .42, YELLOW),
    (0.75, 'DISPATCH & CRATING  -  UNIT 69', .22, CREAM),
], border=YELLOW)
sign('bf_ext_south', (512, 128), OLIVE_DARK, [
    (0.40, 'OFFICE & DISPATCH', .42, CREAM),
    (0.76, 'UNIT 69  -  ENTRANCE', .22, YELLOW),
], border=YELLOW)
sign('bf_hours', (256, 256), CREAM, [
    (0.18, 'SHIPPING OFFICE', .15, OLIVE_DARK),
    (0.38, 'Mon - Fri  7 - 6', .12, INK),
    (0.54, 'Saturday  8 - 2', .12, INK),
    (0.70, 'Sunday  Closed', .11, RUST),
    (0.86, 'Ring bell for yard', .10, SLATE),
], border=OLIVE_DARK)
sign('bf_safety', (256, 128), YELLOW, [
    (0.32, 'PACKING BAY', .26, INK),
    (0.69, 'LIFT WITH CARE', .22, RUST),
], border=INK)
sign('bf_notice', (256, 256), (236, 232, 218), [
    (0.15, 'YARD NOTICE', .15, RUST),
    (0.35, 'Sign all manifests', .11, INK),
    (0.51, 'before loading.', .11, INK),
    (0.71, 'Forklift speed:', .11, SLATE),
    (0.86, '5 MPH MAX', .13, RUST),
], border=FRAME_COL)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    bands = (
        (F, F + 1.05, CORR_T, 1.15, (214, 222, 214)),
        (F + 1.05, H, WALL_T, 1.25, (242, 238, 226)),
    )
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
    # Steel dado rail, dark skirting kickboard, and steel ceiling channel
    for z0, z1, col, thick in (
        (F + 1.03, F + 1.09, YELLOW, 0.025),
        (F, F + 0.11, FRAME_COL, 0.022),
        (H - 0.08, H, OLIVE_DARK, 0.028),
    ):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, WALL_T, col)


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


# Floor, doorway thresholds (extended to outer container planes so zero slit shows), and ceiling
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.1)
flat(X1, DOOR_E[0], 6.02, DOOR_E[1], F, True, FLOOR_T, 1.1)
flat(DOOR_S[0], -7.02, DOOR_S[1], Y0, F, True, FLOOR_T, 1.1)
flat(DOOR_N[0], Y1, DOOR_N[1], 7.02, F, True, FLOOR_T, 1.1)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.2, light=1.18)
# Exposed steel roof crossbeams for authentic shipping-container ceiling character
for by in (-5.0, -2.5, 0.0, 2.5, 5.0):
    m.box((X0, by - 0.05, H - 0.12), (X1, by + 0.05, H), STEEL, OLIVE_DARK)
# Thick solid floor slab under room extending slightly to outer wall edges
m.solid((X0 - 0.18, Y0 - 0.20, F - 0.14), (X1 + 0.20, Y1 + 0.20, F))
# Exterior threshold kickplates so the 7.75 cm step over yard concrete looks solid and neat
m.box((5.98, DOOR_E[0] - 0.04, 0.04), (6.06, DOOR_E[1] + 0.04, F), STEEL, (74, 78, 82), solid=True)
m.box((DOOR_S[0] - 0.04, -7.06, 0.04), (DOOR_S[1] + 0.04, -6.98, F), STEEL, (74, 78, 82), solid=True)
m.box((DOOR_N[0] - 0.04, 6.98, 0.04), (DOOR_N[1] + 0.04, 7.06, F), STEEL, (74, 78, 82), solid=True)

# Subtle yellow painted safety stripe across the partition doorway threshold
m.face([(DIV_X0 - 0.05, Y_DIV0 - 0.12, F + 0.005), (DIV_X1 + 0.05, Y_DIV0 - 0.12, F + 0.005),
        (DIV_X1 + 0.05, Y_DIV0 - 0.02, F + 0.005), (DIV_X0 - 0.05, Y_DIV0 - 0.02, F + 0.005)],
       (0, 0, 1), WALL_T, YELLOW)

# Outer walls
east_holes = [(DOOR_E[0], DOOR_E[1], F, DOOR_E[2])] + list(EAST_WINDOWS)
south_holes = [(DOOR_S[0], DOOR_S[1], F, DOOR_S[2])]
north_holes = [(DOOR_N[0], DOOR_N[1], F, DOOR_N[2])]
wall(0, X0, Y0, Y1, 1)
wall(0, X1, Y0, Y1, -1, east_holes)
wall(1, Y0, X0, X1, 1, south_holes)
wall(1, Y1, X0, X1, -1, north_holes)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(1, Y1, X0, X1, 1, north_holes)

# Partition wall separating Dispatch Office and Packing Bay (open 1.30 m steel-framed doorway)
div_holes = [(DIV_X0, DIV_X1, F, DIV_H)]
wall(1, Y_DIV0, X0, X1, -1, div_holes)
wall(1, Y_DIV1, X0, X1, 1, div_holes)
# Solid jambs & lintel wrapped slightly proud of the partition faces so zero z-fighting appears
m.box((DIV_X0 - 0.05, Y_DIV0 - 0.012, F), (DIV_X0 + 0.01, Y_DIV1 + 0.012, DIV_H + 0.05), STEEL, FRAME_COL, solid=True)
m.box((DIV_X1 - 0.01, Y_DIV0 - 0.012, F), (DIV_X1 + 0.05, Y_DIV1 + 0.012, DIV_H + 0.05), STEEL, FRAME_COL, solid=True)
m.box((DIV_X0, Y_DIV0 - 0.012, DIV_H), (DIV_X1, Y_DIV1 + 0.012, DIV_H + 0.055), STEEL, YELLOW, solid=True)
# Collision for left and right partition wings
m.solid((X0, Y_DIV0, F), (DIV_X0, Y_DIV1, H))
m.solid((DIV_X1, Y_DIV0, F), (X1, Y_DIV1, H))
m.solid((DIV_X0, Y_DIV0, DIV_H), (DIV_X1, Y_DIV1, H))
m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)

for a0, a1, z0, z1 in EAST_WINDOWS:
    def fbox(u0, u1, w0, w1, deep=0.045, at=EAST_GLASS, col=FRAME_COL):
        frames.mesh.box((at - deep, u0, w0), (at + deep, u1, w1), STEEL, col)
    fbox(a0, a1, z0, z0 + 0.045)
    fbox(a0, a1, z1 - 0.045, z1)
    fbox(a0, a0 + 0.045, z0, z1)
    fbox(a1 - 0.045, a1, z0, z1)
    # Industrial vertical steel mullion splitting wide windows neatly into panes
    mid = (a0 + a1) / 2
    fbox(mid - 0.022, mid + 0.022, z0, z1, deep=0.025)
    # Interior steel windowsill
    frames.mesh.box((X1 - 0.05, a0 - 0.03, z0 - 0.04), (X1 + 0.02, a1 + 0.03, z0 + 0.006), STEEL, OLIVE_DARK)
    # Exterior rain drip cap above window
    frames.mesh.box((5.98, a0 - 0.04, z1 - 0.01), (6.05, a1 + 0.04, z1 + 0.045), STEEL, OLIVE_DARK)
    # Clear glass pane
    glass.mesh.face([(EAST_GLASS, a0, z0), (EAST_GLASS, a1, z0), (EAST_GLASS, a1, z1), (EAST_GLASS, a0, z1)],
                    (-1, 0, 0), 'a51_glass', (212, 224, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((EAST_GLASS - 0.02, a0, z0), (EAST_GLASS + 0.02, a1, z1))

# Exterior steel rain hoods / lintels above all 3 doors
frames.mesh.box((5.99, DOOR_E[0] - 0.06, DOOR_E[2] + 0.03), (6.08, DOOR_E[1] + 0.06, DOOR_E[2] + 0.09), STEEL, FRAME_COL)
frames.mesh.box((DOOR_S[0] - 0.06, -7.08, DOOR_S[2] + 0.03), (DOOR_S[1] + 0.06, -6.99, DOOR_S[2] + 0.09), STEEL, FRAME_COL)
frames.mesh.box((DOOR_N[0] - 0.06, 6.99, DOOR_N[2] + 0.03), (DOOR_N[1] + 0.06, 7.08, DOOR_N[2] + 0.09), STEEL, FRAME_COL)

# Solid dark-olive steel liner boxes sealing the full reveal depth (x=5.80..6.012, y=-7.012..-6.80, y=6.80..7.012)
# Proud by 1.2 cm past the container shell so zero slit, coplanar z-fighting, or exterior stencil bleed ever shows
for a0, a1, z0, z1 in EAST_WINDOWS:
    frames.mesh.box((X1 - 0.015, a0 - 0.025, z0 - 0.025), (6.012, a0 + 0.005, z1 + 0.025), STEEL, OLIVE_DARK)
    frames.mesh.box((X1 - 0.015, a1 - 0.005, z0 - 0.025), (6.012, a1 + 0.025, z1 + 0.025), STEEL, OLIVE_DARK)
    frames.mesh.box((X1 - 0.015, a0 - 0.025, z0 - 0.025), (6.012, a1 + 0.025, z0 + 0.005), STEEL, OLIVE_DARK)
    frames.mesh.box((X1 - 0.015, a0 - 0.025, z1 - 0.005), (6.012, a1 + 0.025, z1 + 0.025), STEEL, OLIVE_DARK)
frames.mesh.box((X1 - 0.015, DOOR_E[0] - 0.03, F - 0.01), (6.012, DOOR_E[0] + 0.005, DOOR_E[2] + 0.03), STEEL, FRAME_COL)
frames.mesh.box((X1 - 0.015, DOOR_E[1] - 0.005, F - 0.01), (6.012, DOOR_E[1] + 0.03, DOOR_E[2] + 0.03), STEEL, FRAME_COL)
frames.mesh.box((X1 - 0.015, DOOR_E[0] - 0.03, DOOR_E[2] - 0.005), (6.012, DOOR_E[1] + 0.03, DOOR_E[2] + 0.03), STEEL, FRAME_COL)

frames.mesh.box((DOOR_S[0] - 0.03, -7.012, F - 0.01), (DOOR_S[0] + 0.005, Y0 + 0.015, DOOR_S[2] + 0.03), STEEL, FRAME_COL)
frames.mesh.box((DOOR_S[1] - 0.005, -7.012, F - 0.01), (DOOR_S[1] + 0.03, Y0 + 0.015, DOOR_S[2] + 0.03), STEEL, FRAME_COL)
frames.mesh.box((DOOR_S[0] - 0.03, -7.012, DOOR_S[2] - 0.005), (DOOR_S[1] + 0.03, Y0 + 0.015, DOOR_S[2] + 0.03), STEEL, FRAME_COL)

frames.mesh.box((DOOR_N[0] - 0.03, Y1 - 0.015, F - 0.01), (DOOR_N[0] + 0.005, 7.012, DOOR_N[2] + 0.03), STEEL, FRAME_COL)
frames.mesh.box((DOOR_N[1] - 0.005, Y1 - 0.015, F - 0.01), (DOOR_N[1] + 0.03, 7.012, DOOR_N[2] + 0.03), STEEL, FRAME_COL)
frames.mesh.box((DOOR_N[0] - 0.03, Y1 - 0.015, DOOR_N[2] - 0.005), (DOOR_N[1] + 0.03, 7.012, DOOR_N[2] + 0.03), STEEL, FRAME_COL)

frames.mesh.make()
glass.mesh.make(glass=True)

# 3 real swinging steel doors (0.95 x 2.10 m, hinge at origin, overlapping each 0.89 x 2.07 opening by 3.0 cm)
east_door = p.door('steel', (5.835, DOOR_E_C - 0.475, F), 90)
south_door = p.door('steel', (DOOR_S_C - 0.475, -6.91, F), 0)
north_door = p.door('steel', (DOOR_N_C - 0.475, 6.91, F), 0)

# Exterior signs mounted cleanly on east yard facade & south painted door facade
def ext_sign(tex, pos, facing, width, height, z_bot):
    sd = 0.03
    v = np.array([
        [-width / 2, -sd, z_bot], [width / 2, -sd, z_bot], [width / 2, -sd, z_bot + height], [-width / 2, -sd, z_bot + height],
        [-width / 2, 0.005, z_bot], [width / 2, 0.005, z_bot], [width / 2, 0.005, z_bot + height], [-width / 2, 0.005, z_bot + height],
    ], float)
    t = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
    mat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    uv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
    n = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
    # Rotate around Z so front (-y) points along `facing`
    a = math.radians(facing)
    rot = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    v = v @ rot.T
    n = n @ rot.T
    day = np.full((8, 4), 255, np.uint8)
    mats = [dff.material(tex, (255, 255, 255, 255), (1.0, 0.0, 1.0)), dff.material(WALL_T, (*FRAME_COL, 255), (1.0, 0.0, 1.0))]
    p.wall_sign([dff.Part(v, t, mat, mats, uv, n, day, day)], pos)


# East wall faces +x (front -y rotated +90 deg CCW -> +x)
ext_sign('bf_ext_main', (6.02, DOOR_E_C, F), 90, 2.50, 0.62, 2.28)
ext_sign('bf_hours', (6.02, -2.72, F), 90, 0.52, 0.52, 1.24)
# South wall faces -y (front -y rotated 0 deg -> -y)
ext_sign('bf_ext_south', (DOOR_S_C, -7.02, F), 0, 2.10, 0.52, 2.34)

# ---------------------------------------------------------------------------------------------------- cut sw_cont03
# Visual and collision cuts for east container (x=2..6, y=-7..7, z=0..4)
vis_holes = [
    ((X1 - 0.02, DOOR_E[0], F - 0.01), (6.04, DOOR_E[1], DOOR_E[2])),
    ((DOOR_S[0], -7.04, F - 0.01), (DOOR_S[1], Y0 + 0.02, DOOR_S[2])),
    ((DOOR_N[0], Y1 - 0.02, F - 0.01), (DOOR_N[1], 7.04, DOOR_N[2])),
]
vis_holes += [((X1 - 0.02, a0, z0), (6.04, a1, z1)) for a0, a1, z0, z1 in EAST_WINDOWS]

col_holes = [
    ((X1 - 0.02, DOOR_E[0], F - 0.05), (6.12, DOOR_E[1], DOOR_E[2] + 0.02)),
    ((DOOR_S[0], -7.12, F - 0.05), (DOOR_S[1], Y0 + 0.02, DOOR_S[2] + 0.02)),
    ((DOOR_N[0], Y1 - 0.02, F - 0.05), (DOOR_N[1], 7.12, DOOR_N[2] + 0.02)),
]
col_holes += [((X1 - 0.02, a0, z0), (6.12, a1, z1)) for a0, a1, z0, z1 in EAST_WINDOWS]

ROOM = ((X0 - 0.02, Y0 - 0.02, 0.05), (X1 + 0.02, Y1 + 0.02, 3.82))
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Solid dark-olive steel liner boxes in `frames` completely enclose all cut wall reveals, so no extra cut.frame needed

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def parcel(mesh, x0, y0, z0, x1, y1, z1, tex=CARD_T, col=(255, 255, 255)):
    if tex == CRATE_T:
        mesh.box((x0, y0, z0), (x1, y1, z1), tex, col, fit=True, faces={'z': dict(texture=PLY_T, colour=(205, 174, 128), fit=False)})
    else:
        mesh.box((x0, y0, z0), (x1, y1, z1), tex, col, fit=True)


# ---------------------------------------------------------------------------------------------------- ZONE 1: DISPATCH OFFICE
# Main dispatch counter along the west side (x = 3.12..3.74, y = -3.15..-1.25, 1.90 m long, 0.94 m tall)
# Leaves >1.0 m clear walk-through gap at BOTH north (to staff locker) and south (to dispatch desk)!
# Facing 0 (+x east toward the yard door). Local -y is east (customer), +y is west (clerk), +x is south, -x is north.
CTR_X, CTR_Y = 3.43, -2.20
ctr = sets.Set(p, 'dispatch counter', (CTR_X, CTR_Y, F), 0, 10)
cm = ctr.mesh
cm.box((-0.95, -0.29, 0.0), (0.95, 0.29, 0.89), CORR_T, (186, 196, 188))
cm.box((-0.96, -0.30, 0.0), (0.96, -0.28, 0.11), WALL_T, YELLOW)        # safety-yellow kickstripe
for u in (-0.62, 0.0, 0.62):
    cm.box((u - 0.25, -0.305, 0.18), (u + 0.25, -0.285, 0.81), STEEL, OLIVE_DARK)
cm.box((-0.99, -0.33, 0.89), (0.99, 0.33, 0.94), PLY_T, (226, 204, 168)) # laminated oak/plywood top
# Counter props: brass service bell, stacked shipping labels/forms, clipboard & parcel
cm.rod((-0.05, -0.14, 0.94), (-0.05, -0.14, 0.995), 0.05, STEEL, (216, 182, 84), sides=10)
cm.rod((-0.05, -0.14, 0.995), (-0.05, -0.14, 1.012), 0.014, STEEL, (230, 196, 98), sides=8)
for i in range(4):
    cm.box((0.18 + i * 0.01, -0.12, 0.94 + i * 0.014), (0.44 + i * 0.01, 0.12, 0.953 + i * 0.014), WALL_T, (240, 236, 224))
cm.box((-0.38, -0.18, 0.94), (-0.16, 0.08, 0.954), PLY_T, (152, 110, 68))
cm.box((-0.36, -0.16, 0.954), (-0.18, 0.05, 0.96), WALL_T, (244, 240, 232))
parcel(cm, -0.88, -0.18, 0.94, -0.50, 0.18, 1.18, CARD_T)
cm.solid((-0.97, -0.31, 0), (0.97, 0.31, 0.94))
ctr.occupies((-0.97, -0.31, 0), (0.97, 0.31, 1.18))
cm.make()
# Vintage till (2369 keys at +y in model space; facing 0 turns +y to -x west toward the clerk!)
prop(2369, CTR_X + 0.02, CTR_Y - 0.56, 0, z=F + 0.94, collide=False)
sets.telephone(p, (CTR_X + 0.02, CTR_Y + 0.60, F + 0.94), 90, (44, 48, 52), seed=12)
sets.cup(p, (CTR_X - 0.14, CTR_Y + 0.86, F + 0.94), 90, (224, 178, 52), mug=True, seed=13)

# Wall-mounted parcel & binder rack behind the counter (2 low shelves so manifest board above is 100% clear!)
back_rack = sets.Set(p, 'wall rack', (X0, -2.20, F), 270, 14)
bm = back_rack.mesh
for rz in (1.26, 1.62):
    bm.box((0.0, -0.96, rz), (0.26, 0.96, rz + 0.03), STEEL, FRAME_COL)
for ry in (-0.92, 0.0, 0.92):
    bm.box((0.0, ry - 0.02, 1.22), (0.04, ry + 0.02, 1.94), STEEL, FRAME_COL)
# Binders & small parcels neatly placed on shelves (top at 1.92 m, cleanly below manifest board bottom at 2.26 m!)
for bx, col in ((-0.80, SLATE), (-0.68, RUST), (-0.56, OLIVE_DARK), (-0.44, SLATE), (-0.32, YELLOW), (-0.20, RUST)):
    bm.box((0.04, bx - 0.04, 1.29), (0.23, bx + 0.04, 1.56), WALL_T, col)
parcel(bm, 0.03, -0.06, 1.29, 0.24, 0.34, 1.52, CARD_T)
parcel(bm, 0.03, 0.42, 1.29, 0.24, 0.82, 1.54, CRATE_T)
parcel(bm, 0.03, -0.82, 1.65, 0.24, -0.34, 1.88, CARD_T)
parcel(bm, 0.03, -0.22, 1.65, 0.24, 0.24, 1.90, CARD_T)
parcel(bm, 0.03, 0.36, 1.65, 0.24, 0.84, 1.88, CRATE_T)
bm.solid((0.0, -0.96, 1.22), (0.26, 0.96, 1.94))
bm.make()

# Dispatcher's steel-and-oak desk & PC in the south-west corner (x = 2.20..2.92, y = -5.64..-4.20)
DESK_X, DESK_Y = 2.56, -4.92
desk = sets.Set(p, 'dispatch desk', (DESK_X, DESK_Y, F), 270, 15)
dm = desk.mesh
dm.box((-0.36, -0.72, 0.71), (0.36, 0.72, 0.75), PLY_T, (218, 194, 158))
dm.box((-0.34, -0.70, 0.0), (0.34, -0.28, 0.71), STEEL, OLIVE_DARK)
dm.box((-0.34, 0.28, 0.0), (0.34, 0.70, 0.71), STEEL, OLIVE_DARK)
for dz in (0.12, 0.32, 0.52):
    dm.box((0.34, 0.32, dz), (0.355, 0.66, dz + 0.16), STEEL, (84, 96, 86))
    dm.box((0.355, 0.44, dz + 0.07), (0.37, 0.54, dz + 0.10), STEEL, (196, 200, 204))
dm.solid((-0.36, -0.72, 0), (0.36, 0.72, 0.75))
desk.occupies((-0.36, -0.72, 0), (0.36, 0.72, 1.15))
dm.make()
# Computer monitor (2190 screen at -y; facing 0 turns -y to +x east toward the seated dispatcher!)
prop(2190, DESK_X - 0.10, DESK_Y + 0.08, 0, z=F + 0.75, collide=False)
# Swivel chair (1715 front at -y; facing 180 turns -y to -x west facing the desk and monitor!)
prop(1715, 3.42, DESK_Y, 180)
# Desk mug & clipboard
sets.cup(p, (DESK_X + 0.14, DESK_Y - 0.44, F + 0.75), 0, (238, 234, 224), mug=True, seed=16)

# Custom 4-drawer steel filing cabinet south of desk (flush against west wall, zero offset quirk!)
fcab = sets.Set(p, 'filing cabinet', (X0, -6.28, F), 270, 23)
fm = fcab.mesh
fm.box((0.02, -0.28, 0.0), (0.50, 0.28, 1.32), STEEL, OLIVE_DARK)
for fz in (0.08, 0.38, 0.68, 0.98):
    fm.box((0.50, -0.24, fz), (0.515, 0.24, fz + 0.26), STEEL, (88, 100, 90))
    fm.box((0.515, -0.07, fz + 0.15), (0.535, 0.07, fz + 0.18), STEEL, (206, 210, 214))
    fm.box((0.515, -0.05, fz + 0.07), (0.525, 0.05, fz + 0.11), WALL_T, CREAM)
fm.solid((0.0, -0.28, 0.0), (0.52, 0.28, 1.32))
fcab.occupies((0.0, -0.28, 0.0), (0.52, 0.28, 1.32))
fm.make()

# Tall steel staff locker north of the counter along the west wall (flush on partition corner, y = -0.02..0.90!)
locker = sets.Set(p, 'staff locker', (X0, 0.44, F), 270, 17)
lm = locker.mesh
lm.box((0.02, -0.44, 0.0), (0.44, 0.44, 1.92), STEEL, SLATE)
for ly in (-0.21, 0.21):
    lm.box((0.44, ly - 0.18, 0.08), (0.455, ly + 0.18, 1.84), STEEL, (78, 94, 110))
    for vz in (1.58, 1.64, 1.70):
        lm.box((0.455, ly - 0.11, vz), (0.465, ly + 0.11, vz + 0.022), STEEL, (38, 44, 48))
    lm.box((0.455, ly + 0.11, 0.90), (0.475, ly + 0.135, 1.06), STEEL, (206, 210, 214))
lm.solid((0.0, -0.44, 0), (0.46, 0.44, 1.92))
locker.occupies((0.0, -0.44, 0), (0.46, 0.44, 1.92))
lm.make()

# Slatted oak-and-steel waiting bench under the east office window WIN_E1 (top 0.46 m, well below sill 0.94 m!)
bench = sets.Set(p, 'waiting bench', (X1, -4.35, F), 180, 18)
wbm = bench.mesh
for lx in (-0.72, 0.0, 0.72):
    wbm.box((lx - 0.03, -0.42, 0.0), (lx + 0.03, -0.04, 0.42), STEEL, FRAME_COL)
for sy in (-0.38, -0.25, -0.12):
    wbm.box((-0.80, sy - 0.045, 0.42), (0.80, sy + 0.045, 0.46), PLY_T, (208, 174, 128))
wbm.solid((-0.80, -0.42, 0), (0.80, 0, 0.46))
bench.occupies((-0.80, -0.42, 0), (0.80, 0, 0.50))
wbm.make()

# Water cooler against the east wall south of WIN_E1 + tall swing-lid industrial steel trash receptacle beside it
prop(1808, X1 - 0.34, -6.30, 180)
tbin = sets.Set(p, 'waste bin', (X1 - 0.20, -5.66, F), 180, 22)
tbm = tbin.mesh
tbm.box((-0.19, -0.30, 0.0), (0.19, 0.0, 0.72), STEEL, OLIVE_DARK)
tbm.box((-0.20, -0.31, 0.72), (0.20, 0.01, 0.80), STEEL, FRAME_COL)
tbm.box((-0.14, -0.315, 0.50), (0.14, -0.30, 0.66), STEEL, (34, 38, 38))   # push-flap slot facing west
tbm.solid((-0.20, -0.31, 0.0), (0.20, 0.01, 0.80))
tbin.occupies((-0.20, -0.31, 0.0), (0.20, 0.01, 0.80))
tbm.make()

# Low parcel drop shelf under the east office window WIN_E2 (height 0.80 m, cleanly below sill 0.94 m!)
drop = sets.Set(p, 'parcel shelf', (X1, -0.08, F), 180, 19)
dpm = drop.mesh
dpm.box((-0.62, -0.46, 0.76), (0.62, -0.02, 0.80), PLY_T, (214, 186, 144))
dpm.box((-0.60, -0.44, 0.22), (0.60, -0.04, 0.25), PLY_T, (198, 168, 126))
for lx in (-0.58, 0.54):
    for ly in (-0.42, -0.08):
        dpm.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.76), STEEL, FRAME_COL)
parcel(dpm, -0.48, -0.38, 0.25, -0.06, -0.08, 0.58, CARD_T)
parcel(dpm, 0.08, -0.36, 0.25, 0.48, -0.08, 0.52, CRATE_T)
parcel(dpm, -0.44, -0.34, 0.80, -0.08, -0.06, 0.92, CARD_T)
dpm.solid((-0.62, -0.46, 0), (0.62, 0, 0.80))
drop.occupies((-0.62, -0.46, 0), (0.62, 0, 0.92))
dpm.make()

# ---------------------------------------------------------------------------------------------------- ZONE 2: PACKING & CRATING BAY
# Heavy bolted steel pallet rack along west wall (facing=270 aligns local axes 1:1 with building axes!)
rack = sets.Set(p, 'pallet rack', (X0, 2.90, F), 270, 30)
rm = rack.mesh
for ry in (-1.48, -0.50, 0.50, 1.48):
    for rx in (0.04, 0.64):
        rm.box((rx - 0.025, ry - 0.025, 0.0), (rx + 0.025, ry + 0.025, 2.38), STEEL, SLATE)
for rz in (0.12, 0.92, 1.72, 2.32):
    rm.box((0.02, -1.50, rz), (0.66, 1.50, rz + 0.055), STEEL, (206, 114, 44))  # safety-orange beams
    if rz < 2.30:
        rm.box((0.04, -1.46, rz + 0.055), (0.64, 1.46, rz + 0.08), PLY_T, (194, 160, 112))
# Heavy cargo resting cleanly on every rack beam
parcel(rm, 0.08, -1.36, 0.20, 0.58, -0.62, 0.78, CRATE_T)
parcel(rm, 0.08, -0.36, 0.20, 0.58, 0.34, 0.72, CARD_T)
parcel(rm, 0.10, 0.62, 0.20, 0.60, 1.38, 0.80, CRATE_T)
parcel(rm, 0.08, -1.38, 1.00, 0.56, -0.78, 1.44, CARD_T)
parcel(rm, 0.10, -0.68, 1.00, 0.58, -0.18, 1.52, CARD_T)
parcel(rm, 0.08, 0.02, 1.00, 0.58, 0.72, 1.56, CRATE_T)
parcel(rm, 0.12, 0.84, 1.00, 0.56, 1.36, 1.46, CARD_T)
parcel(rm, 0.08, -1.34, 1.80, 0.56, -0.66, 2.20, CARD_T)
parcel(rm, 0.10, -0.34, 1.80, 0.56, 0.36, 2.22, CRATE_T)
parcel(rm, 0.10, 0.64, 1.80, 0.54, 1.32, 2.16, CARD_T)
rm.solid((0.0, -1.50, 0), (0.68, 1.50, 2.38))
rack.occupies((0.0, -1.50, 0), (0.68, 1.50, 2.40))
rm.make()

# Wooden shipping pallet with stacked stenciled crates in the north-west corner (facing=270 -> flush on west wall!)
pallet = sets.Set(p, 'crate stack', (2.68, 5.65, F), 270, 31)
plm = pallet.mesh
plm.box((-0.46, -0.82, 0.0), (0.46, 0.82, 0.11), PLY_T, (176, 140, 92))
parcel(plm, -0.40, -0.74, 0.11, 0.38, -0.04, 0.86, CRATE_T)
parcel(plm, -0.36, -0.68, 0.86, 0.34, -0.10, 1.46, CARD_T)
parcel(plm, -0.40, 0.04, 0.11, 0.38, 0.74, 0.82, CRATE_T)
plm.solid((-0.46, -0.82, 0), (0.46, 0.82, 1.46))
pallet.occupies((-0.46, -0.82, 0), (0.46, 0.82, 1.48))
plm.make()

# Packing & crating workbench along the east wall under WIN_E3 (0.86 m tall, cleanly BELOW sill F + 0.98!)
bench2 = sets.Set(p, 'packing bench', (X1, 3.65, F), 180, 32)
pbm = bench2.mesh
pbm.box((-1.32, -0.72, 0.82), (1.32, -0.02, 0.88), PLY_T, (216, 184, 138))
pbm.box((-1.26, -0.66, 0.22), (1.26, -0.06, 0.26), PLY_T, (192, 158, 114))
for lx in (-1.26, 0.0, 1.22):
    for ly in (-0.68, -0.08):
        pbm.box((lx - 0.025, ly - 0.025, 0.0), (lx + 0.025, ly + 0.025, 0.82), STEEL, FRAME_COL)
# Lower shelf supplies: kraft paper roll (clean brown, no shipping label!) + stacked flat boxes
pbm.rod((-1.08, -0.36, 0.38), (-0.42, -0.36, 0.38), 0.12, WALL_T, (186, 146, 98), sides=10)
parcel(pbm, 0.24, -0.58, 0.26, 1.02, -0.14, 0.44, CARD_T)
# Top: metal parcel scale + parcel, red steel toolbox, tape gun, box being packed
pbm.box((-1.08, -0.56, 0.88), (-0.60, -0.14, 0.94), STEEL, (162, 168, 174))
pbm.box((-0.68, -0.54, 0.94), (-0.62, -0.16, 1.02), STEEL, FRAME_COL)
parcel(pbm, -1.04, -0.50, 0.94, -0.70, -0.20, 1.18, CARD_T)
pbm.box((-0.34, -0.46, 0.88), (0.16, -0.22, 1.08), STEEL, RUST)               # red steel toolbox
pbm.box((-0.18, -0.36, 1.08), (0.00, -0.32, 1.12), STEEL, (204, 208, 212))
parcel(pbm, 0.42, -0.56, 0.88, 1.00, -0.14, 1.16, CRATE_T)
pbm.solid((-1.32, -0.72, 0), (1.32, 0, 0.88))
pbm.solid((-1.08, -0.56, 0.88), (-0.60, -0.14, 1.20))
pbm.solid((-0.34, -0.46, 0.88), (0.16, -0.22, 1.12))
pbm.solid((0.42, -0.56, 0.88), (1.00, -0.14, 1.18))
bench2.occupies((-1.32, -0.72, 0), (1.32, 0, 1.20))
pbm.make()

# Two 55-gallon steel industrial drums in the south-east corner of the packing bay (x = 5.42, y = 1.56..2.12)
drums = sets.Set(p, 'steel drums', (X1 - 0.36, 1.62, F), 180, 33)
drm = drums.mesh
for dy, col in ((-0.26, (58, 92, 128)), (0.38, OLIVE)):
    drm.rod((dy, 0, 0.0), (dy, 0, 0.88), 0.28, STEEL, col, sides=12)
    for rz in (0.04, 0.30, 0.58, 0.85):
        drm.rod((dy, 0, rz), (dy, 0, rz + 0.025), 0.292, STEEL, col, sides=12)
drm.solid((-0.56, -0.30, 0), (0.68, 0.30, 0.88))
drums.occupies((-0.56, -0.30, 0), (0.68, 0.30, 0.90))
drm.make()

# Steel two-wheel hand truck (dolly) + loaded box parked neatly in north-east corner (clear of DOOR_N swing!)
dolly = sets.Set(p, 'hand truck', (X1 - 0.40, 5.95, F), 180, 34)
hlm = dolly.mesh
hlm.box((-0.24, -0.44, 0.06), (0.24, -0.06, 0.09), STEEL, (70, 74, 78))       # steel toe plate
for rx in (-0.20, 0.20):
    hlm.rod((rx, -0.06, 0.12), (rx, 0.04, 1.18), 0.022, STEEL, RUST, sides=8)  # twin rails
    hlm.rod((rx - 0.04, 0.04, 0.12), (rx + 0.04, 0.04, 0.12), 0.12, STEEL, (34, 36, 38), sides=10)
hlm.rod((-0.20, -0.02, 0.54), (0.20, -0.02, 0.54), 0.018, STEEL, RUST, sides=8)
hlm.rod((-0.20, 0.04, 1.18), (0.20, 0.04, 1.18), 0.022, STEEL, (34, 36, 38), sides=8)
parcel(hlm, -0.22, -0.42, 0.09, 0.22, -0.06, 0.62, CARD_T)
hlm.solid((-0.26, -0.46, 0), (0.26, 0.16, 1.20))
dolly.occupies((-0.26, -0.46, 0), (0.26, 0.16, 1.22))
hlm.make()

# Wall-mounted red fire extinguisher right inside the packing bay beside the doorway
ext = sets.Set(p, 'fire extinguisher', (4.82, Y_DIV1 + 0.10, F), 90, 35)
em = ext.mesh
em.rod((0, 0, 0.90), (0, 0, 1.38), 0.085, STEEL, (186, 38, 32), sides=10)
em.rod((0, 0, 1.38), (0, 0, 1.44), 0.03, STEEL, (38, 40, 42), sides=8)
em.box((-0.02, -0.06, 1.44), (0.02, 0.06, 1.48), STEEL, (38, 40, 42))
em.make()

# ---------------------------------------------------------------------------------------------------- interior signs, maps, mats & lamps
def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 40)
    q = [(-width / 2, -0.02, z - F - height / 2), (width / 2, -0.02, z - F - height / 2),
         (width / 2, -0.02, z - F + height / 2), (-width / 2, -0.02, z - F + height / 2)]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(X0 + 0.01, -2.20, 2.66, 0, MANIFEST_T, 1.62, 0.81, 'manifest')
hang(X0 + 0.01, -4.92, 1.72, 0, CAL_T, 0.56, 0.56, 'calendar')
hang(3.90, Y_DIV0 - 0.01, 2.66, 270, 'bf_safety', 0.96, 0.34, 'safety_door')
hang(2.94, Y_DIV0 - 0.01, 1.92, 270, 'bf_notice', 0.42, 0.42, 'notice')
sets.picture(p, (X0 + 0.01, -4.92, F), 0, image=pictures.state_map((-600, -1200), (1400, 400), (512, 384)),
             width=0.92, height=0.68, z=2.52, mount=0.03, frame=FRAME_COL)
sets.picture(p, (5.16, Y_DIV0, F), 270, image=pictures.state_map((-2400, -2800), (2800, 2800), (512, 512)),
             width=0.84, height=0.84, z=1.82, mount=0.03, frame=FRAME_COL)

# Ribbed black rubber entrance mats inside all 3 doors
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 45)
for x0, y0, x1, y1 in (
    (X1 - 0.82, DOOR_E_C - 0.54, X1 - 0.02, DOOR_E_C + 0.54),
    (DOOR_S_C - 0.54, Y0 + 0.02, DOOR_S_C + 0.54, Y0 + 0.82),
    (DOOR_N_C - 0.54, Y1 - 0.82, DOOR_N_C + 0.54, Y1 - 0.02),
):
    mats.mesh.face([(x0, y0, F + 0.006), (x1, y0, F + 0.006), (x1, y1, F + 0.006), (x0, y1, F + 0.006)],
                   (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Industrial ceiling lamps (cool-warm fluorescent panels across both zones)
sets.ceiling_lamps(p, (4.00, -3.10, F), 270, H - F, rows=2, columns=1, spacing=(2.0, 3.6), style='panel', colour=(244, 246, 236))
sets.ceiling_lamps(p, (4.00, 3.90, F), 270, H - F, rows=2, columns=1, spacing=(2.0, 2.8), style='panel', colour=(244, 246, 236))

# ---------------------------------------------------------------------------------------------------- people (3 workers + 1 customer)
CLERK = (2.64, -2.20)
PAY = (4.35, -2.20)
# Outside node stands around the south-east corner so customers spawn & walk in straight from the west side of the container stack,
# completely hidden from every office window, doorway, and interior node!
NODES = [
    (7.8, -8.4), (7.8, DOOR_E_C), (4.85, DOOR_E_C), (4.35, -2.20), (4.45, -0.45), (3.95, 2.05),
]
LINKS = '1-2,2-3,3-4,3-5,5-6'
EXITS = [(-2.0, -9.2), (-5.0, -9.2)]
SPOTS = [(4, 90), (5, 270), (6, 180)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.1), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.WarehouseBlueberry]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.WarehouseBlueberry]
Center=%s
Radius=45
PickRadius=30
Max=1
Interval=25,50
Clerk=95, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (box, ANGLE % 360, node(4.0, -1.0), *local(*CLERK, F + 1.0), turn(270), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))

CROWD = [
    (27, (3.42, DESK_Y), 90, 'PED, SEAT_idle'),                    # foreman seated at dispatch desk looking west at PC
    (50, (4.35, 3.65), 270, 'COP_AMBIENT, Copbrowse_loop'),        # warehouse worker checking parcel at packing bench
]
p.ini += '\n[Crowd.WarehouseBlueberry]\nRadius=45\nCenter=%s\n' % node(4.0, -1.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(7.6, DOOR_E_C, 0.35)
# Outer face of sw_cont03's recessed east corrugated sheet is at x = 5.852
p.opening((X1, DOOR_E[0], F), (5.852, DOOR_E[1], DOOR_E[2]), axis=0)
p.opening((DOOR_S[0], -7.00, F), (DOOR_S[1], Y0, DOOR_S[2]), axis=1)
p.opening((DOOR_N[0], Y1, F), (DOOR_N[1], 7.00, DOOR_N[2]), axis=1)
for a0, a1, z0, z1 in EAST_WINDOWS:
    p.opening((X1, a0, z0), (5.852, a1, z1), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'east door inside': (4.85, DOOR_E_C),
    'south door inside': (4.00, -5.80),
    'north door inside': (4.00, 5.80),
    'dispatch counter': PAY,
    'behind counter': CLERK,
    'dispatch desk': (3.95, DESK_Y),
    'waiting bench': (4.85, -4.35),
    'water cooler': (4.85, -6.10),
    'partition doorway': (3.90, 1.00),
    'pallet rack': (3.40, 2.90),
    'packing bench': (4.45, 3.65),
    'crate stack': (3.65, 5.40),
}.items()}

EYES = [local(*q) for q in (
    (4.85, DOOR_E_C, 1.65), (4.00, -5.80, 1.65), (4.00, 5.80, 1.65),
    (4.40, -2.50, 1.65), (4.40, -4.80, 1.65), (4.40, -0.40, 1.65),
    (2.65, -2.15, 1.65), (3.90, 1.00, 1.65), (3.90, 2.60, 1.65),
    (4.10, 4.40, 1.65), (4.60, 2.20, 1.65), (3.40, 4.20, 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((17.5, -1.60, 2.25), (5.8, -1.60, 1.85), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((4.00, 0.00, 22.0), (4.00, 0.02, 0.0), (1280, 800), 46, cut=B.position[2] + 3.05)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((4.90, -5.60, 1.72), (3.20, -1.20, 1.25), (1280, 800), 80)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((3.85, 0.25, 1.70), (4.10, 5.20, 1.15), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    south_ext = look((4.00, -16.5, 2.10), (4.00, -7.0, 1.80), (1280, 800), 56)
    south_ext.save(os.path.join(folder, 'south_ext.png'))
    north_ext = look((4.00, 15.5, 2.10), (4.00, 7.0, 1.80), (1280, 800), 56)
    north_ext.save(os.path.join(folder, 'north_ext.png'))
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
