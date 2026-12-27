"""Big S Liquor & Deli in Montgomery: the storefront unit of ce_photoblock (giant teal 'BIG S liquor & deli 24 HOUR' sign).

A 1992 small-town 24-hour corner liquor store and deli with warm parchment speckled linoleum tile,
full-height eggshell plaster walls with a teal upper frieze echoing the sign outside, a warm brick back wall
behind the spirits display and cooler, a ceiling of wooden boards with twin fluorescent tube lights,
an illuminated 6-door walk-in beer & cold drinks cooler wall, two double-sided grocery & snack gondolas with
clean custom goods, a tall wall shelf, an oak-and-steel checkout & glass-fronted deli sandwich counter with
a compact retro till, a walnut back-wall liquor display with custom non-brand labels, a 24-hour coffee &
microwave nook, Sprunk & snacks vending machines, a sunny window-side cafe table, and a newspaper stand.

The recessed entrance (real swinging glass aluminum door + matching fixed glass sidelight inside the original
vestibule) and both large twin grid storefront windows are real and cut cleanly to match ce_photoblock's facade.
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

p = Place('PhotoBlockMontgomery', 'ce_photoblock', (1360, 193), 101260, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of ce_photoblock:
# Outer storefront box: x = -4.930 (street front) to +3.992 (rear block), y = -6.500 to +6.500, z = -0.562 to 2.907.
# Sidewalk flat at z = -0.766; raised concrete vestibule landing at z = -0.565.
F, H = -0.56, 2.68                 # flush with vestibule landing; 3.24 m ceiling comfortably below 2.907 roof slab
X0, X1 = -4.68, 3.45               # front and back inner walls (8.13 m deep)
Y0, Y1 = -6.20, 6.20               # south and north inner walls (12.40 m wide)

# Recessed front vestibule wrapping around sw_door16 (x = -4.930..-3.828, y = -4.438..-2.047)
VEST_X = -3.65                     # inner room face of vestibule back wall
VEST_Y0, VEST_Y1 = -4.44, -2.05    # inner room faces around vestibule alcove

# Exact painted door & window openings measured from ce_photoblock:
# sw_door16: x = -3.828, y = -4.188..-2.297, z = -0.562..1.633 (1.891 m wide x 2.195 m tall)
DOOR_RAW = (-4.188, -2.297, 1.633)
# Real swinging shop_narrow door (0.95 x 2.10) on north half + matching fixed glass sidelight on south half
DOOR_HINGE_Y = -2.33
DOOR_Y0, DOOR_Y1 = -3.25, -2.36    # 0.89 m clear opening (3 cm inside 0.95 m leaf on each side)
DOOR_TOP = F + 2.07                # 1.51 m (2.07 m tall clear opening)
SIDE_Y0, SIDE_Y1 = -4.16, -3.30    # matching fixed glass sidelight panel

# sw_wind23: x = -4.828, y = -1.117..4.508, z = -0.562..1.633 (two 2.81 m bays with center mullion at 1.695)
SILL_RAW, HEAD_RAW = -0.562, 1.633
SILL, HEAD = -0.44, 1.60           # 12 cm low concrete/walnut sill curb so windows reach near floor cleanly
W1 = (-1.10, 1.62)                 # south bay (2.72 m wide)
W2 = (1.77, 4.49)                  # north bay (2.72 m wide)
GLASS_X = -4.82

# ---------------------------------------------------------------------------------------------------- textures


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
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


# Palette echoing the iconic exterior "BIG S liquor & deli 24 HOUR" sign
CREAM = (238, 232, 210)
INK = (44, 42, 46)
TEAL = (54, 108, 106)
SLATE = (70, 104, 132)
RUST = (158, 66, 44)
WALNUT = (102, 68, 44)
BRONZE = (72, 52, 38)
ALU = (138, 144, 150)
COOL_GLOW = (224, 240, 248)
STEEL = sets.STEEL
DARK = sets.DARK

# Warm single-colour speckled parchment/stone linoleum tile (clean, NOT checked, NOT dirt-like)
rng_f = np.random.RandomState(21)
tile = Image.new('RGB', (128, 128), (212, 200, 178))
dt = ImageDraw.Draw(tile)
# Very gentle per-tile tone variation (kept < 5 so it reads as one calm stone-cream colour)
for qx, qy, delta in ((0, 0, -3), (64, 0, 2), (0, 64, 2), (64, 64, -2)):
    dt.rectangle((qx, qy, qx + 63, qy + 63), fill=(212 + delta, 200 + delta, 178 + delta))
for g in (0, 63, 64, 127):
    dt.line((0, g, 127, g), fill=(176, 165, 145))
    dt.line((g, 0, g, 127), fill=(176, 165, 145))
# subtle terrazzo flecks
t_arr = np.asarray(tile, float) + rng_f.normal(0, 3.2, (128, 128, 1))
for _ in range(110):
    fx, fy = rng_f.randint(0, 128), rng_f.randint(0, 128)
    t_arr[fy:fy + 2, fx:fx + 2] += rng_f.choice([-20, -12, 14])
FLOOR_T = p.texture('bs_tile', Image.fromarray(np.clip(t_arr, 0, 255).astype(np.uint8)), plain=True)

# Warm eggshell wall plaster
paint = np.random.RandomState(22).normal(234, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('bs_paint', Image.fromarray(np.clip(paint, 0, 255).astype(np.uint8)), plain=True)

# Walnut vertical plank wainscoting & shelving wood
rng_w = np.random.RandomState(23)
wood_arr = np.zeros((128, 128, 3), dtype=float)
wood_arr[:, :] = (132, 92, 60)
for x in range(0, 128, 16):
    wood_arr[:, x:x + 16] += rng_w.uniform(-9, 9)
    wood_arr[:, x:x + 1] -= 34
wood_arr += rng_w.normal(0, 3.5, (128, 128, 1))
WALNUT_T = p.texture('bs_walnut', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# Dark charcoal ribbed entrance mat
mat = Image.new('RGB', (64, 64), (58, 60, 62))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(36, 38, 40))
MAT_T = p.texture('bs_mat', mat, plain=True)

# Deli menu board
menu = Image.new('RGB', (512, 256), (34, 40, 42))
dmu = ImageDraw.Draw(menu)
dmu.rectangle((8, 8, 503, 247), outline=WALNUT, width=6)
dmu.rectangle((16, 16, 495, 239), outline=TEAL, width=2)
dmu.text((256, 38), 'BIG S  -  DELI & COLD CUTS', font=font(26, 'georgiab'), fill=(238, 212, 128), anchor='mm')
dmu.line((40, 56, 472, 56), fill=(238, 212, 128), width=2)
deli_items = [
    ('Italian Hero Sub', '$3.75'),
    ('Turkey & Swiss on Rye', '$3.50'),
    ('Pastrami & Mustard', '$4.00'),
    ('Hot Dog & Relish', '$1.25'),
    ('Potato Salad (lb)', '$1.99'),
    ('Fresh Coffee / Soda', '50c / 75c'),
]
for i, (label, price) in enumerate(deli_items):
    y = 82 + i * 24
    dmu.text((48, y), label, font=font(19, 'arialbd'), fill=CREAM, anchor='lm')
    dmu.text((464, y), price, font=font(19, 'arialbd'), fill=(238, 212, 128), anchor='rm')
dmu.text((256, 226), 'Made fresh to order  -  Open 24 Hours', font=font(14, 'arial'), fill=(190, 216, 214), anchor='mm')
MENU_T = p.texture('bs_menu', menu)

# Newspaper front rack graphic
news = Image.new('RGB', (256, 256), (234, 228, 214))
dn = ImageDraw.Draw(news)
dn.rectangle((0, 0, 255, 58), fill=INK)
dn.text((128, 29), 'RED COUNTY DAILY', font=font(21, 'georgiab'), fill=CREAM, anchor='mm')
dn.text((128, 86), 'FAIR OPENS FRIDAY', font=font(20, 'arialbd'), fill=INK, anchor='mm')
dn.line((18, 108, 238, 108), fill=INK, width=2)
dn.rectangle((22, 122, 126, 200), fill=(112, 126, 134))
for ly in range(126, 202, 12):
    dn.line((138, ly, 234, ly), fill=(92, 88, 82), width=3)
for ly in range(214, 244, 10):
    dn.line((22, ly, 234, ly), fill=(92, 88, 82), width=2)
NEWS_T = p.texture('bs_news', news)

# Clean wall clock (1992 round shop clock)
clk = Image.new('RGB', (128, 128), CREAM)
dc = ImageDraw.Draw(clk)
dc.ellipse((4, 4, 123, 123), fill=CREAM, outline=INK, width=6)
for i in range(12):
    a = math.radians(i * 30 - 90)
    x0, y0 = 64 + 44 * math.cos(a), 64 + 44 * math.sin(a)
    x1, y1 = 64 + 52 * math.cos(a), 64 + 52 * math.sin(a)
    dc.line((x0, y0, x1, y1), fill=INK, width=4 if i % 3 == 0 else 2)
dc.line((64, 64, 44, 44), fill=INK, width=5)
dc.line((64, 64, 92, 34), fill=INK, width=3)
dc.line((64, 64, 64, 100), fill=RUST, width=2)
dc.ellipse((59, 59, 69, 69), fill=INK)
CLOCK_T = p.texture('bs_clock', clk)

# Liquor bottle labels sheet (non-brand regional 1992 labels)
labels_img = Image.new('RGB', (256, 128), (242, 236, 222))
dl = ImageDraw.Draw(labels_img)
liq_rows = [
    ('MONTGOMERY', 'GOLD RYE', (178, 132, 62), INK),
    ('RED COUNTY', 'BOURBON', (126, 48, 38), CREAM),
    ('SANDY CREEK', 'DRY GIN', (54, 98, 118), CREAM),
    ('PALOMINO', 'TABLE WINE', (96, 44, 72), CREAM),
]
for i, (top_txt, bot_txt, bg, fg) in enumerate(liq_rows):
    x0 = i * 64
    dl.rectangle((x0 + 2, 4, x0 + 61, 123), fill=bg, outline=fg, width=2)
    dl.text((x0 + 32, 42), top_txt[:9], font=font(8, 'arialbd'), fill=fg, anchor='mm')
    dl.text((x0 + 32, 74), bot_txt, font=font(9, 'georgiab'), fill=fg, anchor='mm')
LIQ_T = p.texture('bs_liq_lbl', labels_img, plain=True)

# Clean signs
sign('bs_beer', (512, 128), SLATE, [(0.5, 'ICE COLD BEER  -  SODA  -  JUICE', .42, CREAM)], border=CREAM, face='arialbd')
sign('bs_liquor', (512, 128), RUST, [(0.5, 'FINE SPIRITS  &  WINE', .46, CREAM)], border=CREAM, face='georgiab')
sign('bs_coffee', (512, 128), WALNUT, [(0.5, 'FRESH COFFEE  50c', .46, CREAM)], border=(238, 212, 128), face='arialbd')
sign('bs_open24', (256, 128), TEAL, [(0.34, 'OPEN', .32, (238, 212, 128)), (0.72, '24 HOURS', .28, CREAM)], border=CREAM, face='arialbd')
sign('bs_ice', (256, 128), (62, 116, 152), [(0.34, 'PARTY ICE', .28, CREAM), (0.72, '$1.50 / BAG', .24, (238, 212, 128))], border=CREAM, face='arialbd')
# Our single subtle dry joke
sign('bs_credit', (256, 128), CREAM, [
    (0.18, 'NO CHECKS  -  CASH ONLY', .14, RUST),
    (0.40, 'I.D. checked at counter.', .12, INK),
    (0.66, 'Credit for locals over 90', .11, TEAL),
    (0.84, 'with both grandparents present.', .10, TEAL),
], border=INK, face='arialbd')
sign('bs_notice', (256, 256), (242, 236, 218), [
    (0.15, 'MONTGOMERY', .15, TEAL),
    (0.35, 'Truck Pull - Sat 6pm', .11, INK),
    (0.51, 'Lost: brown hound dog', .10, RUST),
    (0.66, 'Answers to "Sparky"', .10, INK),
    (0.84, 'Ask Hank at Big S', .10, SLATE),
], border=WALNUT, face='arialbd')

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=(), stripe=True):
    """Full-height eggshell plaster wall with walnut skirting, teal upper frieze stripe, and cream cornice."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, PAINT, (244, 238, 220), 1.0)
            z = max(z, g1)
    # Dark walnut skirting, optional teal accent frieze echoing the BIG S sign, and cream cornice
    bands = [(F, F + 0.12, WALNUT, 0.026), (H - 0.08, H, (222, 214, 198), 0.028)]
    if stripe:
        bands.append((H - 0.21, H - 0.13, TEAL, 0.020))
    for z0, z1, col, thick in bands:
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


# Main floor (L-shape around vestibule cutout) + door threshold strip reaching outer vestibule wall plane
flat(X0, Y0, X1, VEST_Y0, F, True, FLOOR_T, 0.90)
flat(X0, VEST_Y1, X1, Y1, F, True, FLOOR_T, 0.90)
flat(VEST_X, VEST_Y0, X1, VEST_Y1, F, True, FLOOR_T, 0.90)
flat(-3.84, DOOR_RAW[0], VEST_X, DOOR_RAW[1], F, True, FLOOR_T, 0.90)

# Embossed pressed-metal tin ceiling with stepped perimeter border frieze (L-shaped, no inner seam borders)
TIN_TINT = (232, 226, 212)
TIN_FRIEZE = (200, 194, 182)
flat(X0, Y0, X1, VEST_Y0, H, False, 'ah_yelplnks', 1.6, light=1.12, colour=(226, 206, 178))
flat(X0, VEST_Y1, X1, Y1, H, False, 'ah_yelplnks', 1.6, light=1.12, colour=(226, 206, 178))
flat(VEST_X, VEST_Y0, X1, VEST_Y1, H, False, 'ah_yelplnks', 1.6, light=1.12, colour=(226, 206, 178))
for fx0, fy0, fx1, fy1 in (
    (X0, Y0, X1, Y0 + 0.16),                 # south wall frieze
    (X0, Y1 - 0.16, X1, Y1),                 # north wall frieze
    (X1 - 0.16, Y0 + 0.16, X1, Y1 - 0.16),   # east wall frieze
    (X0, Y0 + 0.16, X0 + 0.16, VEST_Y0),     # west south frieze
    (X0, VEST_Y1, X0 + 0.16, Y1 - 0.16),     # west north frieze
    (X0 + 0.16, VEST_Y0 - 0.16, VEST_X, VEST_Y0),
    (X0 + 0.16, VEST_Y1, VEST_X, VEST_Y1 + 0.16),
    (VEST_X, VEST_Y0 - 0.16, VEST_X + 0.16, VEST_Y1 + 0.16),
):
    m.box((fx0, fy0, H - 0.055), (fx1, fy1, H), sets.WOOD, (150, 122, 92), tile=0.32, skip='Z')

# Solid floor slab underneath
m.solid((X0 - 0.25, Y0, F - 0.14), (X1, Y1, F))

# Outer perimeter walls + recessed vestibule box
front_holes = [(W1[0], W1[1], SILL, HEAD), (W2[0], W2[1], SILL, HEAD)]
door_holes = [(DOOR_Y0, DOOR_Y1, F, DOOR_TOP), (SIDE_Y0, SIDE_Y1, F + 0.16, DOOR_TOP)]

wall(0, X0, Y0, VEST_Y0, 1)
wall(0, X0, VEST_Y1, Y1, 1, front_holes)
wall(1, VEST_Y0, X0, VEST_X, -1)
wall(1, VEST_Y1, X0, VEST_X, 1)
wall(0, VEST_X, VEST_Y0, VEST_Y1, 1, door_holes)
wall(0, X1, Y0, Y1, -1, stripe=False)
wall(1, Y0, X0, X1, 1)
wall(1, Y1, X0, X1, -1)

solid_wall(0, X0, Y0, VEST_Y0, -1)
solid_wall(0, X0, VEST_Y1, Y1, -1, front_holes)
solid_wall(1, VEST_Y0, X0, VEST_X, 1)
solid_wall(1, VEST_Y1, X0, VEST_X, -1)
solid_wall(0, VEST_X, VEST_Y0, VEST_Y1, -1, door_holes)
solid_wall(0, X1, Y0, Y1, 1)
solid_wall(1, Y0, X0, X1, -1)
solid_wall(1, Y1, X0, X1, 1)
m.make()

# Warm brick feature finish on the east back wall behind the spirits display, deli menu, and beer cooler
sets.wall_finish(p, (X1, 0.0, F), 180, Y1 - Y0, height=H - F - 0.08, z0=0.12, style='brick', colour=(218, 204, 192), seed=8)

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_storefront_window(y0, y1):
    """Dark bronze steel grid storefront window matching sw_wind23."""
    def bar(ay0, ay1, z0, z1, deep=0.04, col=BRONZE):
        frames.mesh.box((GLASS_X - deep, ay0, z0), (GLASS_X + deep, ay1, z1), PAINT, col)

    # Perimeter frame
    bar(y0, y1, SILL, SILL + 0.045)
    bar(y0, y1, HEAD - 0.045, HEAD)
    bar(y0, y0 + 0.045, SILL, HEAD)
    bar(y1 - 0.045, y1, SILL, HEAD)
    # 3 slim vertical mullions + 2 thin horizontal bars matching the painted grid
    for i in range(1, 4):
        ym = y0 + (y1 - y0) * i / 4.0
        bar(ym - 0.02, ym + 0.02, SILL, HEAD, deep=0.028)
    for z_frac in (0.34, 0.68):
        zm = SILL + (HEAD - SILL) * z_frac
        bar(y0, y1, zm - 0.016, zm + 0.016, deep=0.024)
    # Low concrete exterior/interior sill curb (inset cleanly from outer face & bottom to avoid z-fighting)
    frames.mesh.box((-4.90, y0 - 0.02, SILL_RAW + 0.008), (X0 + 0.01, y1 + 0.02, SILL), PAINT, (148, 146, 138), solid=True)
    # Top lintel header closing the gap between window top (1.60) and cut outer wall head (1.633)
    frames.mesh.box((-4.90, y0 - 0.02, HEAD), (X0 + 0.01, y1 + 0.02, HEAD_RAW + 0.025), PAINT, (148, 146, 138), solid=True)
    # Side jamb linings spanning from outer cut face (-4.90) to inner wall (X0)
    frames.mesh.box((-4.90, y0 - 0.02, SILL), (X0 + 0.01, y0 + 0.02, HEAD), PAINT, BRONZE, solid=True)
    frames.mesh.box((-4.90, y1 - 0.02, SILL), (X0 + 0.01, y1 + 0.02, HEAD), PAINT, BRONZE, solid=True)
    # Clear glass pane
    q = [(GLASS_X, y0, SILL), (GLASS_X, y1, SILL), (GLASS_X, y1, HEAD), (GLASS_X, y0, HEAD)]
    glass.mesh.face(q, (1, 0, 0), 'a51_glass', (218, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((GLASS_X - 0.02, y0, SILL), (GLASS_X + 0.02, y1, HEAD))


build_storefront_window(*W1)
build_storefront_window(*W2)

# Small "OPEN 24 HOURS" card centered cleanly inside one mullion pane of W1 (zero bar crossing text!)
_ow, _oh = 0.50, 0.25
_oy = W1[0] + (W1[1] - W1[0]) * 1.5 / 4.0
frames.mesh.box((GLASS_X + 0.08, _oy - _ow / 2, 1.18), (GLASS_X + 0.10, _oy + _ow / 2, 1.18 + _oh), PAINT, TEAL,
                faces={'x': dict(texture='bs_open24', colour=(255, 255, 255), fit=True),
                       'X': dict(texture='bs_open24', colour=(255, 255, 255), fit=True)})
for sy in (_oy - _ow * 0.34, _oy + _ow * 0.34):
    frames.mesh.rod((GLASS_X + 0.09, sy, 1.18 + _oh), (GLASS_X + 0.09, sy, HEAD - 0.02), 0.006, STEEL, (190, 194, 198), sides=6)

# Entrance aluminum jambs & transom filling the exact gap around shop_narrow door + fixed glass sidelight
DX0, DX1 = -3.88, VEST_X - 0.01
frames.mesh.box((DX0, DOOR_RAW[0] - 0.015, F - 0.01), (DX1, SIDE_Y0, DOOR_RAW[2] + 0.035), PAINT, ALU, solid=True)
frames.mesh.box((DX0, SIDE_Y1, F - 0.01), (DX1, DOOR_Y0, DOOR_RAW[2] + 0.035), PAINT, ALU, solid=True)     # center mullion
frames.mesh.box((DX0, DOOR_Y1, F - 0.01), (DX1, DOOR_RAW[1] + 0.015, DOOR_RAW[2] + 0.035), PAINT, ALU, solid=True)
frames.mesh.box((DX0, DOOR_RAW[0] - 0.015, DOOR_TOP), (DX1, DOOR_RAW[1] + 0.015, DOOR_RAW[2] + 0.035), PAINT, ALU, solid=True)  # transom header
# Sidelight bottom kickplate + matching horizontal mid-rail (matches sw_door16 twin-door aesthetic)
frames.mesh.box((DX0, SIDE_Y0, F - 0.01), (DX1, SIDE_Y1, F + 0.16), PAINT, ALU, solid=True)
frames.mesh.box((-3.79, SIDE_Y0, F + 0.98), (-3.72, SIDE_Y1, F + 1.03), PAINT, ALU, solid=True)
glass.mesh.face([(-3.76, SIDE_Y0, F + 0.16), (-3.76, SIDE_Y1, F + 0.16),
                 (-3.76, SIDE_Y1, DOOR_TOP), (-3.76, SIDE_Y0, DOOR_TOP)],
                (1, 0, 0), 'a51_glass', (218, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((-3.78, SIDE_Y0, F + 0.16), (-3.74, SIDE_Y1, DOOR_TOP))

# Center concrete pillar face between W1 and W2 (fills cut gap cleanly without poking past inner face)
frames.mesh.box((-4.90, W1[1] - 0.01, SILL_RAW + 0.008), (X0 - 0.005, W2[0] + 0.01, HEAD_RAW + 0.025), PAINT, (148, 146, 138), solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

front_door = p.door('shop_narrow', (-3.76, DOOR_HINGE_Y, F), 270)

# ---------------------------------------------------------------------------------------------------- cut ce_photoblock
parts = []
vis_holes = [
    ((-3.86, DOOR_RAW[0], F - 0.005), (VEST_X + 0.01, DOOR_RAW[1], DOOR_RAW[2] + 0.005)),
    ((-4.95, W1[0], SILL_RAW - 0.005), (X0 + 0.01, W2[1], HEAD_RAW + 0.005)),
]
col_holes = [
    ((-3.90, DOOR_RAW[0], F - 0.01), (VEST_X + 0.02, DOOR_RAW[1], DOOR_RAW[2] + 0.01)),
    ((-4.98, W1[0], SILL_RAW - 0.01), (X0 + 0.02, W2[1], HEAD_RAW + 0.01)),
]
# Cut L-shaped interior shell cleanly without touching outer walls, roof, or vestibule landing slab
ROOMS = [
    ((X0 - 0.02, Y0 - 0.02, F - 0.002), (X1 + 0.02, VEST_Y0 + 0.01, H + 0.04)),
    ((X0 - 0.02, VEST_Y1 - 0.01, F - 0.002), (X1 + 0.02, Y1 + 0.02, H + 0.04)),
    ((VEST_X - 0.02, VEST_Y0 - 0.02, F - 0.002), (X1 + 0.02, VEST_Y1 + 0.02, H + 0.04)),
]
# Also remove just the visual top face of the vestibule landing inside the door threshold so our floor strip never z-fights
vis_floor_patch = ((-3.84, DOOR_RAW[0], F - 0.012), (VEST_X + 0.01, DOOR_RAW[1], F + 0.005))
for q in B.parts:
    for low, high in ROOMS + vis_holes + [vis_floor_patch]:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Return jambs for window & door openings matching outer concrete/stucco
parts.append(cut.frame((-4.93, W1[0], SILL_RAW), (X0, W2[1], HEAD_RAW), 0, 'studiowall4_law', uv=0.25))
parts.append(cut.frame((-3.828, DOOR_RAW[0], F - 0.06), (VEST_X, DOOR_RAW[1], DOOR_RAW[2]), 0, 'studiowall4_law', uv=0.25))

solid = B.collision
for low, high in ROOMS + col_holes:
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


def bottle(mesh, cx, cy, z, r=0.036, h=0.25, col=(56, 108, 62), cap=(192, 162, 84)):
    mesh.rod((cx, cy, z), (cx, cy, z + h * 0.72), r, PAINT, col, sides=4, caps=True)
    mesh.rod((cx, cy, z + h * 0.72), (cx, cy, z + h), r * 0.48, PAINT, cap, sides=4, caps=True)


def sandwich(mesh, cx, cy, z, length=0.24, width=0.095, height=0.068):
    mesh.box((cx - length / 2, cy - width / 2, z), (cx + length / 2, cy + width / 2, z + height * 0.42), PAINT, (214, 174, 114), skip='z')
    mesh.box((cx - length * 0.46, cy - width * 0.46, z + height * 0.42), (cx + length * 0.46, cy + width * 0.46, z + height * 0.60), PAINT, (162, 72, 68), skip='z')
    mesh.box((cx - length / 2, cy - width / 2, z + height * 0.60), (cx + length / 2, cy + width / 2, z + height), PAINT, (224, 186, 126), skip='z')


# ---------------------------------------------------------------------------------------------------- main checkout & deli counter
# Counter runs N-S along x = 0.10 (customer front) to 0.88 (clerk edge), y = -3.96 to -0.60 (3.36 m long)
# Clear 2.24 m floor south to the vending machines!
# Facing 180 -> Set local -y is WEST (customer), +y is EAST (clerk), +x is SOUTH, -x is NORTH.
CTR_X, CTR_Y = 0.49, -2.28
cs = sets.Set(p, 'deli counter', (CTR_X, CTR_Y, F), 180, 10)
cm = cs.mesh
cm.box((-1.68, -0.37, 0.0), (1.68, 0.37, 0.88), WALNUT_T, (218, 200, 180))
cm.box((-1.68, -0.385, 0.0), (1.68, -0.365, 0.11), PAINT, TEAL)
for u in (-1.30, -0.62, 0.06, 0.74, 1.38):
    cm.box((u - 0.29, -0.385, 0.17), (u + 0.29, -0.365, 0.79), WALNUT_T, (176, 146, 118))
cm.box((-1.72, -0.41, 0.88), (1.72, 0.41, 0.93), PAINT, (228, 224, 210))

# Glass-fronted deli display case on NORTH half (local x = -1.62..-0.02 -> building y = -0.66..-2.26)
DC0, DC1 = -1.62, -0.02
cm.box((DC0, -0.37, 0.93), (DC0 + 0.04, 0.34, 1.38), PAINT, WALNUT)
cm.box((DC1 - 0.04, -0.37, 0.93), (DC1, 0.34, 1.38), PAINT, WALNUT)
cm.box((DC0, -0.37, 1.345), (DC1, 0.24, 1.385), WALNUT_T, (210, 188, 162))
for sz in (0.945, 1.14):
    cm.box((DC0 + 0.04, -0.32, sz), (DC1 - 0.04, 0.26, sz + 0.015), STEEL, (196, 200, 204))
# Lower tray: wrapped subs + potato salad & coleslaw bowls
for sx in (-1.32, -0.98, -0.64):
    sandwich(cm, sx, -0.06, 0.96)
for bx, col in ((-0.36, (238, 224, 152)), (-0.15, (214, 228, 188))):
    cm.vessel((bx, -0.04, 0.96), 0.085, 0.08, 0.095, 0.06, (236, 236, 232), col, texture=PAINT, sides=8)
# Upper tray: deli meat & cheese wheels + price cards
for wx, col in ((-1.30, (234, 198, 96)), (-0.92, (186, 86, 78)), (-0.56, (238, 222, 168)), (-0.24, (166, 78, 70))):
    cm.rod((wx, -0.05, 1.155), (wx, -0.05, 1.23), 0.10, PAINT, col, sides=8)
    cm.box((wx - 0.05, -0.22, 1.155), (wx + 0.05, -0.15, 1.182), PAINT, CREAM)

# Checkout items on SOUTH half (local x = 0.05..1.62)
cm.rod((0.20, -0.20, 0.93), (0.20, -0.20, 0.98), 0.048, STEEL, (212, 174, 82), sides=8)   # service bell
for i in range(3):                                                                        # folded brown bags
    cm.box((1.16 + i * 0.02, -0.24, 0.93 + i * 0.022), (1.40 + i * 0.02, 0.04, 0.95 + i * 0.022), PAINT, (196, 158, 108))
# Small impulse sweets tray near customer edge
cm.box((0.88, -0.34, 0.93), (1.12, -0.14, 0.96), PAINT, TEAL)
for kx, col in ((0.93, RUST), (0.99, (226, 186, 62)), (1.05, SLATE)):
    cm.box((kx - 0.02, -0.31, 0.96), (kx + 0.02, -0.18, 0.99), PAINT, col)
# Our one dry small-town sign placed cleanly left of the till base
cm.box((0.06, -0.34, 0.93), (0.44, -0.315, 1.15), PAINT, INK,
       faces={'y': dict(texture='bs_credit', colour=(255, 255, 255), fit=True)})

cs.mesh.solid((-1.70, -0.40, 0.0), (1.70, 0.40, 0.93))
cs.mesh.solid((DC0, -0.37, 0.93), (DC1, 0.24, 1.385))
cs.occupies((-1.70, -0.40, 0.0), (1.70, 0.40, 1.40))
cs.mesh.make()

# Vertical clear glass on deli display case
cglass = sets.Set(p, 'deli glass', (CTR_X, CTR_Y, F), 180, 11)
cglass.mesh.face([(DC0 + 0.04, -0.37, 0.93), (DC1 - 0.04, -0.37, 0.93),
                  (DC1 - 0.04, -0.37, 1.345), (DC0 + 0.04, -0.37, 1.345)],
                 (0, -1, 0), 'a51_glass', (220, 232, 236), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
cglass.mesh.make(glass=True)

# Compact 1980s/90s retro till (facing 0 puts keys toward +x east / clerk)
sets.till(p, (CTR_X + 0.05, CTR_Y - 0.62, F + 0.93), 0, kind='retro', seed=12)

# ---------------------------------------------------------------------------------------------------- back-wall liquor display (east wall behind counter)
# Facing 180 -> x = X1 (3.45), y = -4.05..-0.65 (3.40 m wide, clear of fridge at -5.65!)
liq = sets.Set(p, 'liquor wall', (X1, -2.35, F), 180, 20)
lm = liq.mesh
lm.box((-1.70, -0.04, 0.0), (1.70, 0.0, 2.16), WALNUT_T, (148, 118, 92))
lm.box((-1.70, -0.40, 0.0), (1.70, -0.04, 0.86), WALNUT_T, (192, 166, 138))    # lower stock cabinet
lm.box((-1.72, -0.44, 0.86), (1.72, -0.04, 0.91), PAINT, (218, 212, 198))
# Upper shelves at z = 1.24, 1.56, 1.88 + canopy at 2.14
for sz in (1.24, 1.56, 1.88, 2.14):
    lm.box((-1.70, -0.34, sz), (1.70, -0.04, sz + 0.035), WALNUT_T, (206, 178, 148))
for ex in (-1.70, -0.85, 0.0, 0.85, 1.66):
    lm.box((ex, -0.36, 0.91), (ex + 0.04, -0.04, 2.16), PAINT, WALNUT)
lm.box((-1.72, -0.38, 2.16), (1.72, -0.04, 2.28), PAINT, WALNUT)               # dark walnut top cap (clean from above!)
# Bottom shelf: neat liquor case boxes (low tri count, authentic!)
b_cols = [(164, 98, 42), (62, 108, 62), (206, 184, 116), (112, 46, 56), (82, 128, 148), (222, 224, 220)]
for bay in range(4):
    bx0 = -1.62 + bay * 0.85
    for j in range(3):
        cx = bx0 + 0.14 + j * 0.25
        lu0 = ((bay + j) % 4) * 0.25
        lm.box((cx - 0.10, -0.30, 0.91), (cx + 0.10, -0.10, 1.15), PAINT, b_cols[(bay + j) % len(b_cols)], skip='Yz',
               faces={'y': dict(texture=LIQ_T, colour=(255, 255, 255), uv=[(lu0 + 0.02, 0.92), (lu0 + 0.23, 0.92), (lu0 + 0.23, 0.08), (lu0 + 0.02, 0.08)])})
# Upper 3 shelves: crisp diamond-section non-brand bottles (low tri count, crisp labels!)
for row_i, sz in enumerate((1.275, 1.595, 1.915)):
    for bay in range(4):
        bx0 = -1.60 + bay * 0.85
        for j in range(5):
            bx = bx0 + 0.08 + j * 0.15
            col = b_cols[(bay + j + row_i) % len(b_cols)]
            bh = 0.23 + (j % 3) * 0.022
            bottle(lm, bx, -0.22, sz, r=0.036, h=bh, col=col)
            lu0 = ((bay + row_i) % 4) * 0.25
            lm.face([(bx - 0.028, -0.260, sz + 0.055), (bx + 0.028, -0.260, sz + 0.055),
                     (bx + 0.028, -0.260, sz + 0.14), (bx - 0.028, -0.260, sz + 0.14)],
                    (0, -1, 0), LIQ_T, uv=[(lu0 + 0.02, 0.92), (lu0 + 0.23, 0.92), (lu0 + 0.23, 0.08), (lu0 + 0.02, 0.08)])
lm.solid((-1.72, -0.44, 0.0), (1.72, 0.0, 2.28))
liq.occupies((-1.72, -0.44, 0.0), (1.72, 0.0, 2.30))
lm.make()


# Upright deli prep fridge in south-east corner (cleanly separated from liquor wall)
prop(2147, X1 - 0.44, -5.62, 180)
# Single wooden crate tucked neatly in south-west vestibule recess beside the potted plant
prop(1355, -4.22, -4.92, 0)

# ---------------------------------------------------------------------------------------------------- illuminated walk-in beer & drinks cooler (east wall, north half)
# Runs y = +0.55..+5.75 (5.20 m wide, 6 glass reach-in doors!) along x = X1 (3.45)
clr = sets.Set(p, 'beer cooler', (X1, 3.15, F), 180, 30)
clm = clr.mesh
# Softer cool interior backing so saturated 6-packs pop crisply through the glass
clm.box((-2.60, -0.05, 0.08), (2.60, 0.0, 2.14), PAINT, (186, 208, 222), light=1.10)
clm.box((-2.62, -0.68, 0.0), (2.62, 0.0, 0.14), PAINT, (58, 62, 66))        # dark steel toe-kick
clm.box((-2.62, -0.68, 2.08), (2.62, 0.0, 2.28), PAINT, SLATE)             # top fascia echoing sign
for ex in (-2.62, 2.54):
    clm.box((ex, -0.68, 0.0), (ex + 0.08, 0.0, 2.28), PAINT, (72, 76, 82))
# Interior chrome wire shelves & dark tray strips + crisp saturated 6-pack cases (ultra-clean, low tri count!)
for sz in (0.48, 0.88, 1.28, 1.68):
    clm.box((-2.54, -0.60, sz), (2.54, -0.06, sz + 0.025), STEEL, (162, 168, 176))
can_cols = [(34, 128, 62), (182, 42, 42), (38, 92, 168), (218, 154, 34), (198, 96, 32), (196, 202, 210)]
for bay in range(6):
    bx0 = -2.54 + bay * (5.08 / 6.0)
    for si, sz in enumerate((0.15, 0.505, 0.905, 1.305, 1.705)):
        col = can_cols[(bay + si) % len(can_cols)]
        for k in range(3):
            cx = bx0 + 0.16 + k * 0.26
            clm.box((cx - 0.10, -0.48, sz), (cx + 0.10, -0.22, sz + 0.18), PAINT, col, skip='Yz')
            clm.box((cx - 0.105, -0.49, sz), (cx + 0.105, -0.22, sz + 0.035), PAINT, (44, 46, 50), skip='Yz')  # dark tray rim
            clm.box((cx - 0.09, -0.46, sz + 0.18), (cx + 0.09, -0.24, sz + 0.21), PAINT, (230, 232, 234), skip='Yz')  # crisp label top
# Slim dark aluminum door frames & vertical chrome handles (6 doors)
for i in range(7):
    dx = -2.54 + i * (5.08 / 6.0)
    clm.box((dx - 0.028, -0.70, 0.14), (dx + 0.028, -0.65, 2.08), STEEL, (68, 72, 78))
for bay in range(6):
    dx_h = -2.54 + (bay + 0.86) * (5.08 / 6.0)
    clm.box((dx_h - 0.015, -0.74, 0.92), (dx_h + 0.015, -0.70, 1.36), STEEL, (218, 222, 226))
clm.solid((-2.62, -0.70, 0.0), (2.62, 0.0, 2.28))
clr.occupies((-2.62, -0.70, 0.0), (2.62, 0.0, 2.30))
clm.make()


# Glass fronts on the 6 cooler doors
clg = sets.Set(p, 'cooler glass', (X1, 3.15, F), 180, 31)
clg.mesh.face([(-2.54, -0.68, 0.14), (2.54, -0.68, 0.14), (2.54, -0.68, 2.08), (-2.54, -0.68, 2.08)],
              (0, -1, 0), 'a51_glass', (212, 232, 244), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
clg.mesh.make(glass=True)

# ---------------------------------------------------------------------------------------------------- gondolas & grocery shelving
# Two low double-sided gondolas running E-W (perpendicular to front windows -> clear sightline to coolers!)
sets.shelves(p, (-0.85, 1.30, F), 270, units=3, levels=3, height=1.46, double=True,
             goods=('soup', 'preserves', 'bread'), frame=WALNUT_T, colour=(196, 174, 152), seed=41)
sets.shelves(p, (-0.85, 3.85, F), 270, units=3, levels=3, height=1.46, double=True,
             goods=('paper', 'cleaning', 'sweets'), frame=WALNUT_T, colour=(196, 174, 152), seed=42)
# Tall wall shelf along north wall (y = 6.20, facing south)
sets.shelves(p, (-0.30, Y1, F), 270, units=5, levels=4, height=2.02,
             goods=('soup', 'preserves', 'cleaning', 'paper', 'sweets'), frame=STEEL, colour=(118, 128, 136), seed=43)

# ---------------------------------------------------------------------------------------------------- south wall: 24-hr coffee nook & vending machines
# Coffee & microwave station: x = -2.90..-0.90, y = -6.20, facing +y (90)
cof = sets.Set(p, 'coffee station', (-1.90, Y0, F), 90, 50)
cfm = cof.mesh
cfm.box((-0.98, -0.62, 0.0), (0.98, -0.02, 0.88), WALNUT_T, (194, 166, 138))
cfm.box((-0.98, -0.64, 0.0), (0.98, -0.61, 0.10), PAINT, TEAL)
cfm.box((-1.00, -0.66, 0.88), (1.00, -0.02, 0.92), PAINT, (226, 222, 208))
cfm.box((-1.00, -0.06, 0.92), (1.00, -0.02, 1.06), PAINT, (226, 222, 208))
# 1992 beige microwave on left
cfm.box((-0.86, -0.46, 0.92), (-0.34, -0.10, 1.24), PAINT, (226, 218, 198))
cfm.box((-0.82, -0.47, 0.96), (-0.48, -0.455, 1.20), PAINT, (46, 48, 52))
cfm.box((-0.44, -0.47, 0.96), (-0.37, -0.455, 1.20), PAINT, (156, 152, 142))
# Napkin dispenser + sugar/creamer caddy
cfm.box((0.02, -0.34, 0.92), (0.16, -0.22, 1.06), STEEL, (198, 202, 206))
cfm.box((0.24, -0.42, 0.92), (0.48, -0.18, 0.98), PAINT, WALNUT)
cfm.solid((-1.00, -0.66, 0.0), (1.00, 0.0, 1.24))
cof.occupies((-1.00, -0.66, 0.0), (1.00, 0.0, 1.40))
cfm.make()

prop(2500, -1.25, Y0 + 0.30, 90, z=F + 0.92, collide=False)   # commercial coffee brewer
for k in range(3):
    sets.cup(p, (-1.92 + k * 0.11, Y0 + 0.42, F + 0.92), 90, (242, 236, 222), seed=51 + k)

# Sprunk & Snacks vending machines along south wall (x = 0.80, y = -6.20, facing 90)
sets.drinks_machine(p, (0.80, Y0, F), 90, kinds=('sprunk', 'snacks'), waste_bin=True, seed=55)

# ---------------------------------------------------------------------------------------------------- north-west corner: ice chest & newspaper rack (clear of W2!)
# Party ice chest freezer (x = -3.80, y = 5.75)
ice = sets.Set(p, 'ice chest', (-3.75, Y1, F), 270, 60)
icm = ice.mesh
icm.box((-0.66, -0.72, 0.0), (0.66, -0.02, 0.86), PAINT, (230, 236, 240))
icm.box((-0.68, -0.74, 0.0), (0.68, -0.71, 0.08), STEEL, (112, 118, 124))
icm.box((-0.68, -0.74, 0.86), (0.68, -0.02, 0.92), STEEL, (186, 194, 202))
icm.box((-0.44, -0.74, 0.28), (0.44, -0.72, 0.72), PAINT, (62, 116, 152),
        faces={'y': dict(texture='bs_ice', colour=(255, 255, 255), fit=True)})
icm.solid((-0.68, -0.74, 0.0), (0.68, 0.0, 0.92))
ice.occupies((-0.68, -0.74, 0.0), (0.68, 0.0, 1.00))
icm.make()


# Newspaper & magazine stand beside solid front wall north of Window 2 (x = -4.68, y = 5.05, facing 0)
nr = sets.Set(p, 'newspaper rack', (X0, 5.05, F), 0, 61)
nrm = nr.mesh
nrm.box((-0.40, -0.34, 0.0), (0.40, -0.04, 0.92), PAINT, WALNUT)
for sz in (0.14, 0.44, 0.74):
    nrm.box((-0.36, -0.36, sz), (0.36, -0.10, sz + 0.22), NEWS_T, (255, 255, 255), fit=True)
nrm.solid((-0.40, -0.36, 0.0), (0.40, 0.0, 0.92))
nr.occupies((-0.40, -0.36, 0.0), (0.40, 0.0, 1.00))
nrm.make()


# ---------------------------------------------------------------------------------------------------- sunny window-side deli cafe table
# Small real-size round table (r=0.40 m, h=0.74 m) tucked neatly inside front window bay at x = -3.35, y = 0.00
TABLE = (-3.35, 0.00)
tb = sets.Set(p, 'deli table', (*TABLE, F), 270, 65)
tbm = tb.mesh
tbm.rod((0.0, 0.0, 0.705), (0.0, 0.0, 0.745), 0.40, WALNUT_T, (226, 206, 182), sides=12)
tbm.rod((0.0, 0.0, 0.03), (0.0, 0.0, 0.705), 0.042, STEEL, (52, 54, 58), sides=8)
tbm.box((-0.26, -0.04, 0.0), (0.26, 0.04, 0.035), STEEL, (52, 54, 58))
tbm.box((-0.04, -0.26, 0.0), (0.04, 0.26, 0.035), STEEL, (52, 54, 58))
# Plate with sub & napkin holder
tbm.rod((-0.10, 0.14, 0.745), (-0.10, 0.14, 0.758), 0.105, PAINT, (242, 238, 228), sides=10)
sandwich(tbm, -0.10, 0.14, 0.758, length=0.18, width=0.075, height=0.055)
tbm.box((0.12, -0.06, 0.745), (0.22, 0.04, 0.84), STEEL, (198, 202, 206))
tbm.solid((-0.40, -0.40, 0.0), (0.40, 0.40, 0.745))
tb.occupies((-0.40, -0.40, 0.0), (0.40, 0.40, 0.90))
tbm.make()

sets.cup(p, (TABLE[0] + 0.08, TABLE[1] + 0.20, F + 0.745), 0, (238, 234, 222), seed=66)
# Two chairs (1720 front is -y) facing each other toward table center, 0.70 m out
prop(1720, TABLE[0], TABLE[1] + 0.70, 270)
prop(1720, TABLE[0], TABLE[1] - 0.70, 90)

# Small decorative potted plant in quiet south-front corner next to vestibule (clear of door swing!)
prop(2253, -4.32, -5.80, 0)

# ---------------------------------------------------------------------------------------------------- signs, clock, notice board, picture, mat
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 70)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(X1 - 0.012, -2.35, 2.02, 180, 'bs_liquor', 1.85, 0.34, 'liquor_hdr')
hang(X1 - 0.012, 3.15, 2.02, 180, 'bs_beer', 2.45, 0.34, 'beer_hdr')
hang(X1 - 0.012, -5.30, 1.82, 180, MENU_T, 1.48, 0.74, 'deli_menu')
hang(-1.90, Y0 + 0.005, 1.62, 90, 'bs_coffee', 1.18, 0.30, 'coffee_hdr')
hang(X0 + 0.005, -5.32, 1.18, 0, 'bs_notice', 0.48, 0.48, 'notice', tilt=-1.5)
hang(X1 - 0.012, 0.05, 1.85, 180, CLOCK_T, 0.48, 0.48, 'clock')
sets.picture(p, (X0, 5.10, F), 0, image=pictures.state_map((600, -400), (2000, 800), (512, 384)),
             width=0.98, height=0.72, z=1.68, mount=0.03, frame=WALNUT)

# Entrance doormat inside the shop floor past door swing edge
mats = sets.Set(p, 'doormat', (0, 0, 0), 270, 75)
mats.mesh.face([(-3.60, -3.38, F + 0.005), (-2.68, -3.38, F + 0.005),
                (-2.68, -2.26, F + 0.005), (-3.60, -2.26, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Twin bare fluorescent tube fixtures (authentic 1992 24-hour liquor & deli ceiling)
sets.ceiling_lamps(p, (-2.30, -3.10, F), 270, H - F, rows=1, columns=1, spacing=(2.4, 2.4), style='tube', colour=(250, 244, 224))
sets.ceiling_lamps(p, (-0.50, 2.55, F), 270, H - F, rows=2, columns=2, spacing=(3.8, 3.0), style='tube', colour=(242, 248, 246))
sets.ceiling_lamps(p, (1.85, -2.55, F), 270, H - F, rows=1, columns=2, spacing=(2.4, 2.4), style='tube', colour=(250, 242, 218))

# ---------------------------------------------------------------------------------------------------- people (3 locals)
SIDEWALK_Z = -0.766
CLERK = (1.72, -2.80)
PAY = (-0.55, -2.95)
NODES = [
    (-5.55, -2.80, SIDEWALK_Z),  # 1 outside sidewalk right in front of entrance door
    (-2.85, -2.80, F),           # 2 just inside entrance past door swing
    (-1.45, -2.80, F),           # 3 lobby center
    (-0.55, -2.95, F),           # 4 at checkout till
    (-1.45, -0.05, F),           # 5 open center cross-aisle south of Gondola A
    (1.65, -0.05, F),            # 6 open cross-aisle east of Gondola A
    (1.65, 2.58, F),             # 7 in front of glowing beer cooler
    (-0.85, 2.58, F),            # 8 aisle between Gondola A & B
    (-1.65, -4.75, F),           # 9 coffee station area
]
LINKS = '1-2,2-3,3-4,3-5,5-6,6-7,7-8,3-9'
EXITS = [(-5.45, -14.0, SIDEWALK_Z), (-6.35, 11.5, SIDEWALK_Z)]
SPOTS = [(4, 0), (7, 0), (9, 270), (8, 270)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y, z=F):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.PhotoBlockMontgomery]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.PhotoBlockMontgomery]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=22,48
Clerk=185, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (box, ANGLE % 360, node(-0.5, -0.2), *local(*CLERK, F + 1.0), turn(180), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(0))

CROWD = [
    (158, (TABLE[0], TABLE[1] + 0.70 - 0.48), 180, 'PED, SEAT_idle'),
    (223, (2.05, 3.85), 0, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.PhotoBlockMontgomery]\nRadius=45\nCenter=%s\n' % node(-0.5, -0.2) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-6.5, -2.80, -0.3)
p.opening((-3.84, DOOR_Y0, F), (VEST_X, DOOR_Y1, DOOR_TOP), axis=0)
p.opening((-3.84, SIDE_Y0, F + 0.16), (VEST_X, SIDE_Y1, DOOR_TOP), axis=0)
p.opening((-4.93, W1[0], SILL), (X0, W1[1], HEAD), axis=0)
p.opening((-4.93, W2[0], SILL), (X0, W2[1], HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (-2.65, -2.80),
    'checkout': PAY,
    'deli case': (-0.55, -1.70),
    'behind counter': CLERK,
    'liquor wall': (2.25, -2.55),
    'beer cooler': (1.95, 3.10),
    'aisle 1': (-0.85, 2.58),
    'north aisle': (-0.85, 5.10),
    'coffee station': (-1.90, -4.95),
    'vending machines': (0.80, -4.95),
    'deli table': (-2.45, 0.00),
    'newspaper rack': (-3.65, 5.05),
    'ice chest': (-3.65, 4.70),
}.items()}

EYES = [local(*q) for q in (
    (-2.65, -2.80, F + 1.65), (-1.45, -2.80, F + 1.65), (-0.55, -3.28, F + 1.65), (-0.55, -1.65, F + 1.65),
    (1.68, -3.10, F + 1.65), (1.95, 3.10, F + 1.65), (-0.85, 2.58, F + 1.65), (-0.85, 5.10, F + 1.65),
    (-1.90, -4.95, F + 1.65), (0.80, -4.95, F + 1.65), (-3.25, 1.40, F + 1.65), (-3.25, 3.80, F + 1.65),
    (-2.65, 0.00, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-18.5, -1.0, 2.0), (-4.0, 0.5, 1.4), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-0.6, 0.0, 18.0), (-0.6, 0.02, 0.0), (1280, 800), 50, cut=B.position[2] + 2.2)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-3.20, -2.80, F + 1.68), (1.50, -1.80, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-3.20, 4.95, F + 1.68), (1.50, 0.20, F + 1.10), (1280, 800), 82)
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
