"""Blue Cafe in Fort Carson: the mid-century Googie cafe in des_bluecafe01 at (-186, 1218).

The building's own rooftop sign announces "AMERICAN & CHINESE DAILY SPECIALS | CAFE | BREAKFAST, LUNCH & DINNER,
STEAK & SEA FOOD". Inside: a plain worn 1992 small-town desert cafe with checkerboard linoleum, warm wood-panelled
dado walls, dusty blue trim matching the exterior fascia, a sloped acoustic-tile ceiling following the roof pitch,
a 5.2 m Formica counter with seven chrome diner stools, four dusty-blue booths along the panoramic parking-lot
windows, two corner cafe tables, a vintage jukebox, hand-lettered American & Chinese menu boards, and a full
commercial kitchen visible through a wide pass-through hatch and open doorway.

Both street doors (front aluminium-glass entrance and rear annex alley service door), the long east window bank,
and the front slanted window are real and cut cleanly to match the outside of des_bluecafe01.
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

p = Place('CafeCarson', 'des_bluecafe01', (-196, 1217), 102780, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of des_bluecafe01 (rotated -90 deg in world: local +x -> world south/street, local +y -> world east/parking lot).
# Highest ground face (s_bit_03) anywhere under the cafe footprint is z = -1.8203.
# Des_bluecafe01 window/door sills reach -1.77, so F = -1.72 clears them by 5 cm and ground by 10 cm.
F = -1.72                            # 10 cm above ground; 13 cm step at front door, 10 cm at alley door

# Main dining room inner walls:
X0, X1 = -8.32, 5.38                 # north back wall to south front wall (13.70 m long)
Y0, Y1 = -2.14, 3.72                 # west kitchen-partition wall to east window wall (5.86 m wide)

# Projecting annex (vestibule entry + kitchen):
KX0, KX1 = -0.32, 5.15               # kitchen north outer wall to south partition separating front entry hall
KY0 = -5.26                          # kitchen west outer wall
VX0, VX1 = 5.15, 6.42                # front vestibule entry corridor (open to dining room for y in [Y0, -0.38])
H_ANNEX = 0.30                       # flat annex ceiling (2.02 m high, safely below fascia soffit 0.305..0.477)


def ceil_z(y):
    """Sloping dining-room ceiling safely inside the roof soffit (0.266 at y=3.875 to 1.758 at y=-2.266)."""
    return 0.24 + (3.875 - y) * 0.240


# Exact exterior door and window openings measured from des_bluecafe01:
# Front glass door (des_door2 at x=6.578, y=-1.688..-0.688, z=-1.922..+0.172)
FRONT_DOOR_RAW = (-1.688, -0.688, 0.172)
FRONT_DOOR_C = -1.188
FRONT_DOOR_Y = (FRONT_DOOR_C - 0.475, FRONT_DOOR_C + 0.475)   # 0.95 m wide for shop_narrow
FRONT_DOOR_OPEN = (FRONT_DOOR_Y[0] + 0.03, FRONT_DOOR_Y[1] - 0.03)  # 3 cm overlap behind leaf
FRONT_DOOR_TOP = F + 2.10                                     # +0.38 m (6 cm below annex fascia bottom 0.439)
FRONT_DOOR_OPEN_TOP = FRONT_DOOR_TOP - 0.03                   # 3 cm overlap under leaf top

# Rear alley door (alleydoor3 at x=-0.469, y=-4.750..-3.750, z=-1.922..+0.172)
ALLEY_DOOR_RAW = (-4.750, -3.750, 0.172)
ALLEY_DOOR_C = -4.250
ALLEY_DOOR_Y = (ALLEY_DOOR_C - 0.475, ALLEY_DOOR_C + 0.475)   # 0.95 m wide for panel_low
ALLEY_DOOR_OPEN = (ALLEY_DOOR_Y[0] + 0.03, ALLEY_DOOR_Y[1] - 0.03)  # 3 cm overlap behind leaf
ALLEY_DOOR_TOP = F + 1.92                                     # +0.20 m (14.5 cm below fascia bottom 0.345)
ALLEY_DOOR_OPEN_TOP = ALLEY_DOOR_TOP - 0.03                   # 3 cm overlap under leaf top

# Kitchen doorway & pass-through hatch on partition wall y = Y0 (-2.14):
KDOOR_X = (-0.12, 0.88)              # 1.00 m wide open doorway behind the counter
KDOOR_TOP = F + 1.92                 # +0.20 m (clears annex ceiling +0.30)
HATCH_X = (1.18, 3.68)               # 2.50 m wide serving hatch facing the counter
HATCH_BOT, HATCH_TOP = F + 0.96, F + 1.84

# East panoramic window bank (des_dinerwall at y=3.875, x=-8.477..5.211, z=-1.922..+0.266)
EWIN_X = (-7.90, 4.90)
EWIN_BOT, EWIN_TOP = -1.14, 0.18     # keeps solid concrete dado below & fascia header above

# South front slanted Googie window (des_dinerwall at x=5.523, y=-0.25..2.93, z=-1.023..+0.430)
FWIN_Y = (-0.22, 2.40)
FWIN_BOT, FWIN_TOP = -0.94, 0.30

# ---------------------------------------------------------------------------------------------------- textures
# Genuine Rockstar San Andreas diner textures
FLOOR_DINER = p.texture('dinerfloor01_128', like=('mp_diner1', 'dinerfloor01_128'))
WOOD_DADO = p.texture('mp_diner_woodwall', like=('mp_diner2', 'mp_diner_woodwall'))
COUNT_TOP = p.texture('mp_diner_counttop', like=('mp_diner2', 'mp_diner_counttop'))
CEIL_T = p.texture('gun_ceiling1128', like=('mp_diner1', 'gun_ceiling1128'))
KITCH_TILE = p.texture('tile_test3', like=('genintintfastd', 'tile_test3'))
COND_KETCH = p.texture('cc_ketchup', like=('genintintfastd', 'ketchup'))
COND_MUST = p.texture('cc_mustard', like=('genintintfastd', 'mustard'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# Warm worn cream plaster paint (for upper walls and trim base)
_rng = np.random.RandomState(42)
_paint = np.clip(_rng.normal(232, 4, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)
PAINT = p.texture('cc_paint', Image.fromarray(_paint), plain=True)

# Subtle ribbed vinyl texture for dusty-blue diner booths
_v_arr = np.full((64, 64, 3), 232.0)
for row in range(0, 64, 16):
    _v_arr[row:row + 2, :] -= 38
    _v_arr[row + 2:row + 5, :] += 14
_v_arr = np.clip(_v_arr + _rng.normal(0, 3, (64, 64, 1)), 0, 255).astype(np.uint8)
VINYL = p.texture('cc_vinyl', Image.fromarray(_v_arr), plain=True)

# Ribbed dark welcome mat
_mat = Image.new('RGB', (64, 64), (58, 52, 46))
_dm = ImageDraw.Draw(_mat)
for i in range(2, 64, 8):
    _dm.rectangle((0, i, 63, i + 3), fill=(36, 32, 28))
MAT_T = p.texture('cc_mat', _mat, plain=True)

# Muted desert-cafe palette echoing des_bluecafe01's exterior blue fascia & burgundy sign lettering
CAFE_BLUE = (84, 128, 152)       # faded exterior fascia blue
CAFE_BLUE_DK = (58, 92, 112)
CREAM = (238, 230, 212)
BURGUNDY = (128, 42, 44)         # matches "CAFE" lettering on roof sign
INK = (38, 34, 30)
WOOD_DK = (96, 66, 44)
FRAME_COL = (158, 164, 168)      # brushed aluminium window & door frames
STEEL = sets.STEEL
DARK = sets.DARK


def make_menu(name, title, subtitle, rows, bg=(34, 36, 38), accent=(232, 210, 146), fg=(236, 232, 220), border=CAFE_BLUE):
    img = Image.new('RGB', (512, 256), bg)
    d = ImageDraw.Draw(img)
    d.rectangle((5, 5, 506, 250), outline=border, width=5)
    d.rectangle((12, 12, 499, 243), outline=accent, width=2)
    d.text((256, 32), title, font=font(24, 'georgiab'), fill=accent, anchor='mm')
    d.text((256, 53), subtitle, font=font(13, 'arialbd'), fill=(184, 206, 218), anchor='mm')
    d.line((32, 66, 480, 66), fill=accent, width=2)
    step = 154 // max(1, len(rows))
    for i, (label, price) in enumerate(rows):
        y = 82 + i * step
        d.text((38, y), label, font=font(17, 'arialbd'), fill=fg, anchor='lm')
        d.text((474, y), price, font=font(17, 'arialbd'), fill=accent, anchor='rm')
    d.text((256, 232), 'Fort Carson, Bone County  -  Coffee refills 25c', font=font(12, 'arial'), fill=(178, 184, 188), anchor='mm')
    return p.texture(name, img)


MENU_AM = make_menu(
    'cc_menu_am',
    'AMERICAN & BREAKFAST',
    'Served All Day  -  Steak & Sea Food',
    [
        ('Two Eggs, Bacon & Toast', '$3.25'),
        ('Short Stack Pancakes', '$2.75'),
        ('Carson Burger & Fries', '$3.95'),
        ('Patty Melt on Rye', '$4.15'),
        ('Chicken-Fried Steak', '$6.50'),
        ('Grilled T-Bone Steak', '$8.95'),
        ('Fried Catfish Plate', '$6.25'),
        ('Pie Slice & Coffee', '$2.25'),
    ],
)

MENU_CH = make_menu(
    'cc_menu_ch',
    'CHINESE DAILY SPECIALS',
    'Fresh Wok  -  Dine In or Take Out',
    [
        ('Beef & Broccoli', '$5.75'),
        ('Chicken Chow Mein', '$4.95'),
        ('Sweet & Sour Pork', '$5.50'),
        ('Pork Fried Rice', '$4.25'),
        ('Shrimp Chop Suey', '$5.95'),
        ('Egg Rolls (2)', '$2.10'),
        ('Hot & Sour Soup', '$1.95'),
        ('Daily Combo Plate', '$5.50'),
    ],
    bg=(48, 28, 28),
    accent=(238, 206, 128),
    border=BURGUNDY,
)

# "PLEASE SEAT YOURSELF" door/entry sign
_seat = Image.new('RGB', (256, 256), CREAM)
_ds = ImageDraw.Draw(_seat)
_ds.rectangle((6, 6, 249, 249), outline=CAFE_BLUE_DK, width=6)
_ds.rectangle((14, 14, 241, 241), outline=BURGUNDY, width=2)
_ds.text((128, 54), 'BLUE CAFE', font=font(30, 'georgiab'), fill=BURGUNDY, anchor='mm')
_ds.line((34, 80, 222, 80), fill=CAFE_BLUE_DK, width=3)
_ds.text((128, 118), 'PLEASE SEAT', font=font(24, 'arialbd'), fill=INK, anchor='mm')
_ds.text((128, 148), 'YOURSELF', font=font(24, 'arialbd'), fill=INK, anchor='mm')
_ds.line((54, 178, 202, 178), fill=CAFE_BLUE_DK, width=2)
_ds.text((128, 202), 'Open Daily 6 am - 10 pm', font=font(16, 'arialbd'), fill=CAFE_BLUE_DK, anchor='mm')
_ds.text((128, 224), 'Pay at the counter', font=font(14, 'arial'), fill=INK, anchor='mm')
SEAT_T = p.texture('cc_seat_sign', _seat)

# Wall hours / notice card & 1992 desert calendar
_cal = Image.new('RGB', (256, 256), (238, 234, 222))
_dc = ImageDraw.Draw(_cal)
_dc.rectangle((0, 0, 255, 72), fill=CAFE_BLUE_DK)
_dc.text((128, 28), 'FORT CARSON', font=font(22, 'georgiab'), fill=CREAM, anchor='mm')
_dc.text((128, 54), 'SEPTEMBER 1992', font=font(16, 'arialbd'), fill=(238, 208, 130), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    _dc.text((22 + i * 35, 90), ch, font=font(15, 'arialbd'), fill=BURGUNDY if i == 0 else CAFE_BLUE_DK, anchor='mm')
_dc.line((10, 104, 246, 104), fill=(176, 170, 158), width=2)
day = 1
for r in range(5):
    for c in range(7):
        if r == 0 and c < 2:   # September 1992 started on Tuesday (index 2)
            continue
        if day > 30:
            break
        x, y = 22 + c * 35, 122 + r * 24
        if day == 7:
            _dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=BURGUNDY, width=2)
        _dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
_dc.rectangle((2, 2, 253, 253), outline=WOOD_DK, width=4)
CAL_T = p.texture('cc_calendar', _cal)

# Clean round diner wall clock
_clk = Image.new('RGB', (256, 256), (222, 218, 208))
_dk = ImageDraw.Draw(_clk)
_dk.ellipse((8, 8, 248, 248), fill=CREAM, outline=CAFE_BLUE_DK, width=14)
for h in range(12):
    ang = math.radians(h * 30 - 90)
    r0, r1 = 84, 98
    _dk.line((128 + r0 * math.cos(ang), 128 + r0 * math.sin(ang),
              128 + r1 * math.cos(ang), 128 + r1 * math.sin(ang)), fill=INK, width=5 if h % 3 == 0 else 3)
_dk.line((128, 128, 128 + 56 * math.cos(math.radians(-30)), 128 + 56 * math.sin(math.radians(-30))), fill=INK, width=7)
_dk.line((128, 128, 128 + 78 * math.cos(math.radians(-120)), 128 + 78 * math.sin(math.radians(-120))), fill=INK, width=5)
_dk.ellipse((120, 120, 136, 136), fill=BURGUNDY)
CLOCK_T = p.texture('cc_clock', _clk)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall_band(axis, at, a0, a1, facing, bands, top_fn, holes=()):
    """Draw a wall along axis=0 (x=at, spanning y) or axis=1 (y=at, spanning x), with optional sloped top_fn(u)."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
    for low, high, texture, tile_sz, colour in bands:
        for u0, u1 in zip(cuts, cuts[1:]):
            t0, t1 = top_fn(u0), top_fn(u1)
            if low >= max(t0, t1) - 0.005:
                continue
            gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
            # Clip band top cleanly to the slope
            z = low
            for g0, g1 in gaps + [(10.0, 10.0)]:
                z_cap = min(g0, high)
                if z_cap - z > 0.005:
                    # Top edge of quad may slope between t0 and t1
                    h0 = min(z_cap, t0)
                    h1 = min(z_cap, t1)
                    if h0 > z + 0.005 or h1 > z + 0.005:
                        m.face([pt(u0, z), pt(u1, z), pt(u1, max(z, h1)), pt(u0, max(z, h0))],
                               normal, texture, colour, tile_sz)
                z = max(z, g1)


def wall_trim(axis, at, a0, a1, facing, z0, z1, col, thick, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
            v0, v1 = sorted((at, at + thick * facing))
            low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
            m.box(low, high, PAINT, col)


def solid_wall(axis, at, a0, a1, out, top_fn, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        t_min = min(top_fn(u0), top_fn(u1))
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(t_min, t_min)]:
            z1 = min(g0, t_min)
            if z1 - z > 0.005:
                w0, w1 = sorted((at, at + 0.12 * out))
                low, high = ((w0, u0, z), (w1, u1, z1)) if axis == 0 else ((u0, w0, z), (u1, w1, z1))
                m.solid(low, high)
            z = max(z, g1)


# Dining room floor & front vestibule entry floor
flat(X0, Y0, X1, Y1, F, True, FLOOR_DINER, 1.05)
flat(X1, Y0, VX1, -0.38, F, True, FLOOR_DINER, 1.05)
# Doorway thresholds out to outer wall plane so zero slit shows
flat(VX1, FRONT_DOOR_RAW[0], 6.60, FRONT_DOOR_RAW[1], F, True, FLOOR_DINER, 1.05)
flat(-0.48, ALLEY_DOOR_RAW[0], KX0, ALLEY_DOOR_RAW[1], F, True, KITCH_TILE, 0.72)
# Kitchen floor
flat(KX0, KY0, KX1, Y0, F, True, KITCH_TILE, 0.72)

# Solid floor slabs (below F, covering entire footprint + entry)
m.solid((X0 - 0.18, Y0 - 0.05, F - 0.14), (X1 + 0.18, Y1 + 0.18, F))
m.solid((X1, Y0 - 0.05, F - 0.14), (VX1 + 0.22, -0.30, F))
m.solid((KX0 - 0.18, KY0 - 0.18, F - 0.14), (KX1 + 0.10, Y0 + 0.05, F))

# Sloped dining room ceiling matching roof pitch (0.24 + (3.875 - y)*0.24)
# Draw underside facing down into room AND small bulkhead closing step down to vestibule ceiling (both sides)
m.face([(X0, Y0, ceil_z(Y0)), (X1, Y0, ceil_z(Y0)), (X1, Y1, ceil_z(Y1)), (X0, Y1, ceil_z(Y1))],
       (0, -0.233, -0.972), CEIL_T, (242, 236, 224), 1.0, light=1.16)
# Drop-down flat ceiling over front vestibule corridor (x = X1..VX1, y = Y0..-0.38)
flat(X1, Y0, VX1, -0.38, H_ANNEX, False, CEIL_T, 1.0, light=1.12)
# Solid soffit bulkhead closing the step from sloped dining ceiling down to H_ANNEX at x=X1, y=Y0..-0.38
m.box((X1 - 0.02, Y0, H_ANNEX), (X1 + 0.04, -0.38, ceil_z(Y0) + 0.04), PAINT, CREAM)
# Kitchen annex flat ceiling
flat(KX0, KY0, KX1, Y0, H_ANNEX, False, CEIL_T, 0.9, light=1.18)

# Main dining room walls (wood dado up to F+0.96 = -0.80, worn cream plaster above)
DINER_BANDS = (
    (F, F + 0.96, WOOD_DADO, 1.15, (218, 198, 174)),
    (F + 0.96, 2.0, PAINT, 1.0, (238, 228, 208)),
)
KITCH_BANDS = (
    (F, F + 1.44, KITCH_TILE, 0.65, (236, 238, 236)),
    (F + 1.44, 2.0, PAINT, 1.0, (236, 234, 226)),
)
DINER_TOP_FLAT = lambda u: ceil_z(Y0)
ANNEX_TOP = lambda u: H_ANNEX

# East window wall (y = Y1, facing -y into room)
east_holes = [(EWIN_X[0], EWIN_X[1], EWIN_BOT, EWIN_TOP)]
wall_band(1, Y1, X0, X1, -1, DINER_BANDS, lambda u: ceil_z(Y1), east_holes)
wall_trim(1, Y1, X0, X1, -1, F, F + 0.11, CAFE_BLUE_DK, 0.025, east_holes)
wall_trim(1, Y1, X0, X1, -1, F + 0.93, F + 0.99, WOOD_DK, 0.025, east_holes)
solid_wall(1, Y1, X0, X1, 1, lambda u: ceil_z(Y1), east_holes)

# North back wall (x = X0, facing +x into room, sloped top)
wall_band(0, X0, Y0, Y1, 1, DINER_BANDS, ceil_z)
wall_trim(0, X0, Y0, Y1, 1, F, F + 0.11, CAFE_BLUE_DK, 0.025)
wall_trim(0, X0, Y0, Y1, 1, F + 0.93, F + 0.99, WOOD_DK, 0.025)
solid_wall(0, X0, Y0, Y1, -1, ceil_z)

# West dining wall (y = Y0, facing +y into room, split cleanly at X1 so upper wall reaches full ceil_z(Y0)!)
west_holes = [
    (KDOOR_X[0], KDOOR_X[1], F, KDOOR_TOP),
    (HATCH_X[0], HATCH_X[1], HATCH_BOT, HATCH_TOP),
]
wall_band(1, Y0, X0, X1, 1, DINER_BANDS, lambda u: ceil_z(Y0), west_holes)
wall_band(1, Y0, X1, VX1, 1, DINER_BANDS, ANNEX_TOP)
wall_trim(1, Y0, X0, VX1, 1, F, F + 0.11, CAFE_BLUE_DK, 0.025, west_holes)
wall_trim(1, Y0, X0, VX1, 1, F + 0.93, F + 0.99, WOOD_DK, 0.025, west_holes)
# Solid collision only up to H_ANNEX on annex overlap, full height north of KX0
solid_wall(1, Y0, X0, X1, -1, lambda u: ceil_z(Y0), west_holes)
solid_wall(1, Y0, X1, VX1, -1, ANNEX_TOP)

# South front wall (x = X1, y = -0.38..Y1, facing -x into room, slanted front window)
south_holes = [(FWIN_Y[0], FWIN_Y[1], FWIN_BOT, FWIN_TOP)]
wall_band(0, X1, -0.38, Y1, -1, DINER_BANDS, ceil_z, south_holes)
wall_trim(0, X1, -0.38, Y1, -1, F, F + 0.11, CAFE_BLUE_DK, 0.025, south_holes)
wall_trim(0, X1, -0.38, Y1, -1, F + 0.93, F + 0.99, WOOD_DK, 0.025, south_holes)
solid_wall(0, X1, -0.38, Y1, 1, ceil_z, south_holes)

# Front vestibule east cheek wall (y = -0.38, x = X1..VX1, facing -y into entry hall)
wall_band(1, -0.38, X1, VX1, -1, DINER_BANDS, ANNEX_TOP)
wall_trim(1, -0.38, X1, VX1, -1, F, F + 0.11, CAFE_BLUE_DK, 0.025)
solid_wall(1, -0.38, X1, VX1, 1, ANNEX_TOP)

# Front vestibule outer wall (x = VX1, y = Y0..-0.38, facing -x into entry hall, front glass door!)
front_door_hole = [(FRONT_DOOR_OPEN[0], FRONT_DOOR_OPEN[1], F, FRONT_DOOR_OPEN_TOP)]
wall_band(0, VX1, Y0, -0.38, -1, DINER_BANDS, ANNEX_TOP, front_door_hole)
wall_trim(0, VX1, Y0, -0.38, -1, F, F + 0.11, CAFE_BLUE_DK, 0.025, front_door_hole)
solid_wall(0, VX1, Y0, -0.38, 1, ANNEX_TOP, front_door_hole)

# Kitchen interior walls (tiles up to 1.44 m, plaster above)
# Kitchen east partition wall (y = Y0, facing -y into kitchen)
wall_band(1, Y0, KX0, KX1, -1, KITCH_BANDS, ANNEX_TOP, west_holes)
# Kitchen west outer wall (y = KY0, facing +y into kitchen)
wall_band(1, KY0, KX0, KX1, 1, KITCH_BANDS, ANNEX_TOP)
solid_wall(1, KY0, KX0, KX1, -1, ANNEX_TOP)
# Kitchen south wall separating from entry hall (x = KX1, facing -x into kitchen)
wall_band(0, KX1, KY0, Y0, -1, KITCH_BANDS, ANNEX_TOP)
solid_wall(0, KX1, KY0, Y0, 1, ANNEX_TOP)
# Kitchen north wall with alley service door (x = KX0, facing +x into kitchen)
alley_hole = [(ALLEY_DOOR_OPEN[0], ALLEY_DOOR_OPEN[1], F, ALLEY_DOOR_OPEN_TOP)]
wall_band(0, KX0, KY0, Y0, 1, KITCH_BANDS, ANNEX_TOP, alley_hole)
solid_wall(0, KX0, KY0, Y0, -1, ANNEX_TOP, alley_hole)

m.make()

# ---------------------------------------------------------------------------------------------------- windows, frames, doors, hatch trim
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def alu_bar(low, high, colour=FRAME_COL):
    frames.mesh.box(low, high, PAINT, colour)


# East panoramic window bank (y = 3.81, x = EWIN_X[0]..EWIN_X[1], z = EWIN_BOT..EWIN_TOP)
EW_Y = 3.81
alu_bar((EWIN_X[0], EW_Y - 0.06, EWIN_BOT), (EWIN_X[1], EW_Y + 0.06, EWIN_BOT + 0.045))
alu_bar((EWIN_X[0], EW_Y - 0.06, EWIN_TOP - 0.045), (EWIN_X[1], EW_Y + 0.06, EWIN_TOP))
for mx in np.linspace(EWIN_X[0], EWIN_X[1], 7):
    alu_bar((mx - 0.03, EW_Y - 0.04, EWIN_BOT), (mx + 0.03, EW_Y + 0.04, EWIN_TOP))
# East panoramic window reveal boxes (top/sides/sill) sealing inner wall cleanly to outer facade
frames.mesh.box((EWIN_X[0] - 0.06, Y1 - 0.07, EWIN_BOT - 0.02),
                (EWIN_X[1] + 0.06, 3.85, EWIN_BOT + 0.01), WOOD_DADO, (206, 178, 146))
glass.mesh.face([(EWIN_X[0], EW_Y, EWIN_BOT), (EWIN_X[1], EW_Y, EWIN_BOT),
                 (EWIN_X[1], EW_Y, EWIN_TOP), (EWIN_X[0], EW_Y, EWIN_TOP)],
                (0, -1, 0), 'a51_glass', (212, 224, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((EWIN_X[0], EW_Y - 0.02, EWIN_BOT), (EWIN_X[1], EW_Y + 0.02, EWIN_TOP))

# South front slanted Googie window (x = 5.47, y = FWIN_Y[0]..FWIN_Y[1], z = FWIN_BOT..FWIN_TOP)
FW_X = 5.47
alu_bar((FW_X - 0.06, FWIN_Y[0], FWIN_BOT + 0.01), (FW_X + 0.06, FWIN_Y[1], FWIN_BOT + 0.055))
alu_bar((FW_X - 0.06, FWIN_Y[0], FWIN_TOP - 0.055), (FW_X + 0.06, FWIN_Y[1], FWIN_TOP - 0.01))
alu_bar((FW_X - 0.06, FWIN_Y[0], FWIN_BOT + 0.01), (FW_X + 0.06, FWIN_Y[0] + 0.05, FWIN_TOP - 0.01))
alu_bar((FW_X - 0.06, FWIN_Y[1] - 0.05, FWIN_BOT + 0.01), (FW_X + 0.06, FWIN_Y[1], FWIN_TOP - 0.01))
alu_bar((FW_X - 0.06, (FWIN_Y[0] + FWIN_Y[1]) / 2 - 0.025, FWIN_BOT + 0.01), (FW_X + 0.06, (FWIN_Y[0] + FWIN_Y[1]) / 2 + 0.025, FWIN_TOP - 0.01))
# Solid reveal cheeks sealing inner south wall (X1=5.38) cleanly to outer glass plane (5.54) around front window
frames.mesh.box((X1 - 0.02, FWIN_Y[0] - 0.06, FWIN_BOT - 0.04), (5.515, FWIN_Y[0] + 0.01, FWIN_TOP + 0.04), PAINT, FRAME_COL)
frames.mesh.box((X1 - 0.02, FWIN_Y[1] - 0.01, FWIN_BOT - 0.04), (5.515, FWIN_Y[1] + 0.06, FWIN_TOP + 0.04), PAINT, FRAME_COL)
frames.mesh.box((X1 - 0.02, FWIN_Y[0] - 0.06, FWIN_TOP + 0.025), (5.515, FWIN_Y[1] + 0.06, FWIN_TOP + 0.075), PAINT, FRAME_COL)
frames.mesh.box((X1 - 0.07, FWIN_Y[0] - 0.04, FWIN_BOT - 0.02),
                (5.515, FWIN_Y[1] + 0.04, FWIN_BOT + 0.01), WOOD_DADO, (206, 178, 146))
glass.mesh.face([(FW_X, FWIN_Y[0], FWIN_BOT), (FW_X, FWIN_Y[1], FWIN_BOT),
                 (FW_X, FWIN_Y[1], FWIN_TOP), (FW_X, FWIN_Y[0], FWIN_TOP)],
                (-1, 0, 0), 'a51_glass', (212, 224, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((FW_X - 0.02, FWIN_Y[0], FWIN_BOT), (FW_X + 0.02, FWIN_Y[1], FWIN_TOP))

# Clean jamb trims around front door, alley door, kitchen doorway, and serving hatch
# Inner edges match FRONT_DOOR_OPEN / ALLEY_DOOR_OPEN so doors overlap openings by 3 cm on left, right, and top!
frames.mesh.box((VX1 + 0.005, FRONT_DOOR_RAW[0] - 0.01, F - 0.02), (6.58, FRONT_DOOR_OPEN[0], FRONT_DOOR_TOP + 0.03), PAINT, FRAME_COL, solid=True)
frames.mesh.box((VX1 + 0.005, FRONT_DOOR_OPEN[1], F - 0.02), (6.58, FRONT_DOOR_RAW[1] + 0.01, FRONT_DOOR_TOP + 0.03), PAINT, FRAME_COL, solid=True)
frames.mesh.box((VX1 + 0.005, FRONT_DOOR_RAW[0] - 0.01, FRONT_DOOR_OPEN_TOP), (6.58, FRONT_DOOR_RAW[1] + 0.01, FRONT_DOOR_TOP + 0.03), PAINT, FRAME_COL, solid=True)

# Alley door reveal (alleydoor3 raw -4.750..-3.750 to panel_low opening)
frames.mesh.box((-0.47, ALLEY_DOOR_RAW[0] - 0.01, F - 0.02), (KX0 - 0.005, ALLEY_DOOR_OPEN[0], ALLEY_DOOR_RAW[2] + 0.05), PAINT, (74, 78, 82), solid=True)
frames.mesh.box((-0.47, ALLEY_DOOR_OPEN[1], F - 0.02), (KX0 - 0.005, ALLEY_DOOR_RAW[1] + 0.01, ALLEY_DOOR_RAW[2] + 0.05), PAINT, (74, 78, 82), solid=True)
frames.mesh.box((-0.47, ALLEY_DOOR_RAW[0] - 0.01, ALLEY_DOOR_OPEN_TOP), (KX0 - 0.005, ALLEY_DOOR_RAW[1] + 0.01, ALLEY_DOOR_RAW[2] + 0.05), PAINT, (74, 78, 82), solid=True)

# Pass-through serving hatch stainless steel shelf & wood casing
frames.mesh.box((HATCH_X[0] - 0.04, Y0 - 0.22, HATCH_BOT - 0.04), (HATCH_X[1] + 0.04, Y0 + 0.14, HATCH_BOT + 0.01), STEEL, (196, 200, 204), solid=True)
frames.mesh.box((HATCH_X[0] - 0.05, Y0 - 0.04, HATCH_BOT), (HATCH_X[0], Y0 + 0.04, HATCH_TOP + 0.04), PAINT, WOOD_DK)
frames.mesh.box((HATCH_X[1], Y0 - 0.04, HATCH_BOT), (HATCH_X[1] + 0.05, Y0 + 0.04, HATCH_TOP + 0.04), PAINT, WOOD_DK)
frames.mesh.box((HATCH_X[0] - 0.05, Y0 - 0.04, HATCH_TOP), (HATCH_X[1] + 0.05, Y0 + 0.04, HATCH_TOP + 0.05), PAINT, WOOD_DK)

# Kitchen doorway cased opening trim (no door leaf so staff/CJ flow freely)
frames.mesh.box((KDOOR_X[0] - 0.05, Y0 - 0.03, F), (KDOOR_X[0], Y0 + 0.03, KDOOR_TOP + 0.04), PAINT, WOOD_DK)
frames.mesh.box((KDOOR_X[1], Y0 - 0.03, F), (KDOOR_X[1] + 0.05, Y0 + 0.03, KDOOR_TOP + 0.04), PAINT, WOOD_DK)
frames.mesh.box((KDOOR_X[0] - 0.05, Y0 - 0.03, KDOOR_TOP), (KDOOR_X[1] + 0.05, Y0 + 0.03, KDOOR_TOP + 0.05), PAINT, WOOD_DK)

frames.mesh.make()
glass.mesh.make(glass=True)

# Swinging doors: front glass aluminium shop door & rear steel/panel low service door
front_door = p.door('shop_narrow', (6.50, FRONT_DOOR_Y[0], F), 90)
alley_door = p.door('panel_low', (-0.39, ALLEY_DOOR_Y[0], F), 90)

# ---------------------------------------------------------------------------------------------------- cut des_bluecafe01
# Cut interior volumes strictly BELOW the sloping roof (gravelkb_128), keeping the entire roof 100% intact!
ROOM_MAIN_VIS = ((X0 - 0.02, Y0 - 0.02, F - 0.02), (X1 + 0.02, Y1 + 0.02, 0.24))
ROOM_VEST = ((X1 - 0.05, Y0 - 0.02, F - 0.02), (VX1 + 0.02, -0.36, H_ANNEX + 0.02))
ROOM_KITCH = ((KX0 - 0.02, KY0 - 0.02, F - 0.02), (KX1 + 0.02, Y0 + 0.05, H_ANNEX + 0.02))

# Original collision boxes in main room end at z=0.268 (main) and z=0.430 (front); keep cuts safely below roof mesh!
ROOM_MAIN_COL = (
    ((X0 - 0.02, Y0 - 0.02, F - 0.02), (X1 + 0.02, Y1 + 0.02, 0.26)),
    ((X0 - 0.02, Y0 - 0.02, 0.26), (X1 + 0.02, 2.80, 0.44)),
)

vis_holes = [
    ((VX1 - 0.02, FRONT_DOOR_RAW[0], F - 0.02), (6.62, FRONT_DOOR_RAW[1], FRONT_DOOR_TOP + 0.02)),
    ((-0.52, ALLEY_DOOR_RAW[0], F - 0.02), (KX0 + 0.02, ALLEY_DOOR_RAW[1], ALLEY_DOOR_RAW[2] + 0.05)),
    ((EWIN_X[0], Y1 - 0.02, EWIN_BOT), (EWIN_X[1], 3.92, EWIN_TOP)),
    ((X1 - 0.02, FWIN_Y[0], FWIN_BOT), (5.56, FWIN_Y[1], FWIN_TOP)),
    # Trim off the hidden interior overhang of the annex roof poking into the main dining room above the counter
    ((-0.70, Y0 - 0.02, 0.24), (X1 - 0.02, 0.30, 1.15)),
]
col_holes = [
    ((VX1 - 0.05, FRONT_DOOR_RAW[0], F - 0.05), (6.65, FRONT_DOOR_RAW[1], FRONT_DOOR_TOP + 0.03)),
    ((-0.55, ALLEY_DOOR_RAW[0], F - 0.05), (KX0 + 0.05, ALLEY_DOOR_RAW[1], ALLEY_DOOR_RAW[2] + 0.06)),
    ((EWIN_X[0], Y1 - 0.05, EWIN_BOT), (EWIN_X[1], 4.00, EWIN_TOP)),
    ((X1 - 0.05, FWIN_Y[0], FWIN_BOT), (5.58, FWIN_Y[1], FWIN_TOP)),
    ((-0.70, Y0 - 0.02, 0.24), (X1 - 0.02, 0.30, 1.15)),
]

parts = []
for q in B.parts:
    for lo, hi in (ROOM_MAIN_VIS, ROOM_VEST, ROOM_KITCH, *vis_holes):
        q = cut.part(q, lo, hi, **p.in_building(B))
    parts.append(q)

# Add matching stucco wall reveals around every cut exterior opening so walls look solid & thick
# Bottoms placed 4 cm below F / sill so they never sit within 2.2 cm of our interior floor or wooden sills!
STUCCO_UV = 0.25
parts.append(cut.frame((VX1, FRONT_DOOR_RAW[0], F - 0.04), (6.555, FRONT_DOOR_RAW[1], FRONT_DOOR_TOP), 0, 'washapartwall1_256', uv=STUCCO_UV))
parts.append(cut.frame((-0.445, ALLEY_DOOR_RAW[0], F - 0.04), (KX0, ALLEY_DOOR_RAW[1], ALLEY_DOOR_RAW[2] + 0.04), 0, 'washapartwall1_256', uv=STUCCO_UV))
parts.append(cut.frame((EWIN_X[0], Y1, EWIN_BOT - 0.04), (EWIN_X[1], 3.875, EWIN_TOP), 1, 'washapartwall1_256', uv=STUCCO_UV))
parts.append(cut.frame((X1, FWIN_Y[0], FWIN_BOT - 0.04), (5.523, FWIN_Y[1], FWIN_TOP), 0, 'washapartwall1_256', uv=STUCCO_UV))

solid = B.collision
for lo, hi in (*ROOM_MAIN_COL, ROOM_VEST, ROOM_KITCH, *col_holes):
    solid = cut.collision(solid, lo, hi, **p.in_building(B))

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


def condiment_cluster(mesh, cx, cy, z):
    """Ketchup bottle, mustard bottle, chrome napkin holder & salt/pepper shakers."""
    mesh.rod((cx - 0.055, cy - 0.02, z), (cx - 0.055, cy - 0.02, z + 0.145), 0.026, PAINT, (176, 36, 32), sides=8)
    mesh.rod((cx - 0.055, cy - 0.02, z + 0.145), (cx - 0.055, cy - 0.02, z + 0.185), 0.011, PAINT, (230, 224, 214), sides=6)
    mesh.rod((cx + 0.015, cy - 0.03, z), (cx + 0.015, cy - 0.03, z + 0.135), 0.025, PAINT, (224, 184, 48), sides=8)
    mesh.rod((cx + 0.015, cy - 0.03, z + 0.135), (cx + 0.015, cy - 0.03, z + 0.172), 0.010, PAINT, (228, 192, 56), sides=6)
    mesh.box((cx - 0.03, cy + 0.04, z), (cx + 0.07, cy + 0.13, z + 0.12), STEEL, (198, 202, 206))
    mesh.rod((cx - 0.08, cy + 0.06, z), (cx - 0.08, cy + 0.06, z + 0.075), 0.018, STEEL, (214, 218, 222), sides=7)
    mesh.rod((cx - 0.11, cy + 0.02, z), (cx - 0.11, cy + 0.02, z + 0.075), 0.018, STEEL, (214, 218, 222), sides=7)


def plate_and_pie(mesh, cx, cy, z, filling=(148, 52, 54)):
    mesh.rod((cx, cy, z), (cx, cy, z + 0.014), 0.11, PAINT, (240, 236, 228), sides=10)
    mesh.rod((cx, cy, z + 0.014), (cx, cy, z + 0.044), 0.065, PAINT, (206, 158, 92), sides=8)
    mesh.rod((cx, cy, z + 0.044), (cx, cy, z + 0.050), 0.052, PAINT, filling, sides=8)


# ---------------------------------------------------------------------------------------------------- diner counter & 7 stools
# Counter runs along x from -1.40 to +3.60 (5.00 m long), y = -0.88..-0.22 (0.66 m deep, 0.95 m high)
# Waitress aisle behind counter: y = -2.14..-0.88 (1.26 m wide clear!)
# Customer front at y = -0.22; stools at y = +0.18
CTR_X0, CTR_X1 = -1.35, 3.65
CTR_Y0, CTR_Y1 = -0.88, -0.22
CTR_H = 0.95

cs = sets.Set(p, 'diner counter', (0, 0, F), 270, 10)
cm = cs.mesh
# Base cabinet body (solid dusty-blue fascia panels matching exterior building)
cm.box((CTR_X0, CTR_Y0, 0.0), (CTR_X1, CTR_Y1, CTR_H - 0.05), PAINT, CAFE_BLUE)
cm.box((CTR_X0, CTR_Y0, 0.0), (CTR_X1, CTR_Y1 + 0.01, 0.12), STEEL, (62, 66, 70))       # dark steel kickplate
# Chrome vertical trim strips dividing front panels
for px in np.linspace(CTR_X0 + 0.08, CTR_X1 - 0.08, 7):
    cm.box((px - 0.018, CTR_Y1 - 0.005, 0.12), (px + 0.018, CTR_Y1 + 0.014, CTR_H - 0.05), STEEL, (198, 202, 206))
# Worn Formica countertop with chrome edging
cm.box((CTR_X0 - 0.04, CTR_Y0 - 0.04, CTR_H - 0.05), (CTR_X1 + 0.04, CTR_Y1 + 0.08, CTR_H), COUNT_TOP, (242, 236, 224))
cm.box((CTR_X0 - 0.045, CTR_Y1 + 0.075, CTR_H - 0.052), (CTR_X1 + 0.045, CTR_Y1 + 0.09, CTR_H + 0.002), STEEL, (206, 210, 214))
# Footrail running along customer side of counter
cm.rod((CTR_X0 + 0.12, CTR_Y1 + 0.16, 0.20), (CTR_X1 - 0.12, CTR_Y1 + 0.16, 0.20), 0.018, STEEL, (196, 200, 204), sides=8)
for fx in (CTR_X0 + 0.45, 0.0, 1.15, 2.30, CTR_X1 - 0.45):
    cm.box((fx - 0.02, CTR_Y1, 0.18), (fx + 0.02, CTR_Y1 + 0.16, 0.22), STEEL, (164, 168, 172))
# Lower open waitress shelf inside counter (back side faces -y)
cm.box((CTR_X0 + 0.06, CTR_Y0 - 0.01, 0.42), (CTR_X1 - 0.06, CTR_Y0 + 0.06, 0.45), STEEL, (186, 190, 194))
# Condiment clusters & paper menus along counter
for cx in (-0.75, 0.55, 1.95):
    condiment_cluster(cm, cx, CTR_Y1 - 0.10, CTR_H)
# Classic pie dome stand at middle of counter (solid base + 2 pies)
cm.rod((1.25, CTR_Y0 + 0.28, CTR_H), (1.25, CTR_Y0 + 0.28, CTR_H + 0.018), 0.18, STEEL, (206, 210, 214), sides=12)
plate_and_pie(cm, 1.25, CTR_Y0 + 0.28, CTR_H + 0.018, filling=(148, 52, 54))
# Paper order pad & bell by the till
cm.rod((2.72, CTR_Y1 - 0.12, CTR_H), (2.72, CTR_Y1 - 0.12, CTR_H + 0.052), 0.048, STEEL, (214, 176, 84), sides=10)
cm.solid((CTR_X0 - 0.04, CTR_Y0 - 0.04, 0), (CTR_X1 + 0.04, CTR_Y1 + 0.08, CTR_H))
cs.occupies((CTR_X0 - 0.04, CTR_Y0 - 0.04, 0), (CTR_X1 + 0.08, CTR_Y1 + 0.12, CTR_H + 0.20))
cm.make()

# Vintage till at south end of counter (keys at +y in model -> facing 90 turns keys toward -y waitress side!)
prop(2369, 3.16, -0.56, 90, z=F + CTR_H, collide=False)
# Ceramic coffee mugs along counter
for mx, mc in ((-0.35, CREAM), (0.95, CAFE_BLUE), (2.35, CREAM)):
    sets.cup(p, (mx, -0.44, F + CTR_H), 90, mc, mug=True, seed=int(mx * 10 + 40))

# Seven chrome diner stools (2350 cj_barstool_2, 0.76 m tall) resting directly on floor F
for i, sx in enumerate(np.linspace(-0.98, 2.98, 7)):
    prop(2350, float(sx), 0.20, 270, z=F)

# ---------------------------------------------------------------------------------------------------- backbar / waitress coffee station
# West wall (y = Y0 = -2.14) north of the kitchen doorway (x = -3.05..-0.55) -> clear of KDOOR_X (-0.12..0.88)!
ws = sets.Set(p, 'coffee station', (0, 0, F), 270, 20)
wsm = ws.mesh
wsm.box((-2.95, Y0, 0.0), (-0.55, Y0 + 0.56, 0.88), WOOD_DADO, (206, 184, 156))
wsm.box((-2.97, Y0, 0.88), (-0.53, Y0 + 0.58, 0.93), COUNT_TOP, (242, 236, 224))
wsm.box((-2.85, Y0, 1.48), (-0.65, Y0 + 0.26, 1.52), WOOD_DADO, (206, 184, 156))
for bx in (-2.60, -0.90):
    wsm.box((bx - 0.025, Y0, 1.35), (bx + 0.025, Y0 + 0.22, 1.48), STEEL, (76, 80, 86))
# Stacked mugs & syrup bottles on upper shelf
for i, (cx, col) in enumerate(((-2.55, CREAM), (-2.38, CAFE_BLUE), (-2.21, CREAM), (-1.95, (148, 86, 42)), (-1.75, (162, 62, 48)))):
    if i < 3:
        wsm.rod((cx, Y0 + 0.14, 1.52), (cx, Y0 + 0.14, 1.62), 0.042, PAINT, col, sides=8)
    else:
        wsm.rod((cx, Y0 + 0.14, 1.52), (cx, Y0 + 0.14, 1.72), 0.032, PAINT, col, sides=8)
wsm.solid((-2.97, Y0, 0), (-0.53, Y0 + 0.58, 0.93))
ws.occupies((-2.97, Y0, 0), (-0.53, Y0 + 0.58, 1.75))
wsm.make()
# Commercial coffee brewers on the coffee station (glass carafes face +y east toward counter)
prop(2500, -1.35, Y0 + 0.30, 90, z=F + 0.93, collide=False)
prop(2500, -2.05, Y0 + 0.30, 90, z=F + 0.93, collide=False)

# Vintage jukebox (1732 cj_juke_box, 0.99 x 0.54 x 1.71 m) resting on floor F against west wall
prop(1732, -4.10, Y0 + 0.32, 90, z=F)

# Water cooler (1808 cj_watercooler2) in north-west corner
prop(1808, -7.75, Y0 + 0.32, 90, z=F)

# ---------------------------------------------------------------------------------------------------- 4 diner booths along east window wall
def diner_booth(cx, seed=0, occupied_plates=2):
    """A 1992 diner booth (1.88 m along x, 1.24 m deep out from Y1=3.72) with two facing benches and Formica table."""
    bs = sets.Set(p, 'booth %d' % seed, (cx, Y1, F), 270, seed)
    bm = bs.mesh
    # Booth local coords: x along wall, y from 0 (at wall Y1) inward to -1.24!
    # Wait! In Set with facing=270: local (x, y, z) maps directly to building (cx + x, Y1 + y, F + z)!
    # South bench (at x = +0.68, back at +0.92, seat facing -x north toward table)
    # North bench (at x = -0.68, back at -0.92, seat facing +x south toward table)
    for side in (-1, 1):
        bx0, bx1 = sorted((side * 0.92, side * 0.44))
        back0, back1 = sorted((side * 0.92, side * 0.80))
        # Wooden booth frame / plinth
        bm.box((bx0, -1.22, 0.0), (bx1, -0.01, 0.38), PAINT, WOOD_DK)
        # Dusty-blue ribbed vinyl seat cushion (slightly rounded look with bevel layer)
        bm.box((bx0, -1.22, 0.38), (bx1, -0.01, 0.47), VINYL, CAFE_BLUE)
        # Backrest (stops below top of window sill? No, window sill is at F+0.62, backrest goes to F+0.96 so guests lean back)
        bm.box((back0, -1.22, 0.47), (back1, -0.01, 0.96), VINYL, CAFE_BLUE)
        bm.box((back0, -1.22, 0.96), (back1, -0.01, 1.01), PAINT, WOOD_DK)
        # Dark wooden end cap on aisle side (y = -1.22..-1.25)
        bm.box((bx0, -1.25, 0.0), (bx1, -1.21, 0.96), WOOD_DADO, (186, 158, 128))

    # Cream Formica booth table (between x=-0.38..+0.38, y=-1.18..-0.04, top at z=0.74)
    bm.box((-0.38, -1.18, 0.70), (0.38, -0.04, 0.745), COUNT_TOP, (242, 236, 224))
    bm.box((-0.39, -1.19, 0.698), (0.39, -1.175, 0.748), STEEL, (198, 202, 206))
    bm.box((-0.39, -1.19, 0.698), (-0.375, -0.03, 0.748), STEEL, (198, 202, 206))
    bm.box((0.375, -1.19, 0.698), (0.39, -0.03, 0.748), STEEL, (198, 202, 206))
    # Pedestal chrome leg
    bm.rod((0.0, -0.64, 0.03), (0.0, -0.64, 0.70), 0.045, STEEL, (152, 156, 162), sides=8)
    bm.box((-0.24, -0.69, 0.0), (0.24, -0.59, 0.035), STEEL, (64, 68, 72))

    # Condiments tucked by the window wall
    condiment_cluster(bm, 0.0, -0.18, 0.745)
    if occupied_plates >= 1:
        plate_and_pie(bm, -0.16, -0.78, 0.745, filling=(148, 52, 54))
    if occupied_plates >= 2:
        plate_and_pie(bm, 0.16, -0.52, 0.745, filling=(184, 134, 62))

    bm.solid((-0.92, -1.24, 0), (-0.44, 0, 0.98))
    bm.solid((0.44, -1.24, 0), (0.92, 0, 0.98))
    bm.solid((-0.38, -1.18, 0), (0.38, 0, 0.745))
    bs.occupies((-0.94, -1.26, 0), (0.94, 0, 1.05))
    bm.make()
    if occupied_plates >= 1:
        sets.cup(p, (cx - 0.24, Y1 - 0.56, F + 0.745), 90, CREAM, mug=True, seed=seed + 1)
    if occupied_plates >= 2:
        sets.cup(p, (cx + 0.24, Y1 - 0.86, F + 0.745), 270, CAFE_BLUE, mug=True, seed=seed + 2)


BOOTH_XS = (3.15, 0.95, -1.25, -3.45)
for i, bx in enumerate(BOOTH_XS):
    diner_booth(bx, seed=50 + i * 5, occupied_plates=(2, 1, 0, 1)[i])


# ---------------------------------------------------------------------------------------------------- 2 corner cafe tables (north end)
def cafe_table(cx, cy, seed=0):
    ts = sets.Set(p, 'cafe table %d' % seed, (cx, cy, F), 270, seed)
    tm = ts.mesh
    tm.box((-0.42, -0.42, 0.70), (0.42, 0.42, 0.745), COUNT_TOP, (242, 236, 224))
    tm.box((-0.43, -0.43, 0.698), (0.43, 0.43, 0.748), STEEL, (196, 200, 204))
    tm.rod((0, 0, 0.03), (0, 0, 0.70), 0.042, STEEL, (54, 58, 62), sides=8)
    tm.box((-0.26, -0.04, 0.0), (0.26, 0.04, 0.035), STEEL, (54, 58, 62))
    tm.box((-0.04, -0.26, 0.0), (0.04, 0.26, 0.035), STEEL, (54, 58, 62))
    condiment_cluster(tm, 0.0, 0.0, 0.745)
    tm.solid((-0.42, -0.42, 0), (0.42, 0.42, 0.745))
    ts.occupies((-0.42, -0.42, 0), (0.42, 0.42, 0.85))
    tm.make()
    # Two wooden chairs facing each other along x (1720 rest_chair has front at -y!)
    # In Set.game: facing=0 turns model -y -> +x; facing=180 turns model -y -> -x.
    prop(1720, cx - 0.72, cy, 0, z=F)
    prop(1720, cx + 0.72, cy, 180, z=F)


cafe_table(-6.50, 2.05, seed=80)
cafe_table(-6.50, -0.25, seed=84)

# Entry "PLEASE SEAT YOURSELF" lectern well clear of front door swing (x=5.08, y=-0.02? No, keep front window open!)
# Place on the right wall of the vestibule corridor (x = 5.42, y = -0.58) facing -x? Better: wall-mounted sign + plant
prop(2253, 4.92, 3.25, 0, z=F)
prop(2253, -7.85, 3.25, 0, z=F)

# ---------------------------------------------------------------------------------------------------- commercial kitchen (annex)
# Commercial griddle/cooker & deep fryer against west outer wall (y = KY0 = -5.26), facing +y east toward hatch
prop(2417, 2.15, KY0 + 0.50, 180, z=F)       # cj_ff_cooker (0.96 x 0.91 x 1.11)
prop(2415, 1.05, KY0 + 0.52, 180, z=F)       # cj_ff_fryer (0.84 x 1.09 x 1.15)
prop(2147, 4.55, KY0 + 0.48, 180, z=F)       # cj_kitch1_fridge (0.97 x 0.84 x 1.80)

# Overhead stainless steel exhaust hood above cooker + fryer (bottom at F+1.62, top touches annex ceiling 0.28)
hood = sets.Set(p, 'exhaust hood', (0, 0, F), 270, 90)
hm = hood.mesh
hm.box((0.55, KY0, 1.60), (2.78, KY0 + 0.96, 1.98), STEEL, (176, 182, 188))
hm.box((0.57, KY0 + 0.04, 1.56), (2.76, KY0 + 0.94, 1.60), STEEL, (124, 128, 134))   # grease filter underside
hm.box((1.35, KY0 + 0.12, 1.98), (1.98, KY0 + 0.62, H_ANNEX - F), STEEL, (164, 170, 176))
hood.occupies((0.55, KY0, 1.56), (2.78, KY0 + 0.96, H_ANNEX - F))
hm.make()

# Stainless steel prep & sink counter along west kitchen wall south of cooker (x = 2.85..4.05, y = KY0..-4.52)
kprep = sets.Set(p, 'kitchen sink', (0, 0, F), 270, 91)
km = kprep.mesh
km.box((2.82, KY0, 0.0), (4.00, KY0 + 0.72, 0.88), STEEL, (148, 154, 160))
km.box((2.80, KY0, 0.88), (4.02, KY0 + 0.74, 0.92), STEEL, (196, 200, 204))
km.box((2.80, KY0, 0.92), (4.02, KY0 + 0.06, 1.06), STEEL, (196, 200, 204))
# Sink bowl & drain
km.box((3.04, KY0 + 0.16, 0.92), (3.76, KY0 + 0.60, 0.932), STEEL, (92, 98, 106))
km.rod((3.40, KY0 + 0.38, 0.932), (3.40, KY0 + 0.38, 0.938), 0.036, STEEL, (40, 42, 46), sides=8)
km.solid((2.80, KY0, 0), (4.02, KY0 + 0.74, 0.92))
kprep.occupies((2.80, KY0, 0), (4.02, KY0 + 0.74, 1.15))
km.make()
sets.tap(p, (3.40, KY0 + 0.12, F + 0.92), 90, seed=92)

# Stainless steel plating / expediting counter right under the pass-through hatch (inset 2 cm from y=Y0 to avoid z-fight)
exp = sets.Set(p, 'expediting counter', (0, 0, F), 270, 93)
em = exp.mesh
em.box((HATCH_X[0], Y0 - 0.60, 0.0), (HATCH_X[1], Y0 - 0.025, 0.88), STEEL, (152, 158, 164))
em.box((HATCH_X[0], Y0 - 0.62, 0.88), (HATCH_X[1], Y0 - 0.025, 0.93), STEEL, (198, 202, 206))
# Lower pot rack shelf & two stainless order plates on the expediting counter
em.box((HATCH_X[0] + 0.06, Y0 - 0.56, 0.24), (HATCH_X[1] - 0.06, Y0 - 0.04, 0.28), STEEL, (172, 176, 180))
for px in (1.72, 2.24, 2.86):
    em.rod((px, Y0 - 0.28, 0.93), (px, Y0 - 0.28, 0.946), 0.12, PAINT, (240, 236, 228), sides=10)
em.solid((HATCH_X[0], Y0 - 0.62, 0), (HATCH_X[1], Y0 - 0.025, 0.93))
exp.occupies((HATCH_X[0], Y0 - 0.62, 0), (HATCH_X[1], Y0, 0.98))
em.make()

# Dry-goods shelves along kitchen south wall (x = KX1 = 5.15, y = -3.95..-2.15? Leave space clear of fridge!)
sets.shelves(p, (KX1, -3.18, F), 180, units=2, levels=3, height=1.68,
             goods=('soup', 'preserves', 'paper', 'bread'), frame=STEEL, colour=(168, 174, 180), seed=94)

# ---------------------------------------------------------------------------------------------------- signs, map, clock, calendar, lamps, mats
def hang(x, y, z, normal_axis, texture, width, height, name):
    """Hang a sign flat in building coords. normal_axis: '+y' (on west wall facing east) or '-y' (facing west)."""
    s = sets.Set(p, 'sign ' + name, (0, 0, 0), 270, 16)
    hw, hh = width / 2, height / 2
    if normal_axis == '+y':
        # Looking from +y toward -y: left is +x (u=0), right is -x (u=1)
        q = [(x + hw, y, z - hh), (x - hw, y, z - hh), (x - hw, y, z + hh), (x + hw, y, z + hh)]
        n = (0, 1, 0)
    else:
        # Looking from -y toward +y: left is -x (u=0), right is +x (u=1)
        q = [(x - hw, y, z - hh), (x + hw, y, z - hh), (x + hw, y, z + hh), (x - hw, y, z + hh)]
        n = (0, -1, 0)
    s.mesh.face(q, n, texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
    s.mesh.make()


# Twin American & Chinese menu boards right above the serving hatch & kitchen doorway on the high west wall!
hang(1.48, Y0 + 0.025, 0.74, '+y', MENU_AM, 1.56, 0.78, 'menu_am')
hang(3.22, Y0 + 0.025, 0.74, '+y', MENU_CH, 1.56, 0.78, 'menu_ch')
# Round diner clock centered high on west wall above the coffee station
hang(-1.75, Y0 + 0.025, 0.72, '+y', CLOCK_T, 0.44, 0.44, 'clock')
# "Please seat yourself" sign facing incoming customers on the vestibule cheek wall
hang(5.78, -0.405, -0.32, '-y', SEAT_T, 0.48, 0.48, 'seat_sign')
# 1992 Fort Carson calendar beside the kitchen doorway
hang(-0.34, Y0 + 0.025, -0.22, '+y', CAL_T, 0.46, 0.46, 'calendar')
# Vintage Bone County & Fort Carson map on the north back wall
sets.picture(p, (X0, 1.00, F), 0, image=pictures.state_map((-600, 800), (600, 1800), (512, 384)),
             width=1.28, height=0.92, z=1.60, mount=0.04, frame=WOOD_DK)

# Ribbed welcome mats at both doors (flush inside threshold, 5 mm above F)
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 70)
mats.mesh.face([(5.52, FRONT_DOOR_C - 0.54, F + 0.005), (6.36, FRONT_DOOR_C - 0.54, F + 0.005),
                (6.36, FRONT_DOOR_C + 0.54, F + 0.005), (5.52, FRONT_DOOR_C + 0.54, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(-0.24, ALLEY_DOOR_C - 0.52, F + 0.005), (0.52, ALLEY_DOOR_C - 0.52, F + 0.005),
                (0.52, ALLEY_DOOR_C + 0.52, F + 0.005), (-0.24, ALLEY_DOOR_C + 0.52, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Pendant opal-globe / warm ceiling lamps following the sloped dining ceiling & flat kitchen ceiling
lamp_set = sets.Set(p, 'ceiling lamps', (0, 0, 0), 270, 75)
lm = lamp_set.mesh
for lx, ly, drop in (
    (-5.5, 0.85, 0.42), (-2.2, 0.85, 0.42), (1.1, 0.85, 0.42), (4.0, 0.85, 0.42),
    (-1.0, -0.35, 0.48), (2.2, -0.15, 0.46),
):
    cz = ceil_z(ly)
    lm.rod((lx, ly, cz - drop), (lx, ly, cz), 0.015, STEEL, (92, 96, 102), sides=6)
    lm.rod((lx, ly, cz - drop - 0.02), (lx, ly, cz - drop + 0.04), 0.08, STEEL, (164, 168, 174), sides=8)
    lm.rod((lx, ly, cz - drop - 0.16), (lx, ly, cz - drop - 0.02), 0.13, PAINT, (255, 244, 214), sides=10)
# Flat kitchen fluorescent tube panels
for lx, ly in ((2.0, -3.75), (4.2, -3.15)):
    lm.box((lx - 0.52, ly - 0.14, H_ANNEX - 0.06), (lx + 0.52, ly + 0.14, H_ANNEX), STEEL, (196, 200, 204))
    lm.box((lx - 0.48, ly - 0.11, H_ANNEX - 0.08), (lx + 0.48, ly + 0.11, H_ANNEX - 0.06), PAINT, (248, 250, 244))
# Vestibule ceiling dome
lm.rod((5.78, -1.19, H_ANNEX - 0.08), (5.78, -1.19, H_ANNEX), 0.16, PAINT, (255, 244, 216), sides=10)
lm.make()

# ---------------------------------------------------------------------------------------------------- people (3 locals + customers)
# Waitress/clerk behind the counter near the till
CLERK = (2.65, -1.48)
PAY = (3.16, 0.90)
NODES = [
    (8.10, FRONT_DOOR_C), (5.75, FRONT_DOOR_C), (4.55, FRONT_DOOR_C), (4.55, 1.15), (3.16, 1.15),
    (1.20, 1.25), (-2.05, 1.25), (-4.60, 1.25), (-5.20, -0.25),
    (-2.05, -1.25), (0.38, -1.25), (0.38, -3.20), (0.38, ALLEY_DOOR_C), (-1.90, ALLEY_DOOR_C),
]
LINKS = '1-2,2-3,3-4,4-5,5-6,6-7,7-8,8-9,7-10,10-11,11-12,12-13,13-14'
EXITS = [(12.0, -9.5), (16.0, -11.5)]
SPOTS = [(5, 180), (6, 180), (7, 180), (8, 0)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, KY0, F - 0.3), *local(VX1, Y1, 1.9))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.CafeCarson]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.CafeCarson]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=198, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(0.0, 0.5), *local(*CLERK, F + 1.0), turn(0), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(180))

# Two permanent locals: a seated diner guest on booth 2's north bench (looking +x south) and a cook at the grill!
CROWD = [
    (158, (BOOTH_XS[1] - 0.62, Y1 - 0.66), 270, 'PED, SEAT_idle'),
    (161, (2.15, KY0 + 1.25), 180, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.CafeCarson]\nRadius=45\nCenter=%s\n' % node(0.0, 0.5) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(8.60, FRONT_DOOR_C, F + 0.4)
p.opening((VX1, FRONT_DOOR_OPEN[0], F), (6.555, FRONT_DOOR_OPEN[1], FRONT_DOOR_OPEN_TOP), axis=0)
p.opening((-0.445, ALLEY_DOOR_OPEN[0], F), (KX0, ALLEY_DOOR_OPEN[1], ALLEY_DOOR_OPEN_TOP), axis=0)
p.opening((EWIN_X[0], Y1, EWIN_BOT), (EWIN_X[1], 3.875, EWIN_TOP), axis=1)
p.opening((X1, FWIN_Y[0], FWIN_BOT), (5.523, FWIN_Y[1], FWIN_TOP), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (5.55, FRONT_DOOR_C),
    'alley door inside': (0.45, ALLEY_DOOR_C),
    'counter till': PAY,
    'counter center': (0.80, 1.15),
    'behind counter': CLERK,
    'coffee station': (-1.50, -1.10),
    'jukebox': (-4.10, -1.00),
    'booth 1': (BOOTH_XS[0], 1.75),
    'booth 2': (BOOTH_XS[1], 1.75),
    'booth 3': (BOOTH_XS[2], 1.75),
    'booth 4': (BOOTH_XS[3], 1.75),
    'table 1': (-5.40, 2.05),
    'table 2': (-5.40, -0.25),
    'kitchen doorway': (0.38, -1.50),
    'kitchen center': (2.20, -3.55),
    'kitchen grill': (2.15, -3.95),
    'kitchen sink': (3.40, -3.95),
    'kitchen shelves': (4.20, -3.18),
}.items()}

EYES = [local(*q) for q in (
    (5.55, FRONT_DOOR_C, F + 1.55), (4.2, 1.2, F + 1.55), (1.0, 1.2, F + 1.55),
    (-2.0, 1.2, F + 1.55), (-5.0, 1.0, F + 1.55), (-5.2, -0.4, F + 1.55),
    (2.6, -1.48, F + 1.55), (-0.8, -1.45, F + 1.55), (0.4, -3.4, F + 1.55),
    (2.2, -3.4, F + 1.55), (3.8, -3.4, F + 1.55), (1.0, -3.9, F + 1.55),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((18.5, -0.5, 0.8), (5.5, -0.5, -0.2), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-0.6, -0.8, 17.5), (-0.6, -0.78, -1.5), (1280, 800), 54, cut=B.position[2] + 0.22)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((5.0, 1.55, F + 1.60), (-2.2, -0.25, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-6.0, 1.20, F + 1.62), (2.4, -0.20, F + 1.15), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    kitchen = look((0.25, -3.35, F + 1.50), (3.8, -4.15, F + 0.95), (1280, 800), 80)
    kitchen.save(os.path.join(folder, 'kitchen.png'))
    parking = look((0.0, 15.0, 0.8), (0.0, 3.8, -0.4), (1280, 800), 62)
    parking.save(os.path.join(folder, 'parking.png'))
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
