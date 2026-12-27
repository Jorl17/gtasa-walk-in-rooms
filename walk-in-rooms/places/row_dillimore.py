"""Red County TV & VCR Repair in Dillimore: the middle-south grey-brick unit of sw_shopflat02.

Matches the original painted storefront window (sw_storewin05: COLOR TV / 48 HOUR SERVICE / COMPUTER SERVICE /
VCR / FAX / AUDIO / COPIER / MICROWAVE). A 1992 neighborhood electronics repair shop with two connected rooms:

- Front Sales & Intake Shop: speckled terrazzo floor, slate-blue painted wainscot with dark walnut dado rail,
  warm off-white drywall, acoustic office ceiling with recessed fluorescent panels, a full-width clear three-bay
  storefront window over a walnut display plinth showcasing color TVs, a VCR deck, and a compact stereo; a walnut
  service counter with vintage PC ticket terminal, cash register, desk telephone, bell, claim tags, and a classic
  repair-rate sign; a hi-fi stereo demo wall playing Master Sounds 98.3; a rack of blank VHS tapes, cassettes,
  cables, and fuses; and two waiting chairs with a low magazine table by the south wall.
- Back Repair Workshop (visible through an interior glass observation window and a wide 1.40 m cased doorway):
  a steel-legged east technician workbench with a blue pegboard tool wall, a custom open CRT TV chassis showing
  green PCB and glowing test-pattern screen, a dual-trace CRT oscilloscope with glowing green sine wave, soldering
  station and multimeter, magnifying swing-arm lamp, VCR deck, microwave on the riser shelf, diagnostic PC and
  dot-matrix printer; a floorstanding photocopier under repair; a steel pickup shelf stacked with tagged TVs, VCRs,
  and brown repair cartons; and a filing cabinet for schematics and warranty slips.

Both the shop door (sw_door18) and the 4.55 m storefront window (sw_storewin05) are real and cut cleanly to match
the outside of sw_shopflat02. The upstairs-flat door to the north (comptdoor4) is left untouched.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('RowDillimore', 'sw_shopflat02', (698, -627), 101660, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of sw_shopflat02 (aligned with world axes, position 696.91, -626.98, 19.84):
# Sidewalk along west front is flat at z = -4.500. Cornice underside is z = -0.500.
# Middle-south grey-brick unit outer y = -8.195 to +2.844; upstairs-flat door at y = +0.742..+1.781 (kept untouched).
F, H = -4.46, -1.16                  # 4 cm step from sidewalk -4.50; 3.30 m ceiling under -0.50 cornice
X0, X1 = -4.98, 3.02                 # 8.00 m deep (back wall closes neatly before rear alley)
Y0, Y1 = -7.80, 0.35                 # 8.15 m wide (0.40 m solid brick piers at both ends)
PART_X = -0.20                       # partition between front shop and back workshop
THICK = 0.10                         # partition spans x = -0.20..-0.10

# Exact painted door and window bounds measured from sw_shopflat02:
DOOR_RAW = (-6.812, -5.594, -2.102)  # sw_door18 (1.218 m wide, recessed x = -5.195..-4.695)
DOOR_C = -6.203
DOOR = (DOOR_C - 0.445, DOOR_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening for shop_narrow (0.95 x 2.10)
DOOR_PANE_X = -5.06                  # inside outer wall plane (-5.195) so both swings clear brick piers

WIN_RAW = (-4.836, -0.289, -3.898, -1.508)          # sw_storewin05 (4.547 m wide x 2.390 m tall)
WIN_Y0, WIN_Y1 = WIN_RAW[0], WIN_RAW[1]
SILL, HEAD = WIN_RAW[2], WIN_RAW[3]
WIN_GLASS_X = -5.08

# Partition openings (front shop <-> back workshop):
PASS_DOOR = (-6.70, -5.30, F + 2.16)                # 1.40 m wide cased doorway straight in line with front door
OBS_WIN = (-3.85, -1.05, F + 1.05, F + 2.25)        # 2.80 x 1.20 m glass observation window behind counter

# ---------------------------------------------------------------------------------------------------- colours & textures
p.texture('gun_ceiling1128', like=('genintint711_1', 'gun_ceiling1128'))

CREAM = (240, 236, 224)
OFFWHITE = (232, 228, 218)
INK = (34, 38, 44)
SLATE_BLUE = (58, 86, 108)           # signature wainscot & fascia accent
SLATE_DARK = (40, 56, 70)
FRAME_COL = (52, 58, 66)             # dark anodized storefront frame
RUST = (158, 60, 44)
AMBER = (224, 178, 72)
WALNUT_COL = (116, 80, 52)
WALNUT_LITE = (182, 138, 92)
PEGBOARD_COL = (46, 66, 86)
BENCH_TOP = (196, 192, 178)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='arialbd'):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


# Speckled grey-beige commercial terrazzo floor tile
rng = np.random.RandomState(21)
floor_arr = np.full((128, 128, 3), (186, 182, 172), dtype=float)
for gx in (0, 64):
    for gy in (0, 64):
        if (gx // 64 + gy // 64) % 2:
            floor_arr[gy:gy + 64, gx:gx + 64] = (164, 166, 162)
floor_arr += rng.normal(0, 7, (128, 128, 1))
specks = [(128, 124, 116), (212, 208, 196), (92, 102, 110)]
for _ in range(260):
    rx, ry = rng.randint(0, 128), rng.randint(0, 128)
    c = specks[rng.randint(0, len(specks))]
    floor_arr[ry:ry + 2, rx:rx + 2] = c
for g in (0, 63, 64, 127):
    floor_arr[g, :] *= 0.82
    floor_arr[:, g] *= 0.82
FLOOR_T = p.texture('rc_tile', Image.fromarray(np.clip(floor_arr, 0, 255).astype(np.uint8)), plain=True)

# Clean matte drywall paint
paint_arr = np.random.RandomState(22).normal(236, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('rc_paint', Image.fromarray(np.clip(paint_arr, 0, 255).astype(np.uint8)), plain=True)

# Dark walnut wood veneer for display plinth, counter, and trim
w_rng = np.random.RandomState(23)
wal_arr = np.full((128, 128, 3), (138, 96, 62), dtype=float)
for row in range(128):
    wal_arr[row, :] += 10 * math.sin(row * 0.25) + w_rng.uniform(-4, 4)
for x in range(0, 128, 32):
    wal_arr[:, x:x + 1] *= 0.78
wal_arr += w_rng.normal(0, 3, (128, 128, 1))
WALNUT = p.texture('rc_walnut', Image.fromarray(np.clip(wal_arr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed dark rubber doormat
mat = Image.new('RGB', (64, 64), (56, 58, 62))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(32, 34, 38))
MAT_T = p.texture('rc_mat', mat, plain=True)

# Perforated dark blue pegboard for back workshop tool wall
peg = Image.new('RGB', (128, 128), PEGBOARD_COL)
dp = ImageDraw.Draw(peg)
for py in range(8, 128, 16):
    for px in range(8, 128, 16):
        dp.ellipse((px - 2, py - 2, px + 2, py + 2), fill=(22, 30, 40))
PEG_T = p.texture('rc_peg', peg, plain=True)

# Dual-trace CRT oscilloscope screen (glowing green phosphor grid & sine wave)
osc = Image.new('RGB', (256, 256), (12, 34, 24))
do = ImageDraw.Draw(osc)
for g in range(24, 240, 26):
    do.line((g, 20, g, 236), fill=(26, 78, 52), width=1)
    do.line((20, g, 236, g), fill=(26, 78, 52), width=1)
do.line((20, 128, 236, 128), fill=(48, 130, 86), width=2)
do.line((128, 20, 128, 236), fill=(48, 130, 86), width=2)
pts1 = [(x, 128 - 54 * math.sin((x - 20) * 0.06)) for x in range(20, 237, 3)]
pts2 = [(x, 152 - 34 * math.sin((x - 20) * 0.06 + 1.2)) for x in range(20, 237, 3)]
do.line(pts1, fill=(108, 255, 138), width=4)
do.line(pts2, fill=(180, 255, 198), width=2)
do.rectangle((14, 14, 242, 242), outline=(64, 72, 78), width=10)
OSC_T = p.texture('rc_scope', osc)

# Color-bar TV test pattern (classic CRT bench diagnostic!)
tpat = Image.new('RGB', (256, 256), (24, 24, 28))
dtp = ImageDraw.Draw(tpat)
bars = [(220, 220, 220), (220, 204, 48), (48, 204, 212), (48, 186, 68),
        (196, 56, 196), (212, 48, 48), (48, 68, 212)]
bw = 256 / len(bars)
for i, col in enumerate(bars):
    dtp.rectangle((int(i * bw), 0, int((i + 1) * bw), 176), fill=col)
dtp.rectangle((0, 176, 256, 256), fill=(26, 26, 30))
for i, col in enumerate([(40, 40, 44), (96, 96, 102), (168, 168, 174), (234, 234, 234)]):
    dtp.rectangle((i * 64, 180, (i + 1) * 64, 250), fill=col)
TPAT_T = p.texture('rc_bars', tpat)

# Open PCB circuit board texture (for open CRT TV chassis back)
pcb = Image.new('RGB', (256, 256), (34, 92, 54))
dpcb = ImageDraw.Draw(pcb)
for k in range(12, 244, 18):
    dpcb.line((k, 16, k, 240), fill=(58, 134, 76), width=2)
    dpcb.line((16, k, 240, k), fill=(52, 122, 68), width=1)
for rx, ry, w, h, c in (
    (36, 40, 48, 22, (28, 30, 34)), (120, 52, 64, 28, (28, 30, 34)),
    (42, 110, 38, 38, (186, 146, 54)), (108, 118, 24, 52, (46, 98, 162)),
    (168, 112, 42, 24, (176, 58, 46)), (48, 184, 76, 24, (28, 30, 34)),
    (158, 176, 48, 36, (184, 188, 192)),
):
    dpcb.rectangle((rx, ry, rx + w, ry + h), fill=c, outline=(18, 22, 20))
PCB_T = p.texture('rc_pcb', pcb, plain=True)

# Blank VHS / cassette tape retail rack front
vhs = Image.new('RGB', (256, 128), (44, 52, 62))
dv = ImageDraw.Draw(vhs)
pal = [(178, 54, 48), (52, 92, 152), (56, 136, 88), (210, 156, 48), (112, 68, 142), (48, 50, 56)]
for col in range(16):
    x0 = col * 16 + 1
    c = pal[col % len(pal)]
    dv.rectangle((x0, 6, x0 + 13, 122), fill=c)
    dv.rectangle((x0 + 2, 20, x0 + 11, 56), fill=(236, 232, 218))
    dv.text((x0 + 7, 38), 'T-120' if col % 2 else 'VHS', font=font(6, 'arialbd'), fill=INK, anchor='mm')
    dv.rectangle((x0 + 2, 96, x0 + 11, 112), fill=(236, 232, 218))
VHS_T = p.texture('rc_vhs', vhs)

# Cardboard repair carton label
carton = Image.new('RGB', (256, 256), (176, 140, 96))
c_arr = np.asarray(carton, float) + np.random.RandomState(24).normal(0, 6, (256, 256, 1))
carton = Image.fromarray(np.clip(c_arr, 0, 255).astype(np.uint8))
dct = ImageDraw.Draw(carton)
dct.rectangle((0, 114, 255, 142), fill=(208, 182, 132))
dct.rectangle((36, 36, 156, 102), fill=(242, 236, 218), outline=INK, width=2)
dct.text((96, 56), 'REPAIR TAG', font=font(15, 'arialbd'), fill=RUST, anchor='mm')
dct.line((48, 76, 144, 76), fill=INK, width=2)
dct.line((48, 90, 124, 90), fill=INK, width=2)
CARTON_T = p.texture('rc_carton', carton)

# Schematic / block diagram poster for workshop
schem = Image.new('RGB', (512, 256), (26, 62, 108))
ds = ImageDraw.Draw(schem)
ds.rectangle((10, 10, 501, 245), outline=(188, 220, 248), width=3)
ds.text((256, 30), 'NTSC COLOR CHASSIS  -  BLOCK DIAGRAM', font=font(20, 'arialbd'), fill=(224, 240, 255), anchor='mm')
blocks = [
    (36, 64, 120, 114, 'TUNER'), (150, 64, 238, 114, 'IF AMP'),
    (268, 64, 364, 114, 'CHROMA'), (394, 64, 476, 114, 'CRT'),
    (150, 144, 238, 194, 'AUDIO'), (268, 144, 364, 194, 'SYNC'),
    (36, 144, 120, 194, 'PWR SUP'), (394, 144, 476, 194, 'HORIZ'),
]
for x0, y0, x1, y1, lbl in blocks:
    ds.rectangle((x0, y0, x1, y1), outline=(210, 234, 255), width=2)
    ds.text(((x0 + x1) / 2, (y0 + y1) / 2), lbl, font=font(14, 'arialbd'), fill=(230, 244, 255), anchor='mm')
for a, b in (((120, 89), (150, 89)), ((238, 89), (268, 89)), ((364, 89), (394, 89)),
             ((194, 114), (194, 144)), ((316, 114), (316, 144)), ((120, 169), (150, 169)),
             ((364, 169), (394, 169)), ((435, 144), (435, 114))):
    ds.line((a, b), fill=(196, 228, 255), width=2)
ds.text((256, 224), 'HIGH VOLTAGE - DISCHARGE ANODE BEFORE SERVICING', font=font(13, 'arialbd'), fill=(255, 224, 148), anchor='mm')
SCHEM_T = p.texture('rc_schem', schem)

# Crisp exterior fascia sign (bold readable text from across the street, zero real brands)
ext_img = Image.new('RGB', (512, 128), SLATE_DARK)
de = ImageDraw.Draw(ext_img)
de.rectangle((5, 5, 506, 122), outline=AMBER, width=4)
de.text((256, 44), 'RED COUNTY TV & VCR', font=font(38, 'arialbd'), fill=CREAM, anchor='mm')
de.text((256, 92), 'AUDIO - COMPUTER - COPIER - MICROWAVE', font=font(20, 'arialbd'), fill=AMBER, anchor='mm')
p.texture('rc_ext_sign', ext_img)

# Clean 1992 August wall calendar (replaces game STD joke calendar)
cal = Image.new('RGB', (256, 256), CREAM)
dcal = ImageDraw.Draw(cal)
dcal.rectangle((0, 0, 255, 72), fill=SLATE_BLUE)
dcal.text((128, 28), 'RED COUNTY TV', font=font(22, 'arialbd'), fill=CREAM, anchor='mm')
dcal.text((128, 54), 'AUGUST 1992', font=font(18, 'arialbd'), fill=AMBER, anchor='mm')
for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dcal.text((22 + i * 35, 90), ch, font=font(15, 'arialbd'), fill=RUST if i == 0 else SLATE_DARK, anchor='mm')
dcal.line((10, 104, 246, 104), fill=(176, 174, 166), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        dx, dy = 22 + c * 35, 122 + r * 22
        if day == 12:
            dcal.ellipse((dx - 11, dy - 9, dx + 11, dy + 9), outline=RUST, width=2)
        dcal.text((dx, dy), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dcal.rectangle((2, 2, 253, 253), outline=SLATE_DARK, width=4)
CAL_T = p.texture('rc_cal', cal)

# Workshop "TESTED & TAGGED" notice board for north wall
board = Image.new('RGB', (512, 256), (176, 134, 88))
dbd = ImageDraw.Draw(board)
dbd.rectangle((8, 8, 503, 247), outline=WALNUT_COL, width=10)
notes = [
    (36, 36, 176, 146, (248, 242, 206), 'PICKUP LIST', 'Smith - 19" CRT\nBoyd - Hi-Fi\nLopez - VCR'),
    (204, 42, 344, 152, (238, 244, 248), 'PARTS ORDER', '2x Flyback xfmr\n6x VCR belts\nFuse kit 2A/5A'),
    (368, 34, 478, 138, (246, 224, 186), 'SAFETY', 'Discharge CRT\nbefore opening\nback cover!'),
]
for x0, y0, x1, y1, bg, title, body in notes:
    dbd.rectangle((x0, y0, x1, y1), fill=bg, outline=(120, 110, 95), width=2)
    dbd.ellipse(((x0 + x1) / 2 - 4, y0 + 6, (x0 + x1) / 2 + 4, y0 + 14), fill=RUST)
    dbd.text(((x0 + x1) / 2, y0 + 28), title, font=font(14, 'arialbd'), fill=RUST, anchor='mm')
    for li, line in enumerate(body.split('\n')):
        dbd.text((x0 + 10, y0 + 54 + li * 20), line, font=font(12, 'arialbd'), fill=INK, anchor='lm')
dbd.rectangle((80, 172, 430, 222), fill=(244, 240, 228), outline=SLATE_DARK, width=2)
dbd.text((255, 197), 'REPAIR LOG: KEEP CLAIM TICKET WITH SET', font=font(15, 'arialbd'), fill=SLATE_DARK, anchor='mm')
BOARD_T = p.texture('rc_board', board)

sign('rc_rates', (512, 256), CREAM, [
    (0.14, 'SERVICE BENCH RATES', .15, SLATE_DARK),
    (0.34, 'Color TV / Monitor .......... $35 diag', .10, INK),
    (0.49, 'VCR / Camcorder ............. $29 diag', .10, INK),
    (0.64, 'Stereo / Turntable .......... $25 diag', .10, INK),
    (0.79, 'Computer / Copier / Fax ..... $40 diag', .10, INK),
    (0.92, '48-Hour Turnaround on Most Repairs', .08, RUST),
], border=SLATE_BLUE, face='arialbd')

# The ONE small joke/story prop in the shop:
sign('rc_joke', (256, 128), (246, 240, 222), [
    (0.16, 'LABOR RATES', .17, SLATE_DARK),
    (0.38, 'We fix it ................ $35/hr', .12, INK),
    (0.55, 'You watch .............. $50/hr', .12, INK),
    (0.72, 'You help ................. $75/hr', .12, INK),
    (0.88, 'You tried first ........ $120/hr', .12, RUST),
], border=RUST, face='arialbd')

sign('rc_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', .22, SLATE_BLUE),
    (0.43, 'Mon - Fri   9 - 9', .12, INK),
    (0.59, 'Saturday   9 - 6', .12, INK),
    (0.75, 'Sunday   Closed', .11, RUST),
    (0.89, 'Free Estimates', .09, SLATE_BLUE),
], border=SLATE_BLUE, face='arialbd')

sign('rc_hifi_sign', (512, 128), SLATE_BLUE, [
    (0.50, 'AUDIO & HI-FI SHOWROOM', .42, CREAM),
], border=CREAM, face='arialbd')

sign('rc_pickup', (512, 128), RUST, [
    (0.50, 'WAITING FOR PICKUP', .42, CREAM),
], border=CREAM, face='arialbd')

sign('rc_bench_tag', (256, 128), (242, 234, 206), [
    (0.32, 'BENCH CHECKED', .24, SLATE_DARK),
    (0.70, '90-DAY WARRANTY', .20, RUST),
], border=SLATE_DARK, face='arialbd')

clk = Image.new('RGB', (256, 256), CREAM)
dc = ImageDraw.Draw(clk)
dc.ellipse((10, 10, 246, 246), fill=(246, 244, 236), outline=SLATE_DARK, width=10)
for h in range(12):
    a = math.radians(h * 30 - 90)
    r0 = 90 if h % 3 == 0 else 98
    dc.line((128 + r0 * math.cos(a), 128 + r0 * math.sin(a),
             128 + 110 * math.cos(a), 128 + 110 * math.sin(a)), fill=INK, width=5 if h % 3 == 0 else 2)
dc.line((128, 128, 128 - 44, 128 - 32), fill=INK, width=7)
dc.line((128, 128, 128 + 68, 128 - 42), fill=INK, width=5)
dc.line((128, 128, 128 + 18, 128 + 78), fill=RUST, width=2)
dc.ellipse((120, 120, 136, 136), fill=INK)
CLOCK_T = p.texture('rc_clock', clk)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=(), bands=None):
    if bands is None:
        bands = ((F, F + 1.05, PAINT, 1.0, SLATE_BLUE), (F + 1.05, H, PAINT, 1.0, OFFWHITE))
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
    # Walnut dado rail, dark charcoal skirting board, and crisp ceiling cornice
    for z0, z1, col, thick in (
        (F + 1.02, F + 1.08, WALNUT_COL, 0.025),
        (F, F + 0.11, FRAME_COL, 0.02),
        (H - 0.07, H, (214, 212, 204), 0.025),
    ):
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
                w0, w1 = sorted((at, at + 0.08 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 0.90)
# Extended flat threshold across the recessed brick alcove to the street edge (-5.20)
flat(-5.20, DOOR_RAW[0], X0, DOOR_RAW[1], F, True, FLOOR_T, 0.90)
flat(X0, Y0, X1, Y1, H, False, 'gun_ceiling1128', 1.2, light=1.18)
m.solid((-5.20, Y0, F - 0.14), (X1, Y1, F))

west_holes = [(DOOR[0], DOOR[1], F, DOOR[2]), (WIN_Y0, WIN_Y1, SILL, HEAD)]
wall(0, X0, Y0, Y1, 1, west_holes)
wall(1, Y1, X0, X1, -1)
wall(0, X1, Y0, Y1, -1)
wall(1, Y0, X0, X1, 1)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(1, Y1, X0, X1, 1)
solid_wall(0, X1, Y0, Y1, 1)
solid_wall(1, Y0, X0, X1, -1)

# Partition wall between front shop and back repair workshop
part_holes = [(PASS_DOOR[0], PASS_DOOR[1], F, PASS_DOOR[2]), (OBS_WIN[0], OBS_WIN[1], OBS_WIN[2], OBS_WIN[3])]
wall(0, PART_X, Y0, Y1, -1, part_holes)
wall(0, PART_X + THICK, Y0, Y1, 1, part_holes)
# Solid partition segments (doorway open, glass window sealed cleanly)
for y0, y1, z0, z1 in (
    (Y0, PASS_DOOR[0], F, H),
    (PASS_DOOR[1], OBS_WIN[0], F, H),
    (OBS_WIN[1], Y1, F, H),
    (PASS_DOOR[0], PASS_DOOR[1], PASS_DOOR[2], H),
    (OBS_WIN[0], OBS_WIN[1], F, OBS_WIN[2]),
    (OBS_WIN[0], OBS_WIN[1], OBS_WIN[3], H),
):
    m.solid((PART_X, y0, z0), (PART_X + THICK, y1, z1))
# Walnut casing around the 1.40 m doorway
m.box((PART_X - 0.015, PASS_DOOR[0] - 0.03, F), (PART_X + THICK + 0.015, PASS_DOOR[0] + 0.02, PASS_DOOR[2] + 0.03), WALNUT, (196, 168, 134))
m.box((PART_X - 0.015, PASS_DOOR[1] - 0.02, F), (PART_X + THICK + 0.015, PASS_DOOR[1] + 0.03, PASS_DOOR[2] + 0.03), WALNUT, (196, 168, 134))
m.box((PART_X - 0.015, PASS_DOOR[0] - 0.03, PASS_DOOR[2] - 0.01), (PART_X + THICK + 0.015, PASS_DOOR[1] + 0.03, PASS_DOOR[2] + 0.04), WALNUT, (196, 168, 134))
m.make()

# ---------------------------------------------------------------------------------------------------- windows & door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def fbox(x0, x1, y0, y1, z0, z1, tex=PAINT, col=FRAME_COL, solid=False):
    frames.mesh.box((x0, y0, z0), (x1, y1, z1), tex, col, solid=solid)


# 3-bay storefront window (exact match to sw_storewin05)
fbox(WIN_GLASS_X - 0.04, WIN_GLASS_X + 0.04, WIN_Y0, WIN_Y1, SILL, SILL + 0.05)
fbox(WIN_GLASS_X - 0.04, WIN_GLASS_X + 0.04, WIN_Y0, WIN_Y1, HEAD - 0.05, HEAD)
for my in (WIN_Y0, WIN_Y0 + (WIN_Y1 - WIN_Y0) / 3.0, WIN_Y0 + 2 * (WIN_Y1 - WIN_Y0) / 3.0, WIN_Y1):
    y_lo = my if my == WIN_Y0 else (my - 0.045 if my == WIN_Y1 else my - 0.025)
    y_hi = my + 0.045 if my == WIN_Y0 else (my if my == WIN_Y1 else my + 0.025)
    fbox(WIN_GLASS_X - 0.04, WIN_GLASS_X + 0.04, y_lo, y_hi, SILL, HEAD)
# Walnut interior windowsill
fbox(X0 - 0.02, X0 + 0.06, WIN_Y0 - 0.04, WIN_Y1 + 0.04, SILL - 0.04, SILL + 0.006, tex=WALNUT, col=(212, 184, 150))
# Clear storefront glass
glass.mesh.face([(WIN_GLASS_X, WIN_Y0, SILL), (WIN_GLASS_X, WIN_Y1, SILL),
                 (WIN_GLASS_X, WIN_Y1, HEAD), (WIN_GLASS_X, WIN_Y0, HEAD)],
                (1, 0, 0), 'a51_glass', (212, 224, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((WIN_GLASS_X - 0.02, WIN_Y0, SILL), (WIN_GLASS_X + 0.02, WIN_Y1, HEAD))

# Interior observation window frame + clear glass (partition wall)
fbox(PART_X - 0.015, PART_X + THICK + 0.015, OBS_WIN[0], OBS_WIN[1], OBS_WIN[2], OBS_WIN[2] + 0.045)
fbox(PART_X - 0.015, PART_X + THICK + 0.015, OBS_WIN[0], OBS_WIN[1], OBS_WIN[3] - 0.045, OBS_WIN[3])
fbox(PART_X - 0.015, PART_X + THICK + 0.015, OBS_WIN[0], OBS_WIN[0] + 0.045, OBS_WIN[2], OBS_WIN[3])
fbox(PART_X - 0.015, PART_X + THICK + 0.015, OBS_WIN[1] - 0.045, OBS_WIN[1], OBS_WIN[2], OBS_WIN[3])
fbox(PART_X - 0.015, PART_X + THICK + 0.015, (OBS_WIN[0] + OBS_WIN[1]) / 2 - 0.022, (OBS_WIN[0] + OBS_WIN[1]) / 2 + 0.022, OBS_WIN[2], OBS_WIN[3])
glass.mesh.face([(PART_X + 0.05, OBS_WIN[0], OBS_WIN[2]), (PART_X + 0.05, OBS_WIN[1], OBS_WIN[2]),
                 (PART_X + 0.05, OBS_WIN[1], OBS_WIN[3]), (PART_X + 0.05, OBS_WIN[0], OBS_WIN[3])],
                (1, 0, 0), 'a51_glass', (214, 224, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((PART_X + 0.03, OBS_WIN[0], OBS_WIN[2]), (PART_X + 0.07, OBS_WIN[1], OBS_WIN[3]))

# Dark-steel jambs filling the exact gap between sw_door18 (1.218 x 2.398) and shop_narrow (0.89 x 2.07 clear)
# Kept flush to the door plane (x = -5.12..-4.99) so the swinging leaf clears the brick alcove both ways!
fbox(-5.13, X0 - 0.01, DOOR_RAW[0] - 0.005, DOOR[0], F - 0.04, DOOR_RAW[2] + 0.01, solid=True)
fbox(-5.13, X0 - 0.01, DOOR[1], DOOR_RAW[1] + 0.005, F - 0.04, DOOR_RAW[2] + 0.01, solid=True)
fbox(-5.13, X0 - 0.01, DOOR[0], DOOR[1], DOOR[2], DOOR_RAW[2] + 0.01, solid=True)
# Subtle threshold strip at door bottom (4 cm step from -4.50 sidewalk to -4.46 floor)
fbox(-5.20, -4.98, DOOR_RAW[0], DOOR_RAW[1], -4.50, F + 0.002, tex=STEEL, col=(92, 96, 102))

frames.mesh.make()
glass.mesh.make(glass=True)

front_door = p.door('shop_narrow', (DOOR_PANE_X, DOOR_C - 0.475, F), 90)

# Crisp exterior fascia sign mounted flat on the grey brick wall right above the big storefront window
_sw, _sh, _sd = 4.62, 0.60, 0.035
_sz0 = -1.42
_sv = np.array([
    [-_sd, -_sw / 2, _sz0], [-_sd, _sw / 2, _sz0], [-_sd, _sw / 2, _sz0 + _sh], [-_sd, -_sw / 2, _sz0 + _sh],
    [0.005, -_sw / 2, _sz0], [0.005, _sw / 2, _sz0], [0.005, _sw / 2, _sz0 + _sh], [0.005, -_sw / 2, _sz0 + _sh],
], float)
_st = np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [0, 4, 7], [0, 7, 3],
                [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('rc_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*FRAME_COL, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (-5.195, (WIN_Y0 + WIN_Y1) / 2, 0.0))

# ---------------------------------------------------------------------------------------------------- cut sw_shopflat02
# Room cutout stays strictly inside the middle-south unit so adjacent shops & upstairs-flat door stay intact!
ROOM = ((X0 - 0.02, Y0 - 0.02, -4.49), (X1 + 0.02, Y1 + 0.02, -0.70))
vis_holes = [
    ((-5.25, DOOR_RAW[0], -4.49), (X0 + 0.01, DOOR_RAW[1], DOOR_RAW[2])),
    ((-5.25, WIN_Y0, SILL), (X0 + 0.01, WIN_Y1, HEAD)),
]
col_holes = [
    ((-5.50, DOOR_RAW[0], -4.55), (X0 + 0.01, DOOR_RAW[1], DOOR_RAW[2] + 0.02)),
    ((-5.50, WIN_Y0, SILL), (X0 + 0.01, WIN_Y1, HEAD)),
]

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
BRICK_UV = 0.28
parts.append(cut.frame((-5.195, DOOR_RAW[0], -4.50), (X0, DOOR_RAW[1], DOOR_RAW[2]), 0, 'sw_brewbrick01', uv=BRICK_UV))
parts.append(cut.frame((-5.195, WIN_Y0, SILL), (X0, WIN_Y1, HEAD), 0, 'sw_brewbrick01', uv=BRICK_UV))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
# Remove occluLA.ipl occluder that encloses sw_shopflat02 and would hide the interior in game
p.map_lines.append('NoOccluder=695.458, -626.623, 14.6398')

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False, z_off=0.0):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z + z_off), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def hang(x, y, z, facing, texture, width, height, name, tilt=0.0, border=None):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    if border:
        s.mesh.box((-width / 2 - 0.025, -0.018, z - F - height / 2 - 0.025),
                   (width / 2 + 0.025, 0.0, z - F + height / 2 + 0.025), PAINT, border)
    s.mesh.make()


def claim_tag(mesh, x, y, z):
    mesh.box((x - 0.045, y - 0.03, z), (x + 0.045, y + 0.03, z + 0.008), PAINT, (244, 224, 128))


# ---------------------------------------------------------------------------------------------------- FRONT SALES & INTAKE SHOP
# 1) Low walnut window display plinth (just below sill = F + 0.562, so people see straight over it!)
plinth = sets.Set(p, 'window display plinth', (-4.56, -2.56, F), 180, 10)
pm = plinth.mesh
# With facing=180: local x runs south (+x -> -y), local y runs east (+y -> +x), front (-y) points west out the window
pm.box((-2.15, -0.34, 0.0), (2.15, 0.34, 0.52), WALNUT, (194, 168, 138))
pm.box((-2.16, -0.35, 0.0), (2.16, 0.35, 0.08), PAINT, FRAME_COL)
pm.box((-2.18, -0.37, 0.52), (2.18, 0.37, 0.555), WALNUT, (224, 198, 166))
# Display electronics face straight out through the clear storefront window for passersby
p.explain('the front of med_tv_2', 'faces out through the clear storefront window as a street display')
p.explain('the front of med_hi_fi', 'faces out through the clear storefront window as a street display')
p.explain('the front of low_tv_2', 'faces out through the clear storefront window as a street display')

# Crisp small bench-checked display card raised cleanly above the window sill bar
pm.box((-0.44, -0.31, 0.555), (0.44, -0.285, 0.64), WALNUT, (190, 162, 132))
pm.box((-0.44, -0.31, 0.64), (0.44, -0.285, 0.90), PAINT, SLATE_DARK,
       faces={'y': dict(texture='rc_bench_tag', colour=(255, 255, 255), fit=True)})
pm.solid((-2.18, -0.37, 0), (2.18, 0.37, 0.555))
plinth.occupies((-2.18, -0.37, 0), (2.18, 0.37, 1.15))
pm.make()

# Display electronics sitting on the window plinth (top z = F + 0.555), facing west toward the street!
PLINTH_Z = F + 0.555
prop(1750, -4.56, -3.95, 180, z=PLINTH_Z, collide=False)                # med_tv_2 (0.71 x 0.41 x 0.52)
prop(1782, -4.56, -3.10, 180, z=PLINTH_Z, z_off=0.08, collide=False)    # med_video_2 VCR (z lo=-0.08)
prop(1809, -4.56, -1.95, 180, z=PLINTH_Z, collide=False)                # med_hi_fi stereo stack
prop(1840, -4.56, -1.35, 180, z=PLINTH_Z, collide=False)                # speaker_2
prop(1747, -4.56, -0.82, 180, z=PLINTH_Z, collide=False)                # low_tv_2 (0.57 x 0.44 x 0.42)

# 2) Walnut & slate-blue intake/service counter (x = -2.26..-1.46, y = -4.35..-0.65)
CTR_X, CTR_Y = -1.86, -2.50
ctr = sets.Set(p, 'intake counter', (CTR_X, CTR_Y, F), 180, 20)
cm = ctr.mesh
cm.box((-1.85, -0.37, 0.0), (1.85, 0.35, 0.89), WALNUT, (196, 170, 138))
cm.box((-1.86, -0.38, 0.0), (1.86, -0.36, 0.10), STEEL, (92, 96, 102))
for u in (-1.45, -0.72, 0.0, 0.72, 1.45):
    cm.box((u - 0.30, -0.385, 0.16), (u + 0.30, -0.365, 0.81), PAINT, SLATE_BLUE)
cm.box((-1.90, -0.42, 0.89), (1.90, 0.40, 0.94), PAINT, (196, 202, 206))
# Ticket clipboard + claim pad + service bell + tiny yellow repair tag on counter top
cm.box((-1.32, -0.22, 0.94), (-1.04, 0.08, 0.955), PAINT, (242, 238, 224))
cm.box((-1.26, -0.18, 0.955), (-1.10, 0.04, 0.962), PAINT, SLATE_BLUE)
cm.rod((-0.88, -0.24, 0.94), (-0.88, -0.24, 0.995), 0.048, STEEL, (214, 178, 84), sides=10)
cm.rod((-0.88, -0.24, 0.995), (-0.88, -0.24, 1.012), 0.014, STEEL, (226, 192, 98), sides=8)
# Joke sign card facing the customer on the west side of the counter!
cm.box((0.28, -0.34, 0.94), (0.76, -0.31, 1.24), PAINT, SLATE_DARK,
       faces={'y': dict(texture='rc_joke', colour=(255, 255, 255), fit=True)})
claim_tag(cm, 1.38, -0.10, 1.08)   # sits right on top of the VCR waiting on the south drop-off end
cm.solid((-1.90, -0.42, 0), (1.90, 0.40, 0.94))
ctr.occupies((-1.90, -0.42, 0), (1.90, 0.40, 1.35))
cm.make()

CTR_TOP = F + 0.94
prop(2369, CTR_X + 0.06, CTR_Y + 1.30, 180, z=CTR_TOP, collide=False)             # vintage till (keys at +y -> facing 180 = +x clerk!)
prop(2190, CTR_X + 0.02, CTR_Y + 0.40, 0, z=CTR_TOP, collide=False)               # ticket PC (screen at -y -> facing 0 = +x clerk!)
sets.telephone(p, (CTR_X + 0.16, CTR_Y - 0.18, CTR_TOP), 0, (68, 72, 78), seed=25)
prop(1787, CTR_X - 0.04, CTR_Y - 1.38, 180, z=CTR_TOP, z_off=0.07, collide=False) # VCR dropped off for service (lo=-0.07)

# 3) Hi-Fi stereo demo unit & blank VHS / cable rack along the north wall (y = +0.35, facing 270 -> local -y into room!)
hifi_s = sets.Set(p, 'hifi bench', (-3.15, Y1, F), 270, 30)
hm = hifi_s.mesh
hm.box((-0.90, -0.48, 0.0), (0.90, -0.02, 0.54), WALNUT, (190, 162, 132))
hm.box((-0.92, -0.50, 0.54), (0.92, -0.02, 0.58), WALNUT, (218, 192, 158))
hm.box((-0.90, -0.49, 0.0), (0.90, -0.47, 0.08), PAINT, FRAME_COL)
hm.solid((-0.92, -0.50, 0), (0.92, 0.0, 0.58))
hifi_s.occupies((-0.92, -0.50, 0), (0.92, 0.0, 1.55))
hm.make()

HIFI_TOP = F + 0.58
prop(2229, -4.32, Y1 - 0.28, 270, z=F)                                # tall floor speaker left (0.37 x 0.51 x 1.40)
prop(2103, -3.50, Y1 - 0.26, 270, z=HIFI_TOP, collide=False)          # low_hi_fi_1 receiver/deck (1.04 x 0.35 x 0.47)
prop(1839, -2.62, Y1 - 0.28, 270, z=HIFI_TOP, collide=False)          # k_hifi_1 stereo deck (0.55 x 0.65 x 0.55)
prop(2229, -1.96, Y1 - 0.28, 270, z=F)                                # tall floor speaker right

# Blank VHS, audio cassette & coax cable wall rack on north wall (open-front cabinet!)
vhs_s = sets.Set(p, 'vhs rack', (-1.00, Y1, F), 270, 32)
vm = vhs_s.mesh
# Back panel, left/right side panels, top cap, and base plinth
vm.box((-0.58, -0.05, 0.0), (0.58, -0.02, 1.86), PAINT, (38, 44, 52))
vm.box((-0.58, -0.32, 0.0), (-0.54, -0.05, 1.86), PAINT, FRAME_COL)
vm.box((0.54, -0.32, 0.0), (0.58, -0.05, 1.86), PAINT, FRAME_COL)
vm.box((-0.58, -0.32, 1.82), (0.58, -0.05, 1.86), PAINT, FRAME_COL)
vm.box((-0.58, -0.32, 0.0), (0.58, -0.05, 0.08), PAINT, FRAME_COL)
for rz in (0.32, 0.64, 0.96, 1.28, 1.60):
    vm.box((-0.54, -0.31, rz - 0.02), (0.54, -0.05, rz), STEEL, (164, 168, 174))
    vm.box((-0.52, -0.24, rz), (0.52, -0.06, rz + 0.21), PAINT, (46, 52, 60))
    vm.face([(-0.52, -0.244, rz), (0.52, -0.244, rz), (0.52, -0.244, rz + 0.21), (-0.52, -0.244, rz + 0.21)],
            (0, -1, 0), VHS_T, fit=True, light=1.15)
vm.solid((-0.58, -0.32, 0), (0.58, 0.0, 1.86))
vhs_s.occupies((-0.58, -0.32, 0), (0.58, 0.0, 1.86))
vm.make()

# Potted plant neatly tucked in the south-west corner (clear of front door swing & waiting chair)
prop(2253, -4.48, -7.36, 0, z=F, z_off=0.27)

# 4) Customer waiting chairs & small walnut side table along the south wall (y = -7.80, facing north +y!)
prop(1720, -3.45, Y0 + 0.42, 90)    # west waiting chair (front -y -> facing 90 = +y north!)
prop(1720, -2.05, Y0 + 0.42, 90)    # east waiting chair
wt = sets.Set(p, 'waiting table', (-2.75, Y0 + 0.36, F), 90, 36)
wtm = wt.mesh
wtm.box((-0.28, -0.26, 0.44), (0.28, 0.26, 0.48), WALNUT, (216, 190, 156))
for lx in (-0.25, 0.21):
    for ly in (-0.23, 0.19):
        wtm.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.44), STEEL, (72, 76, 82))
# Two neat magazines sitting on top of the table
wtm.box((-0.18, -0.14, 0.48), (0.04, 0.12, 0.492), PAINT, (186, 68, 56))
wtm.box((-0.02, -0.10, 0.48), (0.20, 0.16, 0.498), PAINT, (58, 102, 158))
wtm.solid((-0.28, -0.26, 0), (0.28, 0.26, 0.48))
wt.occupies((-0.28, -0.26, 0), (0.28, 0.26, 0.52))
wtm.make()

# Ribbed dark rubber doormat inside the front door
mats = sets.Set(p, 'doormat', (0, 0, 0), 270, 38)
mats.mesh.face([(-4.92, DOOR_C - 0.54, F + 0.005), (-4.02, DOOR_C - 0.54, F + 0.005),
                (-4.02, DOOR_C + 0.54, F + 0.005), (-4.92, DOOR_C + 0.54, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# ---------------------------------------------------------------------------------------------------- BACK REPAIR WORKSHOP
# 5) Main east technician workbench (x = 2.16..3.00, y = -4.55..0.15, facing 180 -> local -y points west!)
bench = sets.Set(p, 'tech workbench', (X1, -2.20, F), 180, 50)
bm = bench.mesh
bm.box((-2.35, -0.84, 0.80), (2.35, -0.02, 0.86), PAINT, BENCH_TOP)
bm.box((-2.35, -0.84, 0.80), (2.35, -0.80, 0.86), STEEL, (96, 100, 106))
# Steel frame legs & lower storage shelf
for lx in (-2.28, -0.78, 0.78, 2.22):
    bm.box((lx, -0.78, 0.0), (lx + 0.06, -0.72, 0.80), STEEL, (78, 84, 92))
    bm.box((lx, -0.10, 0.0), (lx + 0.06, -0.04, 0.80), STEEL, (78, 84, 92))
bm.box((-2.28, -0.74, 0.20), (2.28, -0.06, 0.24), STEEL, (132, 136, 142))
# Raised rear riser shelf (z = 1.38) + steel posts + power strip
for px in (-2.26, -0.75, 0.75, 2.24):
    bm.box((px - 0.025, -0.34, 0.86), (px + 0.025, -0.04, 1.40), STEEL, (78, 84, 92))
bm.box((-2.32, -0.34, 1.38), (2.32, -0.02, 1.42), PAINT, BENCH_TOP)
bm.box((-2.15, -0.12, 0.94), (2.15, -0.04, 1.00), STEEL, (60, 64, 70))       # power strip

# Dark-blue perforated pegboard tool wall above workbench (z = 1.02..2.22)
bm.box((-2.28, -0.04, 1.02), (2.28, -0.015, 2.22), PEG_T, (255, 255, 255), tile=0.45)
# Hand tools mounted on pegboard (screwdrivers, pliers, wire spools)
for i, u in enumerate((-1.80, -1.66, -1.52, -1.38, -1.24)):
    col = (196, 56, 48) if i % 2 == 0 else (228, 178, 52)
    bm.rod((u, -0.06, 1.62), (u, -0.06, 1.76), 0.016, PAINT, col, sides=6)
    bm.rod((u, -0.06, 1.48), (u, -0.06, 1.62), 0.005, STEEL, (196, 200, 206), sides=4)
for u, col in ((-0.92, (196, 52, 48)), (-0.72, (48, 102, 184)), (-0.52, (226, 184, 52)), (-0.32, (44, 46, 50))):
    bm.rod((u, -0.09, 1.72), (u, -0.09, 1.88), 0.055, PAINT, col, sides=8)
    bm.rod((u, -0.09, 1.72), (u, -0.09, 1.74), 0.065, PAINT, (218, 214, 204), sides=8)

# HERO PROP 1: Open color TV chassis on bench showing glowing color-bar test screen AND green PCB circuit board!
# Positioned at local u = +0.55 (building y = -2.75), slightly angled side visible from observation window!
bm.box((0.26, -0.68, 0.86), (0.88, -0.22, 1.32), PAINT, (46, 48, 54))
bm.face([(0.30, -0.684, 0.91), (0.84, -0.684, 0.91), (0.84, -0.684, 1.27), (0.30, -0.684, 1.27)],
        (0, -1, 0), TPAT_T, fit=True, light=1.55)
# Removed back cover lying beside it on the bench
bm.box((0.92, -0.66, 0.86), (1.36, -0.28, 0.90), PAINT, (52, 54, 60))
# Exposed green PCB motherboard slid out on the bench beside the open TV
bm.box((0.94, -0.62, 0.90), (1.34, -0.32, 0.916), PCB_T, (255, 255, 255), fit=True)

# HERO PROP 2: Dual-trace CRT oscilloscope with glowing green sine wave (local u = -0.35 -> building y = -1.85)
bm.box((-0.56, -0.66, 0.86), (-0.14, -0.20, 1.12), PAINT, (182, 188, 192))
bm.box((-0.55, -0.67, 0.87), (-0.15, -0.65, 1.11), PAINT, (66, 72, 78))
bm.face([(-0.52, -0.674, 0.92), (-0.31, -0.674, 0.92), (-0.31, -0.674, 1.08), (-0.52, -0.674, 1.08)],
        (0, -1, 0), OSC_T, fit=True, light=1.65)
for ku, kz in ((-0.26, 1.04), (-0.20, 1.04), (-0.26, 0.96), (-0.20, 0.96)):
    bm.rod((ku, -0.67, kz), (ku, -0.695, kz), 0.018, STEEL, (46, 50, 56), sides=8)
# Carrying handle on top of oscilloscope
bm.box((-0.48, -0.46, 1.12), (-0.22, -0.42, 1.16), STEEL, (68, 72, 78))

# Soldering station & yellow sponge tray + red multimeter (local u = -0.82 -> building y = -1.38)
bm.box((-0.94, -0.60, 0.86), (-0.70, -0.38, 0.96), PAINT, (52, 92, 148))
bm.box((-0.90, -0.61, 0.88), (-0.74, -0.59, 0.94), PAINT, (226, 198, 68))   # yellow sponge tray
bm.rod((-0.82, -0.46, 0.96), (-0.74, -0.54, 1.12), 0.012, STEEL, (192, 196, 202), sides=6)
bm.box((-1.16, -0.58, 0.86), (-1.02, -0.38, 0.90), PAINT, (212, 168, 48))   # yellow multimeter

# Component drawer organizers on the upper riser shelf (z = 1.42)
for ou, col in ((0.20, (176, 58, 48)), (0.68, (54, 96, 152)), (1.16, (206, 164, 52))):
    bm.box((ou - 0.19, -0.30, 1.42), (ou + 0.19, -0.06, 1.68), PAINT, col)
    for dr in range(3):
        bm.box((ou - 0.16, -0.31, 1.45 + dr * 0.075), (ou + 0.16, -0.29, 1.50 + dr * 0.075), PAINT, (214, 218, 222))

# Repair cartons stacked neatly on lower bench shelf (z = 0.24)
for cu, cw, ch in ((-1.80, 0.36, 0.28), (-1.20, 0.42, 0.32), (0.60, 0.44, 0.30), (1.40, 0.38, 0.34)):
    bm.box((cu - cw / 2, -0.64, 0.24), (cu + cw / 2, -0.18, 0.24 + ch), CARTON_T, (255, 255, 255), fit=True)

# Solid covers the bench body, the open TV + oscilloscope above it, and the pegboard riser
bm.solid((-2.35, -0.84, 0), (2.35, 0.0, 1.38))
bm.solid((-2.32, -0.36, 1.38), (2.32, 0.0, 2.25))
bench.occupies((-2.35, -0.84, 0), (2.35, 0.0, 2.25))
bm.make()

BENCH_TOP_Z = F + 0.86
RISER_Z = F + 1.42
# Game props on the main east workbench (facing 180 = west toward technician!)
prop(1785, X1 - 0.44, -3.98, 180, z=BENCH_TOP_Z, z_off=0.10, collide=False)   # open/serviced VCR deck (lo=-0.10)
prop(2196, X1 - 0.42, -2.18, 180, z=BENCH_TOP_Z, collide=False)               # swing-arm magnifying work lamp
prop(2190, X1 - 0.46, -0.95, 180, z=BENCH_TOP_Z, collide=False)               # diagnostic PC (screen at -y -> facing 180 = west!)
prop(2201, X1 - 0.44, -0.25, 180, z=BENCH_TOP_Z, collide=False)               # dot-matrix printer
prop(2149, X1 - 0.22, -0.75, 180, z=RISER_Z, z_off=0.15, collide=False)       # microwave tagged on riser shelf (lo=-0.15)
prop(1748, X1 - 0.20, -1.65, 180, z=RISER_Z, collide=False)                   # small test TV on riser shelf

# Technician's swivel chair facing the east workbench (front -y -> facing 0 = +x east!)
# Explicit full collision box prevents the backrest from triggering a walk-through warning
_cs = sets.Set(p, 'tech swivel chair', (1.72, -2.75, F), 0, 56)
_ch = _cs.game(1715, 0, 0, 0)
_cs.mesh.solid((-0.36, -0.36, 0.0), (0.36, 0.36, 0.96))
_cs.occupies((-0.36, -0.36, 0.0), (0.36, 0.36, 0.96))
_cs.mesh.make()

# 6) Waiting-for-Pickup steel shelving along east south wall (x = 2.40..3.00, y = -6.70..-4.75)
pshelf = sets.Set(p, 'pickup shelves', (X1, -5.72, F), 180, 60)
sm = pshelf.mesh
for lx in (-0.94, 0.0, 0.94):
    sm.box((lx - 0.025, -0.58, 0.0), (lx + 0.025, -0.53, 2.08), STEEL, (82, 88, 96))
    sm.box((lx - 0.025, -0.07, 0.0), (lx + 0.025, -0.02, 2.08), STEEL, (82, 88, 96))
for sz in (0.14, 0.72, 1.32, 1.92):
    sm.box((-0.96, -0.60, sz - 0.03), (0.96, -0.02, sz), STEEL, (148, 152, 158))
# Tagged cardboard repair cartons on top & bottom shelves
for cu, sz in ((-0.52, 0.14), (0.48, 0.14), (-0.42, 1.92), (0.42, 1.92)):
    sm.box((cu - 0.24, -0.52, sz), (cu + 0.24, -0.10, sz + 0.34), CARTON_T, (255, 255, 255), fit=True)
sm.solid((-0.96, -0.60, 0), (0.96, 0.0, 2.08))
pshelf.occupies((-0.96, -0.60, 0), (0.96, 0.0, 2.30))
sm.make()

# Tagged TVs & VCRs waiting for pickup on the steel shelves
prop(1751, X1 - 0.31, -6.18, 180, z=F + 0.72, collide=False)                  # med_tv_4
prop(1788, X1 - 0.31, -5.24, 180, z=F + 0.72, z_off=0.07, collide=False)      # swank_video_1
prop(1747, X1 - 0.31, -6.18, 180, z=F + 1.32, collide=False)                  # low_tv_2 (compact, fits shelf cleanly)
prop(1783, X1 - 0.31, -5.24, 180, z=F + 1.32, z_off=0.07, collide=False)      # swank_video_2 (detailed front face)

# 7) Floorstanding Photocopier under repair against south wall (x = 1.05, y = -7.25, facing north 90!)
prop(2186, 1.05, Y0 + 0.52, 90)

# 8) Filing cabinet for schematics & warranties + neat parts carton beside it (north workshop wall)
prop(2000, 0.28, Y1 - 0.28, 270)
cart = sets.Set(p, 'parts cartons north', (1.15, Y1, F), 270, 62)
cart.mesh.box((-0.24, -0.44, 0.0), (0.24, -0.04, 0.38), CARTON_T, (255, 255, 255), fit=True)
cart.mesh.box((-0.20, -0.40, 0.38), (0.20, -0.08, 0.68), CARTON_T, (255, 255, 255), fit=True)
cart.mesh.solid((-0.24, -0.44, 0.0), (0.24, -0.04, 0.68))
cart.occupies((-0.24, -0.44, 0.0), (0.24, -0.04, 0.70))
cart.mesh.make()

# 9) Red fire extinguisher by partition doorway (with label band, brass gauge & nozzle hose)
ext = sets.Set(p, 'fire extinguisher', (PART_X + THICK + 0.01, -4.75, F), 0, 65)
exm = ext.mesh
exm.rod((0, -0.10, 0.60), (0, -0.10, 1.06), 0.075, PAINT, (186, 40, 34), sides=12)
exm.rod((0, -0.10, 0.74), (0, -0.10, 0.94), 0.077, PAINT, (238, 236, 224), sides=12)    # white instruction label band
exm.rod((0, -0.10, 1.06), (0, -0.10, 1.13), 0.032, STEEL, (46, 48, 52), sides=8)
exm.rod((0.03, -0.10, 1.08), (0.06, -0.10, 1.08), 0.018, STEEL, (214, 178, 72), sides=8) # brass gauge
exm.box((-0.025, -0.12, 1.13), (0.025, -0.02, 1.16), STEEL, (46, 48, 52))
exm.rod((0, -0.16, 1.08), (0, -0.17, 0.76), 0.012, STEEL, (34, 36, 40), sides=6)
exm.rod((0, -0.17, 0.76), (0, -0.17, 0.68), 0.022, STEEL, (34, 36, 40), sides=6)
exm.make()

# ---------------------------------------------------------------------------------------------------- signs, posters, clock
hang(X0 + 0.005, -5.18, F + 1.72, 0, 'rc_hours', 0.44, 0.44, 'hours', border=SLATE_DARK)
hang(PART_X - 0.005, -2.42, F + 2.78, 180, 'rc_rates', 1.88, 0.78, 'rates', border=SLATE_DARK)
hang(-3.00, Y1 - 0.005, F + 2.15, 270, 'rc_hifi_sign', 1.72, 0.34, 'hifi_sign', border=SLATE_DARK)
hang(PART_X - 0.005, -6.00, F + 2.58, 180, CLOCK_T, 0.46, 0.46, 'clock')
hang(X1 - 0.005, -5.72, F + 2.56, 180, 'rc_pickup', 1.62, 0.32, 'pickup_sign', border=SLATE_DARK)
hang(X1 - 0.005, -2.20, F + 2.66, 180, SCHEM_T, 1.56, 0.80, 'schematic', border=SLATE_DARK)
hang(PART_X + THICK + 0.005, -4.55, F + 1.75, 0, CAL_T, 0.48, 0.48, 'calendar')
hang(1.05, Y1 - 0.005, F + 1.98, 270, BOARD_T, 1.38, 0.68, 'notice_board', border=WALNUT_COL)
# Real map of Red County / Dillimore on the south wall above the waiting chairs
sets.picture(p, (-2.75, Y0, F), 90, image=pictures.state_map((-200, -1200), (1600, 0), (512, 384)),
             width=1.35, height=0.98, z=1.95, mount=0.04, frame=WALNUT_COL)

# ---------------------------------------------------------------------------------------------------- music & ceiling lamps
# Classic 1992 electronics shop testing a repaired stereo playing Master Sounds 98.3 (unused in Dillimore!)
music.add(p, 'stereo', (-3.50, Y1 - 0.45, HIFI_TOP + 0.25), 'Master Sounds 98.3', hours=(9, 20), volume=0.4, reach=12)

sets.ceiling_lamps(p, (-2.60, -3.72, F), 270, H - F, rows=2, columns=2, spacing=(2.3, 3.8), style='panel', colour=(255, 252, 240))
sets.ceiling_lamps(p, (1.42, -3.72, F), 270, H - F, rows=2, columns=1, spacing=(2.2, 3.8), style='panel', colour=(255, 252, 240))

# ---------------------------------------------------------------------------------------------------- people (3 locals)
CLERK = (-0.98, -2.10)
PAY = (-2.95, -2.10)
NODES = [
    (-6.80, DOOR_C), (-4.10, DOOR_C), (-3.15, DOOR_C), (-2.95, -4.35),
    (-2.95, -2.10), (-2.95, -0.75), (-1.45, -5.85), (0.85, -5.85), (0.85, -3.55),
]
LINKS = '1-2,2-3,3-4,4-5,5-6,3-7,7-8,8-9'
EXITS = [(-7.40, -15.50), (-7.40, -17.50)]
SPOTS = [(5, 270), (6, 90), (4, 180), (7, 0)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.4), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.RowDillimore]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.RowDillimore]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=170, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(-1.0, -3.7), *local(*CLERK, F + 1.0), turn(90), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(270))

# Two locals inside already: a technician at the oscilloscope workbench, and a customer seated in the waiting area!
CROWD = [
    (158, (-3.45, Y0 + 0.42 + 0.50), 0, 'PED, SEAT_idle'),              # seated in west waiting chair, looking north
    (147, (1.52, -1.65), 270, 'COP_AMBIENT, Copbrowse_loop'),          # technician inspecting oscilloscope on east bench
]
p.ini += '\n[Crowd.RowDillimore]\nRadius=45\nCenter=%s\n' % node(-1.0, -3.7) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-7.20, DOOR_C, F + 0.4)
p.opening((-5.195, DOOR[0], F), (X0, DOOR[1], DOOR[2]), axis=0)
p.opening((-5.195, WIN_Y0, SILL), (X0, WIN_Y1, HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (-4.05, DOOR_C),
    'service counter': PAY,
    'behind counter': CLERK,
    'window display': (-3.35, -2.55),
    'hifi corner': (-3.15, -0.75),
    'vhs rack': (-1.00, -0.75),
    'waiting chairs': (-2.75, -6.15),
    'workshop doorway': (-0.95, -6.00),
    'tech workbench': (1.15, -1.95),
    'pickup shelves': (1.55, -5.65),
    'photocopier': (1.05, -5.95),
    'filing cabinet': (0.55, -0.95),
}.items()}

EYES = [local(*q) for q in (
    (-4.10, DOOR_C, F + 1.65), (-3.10, -4.50, F + 1.65), (-3.10, -2.30, F + 1.65), (-3.10, -0.80, F + 1.65),
    (-0.98, -2.30, F + 1.65), (-0.98, -5.95, F + 1.65), (0.85, -5.95, F + 1.65), (0.85, -3.50, F + 1.65),
    (1.05, -1.45, F + 1.65), (1.35, -5.45, F + 1.65), (0.65, -0.85, F + 1.65), (-2.75, -5.90, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-16.5, -3.5, F + 2.2), (-5.0, -3.5, F + 1.8), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-1.0, -3.72, 16.0), (-1.0, -3.70, F), (1280, 800), 50, cut=B.position[2] + H - 0.35)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-4.35, -6.10, F + 1.68), (-1.20, -1.80, F + 1.25), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((0.20, -6.65, F + 1.76), (2.55, -2.10, F + 1.15), (1280, 800), 84)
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

