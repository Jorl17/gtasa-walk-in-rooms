"""Flint County Produce Packing Works in cuntw_weefact1_ (Flint County, San Andreas, 1992).

A small rural farm packing shed occupying the east sawtooth bay behind the covered concrete loading dock:
- Roll-up metal loading bay door rolled open onto the original concrete dock with weathered teal canopy
- Weathered painted fascia sign "FLINT COUNTY PACKING" mounted on the front beam of the canopy
- Heavy scarred timber sorting and grading table stocked with sorted apples, oranges, potatoes and cabbages
- Vintage cast-iron platform floor scale with brass weigh beam and enameled dial
- Wooden pallets with stenciled burlap produce sacks and corrugated cardboard shipping boxes
- Galvanized farm wash basin with chrome tap and bucket for rinsing root crops
- Tiny plywood-partitioned office corner with wooden desk, rotary phone, ledger, filing cabinet, wastebasket, road map and calendar
- Back storage alcove with stocked green metal utility shelves and a wooden A-frame step ladder
- Three Flint County locals on daily shifts via life.Home
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col as col_mod
import cut
import dff
import life
import pictures
import scene
import sets
import txd
import visible
from place import Place

p = Place('PackingFlint', 'cuntw_weefact1_', (-259, -2205), 102800, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of cuntw_weefact1_ (rotated -64.5 deg in world):
# East sawtooth bay: outer walls x = 3.01..9.01, y = -11.48 (south/road loading dock).
# Concrete loading dock slab: x = 3.01..9.01, y = -16.59..-11.29, top z = 0.453..0.461.
# Canopy front vertical fascia: y = -15.34, z = 2.97..3.20 (top edge slopes to 3.43).
# Ground inside bay (x=1.5..9.0, y=-11.6..1.0): min 0.067, max 0.325.
# F = 0.51 is 18.5 cm above highest ground face and 4.9 cm above the loading dock slab.
F, H = 0.51, 3.38
X0, X1 = 3.16, 8.85              # inner faces of west and east walls (5.69 m wide)
Y0, Y1 = -11.32, -0.32           # inner faces of south and north walls (11.00 m deep)

# Exact painted loading-bay roller shutter opening on the south (-y) wall:
DOOR_X0, DOOR_X1 = 4.47, 7.55    # 3.08 m wide
DOOR_TOP = 3.08                  # 2.57 m clear above F = 0.51
SHUTTER_BOT = 2.86               # rolled-up shutter edge hangs down to 2.86 (2.35 m headroom above F)
DOOR_CX = (DOOR_X0 + DOOR_X1) / 2.0

# ---------------------------------------------------------------------------------------------------- textures
p.texture('gun_ceiling1128', like=('genintint711_1', 'gun_ceiling1128'))
for name in ('corugwall2-1', 'newall4-4', 'concretemanky', 'bluemetal05'):
    p.texture(name, like=('cuntwbt', name))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='arialbd', wear=True):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 28))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    if wear:
        arr = np.asarray(img, float) + np.random.RandomState(len(name) * 7 + w).normal(0, 5, (h, w, 1))
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return p.texture(name, img)


TEAL = (48, 86, 92)          # echoes the faded teal corrugated canopy outside
CREAM = (224, 218, 200)
INK = (38, 36, 32)
RUST = (134, 62, 42)
WALL_COL = (206, 202, 188)   # plain worn putty plaster upper wall
WOOD_DK = (104, 78, 52)
IRON = (68, 72, 74)
STEEL = sets.STEEL

# Plain worn poured concrete floor with subtle expansion joints & faint trowel wear
rng = np.random.RandomState(101)
conc = np.full((256, 256, 3), (126, 124, 118), dtype=float)
yy, xx = np.mgrid[0:256, 0:256]
mottle = np.sin(xx / 28.0) * np.cos(yy / 31.0) * 6.0 + np.sin((xx + yy) / 17.0) * 4.0
conc += mottle[:, :, None] + rng.normal(0, 7, (256, 256, 1))
for g in (0, 127, 128, 255):
    conc[g, :] -= 22
    conc[:, g] -= 22
FLOOR_T = p.texture('pf_conc', Image.fromarray(np.clip(conc, 0, 255).astype(np.uint8)), plain=True)

# Plain worn plaster wall texture
wall_arr = np.full((128, 128, 3), (222, 220, 212), dtype=float)
wall_arr += np.random.RandomState(102).normal(0, 4.5, (128, 128, 1))
for y in range(128):
    wall_arr[y, :] -= max(0, (y - 96) * 0.45)
WALL_T = p.texture('pf_wall', Image.fromarray(np.clip(wall_arr, 0, 255).astype(np.uint8)), plain=True)
PAINT = WALL_T

# Subtle concrete-block lower dado texture
blk = Image.new('RGB', (128, 128), (156, 160, 152))
db = ImageDraw.Draw(blk)
b_rng = np.random.RandomState(103)
for row in range(8):
    y0 = row * 16
    off = 16 if row % 2 else 0
    for col in range(-1, 5):
        x0 = col * 32 + off
        s = int(b_rng.randint(-7, 8))
        db.rectangle((x0 + 1, y0 + 1, x0 + 30, y0 + 14), fill=(154 + s, 158 + s, 148 + s))
b_arr = np.asarray(blk, float) + b_rng.normal(0, 4.5, (128, 128, 1))
DADO_T = p.texture('pf_dado', Image.fromarray(np.clip(b_arr, 0, 255).astype(np.uint8)), plain=True)

# Weathered raw pine planks (sorting table, pallets, office partition)
p_rng = np.random.RandomState(104)
wood = np.full((128, 128, 3), (176, 142, 102), dtype=float)
for x in range(0, 128, 16):
    wood[:, x:x + 16] += p_rng.uniform(-12, 12)
    wood[:, x:x + 1] -= 34
wood += np.sin(np.linspace(0, 32, 128))[None, :, None] * 4.5 + p_rng.normal(0, 4.5, (128, 128, 1))
WOOD_T = p.texture('pf_wood', Image.fromarray(np.clip(wood, 0, 255).astype(np.uint8)), plain=True)

# Office worn grey-green linoleum mat (distinct from concrete, clearly NOT dirt)
lino = np.full((128, 128, 3), (108, 118, 108), dtype=float)
for x in range(0, 128, 32):
    lino[:, x:x + 1] -= 18
for y in range(0, 128, 32):
    lino[y:y + 1, :] -= 18
lino += np.random.RandomState(105).normal(0, 4.5, (128, 128, 1))
LINO_T = p.texture('pf_lino', Image.fromarray(np.clip(lino, 0, 255).astype(np.uint8)), plain=True)

# Plain burlap weave (for sack tops and sides without squished text)
burlap = np.full((128, 128, 3), (186, 164, 126), dtype=float)
byy, bxx = np.mgrid[0:128, 0:128]
burlap += (((bxx % 4 == 0).astype(float) + (byy % 4 == 0).astype(float)) * -8.0)[:, :, None]
burlap += np.random.RandomState(107).normal(0, 6.0, (128, 128, 1))
BURLAP_T = p.texture('pf_burlap', Image.fromarray(np.clip(burlap, 0, 255).astype(np.uint8)), plain=True)


def make_sack_label(tname, farm, crop, wt, accent):
    img = Image.new('RGB', (256, 256), (186, 164, 126))
    arr = np.asarray(img, float)
    yy2, xx2 = np.mgrid[0:256, 0:256]
    weave = ((xx2 % 4 == 0).astype(float) + (yy2 % 4 == 0).astype(float)) * -7.0
    arr += weave[:, :, None] + np.random.RandomState(len(tname) * 19).normal(0, 6.5, (256, 256, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    ds = ImageDraw.Draw(img)
    ds.rectangle((26, 54, 230, 202), outline=accent, width=5)
    ds.text((128, 98), farm, font=font(24, 'arialbd'), fill=(58, 48, 38), anchor='mm')
    ds.text((128, 142), crop, font=font(34, 'arialbd'), fill=accent, anchor='mm')
    ds.text((128, 180), wt, font=font(20, 'arialbd'), fill=(58, 48, 38), anchor='mm')
    return p.texture(tname, img)


SACK_POT = make_sack_label('pf_sack_pot', 'WHETSTONE FARM', 'POTATOES', '50 LB NET WT', (52, 46, 38))
SACK_ONI = make_sack_label('pf_sack_oni', 'FLINT VALLEY', 'ONIONS', '50 LB NET WT', (126, 56, 38))

# Corrugated brown cardboard shipping box stencil
box_img = Image.new('RGB', (256, 256), (176, 140, 96))
barr = np.asarray(box_img, float) + np.random.RandomState(106).normal(0, 6, (256, 256, 1))
box_img = Image.fromarray(np.clip(barr, 0, 255).astype(np.uint8))
dbx = ImageDraw.Draw(box_img)
dbx.rectangle((0, 118, 256, 138), fill=(154, 120, 78))
dbx.rectangle((28, 44, 228, 212), outline=(44, 38, 32), width=3)
dbx.text((128, 84), 'FLINT VALLEY', font=font(26, 'arialbd'), fill=(44, 38, 32), anchor='mm')
dbx.text((128, 128), 'FRESH PRODUCE', font=font(22, 'arialbd'), fill=(122, 46, 34), anchor='mm')
dbx.text((128, 174), 'GRADE A  -  30 LB', font=font(18, 'arialbd'), fill=(44, 38, 32), anchor='mm')
BOX_T = p.texture('pf_box', box_img)

# Round vintage cream enameled scale dial
dial = Image.new('RGB', (256, 256), (228, 222, 204))
dd = ImageDraw.Draw(dial)
dd.ellipse((8, 8, 248, 248), outline=(56, 58, 60), width=10)
dd.ellipse((24, 24, 232, 232), outline=(88, 84, 76), width=2)
for i in range(20):
    ang = math.radians(-90 + i * 18)
    r0 = 84 if i % 2 == 0 else 94
    dd.line((128 + r0 * math.cos(ang), 128 + r0 * math.sin(ang),
             128 + 106 * math.cos(ang), 128 + 106 * math.sin(ang)),
            fill=(38, 36, 32), width=4 if i % 2 == 0 else 2)
dd.text((128, 92), 'FLINT SCALE', font=font(16, 'arialbd'), fill=(58, 54, 48), anchor='mm')
dd.text((128, 172), 'MAX 500 LB', font=font(15, 'arialbd'), fill=RUST, anchor='mm')
na = math.radians(-90 + 36)
dd.line((128, 128, 128 + 86 * math.cos(na), 128 + 86 * math.sin(na)), fill=(168, 42, 34), width=5)
dd.ellipse((118, 118, 138, 138), fill=(52, 50, 48))
SCALE_T = p.texture('pf_scale', dial)

# Round wall clock face (cream circle filling full texture, framed in real 3D steel cylinder bezel)
clk = Image.new('RGB', (256, 256), (232, 228, 214))
dc = ImageDraw.Draw(clk)
dc.ellipse((4, 4, 252, 252), fill=(232, 228, 214), outline=(48, 52, 54), width=14)
for i in range(12):
    ang = math.radians(i * 30 - 90)
    dc.line((128 + 86 * math.cos(ang), 128 + 86 * math.sin(ang),
             128 + 104 * math.cos(ang), 128 + 104 * math.sin(ang)), fill=INK, width=6)
dc.line((128, 128, 128 + 56 * math.cos(math.radians(30 - 90)), 128 + 56 * math.sin(math.radians(30 - 90))), fill=INK, width=9)
dc.line((128, 128, 128 + 84 * math.cos(math.radians(150 - 90)), 128 + 84 * math.sin(math.radians(150 - 90))), fill=INK, width=6)
dc.ellipse((118, 118, 138, 138), fill=RUST)
CLOCK_T = p.texture('pf_clock', clk)

# Clean 1992 August calendar
cal = Image.new('RGB', (256, 256), (232, 228, 216))
dca = ImageDraw.Draw(cal)
dca.rectangle((0, 0, 255, 72), fill=TEAL)
dca.text((128, 28), 'FLINT COUNTY', font=font(22, 'arialbd'), fill=CREAM, anchor='mm')
dca.text((128, 54), 'AUGUST 1992', font=font(18, 'arialbd'), fill=(224, 210, 152), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dca.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=RUST if i == 0 else TEAL, anchor='mm')
dca.line((10, 105, 246, 105), fill=(170, 166, 156), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 12:
            dca.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RUST, width=2)
        dca.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dca.rectangle((2, 2, 253, 253), outline=IRON, width=4)
CAL_T = p.texture('pf_cal', cal)

# Exterior fascia sign & interior boards
sign('pf_ext_sign', (512, 128), TEAL, [(0.5, 'FLINT COUNTY PACKING', .44, CREAM)], border=CREAM, face='arialbd')
sign('pf_hours', (256, 256), CREAM, [
    (0.18, 'RECEIVING', .18, TEAL),
    (0.40, 'Mon - Sat', .12, INK),
    (0.55, '6 AM - 4 PM', .13, INK),
    (0.74, 'Weigh before unloading', .08, RUST),
    (0.88, 'Flint County, SA', .09, TEAL),
], border=TEAL)
sign('pf_board', (512, 256), (40, 46, 42), [
    (0.18, 'DAILY TALLY - IN', .17, (226, 214, 156)),
    (0.40, 'Whetstone  -  18 sacks pot.', .12, CREAM),
    (0.57, 'Beacon Hill  -  12 cr. apples', .12, CREAM),
    (0.74, 'Back Pasture  -  9 cr. onions', .12, CREAM),
    (0.90, 'Haul to LS market Thu 5 am', .10, (194, 212, 196)),
], border=(114, 88, 60))
sign('pf_notice', (256, 256), (232, 224, 200), [
    (0.18, 'SHIPPING', .15, TEAL),
    (0.38, 'Flatbed Tue & Fri', .11, INK),
    (0.56, 'Return empty crates', .10, RUST),
    (0.74, 'Keep bay clear', .10, INK),
    (0.89, 'Close gate at dusk', .09, INK),
], border=WOOD_DK)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    bands = (
        (F, F + 1.15, DADO_T, 1.4, (228, 228, 220)),
        (F + 1.15, H, WALL_T, 1.5, WALL_COL),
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
    for z0, z1, col, thick in ((F + 1.13, F + 1.18, IRON, 0.022), (F, F + 0.10, (74, 78, 76), 0.022)):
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
                w0, w1 = sorted((at, at + 0.10 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Concrete floor slab (solid underneath so nothing falls through)
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 2.0)
flat(DOOR_X0, -11.49, DOOR_X1, Y0, F, True, FLOOR_T, 2.0)
# Thin steel threshold lip between concrete dock (0.46) and room floor (F=0.51)
m.box((DOOR_X0, -11.50, 0.458), (DOOR_X1, -11.46, F + 0.002), STEEL, (92, 96, 98), solid=True)
# Subtle faded yellow painted safety line inside loading bay
m.face([(DOOR_X0 - 0.10, -10.82, F + 0.003), (DOOR_X1 + 0.10, -10.82, F + 0.003),
        (DOOR_X1 + 0.10, -10.72, F + 0.003), (DOOR_X0 - 0.10, -10.72, F + 0.003)],
       (0, 0, 1), PAINT, (196, 168, 72))

# Office corner linoleum mat (flush 4 mm above concrete)
m.face([(X0 + 0.02, -2.82, F + 0.004), (5.84, -2.82, F + 0.004),
        (5.84, Y1 - 0.02, F + 0.004), (X0 + 0.02, Y1 - 0.02, F + 0.004)],
       (0, 0, 1), LINO_T, (255, 255, 255), 1.6)

# Ceiling with exposed dark steel rafters (skip invisible top face 'Z' so floors.py never flags roof gap)
flat(X0, Y0, X1, Y1, H, False, 'gun_ceiling1128', 1.6, light=1.15)
for by in (-9.6, -7.2, -4.8, -2.4):
    m.box((X0, by - 0.07, H - 0.14), (X1, by + 0.07, H), STEEL, (76, 80, 82), skip='Z')
# Conduit run along east wall
m.rod((X1 - 0.06, Y0 + 0.2, H - 0.22), (X1 - 0.06, Y1 - 0.2, H - 0.22), 0.022, STEEL, (124, 128, 130), sides=6)

m.solid((X0 - 0.15, Y0 - 0.18, F - 0.16), (X1 + 0.15, Y1 + 0.15, F))

south_holes = [(DOOR_X0, DOOR_X1, F, DOOR_TOP)]
wall(1, Y0, X0, X1, 1, south_holes)
wall(1, Y1, X0, X1, -1)
wall(0, X0, Y0, Y1, 1)
wall(0, X1, Y0, Y1, -1)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(1, Y1, X0, X1, 1)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(0, X1, Y0, Y1, 1)

# Rolled-up teal corrugated metal loading bay door drum, sealed lintel & steel side guide tracks
m.box((DOOR_X0 - 0.08, Y0, 2.94), (DOOR_X1 + 0.08, Y0 + 0.34, 3.30), 'corugwall2-1', (218, 224, 222), solid=True, skip='Z')
m.box((DOOR_X0 - 0.04, -11.50, SHUTTER_BOT), (DOOR_X1 + 0.04, Y0 + 0.08, 3.12), 'corugwall2-1', (212, 220, 218), solid=True)
m.box((DOOR_X0 - 0.04, -11.51, SHUTTER_BOT), (DOOR_X1 + 0.04, Y0 + 0.08, SHUTTER_BOT + 0.04), STEEL, (72, 76, 78))
for rx in (DOOR_X0 - 0.01, DOOR_X1 - 0.06):
    m.box((rx, -11.50, F), (rx + 0.07, Y0 + 0.08, 3.12), STEEL, (78, 82, 84))
m.make()

# Simple weathered concrete side step at east edge of loading dock (outside building shell, with real collision)
_xv = np.array([
    [0.0, -0.85, 0.0], [0.40, -0.85, 0.0], [0.40, 0.85, 0.0], [0.0, 0.85, 0.0],
    [0.0, -0.85, 0.26], [0.40, -0.85, 0.26], [0.40, 0.85, 0.26], [0.0, 0.85, 0.26],
], float)
_xt = np.array([[4, 5, 6], [4, 6, 7], [0, 3, 2], [0, 2, 1], [1, 2, 6], [1, 6, 5],
                [0, 4, 7], [0, 7, 3], [0, 1, 5], [0, 5, 4], [2, 3, 7], [2, 7, 6]])
_xmat = np.zeros(len(_xt), int)
_xuv = np.array([[0, 0], [0.4, 0], [0.4, 1.7], [0, 1.7], [0, 0], [0.4, 0], [0.4, 1.7], [0, 1.7]], float)
_xn = np.array([[0, 0, -1]] * 4 + [[0, 0, 1]] * 4, float)
_xday = np.full((8, 4), 215, np.uint8)
_xmats = [dff.material('concretemanky', (210, 208, 202, 255), (1.0, 0.0, 1.0))]
_step_col = col_mod.Collision('pf_dock_step', 0)
_step_col.boxes.append([0.0, -0.85, 0.0, 0.40, 0.85, 0.26, 0, 0, 0, 0])
_step_thing = p.make([dff.Part(_xv, _xt, _xmat, _xmats, _xuv, _xn, _xday, _xday)], (9.02, -14.00, 0.0), collision=_step_col)
_step_thing.outside, _step_thing.group = True, visible.Group.ALWAYS

# Exterior weathered sign mounted cleanly on the FRONT vertical fascia of the teal canopy (fully readable from the road!)
_sw, _sh, _sd = 3.50, 0.44, 0.04
_sv = np.array([
    [-_sw / 2, -_sd, 2.98], [_sw / 2, -_sd, 2.98], [_sw / 2, -_sd, 2.98 + _sh], [-_sw / 2, -_sd, 2.98 + _sh],
    [-_sw / 2, 0.0, 2.98], [_sw / 2, 0.0, 2.98], [_sw / 2, 0.0, 2.98 + _sh], [-_sw / 2, 0.0, 2.98 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4],
                [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('pf_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*TEAL, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (DOOR_CX, -15.375, 0.0))

# ---------------------------------------------------------------------------------------------------- cut cuntw_weefact1_
ROOM = ((X0 - 0.02, Y0 - 0.02, 0.44), (X1 + 0.02, Y1 + 0.02, H + 0.02))
vis_door = ((DOOR_X0, -11.55, 0.465), (DOOR_X1, Y0 + 0.02, DOOR_TOP))
col_door = ((DOOR_X0, -11.60, 0.462), (DOOR_X1, Y0 + 0.04, DOOR_TOP + 0.02))

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    q = cut.part(q, *vis_door, **p.in_building(B))
    parts.append(q)
parts.append(cut.frame((DOOR_X0, -11.48, 0.46), (DOOR_X1, Y0, DOOR_TOP), 1, 'newall4-4', uv=0.25))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
solid = cut.collision(solid, *col_door, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False, solid_box=None):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if solid_box is not None:
        s.mesh.solid(*solid_box)
        s.mesh.make()
    elif collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def pallet(mesh, cx, cy, w, d, h=0.13):
    for dx in (-w * 0.42, 0.0, w * 0.42):
        mesh.box((cx + dx - 0.05, cy - d / 2, 0.0), (cx + dx + 0.05, cy + d / 2, h - 0.03), WOOD_T, (166, 134, 96))
    n = max(4, int(round(d / 0.19)))
    step = (d - 0.12) / (n - 1)
    for i in range(n):
        yy = cy - d / 2 + 0.06 + i * step
        mesh.box((cx - w / 2, yy - 0.055, h - 0.03), (cx + w / 2, yy + 0.055, h), WOOD_T, (194, 162, 118))


def sack(mesh, cx, cy, z, w=0.52, d=0.38, h=0.22, label_tex=SACK_POT):
    """A plump burlap produce sack with plain woven sides/top and stenciled front label facing aisle."""
    fmap = {'x': dict(texture=label_tex, colour=(245, 240, 228), fit=True),
            'X': dict(texture=label_tex, colour=(245, 240, 228), fit=True)}
    mesh.box((cx - w / 2, cy - d / 2, z), (cx + w / 2, cy + d / 2, z + h * 0.72),
             BURLAP_T, (242, 236, 224), faces=fmap, solid=True)
    mesh.box((cx - w * 0.44, cy - d * 0.44, z + h * 0.72), (cx + w * 0.44, cy + d * 0.44, z + h),
             BURLAP_T, (228, 220, 204), solid=True)


def produce_crate(mesh, cx, cy, z, w=0.64, d=0.44, h=0.26, kind='apples'):
    mesh.box((cx - w / 2, cy - d / 2, z), (cx + w / 2, cy + d / 2, z + 0.03), WOOD_T, (176, 144, 102))
    t = 0.025
    mesh.box((cx - w / 2, cy - d / 2, z + 0.03), (cx - w / 2 + t, cy + d / 2, z + h), WOOD_T, (192, 158, 114))
    mesh.box((cx + w / 2 - t, cy - d / 2, z + 0.03), (cx + w / 2, cy + d / 2, z + h), WOOD_T, (192, 158, 114))
    mesh.box((cx - w / 2 + t, cy - d / 2, z + 0.03), (cx + w / 2 - t, cy - d / 2 + t, z + h), WOOD_T, (186, 152, 108))
    mesh.box((cx - w / 2 + t, cy + d / 2 - t, z + 0.03), (cx + w / 2 - t, cy + d / 2, z + h), WOOD_T, (186, 152, 108))
    cols = {
        'apples': ((168, 46, 38), (184, 58, 42), (146, 42, 34)),
        'oranges': ((218, 116, 34), (206, 104, 30), (226, 132, 42)),
        'potatoes': ((168, 134, 92), (154, 120, 82), (180, 146, 104)),
        'cabbages': ((92, 136, 68), (106, 150, 78), (82, 122, 60)),
    }[kind]
    pr = 0.072 if kind == 'cabbages' else 0.052
    nx = max(3, int((w - 0.12) / (pr * 2.05)))
    ny = max(2, int((d - 0.10) / (pr * 2.05)))
    for i in range(nx):
        for j in range(ny):
            ox = cx - w / 2 + 0.08 + i * ((w - 0.16) / max(1, nx - 1))
            oy = cy - d / 2 + 0.08 + j * ((d - 0.16) / max(1, ny - 1))
            # Subtle natural jitter & rounded 2-tier mound
            jx = ((i * 7 + j * 3) % 5 - 2) * 0.004
            jy = ((i * 5 + j * 11) % 5 - 2) * 0.004
            c = cols[(i * 3 + j * 5) % len(cols)]
            base = z + h - 0.055
            mesh.rod((ox + jx, oy + jy, base), (ox + jx, oy + jy, base + pr * 0.9), pr * 0.85, PAINT, c, sides=7, end_radius=pr)
            mesh.rod((ox + jx, oy + jy, base + pr * 0.9), (ox + jx, oy + jy, base + pr * 1.45), pr, PAINT, c, sides=7, end_radius=pr * 0.52)


# ---------------------------------------------------------------------------------------------------- center sorting table
ST_X, ST_Y = 5.80, -6.05
sort_tbl = sets.Set(p, 'sorting table', (ST_X, ST_Y, F), 270, 10)
tm = sort_tbl.mesh
TW, TL, TH = 1.00, 3.20, 0.84
tm.box((-TW / 2, -TL / 2, TH - 0.05), (TW / 2, TL / 2, TH), WOOD_T, (206, 174, 130))
tm.box((-TW / 2, -TL / 2, TH), (-TW / 2 + 0.035, TL / 2, TH + 0.045), WOOD_T, (186, 152, 108))
tm.box((TW / 2 - 0.035, -TL / 2, TH), (TW / 2, TL / 2, TH + 0.045), WOOD_T, (186, 152, 108))
tm.box((-0.02, -TL / 2 + 0.35, TH), (0.02, TL / 2 - 0.35, TH + 0.06), WOOD_T, (166, 134, 94))
for lx in (-TW / 2 + 0.06, TW / 2 - 0.14):
    for ly in (-TL / 2 + 0.08, -0.04, TL / 2 - 0.16):
        tm.box((lx, ly, 0.0), (lx + 0.08, ly + 0.08, TH - 0.05), WOOD_T, (148, 118, 82))
tm.box((-TW / 2 + 0.08, -TL / 2 + 0.12, 0.22), (TW / 2 - 0.08, TL / 2 - 0.12, 0.255), WOOD_T, (176, 146, 108))
tm.box((-0.34, -1.05, 0.255), (0.34, -0.25, 0.36), BOX_T, (226, 214, 194), fit=True)
tm.box((-0.30, 0.45, 0.255), (0.32, 1.15, 0.44), BOX_T, (218, 206, 186), fit=True)
produce_crate(tm, -0.22, -1.05, TH, w=0.44, d=0.62, h=0.20, kind='apples')
produce_crate(tm, 0.23, -1.05, TH, w=0.44, d=0.62, h=0.20, kind='oranges')
produce_crate(tm, -0.22, -0.28, TH, w=0.44, d=0.62, h=0.20, kind='potatoes')
produce_crate(tm, 0.23, -0.28, TH, w=0.44, d=0.62, h=0.20, kind='cabbages')
tm.box((-0.34, 0.55, TH), (0.34, 1.05, TH + 0.28), BOX_T, (238, 228, 212), fit=True)
tm.rod((-0.36, 1.32, TH + 0.11), (0.36, 1.32, TH + 0.11), 0.09, PAINT, (186, 152, 106), sides=10)
tm.box((-0.40, 1.28, TH), (-0.36, 1.36, TH + 0.18), STEEL, IRON)
tm.box((0.36, 1.28, TH), (0.40, 1.36, TH + 0.18), STEEL, IRON)
tm.box((-0.28, -1.48, TH), (0.28, -1.39, TH + 0.04), STEEL, (152, 156, 158))
tm.rod((0.0, -1.43, TH + 0.04), (0.0, -1.43, TH + 0.11), 0.025, STEEL, IRON, sides=6)
tm.rod((0.0, -1.43, TH + 0.11), (0.0, -1.43, TH + 0.14), 0.11, STEEL, (186, 190, 194), sides=10, end_radius=0.13)
tm.solid((-TW / 2, -TL / 2, 0.0), (TW / 2, TL / 2, TH + 0.06))
sort_tbl.occupies((-TW / 2, -TL / 2, 0.0), (TW / 2, TL / 2, TH + 0.30))
tm.make()

# ---------------------------------------------------------------------------------------------------- east wall: platform scale, pallets, hand truck
scale = sets.Set(p, 'platform scale', (8.27, -8.45, F), 180, 12)
scm = scale.mesh
scm.box((-0.43, -0.43, 0.0), (0.43, 0.43, 0.11), STEEL, (76, 80, 82))
scm.box((-0.40, -0.40, 0.11), (0.40, 0.40, 0.12), STEEL, (108, 112, 114))
scm.box((-0.14, 0.30, 0.11), (0.14, 0.43, 0.24), STEEL, (58, 62, 64))
scm.box((-0.065, 0.34, 0.24), (0.065, 0.42, 1.38), STEEL, (58, 62, 64))
scm.box((-0.03, -0.05, 1.18), (0.03, 0.42, 1.24), STEEL, (192, 162, 86))
scm.box((-0.045, 0.12, 1.16), (0.045, 0.20, 1.26), STEEL, (214, 182, 96))
scm.box((-0.24, 0.28, 1.38), (0.24, 0.38, 1.86), STEEL, (58, 62, 64))
scm.face([(-0.21, 0.275, 1.41), (0.21, 0.275, 1.41), (0.21, 0.275, 1.83), (-0.21, 0.275, 1.83)],
         (0, -1, 0), SCALE_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
sack(scm, 0.0, -0.04, 0.12, w=0.56, d=0.40, h=0.26, label_tex=SACK_POT)
scm.solid((-0.43, -0.43, 0.0), (0.43, 0.43, 0.38))
scm.solid((-0.18, 0.28, 0.38), (0.18, 0.44, 1.86))
scale.occupies((-0.43, -0.43, 0.0), (0.43, 0.43, 1.88))
scm.make()

epal = sets.Set(p, 'east pallets', (0, 0, F), 270, 14)
em = epal.mesh
pallet(em, 8.26, -6.70, 1.06, 1.22)
produce_crate(em, 8.26, -6.98, 0.13, w=0.72, d=0.50, h=0.28, kind='oranges')
produce_crate(em, 8.26, -6.40, 0.13, w=0.72, d=0.50, h=0.28, kind='apples')
produce_crate(em, 8.26, -6.98, 0.41, w=0.68, d=0.46, h=0.26, kind='potatoes')
em.box((7.88, -6.64, 0.41), (8.62, -6.16, 0.88), BOX_T, (238, 228, 212), fit=True, solid=True)

pallet(em, 8.26, -5.00, 1.06, 1.22)
em.box((7.84, -5.52, 0.13), (8.66, -4.96, 0.62), BOX_T, (236, 226, 208), fit=True, solid=True)
em.box((7.88, -5.48, 0.62), (8.62, -4.98, 1.06), BOX_T, (226, 216, 198), fit=True, solid=True)
em.box((7.84, -4.90, 0.13), (8.66, -4.42, 0.56), BOX_T, (230, 220, 204), fit=True, solid=True)
produce_crate(em, 8.25, -4.66, 0.56, w=0.70, d=0.46, h=0.26, kind='cabbages')
em.solid((7.73, -7.31, 0.0), (8.79, -6.09, 0.90))
em.solid((7.73, -5.61, 0.0), (8.79, -4.39, 1.08))
epal.occupies((7.73, -7.31, 0.0), (8.79, -4.39, 1.10))
em.make()

ht = sets.Set(p, 'hand truck', (8.58, -10.50, F), 180, 15)
hm = ht.mesh
for rx in (-0.20, 0.20):
    hm.rod((rx, -0.02, 0.12), (rx, 0.14, 1.18), 0.02, STEEL, (148, 52, 38), sides=6)
    hm.rod((rx, 0.14, 1.18), (rx, 0.26, 1.24), 0.02, STEEL, (46, 48, 50), sides=6)
for rz, ry in ((0.30, 0.01), (0.56, 0.05), (0.82, 0.09), (1.06, 0.12)):
    hm.box((-0.20, ry - 0.012, rz - 0.02), (0.20, ry + 0.012, rz + 0.02), STEEL, (148, 52, 38))
hm.box((-0.24, -0.34, 0.008), (0.24, 0.02, 0.032), STEEL, IRON)
for wx in (-0.26, 0.26):
    hm.rod((wx - 0.03, 0.09, 0.12), (wx + 0.03, 0.09, 0.12), 0.12, STEEL, (38, 40, 42), sides=10)
    hm.rod((wx - 0.035, 0.09, 0.12), (wx + 0.035, 0.09, 0.12), 0.045, STEEL, (168, 172, 176), sides=8)
hm.solid((-0.28, -0.34, 0.0), (0.28, 0.24, 1.24))
ht.occupies((-0.28, -0.34, 0.0), (0.28, 0.24, 1.26))
hm.make()

# ---------------------------------------------------------------------------------------------------- west wall: pallets of burlap sacks & wash basin
wpal = sets.Set(p, 'west sack pallets', (0, 0, F), 270, 16)
wm = wpal.mesh
pallet(wm, 3.71, -8.30, 1.02, 1.20)
for row, z in enumerate((0.13, 0.35, 0.57)):
    off = 0.03 if row % 2 else -0.02
    sack(wm, 3.68 + off, -8.60, z, w=0.72, d=0.46, h=0.22, label_tex=SACK_POT)
    sack(wm, 3.68 - off, -8.02, z, w=0.72, d=0.46, h=0.22, label_tex=SACK_POT)
pallet(wm, 3.71, -6.75, 1.02, 1.20)
for row, z in enumerate((0.13, 0.35)):
    off = -0.02 if row % 2 else 0.03
    sack(wm, 3.68 + off, -7.04, z, w=0.72, d=0.46, h=0.22, label_tex=SACK_ONI)
    sack(wm, 3.68 - off, -6.46, z, w=0.72, d=0.46, h=0.22, label_tex=SACK_ONI)
sack(wm, 3.62, -6.78, 0.57, w=0.68, d=0.44, h=0.22, label_tex=SACK_ONI)
# Solid core boxes spanning the pallet height so looks.py sees the whole stack as solid
wm.solid((3.20, -8.90, 0.0), (4.22, -7.70, 0.80))
wm.solid((3.20, -7.35, 0.0), (4.22, -6.15, 0.80))
wpal.occupies((3.20, -8.90, 0.0), (4.22, -6.15, 0.82))
wm.make()

# Galvanized farm wash/rinse sink bench built directly in building frame (facing=270) flush against west wall X0=3.16!
sink = sets.Set(p, 'wash sink', (0, 0, F), 270, 18)
skm = sink.mesh
SX0, SX1, SY0, SY1 = X0, X0 + 0.74, -5.60, -4.10
for lx in (SX0 + 0.04, SX1 - 0.09):
    for ly in (SY0 + 0.04, SY1 - 0.09):
        skm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.82), STEEL, IRON)
skm.box((SX0 + 0.05, SY0 + 0.05, 0.22), (SX1 - 0.05, SY1 - 0.05, 0.25), STEEL, (118, 122, 124))
skm.box((SX0, SY0, 0.82), (SX1, SY1, 0.86), STEEL, (176, 182, 184))
skm.box((SX0, SY0, 0.86), (SX0 + 0.04, SY1, 1.12), STEEL, (176, 182, 184))
skm.box((SX0 + 0.14, SY0 + 0.36, 0.86), (SX1 - 0.12, SY1 - 0.36, 0.875), STEEL, (88, 96, 102))
skm.rod(((SX0 + SX1) / 2, (SY0 + SY1) / 2, 0.875), ((SX0 + SX1) / 2, (SY0 + SY1) / 2, 0.882), 0.04, STEEL, (36, 38, 40), sides=8)
skm.box((SX0 + 0.28, SY0 + 0.14, 0.86), (SX0 + 0.48, SY0 + 0.26, 0.895), WOOD_T, (186, 152, 108))
skm.box((SX0 + 0.26, SY1 - 0.22, 0.86), (SX0 + 0.38, SY1 - 0.12, 0.89), PAINT, (218, 214, 194))
skm.solid((SX0, SY0, 0.0), (SX1, SY1, 0.86))
sink.occupies((SX0, SY0, 0.0), (SX1, SY1, 1.15))
skm.make()
sets.tap(p, (SX0 + 0.14, (SY0 + SY1) / 2, F + 0.86), 0, seed=19)

# ---------------------------------------------------------------------------------------------------- tiny office corner (NW)
off = sets.Set(p, 'office partition', (0, 0, F), 270, 20)
om = off.mesh
om.box((X0, -2.90, 0.0), (4.75, -2.80, 1.12), WOOD_T, (186, 158, 122))
om.box((X0, -2.91, 0.0), (4.75, -2.79, 0.09), PAINT, IRON)
om.box((X0, -2.92, 1.12), (4.75, -2.78, 1.18), WOOD_T, (132, 102, 72))
for px in (4.67, 5.86):
    om.box((px, -2.91, 0.0), (px + 0.08, -2.79, 2.30), WOOD_T, (124, 96, 68))
om.box((X0, -2.91, 2.22), (5.94, -2.79, 2.30), WOOD_T, (124, 96, 68))
om.box((3.90, -2.89, 1.18), (3.96, -2.81, 2.22), WOOD_T, (132, 102, 72))
om.box((5.86, -2.80, 0.0), (5.94, Y1, 1.12), WOOD_T, (186, 158, 122))
om.box((5.85, -2.80, 0.0), (5.95, Y1, 0.09), PAINT, IRON)
om.box((5.84, -2.80, 1.12), (5.96, Y1, 1.18), WOOD_T, (132, 102, 72))
om.box((5.85, -2.80, 2.22), (5.95, Y1, 2.30), WOOD_T, (124, 96, 68))
om.box((5.86, -1.60, 1.18), (5.94, -1.54, 2.22), WOOD_T, (132, 102, 72))
om.solid((X0, -2.90, 0.0), (4.75, -2.80, 2.30))
om.solid((5.86, -2.85, 0.0), (5.94, Y1, 2.30))
off.occupies((X0, -2.90, 0.0), (4.75, -2.80, 2.32))
off.occupies((5.86, -2.85, 0.0), (5.94, Y1, 2.32))
om.make()

# Office desk + real-size small metal wastebasket right beside it (zero clash!)
desk = sets.Set(p, 'office desk', (3.98, -0.69, F), 270, 22)
dm = desk.mesh
dm.box((-0.68, -0.35, 0.70), (0.68, 0.35, 0.74), WOOD_T, (192, 158, 118))
dm.box((-0.66, -0.32, 0.0), (-0.28, 0.32, 0.70), WOOD_T, (158, 126, 90))
dm.box((0.28, -0.32, 0.0), (0.66, 0.32, 0.70), WOOD_T, (158, 126, 90))
dm.box((-0.28, 0.28, 0.20), (0.28, 0.32, 0.70), WOOD_T, (148, 116, 82))
for dz in (0.14, 0.34, 0.54):
    for sx in (-0.47, 0.47):
        dm.box((sx - 0.16, -0.33, dz - 0.06), (sx + 0.16, -0.315, dz + 0.06), WOOD_T, (176, 142, 102))
        dm.box((sx - 0.05, -0.345, dz - 0.01), (sx + 0.05, -0.33, dz + 0.01), STEEL, (196, 198, 200))
dm.box((-0.24, -0.18, 0.74), (0.18, 0.14, 0.765), PAINT, (238, 234, 218))
dm.box((-0.25, -0.19, 0.738), (0.19, 0.15, 0.745), PAINT, TEAL)
dm.box((0.26, -0.10, 0.74), (0.50, 0.20, 0.78), PAINT, (232, 226, 208))
dm.rod((-0.50, 0.16, 0.74), (-0.50, 0.16, 0.77), 0.08, STEEL, (54, 78, 62), sides=10)
dm.rod((-0.50, 0.16, 0.77), (-0.46, 0.12, 1.08), 0.012, STEEL, (186, 158, 86), sides=6)
dm.rod((-0.44, 0.08, 1.06), (-0.44, 0.08, 1.15), 0.09, STEEL, (46, 92, 68), sides=10, end_radius=0.055)
# Real-size small grey steel office wastebasket tucked beside the east leg of the desk
dm.rod((0.88, -0.10, 0.0), (0.88, -0.10, 0.32), 0.13, STEEL, (82, 88, 92), sides=10, end_radius=0.155)
dm.rod((0.88, -0.10, 0.31), (0.88, -0.10, 0.325), 0.14, PAINT, (42, 44, 46), sides=10)
dm.solid((-0.68, -0.35, 0.0), (0.68, 0.35, 0.74))
desk.occupies((-0.68, -0.35, 0.0), (1.06, 0.35, 1.18))
dm.make()

sets.telephone(p, (3.52, -0.84, F + 0.74), 270, (44, 46, 48), seed=23)
sets.cup(p, (4.42, -0.88, F + 0.74), 210, (226, 220, 204), mug=True, seed=24)

# Office chair (1806 med_office_chair, front is +y -> facing 270 points front +y NORTH straight at desk!)
prop(1806, 3.98, -1.46, 270, solid_box=(-0.27, -0.27, 0.0, 0.27, 0.27, 0.96) if False else None)
_chr_col = sets.Set(p, 'chair solid', (3.98, -1.46, F), 270, 25)
_chr_col.mesh.solid((-0.27, -0.27, 0.0), (0.27, 0.27, 0.98))
_chr_col.mesh.make()
# Grey metal filing cabinet beside desk (pushed nicely against east return wall)
prop(2000, 5.52, -0.60, 270)

# ---------------------------------------------------------------------------------------------------- back storage shelves (stocked!) & wooden step ladder
prop(2063, 7.42, -0.66, 270)
stk = sets.Set(p, 'shelf stock', (0, 0, F), 270, 26)
sm = stk.mesh
# Shelf heights of cj_greenshelves (2063): 0.36, 0.84, 1.27, 1.70 (x=6.12..8.72, y=-0.94..-0.38)
# Bottom shelf (0.36): stacked shipping boxes & burlap bundle
sm.box((6.24, -0.88, 0.36), (6.92, -0.44, 0.76), BOX_T, (232, 222, 204), fit=True)
sm.box((7.02, -0.86, 0.36), (7.66, -0.46, 0.70), BOX_T, (224, 214, 196), fit=True)
sack(sm, 8.18, -0.66, 0.36, w=0.68, d=0.40, h=0.22, label_tex=SACK_POT)
sack(sm, 8.16, -0.66, 0.58, w=0.64, d=0.38, h=0.20, label_tex=SACK_ONI)
# Shelf 2 (0.84): wooden fruit crates & twine spools
produce_crate(sm, 6.60, -0.66, 0.84, w=0.68, d=0.42, h=0.24, kind='potatoes')
produce_crate(sm, 7.42, -0.66, 0.84, w=0.68, d=0.42, h=0.24, kind='oranges')
for tx in (8.02, 8.24, 8.46):
    sm.rod((tx, -0.66, 0.84), (tx, -0.66, 1.06), 0.08, BURLAP_T, (216, 196, 156), sides=8)
# Shelf 3 (1.27): flat cardboard carton bundles & galvanized tins
sm.box((6.22, -0.88, 1.27), (7.10, -0.44, 1.48), BOX_T, (226, 216, 196), fit=True)
sm.box((7.22, -0.86, 1.27), (7.88, -0.46, 1.56), BOX_T, (238, 228, 210), fit=True)
for cx, col in ((8.12, (164, 168, 170)), (8.34, (78, 108, 112)), (8.54, (148, 62, 46))):
    sm.rod((cx, -0.66, 1.27), (cx, -0.66, 1.51), 0.08, STEEL, col, sides=10)
# Top shelf (1.70): spare empty crates & folded boxes
sm.box((6.30, -0.86, 1.70), (7.10, -0.44, 2.02), BOX_T, (228, 218, 200), fit=True)
sm.box((7.78, -0.86, 1.70), (8.52, -0.44, 1.98), BOX_T, (234, 224, 206), fit=True)
sm.make()

# Custom real-size wooden A-frame step ladder (1.92 m tall — clears 2.87 m ceiling cleanly!)
lad = sets.Set(p, 'step ladder', (8.42, -1.95, F), 180, 27)
lm = lad.mesh
for sx in (-0.23, 0.23):
    lm.rod((sx, -0.36, 0.0), (sx, -0.06, 1.86), 0.03, WOOD_T, (176, 140, 96), sides=4)
    lm.rod((sx, 0.36, 0.0), (sx, 0.06, 1.86), 0.025, WOOD_T, (156, 122, 84), sides=4)
for i in range(5):
    z = 0.32 + i * 0.31
    y = -0.32 + i * 0.052
    lm.box((-0.24, y - 0.06, z), (0.24, y + 0.06, z + 0.03), WOOD_T, (194, 158, 112))
lm.box((-0.27, -0.10, 1.86), (0.27, 0.10, 1.90), WOOD_T, (168, 132, 88))
lm.solid((-0.28, -0.40, 0.0), (0.28, 0.40, 1.92))
lad.occupies((-0.28, -0.40, 0.0), (0.28, 0.40, 1.94))
lm.make()

# ---------------------------------------------------------------------------------------------------- other game props
# Fire extinguisher with dark steel wall mounting bracket
_fb = sets.Set(p, 'extinguisher bracket', (3.82, -11.31, F), 90, 28)
_fb.mesh.box((-0.06, -0.10, 0.72), (0.06, 0.0, 1.06), STEEL, (48, 50, 52))
_fb.mesh.make()
prop(2690, 3.82, -11.14, 90, z=F + 0.85, collide=False)
prop(2228, 3.28, -10.80, 0)
prop(1355, 3.50, -9.85, 0)
prop(1355, 3.50, -9.85, 0, z=F + 0.40)

# Galvanized bucket placed cleanly beside the wash sink (no overlap!)
prop(2713, 3.48, -3.62, 0)

# ---------------------------------------------------------------------------------------------------- signs (solid 2-sided boards!), round 3D clock, map
def hang_board(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 30)
    s.mesh.box((-width / 2, -0.028, z - F - height / 2), (width / 2, 0.0, z - F + height / 2),
               WOOD_T, (96, 72, 48), faces={'y': dict(texture=texture, colour=(255, 255, 255), fit=True)})
    s.mesh.make()


hang_board(8.20, Y0 + 0.01, F + 1.66, 90, 'pf_hours', 0.56, 0.56, 'hours')
hang_board(X1 - 0.01, -9.45, F + 1.72, 180, 'pf_board', 1.24, 0.62, 'board')
hang_board(X0 + 0.01, -10.10, F + 1.66, 0, 'pf_notice', 0.50, 0.50, 'notice')
hang_board(X0 + 0.01, -1.65, F + 1.62, 0, CAL_T, 0.54, 0.54, 'calendar')

# Real 3D round wall clock mounted neatly centered over the office doorway header (clear of map!)
_ck = sets.Set(p, 'wall clock', (5.30, -2.91, F), 270, 31)
_ck.mesh.rod((0.0, 0.0, 2.50), (0.0, -0.055, 2.50), 0.21, STEEL, (48, 52, 54), sides=16)
_nseg = 16
_r = 0.19
_cv = [(0.0, -0.058, 2.50)] + [(_r * math.cos(2 * math.pi * i / _nseg), -0.058, 2.50 + _r * math.sin(2 * math.pi * i / _nseg)) for i in range(_nseg)]
_cuv = [(0.5, 0.5)] + [(0.5 + 0.48 * math.cos(2 * math.pi * i / _nseg), 0.5 - 0.48 * math.sin(2 * math.pi * i / _nseg)) for i in range(_nseg)]
for i in range(_nseg):
    j = (i + 1) % _nseg
    _ck.mesh.face([_cv[0], _cv[1 + i], _cv[1 + j]], (0, -1, 0), CLOCK_T, (255, 255, 255), uv=[_cuv[0], _cuv[1 + i], _cuv[1 + j]])
_ck.mesh.make()

sets.picture(p, (3.98, Y1, F), 270, image=pictures.state_map((-1400, -2800), (200, -1400), (512, 384)),
             width=1.02, height=0.76, z=1.60, mount=0.03, frame=WOOD_DK)

sets.ceiling_lamps(p, (6.00, -6.20, F), 270, H - F, rows=2, columns=2, spacing=(2.90, 4.20), style='dish', colour=(255, 240, 210))
sets.ceiling_lamps(p, (4.45, -1.55, F), 270, H - F, rows=1, columns=1, spacing=(1.0, 1.0), style='dish', colour=(255, 242, 216))

# ---------------------------------------------------------------------------------------------------- people on daily shifts (life.Home)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.PackingFlint]
Box=%s
Rotation=%.4f
Sky=4
Windows=0
''' % (box, ANGLE % 360)

h = life.Home(p)
h.point('street', DOOR_CX, -14.0, 0.46)
h.point('dock_mid', 7.80, -14.0, 0.46)
h.point('stair_mid', 9.22, -14.0, 0.26)
h.point('stair_out', 10.20, -14.0, 0.06)
h.point('dock', DOOR_CX, -10.30, F)
h.point('south_mid', 6.00, -8.50, F)
h.point('scale_pt', 7.05, -8.45, F)
h.point('east_aisle', 7.05, -6.05, F)
h.point('east_north', 7.05, -3.55, F)
h.point('west_south', 4.75, -8.25, F)
h.point('west_aisle', 4.75, -6.05, F)
h.point('sink_pt', 4.55, -4.85, F)
h.point('west_north', 4.75, -3.55, F)
h.point('cross_aisle', 6.00, -3.55, F)
h.point('office_door', 5.30, -2.85, F)
h.point('office_in', 4.45, -1.85, F)
h.point('shelves_pt', 7.20, -1.95, F)

h.link('stair_out', 'stair_mid', 'dock_mid', 'street', 'dock', 'south_mid', 'scale_pt', 'east_aisle', 'east_north', 'cross_aisle', 'shelves_pt')
h.link('south_mid', 'west_south', 'west_aisle', 'sink_pt', 'west_north', 'cross_aisle')
h.link('cross_aisle', 'office_door', 'office_in')

# Distinct actions & locations so nobody copies another worker
h.spot('desk_check', 'office_in', (4.45, -1.85), (-0.4, 1.0), 'look', F)
h.spot('sorting_e', 'east_aisle', (7.05, -6.05), (-1.0, 0.0), 'stand', F)
h.spot('scale_check', 'scale_pt', (7.05, -8.45), (1.0, 0.0), 'look', F)
h.spot('wash_hands', 'sink_pt', (4.45, -4.85), (-1.0, 0.0), 'wash', F)
h.spot('stock_check', 'shelves_pt', (7.20, -1.95), (0.0, 1.0), 'stand', F)

# Out of sight behind the east corner of the building (ground ~0.06..0.11)
h.away(15.5, -11.0, 0.06)
h.away_during('CPRACE')

h.person(158, 'man', {0: 'out', 6: 'desk_check', 12: 'stock_check', 14: 'desk_check', 17: 'out'})
h.person(161, 'man', {0: 'out', 7: 'sorting_e', 11: 'wash_hands', 12: 'sorting_e', 16: 'out'})
h.person(198, 'woman', {0: 'out', 6: 'scale_check', 13: 'wash_hands', 14: 'scale_check', 17: 'out'})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_CX, -14.0, 0.55)
p.opening((DOOR_X0, -11.48, F), (DOOR_X1, Y0, SHUTTER_BOT), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'bay door inside': (DOOR_CX, -10.30),
    'front west corner': (4.20, -10.00),
    'front east corner': (7.90, -10.10),
    'platform scale': (7.05, -8.45),
    'sorting table west': (4.75, -6.05),
    'sorting table east': (6.95, -6.05),
    'potato sacks': (4.70, -8.25),
    'wash sink': (4.65, -4.85),
    'east crate pallets': (7.05, -5.80),
    'office doorway': (5.30, -2.85),
    'office desk': (4.55, -1.75),
    'storage shelves': (7.20, -1.95),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_CX, -10.2, F + 1.65), (6.00, -8.8, F + 1.65), (4.75, -6.0, F + 1.65),
    (7.00, -6.0, F + 1.65), (6.00, -3.6, F + 1.65), (5.30, -2.2, F + 1.65),
    (4.60, -1.8, F + 1.65), (7.10, -2.0, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((6.00, -24.5, 2.2), (6.00, -11.4, 1.9), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((6.00, -5.85, 16.5), (6.00, -5.82, F), (1280, 800), 52, cut=B.position[2] + 3.05)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((DOOR_CX - 0.35, -10.65, F + 1.68), (6.15, -4.40, F + 1.10), (1280, 800), 80)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((7.45, -1.90, F + 1.72), (5.10, -8.20, F + 1.05), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    office = look((5.35, -3.10, F + 1.62), (4.00, -0.70, F + 1.10), (1280, 800), 76)
    office.save(os.path.join(folder, 'office.png'))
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
