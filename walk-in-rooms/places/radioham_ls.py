"""K6RHM Radio Shack: a small Los Santos house (compmedhos1_lae at 2018, -1656) belonging to a radio amateur who lives alone.

Built in worn 1992 Los Santos style using authentic game surfaces: off-white/beige plaster walls stained at the edges,
plain aged plaster ceiling with drooping coaxial feedlines, worn wood strip flooring, a floor-to-ceiling wall of vintage
receivers and home-made transceivers with glowing amber and green dials, a single swivel chair at the operating desk, a
standing soldering and repair workbench with oscilloscope and PCB, two corkboards of faded QSL cards, a vintage great-circle
DX world map, a real game photograph, a narrow single bed with muted wool blanket, one worn woven rug at the radio desk,
stacks of amateur radio magazines, a plain galley kitchenette, and a small tiled bathroom.

compmedhos1_lae (model 3582) appears 22 times on the map, so this place copies the building to its own model number (102240)
and swaps only this single house via [Map] Swap=.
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
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('RadioHamLS', 'compmedhos1_lae', (2018, -1656), 102240, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of compmedhos1_lae:
#   local +x -> world +y (north), local +y -> world -x (west / FRONT street)
#   outer walls: x = -5.008..+5.070, y = -5.484..+4.188, ground/lawn at z = -2.656
#   south hedge (laelasruff201 newhedgea) overlaps outer south edge at x = -5.43..-4.80 (top z = -1.617)
#   front brick porch steps: lower z = -2.398, upper landing z = -2.070 (at y = 4.070..4.703)
F, H = -2.01, 0.68                # floor 6 cm above front porch landing (-2.070), 0.65 m above lawn; 2.69 m ceiling (3 cm below 0.711 eaves!)
X0, X1 = -4.72, 4.82              # south wall safely 8 cm inside the exterior hedge (-4.80); north wall inside 5.070
Y0, Y1 = -5.20, 3.92              # east/back wall inside -5.484; west/front wall inside 4.188

# Exact painted door and window openings measured from compmedhos1_lae (comptdoor1 and comptwindo1):
DF_RAW = (-0.844, 0.508, -2.070, 0.328)      # front door at y = 4.070 (above brick step landing -2.070)
DF_C = -0.168
DF = (DF_C - 0.445, DF_C + 0.445, F + 2.07)  # 0.89 x 2.07 clear opening

DB_RAW = (-0.523, 0.820, -2.727, -0.328)     # back door at y = -5.330
DB_C = 0.148
DB = (DB_C - 0.445, DB_C + 0.445, F + 2.07)  # 0.89 x 2.07 clear opening

SILL, HEAD = -1.508, 0.102                   # window z range (0.542 m to 2.152 m above F)
WIN_DOUBLE = (1.977, 4.422)                  # front double window at y = 4.088
WIN_SINGLE = (-3.961, -2.625)                # front single window at y = 4.088
GLASS_Y = 4.088

# Interior bathroom doorway (in partition wall x = -2.10, facing east into back hallway)
BATH_X = -2.10
BATH_Y = -2.93
BATH_DOOR = (-4.55, -3.66, F + 2.07)         # 0.89 x 2.07 clear opening

# ---------------------------------------------------------------------------------------------------- fonts & textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# Colours (calm, worn 1992 Los Santos palette matched to Rockstar's own interior textures)
WOOD_TRIM = (110, 92, 74)
CORNICE_COL = (182, 174, 156)
OAK_DARK = (114, 92, 70)
OAK_MID = (138, 114, 88)
CREAM = (224, 216, 198)
INK = (38, 36, 34)
AMBER = (218, 174, 96)
GREEN_GLOW = (104, 204, 128)
RED_LED = (196, 78, 64)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK


def _game_rgb(archive, name):
    return np.asarray(txd.decode(txd.find(archive, name)).convert('RGB'), float)


def _desat(arr, keep=0.72, gain=1.0):
    lum = arr.mean(axis=2, keepdims=True)
    return np.clip((lum + (arr - lum) * keep) * gain, 0, 255)


# 1. Worn off-white/beige plaster wall texture from GTA SA's wall6, subtly stained darker at ceiling & floor edges
rng = np.random.RandomState(61)
_w6 = _game_rgb('contachou1_lae2', 'wall6')
TRIM_TEX = p.texture('rh_trim', Image.fromarray(np.clip(_w6, 0, 255).astype(np.uint8)), plain=True)
_wall_stack = np.vstack([_w6, np.flipud(_w6)])  # seamless vertically
_wh, _ww = _wall_stack.shape[:2]
_yy = np.linspace(0.0, 1.0, _wh)[:, None, None]
# Subtle age/smoke staining near ceiling (yy->0) and dusty baseboard staining near floor (yy->1)
_xx = np.linspace(0.0, 2 * math.pi, _ww)[None, :, None]
_wobble = 0.04 * np.sin(_xx * 2) + 0.025 * np.cos(_xx * 3 + 1.1)
_top_stain = np.clip((0.20 + _wobble - _yy) / 0.20, 0.0, 1.0) ** 1.6
_bot_stain = np.clip((_yy - (0.76 + _wobble)) / 0.24, 0.0, 1.0) ** 1.5
_wall_arr = _wall_stack * np.array([1.00, 0.96, 0.89]) * 0.96
_wall_arr *= (1.0 - 0.17 * _top_stain - 0.24 * _bot_stain)
_wall_arr -= np.array([0.0, 4.0, 10.0]) * (_top_stain + _bot_stain)
WALL_T = p.texture('rh_plaster', Image.fromarray(np.clip(_wall_arr, 0, 255).astype(np.uint8)).resize((256, 256), Image.Resampling.BICUBIC), plain=True)

# 2. Worn game wood strip floor (from dr_gsnew/mp_furn_floor, slightly aged & toned down)
_flr = _desat(_game_rgb('dr_gsnew', 'mp_furn_floor'), keep=0.78, gain=0.80)
FLOOR_T = p.texture('rh_floor', Image.fromarray(_flr.astype(np.uint8)), plain=True)

# 3. Plain aged beige plaster ceiling (from rybath/mp_apt1_ceiling, calmed contrast so it reads as worn plaster, not clouds)
_ceil_raw = _desat(_game_rgb('rybath', 'mp_apt1_ceiling'), keep=0.55, gain=1.08)
_ceil_mean = _ceil_raw.mean(axis=(0, 1), keepdims=True)
_ceil = np.clip(_ceil_mean + (_ceil_raw - _ceil_mean) * 0.42 + np.array([6.0, 5.0, 4.0]), 0, 255)
CEIL_T = p.texture('rh_ceil', Image.fromarray(_ceil.astype(np.uint8)), plain=True)

# 4. Real game wood grain for furniture & shelves (from contachou1_lae2/cj_wood1, slightly muted)
_oak = _desat(_game_rgb('contachou1_lae2', 'cj_wood1'), keep=0.70, gain=0.88)
OAK_T = p.texture('rh_oak', Image.fromarray(_oak.astype(np.uint8)), plain=True)

# 5. Authentic GTA SA bathroom tiles (aged beige-grey floor ab_tile1 + faded stained sage wall ab_tile4)
TILE_T = p.texture('rh_tile', Image.fromarray(_desat(_game_rgb('contachou1_lae2', 'ab_tile1'), keep=0.75, gain=0.92).astype(np.uint8)), plain=True)
TILE_WALL_T = p.texture('rh_btile', Image.fromarray(_desat(_game_rgb('contachou1_lae2', 'ab_tile4'), keep=0.72, gain=0.95).astype(np.uint8)), plain=True)

# 6. ONE worn vintage woven rug mirrored symmetrically from GTA SA's ah_bantisto corner tile
_bant = _game_rgb('contachou1_lae2', 'ah_bantisto')
_rug_top = np.hstack([_bant, np.fliplr(_bant)])
_rug_full = np.vstack([_rug_top, np.flipud(_rug_top)])
_rug_full = _desat(_rug_full, keep=0.65, gain=0.98)
RUG_T = p.texture('rh_rug', Image.fromarray(_rug_full.astype(np.uint8)), plain=True)

# 7. Faded muted wool bedspread texture (soft grey-olive, warm taupe and dull cream lines - calm, not loud)
plaid = Image.new('RGB', (128, 128), (104, 100, 90))
dp = ImageDraw.Draw(plaid)
for k in (16, 48, 80, 112):
    dp.rectangle((k - 5, 0, k + 5, 127), fill=(86, 80, 74))
    dp.rectangle((0, k - 5, 127, k + 5), fill=(86, 80, 74))
for k in (32, 96):
    dp.line((k, 0, k, 127), fill=(154, 146, 128), width=2)
    dp.line((0, k, 127, k), fill=(154, 146, 128), width=2)
PLAID_T = p.texture('rh_blanket', Image.fromarray(np.clip(np.asarray(plaid, float) + rng.normal(0, 4.5, (128, 128, 1)), 0, 255).astype(np.uint8)), plain=True)

# 8. Workshop perforated hardboard pegboard (faded dusty brown)
peg = Image.new('RGB', (128, 128), (108, 96, 82))
dpg = ImageDraw.Draw(peg)
for y in range(8, 128, 12):
    for x in range(8, 128, 12):
        dpg.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(62, 54, 46))
PEG_T = p.texture('rh_peg', peg, plain=True)

# 9. Aged olive-green fiberglass PCB solder-project mat
pcb = Image.new('RGB', (256, 256), (48, 86, 62))
dpc = ImageDraw.Draw(pcb)
for y in range(18, 240, 18):
    dpc.line((16, y, 240, y), fill=(76, 128, 88), width=2)
for x in range(22, 236, 26):
    dpc.line((x, 20, x, 236), fill=(78, 132, 90), width=2)
for x, y in ((48, 54), (100, 54), (152, 54), (204, 72), (74, 126), (126, 144), (178, 126), (48, 198), (152, 198)):
    dpc.rectangle((x - 12, y - 7, x + 12, y + 7), fill=(36, 38, 38), outline=(196, 190, 168), width=2)
    for px in (-8, -2, 4, 10):
        dpc.rectangle((x + px - 1, y - 10, x + px + 1, y - 7), fill=(184, 182, 168))
        dpc.rectangle((x + px - 1, y + 7, x + px + 1, y + 10), fill=(184, 182, 168))
for cx, cy in ((66, 90), (144, 90), (196, 180)):
    dpc.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=(68, 92, 118), outline=(194, 190, 176), width=2)
dpc.text((128, 22), 'HF VFO REV.3  1992', font=font(16, 'arialbd'), fill=(208, 212, 196), anchor='mm')
PCB_T = p.texture('rh_pcb', pcb)

# 10. Atlas of 4 distinct vintage receiver / transceiver / homebrew front panels (1024x512, 2x2 grid!)
#     Keeping all glowing dials on ONE texture means the whole radio wall costs just 1 draw call for its faces!
atlas = Image.new('RGB', (1024, 512), (38, 42, 48))
da = ImageDraw.Draw(atlas)

def draw_dial_bar(x0, y0, x1, y1, bg, tick_c, needle_frac, label, text_c=(255, 240, 190)):
    da.rectangle((x0, y0, x1, y1), fill=bg, outline=(24, 24, 26), width=3)
    steps = 12
    for i in range(steps + 1):
        tx = x0 + 12 + (x1 - x0 - 24) * i / steps
        h_t = 14 if i % 2 == 0 else 8
        da.line((tx, y1 - 4, tx, y1 - 4 - h_t), fill=tick_c, width=2)
    nx = x0 + 12 + (x1 - x0 - 24) * needle_frac
    da.line((nx, y0 + 4, nx, y1 - 4), fill=(255, 76, 48), width=3)
    da.text(((x0 + x1) / 2, y0 + 16), label, font=font(16, 'arialbd'), fill=text_c, anchor='mm')

def draw_meter(cx, cy, r, bg, needle_deg, label):
    da.rectangle((cx - r, cy - r * 0.72, cx + r, cy + r * 0.56), fill=bg, outline=(26, 26, 30), width=3)
    da.arc((cx - r * 0.85, cy - r * 0.52, cx + r * 0.85, cy + r * 0.95), 205, 335, fill=(40, 32, 22), width=2)
    da.arc((cx - r * 0.85, cy - r * 0.52, cx + r * 0.85, cy + r * 0.95), 285, 335, fill=(210, 48, 38), width=3)
    a = math.radians(needle_deg)
    da.line((cx, cy + r * 0.45, cx + r * 0.72 * math.cos(a), cy + r * 0.45 - r * 0.78 * math.sin(a)), fill=(208, 42, 34), width=3)
    da.text((cx, cy + r * 0.25), label, font=font(11, 'arialbd'), fill=(36, 30, 24), anchor='mm')

def draw_knob(cx, cy, r, body=(28, 30, 34), rim=(184, 188, 194)):
    da.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rim, outline=(18, 18, 22), width=2)
    da.ellipse((cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5), fill=body)
    da.line((cx, cy, cx + (r - 6) * 0.6, cy - (r - 6) * 0.8), fill=(238, 238, 232), width=3)

# Panel A (0,0)-(512,256): Classic Warm-Amber All-Band Receiver (gunmetal grey)
da.rectangle((0, 0, 511, 255), fill=(62, 68, 76), outline=(146, 152, 160), width=4)
da.text((256, 20), 'HF-140 ALL-BAND COMMUNICATIONS RECEIVER', font=font(16, 'arialbd'), fill=(228, 232, 236), anchor='mm')
draw_dial_bar(24, 38, 346, 108, (242, 174, 58), (48, 32, 12), 0.62, '3.5     7.0     14.0     21.0     28.0  MHz', (36, 22, 10))
draw_meter(428, 76, 56, (248, 212, 122), 68, 'S-METER')
for sx in range(36, 180, 10):
    da.line((sx, 134, sx, 228), fill=(28, 30, 34), width=5)
draw_knob(262, 178, 42, (28, 30, 34), (192, 198, 204))
for kx in (348, 404, 460):
    draw_knob(kx, 162, 20)
    da.ellipse((kx - 8, 206, kx + 8, 222), fill=(176, 182, 190))
da.ellipse((202, 138, 214, 150), fill=RED_LED)
da.ellipse((202, 160, 214, 172), fill=GREEN_GLOW)

# Panel B (512,0)-(1024,256): Emerald Green Digital-Dial Transceiver + Glowing Green CRT Bandscope
da.rectangle((512, 0, 1023, 255), fill=(40, 44, 50), outline=(118, 124, 132), width=4)
da.rectangle((540, 36, 728, 106), fill=(16, 42, 28), outline=(92, 100, 98), width=4)
da.text((634, 72), '14.237.5', font=font(38, 'arialbd'), fill=(104, 252, 144), anchor='mm')
da.text((634, 20), 'TR-920  SSB / CW TRANSCEIVER', font=font(15, 'arialbd'), fill=(224, 228, 226), anchor='mm')
# Green oscilloscope bandscope
da.rectangle((754, 34, 988, 136), fill=(12, 34, 24), outline=(108, 114, 110), width=4)
for gx in range(778, 980, 24):
    da.line((gx, 36, gx, 134), fill=(26, 72, 46), width=1)
for gy in range(52, 130, 20):
    da.line((756, gy, 986, gy), fill=(26, 72, 46), width=1)
pts = [(758 + i * 5, 86 - int(28 * math.sin(i * 0.45) * math.exp(-((i - 22) / 14) ** 2)) - int(6 * math.cos(i * 1.1))) for i in range(46)]
da.line(pts, fill=(116, 255, 152), width=3)
draw_knob(634, 184, 46, (30, 32, 36), (170, 176, 184))
for kx in (736, 796, 856, 916, 968):
    draw_knob(kx, 184, 21)
for bx in range(538, 586, 16):
    da.rectangle((bx, 132, bx + 11, 148), fill=AMBER if bx == 538 else (182, 186, 192))
da.ellipse((542, 168, 558, 184), fill=RED_LED)
da.ellipse((542, 198, 558, 214), fill=GREEN_GLOW)

# Panel C (0,256)-(512,512): Olive-Drab Surplus Military Set + Homebrew Antenna Tuner
da.rectangle((0, 256, 511, 511), fill=(76, 84, 62), outline=(42, 46, 36), width=4)
da.text((256, 278), 'R-390 SURPLUS / HOMEBREW LINEAR', font=font(16, 'arialbd'), fill=(224, 224, 202), anchor='mm')
draw_meter(102, 352, 62, (244, 202, 114), 108, 'PLATE mA')
draw_meter(252, 352, 62, (244, 202, 114), 76, 'GRID mA')
draw_dial_bar(340, 316, 488, 378, (238, 188, 72), (38, 28, 14), 0.35, 'BAND 80-40-20', (34, 26, 12))
for kx in (72, 148, 224, 300, 380, 456):
    draw_knob(kx, 452, 24, (24, 24, 26), (168, 166, 144))
da.ellipse((348, 398, 364, 414), fill=(252, 188, 52))
da.ellipse((392, 398, 408, 414), fill=RED_LED)
da.ellipse((436, 398, 452, 414), fill=GREEN_GLOW)

# Panel D (512,256)-(1024,512): Homebrew Black-Crinkle SWR / Power Supply & Reel Logger
da.rectangle((512, 256, 1023, 511), fill=(36, 38, 44), outline=(128, 134, 142), width=4)
da.text((768, 278), 'HOMEBREW SWR BRIDGE / 13.8V PSU', font=font(15, 'arialbd'), fill=(226, 224, 212), anchor='mm')
draw_meter(612, 356, 62, (250, 226, 148), 58, 'FWD WATTS')
draw_meter(768, 356, 62, (250, 226, 148), 132, 'SWR 1:1.4')
# Two small tape reels on right side!
for ry_cx in (884, 962):
    da.ellipse((ry_cx - 32, 318, ry_cx + 32, 382), fill=(186, 190, 196), outline=(20, 22, 26), width=2)
    da.ellipse((ry_cx - 18, 332, ry_cx + 18, 368), fill=(52, 42, 34))
    da.ellipse((ry_cx - 6, 344, ry_cx + 6, 356), fill=(214, 218, 222))
for bx in (548, 608):
    da.ellipse((bx - 12, 448, bx + 12, 472), fill=RED_LED if bx == 548 else (32, 34, 38), outline=(200, 200, 200), width=2)
draw_knob(694, 456, 24)
draw_knob(772, 456, 24)
draw_dial_bar(834, 422, 996, 482, (24, 52, 36), (112, 244, 152), 0.72, 'UTC  22:47', (120, 255, 160))

RADIO_T = p.texture('rh_radios', Image.fromarray(_desat(np.asarray(atlas, float), keep=0.78, gain=0.94).astype(np.uint8)))

# 11. Two faded international QSL card corkboard collages (512x512 each, aged vintage paper tones)
def make_qsl_board(name, cards, seed):
    cr = np.random.RandomState(seed)
    cork = np.zeros((512, 512, 3), dtype=float)
    cork[:, :] = (146, 122, 92)
    cork += cr.normal(0, 10, (512, 512, 1))
    img = Image.fromarray(np.clip(cork, 0, 255).astype(np.uint8))
    for cx, cy, call, city, bg, accent, report, band in cards:
        cw, ch = 152, 98
        card = Image.new('RGB', (cw, ch), bg)
        dc = ImageDraw.Draw(card)
        dc.rectangle((3, 3, cw - 4, ch - 4), outline=accent, width=3)
        dc.rectangle((3, 3, cw - 4, 24), fill=accent)
        dc.text((cw / 2, 13), city, font=font(11, 'arialbd'), fill=(232, 226, 212), anchor='mm')
        dc.text((cw / 2, 48), call, font=font(24, 'arialbd'), fill=accent if sum(bg) > 380 else (230, 220, 192), anchor='mm')
        dc.line((10, 68, cw - 10, 68), fill=accent, width=1)
        dc.text((14, 82), report, font=font(11, 'arialbd'), fill=(52, 48, 44) if sum(bg) > 380 else (216, 210, 196), anchor='lm')
        dc.text((cw - 14, 82), band, font=font(11, 'arialbd'), fill=accent if sum(bg) > 380 else AMBER, anchor='rm')
        # Postage stamp & muted pushpin
        dc.rectangle((cw - 24, 28, cw - 9, 44), fill=(198, 188, 166), outline=accent, width=1)
        dc.ellipse((cw // 2 - 4, 6, cw // 2 + 4, 14), fill=(162, 68, 56))
        ca = card.convert('RGBA').rotate(cr.uniform(-7, 7), expand=True, resample=Image.Resampling.BICUBIC)
        img.paste(ca, (int(cx - ca.width / 2), int(cy - ca.height / 2)), ca)
    # Age & fade the finished board slightly so it sits calmly on the plaster wall
    arr = _desat(np.asarray(img, float), keep=0.58, gain=0.90)
    return p.texture(name, Image.fromarray(arr.astype(np.uint8)))

QSL_A_CARDS = [
    (86, 62, 'JA1TKY', 'TOKYO, JAPAN', (246, 240, 224), (178, 42, 48), 'RST 599', '14 MHz CW'),
    (254, 58, 'DL3KMW', 'MUNICH, GERMANY', (244, 232, 196), (48, 86, 134), '59+20', '20M SSB'),
    (422, 66, 'G4BLR', 'BRISTOL, UK', (236, 240, 246), (148, 38, 46), 'RST 579', '40M CW'),
    (96, 178, 'VK2WRA', 'SYDNEY, AUSTRALIA', (246, 236, 206), (42, 108, 76), '59+10', '15M SSB'),
    (266, 172, 'PY2ZLB', 'SAO PAULO, BRAZIL', (232, 242, 224), (44, 118, 62), 'RST 589', '10M CW'),
    (420, 184, 'OH2VPR', 'HELSINKI, FINLAND', (244, 246, 250), (38, 78, 148), 'RST 559', '20M CW'),
    (88, 294, 'ZS6BNC', 'PRETORIA, S. AFRICA', (248, 236, 212), (168, 92, 34), '57 SSB', '15M DX'),
    (258, 292, 'K6RHM', 'LOS SANTOS, SA', (46, 68, 104), (218, 168, 72), '73s!', 'HOME QTH'),
    (424, 304, 'F8DXC', 'LYON, FRANCE', (244, 240, 236), (52, 72, 138), 'RST 599', '17M CW'),
    (92, 414, 'ZL1HMK', 'AUCKLAND, NZ', (238, 244, 240), (34, 96, 108), '58 SSB', '20M DX'),
    (262, 418, 'VE7QSA', 'VANCOUVER, CANADA', (246, 238, 228), (166, 42, 46), '59+15', '40M SSB'),
    (420, 424, 'I4GTO', 'BOLOGNA, ITALY', (244, 236, 218), (48, 112, 68), 'RST 599', '15M CW'),
]
QSL_B_CARDS = [
    (88, 66, 'SM0NRV', 'STOCKHOLM, SWEDEN', (244, 240, 212), (42, 86, 144), 'RST 579', '20M CW'),
    (256, 62, 'LU5BFA', 'BUENOS AIRES, ARG.', (238, 244, 248), (62, 126, 178), '59 SSB', '10M SSB'),
    (422, 68, 'KH6WXT', 'HONOLULU, HAWAII', (248, 238, 216), (186, 84, 42), '59+30', '15M DX'),
    (92, 188, 'UA3DXQ', 'MOSCOW, RUSSIA', (246, 236, 230), (156, 42, 44), 'RST 569', '20M CW'),
    (260, 182, 'EI4BMT', 'DUBLIN, IRELAND', (236, 244, 232), (44, 114, 62), 'RST 589', '40M CW'),
    (420, 190, 'JA7MNR', 'SENDAI, JAPAN', (248, 244, 236), (168, 44, 48), '59 SSB', '15M SSB'),
    (94, 310, 'CX2VRA', 'MONTEVIDEO, URUG.', (242, 246, 248), (54, 102, 154), 'RST 599', '10M CW'),
    (258, 306, 'LA2GPK', 'OSLO, NORWAY', (246, 242, 236), (144, 46, 54), '56 SSB', '20M SSB'),
    (422, 312, 'HL1PKR', 'SEOUL, S. KOREA', (244, 238, 224), (48, 72, 128), 'RST 579', '15M CW'),
    (90, 426, 'XE1HBT', 'MEXICO CITY, MX', (246, 240, 226), (42, 104, 64), '59+20', '40M SSB'),
    (258, 426, 'PA0VNK', 'UTRECHT, NL', (248, 236, 212), (186, 98, 34), 'RST 599', '20M CW'),
    (420, 424, 'VK6NRT', 'PERTH, AUSTRALIA', (238, 242, 232), (56, 96, 58), '57 SSB', '15M DX'),
]
QSL_A_T = make_qsl_board('rh_qsl_a', QSL_A_CARDS, 71)
QSL_B_T = make_qsl_board('rh_qsl_b', QSL_B_CARDS, 72)

# 12. Faded vintage Great-Circle DX World Map centered on Los Santos (512x512, muted aged paper colours)
dx = Image.new('RGB', (512, 512), (96, 106, 110))
dd = ImageDraw.Draw(dx)
cx, cy = 256, 268
for rr, lbl in ((56, '2500 km'), (112, '6000 km'), (166, '10000 km'), (208, '15000 km')):
    dd.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(126, 134, 134), width=1)
for deg in range(0, 360, 30):
    a = math.radians(deg)
    dd.line((cx, cy, cx + 212 * math.cos(a), cy + 212 * math.sin(a)), fill=(116, 124, 124), width=1)
# Simplified crisp continent silhouettes around the projection
continents = [
    [(200, 200), (242, 174), (294, 162), (322, 198), (304, 248), (264, 276), (232, 262)],       # N America
    [(264, 286), (306, 302), (324, 358), (298, 422), (274, 396), (256, 334)],                  # S America
    [(344, 158), (390, 146), (408, 182), (376, 206), (346, 194)],                              # Europe
    [(350, 212), (402, 216), (418, 278), (388, 336), (358, 312), (342, 250)],                  # Africa
    [(402, 138), (478, 152), (496, 212), (452, 248), (404, 220)],                              # Asia
    [(444, 308), (488, 316), (486, 358), (446, 354)],                                          # Australia
    [(92, 222), (138, 200), (164, 236), (126, 258)],                                           # Japan / Pacific
]
for poly in continents:
    dd.polygon(poly, fill=(144, 138, 116), outline=(168, 160, 136))
# Muted rust great-circle DX contact beams from Los Santos (cx, cy)
for px, py, tag in ((128, 228, 'JA'), (376, 174, 'EU'), (468, 334, 'VK'), (298, 368, 'PY'), (382, 304, 'ZS'), (220, 212, 'VE')):
    dd.line((cx, cy, px, py), fill=(146, 92, 76), width=2)
    dd.ellipse((px - 5, py - 5, px + 5, py + 5), fill=(190, 166, 116), outline=(128, 76, 62), width=1)
    dd.text((px + 8, py - 10), tag, font=font(13, 'arialbd'), fill=CREAM)
dd.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=(158, 78, 66), outline=CREAM, width=2)
dd.rectangle((0, 0, 511, 38), fill=(68, 70, 68))
dd.text((256, 19), 'K6RHM   -   GREAT CIRCLE DX MAP   -   LOS SANTOS', font=font(16, 'arialbd'), fill=CREAM, anchor='mm')
dd.rectangle((2, 2, 509, 509), outline=OAK_DARK, width=6)
DX_T = p.texture('rh_dx_map', dx)

# 13. Amateur radio magazine stack texture (256x256, faded vintage 1992 covers)
mag = Image.new('RGB', (256, 256), (206, 198, 180))
dmg = ImageDraw.Draw(mag)
dmg.rectangle((0, 0, 255, 68), fill=(134, 68, 60))
dmg.text((128, 34), 'CQ AMATEUR', font=font(30, 'arialbd'), fill=CREAM, anchor='mm')
dmg.rectangle((24, 86, 232, 198), fill=(76, 84, 92), outline=(44, 42, 40), width=3)
dmg.ellipse((78, 102, 178, 182), outline=(196, 168, 110), width=4)
dmg.line((78, 142, 178, 142), fill=(116, 168, 128), width=3)
dmg.text((128, 228), 'SEPT 1992  -  HF ANTENNAS', font=font(15, 'arialbd'), fill=INK, anchor='mm')
MAG_T = p.texture('rh_mags', mag)

# 14. Exterior house callsign plaque (weathered charcoal enamel, dull brass rim) + faded joke card inside
sign_ext = Image.new('RGB', (256, 128), (58, 54, 48))
dse = ImageDraw.Draw(sign_ext)
dse.rectangle((5, 5, 250, 122), outline=(156, 138, 100), width=4)
dse.text((128, 46), 'K6RHM', font=font(42, 'arialbd'), fill=(214, 206, 184), anchor='mm')
dse.text((128, 94), '412', font=font(28, 'arialbd'), fill=(188, 180, 162), anchor='mm')
p.texture('rh_sign', sign_ext)

note = Image.new('RGB', (256, 128), (218, 206, 174))
dn = ImageDraw.Draw(note)
dn.rectangle((3, 3, 252, 124), outline=(126, 112, 84), width=3)
dn.text((128, 44), 'QSL SENT TO MARS', font=font(20, 'arialbd'), fill=(52, 46, 40), anchor='mm')
dn.text((128, 86), 'STILL WAITING...', font=font(20, 'arialbd'), fill=(128, 66, 56), anchor='mm')
NOTE_T = p.texture('rh_note', note)

# Matching red brick from compmedhos1_lae for the back stoop
BRICK_T = p.texture('rh_brick', like=('comedhos1_la', 'sjmhoodlawn9s'))

# ---------------------------------------------------------------------------------------------------- room shell & partitions
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall_face(axis, at, a0, a1, facing, holes=(), tex=WALL_T, tile_sz=1.8, trim=True):
    """Full-height worn off-white/beige plaster wall, subtly stained along ceiling & floor edges."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                v0 = 1.0 - (z - F) / (H - F)
                v1 = 1.0 - (z1 - F) / (H - F)
                tu0, tu1 = u0 / tile_sz, u1 / tile_sz
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, tex, (255, 255, 255),
                       uv=[(tu0, v0), (tu1, v0), (tu1, v1), (tu0, v1)])
            z = max(z, g1)
    if trim:
        for z0, z1, col, thick in ((F, F + 0.09, WOOD_TRIM, 0.02), (H - 0.05, H, CORNICE_COL, 0.016)):
            for u0, u1 in zip(cuts, cuts[1:]):
                if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                    v0, v1 = sorted((at, at + thick * facing))
                    low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                    m.box(low, high, OAK_T if z0 == F else TRIM_TEX, col)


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


# Worn wood strip floor in living/shack/kitchen, aged ceramic tile in bathroom
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.35)
flat(X0, Y0, BATH_X, BATH_Y, F + 0.004, True, TILE_T, 0.90)
# Doorway thresholds extended to the outer wall plane so zero slit shows (1 mm above F to avoid coplanar overlap with building)
flat(DF_RAW[0], Y1, DF_RAW[1], 4.18, F, True, FLOOR_T, 1.35)
flat(DB_RAW[0], -5.475, DB_RAW[1], Y0, F, True, FLOOR_T, 1.35)

# Plain aged beige plaster ceiling (no dark rafters, like a real Idlewood house)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 2.2, light=1.02)

m.solid((X0 - 0.24, Y0 - 0.24, F - 0.14), (X1 + 0.24, Y1 + 0.24, F))
m.solid((X0 - 0.1, Y0 - 0.1, H), (X1 + 0.1, Y1 + 0.1, H + 0.1))

front_holes = [(DF[0], DF[1], F, DF[2]), (*WIN_SINGLE, SILL, HEAD), (*WIN_DOUBLE, SILL, HEAD)]
back_holes = [(DB[0], DB[1], F, DB[2])]

wall_face(0, X0, Y0, Y1, 1)
wall_face(0, X1, Y0, Y1, -1)
wall_face(1, Y1, X0, X1, -1, front_holes)
wall_face(1, Y0, X0, X1, 1, back_holes)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(0, X1, Y0, Y1, 1)
solid_wall(1, Y1, X0, X1, 1, front_holes)
solid_wall(1, Y0, X0, X1, -1, back_holes)

# Interior partition 1: Bathroom north wall (y = -3.05..-2.93, x = -4.72..-2.10)
m.box((X0, BATH_Y - 0.12, F), (BATH_X + 0.12, BATH_Y, H), TRIM_TEX, (226, 218, 200), tile=1.8, solid=True)
wall_face(1, BATH_Y + 0.003, X0, BATH_X + 0.12, 1, trim=False)
wall_face(1, BATH_Y - 0.123, X0, BATH_X + 0.12, -1, trim=False)
# Lower bathroom tile band ONLY on inside face of bathroom walls (faded aged sage ceramic tile)
flat_bath_n = [(X0, BATH_Y - 0.127, F), (BATH_X, BATH_Y - 0.127, F), (BATH_X, BATH_Y - 0.127, F + 1.15), (X0, BATH_Y - 0.127, F + 1.15)]
m.face(flat_bath_n, (0, -1, 0), TILE_WALL_T, tile=0.95)
m.face([(X0, Y0 + 0.005, F), (BATH_X, Y0 + 0.005, F), (BATH_X, Y0 + 0.005, F + 1.15), (X0, Y0 + 0.005, F + 1.15)], (0, 1, 0), TILE_WALL_T, tile=0.95)
m.face([(X0 + 0.005, Y0, F), (X0 + 0.005, BATH_Y - 0.12, F), (X0 + 0.005, BATH_Y - 0.12, F + 1.15), (X0 + 0.005, Y0, F + 1.15)], (1, 0, 0), TILE_WALL_T, tile=0.95)

# Interior partition 2: Bathroom east wall (x = -2.10..-1.98, y = -5.20..-2.93) with 0.89 x 2.07 doorway
m.box((BATH_X, Y0, F), (BATH_X + 0.12, BATH_DOOR[0], H), TRIM_TEX, (226, 218, 200), tile=1.8, solid=True)
m.box((BATH_X, BATH_DOOR[1], F), (BATH_X + 0.12, BATH_Y, H), TRIM_TEX, (226, 218, 200), tile=1.8, solid=True)
m.box((BATH_X, BATH_DOOR[0], BATH_DOOR[2]), (BATH_X + 0.12, BATH_DOOR[1], H), TRIM_TEX, (226, 218, 200), tile=1.8, solid=True)
bath_holes = [(BATH_DOOR[0], BATH_DOOR[1], F, BATH_DOOR[2])]
wall_face(0, BATH_X + 0.123, Y0, BATH_Y, 1, bath_holes, trim=False)
wall_face(0, BATH_X - 0.003, Y0, BATH_Y, -1, bath_holes, trim=False)
# Worn wood door casing on both sides of bathroom doorway
for dy in (BATH_DOOR[0], BATH_DOOR[1]):
    m.box((BATH_X - 0.02, dy - 0.03, F), (BATH_X + 0.14, dy + 0.03, BATH_DOOR[2] + 0.03), OAK_T, WOOD_TRIM)
m.box((BATH_X - 0.02, BATH_DOOR[0] - 0.03, BATH_DOOR[2]), (BATH_X + 0.14, BATH_DOOR[1] + 0.03, BATH_DOOR[2] + 0.05), OAK_T, WOOD_TRIM)

# Interior partition 3: Short divider between sleeping alcove (head of bed) and kitchen (x = -4.72..-2.70, y = -0.10..0.02)
m.box((X0, -0.10, F), (-2.70, 0.02, H), TRIM_TEX, (226, 218, 200), tile=1.8, solid=True)
wall_face(1, 0.023, X0, -2.70, 1, trim=False)
wall_face(1, -0.103, X0, -2.70, -1, trim=False)
m.box((-2.70, -0.12, F), (-2.64, 0.04, H), OAK_T, WOOD_TRIM, solid=True)

m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(a0, a1, z0, z1, mullions=1):
    fc = (136, 128, 112)  # weathered beige-grey painted wood matching outside compmedhos1_lae
    def bx(u0, u1, w0, w1, deep=0.04):
        frames.mesh.box((u0, GLASS_Y - deep, w0), (u1, GLASS_Y + deep, w1), TRIM_TEX, fc)
    bx(a0, a1, z0, z0 + 0.05)
    bx(a0, a1, z1 - 0.05, z1)
    bx(a0, a0 + 0.05, z0, z1)
    bx(a1 - 0.05, a1, z0, z1)
    bx(a0, a1, (z0 + z1) / 2 - 0.02, (z0 + z1) / 2 + 0.02, deep=0.025)
    for k in range(1, mullions):
        mu = a0 + (a1 - a0) * k / mullions
        bx(mu - 0.035, mu + 0.035, z0, z1, deep=0.035)
    # Clear glass pane
    glass.mesh.face([(a0 + 0.03, GLASS_Y, z0 + 0.03), (a1 - 0.03, GLASS_Y, z0 + 0.03),
                     (a1 - 0.03, GLASS_Y, z1 - 0.03), (a0 + 0.03, GLASS_Y, z1 - 0.03)],
                    (0, -1, 0), 'a51_glass', (216, 226, 234), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((a0, GLASS_Y - 0.02, z0), (a1, GLASS_Y + 0.02, z1))
    # Interior painted windowsill
    frames.mesh.box((a0 - 0.04, Y1 - 0.07, z0 - 0.045), (a1 + 0.04, Y1 + 0.01, z0 + 0.008), TRIM_TEX, (164, 156, 140))


build_window(*WIN_SINGLE, SILL, HEAD, mullions=1)
build_window(*WIN_DOUBLE, SILL, HEAD, mullions=2)

# Door reveal jamb panels filling exact gap between raw comptdoor1 and 0.89 x 2.07 opening (weathered taupe-grey exterior trim)
TRIM_EXT = (112, 104, 88)
frames.mesh.box((DF_RAW[0] - 0.005, Y1 + 0.02, -2.065), (DF[0], 4.175, DF_RAW[3] + 0.005), TRIM_TEX, TRIM_EXT, solid=True)
frames.mesh.box((DF[1], Y1 + 0.02, -2.065), (DF_RAW[1] + 0.005, 4.175, DF_RAW[3] + 0.005), TRIM_TEX, TRIM_EXT, solid=True)
frames.mesh.box((DF[0], Y1 + 0.02, DF[2]), (DF[1], 4.175, DF_RAW[3] + 0.005), TRIM_TEX, TRIM_EXT, solid=True)

frames.mesh.box((DB_RAW[0] - 0.005, -5.475, -2.72), (DB[0], Y0 - 0.02, 0.095), TRIM_TEX, TRIM_EXT, solid=True)
frames.mesh.box((DB[1], -5.475, -2.72), (DB_RAW[1] + 0.005, Y0 - 0.02, 0.095), TRIM_TEX, TRIM_EXT, solid=True)
frames.mesh.box((DB[0], -5.475, DB[2]), (DB[1], Y0 - 0.02, 0.095), TRIM_TEX, TRIM_EXT, solid=True)
frames.mesh.box((DB[0], -5.475, -2.72), (DB[1], Y0 - 0.02, F - 0.01), TRIM_TEX, TRIM_EXT, solid=True)
# Slim neat lintel trim over the upper back door opening
frames.mesh.box((DB_RAW[0] - 0.02, -5.49, 0.04), (DB_RAW[1] + 0.02, -5.465, 0.14), TRIM_TEX, TRIM_EXT)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging doors (0.95 x 2.10 m, 3 cm rebate inside 0.89 x 2.07 opening)
front_door = p.door('worn', (DF_C - 0.475, 4.04, F), 0)
back_door = p.door('panel', (DB_C - 0.475, -5.30, F), 0)
bath_door = p.door('panel', (BATH_X + 0.06, BATH_DOOR[0] - 0.03, F), 90)

# Exterior callsign plaque beside front door (correct outward +y winding!)
_sw, _sh, _sd = 0.56, 0.28, 0.025
_sv = np.array([
    [-_sw / 2, _sd, -0.2], [_sw / 2, _sd, -0.2], [_sw / 2, _sd, -0.2 + _sh], [-_sw / 2, _sd, -0.2 + _sh],
    [-_sw / 2, -0.005, -0.2], [_sw / 2, -0.005, -0.2], [_sw / 2, -0.005, -0.2 + _sh], [-_sw / 2, -0.005, -0.2 + _sh],
], float)
_st = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 7, 3], [0, 4, 7], [1, 6, 5], [1, 2, 6], [3, 6, 2], [3, 7, 6], [0, 5, 4], [0, 1, 5]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, 1, 0]] * 4 + [[0, -1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [dff.material('rh_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)), dff.material(OAK_T, (*WOOD_TRIM, 255), (1.0, 0.0, 1.0))]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (1.16, 4.195, F + 1.56))

# Exterior masonry steps built as a separate outside model via p.wall_sign (keeps them out of pack.py & interior bounds!)
import col as _col
_step_parts = []
_step_col = _col.Collision('rh_steps', 0)
_brick_shade = (164, 152, 144, 255)  # weathered dusty red brick matching the game's porch

def _add_step(x0, y0, z0, x1, y1, z1):
    # Centered around building origin (0, 0, 0)
    verts = np.array([
        [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
        [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1],
    ], float)
    faces = [
        (4, 5, 6, 7, (0, 0, 1), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]),
        (0, 3, 2, 1, (0, 0, -1), [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]),
        (0, 1, 5, 4, (0, -1, 0), [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]),
        (2, 3, 7, 6, (0, 1, 0), [(x1, z0), (x0, z0), (x0, z1), (x1, z1)]),
        (3, 0, 4, 7, (-1, 0, 0), [(y1, z0), (y0, z0), (y0, z1), (y1, z1)]),
        (1, 2, 6, 5, (1, 0, 0), [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]),
    ]
    pv, pt, puv, pn = [], [], [], []
    for a, b, c, d, n, uvs in faces:
        base = len(pv)
        pv.extend([verts[a], verts[b], verts[c], verts[d]])
        pt.extend([[base, base + 1, base + 2], [base, base + 2, base + 3]])
        puv.extend([(u / 1.1, v / 1.1) for u, v in uvs])
        pn.extend([n] * 4)
    day = np.full((len(pv), 4), _brick_shade, np.uint8)
    _step_parts.append(dff.Part(np.array(pv, float), np.array(pt), np.zeros(len(pt), int),
                                [dff.material(BRICK_T, _brick_shade, (1.0, 0.0, 1.0))],
                                np.array(puv, float), np.array(pn, float), day, day))
    _step_col.boxes.append((x0, y0, z0, x1, y1, z1, 0, 0, 43, 0))

# Red-brick back stoop (3 risers <= 0.21 m each, matching the front brick steps!)
_add_step(DB_C - 0.88, -6.02, -2.68, DB_C + 0.88, -5.49, -2.07)
_add_step(DB_C - 0.96, -6.38, -2.68, DB_C + 0.96, -6.02, -2.27)
_add_step(DB_C - 1.04, -6.74, -2.68, DB_C + 1.04, -6.38, -2.47)
# Intermediate front brick risers so every single step from lawn (-2.656) to landing (-2.070) is <= 0.19 m!
_add_step(-0.92, 4.71, -2.40, 0.58, 5.02, -2.22)
_add_step(-1.02, 5.21, -2.68, 0.68, 5.52, -2.53)
_steps_thing = p.wall_sign([dff.merge(_step_parts)], (0, 0, 0), name='ar_radioham_steps')
_steps_thing.collision = _step_col

# ---------------------------------------------------------------------------------------------------- cut compmedhos1_lae -> own model 102240!
# compmedhos1_lae (model 3582) is placed 22 times across Los Santos, so swap ONLY this instance.
ROOM = ((X0 - 0.02, Y0 - 0.02, -2.06), (X1 + 0.02, Y1 + 0.02, 0.695))
vis_holes = [
    ((DF_RAW[0], Y1 - 0.01, -2.065), (DF_RAW[1], 4.20, DF_RAW[3])),
    ((DB_RAW[0], -5.50, -2.065), (DB_RAW[1], Y0 + 0.01, 0.09)),
    ((WIN_SINGLE[0], Y1 - 0.01, SILL), (WIN_SINGLE[1], 4.20, HEAD)),
    ((WIN_DOUBLE[0], Y1 - 0.01, SILL), (WIN_DOUBLE[1], 4.20, HEAD)),
]
col_holes = [
    ((DF_RAW[0], Y1 - 0.01, -2.06), (DF_RAW[1], 4.25, DF_RAW[3])),
    ((DB_RAW[0], -5.55, -2.06), (DB_RAW[1], Y0 + 0.01, 0.11)),
    ((WIN_SINGLE[0], Y1 - 0.01, SILL), (WIN_SINGLE[1], 4.25, HEAD)),
    ((WIN_DOUBLE[0], Y1 - 0.01, SILL), (WIN_DOUBLE[1], 4.25, HEAD)),
]
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
parts.append(cut.frame((DF_RAW[0], Y1, -2.07), (DF_RAW[1], 4.188, DF_RAW[3]), 1, 'bow_dryclean_bricks', uv=0.25))
parts.append(cut.frame((DB_RAW[0], -5.484, -2.07), (DB_RAW[1], Y0, 0.09), 1, 'bow_dryclean_bricks', uv=0.25))
parts.append(cut.frame((WIN_SINGLE[0], Y1, SILL), (WIN_SINGLE[1], 4.188, HEAD), 1, 'bow_dryclean_bricks', uv=0.25))
parts.append(cut.frame((WIN_DOUBLE[0], Y1, SILL), (WIN_DOUBLE[1], 4.188, HEAD), 1, 'bow_dryclean_bricks', uv=0.25))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))

old_num = B.number
new_b = scene.Thing(B.name, B.archive, B.position, B.rows, parts, solid, B.number, B.quaternion)
new_b.outside = True
p.model(new_b, name='ar_radioham_bldg')
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (old_num, new_b.number, *new_b.position))
p.context[p.context.index(B)] = new_b
p.building = new_b
B = new_b

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def uv_panel(mesh, face_pts, normal, quad_idx, light=1.22):
    """Map one quadrant (0=A top-left, 1=B top-right, 2=C bot-left, 3=D bot-right) of rh_radios onto a face (unmirrored!)."""
    u0, u1 = (0.0, 0.5) if quad_idx % 2 == 0 else (0.5, 1.0)
    v0, v1 = (0.0, 0.5) if quad_idx < 2 else (0.5, 1.0)
    mesh.face(face_pts, normal, RADIO_T, (255, 255, 255), uv=[(u1, v1), (u0, v1), (u0, v0), (u1, v0)], light=light)


def radio_box(mesh, x_front, y0, y1, z0, z1, depth, body_col, quad_idx):
    """One closed solid receiver / transceiver / homebrew unit facing -x (into the shack from the north wall)."""
    mesh.box((x_front, y0, z0), (x_front + depth, y1, z1), STEEL, body_col)
    # Warmly glowing front panel pulled 3 mm forward for crisp read + zero z-fighting
    uv_panel(mesh, [(x_front - 0.003, y0 + 0.015, z0 + 0.015), (x_front - 0.003, y1 - 0.015, z0 + 0.015),
                    (x_front - 0.003, y1 - 0.015, z1 - 0.015), (x_front - 0.003, y0 + 0.015, z1 - 0.015)],
             (-1, 0, 0), quad_idx, light=1.12)
    # 3D protruding main tuning knob
    zm = (z0 + z1) / 2
    mesh.rod((x_front - 0.032, y0 + (y1 - y0) * 0.52, zm - 0.03), (x_front - 0.003, y0 + (y1 - y0) * 0.52, zm - 0.03),
             min(0.038, (z1 - z0) * 0.14), STEEL, (32, 34, 36), sides=8)


def mag_stack(mesh, cx, cy, z, count=5, w=0.22, d=0.29, seed=0):
    """A realistic leaning stack of 1992 amateur radio magazines on the floor or shelf."""
    r = np.random.RandomState(seed)
    h = 0.018
    for i in range(count):
        ox, oy = r.uniform(-0.025, 0.025), r.uniform(-0.025, 0.025)
        col = ((198, 192, 178), (182, 168, 146), (168, 176, 178), (194, 178, 168))[i % 4]
        mesh.box((cx - w / 2 + ox, cy - d / 2 + oy, z + i * h),
                 (cx + w / 2 + ox, cy + d / 2 + oy, z + (i + 1) * h - 0.001),
                 MAG_T if i == count - 1 else STEEL, col, fit=(i == count - 1))


# ---------------------------------------------------------------------------------------------------- 1. WALL OF RECEIVERS & HOME-MADE SETS (north wall x = 4.82)
shack = sets.Set(p, 'radio wall', (0, 0, 0), 270, 10)
rm = shack.mesh
RY0, RY1 = -0.35, 3.45   # 3.80 m wide radio wall, safely clear of front wall (3.92) and soldering bench (-0.85)
DESK_X0 = 4.14           # 0.68 m deep operating desk

# Operating desk top (0.74 m high) with open knee-space at y = 1.00..2.10 for the single swivel chair!
rm.box((DESK_X0, RY0, F + 0.70), (X1, RY1, F + 0.745), OAK_T, (152, 114, 78))
rm.box((DESK_X0, RY0, F), (X1, RY0 + 0.06, F + 0.70), OAK_T, OAK_DARK)
rm.box((DESK_X0, RY1 - 0.06, F), (X1, RY1, F + 0.70), OAK_T, OAK_DARK)
rm.box((DESK_X0 + 0.06, 0.94, F), (X1, 1.00, F + 0.70), OAK_T, OAK_DARK)
rm.box((DESK_X0 + 0.06, 2.10, F), (X1, 2.16, F + 0.70), OAK_T, OAK_DARK)
# Under-desk side shelves holding heavy power supplies & backup speakers
rm.box((DESK_X0 + 0.08, RY0 + 0.06, F + 0.16), (X1, 0.94, F + 0.19), OAK_T, OAK_MID)
rm.box((DESK_X0 + 0.08, 2.16, F + 0.16), (X1, RY1 - 0.06, F + 0.19), OAK_T, OAK_MID)
# Floor-mounted speaker cabinet & heavy HV power supply under left/right bays
rm.box((DESK_X0 + 0.12, -0.22, F + 0.19), (X1 - 0.04, 0.28, F + 0.56), STEEL, (46, 48, 54))
rm.box((DESK_X0 + 0.12, 2.28, F + 0.19), (X1 - 0.04, 2.86, F + 0.58), STEEL, (64, 70, 56))
radio_box(rm, DESK_X0 + 0.12, 0.34, 0.88, F + 0.19, F + 0.52, 0.38, (52, 56, 62), 3)

# Floor-to-ceiling rack uprights and 3 sturdy steel/oak equipment shelves above desk
for uy in (RY0 + 0.04, 0.94, 2.16, RY1 - 0.04):
    rm.box((X1 - 0.44, uy - 0.025, F + 0.745), (X1, uy + 0.025, F + 2.34), STEEL, (44, 48, 54))
for sz in (1.24, 1.74, 2.24):
    rm.box((X1 - 0.44, RY0, F + sz), (X1, RY1, F + sz + 0.032), OAK_T, (118, 88, 60))

# TIER 0 (resting directly on desk z = F + 0.745): hero transceivers right in front of the swivel chair!
radio_box(rm, X1 - 0.40, -0.28, 0.32, F + 0.745, F + 1.08, 0.38, (60, 66, 74), 0)
radio_box(rm, X1 - 0.38, 0.38, 0.86, F + 0.745, F + 1.02, 0.36, (74, 82, 62), 2)
radio_box(rm, X1 - 0.40, 1.02, 1.62, F + 0.745, F + 1.06, 0.38, (40, 44, 50), 1)   # main HF transceiver!
radio_box(rm, X1 - 0.36, 1.68, 2.08, F + 0.745, F + 1.04, 0.34, (54, 58, 64), 0)   # sub-receiver
radio_box(rm, X1 - 0.40, 2.24, 2.84, F + 0.745, F + 1.10, 0.38, (44, 46, 52), 3)   # SWR / PSU bridge
radio_box(rm, X1 - 0.36, 2.92, 3.36, F + 0.745, F + 1.02, 0.34, (66, 74, 58), 2)

# TIER 1 (z = F + 1.272): receivers, homebrew sets, reel-to-reel logger
radio_box(rm, X1 - 0.40, -0.24, 0.34, F + 1.272, F + 1.59, 0.38, (48, 52, 58), 1)
radio_box(rm, X1 - 0.38, 0.40, 0.88, F + 1.272, F + 1.56, 0.36, (62, 68, 76), 0)
radio_box(rm, X1 - 0.40, 1.04, 1.56, F + 1.272, F + 1.60, 0.38, (72, 78, 60), 2)
radio_box(rm, X1 - 0.40, 1.62, 2.10, F + 1.272, F + 1.58, 0.38, (38, 40, 46), 3)
radio_box(rm, X1 - 0.38, 2.26, 2.82, F + 1.272, F + 1.58, 0.36, (58, 64, 72), 0)
radio_box(rm, X1 - 0.38, 2.90, 3.36, F + 1.272, F + 1.56, 0.36, (42, 46, 52), 1)

# TIER 2 (z = F + 1.772): vintage boatanchor receivers & homebrew linear amps
radio_box(rm, X1 - 0.38, -0.22, 0.32, F + 1.772, F + 2.09, 0.36, (66, 72, 56), 2)
radio_box(rm, X1 - 0.36, 0.42, 0.88, F + 1.772, F + 2.04, 0.34, (44, 48, 54), 3)
radio_box(rm, X1 - 0.38, 1.06, 1.58, F + 1.772, F + 2.08, 0.36, (56, 62, 70), 0)
radio_box(rm, X1 - 0.38, 1.64, 2.08, F + 1.772, F + 2.05, 0.36, (40, 44, 50), 1)
radio_box(rm, X1 - 0.36, 2.28, 2.80, F + 1.772, F + 2.04, 0.34, (70, 76, 58), 2)
radio_box(rm, X1 - 0.36, 2.92, 3.34, F + 1.772, F + 2.04, 0.34, (46, 48, 54), 3)

# Desk props directly in front of the swivel chair (y = 1.00..2.10, x = 4.26..4.42)
# Brass CW straight telegraph key
rm.box((4.29, 1.24, F + 0.745), (4.39, 1.38, F + 0.77), OAK_T, (72, 52, 36))
rm.box((4.32, 1.27, F + 0.77), (4.36, 1.36, F + 0.81), STEEL, (206, 174, 84))
# Vintage desk microphone
rm.rod((4.34, 1.62, F + 0.745), (4.34, 1.62, F + 0.78), 0.05, STEEL, (42, 44, 48), sides=8)
rm.rod((4.34, 1.62, F + 0.78), (4.34, 1.62, F + 0.94), 0.011, STEEL, (182, 186, 192), sides=6)
rm.rod((4.34, 1.62, F + 0.94), (4.28, 1.62, F + 0.97), 0.026, STEEL, (192, 196, 200), sides=8)
# Open 1992 paper station logbook + pencil
rm.box((4.26, 1.72, F + 0.745), (4.42, 1.98, F + 0.768), STEEL, (240, 234, 214))
rm.rod((4.28, 1.98, F + 0.775), (4.40, 2.02, F + 0.775), 0.006, STEEL, (226, 192, 68), sides=5)
# Warm gooseneck desk lamp at left edge of knee-space
rm.rod((4.32, 0.96, F + 0.745), (4.32, 0.96, F + 0.775), 0.068, STEEL, (58, 66, 62), sides=8)
rm.rod((4.32, 0.96, F + 0.775), (4.34, 1.04, F + 1.08), 0.010, STEEL, (148, 150, 148), sides=5)
rm.rod((4.30, 1.12, F + 1.02), (4.34, 1.04, F + 1.10), 0.090, STEEL, (64, 74, 68), sides=10, end_radius=0.030)
rm.face([(4.23, 1.08, F + 1.025), (4.37, 1.08, F + 1.025), (4.37, 1.18, F + 1.025), (4.23, 1.18, F + 1.025)],
        (0, 0, -1), STEEL, (226, 212, 178), light=1.28)
# Headphones resting beside the key
rm.rod((4.29, 2.18, F + 0.765), (4.35, 2.18, F + 0.765), 0.040, STEEL, (34, 36, 40), sides=8)
rm.rod((4.29, 2.30, F + 0.765), (4.35, 2.30, F + 0.765), 0.040, STEEL, (34, 36, 40), sides=8)
rm.rod((4.35, 2.18, F + 0.765), (4.35, 2.30, F + 0.765), 0.012, STEEL, (58, 60, 64), sides=5)

rm.solid((DESK_X0, RY0, F), (X1, RY1, F + 2.35))
shack.occupies((DESK_X0, RY0, F), (X1, RY1, F + 2.35))
rm.make()

# Operating desk props (shifted cleanly onto the 4.14 desk front!)
# Small tabletop props on the radio desk: coffee mug, push-button phone, music radio (silent until CJ switches it on!)
sets.cup(p, (4.21, 1.46, F + 0.745), 180, (226, 222, 210), mug=True, seed=1)
sets.telephone(p, (4.24, 2.52, F + 0.745), 180, (46, 48, 52), seed=2)
music.add(p, 'radio', (4.28, 2.56, F + 0.90), 'WCTR', hours=(0, 0), volume=0.35, reach=10)

# THE SINGLE SWIVEL CHAIR (1715 kb_swivelchair2, front is -y -> facing 0 turns -y to +x, straight into the radio wall!)
# collide=False lets the seated resident glide into the swivel chair cleanly without snagging on its square collision box.
chair = prop(1715, 3.50, 1.55, 0, collide=False)

# ---------------------------------------------------------------------------------------------------- 2. SOLDERING & REPAIR TABLE (standing height 0.88 m, north wall)
bench = sets.Set(p, 'soldering table', (0, 0, 0), 270, 20)
bm = bench.mesh
BY0, BY1 = -3.85, -0.85   # 3.00 m long along north wall (x = 4.82)
BX0 = 4.14                # 0.68 m deep
# Scarred workbench top (0.88 m high — standing bench so NO second chair is added!)
bm.box((BX0, BY0, F + 0.835), (X1, BY1, F + 0.88), OAK_T, (176, 146, 108))
for ly in (BY0 + 0.04, -2.35, BY1 - 0.04):
    bm.box((BX0 + 0.03, ly - 0.03, F), (BX0 + 0.09, ly + 0.03, F + 0.835), STEEL, (64, 68, 72))
    bm.box((X1 - 0.08, ly - 0.03, F), (X1 - 0.02, ly + 0.03, F + 0.835), STEEL, (64, 68, 72))
bm.box((BX0 + 0.06, BY0 + 0.04, F + 0.20), (X1 - 0.04, BY1 - 0.04, F + 0.23), OAK_T, (132, 102, 72))

# Pegboard tool wall above bench (x = 4.78, z = F + 1.02..F + 1.92) — tiled so holes stay crisp & round!
bm.box((X1 - 0.03, BY0 + 0.06, F + 1.02), (X1, BY1 - 0.06, F + 1.92), PEG_T, (255, 255, 255), tile=0.45)
# Hanging wrenches, pliers, screwdrivers on pegboard (muted steel & worn handles)
for ty, tl, col in ((-3.55, 0.28, (148, 150, 148)), (-3.38, 0.22, (140, 142, 140)), (-3.18, 0.24, (132, 78, 66)),
                    (-2.98, 0.22, (146, 126, 86)), (-2.76, 0.26, (142, 144, 142)), (-2.54, 0.20, (82, 92, 102))):
    bm.box((X1 - 0.05, ty - 0.014, F + 1.56 - tl), (X1 - 0.032, ty + 0.014, F + 1.56), STEEL, col)

# Glowing green CRT oscilloscope
bm.box((X1 - 0.44, -1.56, F + 0.88), (X1 - 0.04, -1.04, F + 1.18), STEEL, (68, 72, 72))
uv_panel(bm, [(X1 - 0.444, -1.54, F + 0.90), (X1 - 0.444, -1.06, F + 0.90),
              (X1 - 0.444, -1.06, F + 1.16), (X1 - 0.444, -1.54, F + 1.16)], (-1, 0, 0), 1, light=1.14)
# Dual-meter variable DC bench power supply
bm.box((X1 - 0.36, -2.06, F + 0.88), (X1 - 0.04, -1.66, F + 1.14), STEEL, (58, 60, 62))
uv_panel(bm, [(X1 - 0.364, -2.04, F + 0.90), (X1 - 0.364, -1.68, F + 0.90),
              (X1 - 0.364, -1.68, F + 1.12), (X1 - 0.364, -2.04, F + 1.12)], (-1, 0, 0), 3, light=1.10)
# Soldering station: heat-proof mat, half-soldered green PCB, soldering iron in stand, solder spool, damp sponge
bm.box((BX0 + 0.08, -2.78, F + 0.88), (X1 - 0.14, -2.22, F + 0.892), STEEL, (52, 54, 56))
bm.box((BX0 + 0.14, -2.68, F + 0.892), (BX0 + 0.42, -2.38, F + 0.902), PCB_T, (255, 255, 255), fit=True)
bm.box((BX0 + 0.14, -2.20, F + 0.88), (BX0 + 0.24, -2.10, F + 0.915), STEEL, (168, 152, 102))  # sponge tray
bm.rod((BX0 + 0.32, -2.14, F + 0.88), (BX0 + 0.32, -2.14, F + 0.97), 0.045, STEEL, (162, 162, 160), sides=10)  # solder reel
bm.rod((BX0 + 0.28, -2.84, F + 0.89), (BX0 + 0.40, -2.78, F + 1.03), 0.012, STEEL, (142, 88, 66), sides=6)     # iron handle
bm.rod((BX0 + 0.28, -2.84, F + 0.89), (BX0 + 0.20, -2.88, F + 0.81), 0.004, STEEL, (168, 168, 166), sides=5)
# Small multi-drawer parts organizer cabinet (worn grey-brown metal with dull grey drawers)
bm.box((X1 - 0.24, -3.76, F + 0.88), (X1 - 0.03, -3.02, F + 1.32), STEEL, (88, 74, 68))
for row in range(4):
    for col_i in range(5):
        dy0 = -3.72 + col_i * 0.135
        dz0 = F + 0.91 + row * 0.098
        bm.box((X1 - 0.25, dy0, dz0), (X1 - 0.238, dy0 + 0.12, dz0 + 0.082), STEEL, (166, 164, 158))
# Coiled black coax cable + spare cardboard component boxes on lower shelf
bm.rod((4.48, -1.65, F + 0.23), (4.48, -1.65, F + 0.33), 0.22, STEEL, (34, 36, 40), sides=12)
bm.rod((4.48, -1.65, F + 0.23), (4.48, -1.65, F + 0.335), 0.13, OAK_T, (132, 102, 72), sides=10)
bm.box((4.26, -3.45, F + 0.23), (4.72, -2.88, F + 0.56), OAK_T, (182, 148, 108))
bm.box((4.28, -2.76, F + 0.23), (4.70, -2.32, F + 0.49), OAK_T, (168, 136, 98))

bm.solid((BX0, BY0, F), (X1, BY1, F + 1.35))
bench.occupies((BX0, BY0, F), (X1, BY1, F + 1.95))
bm.make()

# ---------------------------------------------------------------------------------------------------- 3. SPARE PARTS & BATTERY RACK (east/back wall north side)
rack = sets.Set(p, 'spare rack', (0, 0, 0), 270, 25)
km = rack.mesh
RX0, RX1, RY = 2.65, 4.65, Y0 + 0.48
for rx in (RX0, 3.65, RX1):
    km.box((rx - 0.03, Y0, F), (rx + 0.03, Y0 + 0.06, F + 2.04), STEEL, (54, 58, 62))
    km.box((rx - 0.03, RY - 0.06, F), (rx + 0.03, RY, F + 2.04), STEEL, (54, 58, 62))
for sz in (0.14, 0.72, 1.32, 1.92):
    km.box((RX0, Y0, F + sz), (RX1, RY, F + sz + 0.035), OAK_T, (124, 92, 62))
# Heavy 12V lead-acid backup battery bank on bottom shelf with red/black terminals
for bx in (2.92, 3.30):
    km.box((bx - 0.14, Y0 + 0.08, F + 0.175), (bx + 0.14, Y0 + 0.34, F + 0.39), STEEL, (38, 40, 46))
    km.rod((bx - 0.08, Y0 + 0.21, F + 0.39), (bx - 0.08, Y0 + 0.21, F + 0.43), 0.02, STEEL, RED_LED, sides=6)
    km.rod((bx + 0.08, Y0 + 0.21, F + 0.39), (bx + 0.08, Y0 + 0.21, F + 0.43), 0.02, STEEL, (32, 34, 38), sides=6)
# Cardboard tube/parts boxes & spare receiver chassis
km.box((3.82, Y0 + 0.08, F + 0.175), (4.48, Y0 + 0.42, F + 0.56), OAK_T, (186, 152, 112))
km.box((2.82, Y0 + 0.08, F + 0.755), (3.44, Y0 + 0.40, F + 1.04), STEEL, (64, 70, 56))
km.box((3.78, Y0 + 0.10, F + 0.755), (4.52, Y0 + 0.42, F + 1.08), OAK_T, (176, 142, 102))
mag_stack(km, 3.12, Y0 + 0.24, F + 1.355, count=6, seed=101)
km.box((3.86, Y0 + 0.10, F + 1.355), (4.46, Y0 + 0.40, F + 1.62), STEEL, (52, 56, 62))
km.solid((RX0, Y0, F), (RX1, RY, F + 2.04))
rack.occupies((RX0, Y0, F), (RX1, RY, F + 2.04))
km.make()

# ---------------------------------------------------------------------------------------------------- 4. CABLES ALONG THE CEILING (coaxial feedlines & cleats!)
cables = sets.Set(p, 'ceiling cables', (0, 0, 0), 270, 30)
cb = cables.mesh

def catenary(p0, p1, sag, r=0.014, col=(30, 32, 36), segs=12):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    pts = []
    for i in range(segs + 1):
        t = i / segs
        q = p0 * (1 - t) + p1 * t
        q[2] -= sag * 4 * t * (1 - t)
        pts.append(q)
    for a, b in zip(pts, pts[1:]):
        cb.rod(a, b, r, STEEL, col, sides=5, caps=False)

# Grounded bulkhead RF feed-through plate high above the front double window (safe clear of window head 0.102!)
cb.box((2.58, Y1 - 0.04, H - 0.34), (3.62, Y1, H - 0.08), STEEL, (68, 72, 78))
for fx in (2.72, 2.94, 3.16, 3.38, 3.52):
    cb.rod((fx, Y1 - 0.08, H - 0.21), (fx, Y1 - 0.02, H - 0.21), 0.022, STEEL, (194, 174, 112), sides=6)

# 5 drooping thick dark coaxial cables + 1 grey ribbon feedline from top of radio wall across ceiling to feed-through plate
for fx, ry, sag, r, col in (
    (2.72, 2.85, 0.20, 0.022, (36, 36, 38)),
    (2.94, 2.15, 0.26, 0.020, (42, 42, 44)),
    (3.16, 1.45, 0.23, 0.024, (34, 34, 36)),
    (3.38, 0.65, 0.28, 0.019, (46, 46, 48)),
    (3.52, -0.05, 0.24, 0.021, (102, 102, 100)),
):
    catenary((4.52, ry, H - 0.10), (fx, Y1 - 0.06, H - 0.21), sag, r=r, col=col)
    # Hanger strap & ceiling plate reaching straight down to actually clamp the sagging cable
    mx, my = (4.52 + fx) / 2, (ry + Y1 - 0.06) / 2
    mz = (H - 0.10 + H - 0.21) / 2 - sag
    cb.box((mx - 0.035, my - 0.035, H - 0.025), (mx + 0.035, my + 0.035, H), STEEL, (124, 124, 122))
    cb.rod((mx, my, H - 0.025), (mx, my, mz), 0.008, STEEL, (108, 108, 106), sides=4)
# Vertical coax drop behind the corner receiver so the ceiling bundle visibly connects down into the shack!
catenary((4.52, 2.85, H - 0.10), (4.58, 3.30, F + 2.02), 0.06, r=0.020, col=(36, 36, 38))
# 2 cables running along north wall from radio wall to soldering bench & spare battery rack
catenary((4.52, -0.20, H - 0.10), (4.52, -2.10, H - 0.12), 0.18, r=0.020, col=(36, 36, 38))
catenary((4.52, -2.10, H - 0.12), (4.10, Y0 + 0.25, H - 0.14), 0.20, r=0.019, col=(44, 44, 46))
cb.make()

# ---------------------------------------------------------------------------------------------------- 5. QSL CARD BOARDS, DX MAP, PHOTO & SINGLE JOKE NOTE
def hang(x, y, z, facing, texture, width, height, name, frame=OAK_DARK, light=0.92):
    s = sets.Set(p, 'hang ' + name, (x, y, z), facing, 15)
    # Slim solid wooden frame behind face
    s.mesh.box((-width / 2 - 0.03, -0.018, -height / 2 - 0.03), (width / 2 + 0.03, 0.0, height / 2 + 0.03), OAK_T, frame)
    s.mesh.face([(-width / 2, -0.022, -height / 2), (width / 2, -0.022, -height / 2),
                 (width / 2, -0.022, height / 2), (-width / 2, -0.022, height / 2)],
                (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=light)
    s.mesh.make()

# Two calm QSL card boards near the radio shack & bench (sleeping corner left plain and quiet)
hang(1.16, Y1 - 0.005, F + 1.54, 270, QSL_A_T, 1.12, 0.94, 'qsl_front')
hang(X1 - 0.005, -4.52, F + 1.52, 180, QSL_B_T, 1.04, 0.88, 'qsl_bench')

# Framed vintage Great-Circle DX World Map beside back door (facing 90 -> +y into room)
hang(1.70, Y0 + 0.005, F + 1.58, 90, DX_T, 1.04, 1.04, 'dx_map', light=0.90)

# Real game photograph of Los Santos framed on front wall south of front door (slightly muted/aged)
_photo = pictures.photo((1965, -1625, 22), (2040, -1655, 16), (256, 256))
_photo = Image.fromarray(_desat(np.asarray(_photo, float), keep=0.62, gain=0.90).astype(np.uint8))
sets.picture(p, (-1.62, Y1, F), 270, image=_photo, width=0.84, height=0.64, z=1.60, mount=0.03, frame=OAK_DARK)

# One tiny faded joke note pinned beside the radio wall on the front wall
hang(1.16, Y1 - 0.005, F + 0.80, 270, NOTE_T, 0.34, 0.17, 'mars_note', frame=WOOD_TRIM, light=0.92)

# ---------------------------------------------------------------------------------------------------- 6. NARROW SINGLE BED & SLEEPING ALCOVE (south-front)
# Bed tucked along south wall x = -4.68..-3.70, y = 0.05..2.07 (1.85 m clear of front single window at y = 3.92!)
bed = sets.Set(p, 'narrow bed', (0, 0, 0), 270, 40)
bd = bed.mesh
# Oak frame & legs
bd.box((-4.68, 0.05, F), (-3.70, 0.12, F + 0.86), OAK_T, OAK_DARK)          # headboard against divider wall y=0.02
bd.box((-4.68, 2.02, F), (-3.70, 2.08, F + 0.46), OAK_T, OAK_DARK)          # low footboard
bd.box((-4.68, 0.12, F + 0.18), (-3.70, 2.02, F + 0.32), OAK_T, OAK_MID)    # box frame
# Mattress, turned-down white sheet, wool plaid blanket, plump pillow
bd.box((-4.65, 0.12, F + 0.32), (-3.72, 2.02, F + 0.49), STEEL, (238, 234, 224))
bd.box((-4.66, 0.56, F + 0.35), (-3.70, 2.03, F + 0.52), PLAID_T, (255, 255, 255), tile=0.75)
bd.box((-4.66, 0.46, F + 0.49), (-3.70, 0.62, F + 0.535), STEEL, (242, 240, 234))   # crisp sheet fold
bd.box((-4.52, 0.16, F + 0.49), (-3.84, 0.46, F + 0.62), STEEL, (240, 236, 226))    # pillow
# Nightstand next to bed (x = -3.60..-3.12, y = 0.05..0.52) with digital red-LED alarm clock & bedside lamp
bd.box((-3.60, 0.05, F), (-3.12, 0.52, F + 0.56), OAK_T, OAK_DARK)
bd.box((-3.52, 0.14, F + 0.56), (-3.32, 0.28, F + 0.64), STEEL, (38, 38, 40))
bd.face([(-3.52, 0.282, F + 0.575), (-3.32, 0.282, F + 0.575), (-3.32, 0.282, F + 0.63), (-3.52, 0.282, F + 0.63)],
        (0, 1, 0), STEEL, (164, 72, 62), light=1.18)
bd.rod((-3.24, 0.24, F + 0.56), (-3.24, 0.24, F + 0.78), 0.025, STEEL, (132, 118, 92), sides=8)
bd.rod((-3.24, 0.24, F + 0.78), (-3.24, 0.24, F + 0.96), 0.11, STEEL, (206, 194, 168), sides=10, end_radius=0.075)
bd.face([(-3.32, 0.16, F + 0.785), (-3.16, 0.16, F + 0.785), (-3.16, 0.32, F + 0.785), (-3.32, 0.32, F + 0.785)],
        (0, 0, -1), STEEL, (224, 210, 178), light=1.18)
# Narrow wooden wardrobe against south wall (y = 2.68..3.48, clear of front wall 3.92 and single window)
bd.box((-4.70, 2.68, F), (-4.18, 3.48, F + 1.82), OAK_T, (112, 92, 70))
bd.box((-4.18, 2.72, F + 0.08), (-4.16, 3.06, F + 1.76), OAK_T, (128, 106, 82))
bd.box((-4.18, 3.10, F + 0.08), (-4.16, 3.44, F + 1.76), OAK_T, (128, 106, 82))
bd.rod((-4.15, 3.01, F + 0.94), (-4.15, 3.01, F + 1.06), 0.012, STEEL, (166, 152, 114), sides=6)
bd.rod((-4.15, 3.15, F + 0.94), (-4.15, 3.15, F + 1.06), 0.012, STEEL, (166, 152, 114), sides=6)
bd.solid((-4.68, 0.05, F), (-3.70, 2.08, F + 0.56))
bd.solid((-3.60, 0.05, F), (-3.12, 0.52, F + 0.56))
bd.solid((-4.70, 2.68, F), (-4.18, 3.48, F + 1.82))
bed.occupies((-4.68, 0.05, F), (-3.12, 2.08, F + 0.96))
bed.occupies((-4.70, 2.68, F), (-4.18, 3.48, F + 1.82))
bd.make()

# ONE worn vintage rug (ah_bantisto) in front of the radio desk & swivel chair
rugs = sets.Set(p, 'rugs', (0, 0, 0), 270, 45)
rugs.mesh.face([(2.15, 0.55, F + 0.006), (3.95, 0.55, F + 0.006), (3.95, 2.55, F + 0.006), (2.15, 2.55, F + 0.006)],
               (0, 0, 1), RUG_T, fit=True)
rugs.mesh.make()

# Small lived-in foyer & back-hall details (keeps center open while removing empty hall feel!)
hall_props = sets.Set(p, 'hall props', (0, 0, 0), 270, 48)
hp = hall_props.mesh
# Wooden coat stand / hat rack just left of front door
hp.box((-1.32, 3.24, F), (-0.98, 3.58, F + 0.05), OAK_T, OAK_DARK)
hp.rod((-1.15, 3.41, F + 0.05), (-1.15, 3.41, F + 1.72), 0.032, OAK_T, OAK_DARK, sides=8)
for a in (0, 90, 180, 270):
    ar = math.radians(a)
    hp.rod((-1.15, 3.41, F + 1.62), (-1.15 + 0.16 * math.cos(ar), 3.41 + 0.16 * math.sin(ar), F + 1.72),
           0.014, STEEL, (196, 174, 112), sides=6)
hp.solid((-1.32, 3.24, F), (-0.98, 3.58, F + 1.72))
# Low wooden antenna-parts crate & coiled cable beside the back door (east wall north side)
hp.box((0.92, -4.98, F), (1.42, -4.52, F + 0.42), OAK_T, (162, 128, 92))
hp.rod((1.17, -4.75, F + 0.42), (1.17, -4.75, F + 0.52), 0.18, STEEL, (30, 32, 36), sides=12)
hp.rod((1.17, -4.75, F + 0.42), (1.17, -4.75, F + 0.525), 0.10, OAK_T, (162, 128, 92), sides=10)
hp.solid((0.92, -4.98, F), (1.42, -4.52, F + 0.54))
# Small wooden coffee/reference side-table near center-south of shack holding a couple manuals (clear of walkways!)
hp.box((0.96, -1.60, F + 0.46), (1.68, -0.96, F + 0.50), OAK_T, (148, 110, 74))
for lx in (1.02, 1.56):
    for ly in (-1.54, -1.08):
        hp.box((lx, ly, F), (lx + 0.06, ly + 0.06, F + 0.46), OAK_T, OAK_DARK)
mag_stack(hp, 1.24, -1.28, F + 0.50, count=4, seed=9)
hp.box((1.42, -1.50, F + 0.50), (1.62, -1.16, F + 0.62), STEEL, (64, 66, 68))  # small portable SW radio
uv_panel(hp, [(1.416, -1.49, F + 0.51), (1.416, -1.17, F + 0.51),
              (1.416, -1.17, F + 0.61), (1.416, -1.49, F + 0.61)], (-1, 0, 0), 0, light=1.08)
hp.solid((0.96, -1.60, F), (1.68, -0.96, F + 0.62))
hall_props.mesh.make()

# ---------------------------------------------------------------------------------------------------- 7. GALLEY KITCHENETTE (south-middle, x = -4.72)
# 2147 cj_kitch1_fridge (back at +y=0.508, front door at -y=-0.328 -> facing 0 puts back at -x wall & door facing +x into room!)
prop(2147, -4.18, -0.66, 0)
# Worn beige-taupe & wood-top sink counter (y = -2.24..-1.18, x = -4.70..-4.06)
kit = sets.Set(p, 'kitchenette', (0, 0, 0), 270, 50)
km2 = kit.mesh
km2.box((-4.70, -2.24, F), (-4.06, -1.18, F + 0.85), TRIM_TEX, (152, 138, 118))
km2.box((-4.70, -2.26, F + 0.85), (-4.03, -1.16, F + 0.89), OAK_T, (164, 138, 108))
km2.box((-4.58, -1.96, F + 0.89), (-4.18, -1.46, F + 0.902), STEEL, (112, 114, 114))  # recessed sink basin
km2.rod((-4.38, -1.71, F + 0.902), (-4.38, -1.71, F + 0.908), 0.03, STEEL, (42, 42, 44), sides=8)
# Kettle & coffee canister
km2.rod((-4.32, -1.32, F + 0.89), (-4.32, -1.32, F + 1.04), 0.085, STEEL, (156, 158, 158), sides=10)
km2.box((-4.58, -2.18, F + 0.89), (-4.42, -2.02, F + 1.06), STEEL, (132, 86, 76))
# Wall shelf above kitchen counter with muted tins
km2.box((-4.70, -2.24, F + 1.54), (-4.42, -1.20, F + 1.575), OAK_T, (138, 114, 86))
for sy, col in ((-2.06, (176, 162, 128)), (-1.82, (136, 90, 78)), (-1.58, (108, 124, 112)), (-1.36, (194, 188, 174))):
    km2.rod((-4.54, sy, F + 1.575), (-4.54, sy, F + 1.74), 0.055, STEEL, col, sides=8)
km2.solid((-4.70, -2.24, F), (-4.03, -1.16, F + 0.89))
kit.occupies((-4.70, -2.24, F), (-4.03, -1.16, F + 1.76))
km2.make()
sets.tap(p, (-4.56, -1.71, F + 0.89), 0, seed=51)
sets.cooker(p, (-4.70, -2.59, F), 0, colour=(204, 198, 186), width=0.66, deep=0.62, seed=52)

# ---------------------------------------------------------------------------------------------------- 8. SMALL TILED BATHROOM (south-back)
# 2514 cj_toilet1 (back tank at +y=0.514, front bowl at -y -> facing 90 puts tank at back wall y=-5.20, bowl facing +y!)
prop(2514, -3.85, -4.67, 90)
# 2523 cj_b_sink3 (back at +y=0.514, offset +x=0.21..0.81 -> facing 0 puts back at south wall x=-4.72, basin at y=-4.16..-3.56!)
prop(2523, -4.19, -3.35, 0)
# Bathroom mirror directly above basin
sets.picture(p, (-4.70, -3.86, F), 0, image=Image.new('RGB', (64, 64), (168, 176, 178)),
             width=0.52, height=0.66, z=1.42, mount=0.01, frame=(148, 148, 146))
towel = sets.Set(p, 'towel rail', (0, 0, 0), 270, 55)
towel.mesh.rod((-3.30, -3.08, F + 1.05), (-2.70, -3.08, F + 1.05), 0.012, STEEL, (168, 168, 166), sides=6)
towel.mesh.box((-3.20, -3.11, F + 0.62), (-2.80, -3.055, F + 1.06), TRIM_TEX, (152, 144, 130))
towel.mesh.make()

# ---------------------------------------------------------------------------------------------------- 9. STACKS OF AMATEUR RADIO MAGAZINES
mags = sets.Set(p, 'magazine stacks', (0, 0, 0), 270, 60)
mag_stack(mags.mesh, 3.84, 0.24, F, count=7, seed=1)     # beside radio desk
mag_stack(mags.mesh, 3.82, 2.86, F, count=5, seed=2)     # beside right end of desk
mag_stack(mags.mesh, 4.30, -2.10, F + 0.23, count=6, seed=3)  # lower shelf of soldering bench
mag_stack(mags.mesh, -2.92, 0.22, F, count=8, seed=4)    # beside nightstand
mags.mesh.make()

# ---------------------------------------------------------------------------------------------------- 10. LIGHTING (muted industrial dish lamps + dome in bathroom; NO kb_lightshade!)
sets.ceiling_lamps(p, (2.25, 1.35, F), 270, H - F, rows=1, columns=1, style='dish', colour=(222, 210, 184), seed=70)
sets.ceiling_lamps(p, (2.25, -2.30, F), 270, H - F, rows=1, columns=1, style='dish', colour=(220, 208, 182), seed=71)
sets.ceiling_lamps(p, (-2.65, 1.95, F), 270, H - F, rows=1, columns=1, style='dish', colour=(218, 206, 180), seed=72)
sets.ceiling_lamps(p, (-3.35, -4.15, F), 270, H - F, rows=1, columns=1, style='dome', colour=(222, 214, 194), seed=73)

# ---------------------------------------------------------------------------------------------------- 11. PEOPLE (life.Home: owner + evening ham buddy + neighbour)
h = life.Home(p)
h.point('street', DF_C, 6.20, -2.656)
h.point('step1', DF_C, 5.38, -2.53)
h.point('porch', DF_C, 4.45, F)
h.point('foyer', DF_C, 2.75, F)
h.point('mid', 0.20, 1.30, F)
h.point('shack', 2.40, 2.35, F)
h.point('desk', 3.85, 2.35, F)
h.point('bench', 3.30, -2.35, F)
h.point('dx_wall', 1.65, -3.70, F)
h.point('kitchen', -2.85, -1.55, F)
h.point('bed_side', -2.95, 1.35, F)
h.point('bath_hall', -1.10, -4.10, F)
h.point('bath_in', -3.20, -4.05, F)

h.link('street', 'step1', 'porch', 'foyer', 'mid', 'shack', 'desk')
h.link('shack', 'bench', 'dx_wall')
h.link('mid', 'bed_side')
h.link('mid', 'kitchen')
h.link('mid', 'bath_hall', 'bath_in')
h.link('dx_wall', 'bath_hall')

# Away point around south corner behind the hedge — completely invisible from every window & doorway!
h.away(-14.0, 7.6, -2.656)

# Spots (matching seat heights & directions)
h.spot('radio_desk', 'desk', (3.50, 1.55), (1, 0), 'at_table', F, up=0.09)
h.spot('solder_bench', 'bench', (3.85, -2.35), (1, 0), 'look', F)
h.spot('dx_map', 'dx_wall', (1.70, -4.50), (0, -1), 'look', F)
h.spot('qsl_look', 'foyer', (1.16, 3.15), (0, 1), 'look', F)
h.spot('cook_spot', 'kitchen', (-3.55, -1.72), (-1, 0), 'stand', F)
h.spot('shack_chat', 'shack', (2.30, 0.70), (1, 0.7), 'talk', F)
h.spot('wash_sink', 'bath_in', (-3.55, -3.86), (-1, 0), 'wash', F)
h.spot('sleep_bed', 'bed_side', (-4.18, 1.15), (1, 0), 'sleep_right', F, up=-0.22)

# 3 non-uniform 1992 Los Santos civilians (checked in peds.ide & crowd.UNIFORMS):
#   170 (SOMYST) = resident radio amateur; 234 (SWMOCD) = ham buddy; 198 (CWFYFR1) = neighbour
h.person(170, 'man', {0: 'sleep_bed', 7: 'wash_sink', 8: 'radio_desk', 10: 'solder_bench', 12: 'out',
                      14: 'radio_desk', 18: 'cook_spot', 19: 'radio_desk', 23: 'sleep_bed'})
h.person(234, 'man', {0: 'out', 16: 'solder_bench', 18: 'shack_chat', 21: 'out'})
h.person(198, 'woman', {0: 'out', 10: 'qsl_look', 11: 'dx_map', 13: 'out'})

# ---------------------------------------------------------------------------------------------------- indoor zone, openings & goals
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.RadioHamLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.street = local(DF_C, 6.20, -2.55)
p.opening((DF[0], Y1, F), (DF[1], 4.188, DF[2]), axis=1)
p.opening((DB[0], -5.484, F), (DB[1], Y0, DB[2]), axis=1)
p.opening((WIN_SINGLE[0], Y1, SILL), (WIN_SINGLE[1], 4.188, HEAD), axis=1)
p.opening((WIN_DOUBLE[0], Y1, SILL), (WIN_DOUBLE[1], 4.188, HEAD), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (DF_C, 3.05),
    'back door inside': (DB_C, -4.35),
    'back yard': (DB_C, -7.20),
    'radio desk': (2.60, 1.55),
    'soldering bench': (3.40, -2.35),
    'spare rack': (3.55, -4.10),
    'dx map': (1.70, -4.25),
    'bed side': (-2.85, 1.35),
    'kitchen sink': (-3.35, -1.70),
    'bathroom': (-3.25, -4.10),
}.items()}

EYES = [local(*q) for q in (
    (DF_C, 3.0, F + 1.65), (2.4, 1.6, F + 1.65), (2.4, -2.0, F + 1.65), (1.7, -3.8, F + 1.65),
    (-2.8, 1.6, F + 1.65), (-3.0, -1.6, F + 1.65), (-3.2, -4.1, F + 1.65), (0.0, 0.0, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=74, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((0.2, 13.5, -0.4), (0.2, 3.8, -0.7), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, -0.6, 13.5), (0.0, -0.58, F), (1280, 800), 54, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    # inside_1: looking straight across the shack at the glowing receiver wall, cables, QSL boards & swivel chair
    inside_1 = look((-0.6, 3.15, F + 1.60), (4.65, 1.15, F + 1.25), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    # inside_2: looking from back corner across central runner, bed alcove, kitchen, QSL boards & doorway
    inside_2 = look((3.10, -3.55, F + 1.65), (-2.35, 1.85, F + 1.05), (1280, 800), 86)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    # extra close views for careful inspection
    shack_close = look((1.95, 2.55, F + 1.45), (4.70, -1.60, F + 1.10), (1280, 800), 80)
    shack_close.save(os.path.join(folder, 'shack_close.png'))
    back_view = look((0.2, -12.0, -0.6), (0.2, -5.2, -1.0), (1280, 800), 60)
    back_view.save(os.path.join(folder, 'back.png'))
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
