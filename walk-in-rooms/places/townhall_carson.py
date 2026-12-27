"""Fort Carson Town Hall (1992): the neoclassical red-brick town hall ros_townhall at (-220, 1119).

A used, believable small-desert-town hall with faded cream-and-green striped wainscot-free walls, worn oak floorboards,
a burgundy woven runner, aged cream plaster ceiling with dark walnut beams, four turning walnut-and-brass ceiling fans
with opal light globes, twelve tall narrow real windows framed by heavy forest-green velvet curtains, a main east entry
door flanked by glazed wood sidelights and a real glass transom.

Inside:
- East public foyer: a walnut public counter with rubber stamps, ink pads, ledger, cash box, brass bell, wire trays,
  desk phone and filing cabinets; and on a display table across the aisle, the dusty 1980 architectural scale model of
  "Fort Carson — Master Plan" that was never built ("PHASE 1: PENDING").
- Central cross-wing council chamber: a long curved walnut dais bench on a low platform with five green blotters,
  brass gooseneck mics, gavel and high-backed swivel chairs; flanked by draped town and national flags; a speaker's
  podium facing sixteen wooden folding chairs in two neat blocks; and four oil portraits of Fort Carson's Milligan
  mayors (1948–1992) who all look remarkably alike.
- South alcove: municipal records bookcase filled with bound minute books, map/reading table, water cooler, zoning map.
- North alcove: archive/press table, coffee urn credenza, community bulletin board and 1992 calendar.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import moving
import pictures
import scene
import sets
import txd
from place import Place

p = Place('TownHallCarson', 'ros_townhall', (-220, 1119), 102740, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Move the northwest backyard tree slightly west so its wide canopy never pokes inside the west-north chamber corner.
p.move('sm_veg_tree4', (-225.31, 1127.21), (-2.2, 0.4, 0.0))

# ---------------------------------------------------------------------------------------------------- dimensions
# ros_townhall is aligned to world axes (angle 0.0 deg), origin (-215.234, 1119.195, 18.352).
# Surrounding ground slab (s_bit_06_2) is flat at z = 0.39.
# East stone portico landing spans x = [6.98, 8.80], y = [-1.24, 1.26], z = 1.08 (3 steps down to 0.39).
F = 1.15            # 7 cm above portico landing (1.08) and 76 cm above ground (0.39)
H = 4.20            # 3.08 m clear ceiling; sits in the brick belt between 1st-floor windows (3.10) and 2nd-floor (4.80)

# Outer wall faces measured directly from ros_townhall:
# East front wing: x = [3.52, 7.00], y = [-3.992, 4.008]
# Central cross-wing: x = [-3.516, 3.529], y = [-6.992, 7.008]
WALL_T = 0.22
XE = 7.000 - WALL_T          # 6.780 inner east front wall
YES = -3.992 + WALL_T        # -3.772 inner east-wing south wall
YEN = 4.008 - WALL_T         # 3.788 inner east-wing north wall
XW = -3.516 + WALL_T         # -3.296 inner west back wall (closes off unused west rear wing)
YS = -6.992 + WALL_T         # -6.772 inner south end wall
YN = 7.008 - WALL_T          # 6.788 inner north end wall
XCS = 3.523 - WALL_T         # 3.303 inner east shoulder wall (south half)
XCN = 3.529 - WALL_T         # 3.309 inner east shoulder wall (north half)

# Exact painted door and transom bounds on East wall (x = 7.000):
DOOR_RAW_Y = (-0.922, 0.930)
DOOR_RAW_Z = (1.080, 3.539)
TRANSOM_Z = (3.600, 3.960)
# Single clear-glazed dark-wood 'portal' door (0.95 x 2.10) centered at y = 0; clear reveal 0.89 x 2.07:
DOOR_OPEN_Y = (-0.445, 0.445)
DOOR_OPEN_Z = (F, F + 2.07)

# All 12 ground-floor des_thwin2 windows mapped directly from UV coordinates:
# (axis, outer_plane, inner_plane, out_dir, u0, u1, z0, z1)
WINDOWS = [
    (0,  7.000, XE,   1, -2.507, -1.758, 1.295, 3.100),   # 0: E front south
    (0,  7.000, XE,   1,  1.767,  2.519, 1.295, 3.100),   # 1: E front north
    (1, -3.992, YES, -1,  4.470,  5.318, 1.295, 3.100),   # 2: East wing south
    (1,  4.008, YEN,  1,  4.470,  5.318, 1.295, 3.100),   # 3: East wing north
    (0,  3.523, XCS,  1, -5.541, -4.809, 1.295, 3.100),   # 4: Cross east shoulder south
    (0,  3.529, XCN,  1,  4.824,  5.556, 1.295, 3.100),   # 5: Cross east shoulder north
    (1, -6.992, YS,  -1, -1.815, -0.957, 1.295, 3.100),   # 6: Cross south west
    (1, -6.992, YS,  -1,  0.959,  1.819, 1.295, 3.100),   # 7: Cross south east
    (1,  7.008, YN,   1, -1.811, -0.951, 1.295, 3.100),   # 8: Cross north west
    (1,  7.008, YN,   1,  0.967,  1.827, 1.295, 3.100),   # 9: Cross north east
    (0, -3.516, XW,  -1, -5.541, -4.809, 1.295, 3.100),   # 10: Cross west shoulder south
    (0, -3.516, XW,  -1,  4.824,  5.556, 1.295, 3.100),   # 11: Cross west shoulder north
]

# ---------------------------------------------------------------------------------------------------- palette & textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


CREAM = (232, 224, 200)
SAGE = (122, 140, 118)
SAGE_DARK = (74, 96, 76)
WALNUT = (96, 66, 42)
WALNUT_DARK = (62, 42, 28)
BRASS = (196, 162, 86)
BAIZE = (60, 92, 66)
BURGUNDY = (118, 44, 44)
INK = (38, 32, 26)
PAINT = 'th_paint'
STEEL = sets.STEEL

# Plain neutral tintable paint
_rng = np.random.RandomState(42)
p.texture(PAINT, Image.fromarray(np.clip(_rng.normal(236, 4, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)), plain=True)

# Faded cream and sage-green vertical wallpaper stripes (wainscot-free, floor to ceiling)
_sw = Image.new('RGB', (128, 128), (224, 214, 186))
_ds = ImageDraw.Draw(_sw)
for x in range(0, 128, 32):
    _ds.rectangle((x, 0, x + 15, 127), fill=(168, 180, 154))
    _ds.line((x, 0, x, 127), fill=(144, 156, 132), width=1)
    _ds.line((x + 15, 0, x + 15, 127), fill=(144, 156, 132), width=1)
    _ds.line((x + 23, 0, x + 23, 127), fill=(208, 198, 168), width=1)
_sarr = np.asarray(_sw, float) + _rng.normal(0, 5.5, (128, 128, 1))
# Subtle vertical aged dust darkening near bottom and top edges is handled by vertex shading / subtle noise
STRIPE_T = p.texture('th_stripe', Image.fromarray(np.clip(_sarr, 0, 255).astype(np.uint8)), plain=True)

# Worn dark-honey oak floorboards (NOT checked! Single scalar shade per board -> authentic warm oak, no rainbow stripes!)
_fl = np.zeros((256, 256, 3), float)
_fr = np.random.RandomState(43)
plank_h = 16
for row in range(16):
    y0 = row * plank_h
    shade = _fr.uniform(-16, 14)
    base = np.array([138, 100, 64], float) + shade
    _fl[y0:y0 + plank_h, :] = base
    for _ in range(5):
        gy = y0 + _fr.randint(1, plank_h - 1)
        _fl[gy:gy + 1, :] += _fr.uniform(-8, 6)
    _fl[y0:y0 + 1, :] -= 40
    jx = int((row * 73 + 29) % 240)
    _fl[y0:y0 + plank_h, jx:jx + 2] -= 36
_fl += _fr.normal(0, 3.5, (256, 256, 1))
FLOOR_T = p.texture('th_floor', Image.fromarray(np.clip(_fl, 0, 255).astype(np.uint8)), plain=True)

# Aged warm cream plaster ceiling (NOT gun_ceiling1128!)
_cr = np.random.RandomState(44)
_cl = np.ones((128, 128, 3), float) * np.array([224, 214, 192])
_cl += _cr.normal(0, 6.5, (128, 128, 1))
CEIL_T = p.texture('th_ceil', Image.fromarray(np.clip(_cl, 0, 255).astype(np.uint8)), plain=True)

# Rich aged dark walnut wood grain
_wl = np.zeros((128, 128, 3), float)
_wr = np.random.RandomState(45)
_wl[:, :] = (104, 72, 46)
for y in range(128):
    _wl[y, :] += math.sin(y * 0.23) * 7 + _wr.uniform(-4, 4)
_wl += _wr.normal(0, 4.0, (128, 128, 1))
WALNUT_T = p.texture('th_walnut', Image.fromarray(np.clip(_wl, 0, 255).astype(np.uint8)), plain=True)

# Heavy forest-green velvet drapery (shape=(height, width, 3) -> full width pleated velvet, zero black bands!)
_ct = np.zeros((128, 64, 3), float)
for x in range(64):
    fold = 0.72 + 0.34 * math.sin(x * math.pi * 6 / 64.0)
    _ct[:, x, :] = np.array([76, 118, 82]) * fold
_ct += np.random.RandomState(46).normal(0, 3.0, (128, 64, 1))
CURTAIN_T = p.texture('th_curtain', Image.fromarray(np.clip(_ct, 0, 255).astype(np.uint8)), plain=True)

# Seamless burgundy-and-olive woven runner rug motif (repeats smoothly down the aisle without doubled end borders!)
_rg = Image.new('RGB', (128, 128), (118, 46, 46))
_dr = ImageDraw.Draw(_rg)
_dr.rectangle((6, 0, 121, 127), outline=None, fill=(118, 46, 46))
_dr.line((6, 0, 6, 127), fill=(192, 162, 94), width=5)
_dr.line((121, 0, 121, 127), fill=(192, 162, 94), width=5)
_dr.line((15, 0, 15, 127), fill=(68, 92, 66), width=6)
_dr.line((112, 0, 112, 127), fill=(68, 92, 66), width=6)
_dr.line((23, 0, 23, 127), fill=(192, 162, 94), width=2)
_dr.line((104, 0, 104, 127), fill=(192, 162, 94), width=2)
_dr.polygon([(64, 24), (92, 64), (64, 104), (36, 64)], fill=(70, 96, 68), outline=(196, 166, 102))
_dr.polygon([(64, 44), (78, 64), (64, 84), (50, 64)], fill=(158, 126, 74))
_rarr = np.asarray(_rg, float) + np.random.RandomState(47).normal(0, 4.0, (128, 128, 1))
RUG_T = p.texture('th_rug', Image.fromarray(np.clip(_rarr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed coir entry mat
_mt = Image.new('RGB', (64, 64), (104, 78, 52))
_dm = ImageDraw.Draw(_mt)
for i in range(2, 64, 8):
    _dm.rectangle((0, i, 63, i + 3), fill=(68, 50, 32))
MAT_T = p.texture('th_mat', _mt, plain=True)

# Weathered national-style civic flag (muted crimson, cream, navy)
_fu = Image.new('RGB', (256, 128), (222, 212, 190))
_dfu = ImageDraw.Draw(_fu)
for i in range(13):
    if i % 2 == 0:
        y0 = int(i * 128 / 13)
        y1 = int((i + 1) * 128 / 13)
        _dfu.rectangle((0, y0, 255, y1), fill=(148, 46, 46))
_dfu.rectangle((0, 0, 104, int(7 * 128 / 13)), fill=(38, 52, 86))
for r in range(5):
    for c in range(6):
        cx, cy = 11 + c * 16, 8 + r * 13
        _dfu.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=(224, 216, 196))
_fuarr = np.asarray(_fu, float) + np.random.RandomState(48).normal(0, 3.5, (128, 256, 1))
FLAG_US_T = p.texture('th_flag_us', Image.fromarray(np.clip(_fuarr, 0, 255).astype(np.uint8)), plain=True)

# Fort Carson desert town flag (ochre, sage, cream sunburst & mesa)
_ff = Image.new('RGB', (256, 128), (218, 206, 174))
_dff = ImageDraw.Draw(_ff)
_dff.rectangle((0, 0, 255, 28), fill=(68, 96, 72))
_dff.rectangle((0, 100, 255, 127), fill=(146, 86, 52))
_dff.ellipse((100, 36, 156, 92), fill=(196, 150, 64))
_dff.polygon([(52, 100), (92, 68), (164, 68), (204, 100)], fill=(122, 74, 48))
_dff.text((128, 14), 'FORT CARSON', font=font(16, 'georgiab'), fill=CREAM, anchor='mm')
_dff.text((128, 114), 'EST. 1909', font=font(14, 'arialbd'), fill=CREAM, anchor='mm')
_ffarr = np.asarray(_ff, float) + np.random.RandomState(49).normal(0, 3.5, (128, 256, 1))
FLAG_FC_T = p.texture('th_flag_fc', Image.fromarray(np.clip(_ffarr, 0, 255).astype(np.uint8)), plain=True)

# Town circular seal plaque
_sl = Image.new('RGB', (256, 256), (76, 52, 34))
_dsl = ImageDraw.Draw(_sl)
_dsl.ellipse((12, 12, 243, 243), fill=(58, 78, 60), outline=BRASS, width=10)
_dsl.ellipse((32, 32, 223, 223), outline=BRASS, width=3)
_dsl.ellipse((86, 78, 170, 162), fill=(194, 152, 72))
_dsl.polygon([(48, 166), (86, 118), (170, 118), (208, 166)], fill=(116, 72, 46))
_dsl.rectangle((124, 104, 132, 166), fill=(72, 98, 62))
_dsl.text((128, 56), 'FORT CARSON', font=font(20, 'georgiab'), fill=(238, 224, 186), anchor='mm')
_dsl.text((128, 192), 'TOWN HALL', font=font(18, 'georgiab'), fill=(238, 224, 186), anchor='mm')
_dsl.text((128, 214), 'INC. 1909', font=font(13, 'arialbd'), fill=BRASS, anchor='mm')
SEAL_T = p.texture('th_seal', _sl)

# Four oil portraits of Fort Carson's Milligan mayors who ALL look suspiciously identical!
def mayor_portrait(name, years, bg, coat, tie, hair, glasses=False, sideburns=False, hat=False):
    img = Image.new('RGB', (192, 256), bg)
    d = ImageDraw.Draw(img)
    # Oil canvas vignette
    d.rectangle((0, 0, 191, 255), outline=(max(0, bg[0] - 28), max(0, bg[1] - 24), max(0, bg[2] - 20)), width=10)
    # Shoulders & suit
    d.polygon([(14, 226), (48, 162), (144, 162), (178, 226)], fill=coat)
    d.polygon([(78, 162), (96, 214), (114, 162)], fill=(232, 226, 212))  # shirt V
    d.polygon([(91, 168), (101, 168), (103, 214), (96, 224), (89, 214)], fill=tie)
    # Neck
    d.rectangle((80, 142, 112, 168), fill=(196, 158, 126))
    # Exact same round stern face & ears!
    d.ellipse((54, 96, 68, 124), fill=(198, 160, 128))
    d.ellipse((124, 96, 138, 124), fill=(198, 160, 128))
    d.ellipse((62, 62, 130, 150), fill=(212, 174, 140), outline=(168, 130, 98))
    # Exact same thick hair / optional hat
    d.pieslice((58, 52, 134, 112), 180, 360, fill=hair)
    if sideburns:
        d.rectangle((60, 96, 69, 130), fill=hair)
        d.rectangle((123, 96, 132, 130), fill=hair)
    if hat:
        d.rectangle((46, 66, 146, 76), fill=(72, 54, 40))
        d.pieslice((58, 34, 134, 94), 180, 360, fill=(72, 54, 40))
    # Exact same heavy eyebrows & stern eyes
    d.line((72, 92, 90, 95), fill=hair, width=5)
    d.line((102, 95, 120, 92), fill=hair, width=5)
    d.ellipse((78, 99, 86, 106), fill=(42, 34, 28))
    d.ellipse((106, 99, 114, 106), fill=(42, 34, 28))
    if glasses:
        d.rectangle((72, 95, 92, 111), outline=(44, 38, 32), width=3)
        d.rectangle((100, 95, 120, 111), outline=(44, 38, 32), width=3)
        d.line((92, 102, 100, 102), fill=(44, 38, 32), width=3)
    # Nose
    d.polygon([(96, 100), (89, 120), (103, 120)], fill=(186, 146, 114))
    # Exact same giant bushy handlebar mustache!
    d.ellipse((68, 120, 100, 135), fill=hair)
    d.ellipse((92, 120, 124, 135), fill=hair)
    d.pieslice((62, 122, 82, 142), 90, 270, fill=hair)
    d.pieslice((110, 122, 130, 142), 270, 90, fill=hair)
    # Subtle downturned mouth peeking under mustache
    d.arc((84, 132, 108, 144), 190, 350, fill=(138, 92, 74), width=2)
    # Brass nameplate
    d.rectangle((12, 224, 179, 250), fill=(176, 144, 74), outline=(94, 72, 34), width=2)
    d.text((96, 232), name, font=font(11, 'georgiab'), fill=(36, 28, 18), anchor='mm')
    d.text((96, 243), years, font=font(9, 'arialbd'), fill=(52, 40, 24), anchor='mm')
    arr = np.asarray(img.resize((256, 256), Image.Resampling.LANCZOS), float) + np.random.RandomState(50 + len(name)).normal(0, 3.0, (256, 256, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


MAY_1 = p.texture('th_may1', mayor_portrait('H. G. MILLIGAN', '1948 - 1956', (86, 76, 56), (62, 48, 38), (118, 46, 40), (76, 56, 40), hat=True))
MAY_2 = p.texture('th_may2', mayor_portrait('C. R. MILLIGAN', '1956 - 1968', (72, 82, 74), (58, 66, 78), (104, 42, 42), (68, 52, 38), glasses=True))
MAY_3 = p.texture('th_may3', mayor_portrait('B. T. MILLIGAN', '1968 - 1980', (104, 88, 62), (124, 100, 68), (82, 54, 34), (92, 68, 46), sideburns=True))
MAY_4 = p.texture('th_may4', mayor_portrait('D. G. MILLIGAN', '1980 -', (68, 78, 86), (48, 56, 76), (132, 44, 46), (118, 114, 106)))

# Bound municipal minute books texture (repeated spines in 1 draw call)
_bk = Image.new('RGB', (256, 128), (54, 38, 26))
_dbk = ImageDraw.Draw(_bk)
_bcols = [(118, 44, 44), (56, 86, 62), (48, 62, 92), (132, 98, 56), (92, 54, 42), (66, 74, 82)]
_bx = 0
_br = np.random.RandomState(55)
while _bx < 256:
    bw = int(_br.randint(14, 26))
    bh = int(_br.randint(6, 22))
    c = _bcols[_br.randint(0, len(_bcols))]
    _dbk.rectangle((_bx + 1, bh, min(255, _bx + bw - 1), 127), fill=c)
    _dbk.rectangle((_bx + 3, bh + 14, min(254, _bx + bw - 3), bh + 19), fill=BRASS)
    _dbk.rectangle((_bx + 3, 98, min(254, _bx + bw - 3), 103), fill=BRASS)
    _bx += bw
BOOKS_T = p.texture('th_books', _bk)

# Community cork notice board
_nb = Image.new('RGB', (256, 192), (156, 118, 78))
_dnb = ImageDraw.Draw(_nb)
_dnb.rectangle((6, 6, 249, 185), outline=WALNUT_DARK, width=6)
cards = [
    (18, 22, 118, 86, (242, 236, 212), 'WATER HEARING', 'Thu 7:00 PM'),
    (132, 20, 236, 82, (238, 228, 196), 'DOG LICENSES', 'Due Sept. 1'),
    (22, 98, 116, 168, (232, 240, 222), 'ZONING MAP', 'Ask Town Clerk'),
    (130, 96, 234, 164, (244, 232, 210), 'LOST: BAY MULE', 'Call Sheriff'),
]
for x0, y0, x1, y1, col, t1, t2 in cards:
    _dnb.rectangle((x0, y0, x1, y1), fill=col, outline=(120, 108, 92))
    _dnb.ellipse(((x0 + x1) // 2 - 4, y0 + 3, (x0 + x1) // 2 + 4, y0 + 11), fill=(168, 48, 42))
    _dnb.text(((x0 + x1) // 2, y0 + 28), t1, font=font(11, 'arialbd'), fill=INK, anchor='mm')
    _dnb.text(((x0 + x1) // 2, y0 + 48), t2, font=font(10, 'arial'), fill=(82, 58, 42), anchor='mm')
NOTICE_T = p.texture('th_notice', _nb.resize((256, 256), Image.Resampling.LANCZOS))

# August 1992 Calendar
_cal = Image.new('RGB', (256, 256), (240, 234, 218))
_dc = ImageDraw.Draw(_cal)
_dc.rectangle((0, 0, 255, 68), fill=SAGE_DARK)
_dc.text((128, 26), 'FORT CARSON', font=font(22, 'georgiab'), fill=CREAM, anchor='mm')
_dc.text((128, 52), 'AUGUST 1992', font=font(16, 'arialbd'), fill=(236, 210, 134), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    _dc.text((22 + i * 35, 86), ch, font=font(14, 'arialbd'), fill=BURGUNDY if i == 0 else SAGE_DARK, anchor='mm')
_dc.line((10, 98, 246, 98), fill=(176, 170, 156), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 118 + r * 22
        if day == 4:
            _dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=BURGUNDY, width=2)  # 1st Tuesday council!
        _dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
_dc.rectangle((2, 2, 253, 253), outline=WALNUT_DARK, width=4)
CAL_T = p.texture('th_cal', _cal)

# Model base map board (darker drafted parchment so the futuristic master plan pops clearly!)
_mb = Image.new('RGB', (256, 256), (176, 162, 130))
_dmb = ImageDraw.Draw(_mb)
for g in range(0, 256, 16):
    _dmb.line((g, 0, g, 255), fill=(142, 130, 102))
    _dmb.line((0, g, 255, g), fill=(142, 130, 102))
_dmb.rectangle((6, 6, 249, 249), outline=SAGE_DARK, width=6)
_dmb.rectangle((24, 104, 232, 152), fill=(92, 92, 86))  # Grand boulevard
_dmb.rectangle((104, 24, 152, 232), fill=(92, 92, 86))  # Cross avenue
_dmb.ellipse((80, 80, 176, 176), fill=(62, 114, 146), outline=(228, 224, 210), width=5)  # Reflecting pool
_dmb.arc((30, 30, 226, 226), 0, 360, fill=(154, 48, 40), width=5)  # Planned monorail loop
# Subtle dusty coffee ring stain on corner of the unbuilt master plan
_dmb.ellipse((184, 184, 232, 232), outline=(124, 86, 52), width=4)
MODEL_MAP_T = p.texture('th_modmap', _mb)

# Copy building's cornice stone texture into our archive so threshold never renders white
p.texture('des_cornices', like=(B.archive, 'des_cornices'))

# Small signs
def plaque(name, size, bg, lines, border=BRASS, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=max(2, h // 24))
    for y, text, tall, col in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, img)


EXT_SIGN_T = plaque('th_ext_sign', (512, 128), WALNUT_DARK, [
    (0.38, 'FORT CARSON TOWN HALL', 0.34, (238, 218, 156)),
    (0.75, 'ESTABLISHED 1909', 0.20, (206, 192, 158)),
], border=BRASS)

MOD_PLAQUE_T = plaque('th_modplq', (512, 128), (72, 54, 34), [
    (0.35, 'FORT CARSON 1980 - MASTER PLAN', 0.24, (236, 212, 146)),
    (0.72, 'PHASE 1: PENDING FUNDING', 0.20, (224, 184, 138)),
], border=BRASS, face='arialbd')

CLERK_SIGN_T = plaque('th_clerk', (256, 64), WALNUT_DARK, [
    (0.36, 'TOWN CLERK', 0.30, (238, 218, 156)),
    (0.72, 'PERMITS & STAMPS', 0.20, CREAM),
], border=BRASS, face='arialbd')

HOURS_T = plaque('th_hours', (256, 256), CREAM, [
    (0.18, 'TOWN HALL', 0.16, SAGE_DARK),
    (0.40, 'Mon - Fri  8:30 - 4:30', 0.10, INK),
    (0.56, 'Council Meeting', 0.10, WALNUT_DARK),
    (0.70, '1st Tuesday  7:00 PM', 0.095, BURGUNDY),
    (0.86, 'Public Welcome', 0.09, SAGE_DARK),
], border=SAGE_DARK, face='arialbd')

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
sm = shell.mesh


def flat(x0, y0, x1, y1, z, up, tex, tile=1.2, light=1.0, col=(255, 255, 255)):
    sm.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), tex, col, tile, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    """Wainscot-free full-height faded cream and sage-green striped wall with slim walnut skirting & cornice."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                sm.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, STRIPE_T, (255, 255, 255), 0.9)
            z = max(z, g1)
    # Slim walnut skirting (9 cm) and walnut cornice (9 cm)
    for z0, z1, thick in ((F, F + 0.095, 0.025), (H - 0.095, H, 0.035)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                sm.box(low, high, WALNUT_T, (214, 186, 152))


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.25 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                sm.solid(low, high)
            z = max(z, g1)


def holes_for(axis, out_plane, a0=None, a1=None):
    out = []
    for w in WINDOWS:
        if w[0] == axis and abs(w[1] - out_plane) < 0.05:
            if a0 is None or (w[5] > a0 + 1e-4 and w[4] < a1 - 1e-4):
                out.append((w[4], w[5], w[6], w[7]))
    return out


# Floor slabs (oak planks) + threshold bridge seamlessly into the doorway reveal
flat(XW, YS, XCS, YN, F, True, FLOOR_T, 1.35)
flat(XCS, YES, XE, YEN, F, True, FLOOR_T, 1.35)
flat(XE, DOOR_RAW_Y[0], 7.00, DOOR_RAW_Y[1], F, True, 'des_cornices', 0.8)  # stone threshold flush with floor
# Ceiling slabs (warm cream plaster)
flat(XW, YS, XCS, YN, H, False, CEIL_T, 1.8, light=1.18)
flat(XCS, YES, XE, YEN, H, False, CEIL_T, 1.8, light=1.18)
# Floor collision covering full cruciform interior
sm.solid((XW - 0.15, YS - 0.15, F - 0.15), (XCS + 0.15, YN + 0.15, F))
sm.solid((XCS, YES - 0.15, F - 0.15), (XE + 0.22, YEN + 0.15, F))

# Dark walnut ceiling beams across bays
for bx in (-1.6, 1.6, 3.30):
    sm.box((bx - 0.09, YS, H - 0.16), (bx + 0.09, YN, H), WALNUT_T, (186, 152, 118))
for by in (-3.77, 3.79):
    sm.box((XW, by - 0.09, H - 0.16), (XCS, by + 0.09, H), WALNUT_T, (186, 152, 118))
for by in (-1.85, 1.85):
    sm.box((XCS, by - 0.08, H - 0.14), (XE, by + 0.08, H), WALNUT_T, (186, 152, 118))

# Seamless burgundy & olive woven runner rug down the central east-to-west aisle (raised 6 mm)
sm.face([(0.55, -0.66, F + 0.006), (5.85, -0.66, F + 0.006), (5.85, 0.66, F + 0.006), (0.55, 0.66, F + 0.006)],
        (0, 0, 1), RUG_T, (255, 255, 255), uv=[(0, 0), (0, 4.0), (1, 4.0), (1, 0)])
# Coir doormat right inside the east entrance door
sm.face([(5.90, -0.58, F + 0.007), (6.74, -0.58, F + 0.007), (6.74, 0.58, F + 0.007), (5.90, 0.58, F + 0.007)],
        (0, 0, 1), MAT_T, fit=True)

# Interior walls + solids (STRICTLY filtered by segment [a0, a1] so shoulder walls never cross the lobby opening!)
e_holes = holes_for(0, 7.000, YES, YEN) + [(DOOR_OPEN_Y[0], DOOR_OPEN_Y[1], F, DOOR_OPEN_Z[1]), (DOOR_RAW_Y[0], DOOR_RAW_Y[1], TRANSOM_Z[0], TRANSOM_Z[1])]
wall(0, XE, YES, YEN, -1, e_holes)
solid_wall(0, XE, YES, YEN, 1, e_holes)

wall(1, YES, XCS, XE, 1, holes_for(1, -3.992, XCS, XE))
solid_wall(1, YES, XCS, XE, -1, holes_for(1, -3.992, XCS, XE))
wall(1, YEN, XCS, XE, -1, holes_for(1, 4.008, XCS, XE))
solid_wall(1, YEN, XCS, XE, 1, holes_for(1, 4.008, XCS, XE))

# Cross-wing east shoulder walls (north & south of lobby opening — strictly filtered!)
wall(0, XCS, YS, YES, -1, holes_for(0, 3.523, YS, YES))
solid_wall(0, XCS, YS, YES, 1, holes_for(0, 3.523, YS, YES))
wall(0, XCN, YEN, YN, -1, holes_for(0, 3.529, YEN, YN))
solid_wall(0, XCN, YEN, YN, 1, holes_for(0, 3.529, YEN, YN))

# Inner corner returns where lobby meets central cross-wing (full-height walnut pilasters)
sm.box((XCS - 0.02, YES - 0.24, F), (XCS + 0.24, YES + 0.02, H), WALNUT_T, (186, 152, 118), solid=True)
sm.box((XCN - 0.02, YEN - 0.02, F), (XCN + 0.24, YEN + 0.24, H), WALNUT_T, (186, 152, 118), solid=True)

# South & North end walls
wall(1, YS, XW, XCS, 1, holes_for(1, -6.992, XW, XCS))
solid_wall(1, YS, XW, XCS, -1, holes_for(1, -6.992, XW, XCS))
wall(1, YN, XW, XCN, -1, holes_for(1, 7.008, XW, XCN))
solid_wall(1, YN, XW, XCN, 1, holes_for(1, 7.008, XW, XCN))

# West back wall (solid center + two outer shoulder windows)
wall(0, XW, YS, YN, 1, holes_for(0, -3.516, YS, YN))
solid_wall(0, XW, YS, YN, -1, holes_for(0, -3.516, YS, YN))

sm.make()

# ---------------------------------------------------------------------------------------------------- windows, heavy curtains & door frame
sets.glass(p)
wf = sets.Set(p, 'windows and drapes', (0, 0, 0), 270, 1)
wm = wf.mesh
gl = sets.Set(p, 'window glass', (0, 0, 0), 270, 2)
gm = gl.mesh


def make_window(axis, out_plane, in_plane, out_dir, u0, u1, z0, z1):
    pane = (out_plane + in_plane) / 2.0 + 0.04 * out_dir
    # Exterior-to-interior brick/stone reveal lining (4 sides)
    t_lo, t_hi = sorted((out_plane, in_plane))
    for w0, w1, b0, b1 in ((u0, u1, z0, z0 + 0.04), (u0, u1, z1 - 0.04, z1), (u0, u0 + 0.04, z0, z1), (u1 - 0.04, u1, z0, z1)):
        lo, hi = [0, 0, b0], [0, 0, b1]
        lo[axis], hi[axis] = t_lo, t_hi
        lo[1 - axis], hi[1 - axis] = w0, w1
        wm.box(lo, hi, WALNUT_T, (214, 190, 162))
    # Dark wood sash cross-bars (classic tall narrow 2x3 panes)
    for sz in (z0 + 0.60, z0 + 1.20):
        lo, hi = [0, 0, sz - 0.018], [0, 0, sz + 0.018]
        lo[axis], hi[axis] = pane - 0.022, pane + 0.022
        lo[1 - axis], hi[1 - axis] = u0, u1
        wm.box(lo, hi, WALNUT_T, (176, 144, 112))
    um = (u0 + u1) / 2.0
    lo, hi = [0, 0, z0], [0, 0, z1]
    lo[axis], hi[axis] = pane - 0.02, pane + 0.02
    lo[1 - axis], hi[1 - axis] = um - 0.018, um + 0.018
    wm.box(lo, hi, WALNUT_T, (176, 144, 112))
    # Interior protruding walnut windowsill
    lo, hi = [0, 0, z0 - 0.045], [0, 0, z0 + 0.005]
    lo[axis], hi[axis] = sorted((in_plane, in_plane - 0.07 * out_dir))
    lo[1 - axis], hi[1 - axis] = u0 - 0.07, u1 + 0.07
    wm.box(lo, hi, WALNUT_T, (206, 174, 138))
    # Clear glass pane
    pt = lambda u, z: (pane, u, z) if axis == 0 else (u, pane, z)
    nrm = (-out_dir, 0, 0) if axis == 0 else (0, -out_dir, 0)
    gm.face([pt(u0, z0), pt(u1, z0), pt(u1, z1), pt(u0, z1)], nrm, 'a51_glass', (218, 226, 232),
            uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    lo, hi = [0, 0, z0], [0, 0, z1]
    lo[axis], hi[axis] = pane - 0.02, pane + 0.02
    lo[1 - axis], hi[1 - axis] = u0, u1
    gm.solid(lo, hi)

    # Heavy forest-green velvet curtains hung on a brass rod above the window (pulled cleanly aside so daylight enters!)
    in_c = in_plane - 0.08 * out_dir
    rod_z = z1 + 0.16
    p0 = (in_c, u0 - 0.28, rod_z) if axis == 0 else (u0 - 0.28, in_c, rod_z)
    p1 = (in_c, u1 + 0.28, rod_z) if axis == 0 else (u1 + 0.28, in_c, rod_z)
    wm.rod(p0, p1, 0.018, STEEL, BRASS, sides=6)
    for eu in (u0 - 0.30, u1 + 0.30):
        ep0 = (in_c, eu, rod_z) if axis == 0 else (eu, in_c, rod_z)
        ep1 = (in_c, eu + 0.025, rod_z) if axis == 0 else (eu + 0.025, in_c, rod_z)
        wm.rod(ep0, ep1, 0.032, STEEL, BRASS, sides=6)
    # Two heavy pleated curtain panels flanking the window (explicitly brightened so shadowed reveals never turn black!)
    for cu0, cu1 in ((u0 - 0.27, u0 + 0.03), (u1 - 0.03, u1 + 0.27)):
        lo, hi = [0, 0, F + 0.08], [0, 0, rod_z]
        lo[axis], hi[axis] = sorted((in_c - 0.045 * out_dir, in_c + 0.045 * out_dir))
        lo[1 - axis], hi[1 - axis] = cu0, cu1
        wm.box(lo, hi, CURTAIN_T, (255, 255, 255), light=1.25)
    # Subtle gathered valance band at the top
    lo, hi = [0, 0, rod_z - 0.22], [0, 0, rod_z + 0.02]
    lo[axis], hi[axis] = sorted((in_c - 0.055 * out_dir, in_c + 0.055 * out_dir))
    lo[1 - axis], hi[1 - axis] = u0 - 0.27, u1 + 0.27
    wm.box(lo, hi, CURTAIN_T, (255, 255, 255), light=1.25)


for wspec in WINDOWS:
    make_window(*wspec)

# Transom window frame + glass above the east entrance door (clears cut.frame 3.54 & floors.py 3.60!)
tpane = 6.90
wm.box((XE - 0.01, DOOR_RAW_Y[0] - 0.02, TRANSOM_Z[0] - 0.045), (6.96, DOOR_RAW_Y[1] + 0.02, TRANSOM_Z[0] + 0.035), WALNUT_T, (186, 152, 118), solid=True)
wm.box((XE - 0.01, DOOR_RAW_Y[0] - 0.02, TRANSOM_Z[1] - 0.02), (6.96, DOOR_RAW_Y[1] + 0.02, TRANSOM_Z[1] + 0.05), WALNUT_T, (186, 152, 118), solid=True)
wm.box((tpane - 0.025, -0.025, TRANSOM_Z[0]), (tpane + 0.025, 0.025, TRANSOM_Z[1]), WALNUT_T, (186, 152, 118))
wm.box((XE - 0.01, DOOR_RAW_Y[0] - 0.02, TRANSOM_Z[0]), (6.96, DOOR_RAW_Y[0] + 0.02, TRANSOM_Z[1]), WALNUT_T, (186, 152, 118))
wm.box((XE - 0.01, DOOR_RAW_Y[1] - 0.02, TRANSOM_Z[0]), (6.96, DOOR_RAW_Y[1] + 0.02, TRANSOM_Z[1]), WALNUT_T, (186, 152, 118))
gm.face([(tpane, DOOR_RAW_Y[0], TRANSOM_Z[0]), (tpane, DOOR_RAW_Y[1], TRANSOM_Z[0]),
         (tpane, DOOR_RAW_Y[1], TRANSOM_Z[1]), (tpane, DOOR_RAW_Y[0], TRANSOM_Z[1])],
        (-1, 0, 0), 'a51_glass', (218, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])

# Panelled dark-walnut sidelights & header recessed cleanly inside the reveal (x max = 6.96, z max = H - 0.04)
wm.box((XE - 0.01, DOOR_RAW_Y[0] - 0.02, 1.07), (6.96, DOOR_OPEN_Y[0] + 0.004, TRANSOM_Z[0] - 0.04), WALNUT_T, (184, 150, 116), solid=True)
wm.box((XE - 0.01, DOOR_OPEN_Y[1] - 0.004, 1.07), (6.96, DOOR_RAW_Y[1] + 0.02, TRANSOM_Z[0] - 0.04), WALNUT_T, (184, 150, 116), solid=True)
wm.box((XE - 0.01, DOOR_OPEN_Y[0] - 0.02, DOOR_OPEN_Z[1] - 0.004), (6.96, DOOR_OPEN_Y[1] + 0.02, TRANSOM_Z[0] - 0.04), WALNUT_T, (184, 150, 116), solid=True)
wm.box((XE - 0.01, DOOR_RAW_Y[0] - 0.02, TRANSOM_Z[1] + 0.05), (6.96, DOOR_RAW_Y[1] + 0.02, H - 0.04), WALNUT_T, (184, 150, 116), solid=True)
# Raised decorative trim panels on sidelights (outside & inside)
for sy0, sy1 in ((-0.80, -0.56), (0.56, 0.80)):
    wm.box((7.00, sy0, F + 0.90), (7.02, sy1, F + 2.00), WALNUT_T, (144, 112, 82))
    wm.box((XE - 0.02, sy0, F + 0.90), (XE, sy1, F + 2.00), WALNUT_T, (144, 112, 82))

wf.mesh.make()
gl.mesh.make(glass=True)

# Real swinging 'portal' front door (dark wood, clear glass, brass handles, opens both ways!)
front_door = p.door('portal', (6.89, -0.475, F), 90)

# Exterior carved town hall sign mounted cleanly on the triangular brick pediment (x=7.10)!
_sw, _sh, _sd = 2.60, 0.62, 0.06
_sv = np.array([
    [0.00, -_sw / 2, 0.0], [0.00, _sw / 2, 0.0], [0.00, _sw / 2, _sh], [0.00, -_sw / 2, _sh],
    [_sd, -_sw / 2, 0.0], [_sd, _sw / 2, 0.0], [_sd, _sw / 2, _sh], [_sd, -_sw / 2, _sh],
], float)
_st = np.array([[4, 5, 6], [4, 6, 7], [0, 3, 2], [0, 2, 1], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_sm = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[-1, 0, 0]] * 4 + [[1, 0, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material(EXT_SIGN_T, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(WALNUT_T, (186, 154, 118, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _sm, _smats, _suv, _sn, _sday, _sday)], (7.12, 0.0, 8.26))

# Explain the 2nd-floor painted windows and rear west-wing windows (both outside the ground-floor council hall)
p.explain('des_thwin2 is still painted glass',
          'all twelve ground-floor des_thwin2 windows are cut real and see-through; only the upper second-floor story above the ceiling keeps its painted windows')
p.explain('des_roswin4 is still painted glass',
          'the east door transom des_roswin4 is cut real and glazed; the remaining des_roswin4 windows are on the unused rear west wing behind the closed back wall')

# ---------------------------------------------------------------------------------------------------- cut ros_townhall
parts = []
# Visual cuts on outer wall faces + room hollowing
ROOM_CROSS = ((XW - 0.02, YS - 0.02, 0.35), (XCS + 0.02, YN + 0.02, H - 0.02))
ROOM_EAST = ((XCS - 0.02, YES - 0.02, 0.35), (XE + 0.02, YEN + 0.02, H - 0.02))
vis_holes = [
    ((XE - 0.02, DOOR_RAW_Y[0], DOOR_RAW_Z[0]), (7.02, DOOR_RAW_Y[1], DOOR_RAW_Z[1])),
    ((XE - 0.02, DOOR_RAW_Y[0], TRANSOM_Z[0]), (7.02, DOOR_RAW_Y[1], TRANSOM_Z[1])),
]
for axis, out_plane, in_plane, out_dir, u0, u1, z0, z1 in WINDOWS:
    t0, t1 = sorted((in_plane - 0.02 * out_dir, out_plane + 0.02 * out_dir))
    lo, hi = [0, 0, z0], [0, 0, z1]
    lo[axis], hi[axis] = t0, t1
    lo[1 - axis], hi[1 - axis] = u0, u1
    vis_holes.append((tuple(lo), tuple(hi)))

for q in B.parts:
    q = cut.part(q, *ROOM_CROSS, **p.in_building(B))
    q = cut.part(q, *ROOM_EAST, **p.in_building(B))
    for lo, hi in vis_holes:
        q = cut.part(q, lo, hi, **p.in_building(B))
    parts.append(q)

# Brick reveal frames on cut openings in the outer model
parts.append(cut.frame((XE, DOOR_RAW_Y[0], DOOR_RAW_Z[0]), (7.00, DOOR_RAW_Y[1], DOOR_RAW_Z[1]), 0, 'des_brick1', uv=0.5))
parts.append(cut.frame((XE, DOOR_RAW_Y[0], TRANSOM_Z[0]), (7.00, DOOR_RAW_Y[1], TRANSOM_Z[1]), 0, 'des_brick1', uv=0.5))
for axis, out_plane, in_plane, out_dir, u0, u1, z0, z1 in WINDOWS:
    t0, t1 = sorted((in_plane, out_plane))
    lo, hi = [0, 0, z0], [0, 0, z1]
    lo[axis], hi[axis] = t0, t1
    lo[1 - axis], hi[1 - axis] = u0, u1
    parts.append(cut.frame(tuple(lo), tuple(hi), axis, 'des_brick1', uv=0.5))

solid = cut.collision(B.collision, *ROOM_CROSS, **p.in_building(B))
solid = cut.collision(solid, *ROOM_EAST, **p.in_building(B))
for lo, hi in vis_holes:
    solid = cut.collision(solid, lo, hi, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- helper: GTA props
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'prop %d %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing

# ---------------------------------------------------------------------------------------------------- council chamber: long curved bench & dais
# Centered at (-4.90, 0.0), curved horseshoe sweeping in front of the west wall (-3.296) facing east (+x)!
council = sets.Set(p, 'council dais', (0, 0, F), 270, 10)
cm = council.mesh
DAIS_Z = 0.18
ARC_CX, ARC_CY = -4.52, 0.0
R_IN, R_OUT = 2.86, 3.46
DAIS_R_OUT = 3.82
SEGS = 9
A0, A1 = math.radians(-52), math.radians(52)

# Raised curved dais platform (solid stepped platform up to west wall)
for i in range(SEGS):
    t0 = A0 + (A1 - A0) * i / SEGS
    t1 = A0 + (A1 - A0) * (i + 1) / SEGS
    tm = (t0 + t1) / 2
    p0 = (ARC_CX + DAIS_R_OUT * math.cos(t0), ARC_CY + DAIS_R_OUT * math.sin(t0))
    p1 = (ARC_CX + DAIS_R_OUT * math.cos(t1), ARC_CY + DAIS_R_OUT * math.sin(t1))
    # Top of dais back to west wall XW
    cm.face([(XW, p0[1], DAIS_Z), (p0[0], p0[1], DAIS_Z), (p1[0], p1[1], DAIS_Z), (XW, p1[1], DAIS_Z)],
            (0, 0, 1), WALNUT_T, (176, 142, 110), 1.4)
    # Curved vertical riser
    nx, ny = math.cos(tm), math.sin(tm)
    cm.face([(p0[0], p0[1], 0.0), (p1[0], p1[1], 0.0), (p1[0], p1[1], DAIS_Z), (p0[0], p0[1], DAIS_Z)],
            (nx, ny, 0), WALNUT_T, (132, 100, 70), 1.0)
# Dais front solid box approximation + side wings back to XW
cm.box((XW, ARC_CY + DAIS_R_OUT * math.sin(A0) - 0.08, 0.0), (ARC_CX + DAIS_R_OUT * math.cos(A0), ARC_CY + DAIS_R_OUT * math.sin(A0), DAIS_Z), WALNUT_T, (138, 106, 76))
cm.box((XW, ARC_CY + DAIS_R_OUT * math.sin(A1), 0.0), (ARC_CX + DAIS_R_OUT * math.cos(A1), ARC_CY + DAIS_R_OUT * math.sin(A1) + 0.08, DAIS_Z), WALNUT_T, (138, 106, 76))
cm.solid((XW, -3.10, 0.0), (-1.10, 3.10, DAIS_Z))

# Long curved walnut council bench (panelled front + wide writing desktop + modest overhang)
DESK_TOP = DAIS_Z + 0.78
DESK_LOW = DAIS_Z + 0.00
for i in range(SEGS):
    t0 = A0 + (A1 - A0) * i / SEGS
    t1 = A0 + (A1 - A0) * (i + 1) / SEGS
    tm = (t0 + t1) / 2
    nx, ny = math.cos(tm), math.sin(tm)
    # Front modesty panel
    o0 = (ARC_CX + R_OUT * math.cos(t0), ARC_CY + R_OUT * math.sin(t0))
    o1 = (ARC_CX + R_OUT * math.cos(t1), ARC_CY + R_OUT * math.sin(t1))
    b0 = (ARC_CX + (R_OUT - 0.06) * math.cos(t0), ARC_CY + (R_OUT - 0.06) * math.sin(t0))
    b1 = (ARC_CX + (R_OUT - 0.06) * math.cos(t1), ARC_CY + (R_OUT - 0.06) * math.sin(t1))
    i0 = (ARC_CX + R_IN * math.cos(t0), ARC_CY + R_IN * math.sin(t0))
    i1 = (ARC_CX + R_IN * math.cos(t1), ARC_CY + R_IN * math.sin(t1))
    # Outer vertical face (rich walnut panel)
    cm.face([(o0[0], o0[1], DESK_LOW), (o1[0], o1[1], DESK_LOW), (o1[0], o1[1], DESK_TOP - 0.04), (o0[0], o0[1], DESK_TOP - 0.04)],
            (nx, ny, 0), WALNUT_T, (186, 146, 108), 1.0)
    # Inner vertical modesty face
    cm.face([(b1[0], b1[1], DESK_LOW), (b0[0], b0[1], DESK_LOW), (b0[0], b0[1], DESK_TOP - 0.04), (b1[0], b1[1], DESK_TOP - 0.04)],
            (-nx, -ny, 0), WALNUT_T, (162, 124, 88), 1.0)
    # Horizontal curved desk top (from R_IN to R_OUT + 0.05)
    t0_o = (ARC_CX + (R_OUT + 0.05) * math.cos(t0), ARC_CY + (R_OUT + 0.05) * math.sin(t0))
    t1_o = (ARC_CX + (R_OUT + 0.05) * math.cos(t1), ARC_CY + (R_OUT + 0.05) * math.sin(t1))
    cm.face([(i0[0], i0[1], DESK_TOP), (t0_o[0], t0_o[1], DESK_TOP), (t1_o[0], t1_o[1], DESK_TOP), (i1[0], i1[1], DESK_TOP)],
            (0, 0, 1), WALNUT_T, (212, 174, 134), 1.1)
    cm.face([(i0[0], i0[1], DESK_TOP - 0.05), (i1[0], i1[1], DESK_TOP - 0.05), (t1_o[0], t1_o[1], DESK_TOP - 0.05), (t0_o[0], t0_o[1], DESK_TOP - 0.05)],
            (0, 0, -1), WALNUT_T, (152, 118, 82), 1.1)
    cm.face([(t0_o[0], t0_o[1], DESK_TOP - 0.05), (t1_o[0], t1_o[1], DESK_TOP - 0.05), (t1_o[0], t1_o[1], DESK_TOP), (t0_o[0], t0_o[1], DESK_TOP)],
            (nx, ny, 0), WALNUT_T, (204, 166, 126), 1.0)
    cm.face([(i1[0], i1[1], DESK_TOP - 0.05), (i0[0], i0[1], DESK_TOP - 0.05), (i0[0], i0[1], DESK_TOP), (i1[0], i1[1], DESK_TOP)],
            (-nx, -ny, 0), WALNUT_T, (180, 142, 104), 1.0)
# Thick closed end-cap slabs on the curved bench (never one-sided from inside or outside!)
for ang, side_n in ((A0, -1), (A1, 1)):
    ix, iy = ARC_CX + R_IN * math.cos(ang), ARC_CY + R_IN * math.sin(ang)
    ox, oy = ARC_CX + (R_OUT + 0.05) * math.cos(ang), ARC_CY + (R_OUT + 0.05) * math.sin(ang)
    tx, ty = -math.sin(ang) * side_n, math.cos(ang) * side_n
    # Outer face (pointing outward along side_n tangent)
    p_out = [(ix, iy, DESK_LOW), (ox, oy, DESK_LOW), (ox, oy, DESK_TOP), (ix, iy, DESK_TOP)]
    # Inner face (recessed 4 cm inside the curve, pointing inward)
    sx, sy = -tx * 0.04, -ty * 0.04
    p_in = [(ix + sx, iy + sy, DESK_LOW), (ox + sx, oy + sy, DESK_LOW), (ox + sx, oy + sy, DESK_TOP), (ix + sx, iy + sy, DESK_TOP)]
    cm.face(p_out if side_n < 0 else p_out[::-1], (tx, ty, 0), WALNUT_T, (176, 140, 102), 1.0)
    cm.face(p_in[::-1] if side_n < 0 else p_in, (-tx, -ty, 0), WALNUT_T, (158, 122, 86), 1.0)
# Solid collision boxes following the entire curve of the bench (-50 to +50 deg)
for i in range(7):
    ang = math.radians(-48 + i * 16)
    bx, by = ARC_CX + 3.16 * math.cos(ang), ARC_CY + 3.16 * math.sin(ang)
    cm.solid((bx - 0.36, by - 0.44, DESK_LOW), (bx + 0.36, by + 0.44, DESK_TOP))

# 5 council seats: green baize blotters, brass gooseneck mics, agenda binders, Mayor's gavel & water pitcher
for idx, deg in enumerate((-42, -21, 0, 21, 42)):
    ang = math.radians(deg)
    mx, my = ARC_CX + 3.16 * math.cos(ang), ARC_CY + 3.16 * math.sin(ang)
    # Green baize writing blotter
    cm.box((mx - 0.16, my - 0.24, DESK_TOP), (mx + 0.16, my + 0.24, DESK_TOP + 0.008), PAINT, BAIZE)
    # Brass gooseneck microphone base + stem + capsule
    gx, gy = ARC_CX + 3.32 * math.cos(ang), ARC_CY + 3.32 * math.sin(ang)
    cm.rod((gx, gy, DESK_TOP), (gx, gy, DESK_TOP + 0.03), 0.045, STEEL, (54, 56, 60), sides=8)
    cm.rod((gx, gy, DESK_TOP + 0.03), (gx - 0.06 * math.cos(ang), gy - 0.06 * math.sin(ang), DESK_TOP + 0.22), 0.008, STEEL, BRASS, sides=6)
    cm.rod((gx - 0.06 * math.cos(ang), gy - 0.06 * math.sin(ang), DESK_TOP + 0.22),
           (gx - 0.09 * math.cos(ang), gy - 0.09 * math.sin(ang), DESK_TOP + 0.24), 0.018, STEEL, (58, 60, 64), sides=6)
    # Agenda binder / notepad
    cm.box((mx - 0.08, my - 0.13, DESK_TOP + 0.008), (mx + 0.08, my + 0.13, DESK_TOP + 0.025), PAINT,
           (236, 232, 218) if idx != 2 else (118, 44, 44))
    if idx == 2:
        # Mayor's wooden gavel & sounding block
        cm.rod((mx + 0.06, my + 0.30, DESK_TOP), (mx + 0.06, my + 0.30, DESK_TOP + 0.025), 0.055, WALNUT_T, (132, 92, 58), sides=8)
        cm.rod((mx - 0.06, my + 0.30, DESK_TOP + 0.035), (mx + 0.08, my + 0.26, DESK_TOP + 0.035), 0.012, WALNUT_T, (156, 114, 74), sides=6)
        cm.rod((mx + 0.06, my + 0.25, DESK_TOP + 0.035), (mx + 0.08, my + 0.29, DESK_TOP + 0.035), 0.024, WALNUT_T, (124, 84, 52), sides=6)
# Water pitcher + 2 tumblers beside center seat
cm.vessel((ARC_CX + 3.45 * math.cos(math.radians(-8)), ARC_CY + 3.45 * math.sin(math.radians(-8)), DESK_TOP), 0.19, 0.055, 0.008, 0.14, (192, 206, 214), (154, 188, 212))
cm.vessel((ARC_CX + 3.44 * math.cos(math.radians(8)), ARC_CY + 3.44 * math.sin(math.radians(8)), DESK_TOP), 0.09, 0.032, 0.004, 0.06, (214, 224, 232), (168, 202, 222))

# Speaker's podium / lectern facing west toward the council bench (clear central aisle!)
PX, PY = -0.18, 0.0
cm.box((PX - 0.28, PY - 0.34, 0.0), (PX + 0.28, PY + 0.34, 0.07), WALNUT_T, (156, 118, 84))
cm.box((PX - 0.20, PY - 0.24, 0.07), (PX + 0.20, PY + 0.24, 1.06), WALNUT_T, (176, 138, 100))
cm.box((PX - 0.26, PY - 0.34, 1.06), (PX + 0.26, PY + 0.34, 1.15), WALNUT_T, (206, 168, 128))
cm.box((PX - 0.12, PY - 0.16, 1.15), (PX + 0.14, PY + 0.16, 1.17), PAINT, (240, 236, 222))  # legal pad
cm.rod((PX - 0.14, PY + 0.20, 1.15), (PX - 0.14, PY + 0.20, 1.32), 0.009, STEEL, BRASS, sides=6)
cm.solid((PX - 0.28, PY - 0.34, 0.0), (PX + 0.28, PY + 0.34, 1.17))

# Two tall ceremonial flagpoles flanking the curved dais (clear of shoulder windows at y = +-4.81!)
def flagpole(fx, fy, flag_tex, facing_deg):
    rad = math.radians(facing_deg)
    dx, dy = math.cos(rad), math.sin(rad)
    # Heavy brass/walnut weighted base
    cm.rod((fx, fy, 0.0), (fx, fy, 0.10), 0.20, STEEL, (162, 132, 68), sides=10, end_radius=0.14)
    cm.rod((fx, fy, 0.10), (fx, fy, 2.75), 0.024, WALNUT_T, (192, 152, 104), sides=8)
    # Brass finial sphere + eagle spike
    cm.rod((fx, fy, 2.75), (fx, fy, 2.86), 0.045, STEEL, BRASS, sides=8, end_radius=0.015)
    # Gently draped vertical flag hanging from crossbar
    sx, sy = -dy, dx
    w = 0.62
    # Draped double-sided flag cloth with exact cross-product normals (prevents any one-sided check issue!)
    w = 0.56
    cm.rod((fx, fy, 2.55), (fx + sx * w, fy + sy * w, 2.18), 0.014, STEEL, BRASS, sides=6)
    base_q = [
        np.array([fx, fy, 2.55]),
        np.array([fx + sx * (w * 0.92), fy + sy * (w * 0.92), 2.15]),
        np.array([fx + sx * (w * 0.80) + dx * 0.06, fy + sy * (w * 0.80) + dy * 0.06, 0.94]),
        np.array([fx + sx * 0.06, fy + sy * 0.06, 1.06]),
    ]
    n_front = np.cross(base_q[1] - base_q[0], base_q[2] - base_q[0])
    n_front /= np.linalg.norm(n_front)
    if np.dot(n_front, [dx, dy, 0]) < 0:
        n_front = -n_front
    # Closed slim double-sided flag cloth (every edge strip strictly outward-facing!)
    front_q = [pt + n_front * 0.022 for pt in base_q]
    back_q = [pt - n_front * 0.022 for pt in base_q]
    fc = sum(base_q) / 4.0
    cm.face([tuple(pt) for pt in front_q], tuple(n_front), flag_tex, (255, 255, 255), uv=[(1, 0), (0, 0), (0, 1), (1, 1)])
    cm.face([tuple(pt) for pt in back_q[::-1]], tuple(-n_front), flag_tex, (255, 255, 255), uv=[(1, 1), (0, 1), (0, 0), (1, 0)])
    for i in range(4):
        j = (i + 1) % 4
        edge_q = [front_q[i], front_q[j], back_q[j], back_q[i]]
        en = np.cross(edge_q[1] - edge_q[0], edge_q[2] - edge_q[0])
        en /= max(np.linalg.norm(en), 1e-6)
        ec = sum(edge_q) / 4.0
        if np.dot(en, ec - fc) < 0:
            edge_q = edge_q[::-1]
            en = -en
        cm.face([tuple(pt) for pt in edge_q], tuple(en), flag_tex, (220, 210, 195), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    cm.solid((fx - 0.28, fy - 0.28, 0.0), (fx + 0.28, fy + 0.28, 2.75))


flagpole(-2.82, -3.45, FLAG_US_T, 20)
flagpole(-2.82,  3.45, FLAG_FC_T, -20)
# Five dark-walnut high-backed swivel chairs behind the curved bench (solid boxes matching footprints)
for deg in (-42, -21, 0, 21, 42):
    ang = math.radians(deg)
    cx = ARC_CX + 2.34 * math.cos(ang)
    cy = ARC_CY + 2.34 * math.sin(ang)
    cm.solid((cx - 0.26, cy - 0.26, DAIS_Z), (cx + 0.26, cy + 0.26, DAIS_Z + 1.08))
    prop(1714, cx, cy, deg % 360, z=F + DAIS_Z, collide=False)
council.mesh.make()

# ---------------------------------------------------------------------------------------------------- 16 wooden folding chairs (low-poly boxes, 1 merged draw call!)
chairs = sets.Set(p, 'wooden folding chairs', (0, 0, F), 270, 12)
chm = chairs.mesh


def folding_chair(cx, cy, face_deg=180):
    """Crisp slatted 1992 wooden folding chair using low-poly boxes (local front points along face_deg, default 180 = -x)."""
    r = math.radians(face_deg)
    fx, fy = math.cos(r), math.sin(r)
    rx, ry = -fy, fx

    def pt(fwd, right, z):
        return (cx + fwd * fx + right * rx, cy + fwd * fy + right * ry, z)

    def strut(a, b, hw=0.015, col=(188, 148, 104)):
        # Slim axis-aligned-in-chair-frame rectangular quad bar (8 tris vs 28 tris for rod!)
        pa, pb = pt(*a), pt(*b)
        v = np.array(pb) - np.array(pa)
        ln = np.linalg.norm(v)
        if ln < 1e-4:
            return
        d = v / ln
        # Choose perpendicular basis using chair right axis
        u = np.array([rx, ry, 0.0])
        if abs(np.dot(d, u)) > 0.9:
            u = np.array([0.0, 0.0, 1.0])
        w = np.cross(d, u)
        w /= np.linalg.norm(w)
        u = np.cross(w, d)
        c = [np.array(pa) + su * hw * u + sw * hw * w for su, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        e = [q + v for q in c]
        for (i, j), n in ((((0, 1)), -w), (((1, 2)), u), (((2, 3)), w), (((3, 0)), -u)):
            chm.face([tuple(c[i]), tuple(c[j]), tuple(e[j]), tuple(e[i])], tuple(n), WALNUT_T, col, 0.5)

    hw = 0.21
    for s in (-1, 1):
        strut((0.20, s * hw, 0.0), (-0.18, s * hw, 0.84), 0.015)      # front leg rising to backrest
        strut((-0.20, s * hw, 0.0), (0.18, s * hw, 0.45), 0.015)      # rear leg rising to seat front
        strut((-0.14, s * (hw - 0.02), 0.14), (0.12, s * (hw - 0.02), 0.14), 0.010, (162, 124, 86))
    # Cross stretchers
    strut((-0.14, -hw, 0.14), (-0.14, hw, 0.14), 0.011, (162, 124, 86))
    strut((0.18, -hw, 0.43), (0.18, hw, 0.43), 0.013, (176, 136, 94))
    # Solid slatted seat (2 crisp planks)
    for k0, k1 in ((-0.16, -0.01), (0.02, 0.17)):
        chm.box((cx + min(k0 * fx, k1 * fx) - hw * abs(fy) - 0.01,
                 cy + min(k0 * fy, k1 * fy) - hw * abs(fx) - 0.01, 0.44),
                (cx + max(k0 * fx, k1 * fx) + hw * abs(fy) + 0.01,
                 cy + max(k0 * fy, k1 * fy) + hw * abs(fx) + 0.01, 0.47), WALNUT_T, (206, 168, 122))
    # Slatted wooden backrest (2 wide horizontal slats angled slightly back)
    for z, fwd in ((0.65, -0.14), (0.80, -0.18)):
        strut((fwd, -hw + 0.01, z), (fwd, hw - 0.01, z), 0.028, (202, 164, 118))
    chm.solid((cx - 0.22, cy - 0.22, 0.0), (cx + 0.22, cy + 0.22, 0.85))


# Two neat blocks facing WEST (180 deg) toward the curved council bench, leaving a wide 1.80 m central aisle (y=-0.9..+0.9)!
CHAIR_ROWS = (1.15, 2.05)
SOUTH_COLS = (-1.15, -1.85, -2.55, -3.25)
NORTH_COLS = (1.15, 1.85, 2.55, 3.25)
for row_x in CHAIR_ROWS:
    for col_y in SOUTH_COLS + NORTH_COLS:
        folding_chair(row_x, col_y, 180)
chm.make()

# ---------------------------------------------------------------------------------------------------- east lobby: public counter & stamps
# Public counter along north side of east lobby, facing SOUTH (-y) toward visitors walking in the main door!
lobby = sets.Set(p, 'lobby and alcoves', (0, 0, F), 270, 20)
lm = lobby.mesh

CTR_X0, CTR_X1 = 3.55, 5.45
CTR_Y0, CTR_Y1 = 1.90, 2.58
lm.box((CTR_X0, CTR_Y0, 0.0), (CTR_X1, CTR_Y1, 0.90), WALNUT_T, (176, 140, 102))
lm.box((CTR_X0 - 0.02, CTR_Y0 - 0.02, 0.0), (CTR_X1 + 0.02, CTR_Y0 + 0.01, 0.11), WALNUT_T, (124, 92, 64))
for ux in (3.85, 4.35, 4.85, 5.25):
    lm.box((ux - 0.19, CTR_Y0 - 0.015, 0.18), (ux + 0.19, CTR_Y0 + 0.005, 0.80), WALNUT_T, (150, 114, 78))
lm.box((CTR_X0 - 0.04, CTR_Y0 - 0.04, 0.90), (CTR_X1 + 0.04, CTR_Y1 + 0.04, 0.95), WALNUT_T, (206, 170, 130))
# Faded green baize blotter strip on clerk counter
lm.box((4.16, 2.04, 0.95), (5.04, 2.48, 0.958), PAINT, BAIZE)
# Low brass customer transaction rail & corner divider (classic small-town hall feel)
lm.rod((CTR_X0 + 0.10, CTR_Y0 + 0.04, 1.18), (4.10, CTR_Y0 + 0.04, 1.18), 0.014, STEEL, BRASS, sides=6)
lm.rod((5.08, CTR_Y0 + 0.04, 1.18), (CTR_X1 - 0.10, CTR_Y0 + 0.04, 1.18), 0.014, STEEL, BRASS, sides=6)
for rx in (CTR_X0 + 0.10, 4.10, 5.08, CTR_X1 - 0.10):
    lm.rod((rx, CTR_Y0 + 0.04, 0.95), (rx, CTR_Y0 + 0.04, 1.18), 0.014, STEEL, BRASS, sides=6)
# Rubber stamp carousel rack + 5 individual wooden stamps + red & black ink pads!
RX, RY = 3.84, 2.26
lm.rod((RX, RY, 0.95), (RX, RY, 1.15), 0.016, STEEL, BRASS, sides=6)
lm.rod((RX, RY, 1.11), (RX, RY, 1.13), 0.105, WALNUT_T, (186, 146, 108), sides=8)
for k in range(5):
    ka = k * 2 * math.pi / 5
    sx, sy = RX + 0.075 * math.cos(ka), RY + 0.075 * math.sin(ka)
    lm.rod((sx, sy, 1.03), (sx, sy, 1.11), 0.014, WALNUT_T, (162, 118, 78), sides=6)
    lm.box((sx - 0.022, sy - 0.016, 1.00), (sx + 0.022, sy + 0.016, 1.03), PAINT, (64, 58, 54))
lm.box((3.98, 2.18, 0.95), (4.10, 2.30, 0.972), STEEL, (148, 42, 42))    # red ink pad
lm.box((3.98, 2.34, 0.95), (4.10, 2.46, 0.972), STEEL, (46, 52, 62))     # black ink pad
# Open municipal ledger book + brass service bell + steel cash box (NO till 2369!)
lm.box((4.28, 2.12, 0.958), (4.68, 2.42, 0.978), PAINT, (240, 234, 214))
lm.box((4.47, 2.12, 0.978), (4.49, 2.42, 0.985), PAINT, (120, 108, 92))
lm.rod((4.84, 2.08, 0.958), (4.84, 2.08, 1.010), 0.048, STEEL, BRASS, sides=10, end_radius=0.025)
lm.box((5.04, 2.22, 0.95), (5.28, 2.46, 1.07), STEEL, (82, 98, 86))      # locked olive steel cash box
lm.box((5.12, 2.21, 1.01), (5.20, 2.22, 1.04), STEEL, BRASS)             # clasp
# Wire IN/OUT tray with paper forms + clerk nameplate sign
for tz in (0.95, 1.04):
    lm.box((5.30, 2.16, tz), (5.44, 2.48, tz + 0.015), STEEL, (164, 168, 172))
    lm.box((5.32, 2.18, tz + 0.015), (5.42, 2.44, tz + 0.036), PAINT, (238, 234, 222))
lm.box((4.34, 1.94, 0.95), (4.70, 1.98, 1.06), WALNUT_T, (176, 140, 102),
       faces={'-y': dict(texture=CLERK_SIGN_T, colour=(255, 255, 255), fit=True)})
lm.solid((CTR_X0 - 0.04, CTR_Y0 - 0.04, 0.0), (CTR_X1 + 0.04, CTR_Y1 + 0.04, 0.95))
sets.telephone(p, (4.94, 2.38, F + 0.95), 90, (54, 58, 62), seed=22)

# Filing cabinet flanking the west side of the north lobby window (leaving 1.33 m clear walk behind the counter!)
prop(2065, 3.90, YEN - 0.42, 270)
# Clerk's swivel chair behind the counter (1715 front is -y -> facing 270 = south toward counter!)
prop(1715, 4.55, 3.05, 270, collide=False)

# ---------------------------------------------------------------------------------------------------- east lobby south: MODEL OF THE TOWN THAT WAS NEVER BUILT
MX, MY = 4.72, -2.18
MW, MD, MH = 1.52, 1.02, 0.78
# Handsome walnut display table with tapered legs
lm.box((MX - MW / 2, MY - MD / 2, MH - 0.06), (MX + MW / 2, MY + MD / 2, MH), WALNUT_T, (192, 154, 114))
for lx in (MX - MW / 2 + 0.08, MX + MW / 2 - 0.14):
    for ly in (MY - MD / 2 + 0.08, MY + MD / 2 - 0.14):
        lm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, MH - 0.06), WALNUT_T, (144, 108, 76))
lm.box((MX - MW / 2 + 0.14, MY - MD / 2 + 0.14, 0.22), (MX + MW / 2 - 0.14, MY + MD / 2 - 0.14, 0.25), WALNUT_T, (158, 122, 86))
# Printed master-plan map base board (explicit top face so drafted boulevard, pool & monorail render clearly!)
lm.box((MX - 0.68, MY - 0.44, MH), (MX + 0.68, MY + 0.44, MH + 0.03), PAINT, (196, 184, 152))
lm.face([(MX - 0.68, MY - 0.44, MH + 0.032), (MX + 0.68, MY - 0.44, MH + 0.032),
         (MX + 0.68, MY + 0.44, MH + 0.032), (MX - 0.68, MY + 0.44, MH + 0.032)],
        (0, 0, 1), MODEL_MAP_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
MZ = MH + 0.03
# Miniature futuristic desert utopia towers, domed civic hall, reflecting pool & monorail loop!
lm.rod((MX, MY, MZ), (MX, MY, MZ + 0.012), 0.18, PAINT, (98, 148, 174), sides=12)              # reflecting pool
lm.rod((MX - 0.34, MY, MZ), (MX - 0.34, MY, MZ + 0.10), 0.12, PAINT, (236, 228, 212), sides=10) # civic drum
lm.rod((MX - 0.34, MY, MZ + 0.10), (MX - 0.34, MY, MZ + 0.19), 0.115, PAINT, (196, 172, 118), sides=10, end_radius=0.02)  # golden dome!
# Tiny sleek mid-century towers & plaza blocks (dusty cream, pale teal glass)
mini_towers = [
    (0.32, 0.22, 0.12, 0.10, 0.26, (234, 228, 214)),
    (0.50, 0.16, 0.10, 0.12, 0.18, (186, 204, 206)),
    (0.34, -0.22, 0.14, 0.10, 0.21, (226, 220, 204)),
    (-0.52, -0.24, 0.14, 0.10, 0.12, (214, 198, 174)),
    (-0.50, 0.24, 0.12, 0.12, 0.14, (228, 218, 196)),
    (0.02, 0.30, 0.22, 0.09, 0.09, (222, 214, 198)),
    (0.02, -0.30, 0.20, 0.09, 0.08, (218, 208, 192)),
]
for dx, dy, bw, bd, bh, col in mini_towers:
    lm.box((MX + dx - bw / 2, MY + dy - bd / 2, MZ), (MX + dx + bw / 2, MY + dy + bd / 2, MZ + bh), PAINT, col)
# Miniature green foam park trees
for dx, dy in ((-0.16, -0.24), (-0.16, 0.24), (0.18, -0.18), (0.18, 0.18), (0.56, -0.26), (-0.62, 0.0)):
    lm.rod((MX + dx, MY + dy, MZ), (MX + dx, MY + dy, MZ + 0.04), 0.008, WALNUT_T, (118, 86, 56), sides=5)
    lm.rod((MX + dx, MY + dy, MZ + 0.035), (MX + dx, MY + dy, MZ + 0.085), 0.032, PAINT, (96, 134, 86), sides=7, end_radius=0.012)
# Miniature monorail ring on tiny stilts
for i in range(16):
    a0, a1 = i * 2 * math.pi / 16, (i + 1) * 2 * math.pi / 16
    r_m = 0.42
    p0 = (MX + r_m * math.cos(a0), MY + r_m * 0.78 * math.sin(a0), MZ + 0.065)
    p1 = (MX + r_m * math.cos(a1), MY + r_m * 0.78 * math.sin(a1), MZ + 0.065)
    lm.rod(p0, p1, 0.008, STEEL, (186, 76, 62), sides=5)
    if i % 4 == 0:
        lm.rod((p0[0], p0[1], MZ), p0, 0.007, PAINT, (214, 208, 194), sides=5)
# Brass plaque mounted cleanly on the north apron of the model table (below tabletop rim so it doesn't block miniature buildings!)
lm.box((MX - 0.42, MY + MD / 2 - 0.01, MH - 0.14), (MX + 0.42, MY + MD / 2 + 0.025, MH + 0.02), WALNUT_T, (176, 140, 102),
       faces={'y': dict(texture=MOD_PLAQUE_T, colour=(255, 255, 255), fit=True)})
lm.solid((MX - MW / 2, MY - MD / 2, 0.0), (MX + MW / 2, MY + MD / 2, MH + 0.25))

# ---------------------------------------------------------------------------------------------------- south alcove: municipal records & water cooler
# Tall walnut records bookcase centered between south windows (x=[-0.96, +0.96] -> bookcase [-0.78, +0.78]!)
BX0, BX1, BY0, BY1 = -0.78, 0.78, YS, YS + 0.38
lm.box((BX0, BY0, 0.0), (BX1, BY1, 2.08), WALNUT_T, (176, 140, 102))
for sz in (0.14, 0.56, 0.98, 1.40, 1.82):
    lm.box((BX0 + 0.05, BY0 + 0.06, sz), (BX1 - 0.05, BY1 + 0.005, sz + 0.34), BOOKS_T, (255, 255, 255), fit=True)
lm.solid((BX0, BY0, 0.0), (BX1, BY1, 2.08))

# Round-ish walnut map/reading table in south alcove (shifted north -> 1.4 m clear walk to bookcase!)
RTX, RTY = 0.0, -4.65
lm.box((RTX - 0.68, RTY - 0.44, 0.70), (RTX + 0.68, RTY + 0.44, 0.745), WALNUT_T, (206, 168, 128))
for lx in (RTX - 0.60, RTX + 0.54):
    for ly in (RTY - 0.36, RTY + 0.30):
        lm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.70), WALNUT_T, (148, 112, 78))
lm.box((RTX - 0.36, RTY - 0.22, 0.745), (RTX + 0.16, RTY + 0.20, 0.755), PAINT, (255, 255, 255),
       faces={'z': dict(texture=MODEL_MAP_T, colour=(255, 255, 255), fit=True)})  # open zoning plat
lm.rod((RTX + 0.36, RTY - 0.24, 0.775), (RTX + 0.36, RTY + 0.24, 0.775), 0.032, PAINT, (238, 232, 214), sides=8)  # rolled blueprint
lm.solid((RTX - 0.68, RTY - 0.44, 0.0), (RTX + 0.68, RTY + 0.44, 0.745))
# Two office chairs (1806 front is +y -> facing 270 = +y north, facing 90 = -y south!) facing the reading table
prop(1806, RTX - 0.24, RTY - 0.74, 270, collide=False)    # north (+y) toward table
prop(1806, RTX + 0.24, RTY + 0.74, 90, collide=False)     # south (-y) toward table
lm.solid((RTX - 0.50, RTY - 0.98, 0.0), (RTX + 0.02, RTY - 0.50, 1.00))
lm.solid((RTX - 0.02, RTY + 0.50, 0.0), (RTX + 0.50, RTY + 0.98, 1.00))

# Office drinking water cooler (south-east corner of alcove, clear of both windows!)
WCX, WCY = 2.68, YS + 0.34
lm.box((WCX - 0.19, WCY - 0.19, 0.0), (WCX + 0.19, WCY + 0.19, 0.92), STEEL, (206, 212, 208))
lm.box((WCX - 0.17, WCY + 0.19, 0.66), (WCX + 0.17, WCY + 0.22, 0.78), STEEL, (112, 118, 122))
lm.rod((WCX, WCY, 0.92), (WCX, WCY, 1.32), 0.145, PAINT, (162, 202, 224), sides=10, end_radius=0.11)  # inverted blue jug
lm.rod((WCX, WCY, 1.32), (WCX, WCY, 1.38), 0.13, PAINT, (192, 218, 234), sides=10, end_radius=0.08)
lm.solid((WCX - 0.20, WCY - 0.20, 0.0), (WCX + 0.20, WCY + 0.22, 1.38))

# ---------------------------------------------------------------------------------------------------- north alcove: coffee credenza & archive table
# Walnut credenza centered between north windows (x=[-0.95, +0.97])
CX0, CX1, CY0, CY1 = -0.82, 0.82, YN - 0.44, YN
lm.box((CX0, CY0, 0.0), (CX1, CY1, 0.84), WALNUT_T, (176, 140, 102))
lm.box((CX0 - 0.03, CY0 - 0.03, 0.84), (CX1 + 0.03, CY1, 0.89), WALNUT_T, (206, 168, 128))
# Stainless coffee urn + tray + stack of paper cups
lm.rod((-0.24, CY0 + 0.22, 0.89), (-0.24, CY0 + 0.22, 1.24), 0.115, STEEL, (198, 202, 206), sides=10)
lm.rod((-0.24, CY0 + 0.22, 1.24), (-0.24, CY0 + 0.22, 1.31), 0.10, STEEL, (74, 62, 54), sides=10, end_radius=0.025)
lm.box((0.04, CY0 + 0.10, 0.89), (0.62, CY0 + 0.34, 0.915), STEEL, (176, 180, 184))
for k in range(3):
    lm.rod((0.18 + k * 0.13, CY0 + 0.22, 0.915), (0.18 + k * 0.13, CY0 + 0.22, 1.005), 0.036, PAINT, (238, 234, 224), sides=8)
lm.solid((CX0, CY0, 0.0), (CX1, CY1, 0.89))

# Press / archive table in north alcove + 2 chairs facing it (shifted south -> 1.4 m clear walk to credenza!)
ATX, ATY = 0.0, 4.65
lm.box((ATX - 0.72, ATY - 0.42, 0.70), (ATX + 0.72, ATY + 0.42, 0.745), WALNUT_T, (204, 166, 126))
for lx in (ATX - 0.64, ATX + 0.58):
    for ly in (ATY - 0.34, ATY + 0.28):
        lm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.70), WALNUT_T, (148, 112, 78))
lm.box((ATX - 0.48, ATY - 0.18, 0.745), (ATX - 0.10, ATY + 0.22, 0.82), PAINT, (234, 228, 210))  # stacked minutes
lm.box((ATX + 0.12, ATY - 0.16, 0.745), (ATX + 0.48, ATY + 0.14, 0.80), PAINT, (118, 44, 44))   # bound volume
lm.solid((ATX - 0.72, ATY - 0.42, 0.0), (ATX + 0.72, ATY + 0.42, 0.745))
prop(1806, ATX - 0.26, ATY - 0.72, 270, collide=False)    # facing +y north toward table
prop(1806, ATX + 0.26, ATY + 0.72, 90, collide=False)     # facing -y south toward table
lm.solid((ATX - 0.52, ATY - 0.96, 0.0), (ATX + 0.00, ATY - 0.48, 1.00))
lm.solid((ATX + 0.00, ATY + 0.48, 0.0), (ATX + 0.52, ATY + 0.96, 1.00))

# Two filing cabinets flanking north alcove corner (clear of north wall & windows!)
prop(2007, -2.50, YN - 0.36, 270)
prop(2007, 2.50, YN - 0.36, 270)

# Potted plants flanking corners (with solid collision!)
prop(2195, -2.65, YS + 0.52, 0, collide=True)
prop(2195, 6.28, YES + 0.52, 90, collide=True)
# Explicit solid boxes on the plants and alcove chairs so collision matches their footprints
lm.solid((-2.98, YS + 0.18, 0.0), (-2.32, YS + 0.86, 1.25))
lm.solid((5.94, YES + 0.18, 0.0), (6.62, YES + 0.86, 1.25))

lm.make()

# ---------------------------------------------------------------------------------------------------- framed portraits, seal, signs & zoning map
def hang_frame(x, y, z, facing, tex, width, height, frame_w=0.055, name='sign'):
    s = sets.Set(p, name, (x, y, z), facing, 30)
    m = s.mesh
    hw, hh = width / 2, height / 2
    # Walnut picture frame box slightly proud of wall + front canvas face
    m.box((-hw - frame_w, -0.045, -hh - frame_w), (hw + frame_w, -0.002, hh + frame_w), WALNUT_T, (158, 118, 82))
    m.face([(-hw, -0.050, -hh), (hw, -0.050, -hh), (hw, -0.050, hh), (-hw, -0.050, hh)],
           (0, -1, 0), tex, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    m.make()


# Town seal centered high above the Mayor's seat on the west wall (normal -y -> facing=0 faces +x East!)
hang_frame(XW + 0.005, 0.0, F + 2.28, 0, SEAL_T, 0.92, 0.92, frame_w=0.04, name='seal')
# Four nearly identical portraits of the Milligan mayors flanking the town seal!
hang_frame(XW + 0.005, -2.18, F + 2.02, 0, MAY_1, 0.62, 0.82, name='mayor 1')
hang_frame(XW + 0.005, -1.24, F + 2.02, 0, MAY_2, 0.62, 0.82, name='mayor 2')
hang_frame(XW + 0.005,  1.24, F + 2.02, 0, MAY_3, 0.62, 0.82, name='mayor 3')
hang_frame(XW + 0.005,  2.18, F + 2.02, 0, MAY_4, 0.62, 0.82, name='mayor 4')

# Community notice board (south lobby pier, facing=90 -> +y North!) & hours card (east wall, facing=180 -> -x West!)
hang_frame(6.04, YES + 0.005, F + 1.62, 90, NOTICE_T, 0.92, 0.68, frame_w=0.04, name='notice')
hang_frame(XE - 0.005, -1.24, F + 1.62, 180, HOURS_T, 0.36, 0.36, frame_w=0.025, name='hours')
# 1992 Calendar on north wall near clerk desk (facing=270 -> -y South!)
hang_frame(3.92, YEN - 0.005, F + 1.98, 270, CAL_T, 0.48, 0.48, frame_w=0.025, name='calendar')
# Framed Bone County / Fort Carson regional map on south-west pier (clear of window!)
sets.picture(p, (XW, -6.22, F), 0, image=pictures.state_map((-600, 700), (200, 1500), (512, 384)),
             width=0.98, height=0.72, z=1.78, mount=0.03, frame=WALNUT_DARK)
# Town hall proclamation board above north coffee credenza (facing=270 -> -y South!)
hang_frame(0.0, YN - 0.005, F + 1.95, 270, NOTICE_T, 0.86, 0.64, frame_w=0.035, name='north board')

# ---------------------------------------------------------------------------------------------------- ceiling fans (4 real rotating!) & wall sconces
fans_static = sets.Set(p, 'fan mounts and sconces', (0, 0, 0), 270, 40)
fm = fans_static.mesh
FAN_POSITIONS = [
    ('fan_lobby',  5.04,  0.00),
    ('fan_center', 0.00,  0.00),
    ('fan_south',  0.00, -4.95),
    ('fan_north',  0.00,  4.95),
]
for fname, fx, fy in FAN_POSITIONS:
    # Ceiling canopy + brass downrod + frosted opal light globe
    fm.rod((fx, fy, H - 0.06), (fx, fy, H), 0.10, STEEL, BRASS, sides=8)
    fm.rod((fx, fy, H - 0.36), (fx, fy, H - 0.06), 0.018, STEEL, BRASS, sides=6)
    fm.rod((fx, fy, H - 0.46), (fx, fy, H - 0.38), 0.11, PAINT, (255, 246, 214), sides=10, end_radius=0.075)
    # Rotating blade assembly (own model with origin at exact rotation axis (0,0,0)!)
    bset = sets.Set(p, fname, (fx, fy, H - 0.36), 270, 41)
    bm = bset.mesh
    bm.rod((0, 0, -0.025), (0, 0, 0.035), 0.145, STEEL, BRASS, sides=10)
    for bi in range(4):
        ang = bi * math.pi / 2
        ca, sa = math.cos(ang), math.sin(ang)
        sx, sy = -sa, ca
        r0, r1, hw = 0.14, 0.66, 0.068
        # Brass blade bracket
        bm.rod((ca * 0.12, sa * 0.12, 0.0), (ca * 0.22, sa * 0.22, 0.0), 0.014, STEEL, BRASS, sides=5)
        # Wooden blade (top & bottom faces + rim thickness)
        q_top = [(ca * r0 - sx * hw, sa * r0 - sy * hw, 0.008),
                 (ca * r1 - sx * hw, sa * r1 - sy * hw, 0.008),
                 (ca * r1 + sx * hw, sa * r1 + sy * hw, 0.008),
                 (ca * r0 + sx * hw, sa * r0 + sy * hw, 0.008)]
        bm.face(q_top, (0, 0, 1), WALNUT_T, (176, 134, 96), 0.7)
        bm.face(q_top[::-1], (0, 0, -1), WALNUT_T, (152, 114, 80), 0.7)
    fan_obj = p.make([bm.part()], (fx, fy, H - 0.36), name=fname)
    moving.turn(p, fan_obj, 'z', 180, hours=(8, 19))

# Warm brass wall sconces flanking the west dais & east front door
for sx, sy, sdeg in ((XW + 0.02, -3.05, 0), (XW + 0.02, 3.05, 0), (XE - 0.02, -1.16, 180), (XE - 0.02, 1.16, 180)):
    dx = 0.09 if sdeg == 0 else -0.09
    fm.box((sx - 0.02, sy - 0.06, F + 1.88), (sx + 0.02, sy + 0.06, F + 2.08), STEEL, BRASS)
    fm.rod((sx, sy, F + 1.98), (sx + dx, sy, F + 1.98), 0.014, STEEL, BRASS, sides=6)
    fm.rod((sx + dx, sy, F + 2.00), (sx + dx, sy, F + 2.16), 0.065, PAINT, (255, 244, 204), sides=8, end_radius=0.05)
fm.make()

# ---------------------------------------------------------------------------------------------------- people (3-4 locals)
# Clerk behind the public counter + 2 visiting townsfolk walking in from street + 1 seated resident in council chamber
CLERK = (4.70, 3.05)
PAY = (4.70, 1.32)
NODES = [
    (11.60, 0.00),   # 1: street sidewalk bottom of steps (z=0.39 -> +1.0)
    (5.95,  0.00),   # 2: just inside front door (after climbing the 3 stone portico steps)
    (4.70,  0.00),   # 3: lobby center
    (4.70,  1.32),   # 4: front of public counter (Pay)
    (4.70, -1.15),   # 5: looking at unbuilt 1980 town model
    (2.65,  0.00),   # 6: chamber aisle
    (0.45,  0.00),   # 7: podium / council bench view
]
NODE_ZS = [0.39, F, F, F, F, F, F]
LINKS = '1-2,2-3,3-4,3-5,3-6,6-7'
# Exits along the main street past the building corners, completely hidden from every interior node!
EXITS = [(14.2, -16.5), (14.2, 16.5)]
SPOTS = [(4, 90), (5, 270), (7, 180)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(XW, YS, 0.5), *local(XE, YN, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.TownHallCarson]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.TownHallCarson]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=22,48
Clerk=196, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (box, ANGLE % 360, node(1.5, 0.0, F), *local(*CLERK, F + 1.0), turn(270),
       node(*EXITS[0], 0.39), node(*EXITS[1], 0.39),
       '\n'.join('Node%d=%s' % (i + 1, node(*q, NODE_ZS[i])) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))

CROWD = [
    # Seated townsman on front row folding chair facing West (-x = heading 90 in GTA SA!) toward the council bench
    (158, (1.15 - 0.16, -1.85), 90, 'PED, SEAT_idle'),
]
p.ini += '\n[Crowd.TownHallCarson]\nRadius=45\nCenter=%s\n' % node(1.5, 0.0, F) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(11.0, 0.0, 0.39)
p.opening((XE, DOOR_OPEN_Y[0], F), (7.00, DOOR_OPEN_Y[1], DOOR_OPEN_Z[1]), axis=0)
p.opening((XE, DOOR_RAW_Y[0], TRANSOM_Z[0]), (7.00, DOOR_RAW_Y[1], TRANSOM_Z[1]), axis=0)
for axis, out_plane, in_plane, out_dir, u0, u1, z0, z1 in WINDOWS:
    t0, t1 = sorted((in_plane, out_plane))
    lo, hi = [0, 0, z0], [0, 0, z1]
    lo[axis], hi[axis] = t0, t1
    lo[1 - axis], hi[1 - axis] = u0, u1
    p.opening(tuple(lo), tuple(hi), axis=axis)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (5.80, 0.0),
    'public counter': PAY,
    'behind counter': (5.85, 2.95),
    'town model': (4.72, -1.10),
    'notice board': (5.95, -2.95),
    'podium': (0.45, 0.0),
    'council south': (-0.60, -2.55),
    'council north': (-0.60, 2.55),
    'south bookcase': (0.0, -5.98),
    'water cooler': (2.15, -5.95),
    'north credenza': (0.0, 5.98),
    'archive table': (1.15, 4.65),
}.items()}

EYES = [local(*q) for q in (
    (6.00, 0.00, F + 1.65), (4.60, 0.00, F + 1.65), (4.90, 1.30, F + 1.65),
    (4.90, -1.10, F + 1.65), (2.80, 0.00, F + 1.65), (0.50, 0.00, F + 1.65),
    (0.00, -4.10, F + 1.65), (0.00, 4.10, F + 1.65), (-0.80, -3.40, F + 1.65),
    (-0.80, 3.40, F + 1.65), (2.40, -5.00, F + 1.65), (2.40, 5.00, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((26.0, -3.8, 4.4), (7.0, 0.0, 5.2), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((1.5, -0.05, 23.0), (1.5, 0.0, 0.0), (1280, 800), 52, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((6.20, 0.15, F + 1.68), (-3.10, 0.05, F + 1.45), (1280, 800), 80)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-1.80, -5.60, F + 1.70), (2.20, 2.40, F + 1.30), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    lobby_view = look((6.10, -2.90, F + 1.68), (4.60, 2.10, F + 1.15), (1280, 800), 78)
    lobby_view.save(os.path.join(folder, 'lobby.png'))
    model_view = look((3.85, -0.95, F + 1.52), (5.05, -2.28, F + 0.92), (1280, 800), 66)
    model_view.save(os.path.join(folder, 'model.png'))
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
