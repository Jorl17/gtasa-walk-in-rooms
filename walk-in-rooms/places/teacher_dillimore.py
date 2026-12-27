"""House of a piano teacher (E. H. Parker) in Dillimore: the main wing of sw_bigburb_01d at (744, -559).

A lived-in 1992 home studio divided into two colour-drenched rooms up to crisp white ceiling mouldings:
- Wine-red waiting parlor & reading room (east side, main porch door at top of concrete walkway): oak herringbone
  parquet, floor-to-ceiling walnut bookshelves, sofa and coffee table heaped with sheet music, a cozy wicker cat
  basket, the teacher's writing desk, brass wall lamps, and framed conservatory papers.
- Deep forest green piano studio (west side, second porch door): a detailed mahogany upright piano with real
  black-and-white keys, brass pedals, open sheet music score, pyramid metronome, and padded bench; teacher's
  chair and music stands; floor-to-ceiling bookcases; a practice/theory table; a low record credenza beneath
  the back window; a violin case; brass wall lamps; and afternoon pupils who come and go via life.Home.

Because sw_bigburb_01d (model 12770) appears twice on the map, only this placement at (744.22, -558.87, 18.67)
is swapped to our cut model via [Map] Swap=.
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
import pictures
import scene
import sets
import txd
from place import Place

p = Place('TeacherDillimore', 'sw_bigburb_01d', (744, -559), 101880, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of sw_bigburb_01d (rotated 180 deg in world):
#   Local -y = world NORTH (street front, covered porch, two front doors, garage door)
#   Local +y = world SOUTH (backyard)
#   Local +x = world WEST  (side street)
#   Local -x = world EAST  (garage wing & neighbor fence)
#
# Main wing exterior bounds: x = -2.238..11.209, y = -1.732..5.268
# Porch deck top: z = -1.659; foundation top: -1.837; grass: -2.337.
# Eave/wall top: z = 1.163; roof peak: z = 2.763.
F = -1.61       # 4.9 cm above porch deck (-1.659), 22.7 cm above foundation, 72.7 cm above grass
H = 1.02        # 2.63 m ceiling height, safely under roof slope everywhere
ROOM_H = H - F

X0, X1 = -2.12, 11.09
Y0, Y1 = -1.61, 5.15
X_DIV = 3.05
DIV_T = 0.06    # half-thickness of partition wall (east face 2.99, west face 3.11)
ARCH_Y0, ARCH_Y1 = 0.65, 2.35
ARCH_Z = F + 2.18

# Exact painted door bounds (sw_door13: 1.062 m wide, z = -1.659..0.314)
# Opening top F + 1.892 leaves 2.8 cm overlap against panel_low (1.92 m tall) while keeping > 1.75 m headroom.
DOOR_E_RAW = (-1.479, -0.417, -1.659, 0.314)
DOOR_E_C = (DOOR_E_RAW[0] + DOOR_E_RAW[1]) / 2        # -0.948
DOOR_E = (DOOR_E_C - 0.445, DOOR_E_C + 0.445, F + 1.892)

DOOR_W_RAW = (6.968, 8.030, -1.659, 0.314)
DOOR_W_C = (DOOR_W_RAW[0] + DOOR_W_RAW[1]) / 2        # 7.499
DOOR_W = (DOOR_W_C - 0.445, DOOR_W_C + 0.445, F + 1.892)

# Exact painted windows (sw_wind10: z = -0.922..0.314)
SILL, HEAD = -0.922, 0.314
FRONT_WINDOWS = ((0.053, 1.934), (4.091, 6.068), (8.500, 10.381))
BACK_WINDOWS = ((5.587, 6.449), (7.631, 9.608))
WEST_WINDOWS = ((0.381, 1.233), (2.427, 3.279))

FRONT_OUT, BACK_OUT, WEST_OUT = -1.732, 5.268, 11.209
FRONT_GLASS = -1.67
BACK_GLASS = 5.21
WEST_GLASS = 11.15

# ---------------------------------------------------------------------------------------------------- colours & fonts
def font(size, name='georgiab'):
    try:
        return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)
    except OSError:
        return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', size)


CREAM = (242, 234, 214)
MOULD_W = (244, 240, 230)
INK = (34, 28, 24)
GREEN_WALL = (22, 54, 40)
WINE_WALL = (96, 22, 28)
WALNUT_DARK = (70, 38, 22)
WALNUT_MID = (104, 62, 36)
BRASS = (196, 158, 76)
BRASS_DK = (146, 112, 48)
OPAL = (252, 240, 206)
BURG_CUSH = (118, 36, 40)
IVORY = (246, 242, 228)
EBONY = (28, 24, 22)
SAGE_DRAPE = (176, 186, 166)
SAGE_FOLD = (132, 144, 124)
WINE_DRAPE = (128, 46, 50)
WINE_FOLD = (88, 28, 32)
STEEL = sets.STEEL

# ---------------------------------------------------------------------------------------------------- textures
rng = np.random.RandomState(1992)

# Subtle matte plaster paint (single colour walls, NOT wainscot + plaster)
plaster = np.random.RandomState(21).normal(236, 3.2, (64, 64, 1)).repeat(3, 2)
PAINT_T = p.texture('pt_paint', Image.fromarray(np.clip(plaster, 0, 255).astype(np.uint8)), plain=True)

# Warm antique plaster ceiling (NOT gun_ceiling1128!)
ceil_arr = np.random.RandomState(22).normal(0, 2.5, (128, 128, 1)) + np.array([232, 224, 208])
CEIL_T = p.texture('pt_ceil', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)

# Oak herringbone parquet floor (rich warm honey & chestnut blocks, NOT checked!)
parq = Image.new('RGB', (256, 256), (148, 102, 58))
dp = ImageDraw.Draw(parq)
p_rng = np.random.RandomState(23)
bw, bh = 64, 16
for gy in range(0, 256, bh * 2):
    for gx in range(0, 256, bw * 2):
        # Alternating horizontal and vertical parquet baskets (classic 1992 European oak parquet)
        for dx, dy, horiz in ((0, 0, True), (bw, 0, False), (0, bh * 2, False), (bw, bh * 2, True)):
            if horiz:
                for k in range(2):
                    x0, y0 = gx + dx, gy + dy + k * bh
                    if y0 >= 256 or x0 >= 256:
                        continue
                    sh = p_rng.randint(-14, 15)
                    col = (int(156 + sh), int(108 + sh * 0.72), int(62 + sh * 0.45))
                    dp.rectangle((x0 + 1, y0 + 1, x0 + bw - 2, y0 + bh - 2), fill=col)
                    for sy in range(y0 + 3, y0 + bh - 2, 4):
                        gs = p_rng.randint(-9, 10)
                        dp.line((x0 + 2, sy, x0 + bw - 3, sy), fill=(max(0, col[0] + gs), max(0, col[1] + gs), max(0, col[2] + gs)))
            else:
                for k in range(4):
                    x0, y0 = gx + dx + k * bh, gy + dy
                    if y0 >= 256 or x0 >= 256:
                        continue
                    sh = p_rng.randint(-14, 15)
                    col = (int(142 + sh), int(96 + sh * 0.72), int(54 + sh * 0.45))
                    dp.rectangle((x0 + 1, y0 + 1, x0 + bh - 2, y0 + bw - 2), fill=col)
                    for sx in range(x0 + 3, x0 + bh - 2, 4):
                        gs = p_rng.randint(-9, 10)
                        dp.line((sx, y0 + 2, sx, y0 + bw - 3), fill=(max(0, col[0] + gs), max(0, col[1] + gs), max(0, col[2] + gs)))
parq_arr = np.asarray(parq, float) + p_rng.normal(0, 3.5, (256, 256, 1))
PARQUET_T = p.texture('pt_parquet', Image.fromarray(np.clip(parq_arr, 0, 255).astype(np.uint8)), plain=True)

# Walnut / mahogany wood grain (and matching shelf copy to avoid floor/ceiling texture clash in plain check)
wal_arr = np.zeros((128, 128, 3), float)
wal_arr[:, :] = (168, 118, 78)
w_rng = np.random.RandomState(24)
for y in range(128):
    wal_arr[y, :] += math.sin(y * 0.35) * 9 + w_rng.uniform(-5, 5)
wal_arr += w_rng.normal(0, 3, (128, 128, 1))
wal_img = Image.fromarray(np.clip(wal_arr, 0, 255).astype(np.uint8))
WOOD_T = p.texture('pt_walnut', wal_img, plain=True)
SHELF_T = p.texture('pt_shelf', wal_img, plain=True)

# Woven wicker texture for cat basket
wick = Image.new('RGB', (128, 128), (156, 112, 66))
dw = ImageDraw.Draw(wick)
for y in range(0, 128, 8):
    for x in range(0, 128, 16):
        off = 8 if (y // 8) % 2 else 0
        c = (182 + (x % 16) - 6, 136, 82)
        dw.rectangle((x + off - 1, y + 1, x + off + 13, y + 6), fill=c, outline=(104, 70, 38))
WICKER_T = p.texture('pt_wicker', wick, plain=True)

# Soft plaid cushion for cat basket
plaid = Image.new('RGB', (128, 128), (228, 218, 198))
dpl = ImageDraw.Draw(plaid)
for k in (16, 80):
    dpl.rectangle((k, 0, k + 18, 127), fill=(62, 98, 76))
    dpl.rectangle((0, k, 127, k + 18), fill=(62, 98, 76))
for k in (50, 114):
    dpl.rectangle((k, 0, k + 8, 127), fill=(142, 54, 58))
    dpl.rectangle((0, k, 127, k + 8), fill=(142, 54, 58))
PLAID_T = p.texture('pt_plaid', plaid, plain=True)


def make_rug(name, outer, inner, border, accent):
    im = Image.new('RGB', (256, 256), outer)
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 247, 247), outline=accent, width=4)
    d.rectangle((20, 20, 235, 235), fill=border, outline=CREAM, width=3)
    d.rectangle((42, 42, 213, 213), fill=inner, outline=accent, width=4)
    # Corner rosettes
    for cx, cy in ((56, 56), (200, 56), (56, 200), (200, 200)):
        d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=outer, outline=CREAM, width=2)
    # Central woven medallion
    d.polygon([(128, 66), (186, 128), (128, 190), (70, 128)], fill=border, outline=accent, width=4)
    d.polygon([(128, 88), (164, 128), (128, 168), (92, 128)], fill=outer, outline=CREAM, width=2)
    d.ellipse((114, 114, 142, 142), fill=accent, outline=CREAM, width=2)
    # Woven fringe lines along top & bottom edges
    for x in range(12, 244, 6):
        d.line((x, 0, x, 7), fill=CREAM, width=2)
        d.line((x, 248, x, 255), fill=CREAM, width=2)
    arr = np.asarray(im, float) + np.random.RandomState(hash(name) % 1000).normal(0, 4, (256, 256, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


RUG_PARLOR = make_rug('pt_rug_a', (112, 38, 42), (46, 72, 58), (188, 154, 104), (218, 196, 152))
RUG_STUDIO = make_rug('pt_rug_b', (38, 66, 52), (118, 44, 48), (176, 148, 98), (222, 204, 166))

# Crisp open sheet music spread (two pages)
sheet = Image.new('RGB', (256, 256), (244, 238, 222))
dsh = ImageDraw.Draw(sheet)
dsh.line((128, 0, 128, 255), fill=(176, 166, 146), width=3)  # spine shadow
dsh.text((64, 18), 'NOCTURNE', font=font(11, 'georgiab'), fill=INK, anchor='mm')
dsh.text((192, 18), 'Op. 27, No. 1', font=font(9, 'georgia'), fill=INK, anchor='mm')
n_rng = np.random.RandomState(27)
for px in (14, 142):
    for sy in (42, 82, 122, 162, 202):
        for ln in range(5):
            dsh.line((px, sy + ln * 5, px + 100, sy + ln * 5), fill=(72, 66, 58), width=1)
        for bx in (px, px + 50, px + 100):
            dsh.line((bx, sy, bx, sy + 20), fill=(62, 56, 50), width=1)
        # Notes + stems
        for nx in range(px + 8, px + 96, 12):
            ny = sy + int(n_rng.randint(0, 5)) * 5 - 2
            dsh.ellipse((nx - 2, ny - 2, nx + 2, ny + 2), fill=INK)
            dsh.line((nx + 2, ny, nx + 2, ny - 12), fill=INK, width=1)
# Tiny red pencil fingering note (lived-in teacher detail!)
dsh.line((158, 68, 184, 68), fill=(178, 42, 42), width=2)
dsh.text((171, 58), 'p cresc.', font=font(8, 'georgia'), fill=(178, 42, 42), anchor='mm')
SHEET_T = p.texture('pt_sheet', sheet)

# Pyramid metronome face plate
metro = Image.new('RGB', (128, 256), (218, 184, 114))
dmt = ImageDraw.Draw(metro)
dmt.rectangle((6, 6, 121, 249), outline=(92, 66, 30), width=4)
dmt.rectangle((48, 20, 80, 232), fill=(242, 234, 210), outline=(92, 66, 30), width=2)
for i, y in enumerate(range(34, 224, 16)):
    dmt.line((50, y, 78, y), fill=INK, width=2 if i % 2 == 0 else 1)
    if i % 3 == 0:
        dmt.text((28, y), str(48 + i * 12), font=font(11, 'arialbd'), fill=INK, anchor='mm')
dmt.line((64, 230, 56, 42), fill=(68, 46, 22), width=4)  # pendulum
dmt.polygon([(48, 120), (68, 120), (64, 102), (52, 102)], fill=(182, 140, 58), outline=INK)  # brass weight
METRO_T = p.texture('pt_metro', metro)


# Book spine strip textures (3 different rich variations)
def make_books(name, seed):
    im = Image.new('RGB', (256, 128), (42, 28, 20))
    db = ImageDraw.Draw(im)
    r = np.random.RandomState(seed)
    palette = [
        (118, 36, 42), (34, 68, 52), (44, 58, 92), (146, 106, 52), (218, 206, 178),
        (92, 46, 68), (58, 86, 64), (168, 128, 84), (72, 48, 36), (132, 68, 48),
    ]
    x = 2
    while x < 248:
        w = int(r.randint(9, 21))
        h = int(r.randint(86, 122))
        col = palette[int(r.randint(0, len(palette)))]
        db.rectangle((x, 128 - h, min(253, x + w - 2), 126), fill=col, outline=(28, 20, 16))
        # Gold bands across spine
        for gy in (128 - h + 14, 128 - h + 20, 114):
            if gy < 124:
                db.line((x + 2, gy, min(251, x + w - 4), gy), fill=(214, 184, 108), width=1)
        x += w
    arr = np.asarray(im, float) + r.normal(0, 4, (128, 256, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


BOOKS_A = make_books('pt_books_a', 31)
BOOKS_B = make_books('pt_books_b', 32)
BOOKS_C = make_books('pt_books_c', 33)

# Dillimore Spring Piano Recital poster
rec = Image.new('RGB', (256, 512), CREAM)
dr = ImageDraw.Draw(rec)
dr.rectangle((8, 8, 247, 503), outline=WINE_WALL, width=6)
dr.rectangle((18, 18, 237, 493), outline=GREEN_WALL, width=2)
dr.text((128, 72), 'DILLIMORE', font=font(24, 'georgiab'), fill=GREEN_WALL, anchor='mm')
dr.text((128, 118), 'SPRING', font=font(36, 'georgiab'), fill=WINE_WALL, anchor='mm')
dr.text((128, 166), 'PIANO RECITAL', font=font(24, 'georgiab'), fill=WINE_WALL, anchor='mm')
# Clean graphic piano keyboard band
dr.rectangle((30, 214, 226, 304), fill=IVORY, outline=INK, width=3)
for kx in range(30, 226, 14):
    dr.line((kx, 214, kx, 304), fill=INK, width=1)
for i, kx in enumerate((40, 54, 82, 96, 110, 138, 152, 180, 194, 208)):
    dr.rectangle((kx, 214, kx + 8, 268), fill=EBONY)
dr.text((128, 354), 'Saturday, May 16, 1992', font=font(16, 'arialbd'), fill=INK, anchor='mm')
dr.text((128, 392), '4:00 PM  -  Community Hall', font=font(15, 'arial'), fill=INK, anchor='mm')
dr.line((46, 424, 210, 424), fill=BRASS_DK, width=2)
dr.text((128, 456), 'Pupils of E. H. Parker', font=font(16, 'georgiab'), fill=GREEN_WALL, anchor='mm')
RECITAL_T = p.texture('pt_recital', rec)

# Framed Conservatory Diploma
dip = Image.new('RGB', (256, 256), (242, 236, 216))
dd = ImageDraw.Draw(dip)
dd.rectangle((8, 8, 247, 247), outline=BRASS_DK, width=4)
dd.rectangle((14, 14, 241, 241), outline=INK, width=1)
dd.text((128, 52), 'STATE CONSERVATORY', font=font(16, 'georgiab'), fill=INK, anchor='mm')
dd.text((128, 78), 'OF MUSIC', font=font(13, 'georgiab'), fill=INK, anchor='mm')
dd.line((54, 102, 202, 102), fill=BRASS_DK, width=2)
dd.text((128, 136), 'Eleanor H. Parker', font=font(20, 'georgiab'), fill=WINE_WALL, anchor='mm')
dd.text((128, 170), 'Diploma in Piano Performance', font=font(12, 'georgia'), fill=INK, anchor='mm')
dd.ellipse((188, 192, 224, 228), fill=WINE_WALL, outline=BRASS, width=2)
DIPLOMA_T = p.texture('pt_diploma', dip)

# One small gentle house joke pinned by the piano
note = Image.new('RGB', (256, 128), (248, 244, 228))
dn = ImageDraw.Draw(note)
dn.rectangle((4, 4, 251, 123), outline=WALNUT_MID, width=3)
dn.text((128, 34), 'HOUSE RULE', font=font(18, 'arialbd'), fill=WINE_WALL, anchor='mm')
dn.text((128, 68), "No 'Chopsticks' before 9 AM.", font=font(15, 'arialbd'), fill=INK, anchor='mm')
dn.text((128, 98), 'Thank you  -  E. P.', font=font(13, 'georgia'), fill=GREEN_WALL, anchor='mm')
NOTE_T = p.texture('pt_note', note)

# Small antique brass nameplate outside the main porch door
plq = Image.new('RGB', (256, 128), (186, 152, 76))
dpq = ImageDraw.Draw(plq)
dpq.rectangle((6, 6, 249, 121), outline=(72, 54, 24), width=5)
dpq.text((128, 44), 'E. H. PARKER', font=font(24, 'georgiab'), fill=(42, 30, 14), anchor='mm')
dpq.text((128, 86), 'PIANO LESSONS', font=font(18, 'arialbd'), fill=(58, 38, 18), anchor='mm')
PLAQUE_T = p.texture('pt_plaque', plq)

# Ribbed woven doormat
mat = Image.new('RGB', (64, 64), (86, 44, 42))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(52, 26, 24))
MAT_T = p.texture('pt_mat', mat, plain=True)

# Round wall clock set to 3:45 PM (afternoon lessons!)
clk = Image.new('RGB', (128, 128), (244, 238, 222))
dc = ImageDraw.Draw(clk)
dc.ellipse((2, 2, 125, 125), fill=IVORY, outline=BRASS_DK, width=7)
for h in range(12):
    ang = math.radians(h * 30 - 90)
    x_in, y_in = 64 + 44 * math.cos(ang), 64 + 44 * math.sin(ang)
    x_out, y_out = 64 + 52 * math.cos(ang), 64 + 52 * math.sin(ang)
    dc.line((x_in, y_in, x_out, y_out), fill=INK, width=3 if h % 3 == 0 else 2)
dc.line((64, 64, 92, 72), fill=INK, width=5)   # hour hand ~3:45
dc.line((64, 64, 24, 64), fill=INK, width=3)   # minute hand 45
dc.ellipse((59, 59, 69, 69), fill=BRASS_DK)
CLOCK_T = p.texture('pt_clock', clk)

# ---------------------------------------------------------------------------------------------------- room shell
# Single-colour matte walls floor-to-ceiling: WINE_WALL in parlor (east), GREEN_WALL in studio (west),
# dark walnut skirting board, wide crisp white ceiling moulding (cornice).
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def single_wall(axis, at, a0, a1, facing, wall_col, holes=(), solid_back=True):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, g0), pt(u0, g0)], normal, PAINT_T, wall_col, 1.4)
            z = max(z, g1)
    # Dark walnut skirting board & stepped crisp white ceiling moulding (cornice)
    trims = (
        (F, F + 0.12, WALNUT_DARK, 0.024, WOOD_T),
        (H - 0.12, H - 0.06, MOULD_W, 0.022, PAINT_T),
        (H - 0.06, H, MOULD_W, 0.048, PAINT_T),
    )
    for z0, z1, col, thick, tex in trims:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, tex, col)
    if solid_back:
        for u0, u1 in zip(cuts, cuts[1:]):
            gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
            z = F
            for g0, g1 in gaps + [(H, H)]:
                if g0 - z > 0.005:
                    w0, w1 = sorted((at, at - 0.08 * facing))
                    low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                    m.solid(low, high)
                z = max(z, g1)


# Continuous warm oak herringbone parquet floor & cream plaster ceiling
flat(X0, Y0, X1, Y1, F, True, PARQUET_T, 0.90)
# Threshold strips running out to exterior wall plane so zero slit shows under doors
flat(DOOR_E_RAW[0], FRONT_OUT - 0.01, DOOR_E_RAW[1], Y0, F, True, PARQUET_T, 0.90)
flat(DOOR_W_RAW[0], FRONT_OUT - 0.01, DOOR_W_RAW[1], Y0, F, True, PARQUET_T, 0.90)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.8, light=1.18)
m.solid((X0 - 0.14, Y0 - 0.14, F - 0.14), (X1 + 0.14, Y1 + 0.14, F))
# Solid threshold slabs bridging across the col_holes gap right to the porch deck under both front doors
m.solid((DOOR_E_RAW[0] - 0.05, FRONT_OUT - 0.20, F - 0.14), (DOOR_E_RAW[1] + 0.05, Y0, F))
m.solid((DOOR_W_RAW[0] - 0.05, FRONT_OUT - 0.20, F - 0.14), (DOOR_W_RAW[1] + 0.05, Y0, F))

# Parlor (east): WINE_WALL
front_e_holes = [(DOOR_E[0], DOOR_E[1], F, DOOR_E[2]), (FRONT_WINDOWS[0][0], FRONT_WINDOWS[0][1], SILL, HEAD)]
single_wall(0, X0, Y0, Y1, 1, WINE_WALL)
single_wall(1, Y0, X0, X_DIV - DIV_T, 1, WINE_WALL, front_e_holes)
single_wall(1, Y1, X0, X_DIV - DIV_T, -1, WINE_WALL)
single_wall(0, X_DIV - DIV_T, Y0, Y1, -1, WINE_WALL, [(ARCH_Y0, ARCH_Y1, F, ARCH_Z)], solid_back=False)

# Studio (west): GREEN_WALL
front_w_holes = [
    (FRONT_WINDOWS[1][0], FRONT_WINDOWS[1][1], SILL, HEAD),
    (DOOR_W[0], DOOR_W[1], F, DOOR_W[2]),
    (FRONT_WINDOWS[2][0], FRONT_WINDOWS[2][1], SILL, HEAD),
]
back_w_holes = [(a, b, SILL, HEAD) for a, b in BACK_WINDOWS]
west_holes = [(a, b, SILL, HEAD) for a, b in WEST_WINDOWS]
single_wall(0, X_DIV + DIV_T, Y0, Y1, 1, GREEN_WALL, [(ARCH_Y0, ARCH_Y1, F, ARCH_Z)], solid_back=False)
single_wall(1, Y0, X_DIV + DIV_T, X1, 1, GREEN_WALL, front_w_holes)
single_wall(1, Y1, X_DIV + DIV_T, X1, -1, GREEN_WALL, back_w_holes)
single_wall(0, X1, Y0, Y1, -1, GREEN_WALL, west_holes)

# Solid collision for the dividing wall leaving the open archway clear
m.solid((X_DIV - DIV_T, Y0, F), (X_DIV + DIV_T, ARCH_Y0, H))
m.solid((X_DIV - DIV_T, ARCH_Y1, F), (X_DIV + DIV_T, Y1, H))
m.solid((X_DIV - DIV_T, ARCH_Y0, ARCH_Z), (X_DIV + DIV_T, ARCH_Y1, H))

# Crisp white painted archway casing linking parlor and studio
m.box((X_DIV - DIV_T - 0.02, ARCH_Y0 - 0.08, F), (X_DIV + DIV_T + 0.02, ARCH_Y0, ARCH_Z + 0.08), PAINT_T, MOULD_W)
m.box((X_DIV - DIV_T - 0.02, ARCH_Y1, F), (X_DIV + DIV_T + 0.02, ARCH_Y1 + 0.08, ARCH_Z + 0.08), PAINT_T, MOULD_W)
m.box((X_DIV - DIV_T - 0.02, ARCH_Y0, ARCH_Z), (X_DIV + DIV_T + 0.02, ARCH_Y1, ARCH_Z + 0.08), PAINT_T, MOULD_W)
m.box((X_DIV - DIV_T, ARCH_Y0, ARCH_Z), (X_DIV + DIV_T, ARCH_Y1, H), PAINT_T, MOULD_W)

m.make()

# ---------------------------------------------------------------------------------------------------- windows, drapes & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, pane_at, inner, out_dir, drape_col, fold_col):
    def box(u0, u1, w0, w1, deep=0.032, at=pane_at, col=MOULD_W):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT_T, col)

    # Outer sash frame + mullions matching sw_wind10
    box(a0, a1, SILL, SILL + 0.04)
    box(a0, a1, HEAD - 0.04, HEAD)
    box(a0, a0 + 0.04, SILL, HEAD)
    box(a1 - 0.04, a1, SILL, HEAD)
    mid_z = (SILL + HEAD) / 2
    box(a0, a1, mid_z - 0.018, mid_z + 0.018, deep=0.022)
    span = a1 - a0
    divs = (1 / 3, 2 / 3) if span > 1.3 else (0.5,)
    for frac in divs:
        u = a0 + span * frac
        box(u - 0.018, u + 0.018, SILL, HEAD, deep=0.022)
    # Clear glass pane
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, SILL), pt(a1, SILL), pt(a1, HEAD), pt(a0, HEAD)]
    norm = (-out_dir, 0, 0) if axis == 0 else (0, -out_dir, 0)
    glass.mesh.face(q, norm, 'a51_glass', (218, 228, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, SILL], [0, 0, HEAD]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Warm white interior windowsill
    low, high = [0, 0, SILL - 0.04], [0, 0, SILL + 0.005]
    low[axis], high[axis] = sorted((inner, inner - out_dir * 0.075))
    low[1 - axis], high[1 - axis] = a0 - 0.06, a1 + 0.06
    frames.mesh.box(low, high, PAINT_T, MOULD_W)
    # Brass curtain rod with finials & pleated drapes hanging near the floor (above skirting)
    rod_at = inner - out_dir * 0.085
    z_rod = HEAD + 0.12
    z_bot = F + 0.16
    low, high = [0, 0, z_rod - 0.014], [0, 0, z_rod + 0.014]
    low[axis], high[axis] = rod_at - 0.014, rod_at + 0.014
    low[1 - axis], high[1 - axis] = a0 - 0.28, a1 + 0.28
    frames.mesh.box(low, high, PAINT_T, BRASS)
    for fin in (a0 - 0.29, a1 + 0.29):
        low, high = [0, 0, z_rod - 0.032], [0, 0, z_rod + 0.032]
        low[axis], high[axis] = rod_at - 0.026, rod_at + 0.026
        low[1 - axis], high[1 - axis] = fin - 0.02, fin + 0.02
        frames.mesh.box(low, high, PAINT_T, BRASS_DK)
    for da0, da1 in ((a0 - 0.22, a0 + 0.05), (a1 - 0.05, a1 + 0.22)):
        w_d = da1 - da0
        # 3 vertical pleats per panel for soft realistic drape volume
        for k in range(3):
            p0 = da0 + k * w_d / 3
            p1 = da0 + (k + 1) * w_d / 3
            dep = 0.044 if k % 2 == 0 else 0.026
            col = drape_col if k % 2 == 0 else fold_col
            low, high = [0, 0, z_bot], [0, 0, z_rod - 0.01]
            low[axis], high[axis] = sorted((rod_at - dep, rod_at + dep))
            low[1 - axis], high[1 - axis] = p0, p1
            frames.mesh.box(low, high, PAINT_T, col)
        # Subtle brass tie-back band at sill height
        low, high = [0, 0, SILL - 0.02], [0, 0, SILL + 0.025]
        low[axis], high[axis] = sorted((rod_at - 0.052, rod_at + 0.052))
        low[1 - axis], high[1 - axis] = da0 - 0.005, da1 + 0.005
        frames.mesh.box(low, high, PAINT_T, BRASS_DK)


build_window(1, FRONT_WINDOWS[0][0], FRONT_WINDOWS[0][1], FRONT_GLASS, Y0, -1, WINE_DRAPE, WINE_FOLD)
build_window(1, FRONT_WINDOWS[1][0], FRONT_WINDOWS[1][1], FRONT_GLASS, Y0, -1, SAGE_DRAPE, SAGE_FOLD)
build_window(1, FRONT_WINDOWS[2][0], FRONT_WINDOWS[2][1], FRONT_GLASS, Y0, -1, SAGE_DRAPE, SAGE_FOLD)
build_window(1, BACK_WINDOWS[0][0], BACK_WINDOWS[0][1], BACK_GLASS, Y1, 1, SAGE_DRAPE, SAGE_FOLD)
build_window(1, BACK_WINDOWS[1][0], BACK_WINDOWS[1][1], BACK_GLASS, Y1, 1, SAGE_DRAPE, SAGE_FOLD)
build_window(0, WEST_WINDOWS[0][0], WEST_WINDOWS[0][1], WEST_GLASS, X1, 1, SAGE_DRAPE, SAGE_FOLD)
build_window(0, WEST_WINDOWS[1][0], WEST_WINDOWS[1][1], WEST_GLASS, X1, 1, SAGE_DRAPE, SAGE_FOLD)

# Painted white door jamb panels filling the tiny gap between raw sw_door13 (1.06 x 1.97) and panel_low opening (0.89 x 1.91)
for raw, d_open in ((DOOR_E_RAW, DOOR_E), (DOOR_W_RAW, DOOR_W)):
    frames.mesh.box((raw[0] - 0.01, FRONT_OUT - 0.005, raw[2]), (d_open[0], Y0 - 0.015, raw[3] + 0.01), PAINT_T, MOULD_W, solid=True)
    frames.mesh.box((d_open[1], FRONT_OUT - 0.005, raw[2]), (raw[1] + 0.01, Y0 - 0.015, raw[3] + 0.01), PAINT_T, MOULD_W, solid=True)
    frames.mesh.box((d_open[0], FRONT_OUT - 0.005, d_open[2]), (d_open[1], Y0 - 0.015, raw[3] + 0.01), PAINT_T, MOULD_W, solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging wooden doors sized for the 1.92 m house openings (panel_low = 0.95 x 1.92 m)
east_door = p.door('panel_low', (DOOR_E_C - 0.475, FRONT_OUT + 0.06, F), 0)
west_door = p.door('panel_low', (DOOR_W_C - 0.475, FRONT_OUT + 0.06, F), 0)

# Small antique brass nameplate mounted neatly beside the East front door (outside)
_pw, _ph, _pd = 0.34, 0.17, 0.016
_pv = np.array([
    [-_pw / 2, -_pd, 1.32], [_pw / 2, -_pd, 1.32], [_pw / 2, -_pd, 1.32 + _ph], [-_pw / 2, -_pd, 1.32 + _ph],
    [-_pw / 2, 0.005, 1.32], [_pw / 2, 0.005, 1.32], [_pw / 2, 0.005, 1.32 + _ph], [-_pw / 2, 0.005, 1.32 + _ph],
], float)
_pt = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_pmat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_puv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_pn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
_pday = np.full((8, 4), 255, np.uint8)
_pmats = [
    dff.material('pt_plaque', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT_T, (*BRASS_DK, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_pv, _pt, _pmat, _pmats, _puv, _pn, _pday, _pday)], (DOOR_E_RAW[1] + 0.28, FRONT_OUT, F))

# ---------------------------------------------------------------------------------------------------- cut sw_bigburb_01d (SWAP ONLY THIS COPY!)
# Collision box covers (-2.238,-1.732,-2.337) -> (11.209,5.268,1.163). Cut inside AND all 2 doors + 7 windows cleanly!
ROOM_CUT = ((X0 - 0.02, Y0 - 0.02, F - 0.01), (X1 + 0.02, Y1 + 0.02, H + 0.05))
vis_holes = [
    ((DOOR_E_RAW[0], FRONT_OUT - 0.06, DOOR_E_RAW[2] + 0.004), (DOOR_E_RAW[1], Y0 + 0.02, DOOR_E_RAW[3])),
    ((DOOR_W_RAW[0], FRONT_OUT - 0.06, DOOR_W_RAW[2] + 0.004), (DOOR_W_RAW[1], Y0 + 0.02, DOOR_W_RAW[3])),
]
vis_holes += [((a, FRONT_OUT - 0.06, SILL), (b, Y0 + 0.02, HEAD)) for a, b in FRONT_WINDOWS]
vis_holes += [((a, Y1 - 0.02, SILL), (b, BACK_OUT + 0.06, HEAD)) for a, b in BACK_WINDOWS]
vis_holes += [((X1 - 0.02, a, SILL), (WEST_OUT + 0.06, b, HEAD)) for a, b in WEST_WINDOWS]

col_holes = [
    ((DOOR_E_RAW[0], FRONT_OUT - 0.14, DOOR_E_RAW[2] - 0.04), (DOOR_E_RAW[1], Y0 + 0.05, DOOR_E_RAW[3] + 0.02)),
    ((DOOR_W_RAW[0], FRONT_OUT - 0.14, DOOR_W_RAW[2] - 0.04), (DOOR_W_RAW[1], Y0 + 0.05, DOOR_W_RAW[3] + 0.02)),
]
col_holes += [((a, FRONT_OUT - 0.14, SILL), (b, Y0 + 0.05, HEAD)) for a, b in FRONT_WINDOWS]
col_holes += [((a, Y1 - 0.05, SILL), (b, BACK_OUT + 0.14, HEAD)) for a, b in BACK_WINDOWS]
col_holes += [((X1 - 0.05, a, SILL), (WEST_OUT + 0.14, b, HEAD)) for a, b in WEST_WINDOWS]

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_CUT, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
# Add exterior wood framing reveals on the 2 doors & 7 windows (flip only mirrored quads so ws_vic_wood1 matches exterior)
import looks as _looks
reveals = []
for raw in (DOOR_E_RAW, DOOR_W_RAW):
    reveals.append(cut.frame((raw[0], FRONT_OUT, raw[2]), (raw[1], Y0, raw[3]), 1, 'ws_vic_wood1', uv=0.5))
for a, b in FRONT_WINDOWS:
    reveals.append(cut.frame((a, FRONT_OUT, SILL), (b, Y0, HEAD), 1, 'ws_vic_wood1', uv=0.5))
for a, b in BACK_WINDOWS:
    reveals.append(cut.frame((a, Y1, SILL), (b, BACK_OUT, HEAD), 1, 'ws_vic_wood1', uv=0.5))
for a, b in WEST_WINDOWS:
    reveals.append(cut.frame((X1, a, SILL), (WEST_OUT, b, HEAD), 0, 'ws_vic_wood1', uv=0.5))
for rv in reveals:
    _, _trn = _looks._turn(B, rv)
    _flip = np.unique(rv.t[_trn > 0])
    if len(_flip):
        rv.uv[_flip, 0] = -rv.uv[_flip, 0]
parts += reveals

solid = cut.collision(B.collision, *ROOM_CUT, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))

# Cut the opaque night-window overlay ce_nitewindows101 covering Front Window F1!
nw = next((t for t in p.context if t.name == 'ce_nitewindows101'), None)
if nw is not None:
    nw_parts = [cut.part(q, (0.0, FRONT_OUT - 0.10, SILL - 0.05), (2.0, Y0 + 0.05, HEAD + 0.05), **p.in_building(nw)) for q in nw.parts]
    # The lit windows of the whole village are this one model, and only one place can change it. So we also take out the ones
    # before the real windows of the other houses of ours: FamilyDillimore, CoupleDillimore and FixerDillimore.
    for _house, _x, _y in (('sw_bigburb_04d', 744, -501), ('sw_bigburb_03d', 750, -590), ('sw_bigburb_02d', 769, -559)):
        _near = [t for t in scene.around(_x, _y, 25, lod=False) if t.parts and (t.name == _house or t.name.startswith('ar_')) and math.hypot(t.position[0] - _x, t.position[1] - _y) < 8]
        _w = np.vstack([t.world(q.v) for t in _near if t.name == _house for q in t.parts])
        _low, _high = _w.min(0) - 0.3, _w.max(0) + 0.3
        _gone = 0
        for q in nw_parts:
            _mid = nw.world(q.v)[q.t].mean(1)
            _keep = ~((_mid > _low) & (_mid < _high)).all(1)
            _gone += int((~_keep).sum())
            q.t, q.mat = q.t[_keep], np.asarray(q.mat)[_keep]
        print('night windows of', _house, 'taken out:', _gone)
        assert _gone, _house
    nw_new = p.model(scene.Thing(nw.name, nw.archive, nw.position, nw.rows, nw_parts, nw.collision, nw.number, nw.quaternion), 'ar_teach_nwin')
    nw_new.outside = True
    p.context[p.context.index(nw)] = nw_new
    p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (nw.number, nw_new.number, *nw.position))

# Give our cut building its own model number and swap ONLY this placement (744.22, -558.87, 18.67)!
B_new = p.model(scene.Thing(B.name, B.archive, B.position, B.rows, parts, solid, B.number, B.quaternion), 'ar_teach_bldg')
B_new.outside = True
p.context[p.context.index(B)] = B_new
p.building = B_new
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (B.number, B_new.number, *B.position))
B = p.building

# ---------------------------------------------------------------------------------------------------- furniture helpers
def prop(number, x, y, facing, z=F, collide=True):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def bookcase(name, cx, cy, facing, width, levels=6, seed=1):
    """Floor-to-ceiling mahogany bookcase packed with music binders, scores, and books.
    In local Set coords: back sits along y=0, open front faces -y."""
    s = sets.Set(p, name, (cx, cy, F), facing, seed)
    bm = s.mesh
    d = 0.34
    hw = width / 2
    bh = ROOM_H - 0.02
    # Backboard, sides, top cornice, plinth (split bottom/top shelf tex so neither hits floor+ceiling check)
    bm.box((-hw, -0.03, 0.0), (hw, 0.0, bh), WOOD_T, WALNUT_DARK)
    bm.box((-hw, -d, 0.0), (-hw + 0.03, 0.0, bh), WOOD_T, WALNUT_MID)
    bm.box((hw - 0.03, -d, 0.0), (hw, 0.0, bh), WOOD_T, WALNUT_MID)
    bm.box((-hw, -d, 0.0), (hw, 0.0, 0.09), WOOD_T, WALNUT_DARK)
    bm.box((-hw - 0.02, -d - 0.03, bh - 0.08), (hw + 0.02, 0.0, bh), SHELF_T, WALNUT_DARK)
    bays = max(1, int(round(width / 0.85)))
    bay_w = (width - 0.06 - (bays - 1) * 0.025) / bays
    for b in range(1, bays):
        ux = -hw + 0.03 + b * bay_w + (b - 1) * 0.025
        bm.box((ux, -d + 0.01, 0.09), (ux + 0.025, 0.0, bh - 0.08), WOOD_T, WALNUT_MID)
    book_texs = (BOOKS_A, BOOKS_B, BOOKS_C)
    r = np.random.RandomState(seed)
    shelf_step = (bh - 0.18) / levels
    for lv in range(levels):
        sz = 0.09 + lv * shelf_step
        bm.box((-hw + 0.025, -d + 0.01, sz), (hw - 0.025, 0.0, sz + 0.025), WOOD_T if lv < 2 else SHELF_T, WALNUT_MID)
        # Rows of colorful music books & sheet-music binders on every shelf
        for b in range(bays):
            bx0 = -hw + 0.04 + b * (bay_w + 0.025)
            bx1 = bx0 + bay_w - 0.02
            if r.random() < 0.86:
                gap_r = r.uniform(0.0, 0.08)
                tex = book_texs[(lv + b + seed) % 3]
                h_bk = shelf_step - r.uniform(0.06, 0.11)
                bm.box((bx0, -d + 0.07, sz + 0.025), (bx1 - gap_r, -0.04, sz + 0.025 + h_bk),
                       tex, (255, 255, 255), fit=True)
            else:
                # Occasional flat pile of large sheet music scores!
                for k in range(3):
                    bm.box((bx0 + 0.04, -d + 0.05, sz + 0.025 + k * 0.028),
                           (bx0 + 0.34, -0.05, sz + 0.048 + k * 0.028),
                           SHEET_T if k == 2 else PAINT_T, (255, 255, 255) if k == 2 else IVORY, fit=True)
    bm.solid((-hw, -d, 0.0), (hw, 0.0, bh))
    s.occupies((-hw, -d, 0.0), (hw, 0.0, bh))
    bm.make()


def sheet_pile(mesh, x, y, z, count=3, tilt=0.0):
    for k in range(count):
        off = (k % 2) * 0.015 - 0.007
        mesh.box((x - 0.15 + off, y - 0.11 - off, z + k * 0.011),
                 (x + 0.15 + off, y + 0.11 - off, z + (k + 1) * 0.011 - 0.001),
                 SHEET_T if k == count - 1 else PAINT_T,
                 (255, 255, 255) if k == count - 1 else (238, 232, 214), fit=True)


def music_stand(name, x, y, facing, seed=1):
    """Wooden orchestra/studio music stand with an open printed sheet music score."""
    s = sets.Set(p, name, (x, y, F), facing, seed)
    sm = s.mesh
    # Tripod walnut base
    for ang in (0, 120, 240):
        a = math.radians(ang)
        sm.rod((0, 0, 0.16), (0.21 * math.cos(a), 0.21 * math.sin(a), 0.01), 0.016, WOOD_T, WALNUT_DARK, sides=6)
    sm.rod((0, 0, 0.08), (0, 0, 0.96), 0.016, WOOD_T, WALNUT_MID, sides=8)
    sm.rod((0, 0, 0.56), (0, 0, 0.62), 0.025, PAINT_T, BRASS, sides=8)
    # Tilted reading desk facing -y
    sm.box((-0.24, -0.05, 0.95), (0.24, 0.02, 0.97), WOOD_T, WALNUT_MID)
    sm.box((-0.24, -0.03, 0.95), (0.24, 0.0, 1.24), WOOD_T, WALNUT_DARK)
    sm.face([(-0.20, -0.036, 0.97), (0.20, -0.036, 0.97), (0.20, -0.036, 1.21), (-0.20, -0.036, 1.21)],
            (0, -1, 0), SHEET_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)
    sm.solid((-0.22, -0.18, 0.0), (0.22, 0.18, 1.22))
    s.occupies((-0.22, -0.18, 0.0), (0.22, 0.18, 1.25))
    sm.make()


def wall_lamp(name, x, y, facing, z=F + 1.82):
    """Antique brass wall sconce with curved arm and warm opal bell shade."""
    s = sets.Set(p, name, (x, y, z), facing, 9)
    lm = s.mesh
    lm.rod((0, 0.0, 0), (0, -0.022, 0), 0.068, PAINT_T, BRASS, sides=10)
    lm.rod((0, -0.02, 0), (0, -0.14, 0.02), 0.014, PAINT_T, BRASS_DK, sides=6)
    lm.rod((0, -0.14, 0.01), (0, -0.14, 0.08), 0.022, PAINT_T, BRASS, sides=8)
    # Warm glowing opal glass bell shade
    lm.rod((0, -0.14, 0.08), (0, -0.14, 0.21), 0.072, PAINT_T, OPAL, sides=10, end_radius=0.042)
    lm.make()


def ceiling_globe(name, x, y, seed=0):
    """Warm antique brass semi-flush ceiling globe (NOT kb_lightshade!)."""
    s = sets.Set(p, name, (x, y, H), 270, seed)
    gm = s.mesh
    gm.rod((0, 0, -0.025), (0, 0, 0.0), 0.11, PAINT_T, BRASS, sides=12)
    gm.rod((0, 0, -0.14), (0, 0, -0.025), 0.026, PAINT_T, BRASS_DK, sides=8)
    gm.rod((0, 0, -0.29), (0, 0, -0.13), 0.145, PAINT_T, OPAL, sides=12, end_radius=0.095)
    gm.make()


def hang(x, y, z, facing, texture, width, height, name, frame=WALNUT_DARK):
    s = sets.Set(p, 'frame ' + name, (x, y, F), facing, 15)
    fm = s.mesh
    t = 0.032
    fm.box((-width / 2 - t, -0.024, z - F - height / 2 - t), (width / 2 + t, 0.0, z - F + height / 2 + t), WOOD_T, frame)
    fm.face([(-width / 2, -0.028, z - F - height / 2), (width / 2, -0.028, z - F - height / 2),
             (width / 2, -0.028, z - F + height / 2), (-width / 2, -0.028, z - F + height / 2)],
            (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)
    fm.make()


# ---------------------------------------------------------------------------------------------------- HERO: UPRIGHT PIANO & BENCH
# Back wall solid stretch x = 3.11..5.587 -> centered at x = 4.35, y = 5.15, facing 270 (-y into room!)
PIANO_X, PIANO_Y = 4.35, Y1
ps = sets.Set(p, 'upright piano', (PIANO_X, PIANO_Y, F), 270, 100)
pm = ps.mesh
PW = 0.77   # half width (1.54 m wide)
# Main back soundboard cabinet
pm.box((-PW, -0.36, 0.04), (PW, -0.02, 1.24), WOOD_T, WALNUT_DARK)
# Side cheeks & turned front toe legs with brass castors
for sx in (-PW, PW - 0.055):
    pm.box((sx, -0.38, 0.04), (sx + 0.055, -0.02, 1.24), WOOD_T, WALNUT_MID)
    pm.box((sx, -0.62, 0.05), (sx + 0.055, -0.36, 0.72), WOOD_T, WALNUT_DARK)
    pm.rod((sx + 0.028, -0.58, 0.0), (sx + 0.028, -0.58, 0.05), 0.022, PAINT_T, BRASS, sides=8)
# Top moulded lid (slightly warm sheen)
pm.box((-PW - 0.03, -0.40, 1.24), (PW + 0.03, -0.01, 1.29), WOOD_T, WALNUT_MID)
# Front upper recessed panel with moulding trim
pm.box((-PW + 0.08, -0.39, 0.85), (PW - 0.08, -0.35, 1.19), WOOD_T, WALNUT_MID)
pm.box((-PW + 0.14, -0.40, 0.90), (PW - 0.14, -0.37, 1.14), WOOD_T, WALNUT_DARK)
# Lower knee panel + brass pedal box with 3 real brass pedals!
pm.box((-PW + 0.08, -0.38, 0.08), (PW - 0.08, -0.34, 0.68), WOOD_T, WALNUT_MID)
pm.box((-0.18, -0.40, 0.06), (0.18, -0.36, 0.16), WOOD_T, WALNUT_DARK)
for px in (-0.11, 0.0, 0.11):
    pm.box((px - 0.018, -0.47, 0.075), (px + 0.018, -0.37, 0.098), PAINT_T, BRASS)
# Keybed & cheek blocks
pm.box((-PW - 0.02, -0.66, 0.68), (PW + 0.02, -0.34, 0.74), WOOD_T, WALNUT_MID)
for sx in (-PW - 0.02, PW - 0.07):
    pm.box((sx, -0.65, 0.74), (sx + 0.09, -0.35, 0.83), WOOD_T, WALNUT_DARK)
# Real keyboard: ivory white keys + ebony black sharps in exact 2-and-3 groups!
KB_L, KB_R = -0.63, 0.63
pm.box((KB_L, -0.64, 0.74), (KB_R, -0.39, 0.775), PAINT_T, IVORY)
n_white = 36
kw = (KB_R - KB_L) / n_white
for i in range(n_white + 1):
    kx = KB_L + i * kw
    pm.box((kx - 0.0018, -0.642, 0.772), (kx + 0.0018, -0.39, 0.778), PAINT_T, (152, 146, 134))
for i in range(n_white - 1):
    if (i % 7) in (0, 1, 3, 4, 5):  # C#, D#, F#, G#, A# groups
        kx = KB_L + (i + 1) * kw
        pm.box((kx - kw * 0.30, -0.54, 0.775), (kx + kw * 0.30, -0.39, 0.805), PAINT_T, EBONY)
# Music desk holding crisp open printed score!
pm.box((-0.34, -0.43, 0.83), (0.34, -0.39, 0.86), WOOD_T, WALNUT_MID)
pm.box((-0.34, -0.41, 0.86), (0.34, -0.39, 1.12), WOOD_T, WALNUT_DARK)
pm.face([(-0.26, -0.418, 0.86), (0.26, -0.418, 0.86), (0.26, -0.418, 1.10), (-0.26, -0.418, 1.10)],
        (0, -1, 0), SHEET_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)

# Classic pyramid wooden metronome sitting on top lid (left side)
mx, my, mz = -0.44, -0.22, 1.29
pm.box((mx - 0.068, my - 0.062, mz), (mx + 0.068, my + 0.062, mz + 0.03), WOOD_T, WALNUT_DARK)
pm.rod((mx, my, mz + 0.03), (mx, my, mz + 0.24), 0.062, WOOD_T, WALNUT_MID, sides=4, end_radius=0.024)
pm.face([(mx - 0.036, my - 0.048, mz + 0.032), (mx + 0.036, my - 0.048, mz + 0.032),
         (mx + 0.020, my - 0.028, mz + 0.225), (mx - 0.020, my - 0.028, mz + 0.225)],
        (0, -1, 0), METRO_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
# Brass piano lamp & stack of music scores on top lid (right side)
pm.rod((0.46, -0.22, mz), (0.46, -0.22, mz + 0.025), 0.075, PAINT_T, BRASS, sides=10)
pm.rod((0.46, -0.22, mz + 0.025), (0.46, -0.22, mz + 0.26), 0.012, PAINT_T, BRASS_DK, sides=6)
pm.box((0.28, -0.27, mz + 0.26), (0.64, -0.17, mz + 0.305), PAINT_T, BRASS)
pm.box((0.30, -0.26, mz + 0.254), (0.62, -0.18, mz + 0.265), PAINT_T, OPAL, light=1.5)
sheet_pile(pm, 0.08, -0.21, mz, count=4)

pm.solid((-PW - 0.02, -0.66, 0.0), (PW + 0.02, 0.0, 1.30))
ps.occupies((-PW - 0.02, -0.66, 0.0), (PW + 0.02, 0.0, 1.55))
pm.make()

# Matching padded mahogany piano bench directly facing the keys (pulled out comfortably for seating/standing!)
BENCH_X, BENCH_Y = PIANO_X, Y1 - 1.22
bns = sets.Set(p, 'piano bench', (BENCH_X, BENCH_Y, F), 90, 101)
bm = bns.mesh
bm.box((-0.42, -0.18, 0.40), (0.42, 0.18, 0.46), WOOD_T, WALNUT_DARK)
bm.box((-0.41, -0.17, 0.46), (0.41, 0.17, 0.51), PAINT_T, BURG_CUSH)
for lx in (-0.37, 0.32):
    for ly in (-0.14, 0.09):
        bm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.40), WOOD_T, WALNUT_MID)
bm.solid((-0.42, -0.18, 0.0), (0.42, 0.18, 0.51))
bns.occupies((-0.42, -0.18, 0.0), (0.42, 0.18, 0.52))
bm.make()

# Teacher's side chair right beside the piano bench (facing toward piano & pupil)
TEACHER_CHAIR = (5.48, 3.85)
prop(1720, *TEACHER_CHAIR, 120)

# Low wooden ottoman / box with neat flat sheet-music piles beside the piano
cr = sets.Set(p, 'score box', (5.48, 4.78, F), 270, 102)
cr.mesh.box((-0.24, -0.22, 0.0), (0.24, 0.22, 0.28), SHELF_T, WALNUT_MID)
cr.mesh.box((-0.25, -0.23, 0.28), (0.25, 0.23, 0.31), SHELF_T, WALNUT_DARK)
sheet_pile(cr.mesh, -0.02, -0.01, 0.31, count=5)
cr.mesh.solid((-0.25, -0.23, 0.0), (0.25, 0.23, 0.36))
cr.occupies((-0.25, -0.23, 0.0), (0.25, 0.23, 0.42))
cr.mesh.make()

# ---------------------------------------------------------------------------------------------------- ROOM 1: WINE-RED WAITING PARLOR
# Floor-to-ceiling walnut bookshelves along East wall (well clear of East door swing!)
bookcase('parlor bookcase', X0, 2.85, 0, width=3.95, levels=6, seed=201)

# Coat rack / umbrella stand near East front door (outside swing radius!)
coat = sets.Set(p, 'coat rack', (X0 + 0.36, -0.18, F), 0, 202)
coat.mesh.rod((0, 0, 0.0), (0, 0, 0.05), 0.20, WOOD_T, WALNUT_DARK, sides=10)
coat.mesh.rod((0, 0, 0.05), (0, 0, 1.72), 0.028, WOOD_T, WALNUT_MID, sides=8)
for ang in (0, 90, 180, 270):
    a = math.radians(ang)
    coat.mesh.rod((0, 0, 1.54), (0.14 * math.cos(a), 0.14 * math.sin(a), 1.66), 0.012, PAINT_T, BRASS, sides=6)
# Umbrella leaning in brass stand beside it
coat.mesh.rod((0.18, -0.24, 0.0), (0.18, -0.24, 0.42), 0.10, PAINT_T, BRASS_DK, sides=10, end_radius=0.11)
coat.mesh.rod((0.16, -0.24, 0.04), (0.22, -0.20, 0.78), 0.014, PAINT_T, (42, 48, 56), sides=6)
coat.mesh.solid((-0.20, -0.34, 0.0), (0.28, 0.20, 1.72))
coat.occupies((-0.20, -0.34, 0.0), (0.28, 0.20, 1.75))
coat.mesh.make()

# Cozy waiting sofa facing -y (toward front window F1 & coffee table)
SOFA_POS = (0.35, 4.45)
prop(1706, *SOFA_POS, 270)

# Low mahogany coffee table loaded with sheet music, teapot & cups (generous clear walkway to sofa!)
ct = sets.Set(p, 'coffee table', (0.35, 2.70, F), 270, 203)
ct.mesh.box((-0.62, -0.31, 0.40), (0.62, 0.31, 0.45), WOOD_T, WALNUT_DARK)
for lx in (-0.56, 0.51):
    for ly in (-0.25, 0.20):
        ct.mesh.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.40), WOOD_T, WALNUT_MID)
sheet_pile(ct.mesh, -0.28, -0.02, 0.45, count=4)
# Small porcelain teapot
ct.mesh.rod((0.30, 0.05, 0.45), (0.30, 0.05, 0.57), 0.078, PAINT_T, CREAM, sides=10, end_radius=0.052)
ct.mesh.rod((0.30, 0.05, 0.57), (0.30, 0.05, 0.59), 0.025, PAINT_T, BRASS, sides=8)
ct.mesh.solid((-0.62, -0.31, 0.0), (0.62, 0.31, 0.46))
ct.occupies((-0.62, -0.31, 0.0), (0.62, 0.31, 0.62))
ct.mesh.make()
sets.cup(p, (0.50, 2.51, F + 0.45), 90, CREAM, mug=True, seed=204)
sets.cup(p, (0.28, 2.49, F + 0.45), 180, (112, 138, 122), mug=True, seed=205)

# Small round mahogany side table with warm brass reading lamp beside the sofa
st = sets.Set(p, 'sofa side table', (-1.18, 4.45, F), 270, 209)
st.mesh.rod((0, 0, 0.0), (0, 0, 0.04), 0.18, SHELF_T, WALNUT_DARK, sides=12)
st.mesh.rod((0, 0, 0.04), (0, 0, 0.56), 0.032, SHELF_T, WALNUT_MID, sides=8)
st.mesh.rod((0, 0, 0.56), (0, 0, 0.60), 0.26, SHELF_T, WALNUT_DARK, sides=14)
st.mesh.rod((0, 0, 0.60), (0, 0, 0.63), 0.08, PAINT_T, BRASS, sides=10)
st.mesh.rod((0, 0, 0.63), (0, 0, 0.88), 0.018, PAINT_T, BRASS_DK, sides=8)
st.mesh.rod((0, 0, 0.84), (0, 0, 1.04), 0.15, PAINT_T, OPAL, sides=12, end_radius=0.09)
st.mesh.solid((-0.26, -0.26, 0.0), (0.26, 0.26, 0.62))
st.occupies((-0.26, -0.26, 0.0), (0.26, 0.26, 1.05))
st.mesh.make()

# Real OPEN hollow woven wicker CAT BASKET with plaid cushion visible inside + red yarn ball + water saucer!
cat = sets.Set(p, 'cat basket', (2.10, 4.45, F), 270, 206)
cm_ = cat.mesh
# Flat wicker bottom
cm_.rod((0, 0, 0.0), (0, 0, 0.035), 0.34, WICKER_T, (218, 198, 168), sides=16)
# 16 open perimeter wicker rim segments forming a real hollow basket wall
r_in, r_out, h_b = 0.305, 0.355, 0.22
for i in range(16):
    a0 = i * 2 * math.pi / 16
    a1 = (i + 1) * 2 * math.pi / 16
    # lower rim panel on front side slightly dipped so you see right into the cushion!
    top_z = 0.13 if i in (11, 12, 13) else h_b
    p0i, p1i = (r_in * math.cos(a0), r_in * math.sin(a0)), (r_in * math.cos(a1), r_in * math.sin(a1))
    p0o, p1o = (r_out * math.cos(a0), r_out * math.sin(a0)), (r_out * math.cos(a1), r_out * math.sin(a1))
    mid_a = (a0 + a1) / 2
    out_n = (math.cos(mid_a), math.sin(mid_a), 0)
    in_n = (-math.cos(mid_a), -math.sin(mid_a), 0)
    cm_.face([(p0o[0], p0o[1], 0.0), (p1o[0], p1o[1], 0.0), (p1o[0], p1o[1], top_z), (p0o[0], p0o[1], top_z)], out_n, WICKER_T, (242, 228, 204), fit=True)
    cm_.face([(p1i[0], p1i[1], 0.03), (p0i[0], p0i[1], 0.03), (p0i[0], p0i[1], top_z), (p1i[0], p1i[1], top_z)], in_n, WICKER_T, (186, 158, 122), fit=True)
    cm_.face([(p0i[0], p0i[1], top_z), (p1i[0], p1i[1], top_z), (p1o[0], p1o[1], top_z), (p0o[0], p0o[1], top_z)], (0, 0, 1), WICKER_T, (230, 212, 182), fit=True)
    # Close vertical step-down faces at the front cutout edges
    if i == 11:
        cm_.face([(p0o[0], p0o[1], 0.13), (p0i[0], p0i[1], 0.13), (p0i[0], p0i[1], h_b), (p0o[0], p0o[1], h_b)],
                 (math.sin(a0), -math.cos(a0), 0), WICKER_T, (212, 184, 146), fit=True)
    if i == 13:
        cm_.face([(p1i[0], p1i[1], 0.13), (p1o[0], p1o[1], 0.13), (p1o[0], p1o[1], h_b), (p1i[0], p1i[1], h_b)],
                 (-math.sin(a1), math.cos(a1), 0), WICKER_T, (212, 184, 146), fit=True)
# Soft mounded plaid cushion clearly visible inside the open basket
cm_.rod((0, 0, 0.035), (0, 0, 0.115), 0.30, PLAID_T, (255, 255, 255), sides=16, end_radius=0.275)
# Little red yarn toy ball resting on the plaid cushion + terracotta water saucer beside basket
cm_.rod((0.09, -0.05, 0.115), (0.09, -0.05, 0.162), 0.036, PAINT_T, (176, 48, 44), sides=10, end_radius=0.034)
cm_.rod((0.09, -0.05, 0.134), (0.09, -0.05, 0.144), 0.038, PAINT_T, (238, 224, 198), sides=10, end_radius=0.038)
cm_.rod((-0.46, -0.18, 0.0), (-0.46, -0.18, 0.055), 0.09, PAINT_T, (168, 92, 66), sides=10)
cm_.rod((-0.46, -0.18, 0.048), (-0.46, -0.18, 0.057), 0.072, PAINT_T, (132, 178, 196), sides=10)
cm_.solid((-0.36, -0.36, 0.0), (0.36, 0.36, 0.22))
cat.occupies((-0.36, -0.36, 0.0), (0.36, 0.36, 0.26))
cm_.make()

# Teacher's writing desk against dividing wall (south of archway, facing -x into parlor)
DESK_X, DESK_Y = X_DIV - DIV_T - 0.36, -0.78
ds = sets.Set(p, 'writing desk', (DESK_X, DESK_Y, F), 180, 207)
dm = ds.mesh
dm.box((-0.68, -0.32, 0.70), (0.68, 0.32, 0.75), WOOD_T, WALNUT_MID)
dm.box((-0.64, -0.29, 0.0), (-0.28, 0.29, 0.70), WOOD_T, WALNUT_DARK)
dm.box((0.28, -0.29, 0.0), (0.64, 0.29, 0.70), WOOD_T, WALNUT_DARK)
# Brass drawer pulls
for dz in (0.22, 0.44, 0.62):
    dm.box((-0.50, -0.31, dz), (-0.42, -0.29, dz + 0.025), PAINT_T, BRASS)
    dm.box((0.42, -0.31, dz), (0.50, -0.29, dz + 0.025), PAINT_T, BRASS)
# Open ledger, brass desk lamp & loose sheet music on desk
sheet_pile(dm, -0.22, -0.06, 0.75, count=3)
dm.rod((0.44, 0.08, 0.75), (0.44, 0.08, 0.78), 0.075, PAINT_T, BRASS, sides=10)
dm.rod((0.44, 0.08, 0.78), (0.44, 0.08, 1.04), 0.014, PAINT_T, BRASS_DK, sides=6)
dm.rod((0.36, 0.02, 1.03), (0.36, 0.02, 1.12), 0.095, PAINT_T, (52, 118, 82), sides=10, end_radius=0.055)
dm.solid((-0.68, -0.32, 0.0), (0.68, 0.32, 0.75))
ds.occupies((-0.68, -0.32, 0.0), (0.68, 0.32, 1.15))
dm.make()
# Desk chair (1720 front is -y -> facing 0 (+x) looks straight at the desk!)
DESK_CHAIR = (DESK_X - 0.89, DESK_Y)
prop(1720, *DESK_CHAIR, 0)

# Low window bench under Front Window F1 (sill -0.922 -> 0.69 m above F, bench 0.45 m tall!)
wb = sets.Set(p, 'window bench F1', (0.99, Y0 + 0.24, F), 90, 208)
wb.mesh.box((-0.78, -0.22, 0.0), (0.78, 0.22, 0.41), WOOD_T, WALNUT_DARK)
wb.mesh.box((-0.76, -0.21, 0.41), (0.76, 0.21, 0.46), PAINT_T, BURG_CUSH)
sheet_pile(wb.mesh, 0.34, 0.0, 0.46, count=3)
wb.mesh.solid((-0.78, -0.22, 0.0), (0.78, 0.22, 0.46))
wb.occupies((-0.78, -0.22, 0.0), (0.78, 0.22, 0.56))
wb.mesh.make()

# Potted parlor fern tucked cleanly beside back wall left side (clear of side table!)
prop(2253, -1.42, 3.65, 0)

# ---------------------------------------------------------------------------------------------------- ROOM 2: DEEP GREEN PIANO STUDIO
# Floor-to-ceiling bookshelves (dividing wall north & south of archway, and west wall flanking W1/W2!)
bookcase('studio bookcase south', X_DIV + DIV_T, -0.52, 0, width=1.90, levels=6, seed=301)
bookcase('studio bookcase north', X_DIV + DIV_T, 3.60, 0, width=2.20, levels=6, seed=302)
bookcase('studio bookcase sw', X1, -0.68, 180, width=1.60, levels=6, seed=303)
bookcase('studio bookcase nw', X1, 4.28, 180, width=1.45, levels=6, seed=304)

# Low sheet-music cabinet under Front Window F2 (well below 0.69 m windowsill!)
fc = sets.Set(p, 'low cabinet F2', (5.08, Y0 + 0.24, F), 90, 305)
fc.mesh.box((-0.82, -0.22, 0.0), (0.82, 0.22, 0.48), WOOD_T, WALNUT_DARK)
sheet_pile(fc.mesh, -0.35, 0.0, 0.48, count=4)
sheet_pile(fc.mesh, 0.30, 0.0, 0.48, count=3)
fc.mesh.solid((-0.82, -0.22, 0.0), (0.82, 0.22, 0.48))
fc.occupies((-0.82, -0.22, 0.0), (0.82, 0.22, 0.58))
fc.mesh.make()

# Low record credenza beneath Back Window B2 (x = 7.63..9.61, sill 0.69 m -> credenza 0.62 m tall!)
crz = sets.Set(p, 'record credenza', (8.62, Y1 - 0.26, F), 270, 306)
crz.mesh.box((-0.90, -0.24, 0.0), (0.90, 0.24, 0.60), WOOD_T, WALNUT_DARK)
crz.mesh.box((-0.92, -0.26, 0.60), (0.92, 0.25, 0.63), WOOD_T, WALNUT_MID)
# Vintage 1992 turntable / record player sitting on credenza
crz.mesh.box((-0.44, -0.18, 0.63), (0.04, 0.18, 0.72), WOOD_T, WALNUT_DARK)
crz.mesh.rod((-0.24, 0.0, 0.72), (-0.24, 0.0, 0.735), 0.145, PAINT_T, EBONY, sides=14)
crz.mesh.rod((-0.24, 0.0, 0.735), (-0.24, 0.0, 0.742), 0.045, PAINT_T, WINE_WALL, sides=10)
# Upright vinyl sleeves beside turntable + stack of choral folders
crz.mesh.box((0.20, -0.16, 0.63), (0.56, 0.16, 0.94), BOOKS_B, (255, 255, 255), fit=True)
sheet_pile(crz.mesh, 0.70, 0.0, 0.63, count=5)
crz.mesh.solid((-0.92, -0.26, 0.0), (0.92, 0.25, 0.63))
crz.occupies((-0.92, -0.26, 0.0), (0.92, 0.25, 0.98))
crz.mesh.make()

# Practice / theory study table + two chairs facing each other in west studio
TABLE_X, TABLE_Y = 8.65, 2.00
tb = sets.Set(p, 'theory table', (TABLE_X, TABLE_Y, F), 270, 307)
tb.mesh.box((-0.58, -0.38, 0.70), (0.58, 0.38, 0.74), WOOD_T, WALNUT_MID)
for lx in (-0.52, 0.47):
    for ly in (-0.32, 0.27):
        tb.mesh.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.70), WOOD_T, WALNUT_DARK)
sheet_pile(tb.mesh, -0.20, -0.06, 0.74, count=4)
sheet_pile(tb.mesh, 0.22, 0.10, 0.74, count=3)
tb.mesh.solid((-0.58, -0.38, 0.0), (0.58, 0.38, 0.74))
tb.occupies((-0.58, -0.38, 0.0), (0.58, 0.38, 0.88))
tb.mesh.make()
sets.cup(p, (TABLE_X + 0.34, TABLE_Y - 0.18, F + 0.74), 0, IVORY, mug=True, seed=308)

TABLE_CHAIR_S = (TABLE_X, TABLE_Y - 0.94)
TABLE_CHAIR_N = (TABLE_X, TABLE_Y + 0.94)
prop(1720, *TABLE_CHAIR_S, 90)    # faces +y (toward table)
prop(1720, *TABLE_CHAIR_N, 270)   # faces -y (toward table)

# Two wooden music stands with open scores
music_stand('music stand piano', 6.12, 3.05, 215, seed=309)
music_stand('music stand table', 7.08, 2.35, 195, seed=310)

# Mahogany hard-shell violin case with brass clasps & handle leaning beside north-west bookcase
vc = sets.Set(p, 'violin case', (10.30, 4.68, F), 270, 311)
vc.mesh.box((-0.18, -0.08, 0.0), (0.18, 0.08, 0.62), SHELF_T, (84, 34, 28))
vc.mesh.box((-0.14, -0.075, 0.62), (0.14, 0.075, 0.92), SHELF_T, (84, 34, 28))
vc.mesh.box((-0.185, -0.085, 0.0), (0.185, -0.065, 0.62), PAINT_T, EBONY)
vc.mesh.box((-0.145, -0.08, 0.62), (0.145, -0.06, 0.92), PAINT_T, EBONY)
# Shiny brass latches & carrying handle facing into the room (-y)
for lz in (0.18, 0.44, 0.72):
    vc.mesh.box((-0.19, -0.095, lz), (-0.15, -0.075, lz + 0.035), PAINT_T, BRASS)
    vc.mesh.box((0.15, -0.095, lz), (0.19, -0.075, lz + 0.035), PAINT_T, BRASS)
vc.mesh.box((-0.07, -0.105, 0.36), (0.07, -0.082, 0.39), PAINT_T, BRASS)
vc.mesh.solid((-0.19, -0.10, 0.0), (0.19, 0.10, 0.93))
vc.occupies((-0.19, -0.10, 0.0), (0.19, 0.10, 0.96))
vc.mesh.make()

# Potted ferns tucked by windows F3 and B1 (clear of all doors and glass!)
prop(2253, 9.95, -0.92, 0)
prop(2253, 6.95, 4.62, 0)

# ---------------------------------------------------------------------------------------------------- rugs, mats, wall art & lamps
rugs = sets.Set(p, 'rugs and mats', (0, 0, 0), 270, 400)
# Woven parlor rug (wine border, forest field, gold medallions)
rugs.mesh.face([(-0.92, 1.85, F + 0.005), (1.72, 1.85, F + 0.005),
                (1.72, 4.82, F + 0.005), (-0.92, 4.82, F + 0.005)],
               (0, 0, 1), RUG_PARLOR, fit=True)
# Woven studio rug under theory table & seating
rugs.mesh.face([(6.75, 0.55, F + 0.005), (10.35, 0.55, F + 0.005),
                (10.35, 3.55, F + 0.005), (6.75, 3.55, F + 0.005)],
               (0, 0, 1), RUG_STUDIO, fit=True)
# Doormats inside both porch doors
rugs.mesh.face([(DOOR_E_C - 0.46, Y0 + 0.08, F + 0.006), (DOOR_E_C + 0.46, Y0 + 0.08, F + 0.006),
                (DOOR_E_C + 0.46, Y0 + 0.72, F + 0.006), (DOOR_E_C - 0.46, Y0 + 0.72, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
rugs.mesh.face([(DOOR_W_C - 0.46, Y0 + 0.08, F + 0.006), (DOOR_W_C + 0.46, Y0 + 0.08, F + 0.006),
                (DOOR_W_C + 0.46, Y0 + 0.72, F + 0.006), (DOOR_W_C - 0.46, Y0 + 0.72, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
rugs.mesh.make()

# Framed art, diploma, recital poster, wall clock & subtle house rule note (all completely uncovered!)
hang(PIANO_X, Y1 - 0.005, F + 1.98, 270, RECITAL_T, 0.62, 0.90, 'recital')
hang(6.95, Y1 - 0.005, F + 1.20, 270, NOTE_T, 0.40, 0.21, 'chopsticks')
hang(0.35, Y1 - 0.005, F + 1.72, 270, DIPLOMA_T, 0.64, 0.48, 'diploma')
hang(X_DIV - DIV_T - 0.005, -0.78, F + 1.56, 180, CLOCK_T, 0.38, 0.38, 'clock')
hang(X_DIV - DIV_T - 0.005, 3.65, F + 1.72, 180, RECITAL_T, 0.56, 0.82, 'recital_parlor')
hang(6.95, Y1 - 0.005, F + 1.78, 270, DIPLOMA_T, 0.56, 0.42, 'diploma_studio')

# Warm brass wall lamps (sconces) on both the wine-red and deep green walls!
wall_lamp('sconce piano L', PIANO_X - 0.98, Y1 - 0.005, 270)
wall_lamp('sconce piano R', PIANO_X + 0.98, Y1 - 0.005, 270)
wall_lamp('sconce parlor N', -0.98, Y1 - 0.005, 270)
wall_lamp('sconce parlor S', 1.68, Y1 - 0.005, 270)
wall_lamp('sconce arch W', X_DIV + DIV_T + 0.005, 0.42, 0)
wall_lamp('sconce arch E', X_DIV - DIV_T - 0.005, 2.68, 180)
wall_lamp('sconce west mid', X1 - 0.005, 1.83, 180)

# Warm antique brass semi-flush ceiling globe fixtures (NOT kb_lightshade!)
ceiling_globe('globe parlor', 0.45, 2.15, seed=410)
ceiling_globe('globe studio W', 8.65, 1.95, seed=411)
ceiling_globe('globe studio E', 4.65, 2.35, seed=412)

# ---------------------------------------------------------------------------------------------------- INI & PEOPLE (life.Home!)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, H + 0.25))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.TeacherDillimore]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

# Day plan with life.Home: Eleanor Parker (piano teacher) + afternoon pupils coming and going!
h = life.Home(p)
h.point('street', DOOR_E_C, -6.25, -2.36)     # flat concrete walkway at foot of porch steps
h.point('porch_step', DOOR_E_C, -5.20, -2.06) # midway up porch steps
h.point('porch_e', DOOR_E_C, -2.55, -1.66)    # porch deck before east front door
h.point('entry_e', DOOR_E_C, -0.78, F)        # inside east front door
h.point('desk_pt', 0.90, DESK_CHAIR[1], F)    # straight behind desk chair
h.point('parlor_c', 0.35, 1.50, F)            # clear aisle across parlor
h.point('parlor_e', 1.45, 1.50, F)            # around coffee table to sofa
h.point('parlor_n', 1.45, 3.48, F)
h.point('sofa_pt', 0.35, 3.48, F)
h.point('arch', X_DIV, 1.50, F)               # through wide open archway
h.point('studio_c', 5.20, 1.50, F)
h.point('teach_pt', 5.45, 3.05, F)            # standing beside piano watching pupil
h.point('piano_pt', PIANO_X, 3.15, F)         # straight behind piano bench
h.point('table_w', 7.35, 0.45, F)             # clear corridor south of theory table
h.point('table_s_pt', TABLE_X, 0.45, F)       # straight behind south chair
h.point('table_e', 9.95, 0.45, F)             # clear east of theory table
h.point('books_pt', 9.95, 1.85, F)
h.point('table_ne', 9.95, 3.55, F)
h.point('table_n_pt', TABLE_X, 3.55, F)       # straight behind north chair

h.link('street', 'porch_step', 'porch_e', 'entry_e', 'parlor_c', 'parlor_e', 'arch', 'studio_c')
h.link('entry_e', 'desk_pt')
h.link('parlor_e', 'parlor_n', 'sofa_pt')
h.link('studio_c', 'piano_pt', 'teach_pt')
h.link('studio_c', 'table_w', 'table_s_pt', 'table_e', 'books_pt', 'table_ne', 'table_n_pt')

# Spots (full solid collision on every chair & bench; sofa uses real lounge, others stand/look/talk cleanly)
h.spot('piano_spot', 'piano_pt', (PIANO_X, 3.15), (0, 1), 'stand', F)
h.spot('teacher_stand', 'teach_pt', (5.45, 3.05), (-0.65, 0.76), 'talk', F)
h.spot('desk', 'desk_pt', (0.90, DESK_CHAIR[1]), (1, 0), 'look', F)
h.spot('table_s', 'table_s_pt', (TABLE_X, 0.45), (0, 1), 'stand', F)
h.spot('table_n', 'table_n_pt', (TABLE_X, 3.55), (0, -1), 'talk', F)
h.spot('sofa', 'sofa_pt', (SOFA_POS[0], SOFA_POS[1] - 0.14), (0, -1), 'lounge', F, up=0.05)
h.spot('browse_books', 'books_pt', (10.25, 1.85), (1, 0), 'look', F)

# Out-of-sight street departure point straight down front walk on the road (exact z = -3.34)
h.away(DOOR_E_C, -19.5, -3.34)

# 4 people: teacher + afternoon pupils coming and going from the street
h.person(88, 'woman',  {7: 'desk', 10: 'piano_spot', 12: 'out', 13: 'desk', 14: 'teacher_stand', 18: 'sofa', 22: 'out'})
h.person(185, 'man',   {14: 'table_s', 15: 'piano_spot', 16: 'out'})
h.person(192, 'woman', {15: 'table_n', 16: 'piano_spot', 17: 'out'})
h.person(158, 'man',   {15: 'browse_books', 16: 'table_s', 17: 'out'})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_E_C, -2.55, -1.66)
p.opening((DOOR_E[0], FRONT_OUT, F), (DOOR_E[1], Y0, DOOR_E[2]), axis=1)
p.opening((DOOR_W[0], FRONT_OUT, F), (DOOR_W[1], Y0, DOOR_W[2]), axis=1)
for a, b in FRONT_WINDOWS:
    p.opening((a, FRONT_OUT, SILL), (b, Y0, HEAD), axis=1)
for a, b in BACK_WINDOWS:
    p.opening((a, Y1, SILL), (b, BACK_OUT, HEAD), axis=1)
for a, b in WEST_WINDOWS:
    p.opening((X1, a, SILL), (WEST_OUT, b, HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'east front door': (DOOR_E_C, -0.78),
    'west front door': (DOOR_W_C, -0.78),
    'archway': (X_DIV, 1.50),
    'piano bench': (PIANO_X, 3.25),
    'parlor sofa': (0.35, 3.68),
    'writing desk': (DESK_CHAIR[0] - 0.65, DESK_CHAIR[1]),
    'theory table': (7.35, 1.50),
    'cat basket': (1.75, 3.85),
    'record credenza': (8.62, 4.15),
    'west windows': (10.10, 1.83),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_E_C, -0.78, F + 1.60), (DOOR_W_C, -0.78, F + 1.60), (0.35, 1.50, F + 1.60),
    (0.35, 3.55, F + 1.60), (X_DIV, 1.50, F + 1.60), (4.45, 2.55, F + 1.60),
    (6.40, 1.50, F + 1.60), (7.60, 2.00, F + 1.60), (9.80, 1.85, F + 1.60),
    (8.62, 3.90, F + 1.60), (1.35, 0.25, F + 1.60), (4.35, 0.25, F + 1.60),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((3.2, -16.5, 0.4), (3.2, -1.7, -0.3), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((4.45, 1.75, 17.5), (4.45, 1.78, F), (1280, 800), 52, cut=B.position[2] + H - 0.12)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((6.85, 0.45, F + 1.62), (4.35, 4.75, F + 1.05), (1280, 800), 76)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-1.05, -0.35, F + 1.62), (1.15, 4.45, F + 0.95), (1280, 800), 78)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    piano = look((3.65, 2.80, F + 1.38), (4.45, 4.95, F + 0.95), (1280, 800), 66)
    piano.save(os.path.join(folder, 'piano.png'))
    studio_w = look((5.35, 0.45, F + 1.62), (9.25, 2.65, F + 0.95), (1280, 800), 78)
    studio_w.save(os.path.join(folder, 'studio_w.png'))
    cat_view = look((1.45, 3.35, F + 0.95), (2.10, 4.45, F + 0.14), (960, 600), 58)
    cat_view.save(os.path.join(folder, 'cat_basket.png'))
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
