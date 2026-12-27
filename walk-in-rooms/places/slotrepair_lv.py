"""Reel & Hopper Repair in Las Venturas: two joined ground-floor shipping containers in `vegasnfrates08` (west freight yard).

A 1992 warehouse repair shop for casino slot machines: bare stained concrete floor, ribbed industrial steel container walls
with exposed overhead I-beams and conduits, big green enamel dish lamps, two long back-to-back rows of classic one-armed bandits
and button slots (three cracked open on the service floor showing spinning reel drums, PCBs, colour-coded wiring harnesses, and
blinking signal-tower lamps), two tall video-poker cabinets, heavy steel workbenches loaded with coin hoppers, loose reels,
tools, a boombox radio and test rig, overflowing steel buckets of brass tokens, a wire-mesh money cage with a steel door, safe,
cash box, stacks of bills and counting desk, and three workers with daily schedules (two mechanics and a man who counts).

In the frame of `vegasnfrates08` (aligned with world axes):
  - Bay B (red container): x = 0.016..10.016, y = 2.508..7.508, z = -3.992..0.008
  - Bay C (blue container): x = 0.016..10.016, y = 7.508..12.508, z = -3.992..0.008
  - Flat asphalt yard (`vegaswedge12`): z = -4.1016
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import cut
import dff
import flat
import life
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('SlotRepairLV', 'vegasnfrates08', (1065, 1870), 102060, shared=True)
B = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'SlotRepairLV')


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- dimensions
# Room sits inside joined Bay B (red) + Bay C (blue) ground-floor containers.
GROUND = -4.1016                    # flat asphalt yard outside (vegaswedge12)
F = -3.94                           # 16.2 cm step up from asphalt, 5.2 cm above container bottom (-3.992)
H = -0.22                           # 3.72 m clear ceiling inside the 4.0 m container shell
X0, X1 = 0.22, 9.86                 # 9.64 m deep (west back wall to east yard front)
Y0, Y1 = 2.68, 12.34                # 9.66 m wide (south container wall to north loading-lane wall)
EXT_X, EXT_Y = 10.016, 12.508       # exact outer east and north faces of vegasnfrates08

# Main entrance: double industrial push doors centered on red Bay B east face (y = 5.01)
ED_C = 5.01
ED_LEAF_Y0, ED_LEAF_Y1 = ED_C - 0.952, ED_C + 0.952   # hinge edges of the two 0.95 m push leaves
ED_Y0, ED_Y1 = ED_LEAF_Y0 + 0.032, ED_LEAF_Y1 - 0.032 # clear wall opening (leaves overlap jambs by 3.2 cm)
ED_TOP = F + 2.065                                     # leaves (2.10 m) overlap lintel by 3.5 cm

# East shop window: multi-pane steel factory sash on blue Bay C east face
EW_Y0, EW_Y1 = 8.40, 11.40
EW_SILL, EW_HEAD = F + 1.10, F + 2.40

# North personnel door: single steel door near the east corner on blue Bay C north face
ND_LEAF_X0 = 7.75
ND_X0, ND_X1 = ND_LEAF_X0 + 0.032, ND_LEAF_X0 + 0.95 - 0.032
ND_TOP = F + 2.065

# North workshop window: wide factory sash shifted east past the outside blue container
NW_X0, NW_X1 = 4.10, 7.10
NW_SILL, NW_HEAD = F + 1.18, F + 2.42

# ---------------------------------------------------------------------------------------------------- cut vegasnfrates08
parts, solid = list(B.parts), B.collision
ROOM_CUT = ((X0 - 0.02, Y0 - 0.02, F - 0.04), (X1 + 0.02, Y1 + 0.02, H + 0.14))
VIS_HOLES = [
    ((X1 - 0.02, ED_Y0, F - 0.02), (EXT_X + 0.06, ED_Y1, ED_TOP)),
    ((X1 - 0.02, EW_Y0, EW_SILL), (EXT_X + 0.06, EW_Y1, EW_HEAD)),
    ((ND_X0, Y1 - 0.02, F - 0.02), (ND_X1, EXT_Y + 0.06, ND_TOP)),
    ((NW_X0, Y1 - 0.02, NW_SILL), (NW_X1, EXT_Y + 0.06, NW_HEAD)),
]
COL_HOLES = [
    ((X1 - 0.05, ED_Y0, GROUND - 0.02), (EXT_X + 0.14, ED_Y1, ED_TOP + 0.02)),
    ((X1 - 0.05, EW_Y0, EW_SILL), (EXT_X + 0.14, EW_Y1, EW_HEAD)),
    ((ND_X0, Y1 - 0.05, GROUND - 0.02), (ND_X1, EXT_Y + 0.14, ND_TOP + 0.02)),
    ((NW_X0, Y1 - 0.05, NW_SILL), (NW_X1, EXT_Y + 0.14, NW_HEAD)),
]

for low, high in VIS_HOLES:
    parts = [cut.part(q, low, high, **p.in_building(B)) for q in parts]
for low, high in [ROOM_CUT] + COL_HOLES:
    solid = cut.collision(solid, low, high, **p.in_building(B))

# Outer cut reveals are provided cleanly by m.reveal (doors) and factory_window (windows) — no duplicate coplanar faces.
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise(w, h, col, amt, seed, blur=0.5):
    rng = np.random.default_rng(seed)
    a = np.array(col, float) + rng.normal(0, amt, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))


def concrete_img():
    """Realistic weathered poured warehouse concrete with soft damp patches, grit, and expansion joints (no polka dots)."""
    rng = np.random.default_rng(101)
    y, x = np.mgrid[0:256, 0:256].astype(float) / 256.0 * 2.0 * np.pi
    wave = (6.0 * np.sin(x + 0.5 * np.cos(y)) + 4.5 * np.cos(2 * y - 0.4 * np.sin(x))
            + 3.5 * np.sin(3 * x + 2 * y) + 2.5 * np.cos(x - 4 * y))
    base = 112.0 + wave + rng.normal(0, 6.5, (256, 256))
    arr = np.stack([base + 1.0, base, base - 4.0], -1)
    img = Image.fromarray(np.clip(arr, 40, 210).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    d = ImageDraw.Draw(img, 'RGBA')
    rr = random.Random(102)
    for _ in range(10):
        px, py = rr.randrange(16, 240), rr.randrange(16, 240)
        rx, ry = rr.randrange(16, 38), rr.randrange(12, 28)
        d.ellipse((px - rx, py - ry, px + rx, py + ry), fill=rr.choice(((68, 66, 62, 22), (140, 136, 128, 18))))
    img = img.filter(ImageFilter.GaussianBlur(3.2))
    d2 = ImageDraw.Draw(img, 'RGBA')
    # Subtle expansion joints
    d2.line((0, 0, 255, 0), fill=(72, 70, 66, 255), width=2)
    d2.line((0, 0, 0, 255), fill=(72, 70, 66, 255), width=2)
    return img


def corrugated_img(base=(112, 118, 122), seed=103):
    """Vertical corrugated shipping-container steel wall with mild bottom scuffing."""
    w, h = 128, 128
    x = np.arange(w)[None, :]
    rib = np.sin(2 * np.pi * x / 16.0) * 20.0 + np.cos(4 * np.pi * x / 16.0) * 5.0
    rng = np.random.default_rng(seed)
    arr = np.array(base, float)[None, None, :] + rib[:, :, None] + rng.normal(0, 4.5, (h, w, 1))
    # Subtle vertical dust streak variation
    streak = rng.normal(0, 3.0, (1, w, 1))
    arr += streak
    return Image.fromarray(np.clip(arr, 30, 235).astype(np.uint8))


def wire_img():
    """See-through industrial steel mesh for the money cage."""
    img = Image.new('RGBA', (128, 128), (150, 155, 160, 0))
    d = ImageDraw.Draw(img)
    for i in range(0, 129, 16):
        d.line((i, 0, i, 128), fill=(192, 196, 198, 255), width=2)
        d.line((0, i, 128, i), fill=(166, 170, 174, 255), width=2)
    return img


def reel_strip_img():
    """Classic 1992 mechanical slot reel strip (cherries, lucky 7, BAR, bell)."""
    img = Image.new('RGB', (128, 256), (242, 236, 218))
    d = ImageDraw.Draw(img)
    for y in (0, 64, 128, 192):
        d.line((0, y, 127, y), fill=(120, 114, 102), width=3)
    # Lucky 7
    d.text((64, 34), '7', font=font(52, 'impact'), fill=(196, 32, 32), anchor='mm')
    # BAR
    d.rectangle((18, 82, 110, 112), fill=(26, 28, 32), outline=(216, 176, 48), width=3)
    d.text((64, 97), 'BAR', font=font(24, 'arialbd'), fill=(242, 210, 88), anchor='mm')
    # Cherries
    d.ellipse((34, 152, 58, 176), fill=(198, 26, 32), outline=(112, 14, 18), width=2)
    d.ellipse((68, 158, 92, 182), fill=(198, 26, 32), outline=(112, 14, 18), width=2)
    d.line((46, 152, 66, 134), fill=(36, 112, 46), width=3)
    d.line((80, 158, 66, 134), fill=(36, 112, 46), width=3)
    # Bell
    d.polygon([(64, 200), (42, 238), (86, 238)], fill=(224, 178, 42), outline=(132, 96, 22), width=2)
    d.ellipse((57, 236, 71, 248), fill=(182, 134, 28))
    return img


def pcb_img():
    """Green 1992 slot-machine circuit board with copper traces and black IC chips."""
    img = Image.new('RGB', (128, 128), (28, 96, 54))
    d = ImageDraw.Draw(img)
    rng = random.Random(201)
    for _ in range(28):
        x, y = rng.randrange(4, 116), rng.randrange(4, 116)
        x2, y2 = min(124, max(4, x + rng.choice((-28, 28, 0)))), min(124, max(4, y + rng.choice((-24, 24, 0))))
        d.line((x, y, x2, y2), fill=(98, 168, 108), width=2)
    for cx, cy, cw, ch in ((18, 18, 24, 40), (58, 22, 32, 20), (62, 64, 42, 28), (18, 76, 22, 30)):
        d.rectangle((cx, cy, cx + cw, cy + ch), fill=(24, 26, 28), outline=(176, 178, 170), width=1)
    for px in range(10, 120, 14):
        d.ellipse((px - 2, 114, px + 2, 118), fill=(224, 188, 66))
    return img


def fit_text(d, box, text, size, fill, face='arialbd'):
    x0, y0, x1, y1 = box
    while size > 8 and d.textlength(text, font=font(size, face)) > (x1 - x0) * 0.90:
        size -= 1
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=font(size, face), fill=fill, anchor='mm')


def make_sign(size, lines, bg, fg, seed=1, border=True, face='arialbd'):
    img = noise(size[0], size[1], bg, 3, seed)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((4, 4, size[0] - 5, size[1] - 5), outline=fg, width=max(3, size[1] // 32))
    high = sum(s * 1.32 for _, s in lines)
    y = (size[1] - high) / 2
    for text, s in lines:
        fit_text(d, (10, y, size[0] - 10, y + s * 1.32), text, s, fg, face)
        y += s * 1.32
    return img


def calendar_img():
    img = Image.new('RGB', (256, 256), (236, 232, 218))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 255, 68), fill=(36, 62, 54))
    fit_text(d, (8, 6, 248, 36), 'LAS VENTURAS', 22, (238, 224, 168), 'georgiab')
    fit_text(d, (8, 36, 248, 64), 'OCTOBER 1992', 18, (242, 238, 226))
    for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
        d.text((22 + i * 35, 86), ch, font=font(14, 'arialbd'), fill=(172, 48, 36) if i == 0 else (36, 42, 44), anchor='mm')
    d.line((10, 99, 246, 99), fill=(150, 146, 136), width=2)
    day = 1
    for r in range(6):
        for c in range(7):
            if r == 0 and c < 4:  # Oct 1, 1992 was Thursday
                continue
            if day > 31:
                break
            x, y = 22 + c * 35, 118 + r * 22
            if day == 19:
                d.ellipse((x - 11, y - 9, x + 11, y + 9), outline=(182, 42, 34), width=2)
            d.text((x, y), str(day), font=font(13, 'arialbd'), fill=(36, 36, 38), anchor='mm')
            day += 1
    d.rectangle((2, 2, 253, 253), outline=(72, 74, 78), width=4)
    return img


def schematic_img():
    img = Image.new('RGB', (512, 256), (34, 62, 92))
    d = ImageDraw.Draw(img)
    for g in range(0, 512, 32):
        d.line((g, 0, g, 255), fill=(48, 80, 114))
    for g in range(0, 256, 32):
        d.line((0, g, 511, g), fill=(48, 80, 114))
    d.rectangle((10, 10, 501, 245), outline=(218, 232, 244), width=3)
    d.text((26, 26), 'HOPPER & REEL WIRING  REV.4  1992', font=font(20, 'arialbd'), fill=(230, 240, 248))
    # Block diagram
    for rx, ry, rw, rh, lbl in ((36, 66, 120, 68, 'REEL UNIT'), (202, 66, 112, 68, 'CPU PCB'), (356, 66, 116, 68, 'HOPPER'),
                                (110, 166, 140, 54, 'COIN OPTIC'), (294, 166, 144, 54, '24V LAMP')):
        d.rectangle((rx, ry, rx + rw, ry + rh), outline=(232, 242, 250), width=2)
        fit_text(d, (rx, ry, rx + rw, ry + rh), lbl, 16, (232, 242, 250))
    for p0, p1 in (((156, 100), (202, 100)), ((314, 100), (356, 100)), ((258, 134), (180, 166)), ((258, 134), (366, 166))):
        d.line((*p0, *p1), fill=(236, 224, 148), width=2)
    return img


CREAM, INK, RUST, NAVY, YEL, GREEN_E = (236, 228, 206), (30, 32, 34), (168, 46, 36), (34, 52, 72), (228, 184, 48), (38, 76, 58)
FLOOR_T = p.texture('ar_sr_floor', concrete_img(), plain=True)
WALL_T = p.texture('ar_sr_wall', corrugated_img((116, 122, 128), 103), plain=True)
CEIL_T = p.texture('ar_sr_ceil', corrugated_img((72, 76, 82), 104), plain=True)
STEEL_T = p.texture('ar_sr_steel', noise(64, 64, (176, 180, 182), 6, 105), plain=True)
BEAM_T = p.texture('ar_sr_beam', noise(32, 32, (62, 66, 72), 4, 108), plain=True)
PAINT_T = p.texture('ar_sr_paint', noise(32, 32, (226, 224, 218), 3, 106), plain=True)
WOOD_T = p.texture('ar_sr_wood', noise(64, 64, (166, 132, 92), 8, 107), plain=True)
WIRE_T = p.texture('ar_sr_wire', wire_img(), plain=True)
REEL_T = p.texture('ar_sr_reel', reel_strip_img())
PCB_T = p.texture('ar_sr_pcb', pcb_img())

EXT_SIGN = p.texture('ar_sr_ext', make_sign(
    (1024, 256), (('REEL & HOPPER', 86), ('SLOT MACHINE REPAIR  -  LAS VENTURAS', 34)), (36, 48, 44), CREAM, seed=11, face='georgiab'))
CAGE_SIGN = p.texture('ar_sr_cage', make_sign(
    (512, 128), (('COUNT CAGE', 46), ('AUTHORIZED STAFF ONLY', 26)), YEL, INK, seed=12))
VOLT_SIGN = p.texture('ar_sr_volt', make_sign(
    (512, 128), (('HIGH VOLTAGE', 44), ('UNPLUG BEFORE OPENING', 24)), RUST, CREAM, seed=13))
JOKE_SIGN = p.texture('ar_sr_joke', make_sign(
    (512, 256), (('SLOT #7', 48), ('PAYS OUT TUESDAYS ONLY', 30), ('(HOLD FOR BOSS)', 26)), (238, 228, 152), INK, seed=14, border=False))
HOURS_SIGN = p.texture('ar_sr_hours', make_sign(
    (256, 256), (('OPEN', 46), ('Mon - Fri  8 - 6', 24), ('Saturday  9 - 3', 24), ('No Walk-In Bets', 22)), CREAM, NAVY, seed=15))
NORTH_SIGN = p.texture('ar_sr_nsign', make_sign(
    (512, 128), (('DELIVERIES', 44), ('STAFF ONLY', 28)), (44, 54, 62), CREAM, seed=16))
CAL_T = p.texture('ar_sr_cal', calendar_img())
SCHEM_T = p.texture('ar_sr_schem', schematic_img())

# ---------------------------------------------------------------------------------------------------- room shell (flat.Model)
m = flat.Model(p)
east_holes = [(ED_Y0, ED_Y1, F, ED_TOP), (EW_Y0, EW_Y1, EW_SILL, EW_HEAD)]
north_holes = [(ND_X0, ND_X1, F, ND_TOP), (NW_X0, NW_X1, NW_SILL, NW_HEAD)]

# One corrugated steel material from floor to ceiling on all four walls (zero wainscot recipe!)
m.wall(0, X0, (Y0, Y1), H, 1, WALL_T, (), uv=0.75, base=F)
m.wall(0, X1, (Y0, Y1), H, -1, WALL_T, east_holes, uv=0.75, base=F)
m.wall(1, Y0, (X0, X1), H, 1, WALL_T, (), uv=0.75, base=F)
m.wall(1, Y1, (X0, X1), H, -1, WALL_T, north_holes, uv=0.75, base=F)

# Bare stained concrete floor + dark galvanized steel ceiling
m.rect(2, F, (X0, Y0), (X1, Y1), 1, FLOOR_T, 0.55, solid=True)
m.rect(2, H, (X0, Y0), (X1, Y1), -1, CEIL_T, 0.55, light=(195, 145), solid=True)

# Thresholds through outer wall thickness (pulled 6 mm inside EXT_X/EXT_Y so zero vertex pokes outside building!)
m.reveal(0, (ED_Y0, ED_Y1, F, ED_TOP), X1, EXT_X - 0.006, BEAM_T, floor=FLOOR_T)
m.rect(0, EXT_X - 0.006, (ED_Y0, GROUND + 0.004), (ED_Y1, F), 1, BEAM_T, 0.5)
m.reveal(1, (ND_X0, ND_X1, F, ND_TOP), Y1, EXT_Y - 0.006, BEAM_T, floor=FLOOR_T)
m.rect(1, EXT_Y - 0.006, (ND_X0, GROUND + 0.004), (ND_X1, F), 1, BEAM_T, 0.5)

# Outer backup skins behind the west and south container walls so nothing ever leaks light
for axis, at, span, facing in ((0, X0 - 0.14, (Y0, Y1), -1), (1, Y0 - 0.14, (X0, EXT_X - 0.02), -1)):
    m.wall(axis, at, span, H + 0.12, facing, CEIL_T, (), uv=0.5, base=F - 0.08)

# Low concrete safety curb/baseboard around walls (8 cm dark steel kick channel)
for low, high in (
    ((X0, Y0, F), (X0 + 0.04, Y1, F + 0.10)),
    ((X0, Y0, F), (X1, Y0 + 0.04, F + 0.10)),
    ((X1 - 0.04, Y0, F), (X1, ED_Y0, F + 0.10)),
    ((X1 - 0.04, ED_Y1, F), (X1, Y1, F + 0.10)),
    ((X0, Y1 - 0.04, F), (ND_X0, Y1, F + 0.10)),
    ((ND_X1, Y1 - 0.04, F), (X1, Y1, F + 0.10)),
):
    m.box(low, high, BEAM_T, 0.5, solid=False)

m.make('ar_sr_shell')

# Structural steel I-beams & container seam columns via sets.Set so ALL 6 faces (including underside!) are emitted
beams_s = sets.Set(p, 'steel beams', (0, 0, F), 270, 0)
bm = beams_s.mesh
hz = H - F
for by, thick in ((5.00, 0.14), (7.508, 0.22), (10.00, 0.14)):
    bm.box((X0, by - thick / 2, hz - 0.22), (X1, by + thick / 2, hz), STEEL_T, (56, 60, 66))
    bm.box((X0, by - thick * 0.78, hz - 0.25), (X1, by + thick * 0.78, hz - 0.21), STEEL_T, (72, 76, 82))
# Slim vertical seam columns flush on west & east walls (doesn't overlap signs or workbench!)
bm.box((X0, 7.43, 0.0), (X0 + 0.08, 7.59, hz - 0.22), STEEL_T, (64, 68, 74), solid=True)
bm.box((X1 - 0.12, 7.43, 0.0), (X1, 7.59, hz - 0.22), STEEL_T, (64, 68, 74), solid=True)
bm.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
win_s = sets.Set(p, 'steel windows', (0, 0, 0), 270, 0)
pane_s = sets.Set(p, 'window glass', (0, 0, 0), 270, 0)
FRAME_C = (54, 60, 66)


def factory_window(axis, a0, a1, z0, z1, pane_at, w_in, w_out, panes=4):
    """Multi-pane steel factory-sash window with FULL-DEPTH perimeter jamb linings sealing the wall reveal."""
    def bar(u0, u1, w0, w1, b0=pane_at - 0.035, b1=pane_at + 0.035):
        lo, hi = [0, 0, w0], [0, 0, w1]
        lo[axis], hi[axis] = b0, b1
        lo[1 - axis], hi[1 - axis] = u0, u1
        win_s.mesh.box(lo, hi, STEEL_T, FRAME_C)

    # Full-depth outer perimeter jambs (seals all slits between inner shell and cut exterior container wall!)
    d0, d1 = min(w_in, w_out), max(w_in, w_out)
    bar(a0 - 0.03, a1 + 0.03, z0 - 0.03, z0 + 0.04, d0, d1)
    bar(a0 - 0.03, a1 + 0.03, z1 - 0.04, z1 + 0.03, d0, d1)
    bar(a0 - 0.03, a0 + 0.04, z0, z1, d0, d1)
    bar(a1 - 0.04, a1 + 0.03, z0, z1, d0, d1)
    # Interior steel muntin bars
    bar(a0, a1, (z0 + z1) / 2 - 0.02, (z0 + z1) / 2 + 0.02)
    for k in range(1, panes):
        u = a0 + (a1 - a0) * k / panes
        bar(u - 0.02, u + 0.02, z0, z1)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    norm = (-1, 0, 0) if axis == 0 else (0, -1, 0)
    pane_s.mesh.face(q, norm, 'a51_glass', (214, 224, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    lo, hi = [0, 0, z0], [0, 0, z1]
    lo[axis], hi[axis] = pane_at - 0.02, pane_at + 0.02
    lo[1 - axis], hi[1 - axis] = a0, a1
    pane_s.mesh.solid(lo, hi)


factory_window(0, EW_Y0, EW_Y1, EW_SILL, EW_HEAD, EXT_X - 0.08, X1 - 0.02, EXT_X - 0.006, panes=4)
factory_window(1, NW_X0, NW_X1, NW_SILL, NW_HEAD, EXT_Y - 0.08, Y1 - 0.02, EXT_Y - 0.006, panes=4)
win_s.mesh.make()
pane_s.mesh.make(glass=True)

# Doors (every leaf swings cleanly both ways!)
east_door_s = p.door('push', (9.94, ED_LEAF_Y0, F), 90)
east_door_n = p.door('push', (9.94, ED_LEAF_Y1, F), 270)
north_door = p.door('steel', (ND_LEAF_X0, 12.425, F), 0)
cage_door = p.door('steel', (2.15, 5.65, F), 0)

# Exterior sign mounted above the north personnel door on the blue container wall
ns_s = sets.Set(p, 'north ext sign', ((ND_X0 + ND_X1) / 2, EXT_Y + 0.02, F), 90, 0)
ns_s.mesh.face([(-0.46, 0.01, 2.22), (0.46, 0.01, 2.22), (0.46, 0.01, 2.46), (-0.46, 0.01, 2.46)],
               (0, 1, 0), NORTH_SIGN, uv=[(1, 1), (0, 1), (0, 0), (1, 0)])
ns_s.mesh.make()

# Exterior sign mounted above the east double entrance on the red container wall
_sw, _sh, _sd = 2.48, 0.56, 0.04
_sv = np.array([
    [0.005, -_sw / 2, 2.22], [0.005, _sw / 2, 2.22], [0.005, _sw / 2, 2.22 + _sh], [0.005, -_sw / 2, 2.22 + _sh],
    [_sd, -_sw / 2, 2.22], [_sd, _sw / 2, 2.22], [_sd, _sw / 2, 2.22 + _sh], [_sd, -_sw / 2, 2.22 + _sh],
], float)
_st = np.array([[4, 5, 6], [4, 6, 7], [0, 3, 2], [0, 2, 1], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_sm = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[1, 0, 0]] * 8, float)
_sdcol = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material(EXT_SIGN, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(STEEL_T, (48, 54, 58, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _sm, _smats, _suv, _sn, _sdcol, _sdcol)], (EXT_X + 0.004, ED_C, F))

# ---------------------------------------------------------------------------------------------------- workshop helpers
DARK_S = (52, 56, 62)
MED_S = (128, 134, 140)
GALV = (182, 186, 188)
BRASS = (214, 174, 62)
BRASS_DARK = (164, 128, 44)
BENCH_WOOD = (174, 136, 92)
LAMP_R = (238, 46, 36)
LAMP_A = (248, 182, 34)
LAMP_G = (54, 214, 82)


def prop(number, x, y, facing, z=F, collide=True, spin=0):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def token_bucket(mesh, cx, cy, z, r=0.17, h=0.33, full=True):
    """Galvanized steel bucket brimming with brass casino tokens."""
    mesh.rod((cx, cy, z), (cx, cy, z + h), r * 0.86, STEEL_T, GALV, sides=12, end_radius=r)
    mesh.rod((cx, cy, z + h - 0.015), (cx, cy, z + h + 0.012), r * 1.03, STEEL_T, (148, 152, 156), sides=12)
    if full:
        mesh.rod((cx, cy, z + h - 0.02), (cx, cy, z + h + 0.018), r * 0.86, PAINT_T, BRASS, sides=10, end_radius=r * 0.62)
        for dx, dy in ((-0.05, 0.03), (0.04, -0.04), (0.02, 0.06), (-0.06, -0.05)):
            mesh.rod((cx + dx, cy + dy, z + h + 0.01), (cx + dx, cy + dy, z + h + 0.032), 0.022, PAINT_T, (232, 194, 72), sides=8)
    # Wire bail handle resting along the side
    mesh.rod((cx - r, cy, z + h * 0.82), (cx + r, cy, z + h * 0.82), 0.008, STEEL_T, DARK_S, sides=5)


def coin_hopper(mesh, cx, cy, z, rot_y=False):
    """Industrial steel slot-machine coin hopper (bowl + motor housing + payout chute)."""
    mesh.box((cx - 0.16, cy - 0.14, z), (cx + 0.16, cy + 0.14, z + 0.10), STEEL_T, DARK_S)
    mesh.rod((cx - 0.02, cy, z + 0.10), (cx - 0.02, cy, z + 0.25), 0.10, STEEL_T, GALV, sides=10, end_radius=0.14)
    mesh.rod((cx - 0.02, cy, z + 0.23), (cx - 0.02, cy, z + 0.255), 0.125, PAINT_T, BRASS, sides=10)
    mesh.box((cx + 0.08, cy - 0.05, z + 0.08), (cx + 0.20, cy + 0.05, z + 0.16), STEEL_T, MED_S)


def reel_drum(mesh, cx, cy, z, radius=0.085, width=0.055):
    """Individual slot machine mechanical reel drum with cherry/7/BAR strip."""
    mesh.rod((cx - width / 2, cy, z + radius), (cx + width / 2, cy, z + radius), radius, REEL_T, (255, 255, 255), sides=12)
    mesh.rod((cx - width / 2 - 0.01, cy, z + radius), (cx + width / 2 + 0.01, cy, z + radius), 0.014, STEEL_T, GALV, sides=6)


def open_slot_cabinet(cx, cy, facing, lamp_colour=LAMP_R, seed=0):
    """A custom OPENED slot machine cabinet: chassis swung open showing 3 reel drums, PCB, wires, coin hopper, and glowing top lamp."""
    s = sets.Set(p, 'open slot %d' % seed, (cx, cy, F), facing, seed)
    om = s.mesh
    # Steel cabinet body (front opens toward local -y)
    om.box((-0.34, -0.24, 0.0), (0.34, 0.26, 0.08), STEEL_T, DARK_S)              # base plinth
    om.box((-0.34, 0.20, 0.08), (0.34, 0.26, 1.18), STEEL_T, (58, 62, 68))       # back wall
    om.box((-0.34, -0.24, 0.08), (-0.29, 0.26, 1.18), STEEL_T, (118, 42, 38) if seed % 2 else (42, 68, 96))  # left side
    om.box((0.29, -0.24, 0.08), (0.34, 0.26, 1.18), STEEL_T, (118, 42, 38) if seed % 2 else (42, 68, 96))    # right side
    om.box((-0.34, -0.24, 1.12), (0.34, 0.26, 1.18), STEEL_T, DARK_S)            # top plate
    om.box((-0.29, -0.20, 0.56), (0.29, 0.20, 0.60), STEEL_T, MED_S)             # inner shelf separating hopper & reels

    # Lower bay: exposed coin hopper + power cable + brass tokens inside
    coin_hopper(om, -0.06, 0.0, 0.08)
    om.box((0.12, -0.10, 0.08), (0.26, 0.16, 0.28), PCB_T, (255, 255, 255), fit=True)  # mounted green PCB

    # Upper bay: three mounted mechanical reel drums with cherry/7/BAR strips!
    for rx in (-0.15, 0.0, 0.15):
        reel_drum(om, rx, 0.0, 0.66, radius=0.115, width=0.085)
    # Colour-coded wiring harness draping down inside the open cabinet
    for wx, col in ((-0.23, (206, 44, 38)), (-0.19, (232, 196, 44)), (-0.15, (42, 98, 192))):
        om.rod((wx, -0.04, 0.98), (wx + 0.04, -0.10, 0.58), 0.010, PAINT_T, col, sides=5)
        om.rod((wx + 0.04, -0.10, 0.58), (wx + 0.02, -0.08, 0.22), 0.010, PAINT_T, col, sides=5)

    # Hinged front door swung wide open to the LEFT (-x) at ~115 degrees!
    dx0, dy0 = -0.32, -0.24
    ang = math.radians(-115)
    ca, sa = math.cos(ang), math.sin(ang)
    def dpt(u, v, z):
        return (dx0 + u * ca - v * sa, dy0 + u * sa + v * ca, z)
    # Solid 3 cm thick hinged steel front door swung wide open to the front-left at 72 deg (all 6 faces, clear of cabinet!)
    dx0, dy0 = -0.32, -0.258
    ang = math.radians(-72)
    ca, sa = math.cos(ang), math.sin(ang)
    def dpt(u, v, z):
        return (dx0 + u * ca - v * sa, dy0 + u * sa + v * ca, z)
    dw, dt, z0d, z1d = 0.56, 0.032, 0.08, 1.12
    # Outer (front, v=-dt) face points along (sa, -ca, 0); inner (back, v=0) points along (-sa, ca, 0).
    om.face([dpt(0, -dt, z0d), dpt(dw, -dt, z0d), dpt(dw, -dt, z1d), dpt(0, -dt, z1d)], (sa, -ca, 0), STEEL_T, (132, 138, 144))
    om.face([dpt(dw, 0, z0d), dpt(0, 0, z0d), dpt(0, 0, z1d), dpt(dw, 0, z1d)], (-sa, ca, 0), STEEL_T, DARK_S)
    om.face([dpt(dw, -dt, z0d), dpt(dw, 0, z0d), dpt(dw, 0, z1d), dpt(dw, -dt, z1d)], (ca, sa, 0), STEEL_T, DARK_S)
    om.face([dpt(0, 0, z0d), dpt(0, -dt, z0d), dpt(0, -dt, z1d), dpt(0, 0, z1d)], (-ca, -sa, 0), STEEL_T, DARK_S)
    om.face([dpt(0, -dt, z1d), dpt(dw, -dt, z1d), dpt(dw, 0, z1d), dpt(0, 0, z1d)], (0, 0, 1), STEEL_T, DARK_S)
    om.face([dpt(0, 0, z0d), dpt(dw, 0, z0d), dpt(dw, -dt, z0d), dpt(0, -dt, z0d)], (0, 0, -1), STEEL_T, DARK_S)
    # Recessed glass window & bezel on outer (front, v=-dt) face
    om.face([dpt(0.08, -dt - 0.004, 0.59), dpt(0.48, -dt - 0.004, 0.59), dpt(0.48, -dt - 0.004, 0.99), dpt(0.08, -dt - 0.004, 0.99)],
            (sa, -ca, 0), STEEL_T, (38, 42, 46))
    om.face([dpt(0.11, -dt - 0.007, 0.62), dpt(0.45, -dt - 0.007, 0.62), dpt(0.45, -dt - 0.007, 0.96), dpt(0.11, -dt - 0.007, 0.96)],
            (sa, -ca, 0), PAINT_T, (216, 224, 228))
    # Front upper amber marquee strip above the reel bay (clear of door hinge)
    om.box((-0.29, -0.238, 0.96), (0.29, -0.205, 1.10), PAINT_T, (226, 174, 52))

    # Glowing signal-tower test lamp atop the cabinet (bright emissive cap via face light)
    om.rod((0.0, 0.04, 1.18), (0.0, 0.04, 1.24), 0.055, STEEL_T, DARK_S, sides=10)
    om.rod((0.0, 0.04, 1.24), (0.0, 0.04, 1.38), 0.052, PAINT_T, lamp_colour, sides=10)
    om.rod((0.0, 0.04, 1.38), (0.0, 0.04, 1.40), 0.056, STEEL_T, GALV, sides=10)

    om.solid((-0.34, -0.26, 0), (0.34, 0.26, 1.18))
    s.occupies((-0.34, -0.26, 0), (0.34, 0.26, 1.42))
    om.make()


def top_lamp(mesh, cx, cy, z, col):
    """Compact glowing signal-tower test lamp perched on top of a game slot machine."""
    mesh.rod((cx, cy, z), (cx, cy, z + 0.04), 0.042, STEEL_T, DARK_S, sides=8)
    mesh.rod((cx, cy, z + 0.04), (cx, cy, z + 0.14), 0.038, PAINT_T, col, sides=8)


# ---------------------------------------------------------------------------------------------------- money cage (south-west corner)
# Wire-mesh enclosure: x = 0.24 .. 3.45, y = 2.70 .. 5.65, height = 2.78 m
# Steel door on NORTH face: x = 2.15 .. 3.10, y = 5.65 (opens cleanly north & south!)
CAGE_X0, CAGE_X1 = 0.24, 3.45
CAGE_Y0, CAGE_Y1 = 2.70, 5.65
CAGE_H = 2.78

cage = sets.Set(p, 'money cage', (0, 0, F), 270, 1)
cm = cage.mesh
# Steel base kick-panel (z = 0..0.95) on East & North faces, leaving doorway x=2.15..3.10 open on North face
cm.box((CAGE_X1 - 0.06, CAGE_Y0, 0.0), (CAGE_X1, CAGE_Y1, 0.95), STEEL_T, (64, 70, 74), solid=True)
cm.box((CAGE_X0, CAGE_Y1 - 0.06, 0.0), (2.15, CAGE_Y1, 0.95), STEEL_T, (64, 70, 74), solid=True)
cm.box((3.10, CAGE_Y1 - 0.06, 0.0), (CAGE_X1, CAGE_Y1, 0.95), STEEL_T, (64, 70, 74), solid=True)
# Pass-through coin tray shelf on East face (y = 3.90..4.75, z = 0.95)
cm.box((CAGE_X1 - 0.18, 3.85, 0.95), (CAGE_X1 + 0.18, 4.75, 0.99), STEEL_T, GALV, solid=True)

# Heavy dark steel corner & frame posts
for px, py in ((CAGE_X1, CAGE_Y0), (CAGE_X1, CAGE_Y1), (2.15, CAGE_Y1), (3.10, CAGE_Y1), (CAGE_X0, CAGE_Y1),
               (CAGE_X1, 3.85), (CAGE_X1, 4.75)):
    cm.box((px - 0.04, py - 0.04, 0.0), (px + 0.04, py + 0.04, CAGE_H), STEEL_T, DARK_S)
# Top steel rails + lintel over cage door
cm.box((CAGE_X1 - 0.04, CAGE_Y0, CAGE_H - 0.06), (CAGE_X1 + 0.04, CAGE_Y1, CAGE_H), STEEL_T, DARK_S)
cm.box((CAGE_X0, CAGE_Y1 - 0.04, CAGE_H - 0.06), (CAGE_X1, CAGE_Y1 + 0.04, CAGE_H), STEEL_T, DARK_S)
cm.box((2.15, CAGE_Y1 - 0.04, 2.10), (3.10, CAGE_Y1 + 0.04, 2.16), STEEL_T, DARK_S)

# Wire-mesh collision boxes (solid so CJ can't walk through mesh, open at doorway and coin pass-through!)
cm.solid((CAGE_X1 - 0.04, CAGE_Y0, 0.95), (CAGE_X1 + 0.04, CAGE_Y1, CAGE_H))
cm.solid((CAGE_X0, CAGE_Y1 - 0.04, 0.95), (2.15, CAGE_Y1 + 0.04, CAGE_H))
cm.solid((3.10, CAGE_Y1 - 0.04, 0.95), (CAGE_X1, CAGE_Y1 + 0.04, CAGE_H))
cm.solid((2.15, CAGE_Y1 - 0.04, 2.10), (3.10, CAGE_Y1 + 0.04, CAGE_H))

# Counting desk against the WEST wall inside the cage (x = 0.26..1.05, y = 3.15..5.10)
cm.box((0.26, 3.15, 0.72), (1.06, 5.10, 0.76), WOOD_T, (206, 174, 130))
cm.box((0.26, 3.15, 0.0), (1.04, 3.22, 0.72), STEEL_T, DARK_S)
cm.box((0.26, 5.03, 0.0), (1.04, 5.10, 0.72), STEEL_T, DARK_S)
cm.box((0.26, 3.22, 0.16), (0.34, 5.03, 0.72), STEEL_T, (72, 78, 82))
# Open steel cash box, banded stacks of green bills, brass coin tray & desk lamp on counting desk
cm.box((0.46, 4.46, 0.76), (0.82, 4.86, 0.88), STEEL_T, (64, 92, 76))       # cash box
for bx, by, bh in ((0.64, 3.92, 0.07), (0.80, 3.94, 0.09), (0.72, 3.74, 0.06), (0.58, 3.68, 0.05)):
    cm.box((bx - 0.06, by - 0.035, 0.76), (bx + 0.06, by + 0.035, 0.76 + bh), PAINT_T, (84, 136, 78))
    cm.box((bx - 0.015, by - 0.037, 0.76), (bx + 0.015, by + 0.037, 0.76 + bh + 0.002), PAINT_T, (232, 224, 192))
# Coin sorter / tray with brass rolls
cm.box((0.42, 3.28, 0.76), (0.78, 3.60, 0.82), STEEL_T, DARK_S)
for ry in (3.34, 3.44, 3.54):
    cm.rod((0.46, ry, 0.82), (0.74, ry, 0.82), 0.024, PAINT_T, BRASS, sides=8)
# Brass desk lamp
cm.rod((0.42, 4.94, 0.76), (0.42, 4.94, 1.12), 0.014, STEEL_T, BRASS_DARK, sides=6)
cm.rod((0.42, 4.94, 1.10), (0.58, 4.78, 1.10), 0.075, PAINT_T, (52, 118, 72), sides=8, end_radius=0.03)
cm.solid((0.26, 3.15, 0.0), (1.06, 5.10, 0.76))
cage.occupies((0.26, 3.15, 0.0), (1.06, 5.10, 1.15))

# Steel token buckets inside the cage near the safe
token_bucket(cm, 1.62, 3.06, 0.0, r=0.17, h=0.33, full=True)
token_bucket(cm, 1.24, 2.98, 0.0, r=0.16, h=0.30, full=True)

# Count cage yellow warning sign mounted on a thin solid steel backing plate (north-facing UV ordered left-to-right!)
cm.box((0.69, CAGE_Y1 + 0.015, 2.21), (1.67, CAGE_Y1 + 0.045, 2.49), STEEL_T, DARK_S)
cm.face([(0.70, CAGE_Y1 + 0.048, 2.22), (1.66, CAGE_Y1 + 0.048, 2.22), (1.66, CAGE_Y1 + 0.048, 2.48), (0.70, CAGE_Y1 + 0.048, 2.48)],
        (0, 1, 0), CAGE_SIGN, uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.0)
# Backrest solid box matching kb_swivelchair2 at (1.48, 3.65) so nobody walks through its upper back
cm.solid((1.68, 3.30, 0.50), (1.84, 4.00, 0.96))
cm.make()

# Separate transparent wire-mesh panels neatly recessed inside steel frame posts (no edges poking past posts!)
wire_s = sets.Set(p, 'cage wire', (0, 0, F), 270, 2)
wm = wire_s.mesh
# East mesh wall (leave coin pass-through window y=3.89..4.71, z=0.99..1.42 open!)
for wy0, wy1, wz0, wz1 in (
    (CAGE_Y0 + 0.048, 3.805, 0.955, CAGE_H - 0.065), (4.795, CAGE_Y1 - 0.048, 0.955, CAGE_H - 0.065), (3.895, 4.705, 1.425, CAGE_H - 0.065),
):
    wm.face([(CAGE_X1 - 0.012, wy0, wz0), (CAGE_X1 - 0.012, wy1, wz0), (CAGE_X1 - 0.012, wy1, wz1), (CAGE_X1 - 0.012, wy0, wz1)], (1, 0, 0), WIRE_T, tile=0.65)
    wm.face([(CAGE_X1 - 0.012, wy1, wz0), (CAGE_X1 - 0.012, wy0, wz0), (CAGE_X1 - 0.012, wy0, wz1), (CAGE_X1 - 0.012, wy1, wz1)], (-1, 0, 0), WIRE_T, tile=0.65)
# North mesh wall (doorway x=2.15..3.10 open up to 2.10!)
for wx0, wx1, wz0, wz1 in (
    (CAGE_X0 + 0.048, 2.105, 0.955, CAGE_H - 0.065), (3.145, CAGE_X1 - 0.048, 0.955, CAGE_H - 0.065), (2.195, 3.055, 2.165, CAGE_H - 0.065),
):
    wm.face([(wx0, CAGE_Y1 - 0.012, wz0), (wx1, CAGE_Y1 - 0.012, wz0), (wx1, CAGE_Y1 - 0.012, wz1), (wx0, CAGE_Y1 - 0.012, wz1)], (0, 1, 0), WIRE_T, tile=0.65)
    wm.face([(wx1, CAGE_Y1 - 0.012, wz0), (wx0, CAGE_Y1 - 0.012, wz0), (wx0, CAGE_Y1 - 0.012, wz1), (wx1, CAGE_Y1 - 0.012, wz1)], (0, -1, 0), WIRE_T, tile=0.65)
wm.make()

# Safe, money bag (under pass-through hatch, clear of safe!), and desk chair tucked neatly facing coin rolls
prop(2332, 2.45, 3.16, 90)      # kev_safe facing north (+y)
prop(1550, 3.04, 4.30, 120)     # cj_money_bag right under coin pass-through hatch
prop(1715, 1.48, 3.65, 180)     # office chair facing west toward counting desk!

# ---------------------------------------------------------------------------------------------------- two long back-to-back rows of slot machines
# Centered in Bay C / Bay B area so CJ has wide >1.4 m aisles ALL around!
# Row 1 (south-facing, facing=270): y = 8.15, x = 2.40 .. 5.52 (5 machines, 0.78 m spacing!)
# Row 2 (north-facing, facing=90):  y = 8.85, x = 2.40 .. 5.52 (5 machines, back-to-back with Row 1!)
ROW_XS = [2.40, 3.18, 3.96, 4.74, 5.52]
ROW1_Y, ROW2_Y = 8.14, 8.82

# Low steel power-distribution plinth between the two back-to-back rows
plinth = sets.Set(p, 'slot row plinth', (0, 0, F), 270, 5)
plm = plinth.mesh
plm.box((2.04, 8.40, 0.0), (5.88, 8.56, 0.14), STEEL_T, DARK_S, solid=True)
# Blinking signal-tower lamps perched on top of the game slot machines in both rows!
top_lamp(plm, 2.40, 8.14, 1.11, LAMP_R)
top_lamp(plm, 3.96, 8.14, 1.15, LAMP_G)
top_lamp(plm, 5.52, 8.14, 1.11, LAMP_A)
top_lamp(plm, 2.40, 8.82, 1.11, LAMP_G)
top_lamp(plm, 3.18, 8.82, 1.15, LAMP_R)
top_lamp(plm, 4.74, 8.82, 1.11, LAMP_A)
plm.make()

# Row 1 (facing SOUTH 270): 4 real game slot machines + 1 custom OPENED cabinet!
prop(1833, ROW_XS[0], ROW1_Y, 270)   # kb_bandit4 (red)
open_slot_cabinet(ROW_XS[1], ROW1_Y, 270, lamp_colour=LAMP_A, seed=10)
prop(1830, ROW_XS[2], ROW1_Y, 270)   # kb_bandit1 (classic lever)
prop(1834, ROW_XS[3], ROW1_Y, 270)   # kb_bandit6 (blue)
prop(1835, ROW_XS[4], ROW1_Y, 270)   # kb_bandit5 (green)

# Row 2 (facing NORTH 90): 3 real game slot machines + 2 custom OPENED cabinets!
prop(1835, ROW_XS[0], ROW2_Y, 90)    # kb_bandit5 (green)
prop(1831, ROW_XS[1], ROW2_Y, 90)    # kb_bandit2 (red lever)
open_slot_cabinet(ROW_XS[2], ROW2_Y, 90, lamp_colour=LAMP_R, seed=11)
prop(1833, ROW_XS[3], ROW2_Y, 90)    # kb_bandit4 (red)
open_slot_cabinet(ROW_XS[4], ROW2_Y, 90, lamp_colour=LAMP_G, seed=12)

# Two tall casino video-poker machines along the SOUTH wall east of the money cage (facing NORTH 90)
prop(1515, 4.88, 3.18, 90)
prop(1515, 5.76, 3.18, 90)

# Two slot stools neatly parked clear of the worker walking lanes
prop(1716, 2.40, 7.36, 90)
prop(1716, 5.52, 9.56, 270)

# ---------------------------------------------------------------------------------------------------- north & west workbenches
# North workbench directly beneath the north factory window (x = 2.75 .. 6.85, y = 11.48 .. 12.28)
nb = sets.Set(p, 'north workbench', (0, 0, F), 270, 20)
nbm = nb.mesh
nbm.box((2.75, 11.48, 0.84), (6.85, 12.28, 0.90), WOOD_T, (176, 138, 92))
nbm.box((2.75, 11.50, 0.22), (6.85, 12.26, 0.26), STEEL_T, (68, 74, 78))
for lx in (2.82, 4.78, 6.76):
    for ly in (11.54, 12.20):
        nbm.box((lx - 0.03, ly - 0.03, 0.0), (lx + 0.03, ly + 0.03, 0.84), STEEL_T, DARK_S)
# Benchtop: steel vise, 2 coin hoppers, 3 loose reel drums, tool box, token buckets under bench!
nbm.box((2.92, 11.56, 0.90), (3.24, 11.82, 1.04), STEEL_T, (58, 72, 92))       # heavy blue bench vise
nbm.box((3.00, 11.50, 0.96), (3.16, 11.56, 1.06), STEEL_T, GALV)
coin_hopper(nbm, 3.82, 11.88, 0.90)
coin_hopper(nbm, 5.42, 11.84, 0.90)
for rx in (4.36, 4.46, 4.56):
    reel_drum(nbm, rx, 11.88, 0.90, radius=0.10, width=0.068)
nbm.box((5.92, 11.68, 0.90), (6.46, 12.02, 1.12), STEEL_T, (162, 46, 38))     # red steel toolbox
nbm.rod((6.06, 11.85, 1.12), (6.32, 11.85, 1.15), 0.014, STEEL_T, GALV, sides=5)
# Spare PCB lying flat on the bench
nbm.box((4.78, 11.68, 0.90), (5.08, 12.02, 0.92), PCB_T, (255, 255, 255), fit=True)
# Lower shelf buckets of brass tokens!
token_bucket(nbm, 3.30, 11.86, 0.26, r=0.16, h=0.30, full=True)
token_bucket(nbm, 3.74, 11.88, 0.26, r=0.16, h=0.30, full=True)
token_bucket(nbm, 6.26, 11.86, 0.26, r=0.17, h=0.32, full=True)
nbm.solid((2.75, 11.48, 0.0), (6.85, 12.28, 0.90))
nb.occupies((2.75, 11.48, 0.0), (6.85, 12.28, 1.25))
nbm.make()

# West diagnostic workbench & pegboard (x = 0.26 .. 1.06, y = 6.50 .. 9.95)
wb = sets.Set(p, 'west workbench', (0, 0, F), 270, 21)
wbm = wb.mesh
wbm.box((0.26, 6.50, 0.84), (1.06, 9.95, 0.90), STEEL_T, (152, 158, 162))
wbm.box((0.28, 6.52, 0.22), (1.04, 9.93, 0.26), STEEL_T, (64, 70, 76))
for ly in (6.58, 8.22, 9.86):
    for lx in (0.32, 0.98):
        wbm.box((lx - 0.03, ly - 0.03, 0.0), (lx + 0.03, ly + 0.03, 0.84), STEEL_T, DARK_S)
# Benchtop: oscilloscope / test rig, coin hopper, 2 reel drums, open parts bin
wbm.box((0.36, 7.82, 0.90), (0.78, 8.32, 1.22), STEEL_T, (72, 78, 82))       # test rig box
wbm.face([(0.785, 7.88, 0.96), (0.785, 8.16, 0.96), (0.785, 8.16, 1.16), (0.785, 7.88, 1.16)],
         (1, 0, 0), PAINT_T, (56, 182, 92), light=1.4)                        # glowing CRT scope face
for kn_z in (0.98, 1.06, 1.14):
    wbm.rod((0.78, 8.24, kn_z), (0.82, 8.24, kn_z), 0.018, STEEL_T, DARK_S, sides=6)
coin_hopper(wbm, 0.64, 8.85, 0.90)
for ry in (9.28, 9.39):
    reel_drum(wbm, 0.66, ry, 0.90, radius=0.095, width=0.062)
# Steel tool pegboard behind the west workbench
wbm.box((0.24, 6.60, 1.18), (0.29, 9.80, 2.02), STEEL_T, (84, 90, 96))
# Hanging wrenches & screwdrivers on pegboard
for wy in (7.10, 7.26, 7.42, 7.58, 7.74):
    wbm.box((0.29, wy - 0.015, 1.48 - (wy - 7.10) * 0.16), (0.31, wy + 0.015, 1.82), STEEL_T, GALV)
# Two heavy buckets of tokens on the floor right beside the north end of the west bench
token_bucket(wbm, 0.72, 10.28, 0.0, r=0.17, h=0.33, full=True)
token_bucket(wbm, 0.56, 10.68, 0.0, r=0.16, h=0.31, full=True)
wbm.solid((0.26, 6.50, 0.0), (1.06, 9.95, 0.90))
wb.occupies((0.26, 6.50, 0.0), (1.06, 9.95, 1.25))
wbm.make()

# Black 1992 boombox radio sitting on the south end of the west workbench facing east (+x) toward the shop!
prop(2102, 0.66, 7.05, 0, z=F + 0.90, collide=False)

# Heavy steel parts shelving in the north-west corner (x = 0.28 .. 1.68, y = 11.68 .. 12.28)
sh = sets.Set(p, 'parts shelving', (0, 0, F), 270, 25)
shm = sh.mesh
for lx in (0.32, 1.64):
    for ly in (11.72, 12.24):
        shm.box((lx - 0.025, ly - 0.025, 0.0), (lx + 0.025, ly + 0.025, 2.08), STEEL_T, DARK_S)
for sz in (0.14, 0.74, 1.34, 1.94):
    shm.box((0.29, 11.69, sz), (1.67, 12.27, sz + 0.04), STEEL_T, MED_S)
# Parts bins, boxed hoppers & token buckets on the shelf
for bx, col in ((0.44, (172, 62, 46)), (0.76, (58, 92, 134)), (1.10, (172, 62, 46)), (1.38, (58, 92, 134))):
    shm.box((bx - 0.11, 11.76, 0.78), (bx + 0.11, 12.16, 1.00), PAINT_T, col)
token_bucket(shm, 0.62, 11.98, 0.18, r=0.16, h=0.30, full=True)
token_bucket(shm, 1.24, 11.98, 0.18, r=0.16, h=0.30, full=True)
shm.box((0.46, 11.78, 1.38), (1.02, 12.18, 1.66), WOOD_T, (186, 152, 108))
reel_drum(shm, 1.28, 11.98, 1.38, radius=0.095, width=0.068)
reel_drum(shm, 1.40, 11.98, 1.38, radius=0.095, width=0.068)
shm.solid((0.29, 11.69, 0.0), (1.67, 12.27, 2.08))
sh.occupies((0.29, 11.69, 0.0), (1.67, 12.27, 2.12))
shm.make()

# Low steel inspection cart / dolly at the east end of the machine rows (below east window sill!)
cart = sets.Set(p, 'inspection cart', (0, 0, F), 270, 26)
cam = cart.mesh
cam.box((6.78, 8.10, 0.76), (7.68, 8.94, 0.80), STEEL_T, (148, 154, 160))
cam.box((6.78, 8.10, 0.22), (7.68, 8.94, 0.26), STEEL_T, (64, 70, 74))
for lx in (6.84, 7.62):
    for ly in (8.16, 8.88):
        cam.box((lx - 0.025, ly - 0.025, 0.06), (lx + 0.025, ly + 0.025, 0.76), STEEL_T, DARK_S)
        cam.rod((lx, ly - 0.025, 0.03), (lx, ly + 0.025, 0.03), 0.03, STEEL_T, (36, 38, 40), sides=6)
coin_hopper(cam, 7.12, 8.46, 0.80)
token_bucket(cam, 7.22, 8.50, 0.26, r=0.16, h=0.32, full=True)
token_bucket(cam, 7.50, 8.52, 0.80, r=0.13, h=0.25, full=True)
cam.solid((6.78, 8.10, 0.0), (7.68, 8.94, 1.05))
cart.occupies((6.78, 8.10, 0.0), (7.68, 8.94, 1.10))
cam.make()

# Industrial oil drum & stacked wooden shipping crates tucked in the south-east corner (well clear of east door swing!)
prop(2062, 9.18, 3.24, 0)
prop(1355, 7.95, 3.12, 20)
prop(1355, 7.98, 3.14, 34, z=F + 0.40)

# Two extra steel buckets of brass tokens near the money cage pass-through hatch
bkt_s = sets.Set(p, 'floor token buckets', (0, 0, F), 270, 29)
token_bucket(bkt_s.mesh, 3.84, 4.30, 0.0, r=0.18, h=0.34, full=True)
token_bucket(bkt_s.mesh, 3.92, 4.74, 0.0, r=0.16, h=0.31, full=True)
bkt_s.mesh.solid((3.64, 4.10, 0.0), (4.12, 4.92, 0.35))
bkt_s.occupies((3.64, 4.10, 0.0), (4.12, 4.92, 0.36))
bkt_s.mesh.make()

# ---------------------------------------------------------------------------------------------------- signs, schematic, calendar & joke
def hang(x, y, z, facing, tex, w, h, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 30)
    q = [(-w / 2, -0.02, z - F - h / 2), (w / 2, -0.02, z - F - h / 2), (w / 2, -0.02, z - F + h / 2), (-w / 2, -0.02, z - F + h / 2)]
    s.mesh.face(q, (0, -1, 0), tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(X0 + 0.02, 8.85, F + 2.52, 0, SCHEM_T, 1.44, 0.72, 'schematic')
hang(X0 + 0.02, 6.80, F + 2.38, 0, VOLT_SIGN, 0.90, 0.24, 'voltage')
hang(X1 - 0.02, 7.00, F + 1.80, 180, HOURS_SIGN, 0.56, 0.56, 'hours')
hang(X1 - 0.02, 6.32, F + 1.80, 180, CAL_T, 0.58, 0.58, 'calendar')
# Our one small joke: taped flat onto the right side of open machine #7's amber marquee (clear of swung door!)
hang(3.26, 7.91, F + 1.03, 270, JOKE_SIGN, 0.30, 0.12, 'slot7_note')

# ---------------------------------------------------------------------------------------------------- big enamel dish lamps
sets.ceiling_lamps(p, (4.80, 5.40, F), 270, H - F, rows=1, columns=2, spacing=(4.2, 2.2), style='dish', colour=(255, 240, 204), seed=41)
sets.ceiling_lamps(p, (4.60, 8.85, F), 270, H - F, rows=2, columns=2, spacing=(3.8, 3.2), style='dish', colour=(255, 242, 210), seed=42)

# ---------------------------------------------------------------------------------------------------- music (radio on west workbench)
music.add(p, 'radio', (0.86, 7.05, F + 1.06), 'K-DST', hours=(8, 18), volume=0.45, reach=14)

# ---------------------------------------------------------------------------------------------------- people: 2 mechanics + 1 money counter
h = life.Home(p)
for name, x, y in (
    ('street', 11.4, ED_C),
    ('door_in', 8.8, ED_C),
    ('entry', 7.2, ED_C),
    ('mid_aisle', 5.8, 6.60),
    ('row1_work', 3.18, 6.65),
    ('row1_east', 5.52, 6.65),
    ('west_hub', 1.85, 7.05),
    ('west_bench', 1.65, 8.80),
    ('west_north', 1.85, 10.60),
    ('north_bench', 4.65, 10.75),
    ('north_east', 6.45, 10.50),
    ('row2_work', 3.96, 9.75),
    ('cage_out', 2.62, 6.20),
    ('cage_in', 2.55, 4.78),
    ('desk', 1.72, 4.55),
):
    h.point(name, x, y, GROUND if name == 'street' else F)

h.link('street', 'door_in', 'entry', 'mid_aisle', 'row1_east', 'row1_work', 'west_hub', 'west_bench', 'west_north', 'north_bench', 'north_east')
h.link('north_bench', 'row2_work')
h.link('west_hub', 'cage_out', 'cage_in', 'desk')

h.spot('open_row1', 'row1_work', (3.18, 7.42), (0, 1), 'look', F)
h.spot('open_row2', 'row2_work', (3.96, 9.62), (0, -1), 'look', F)
h.spot('bench_n', 'north_bench', (4.65, 10.95), (0, 1), 'stand', F)
h.spot('bench_w', 'west_bench', (1.52, 8.80), (-1, 0), 'stand', F)
h.spot('counting', 'desk', (1.42, 4.55), (-1, 0), 'at_table', F)

# Out-of-sight away points around the south side of the container stack
h.away(16.0, -7.0, GROUND)
h.away(14.5, -10.5, GROUND)

# Two mechanics (50 WMYMECH, 202 DWMYLC2) + one man who counts (147 WMYBU)
h.person(50, 'man', {8: 'open_row1', 11: 'bench_n', 13: 'open_row2', 16: 'open_row1', 18: 'out'})
h.person(202, 'man', {8: 'bench_w', 10: 'open_row2', 12: 'bench_w', 15: 'bench_n', 18: 'out'})
h.person(147, 'man', {9: 'counting', 13: 'counting', 17: 'out'})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(12.2, ED_C, GROUND + 0.4)
p.opening((X1, ED_Y0, F), (EXT_X, ED_Y1, ED_TOP), axis=0)
p.opening((X1, EW_Y0, EW_SILL), (EXT_X, EW_Y1, EW_HEAD), axis=0)
p.opening((ND_X0, Y1, F), (ND_X1, EXT_Y, ND_TOP), axis=1)
p.opening((NW_X0, Y1, NW_SILL), (NW_X1, EXT_Y, NW_HEAD), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'east door inside': (8.60, ED_C),
    'north door inside': (8.22, 11.20),
    'main aisle': (5.80, 6.60),
    'row 1 south': (3.96, 6.60),
    'row 2 north': (3.96, 10.25),
    'north workbench': (4.65, 10.75),
    'west workbench': (1.75, 8.20),
    'inspection cart': (7.20, 9.60),
    'money cage door': (2.62, 6.20),
    'inside money cage': (2.40, 4.70),
    'video poker south': (5.30, 4.10),
}.items()}

EYES = [local(*q) for q in (
    (8.60, ED_C, F + 1.65), (8.22, 11.10, F + 1.65), (5.80, 6.60, F + 1.65),
    (3.96, 6.60, F + 1.65), (3.96, 10.30, F + 1.65), (1.80, 8.20, F + 1.65),
    (4.65, 10.80, F + 1.65), (2.45, 4.75, F + 1.65), (6.50, 4.20, F + 1.65),
    (7.90, 9.80, F + 1.65), (2.00, 10.60, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((23.5, 5.4, F + 2.4), (9.9, 6.8, F + 1.9), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((5.0, 7.5, 16.0), (5.0, 7.52, F), (1280, 800), 52, cut=B.position[2] + H - 0.15, swings=p)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((9.15, 5.35, F + 1.70), (2.80, 8.10, F + 1.05), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((1.65, 10.95, F + 1.72), (6.60, 7.45, F + 1.05), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    cage_pic = look((4.95, 6.10, F + 1.70), (1.30, 3.85, F + 0.95), (1280, 800), 74)
    cage_pic.save(os.path.join(folder, 'cage.png'))
    bench_pic = look((6.80, 10.50, F + 1.65), (3.40, 11.95, F + 0.95), (1280, 800), 72)
    bench_pic.save(os.path.join(folder, 'benches.png'))
    rows_pic = look((2.20, 6.45, F + 1.55), (3.55, 8.20, F + 0.85), (1280, 800), 72)
    rows_pic.save(os.path.join(folder, 'rows.png'))
    prog = Image.new('RGB', (1600, 900))
    for i, img in enumerate((front, above, inside_1, inside_2)):
        prog.paste(img.resize((800, 450), Image.Resampling.LANCZOS), (800 * (i % 2), 450 * (i // 2)))
    prog.save(os.path.join(folder, 'progress.png'))


if __name__ == '__main__':
    for thing in p.things():
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    try:
                        txd.image(thing.archive, material['texture'])
                    except Exception:
                        pass
    if '--quick' not in sys.argv:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    folder = p.save()
    print(folder)
    pictures_out()
