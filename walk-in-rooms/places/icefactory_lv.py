"""Desert Cold Ice Co. in Las Venturas: two ground-level shipping containers of vgsfrates10 near the airport freight yard.

A 1992 working ice factory split into two strongly contrasting halves by a thick insulated freezer wall:
- North half (red container): freezing-cold ice works with white insulated panels, frost crusts, ammonia pipes,
  overhead evaporator blower with a spinning fan, brine freezing tank, steel roller rail carrying clear 300-lb ice blocks,
  a heavy band saw cutting a block over shaved snow, an overhead hopper and steel bagging chute dropping into printed
  10-lb bags on a dial scale, stacked bagged-ice pallets, and cool blue fluorescent tube lighting.
- South half (yellow container): a warm, lived-in crew break room and small dispatch desk with warm amber lamps,
  glowing orange-coil electric space heater, cast-iron radiator, steel crew lockers, hanging thick jackets and boots,
  a Formica break table with mugs and lunch, a coffee and microwave corner, three 1992 wall calendars, a cork pinboard
  with delivery slips, and a steel foreman's desk.

Between the two halves stands a thick white insulated wall with a frosted observation window, a half-open sliding
freezer door on an overhead rail, and translucent frosty-blue PVC plastic strip curtains you can walk straight through.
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
import life
import moving
import music
import scene
import sets
import txd
from place import Place

p = Place('IceFactoryLV', 'vgsfrates10', (1646, 1346), 102420, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of vgsfrates10 (identity rotation, origin world = 1646.3516, 1345.9844, 13.8203):
# Ground (vgssairportland04) lies at local z = -4.018 to -4.000 (world 9.802 to 9.820).
# Ground-tier east container row: x = 0.016..10.016, z = -4.00..0.00
#   Yellow container: y = -12.492..-7.492   |   Red container: y = -7.492..-2.492
# Weapon pickup (1646, 1349, 11) is at local (-0.352, 3.016, -2.82), 5.51 m north of our room!
F = -3.92                           # floor at local -3.92 (world 9.900, 8-10 cm above every ground face)
C = -0.34                           # ceiling at local -0.34 (3.58 m clear height under 0.00 container seam)
X0, X1 = 1.60, 9.82                 # 8.22 m deep (back insulated wall closed cleanly inside 10 m container)
Y0, Y1 = -12.30, -2.68              # 9.62 m wide across both containers
OUT_X = 10.016                      # outer east container door face

# Thick white insulated partition wall between Warm Break Room (south) and Cold Factory (north)
PY0, PY1 = -7.94, -7.66             # 0.28 m thick freezer partition wall
PORTAL_X0, PORTAL_X1 = 5.40, 7.00   # 1.60 m wide clear strip-curtain doorway
PORTAL_TOP = F + 2.30               # 2.30 m tall freezer portal
PWIN_X0, PWIN_X1 = 3.05, 4.45       # frosted observation window between warm & cold halves
PWIN_Z0, PWIN_Z1 = F + 1.15, F + 2.05

# East street-facing doors: cut opening 0.89 x 2.04 m so the 0.95 x 2.10 m door overlaps by 3 cm sides & 6 cm top!
DOOR_S_C = -10.00                   # yellow container center -> break room / crew entrance
DOOR_S = (DOOR_S_C - 0.445, DOOR_S_C + 0.445, F + 2.04)
DOOR_N_C = -5.00                    # red container center -> cold factory loading entrance
DOOR_N = (DOOR_N_C - 0.445, DOOR_N_C + 0.445, F + 2.04)

WIN_S = (-11.95, -10.95)            # break room east window (shows warm interior from tarmac)
WIN_S_Z0, WIN_S_Z1 = F + 0.92, F + 2.18
WIN_N = (-4.15, -3.15)              # cold room high frosted window
WIN_N_Z0, WIN_N_Z1 = F + 1.38, F + 2.18
GLASS_X = 9.93

# ---------------------------------------------------------------------------------------------------- colours & textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise_img(w, h, base, spread, seed, blur=0.5):
    rng = np.random.default_rng(seed)
    a = np.array(base, float) + rng.normal(0, spread, (h, w, 1))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im


def make_sign(name, size, bg, lines, border=None, border_w=4, face='arialbd', stripe=None):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if stripe:
        for sx in range(-h, w + h, 36):
            d.polygon([(sx, 0), (sx + 18, 0), (sx - h + 18, h), (sx - h, h)], fill=stripe)
        d.rectangle((14, 14, w - 15, h - 15), fill=bg)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=border_w)
    for y, text, tall, col in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, img)


# Palette (deliberately cool-ice vs warm-amber industrial contrast)
ICE_BLUE = (158, 206, 236)
COLD_WHITE = (224, 236, 244)
STEEL_COL = (156, 166, 174)
SLATE_DARK = (58, 68, 76)
HAZARD_YEL = (228, 180, 42)
SAFETY_RED = (182, 46, 40)
NAVY = (28, 54, 86)
WARM_CREAM = (226, 212, 184)
WARM_TAN = (168, 142, 108)
LOCKER_OLIVE = (84, 98, 86)
WOOD_LAM = (158, 118, 78)
RUST_DARK = (92, 62, 44)
INK = (26, 30, 34)
BRICK_HINT = (128, 92, 68)

# 1. White insulated freezer sandwich panel texture (with crisp vertical seams & frost crust near bottom!)
panel = noise_img(128, 256, (226, 234, 240), 4, 101, 0.4)
dp = ImageDraw.Draw(panel)
for x in (0, 64):
    dp.rectangle((x, 0, x + 2, 255), fill=(182, 196, 208))
    dp.line((x + 3, 0, x + 3, 255), fill=(242, 246, 250))
for x in (32, 96):
    dp.line((x, 0, x, 255), fill=(208, 218, 226))
# Soft frost crust along the LOWER part of the panel (top of PIL image flips to floor edge in world UV)
rng = random.Random(102)
for _ in range(180):
    fx = rng.randint(0, 127)
    fy = int(abs(rng.gauss(0, 34)))
    if 0 <= fy < 256:
        r = rng.randint(1, 4)
        dp.ellipse((fx - r, fy - r, fx + r, fy + r), fill=(244, 250, 255))
COLD_PANEL_T = p.texture('iflv_panel', panel, plain=True)

# 2. Cold room corrugated white-blue insulated ceiling texture
ceil_cold = noise_img(128, 128, (214, 226, 236), 4, 103, 0.3)
dcc = ImageDraw.Draw(ceil_cold)
for x in range(0, 128, 16):
    dcc.rectangle((x, 0, x + 6, 127), fill=(198, 212, 224))
    dcc.line((x + 7, 0, x + 7, 127), fill=(230, 238, 244))
COLD_CEIL_T = p.texture('iflv_cceil', ceil_cold, plain=True)

# 3. Frosted grey concrete slab floor for cold room (with wet sheen & white frost patches)
cfloor = noise_img(256, 256, (124, 134, 144), 9, 104, 0.9)
dcf = ImageDraw.Draw(cfloor, 'RGBA')
rng = random.Random(105)
for _ in range(42):
    x, y, rx, ry = rng.randint(0, 255), rng.randint(0, 255), rng.randint(8, 34), rng.randint(6, 24)
    col = rng.choice([(210, 228, 242, 72), (186, 212, 232, 58), (88, 102, 114, 48)])
    dcf.ellipse((x - rx, y - ry, x + rx, y + ry), fill=col)
dcf.line((0, 0, 255, 0), fill=(90, 98, 108, 255), width=2)
dcf.line((0, 0, 0, 255), fill=(90, 98, 108, 255), width=2)
COLD_FLOOR_T = p.texture('iflv_cfloor', cfloor.convert('RGB').filter(ImageFilter.GaussianBlur(0.5)), plain=True)

# 4. Warm break room painted cinder-block wall (full height — zero wainscoting!)
bwall = noise_img(128, 128, (212, 198, 168), 6, 106, 0.6)
dbw = ImageDraw.Draw(bwall)
for row in range(8):
    y = row * 16
    dbw.line((0, y, 127, y), fill=(172, 158, 132), width=1)
    off = 16 if row % 2 else 0
    for x in range(off, 128, 32):
        dbw.line((x, y, x, y + 16), fill=(172, 158, 132), width=1)
WARM_WALL_T = p.texture('iflv_bwall', bwall, plain=True)

# 5. Warm break room ceiling (matte painted concrete panels, NO gun_ceiling1128)
wceil = noise_img(128, 128, (222, 206, 178), 5, 107, 0.7)
dwc = ImageDraw.Draw(wceil)
for x in (0, 64):
    dwc.line((x, 0, x, 127), fill=(184, 168, 142), width=2)
for y in (0, 64):
    dwc.line((0, y, 127, y), fill=(184, 168, 142), width=2)
WARM_CEIL_T = p.texture('iflv_wceil', wceil, plain=True)

# 6. Warm break room worn tan concrete floor (single colour, NOT checked!)
wfloor = noise_img(256, 256, (146, 130, 108), 8, 108, 0.9)
dwf = ImageDraw.Draw(wfloor, 'RGBA')
rng = random.Random(109)
for _ in range(28):
    x, y, r = rng.randint(10, 245), rng.randint(10, 245), rng.randint(5, 18)
    dwf.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=rng.choice([(112, 96, 78, 45), (176, 160, 138, 40)]))
dwf.line((0, 0, 255, 0), fill=(116, 102, 84, 255), width=2)
dwf.line((0, 0, 0, 255), fill=(116, 102, 84, 255), width=2)
WARM_FLOOR_T = p.texture('iflv_wfloor', wfloor.convert('RGB').filter(ImageFilter.GaussianBlur(0.5)), plain=True)

# 7. Brushed diamond-plate / galvanized steel
metal = noise_img(128, 128, (158, 166, 172), 7, 110, 0.4)
dm = ImageDraw.Draw(metal)
for y in range(4, 128, 16):
    for x in range(4, 128, 16):
        dm.line((x, y, x + 5, y + 5), fill=(192, 198, 204), width=2)
        dm.line((x + 6, y + 6, x + 11, y + 1), fill=(128, 136, 142), width=2)
STEEL_T = p.texture('iflv_steel', metal, plain=True)

# 8. Solid matte paint helper texture (used with per-face RGB tinting)
PAINT_T = p.texture('iflv_paint', noise_img(64, 64, (238, 238, 238), 3, 111, 0.3), plain=True)

# 9. Wood grain (warm laminate for break table / pallet slats)
wood = np.zeros((128, 128, 3), float)
wood[:, :] = (178, 138, 96)
wrng = np.random.default_rng(112)
for y in range(128):
    wood[y, :] += math.sin(y * 0.25) * 9 + wrng.normal(0, 3)
WOOD_T = p.texture('iflv_wood', Image.fromarray(np.clip(wood, 0, 255).astype(np.uint8)), plain=True)

# 10. Translucent crystal-blue ice block texture (frosty white veins inside clear cyan!)
ice = noise_img(128, 128, (186, 226, 248), 10, 113, 0.8)
di = ImageDraw.Draw(ice, 'RGBA')
rng = random.Random(114)
for _ in range(18):
    x0, y0 = rng.randint(0, 127), rng.randint(0, 127)
    x1, y1 = x0 + rng.randint(-40, 40), y0 + rng.randint(-40, 40)
    di.line((x0, y0, x1, y1), fill=(240, 250, 255, 130), width=rng.randint(1, 3))
di.rectangle((0, 0, 127, 127), outline=(234, 246, 255, 180), width=6)
ICE_T = p.texture('iflv_ice', ice.convert('RGB'), plain=True)

# 11. Printed "DESERT ICE 10 LB" bag texture
bag = Image.new('RGB', (256, 256), (236, 246, 252))
dbg = ImageDraw.Draw(bag)
dbg.rectangle((0, 0, 255, 62), fill=(24, 92, 152))
dbg.text((128, 31), 'DESERT ICE', font=font(32, 'arialbd'), fill=(245, 250, 255), anchor='mm')
dbg.rectangle((18, 78, 238, 194), outline=(24, 92, 152), width=5)
dbg.polygon([(128, 92), (146, 128), (128, 164), (110, 128)], fill=(142, 206, 242), outline=(24, 92, 152))
dbg.polygon([(94, 128), (128, 112), (162, 128), (128, 144)], fill=(198, 234, 252), outline=(24, 92, 152))
dbg.text((128, 178), 'CRYSTAL CUBES', font=font(20, 'arialbd'), fill=(24, 92, 152), anchor='mm')
dbg.rectangle((0, 206, 255, 255), fill=(214, 236, 248))
dbg.text((128, 231), 'NET WT. 10 LBS', font=font(24, 'arialbd'), fill=(18, 60, 108), anchor='mm')
BAG_T = p.texture('iflv_bag', bag)

# 12. Hazard yellow-and-black diagonal stripe texture
haz = Image.new('RGB', (128, 128), HAZARD_YEL)
dh = ImageDraw.Draw(haz)
for i in range(-128, 256, 32):
    dh.polygon([(i, 0), (i + 16, 0), (i - 128 + 16, 128), (i - 128, 128)], fill=(30, 32, 34))
HAZ_T = p.texture('iflv_haz', haz, plain=True)

# 13. Anti-fatigue black ribbed rubber mat texture
mat = Image.new('RGB', (64, 64), (36, 38, 42))
dmt = ImageDraw.Draw(mat)
for y in range(2, 64, 8):
    dmt.rectangle((0, y, 63, y + 3), fill=(54, 58, 62))
MAT_T = p.texture('iflv_mat', mat, plain=True)

# 14. Louvered locker door face
lock = Image.new('RGB', (128, 256), LOCKER_OLIVE)
dl = ImageDraw.Draw(lock)
dl.rectangle((4, 4, 123, 251), outline=(56, 66, 58), width=4)
for y in range(26, 76, 8):
    dl.rectangle((22, y, 106, y + 4), fill=(36, 44, 38))
for y in range(186, 228, 8):
    dl.rectangle((22, y, 106, y + 4), fill=(36, 44, 38))
dl.rectangle((92, 114, 108, 144), fill=(184, 188, 192))
dl.rectangle((97, 124, 103, 134), fill=(48, 52, 56))
dl.rectangle((38, 88, 90, 104), fill=(228, 220, 192), outline=(66, 62, 54))
LOCKER_T = p.texture('iflv_locker', lock)

# 15. Three authentic 1992 calendars (non-sexual, zero real brands)
def make_calendar(name, title, subtitle, month_hdr, start_col, days_n, circled, hdr_col, bg_pic):
    im = Image.new('RGB', (256, 340), (242, 236, 220))
    dc = ImageDraw.Draw(im)
    # Photo band
    dc.rectangle((10, 10, 245, 138), fill=bg_pic[0])
    for band in bg_pic[1]:
        kind, coords, col = band
        if kind == 'poly':
            dc.polygon(coords, fill=col)
        elif kind == 'rect':
            dc.rectangle(coords, fill=col)
        elif kind == 'circ':
            dc.ellipse(coords, fill=col)
    dc.rectangle((10, 10, 245, 138), outline=hdr_col, width=3)
    dc.text((128, 30), title, font=font(20, 'georgiab'), fill=(250, 246, 234), anchor='mm')
    dc.text((128, 124), subtitle, font=font(13, 'arialbd'), fill=(246, 236, 210), anchor='mm')
    # Month strip
    dc.rectangle((10, 144, 245, 174), fill=hdr_col)
    dc.text((128, 159), month_hdr, font=font(18, 'arialbd'), fill=(248, 244, 232), anchor='mm')
    for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
        dc.text((28 + i * 33, 189), ch, font=font(14, 'arialbd'), fill=SAFETY_RED if i == 0 else INK, anchor='mm')
    dc.line((14, 200, 242, 200), fill=(176, 168, 152), width=2)
    day = 1
    for r in range(6):
        for c in range(7):
            if r == 0 and c < start_col:
                continue
            if day > days_n:
                break
            x, y = 28 + c * 33, 216 + r * 20
            if day in circled:
                dc.ellipse((x - 11, y - 8, x + 11, y + 8), outline=SAFETY_RED, width=2)
            dc.text((x, y), str(day), font=font(13, 'arialbd'), fill=INK, anchor='mm')
            day += 1
    dc.rectangle((2, 2, 253, 337), outline=(92, 82, 70), width=4)
    return p.texture(name, im.resize((256, 512), Image.Resampling.LANCZOS))


CAL1_T = make_calendar(
    'iflv_cal1', 'MT. CHILIAD', 'WHETSTONE COUNTY', 'AUGUST 1992', 6, 31, (8, 15, 22), (46, 78, 96),
    ((74, 118, 156), [
        ('circ', (178, 34, 218, 74), (242, 218, 146)),
        ('poly', [(10, 138), (82, 68), (154, 138)], (62, 78, 86)),
        ('poly', [(96, 138), (168, 56), (245, 138)], (48, 66, 78)),
        ('poly', [(152, 74), (168, 56), (184, 74)], (232, 240, 246)),
        ('rect', (10, 112, 245, 138), (38, 64, 56)),
    ])
)
CAL2_T = make_calendar(
    'iflv_cal2', 'BONE COUNTY', 'DESERT SUNSET', 'JULY 1992', 3, 31, (4, 18), (138, 74, 42),
    ((204, 118, 68), [
        ('circ', (98, 58, 158, 118), (246, 198, 96)),
        ('rect', (10, 96, 245, 138), (134, 72, 46)),
        ('poly', [(10, 102), (56, 72), (108, 102)], (96, 52, 36)),
        ('poly', [(162, 102), (196, 68), (245, 102)], (86, 48, 32)),
        ('rect', (10, 116, 245, 138), (88, 52, 34)),
    ])
)
CAL3_T = make_calendar(
    'iflv_cal3', 'LV FREIGHT', 'CREW DISPATCH', 'SEPTEMBER 1992', 2, 30, (7, 14, 28), NAVY,
    ((46, 72, 104), [
        ('rect', (10, 104, 245, 138), (62, 68, 76)),
        ('rect', (30, 74, 108, 114), (168, 64, 56)),
        ('rect', (114, 62, 206, 114), (192, 162, 66)),
        ('rect', (10, 112, 245, 138), (44, 48, 54)),
    ])
)

# 16. Cork pinboard with delivery slips & our ONE small joke
cork = noise_img(512, 256, (166, 124, 78), 11, 115, 0.5)
dck = ImageDraw.Draw(cork)
dck.rectangle((0, 0, 511, 255), outline=(78, 56, 38), width=12)
# Delivery ticket left
dck.rectangle((28, 24, 178, 224), fill=(242, 238, 224), outline=(140, 132, 118), width=2)
dck.ellipse((96, 32, 110, 46), fill=SAFETY_RED)
dck.text((103, 62), 'ROUTE LOG', font=font(17, 'arialbd'), fill=NAVY, anchor='mm')
for i, ln in enumerate(('Strip Motel  20 bg', 'Creek Diner  12 bg', 'Freight Depot 6 blk', 'Harbor Grill 15 bg', 'Cash Market  10 bg')):
    dck.text((40, 92 + i * 22), ln, font=font(13, 'arial'), fill=INK, anchor='lm')
# Joke note center-top (yellow sticky/index card!)
dck.rectangle((196, 22, 356, 140), fill=(246, 228, 136), outline=(176, 152, 72), width=2)
dck.ellipse((270, 28, 282, 40), fill=(36, 104, 158))
dck.text((276, 58), 'REMINDER:', font=font(16, 'arialbd'), fill=SAFETY_RED, anchor='mm')
dck.text((276, 82), 'Left the freezer', font=font(15, 'arialbd'), fill=INK, anchor='mm')
dck.text((276, 102), 'door open? You buy', font=font(15, 'arialbd'), fill=INK, anchor='mm')
dck.text((276, 122), 'the coffee. - Ray', font=font(15, 'arialbd'), fill=NAVY, anchor='mm')
# Safety memo right
dck.rectangle((372, 26, 486, 224), fill=(224, 238, 248), outline=(72, 106, 138), width=2)
dck.ellipse((423, 34, 435, 46), fill=(224, 174, 42))
dck.text((429, 68), 'SHIFTS', font=font(16, 'arialbd'), fill=NAVY, anchor='mm')
for i, ln in enumerate(('HANK  6-14', 'EDDIE 8-16', 'RAY   7-15', 'SUN   CLSD')):
    dck.text((429, 106 + i * 26), ln, font=font(14, 'arialbd'), fill=INK, anchor='mm')
# Bottom blue slip
dck.rectangle((194, 154, 356, 232), fill=(238, 234, 222), outline=(140, 132, 118), width=2)
dck.text((275, 174), 'COMPRESSOR #2', font=font(15, 'arialbd'), fill=SAFETY_RED, anchor='mm')
dck.text((275, 198), 'Checked oil 8/12', font=font(14, 'arial'), fill=INK, anchor='mm')
dck.text((275, 218), 'Temp: -10 F OK', font=font(14, 'arialbd'), fill=(32, 92, 146), anchor='mm')
CORK_T = p.texture('iflv_cork', cork)

# 17. Vintage round industrial wall clock (10:15)
clk = Image.new('RGB', (256, 256), WARM_CREAM)
dcl = ImageDraw.Draw(clk)
dcl.ellipse((8, 8, 247, 247), fill=(244, 240, 230), outline=(44, 48, 52), width=14)
for h in range(12):
    ang = math.radians(h * 30 - 90)
    r0, r1 = (88, 106) if h % 3 == 0 else (96, 106)
    dcl.line((128 + r0 * math.cos(ang), 128 + r0 * math.sin(ang),
              128 + r1 * math.cos(ang), 128 + r1 * math.sin(ang)), fill=INK, width=5 if h % 3 == 0 else 2)
dcl.line((128, 128, 128 + 56 * math.cos(math.radians(-145)), 128 + 56 * math.sin(math.radians(-145))), fill=INK, width=9)
dcl.line((128, 128, 128 + 82 * math.cos(math.radians(0)), 128 + 82 * math.sin(math.radians(0))), fill=INK, width=6)
dcl.ellipse((118, 118, 138, 138), fill=SAFETY_RED)
CLOCK_T = p.texture('iflv_clock', clk)

# 18. Crisp enamel & OSHA signage
make_sign('iflv_ext', (512, 128), (22, 68, 112), [
    (0.38, 'DESERT COLD ICE CO.', .42, (242, 248, 255)),
    (0.76, 'BLOCK & CUBED ICE  •  LAS VENTURAS', .18, (186, 224, 248)),
], border=(226, 238, 248), border_w=5, face='arialbd')
make_sign('iflv_ext_sub', (512, 128), (236, 242, 246), [
    (0.36, 'ICE DOCK', .44, (22, 68, 112)),
    (0.76, '24 HR STORAGE', .26, SAFETY_RED),
], border=(22, 68, 112), border_w=6)
make_sign('iflv_crew', (256, 128), (232, 212, 162), [
    (0.50, 'CREW / OFFICE', .34, INK),
], border=INK, border_w=4)
make_sign('iflv_cold_warn', (512, 256), (242, 244, 246), [
    (0.28, 'CAUTION: -10 F', .28, INK),
    (0.60, 'KEEP DOOR SHUT', .20, SAFETY_RED),
    (0.82, 'WEAR GLOVES & BOOTS', .13, INK),
], border=HAZARD_YEL, border_w=8, stripe=(34, 36, 38))
make_sign('iflv_tongs', (512, 256), (240, 246, 252), [
    (0.26, 'ICE SAW SAFETY', .22, (22, 68, 112)),
    (0.56, 'USE TONGS ON BLOCKS', .16, INK),
    (0.80, 'KEEP HANDS CLEAR OF BLADE', .14, SAFETY_RED),
], border=(22, 68, 112), border_w=6)
make_sign('iflv_dial', (256, 256), (236, 238, 240), [
    (0.26, 'SCALE', .16, INK),
    (0.54, '10 LB', .28, SAFETY_RED),
    (0.80, 'CERT. 1992', .12, NAVY),
], border=SLATE_DARK, border_w=8)
make_sign('iflv_radio_face', (256, 128), (44, 48, 54), [
    (0.32, '||||||||  88 - 108  ||||||||', .20, (228, 192, 92)),
    (0.72, 'O   [  =  =  =  ]   O', .26, (186, 194, 200)),
], border=(96, 102, 108), border_w=4)

# 19. Exterior weathered corrugated steel frost trim + frosted plastic strip tint
STRIP_T = p.texture('iflv_strip', noise_img(64, 128, (206, 232, 248), 5, 116, 0.4), plain=True)
HEAT_T = p.texture('iflv_heat', Image.new('RGB', (64, 64), (248, 112, 34)), plain=True)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh

COLD_LIGHT = (186, 224, 255)        # crisp frosty blue lighting in the cold half
WARM_LIGHT = (255, 224, 178)        # warm amber glow in the break room half


def flat(x0, y0, x1, y1, z, up, tex, tile_sz, col=(255, 255, 255), light=1.0):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), tex, col, tile_sz, light=light)


def wall_rect(axis, at, a0, a1, z0, z1, facing, tex, tile_sz, col, holes=(), light=1.0):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            z_end = min(g0, z1)
            if z_end - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z_end), pt(u0, z_end)], normal, tex, col, tile_sz, light=light)
            z = max(z, g1)


def solid_wall(axis, at, a0, a1, out_dir, thick=0.08, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(C, C)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + thick * out_dir))
                lo, hi = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(lo, hi)
            z = max(z, g1)


# Floors & Ceilings (cold half vs warm half — zero overlap!)
flat(X0, PY1, X1, Y1, F, True, COLD_FLOOR_T, 1.4, (238, 246, 252), light=1.08)
flat(X0, Y0, X1, PY0, F, True, WARM_FLOOR_T, 1.6, (242, 232, 214), light=1.05)
# Threshold strip inside the freezer portal (diamond-plate stainless steel)
flat(PORTAL_X0, PY0, PORTAL_X1, PY1, F, True, STEEL_T, 0.8, (206, 214, 222), light=1.05)
# Door thresholds + vertical steel doorstep risers down to ground so zero slit shows!
flat(X1, DOOR_N[0], OUT_X + 0.02, DOOR_N[1], F, True, STEEL_T, 0.7, (198, 206, 214))
flat(X1, DOOR_S[0], OUT_X + 0.02, DOOR_S[1], F, True, WARM_FLOOR_T, 0.8, (218, 208, 192))
m.box((X1 + 0.02, DOOR_N[0] - 0.02, F - 0.10), (OUT_X + 0.02, DOOR_N[1] + 0.02, F), STEEL_T, (132, 140, 148))
m.box((X1 + 0.02, DOOR_S[0] - 0.02, F - 0.10), (OUT_X + 0.02, DOOR_S[1] + 0.02, F), STEEL_T, (124, 122, 118))

# Ceilings
flat(X0, PY1, X1, Y1, C, False, COLD_CEIL_T, 1.5, COLD_LIGHT, light=1.22)
flat(X0, Y0, X1, PY0, C, False, WARM_CEIL_T, 1.6, WARM_LIGHT, light=1.18)

# Solid floor slab underneath entire interior
m.solid((X0 - 0.15, Y0 - 0.15, F - 0.14), (OUT_X + 0.02, Y1 + 0.15, F))

# East street-wall holes
east_cold_holes = [(DOOR_N[0], DOOR_N[1], F, DOOR_N[2]), (WIN_N[0], WIN_N[1], WIN_N_Z0, WIN_N_Z1)]
east_warm_holes = [(DOOR_S[0], DOOR_S[1], F, DOOR_S[2]), (WIN_S[0], WIN_S[1], WIN_S_Z0, WIN_S_Z1)]
part_holes = [(PORTAL_X0, PORTAL_X1, F, PORTAL_TOP), (PWIN_X0, PWIN_X1, PWIN_Z0, PWIN_Z1)]

# Cold room walls (full-height insulated white sandwich panels, single 3.58 m tile so frost stays along floor!)
wall_rect(0, X0, PY1, Y1, F, C, 1, COLD_PANEL_T, 3.58, (220, 236, 250), light=1.08)
wall_rect(1, Y1, X0, X1, F, C, -1, COLD_PANEL_T, 3.58, (220, 236, 250), light=1.08)
wall_rect(0, X1, PY1, Y1, F, C, -1, COLD_PANEL_T, 3.58, (220, 236, 250), east_cold_holes, light=1.08)
wall_rect(1, PY1, X0, X1, F, C, 1, COLD_PANEL_T, 3.58, (220, 236, 250), part_holes, light=1.08)

# Stainless diamond-plate kickplates along cold room walls (low 0.25 m guard band, NOT waist-height wainscot!)
for u0, u1 in ((PY1, Y1),):
    m.box((X0, u0, F), (X0 + 0.018, u1, F + 0.22), STEEL_T, (192, 204, 214))
m.box((X0, Y1 - 0.018, F), (X1, Y1, F + 0.22), STEEL_T, (192, 204, 214))
m.box((X0, PY1, F), (PORTAL_X0 - 0.04, PY1 + 0.018, F + 0.22), STEEL_T, (192, 204, 214))
m.box((PORTAL_X1 + 0.04, PY1, F), (X1, PY1 + 0.018, F + 0.22), STEEL_T, (192, 204, 214))

# Warm break room walls (full-height painted cinder block, warm cream/amber tint!)
wall_rect(0, X0, Y0, PY0, F, C, 1, WARM_WALL_T, 1.5, (242, 224, 194), light=1.08)
wall_rect(1, Y0, X0, X1, F, C, 1, WARM_WALL_T, 1.5, (242, 224, 194), light=1.08)
wall_rect(0, X1, Y0, PY0, F, C, -1, WARM_WALL_T, 1.5, (242, 224, 194), east_warm_holes, light=1.08)
wall_rect(1, PY0, X0, X1, F, C, -1, WARM_WALL_T, 1.5, (242, 224, 194), part_holes, light=1.08)

# Partition wall inner reveals (portal & observation window)
m.box((PORTAL_X0 - 0.05, PY0, F), (PORTAL_X0, PY1, PORTAL_TOP + 0.05), STEEL_T, (186, 196, 204))
m.box((PORTAL_X1, PY0, F), (PORTAL_X1 + 0.05, PY1, PORTAL_TOP + 0.05), STEEL_T, (186, 196, 204))
m.box((PORTAL_X0 - 0.05, PY0, PORTAL_TOP), (PORTAL_X1 + 0.05, PY1, PORTAL_TOP + 0.06), STEEL_T, (186, 196, 204))
# Yellow/black rubber bumper posts framing the freezer portal on both sides
for bx in (PORTAL_X0 - 0.08, PORTAL_X1 + 0.08):
    m.box((bx - 0.05, PY1, F), (bx + 0.05, PY1 + 0.08, F + 1.05), HAZ_T, (255, 255, 255))
    m.box((bx - 0.05, PY0 - 0.08, F), (bx + 0.05, PY0, F + 1.05), HAZ_T, (255, 255, 255))

# Observation window frame inside partition wall
m.box((PWIN_X0 - 0.04, PY0, PWIN_Z0 - 0.04), (PWIN_X1 + 0.04, PY1, PWIN_Z0), PAINT_T, SLATE_DARK)
m.box((PWIN_X0 - 0.04, PY0, PWIN_Z1), (PWIN_X1 + 0.04, PY1, PWIN_Z1 + 0.04), PAINT_T, SLATE_DARK)
m.box((PWIN_X0 - 0.04, PY0, PWIN_Z0), (PWIN_X0, PY1, PWIN_Z1), PAINT_T, SLATE_DARK)
m.box((PWIN_X1, PY0, PWIN_Z0), (PWIN_X1 + 0.04, PY1, PWIN_Z1), PAINT_T, SLATE_DARK)

# Solid collision walls
solid_wall(0, X0, Y0, Y1, -1, 0.14)
solid_wall(1, Y1, X0, X1, 1, 0.14)
solid_wall(1, Y0, X0, X1, -1, 0.14)
solid_wall(0, X1, PY1, Y1, 1, 0.16, east_cold_holes)
solid_wall(0, X1, Y0, PY0, 1, 0.16, east_warm_holes)
solid_wall(1, PY0, X0, X1, 1, PY1 - PY0, part_holes)
# Solid ceiling cap
m.solid((X0 - 0.14, Y0 - 0.14, C), (OUT_X + 0.02, Y1 + 0.14, C + 0.12))

# Thick sliding white insulated freezer door mounted on cold-room overhead rail (slid open to east of portal!)
SLIDE_X0, SLIDE_X1 = PORTAL_X1 + 0.08, PORTAL_X1 + 1.66
m.box((PORTAL_X0 - 0.15, PY1 + 0.02, PORTAL_TOP + 0.08), (SLIDE_X1 + 0.25, PY1 + 0.12, PORTAL_TOP + 0.20), STEEL_T, (142, 150, 156))  # steel track
m.box((SLIDE_X0, PY1 + 0.04, F + 0.02), (SLIDE_X1, PY1 + 0.18, PORTAL_TOP + 0.04), COLD_PANEL_T, (232, 240, 248), solid=True)  # 14 cm insulated slab!
m.box((SLIDE_X0, PY1 + 0.03, F + 0.02), (SLIDE_X0 + 0.06, PY1 + 0.19, PORTAL_TOP + 0.04), PAINT_T, (38, 42, 48))  # rubber gasket
m.box((SLIDE_X1 - 0.06, PY1 + 0.03, F + 0.02), (SLIDE_X1, PY1 + 0.19, PORTAL_TOP + 0.04), PAINT_T, (38, 42, 48))
m.box((SLIDE_X0, PY1 + 0.03, PORTAL_TOP - 0.02), (SLIDE_X1, PY1 + 0.19, PORTAL_TOP + 0.04), PAINT_T, (38, 42, 48))
m.box((SLIDE_X0 + 0.12, PY1 + 0.18, F + 0.96), (SLIDE_X0 + 0.20, PY1 + 0.26, F + 1.44), STEEL_T, (214, 218, 224))  # heavy chrome pull handle
m.box((SLIDE_X0 + 0.26, PY1 + 0.18, F + 1.25), (SLIDE_X0 + 0.72, PY1 + 0.195, F + 1.60), PAINT_T, (240, 244, 248),
      faces={'y': dict(texture='iflv_cold_warn', colour=(255, 255, 255), fit=True)})
# Overhead hanger trolleys
for hx in (SLIDE_X0 + 0.24, SLIDE_X1 - 0.24):
    m.box((hx - 0.06, PY1 + 0.06, PORTAL_TOP + 0.04), (hx + 0.06, PY1 + 0.14, PORTAL_TOP + 0.18), STEEL_T, (176, 184, 190))

# Outer east facade reveal frames (inset 1.5 cm past X1 so zero z-fighting with inner walls!)
for (a0, a1, z0, z1) in (
    (DOOR_N[0], DOOR_N[1], F - 0.01, DOOR_N[2]),
    (DOOR_S[0], DOOR_S[1], F - 0.01, DOOR_S[2]),
    (WIN_N[0], WIN_N[1], WIN_N_Z0, WIN_N_Z1),
    (WIN_S[0], WIN_S[1], WIN_S_Z0, WIN_S_Z1),
):
    m.box((X1 + 0.015, a0 - 0.04, z0 - 0.03), (OUT_X + 0.015, a0, z1 + 0.03), PAINT_T, SLATE_DARK)
    m.box((X1 + 0.015, a1, z0 - 0.03), (OUT_X + 0.015, a1 + 0.04, z1 + 0.03), PAINT_T, SLATE_DARK)
    m.box((X1 + 0.015, a0 - 0.04, z1), (OUT_X + 0.015, a1 + 0.04, z1 + 0.04), PAINT_T, SLATE_DARK)
# Watertight full-depth bottom window sills (closes the gap under the window frame completely!)
for (a0, a1, z0) in ((WIN_N[0], WIN_N[1], WIN_N_Z0), (WIN_S[0], WIN_S[1], WIN_S_Z0)):
    m.box((X1 - 0.04, a0 - 0.04, z0 - 0.045), (OUT_X + 0.015, a1 + 0.04, z0 + 0.015), STEEL_T, (152, 160, 168))

m.make()

# ---------------------------------------------------------------------------------------------------- cut vgsfrates10
# Cut interior volume strictly below z = -0.05 so the upper stacked containers stay 100% intact!
ROOM_BOX = ((X0 - 0.04, Y0 - 0.04, F - 0.06), (X1 + 0.04, Y1 + 0.04, -0.05))
EAST_HOLES = [
    ((X1 - 0.06, DOOR_N[0], F - 0.06), (OUT_X + 0.08, DOOR_N[1], DOOR_N[2])),
    ((X1 - 0.06, DOOR_S[0], F - 0.06), (OUT_X + 0.08, DOOR_S[1], DOOR_S[2])),
    ((X1 - 0.06, WIN_N[0], WIN_N_Z0), (OUT_X + 0.08, WIN_N[1], WIN_N_Z1)),
    ((X1 - 0.06, WIN_S[0], WIN_S_Z0), (OUT_X + 0.08, WIN_S[1], WIN_S_Z1)),
]
parts = list(B.parts)
solid = B.collision
for box in (ROOM_BOX, *EAST_HOLES):
    parts = [cut.part(q, *box) for q in parts]
    solid = cut.collision(solid, *box)
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- glass & PVC strips
sets.glass(p)
glass = sets.Set(p, 'glass and strips', (0, 0, 0), 270, 1)
gm = glass.mesh
# Steel mullions + clear glass on east break-room window
for a0, a1, z0, z1, frosted in (
    (WIN_S[0], WIN_S[1], WIN_S_Z0, WIN_S_Z1, False),
    (WIN_N[0], WIN_N[1], WIN_N_Z0, WIN_N_Z1, True),
):
    col_g = (196, 224, 240) if frosted else (218, 228, 234)
    gm.face([(GLASS_X, a0, z0), (GLASS_X, a1, z0), (GLASS_X, a1, z1), (GLASS_X, a0, z1)],
            (-1, 0, 0), 'a51_glass', col_g, uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    gm.solid((GLASS_X - 0.02, a0, z0), (GLASS_X + 0.02, a1, z1))
# Partition frosted window glass
gm.face([(PWIN_X0, -7.80, PWIN_Z0), (PWIN_X1, -7.80, PWIN_Z0), (PWIN_X1, -7.80, PWIN_Z1), (PWIN_X0, -7.80, PWIN_Z1)],
        (0, -1, 0), 'a51_glass', (200, 228, 244), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
gm.solid((PWIN_X0, -7.82, PWIN_Z0), (PWIN_X1, -7.78, PWIN_Z1))

# Translucent overlapping frosty-blue PVC plastic strip curtain across the freezer portal!
# Non-solid so CJ and workers walk right through them like real strip curtains.
strip_n = 7
sw = (PORTAL_X1 - PORTAL_X0) / strip_n
for i in range(strip_n):
    sx0 = PORTAL_X0 + i * sw + 0.008
    sx1 = sx0 + sw - 0.016
    sy = -7.80 + (0.025 if i % 2 == 0 else -0.025)
    # Slight flutter bottom offset on center strips as if parted recently
    bottom_z = F + (0.14 if i in (2, 3, 4) else 0.06)
    gm.face([(sx0, sy, bottom_z), (sx1, sy, bottom_z), (sx1, sy, PORTAL_TOP - 0.02), (sx0, sy, PORTAL_TOP - 0.02)],
            (0, -1, 0), 'a51_glass', (178, 222, 248), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
gm.make(glass=True)

# Window mullions & sills (opaque metal frames — solid full depth with outer wall)
wf = sets.Set(p, 'window frames', (0, 0, 0), 270, 2)
for a0, a1, z0, z1 in ((WIN_S[0], WIN_S[1], WIN_S_Z0, WIN_S_Z1), (WIN_N[0], WIN_N[1], WIN_N_Z0, WIN_N_Z1)):
    am = (a0 + a1) / 2
    wf.mesh.box((GLASS_X - 0.03, a0, z0), (GLASS_X + 0.03, a1, z0 + 0.04), PAINT_T, SLATE_DARK)
    wf.mesh.box((GLASS_X - 0.03, a0, z1 - 0.04), (GLASS_X + 0.03, a1, z1), PAINT_T, SLATE_DARK)
    wf.mesh.box((GLASS_X - 0.03, a0, z0), (GLASS_X + 0.03, a0 + 0.04, z1), PAINT_T, SLATE_DARK)
    wf.mesh.box((GLASS_X - 0.03, a1 - 0.04, z0), (GLASS_X + 0.03, a1, z1), PAINT_T, SLATE_DARK)
    wf.mesh.box((GLASS_X - 0.025, am - 0.02, z0), (GLASS_X + 0.025, am + 0.02, z1), PAINT_T, SLATE_DARK)
# Center frost-strip header bar + hanging clamp strip
wf.mesh.box((PORTAL_X0, -7.86, PORTAL_TOP - 0.07), (PORTAL_X1, -7.74, PORTAL_TOP + 0.01), STEEL_T, (166, 174, 180))
# Center vertical mullion on partition frosted window
pmx = (PWIN_X0 + PWIN_X1) / 2
wf.mesh.box((pmx - 0.02, PY0 + 0.02, PWIN_Z0), (pmx + 0.02, PY1 - 0.02, PWIN_Z1), PAINT_T, SLATE_DARK)
wf.mesh.make()

# Real swinging steel personnel doors (open >= 80 deg BOTH ways! Hinges set 0.475 m off center to overlap 0.89 m opening)
door_cold = p.door('push', (9.88, DOOR_N_C - 0.475, F), 90)
door_warm = p.door('steel', (9.88, DOOR_S_C - 0.475, F), 90)

# The flexible PVC strip curtain inside the freezer portal is deliberately non-solid so people walk straight through it.
p.explain('ar_icefactorylv1',
          'translucent flexible PVC freezer strip curtain hung inside the portal; intentionally non-solid so workers and CJ walk right through it')

# Exterior signs mounted on east container doors (facing +x!)
def ext_sign_part(tex, width, height, z_bot, thick=0.04):
    sv = np.array([
        [0.005, -width / 2, z_bot], [0.005, width / 2, z_bot], [0.005, width / 2, z_bot + height], [0.005, -width / 2, z_bot + height],
        [thick, -width / 2, z_bot], [thick, width / 2, z_bot], [thick, width / 2, z_bot + height], [thick, -width / 2, z_bot + height],
    ], float)
    st = np.array([[4, 5, 6], [4, 6, 7], [0, 3, 2], [0, 2, 1], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
    smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
    sn = np.array([[1, 0, 0]] * 8, float)
    day = np.full((8, 4), 255, np.uint8)
    mats = [dff.material(tex, (255, 255, 255, 255), (1.0, 0.0, 1.0)), dff.material(PAINT_T, (*NAVY, 255), (1.0, 0.0, 1.0))]
    return [dff.Part(sv, st, smat, mats, suv, sn, day, day)]


p.wall_sign(ext_sign_part('iflv_ext', 4.60, 1.02, 2.55), (OUT_X, -7.49, F))
p.wall_sign(ext_sign_part('iflv_ext_sub', 1.38, 0.46, 1.56), (OUT_X, -6.38, F))
p.wall_sign(ext_sign_part('iflv_crew', 0.92, 0.30, 2.18), (OUT_X, DOOR_S_C, F))

# ---------------------------------------------------------------------------------------------------- NORTH HALF: COLD ICE FACTORY
cold = sets.Set(p, 'cold factory', (0, 0, 0), 270, 10)
cm = cold.mesh

# 1. Overhead frosted ammonia refrigeration pipes & flanges along west & north walls
for pz in (F + 2.92, F + 3.16):
    cm.rod((X0 + 0.14, PY1 + 0.15, pz), (X0 + 0.14, Y1 - 0.18, pz), 0.075, COLD_PANEL_T, (226, 240, 252), sides=10)
    cm.rod((X0 + 0.14, Y1 - 0.18, pz), (X1 - 0.16, Y1 - 0.18, pz), 0.075, COLD_PANEL_T, (226, 240, 252), sides=10)
    # Pipe brackets & blue flanged valves
    for px in (2.8, 4.6, 6.4, 8.2):
        cm.box((px - 0.03, Y1 - 0.24, pz - 0.08), (px + 0.03, Y1, pz + 0.08), STEEL_T, (132, 146, 158))
        cm.rod((px, Y1 - 0.18, pz), (px + 0.06, Y1 - 0.18, pz), 0.105, PAINT_T, (52, 92, 134), sides=8)
# Vertical feeder pipes dropping down to the brine tank
for py in (-6.50, -5.20):
    cm.rod((X0 + 0.14, py, F + 0.88), (X0 + 0.14, py, F + 3.16), 0.06, COLD_PANEL_T, (220, 236, 250), sides=8)

# 2. Ceiling-hung Evaporator Blower Unit on west wall (with two circular fan shrouds)
EVAP_Y0, EVAP_Y1 = -6.20, -3.90
cm.box((X0 + 0.02, EVAP_Y0, F + 2.38), (X0 + 0.68, EVAP_Y1, F + 3.14), STEEL_T, (192, 206, 218))
cm.box((X0 + 0.02, EVAP_Y0 - 0.04, F + 2.34), (X0 + 0.72, EVAP_Y1 + 0.04, F + 2.42), STEEL_T, (146, 160, 174))  # drip pan
for fy in (-5.58, -4.52):
    cm.rod((X0 + 0.66, fy, F + 2.76), (X0 + 0.74, fy, F + 2.76), 0.31, PAINT_T, SLATE_DARK, sides=14)
    cm.rod((X0 + 0.74, fy, F + 2.76), (X0 + 0.75, fy, F + 2.76), 0.25, PAINT_T, (32, 42, 52), sides=12)
cm.solid((X0 + 0.02, EVAP_Y0, F + 2.34), (X0 + 0.72, EVAP_Y1, F + 3.14))

# 3. Brine Freezing Tank / Galvanized Ice-Can Deck along west wall
cm.box((X0 + 0.02, -7.28, F), (X0 + 1.06, -4.28, F + 0.86), STEEL_T, (158, 172, 184))
cm.box((X0 + 0.02, -7.32, F + 0.86), (X0 + 1.12, -4.24, F + 0.92), COLD_PANEL_T, (226, 240, 250))  # frosted rim
for ry in (-6.98, -6.48, -5.98, -5.48, -4.98, -4.48):
    cm.box((X0 + 0.14, ry - 0.19, F + 0.92), (X0 + 0.98, ry + 0.19, F + 0.96), WOOD_T, (142, 152, 160))  # ice-can lid
    cm.box((X0 + 0.48, ry - 0.08, F + 0.96), (X0 + 0.64, ry + 0.08, F + 0.99), STEEL_T, (186, 194, 200))  # lift bar
cm.solid((X0 + 0.02, -7.32, F), (X0 + 1.12, -4.24, F + 0.96))

# 4. Steel Block Rail Track carrying 3 huge clear blue 300-lb ice blocks (north wall!)
RAIL_X0, RAIL_X1 = 2.74, 5.24
RAIL_Y0, RAIL_Y1 = -4.02, -3.06
RAIL_TOP = F + 0.66
# Side steel I-beam rails
for ry in (RAIL_Y0, RAIL_Y1 - 0.08):
    cm.box((RAIL_X0, ry, RAIL_TOP - 0.10), (RAIL_X1, ry + 0.08, RAIL_TOP), STEEL_T, (124, 136, 148))
# Bolted steel legs
for lx in (2.82, 3.98, 5.14):
    for ly in (RAIL_Y0 + 0.02, RAIL_Y1 - 0.08):
        cm.box((lx, ly, F), (lx + 0.07, ly + 0.06, RAIL_TOP - 0.10), PAINT_T, (68, 78, 88))
        cm.box((lx - 0.03, ly - 0.03, F), (lx + 0.10, ly + 0.09, F + 0.02), STEEL_T, (94, 104, 114))
# Steel rollers between rails
for i in range(9):
    rx = RAIL_X0 + 0.16 + i * 0.27
    cm.rod((rx, RAIL_Y0 + 0.08, RAIL_TOP - 0.04), (rx, RAIL_Y1 - 0.08, RAIL_TOP - 0.04), 0.042, STEEL_T, (194, 204, 212), sides=10)
# 3 giant crystal-blue ice blocks riding on the steel rollers!
for bx, bw, bd, bh in (
    (2.90, 0.56, 0.62, 0.78),
    (3.72, 0.58, 0.64, 0.84),
    (4.52, 0.54, 0.60, 0.72),
):
    cm.box((bx, -3.54 - bd / 2, RAIL_TOP + 0.01), (bx + bw, -3.54 + bd / 2, RAIL_TOP + bh), ICE_T, (216, 240, 255), light=1.18)
cm.solid((RAIL_X0, RAIL_Y0, F), (RAIL_X1, RAIL_Y1, RAIL_TOP + 0.85))

# 5. Hero Industrial Ice Band Saw (at the end of the steel rail!)
SAW_X0, SAW_X1 = 5.28, 6.42
SAW_Y0, SAW_Y1 = -4.16, -2.92
# Painted yellow/black hazard stripe floor border around the saw
cm.box((SAW_X0 - 0.18, SAW_Y0 - 0.22, F + 0.004), (SAW_X1 + 0.18, SAW_Y0 - 0.14, F + 0.012), HAZ_T, (255, 255, 255))
# Heavy cast-iron base pedestal & motor housing
cm.box((SAW_X0 + 0.08, SAW_Y0 + 0.10, F), (SAW_X1 - 0.08, SAW_Y1 - 0.04, F + 0.90), PAINT_T, (58, 74, 88))
cm.box((SAW_X0 + 0.06, SAW_Y0 + 0.08, F), (SAW_X1 - 0.06, SAW_Y1 - 0.02, F + 0.14), HAZ_T, (255, 255, 255))
# Stainless sliding cutting table
cm.box((SAW_X0, SAW_Y0, F + 0.90), (SAW_X1, SAW_Y1, F + 0.95), STEEL_T, (206, 214, 222))
# Tall C-frame spine & upper wheel housing (classic vertical band saw silhouette!)
cm.box((5.68, -3.18, F + 0.95), (6.06, -2.86, F + 2.28), PAINT_T, (64, 82, 98))      # rear upright column
cm.box((5.58, -3.72, F + 1.84), (6.16, -2.86, F + 2.34), PAINT_T, (64, 82, 98))      # upper wheel drum box
cm.rod((5.87, -3.75, F + 2.09), (5.87, -3.69, F + 2.09), 0.20, PAINT_T, (88, 108, 126), sides=14)  # painted hub cover
cm.box((5.78, -3.62, F + 1.54), (5.96, -3.48, F + 1.84), STEEL_T, (176, 184, 190))   # blade guard column
# Bright steel vertical band saw blade!
cm.box((5.86, -3.57, F + 0.95), (5.88, -3.54, F + 1.84), STEEL_T, (238, 244, 248), light=1.2)
# Red E-STOP button box mounted cleanly on front-right pedestal face
cm.box((6.10, SAW_Y0 + 0.02, F + 0.56), (6.28, SAW_Y0 + 0.12, F + 0.78), PAINT_T, HAZARD_YEL)
cm.rod((6.19, SAW_Y0 + 0.02, F + 0.67), (6.19, SAW_Y0 - 0.04, F + 0.67), 0.038, PAINT_T, SAFETY_RED, sides=10)
# Half-cut glowing blue ice block right on the blade + mound of shaved ice snow!
cm.box((5.50, -3.82, F + 0.955), (5.84, -3.32, F + 1.44), ICE_T, (218, 242, 255), light=1.2)
cm.box((5.90, -3.78, F + 0.955), (6.16, -3.36, F + 1.36), ICE_T, (226, 246, 255), light=1.2)
cm.box((5.58, -3.96, F + 0.95), (6.14, -3.82, F + 1.00), COLD_PANEL_T, (242, 248, 255))  # snow shavings
cm.box((5.50, SAW_Y0 + 0.02, F + 0.01), (6.22, SAW_Y0 + 0.24, F + 0.09), COLD_PANEL_T, (238, 246, 255))  # floor snow drift
cm.solid((SAW_X0, SAW_Y0, F), (SAW_X1, SAW_Y1, F + 2.34))

# 6. Overhead Crusher Hopper & Steel Bagging Chute dropping into printed ice bags!
CHUTE_X0, CHUTE_X1 = 6.96, 8.28
CHUTE_Y0, CHUTE_Y1 = -3.88, -2.72
# Angled steel chute ramp from band saw to hopper
cm.box((6.40, -3.56, F + 1.02), (7.10, -3.02, F + 1.12), STEEL_T, (176, 186, 196))
# Steel frame legs holding the hopper
for lx in (7.06, 8.16):
    for ly in (-3.68, -2.86):
        cm.box((lx, ly, F), (lx + 0.07, ly + 0.07, F + 1.80), PAINT_T, SLATE_DARK)
# Trapezoidal-style stepped galvanized steel crusher hopper
cm.box((7.04, -3.72, F + 1.76), (8.24, -2.80, F + 2.42), STEEL_T, (172, 184, 196))
cm.box((7.20, -3.58, F + 1.44), (8.08, -2.92, F + 1.76), STEEL_T, (158, 170, 182))
cm.box((7.38, -3.44, F + 1.14), (7.90, -3.06, F + 1.44), STEEL_T, (148, 162, 174))
cm.box((7.48, -3.38, F + 0.92), (7.80, -3.12, F + 1.14), STEEL_T, (192, 202, 212))  # bagging spout!
# Snow/cubes visible inside the open top lip of the hopper (cool cyan glow)
cm.box((7.12, -3.64, F + 2.42), (8.16, -2.88, F + 2.48), ICE_T, (226, 246, 255), light=1.18)
# Platform dial scale directly beneath the chute spout
cm.box((7.26, -3.64, F), (8.02, -2.86, F + 0.14), STEEL_T, (132, 140, 148))
cm.box((7.56, -2.88, F + 0.14), (7.72, -2.74, F + 1.12), STEEL_T, (156, 164, 172))  # dial column
cm.box((7.46, -2.92, F + 1.12), (7.82, -2.74, F + 1.46), PAINT_T, (238, 242, 246),
       faces={'y': dict(texture='iflv_dial', colour=(255, 255, 255), fit=True)})
# Open "DESERT ICE 10 LB" bag clamped under the chute spout on the scale!
cm.box((7.40, -3.44, F + 0.14), (7.88, -3.04, F + 0.92), BAG_T, (255, 255, 255), fit=True)
cm.solid((CHUTE_X0, CHUTE_Y0, F), (CHUTE_X1, CHUTE_Y1, F + 2.48))

# 7. Wooden Pallet stacked with bagged cubed ice (east of chute, clear of door swing!)
# Use 4 solid column boxes matching the 4 bag stacks so the voxel solid check sees zero hollow interior!
PX0, PY_A = 8.46, -3.96
cm.box((PX0, PY_A, F), (9.62, -2.80, F + 0.12), WOOD_T, (192, 156, 112), solid=True)
for layer in range(3):
    bz = F + 0.12 + layer * 0.22
    for bx in (8.52, 9.08):
        for by in (-3.88, -3.32):
            off = 0.02 if layer % 2 else -0.01
            cm.box((bx + off, by, bz), (bx + 0.48 + off, by + 0.48, bz + 0.20), BAG_T, (255, 255, 255), fit=True)
for bx in (8.52, 9.08):
    for by in (-3.88, -3.32):
        cm.solid((bx, by, F + 0.12), (bx + 0.48, by + 0.48, F + 0.78))

# 8. Staging pallet with 2 extra giant clear ice blocks (SW cold room corner)
cm.box((2.98, -7.46, F), (4.22, -6.28, F + 0.12), WOOD_T, (186, 150, 108))
cm.box((3.08, -7.32, F + 0.12), (3.58, -6.48, F + 0.94), ICE_T, (214, 240, 255), light=1.18)
cm.box((3.66, -7.28, F + 0.12), (4.14, -6.42, F + 0.78), ICE_T, (224, 244, 255), light=1.18)
cm.solid((2.98, -7.46, F), (4.22, -6.28, F + 0.96))

# 9. Wall-mounted ice tongs & snow shovel on cold-room partition wall (x = 4.65..5.20)
cm.box((4.52, PY1 + 0.01, F + 1.56), (5.24, PY1 + 0.05, F + 1.66), STEEL_T, (132, 142, 152))
# Shovel hanging
cm.rod((4.72, PY1 + 0.07, F + 0.74), (4.72, PY1 + 0.07, F + 1.62), 0.022, WOOD_T, (192, 152, 108), sides=6)
cm.box((4.56, PY1 + 0.05, F + 0.42), (4.88, PY1 + 0.08, F + 0.74), STEEL_T, (196, 204, 212))
# Ice tongs hanging
cm.rod((5.04, PY1 + 0.07, F + 1.58), (4.94, PY1 + 0.07, F + 1.18), 0.016, STEEL_T, (84, 92, 102), sides=6)
cm.rod((5.04, PY1 + 0.07, F + 1.58), (5.14, PY1 + 0.07, F + 1.18), 0.016, STEEL_T, (84, 92, 102), sides=6)

# 10. Cold room signs (safety + OSHA — UVs oriented left-to-right from viewer!)
cm.face([(2.78, Y1 - 0.02, F + 1.80), (4.18, Y1 - 0.02, F + 1.80), (4.18, Y1 - 0.02, F + 2.38), (2.78, Y1 - 0.02, F + 2.38)],
        (0, -1, 0), 'iflv_tongs', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.15)
cm.face([(X1 - 0.02, -6.92, F + 1.55), (X1 - 0.02, -5.72, F + 1.55), (X1 - 0.02, -5.72, F + 2.15), (X1 - 0.02, -6.92, F + 2.15)],
        (-1, 0, 0), 'iflv_cold_warn', uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.15)

# 11. Cool-blue twin fluorescent tube ceiling fixtures (NOT kb_lightshade!)
for lx in (3.20, 5.80, 8.20):
    ly = -5.18
    cm.box((lx - 0.66, ly - 0.14, C - 0.09), (lx + 0.66, ly + 0.14, C), STEEL_T, (186, 198, 210))
    for dy in (-0.06, 0.06):
        cm.rod((lx - 0.62, ly + dy, C - 0.12), (lx + 0.62, ly + dy, C - 0.12), 0.022, PAINT_T, (192, 232, 255), sides=8)

cold.mesh.make()

# Spinning evaporator fan blade (origin right on its rotation axis so moving.turn works cleanly!)
def _make_fan(name, at):
    import col as _col
    verts, tris, mats_i, uvs, norms = [], [], [], [], []
    for k in range(4):
        a = math.radians(k * 90)
        dy, dz = math.cos(a) * 0.21, math.sin(a) * 0.21
        py, pz = -math.sin(a) * 0.042, math.cos(a) * 0.042
        pts = [(0.01, -py * 0.35, -pz * 0.35), (0.01, py * 0.35, pz * 0.35),
               (0.01, dy + py, dz + pz), (0.01, dy - py, dz - pz)]
        b0 = len(verts)
        verts.extend(pts)
        uvs.extend([(0, 0), (1, 0), (1, 1), (0, 1)])
        norms.extend([(1, 0, 0)] * 4)
        tris.extend([(b0, b0 + 1, b0 + 2), (b0, b0 + 2, b0 + 3)])
        mats_i.extend([0, 0])
        b1 = len(verts)
        verts.extend(pts[::-1])
        uvs.extend([(0, 0), (1, 0), (1, 1), (0, 1)])
        norms.extend([(-1, 0, 0)] * 4)
        tris.extend([(b1, b1 + 1, b1 + 2), (b1, b1 + 2, b1 + 3)])
        mats_i.extend([0, 0])
    # Center hub cap (small diamond prism)
    v_arr = np.array(verts, float)
    day = np.full((len(verts), 4), [220, 232, 242, 255], np.uint8)
    part = dff.Part(v_arr, np.array(tris, int), np.array(mats_i, int),
                    [dff.material(STEEL_T, (255, 255, 255, 255), (1.0, 0.0, 1.0))],
                    np.array(uvs, float), np.array(norms, float), day, day)
    return p.make([part], at, _col.Collision(name), name=name)

evap_fan = _make_fan('iflv_fan', (X0 + 0.77, -5.58, F + 2.76))
moving.turn(p, evap_fan, 'x', 260, hours=(6, 22))
music.machine(p, 'saw', (5.87, -3.55, F + 1.15), hours=(7, 12, 13, 17), volume=0.35, reach=20)

# ---------------------------------------------------------------------------------------------------- SOUTH HALF: WARM BREAK ROOM
warm = sets.Set(p, 'warm break room', (0, 0, 0), 270, 20)
wm = warm.mesh

# 1. Row of 5 industrial steel crew lockers (west wall, full height 1.94 m)
wm.box((X0 + 0.02, -12.16, F), (X0 + 0.56, -8.56, F + 1.94), PAINT_T, LOCKER_OLIVE)
for i in range(5):
    ly0 = -12.12 + i * 0.70
    wm.face([(X0 + 0.565, ly0, F + 0.06), (X0 + 0.565, ly0 + 0.66, F + 0.06),
             (X0 + 0.565, ly0 + 0.66, F + 1.90), (X0 + 0.565, ly0, F + 1.90)],
            (1, 0, 0), 'iflv_locker', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
wm.solid((X0 + 0.02, -12.16, F), (X0 + 0.56, -8.56, F + 1.94))

# 2. Coat hook rail with 3 hanging thick winter jackets + rubber boot drip tray under partition window
wm.box((2.24, PY0 - 0.05, F + 1.66), (3.00, PY0, F + 1.78), WOOD_T, (132, 92, 58))
for jx, jcol in ((2.38, (46, 68, 98)), (2.62, (196, 98, 42)), (2.86, (72, 86, 64))):
    wm.box((jx - 0.09, PY0 - 0.14, F + 0.96), (jx + 0.09, PY0 - 0.04, F + 1.64), PAINT_T, jcol)  # thick hanging jacket
    wm.box((jx - 0.04, PY0 - 0.12, F + 1.64), (jx + 0.04, PY0 - 0.05, F + 1.74), PAINT_T, jcol)  # collar/hood
# Rubber boot tray under the frosted partition window (dark rubber boots with yellow soles!)
wm.box((3.12, PY0 - 0.42, F), (4.38, PY0 - 0.04, F + 0.04), MAT_T, (255, 255, 255))
for bx in (3.30, 3.52, 3.84, 4.06):
    wm.box((bx, PY0 - 0.34, F + 0.04), (bx + 0.12, PY0 - 0.12, F + 0.075), PAINT_T, (198, 162, 52))
    wm.box((bx, PY0 - 0.34, F + 0.075), (bx + 0.12, PY0 - 0.12, F + 0.14), PAINT_T, (26, 28, 32))
    wm.rod((bx + 0.06, PY0 - 0.18, F + 0.13), (bx + 0.06, PY0 - 0.18, F + 0.38), 0.06, PAINT_T, (32, 34, 38), sides=8)

# 3. Anti-fatigue rubber mat right inside the freezer portal (warm side — NOT a dirt-looking rug!)
wm.face([(PORTAL_X0 - 0.05, PY0 - 1.15, F + 0.006), (PORTAL_X1 + 0.05, PY0 - 1.15, F + 0.006),
         (PORTAL_X1 + 0.05, PY0 - 0.05, F + 0.006), (PORTAL_X0 - 0.05, PY0 - 0.05, F + 0.006)],
        (0, 0, 1), MAT_T, (255, 255, 255), tile=0.5)

# 4. Glowing orange-coil industrial electric space heater (clearly visible beside crew table!)
HX, HY = 3.82, -11.94
wm.box((HX - 0.30, HY - 0.18, F), (HX + 0.30, HY + 0.18, F + 0.06), PAINT_T, (42, 46, 50))  # steel base plate
wm.box((HX - 0.28, HY - 0.14, F + 0.06), (HX + 0.28, HY + 0.14, F + 0.84), PAINT_T, (152, 62, 44))  # red-rust heater cabinet
wm.box((HX - 0.22, HY + 0.135, F + 0.22), (HX + 0.22, HY + 0.155, F + 0.68), PAINT_T, (38, 22, 18))  # dark reflector cavity
for hz in (F + 0.30, F + 0.45, F + 0.60):
    wm.rod((HX - 0.20, HY + 0.155, hz), (HX + 0.20, HY + 0.155, hz), 0.025, HEAT_T, (255, 134, 42), sides=8)  # glowing coils!
for gx in (-0.13, 0.0, 0.13):
    wm.box((HX + gx - 0.006, HY + 0.175, F + 0.22), (HX + gx + 0.006, HY + 0.185, F + 0.68), STEEL_T, (196, 198, 200))  # guard wires
wm.solid((HX - 0.30, HY - 0.18, F), (HX + 0.30, HY + 0.18, F + 0.84))

# 5. Cast-iron finned wall radiator along south wall under the calendars!
RAD_X0, RAD_X1 = 4.30, 5.66
wm.box((RAD_X0, Y0 + 0.06, F + 0.12), (RAD_X1, Y0 + 0.24, F + 0.78), PAINT_T, (186, 174, 152))
for i in range(14):
    rx = RAD_X0 + 0.04 + i * 0.095
    wm.box((rx, Y0 + 0.04, F + 0.14), (rx + 0.04, Y0 + 0.26, F + 0.76), PAINT_T, (206, 194, 172))
wm.rod((RAD_X0 - 0.10, Y0 + 0.14, F + 0.16), (RAD_X0, Y0 + 0.14, F + 0.16), 0.03, STEEL_T, (142, 136, 124), sides=6)
wm.solid((RAD_X0, Y0 + 0.02, F), (RAD_X1, Y0 + 0.28, F + 0.80))

# 6. Formica wood-grain break table (1.44 x 0.84 m, 0.74 m high) with lunch, mugs, newspaper, clipboard!
TX, TY = 4.78, -10.22
wm.box((TX - 0.72, TY - 0.42, F + 0.705), (TX + 0.72, TY + 0.42, F + 0.745), WOOD_T, (226, 198, 156))
wm.box((TX - 0.68, TY - 0.38, F + 0.67), (TX + 0.68, TY + 0.38, F + 0.705), PAINT_T, (72, 62, 54))
for lx in (TX - 0.64, TX + 0.64):
    for ly in (TY - 0.34, TY + 0.34):
        wm.rod((lx, ly, F), (lx, ly, F + 0.67), 0.026, STEEL_T, (186, 190, 196), sides=8)
# Plate (25 cm wide) with donut, coffee carafe, folded newspaper, sugar jar, clipboard
wm.rod((TX - 0.26, TY + 0.10, F + 0.745), (TX - 0.26, TY + 0.10, F + 0.758), 0.125, PAINT_T, (242, 238, 228), sides=12)
wm.rod((TX - 0.26, TY + 0.10, F + 0.758), (TX - 0.26, TY + 0.10, F + 0.795), 0.052, PAINT_T, (182, 118, 62), sides=10)
wm.rod((TX + 0.08, TY + 0.04, F + 0.745), (TX + 0.08, TY + 0.04, F + 0.89), 0.078, PAINT_T, (48, 34, 24), sides=10)  # coffee pot
wm.rod((TX + 0.08, TY + 0.04, F + 0.89), (TX + 0.08, TY + 0.04, F + 0.93), 0.055, PAINT_T, (38, 40, 44), sides=8)
wm.box((TX + 0.28, TY - 0.22, F + 0.745), (TX + 0.56, TY + 0.04, F + 0.762), PAINT_T, (226, 220, 206))  # newspaper
wm.box((TX - 0.56, TY - 0.26, F + 0.745), (TX - 0.34, TY - 0.02, F + 0.762), WOOD_T, (168, 122, 74))  # clipboard
wm.solid((TX - 0.72, TY - 0.42, F), (TX + 0.72, TY + 0.42, F + 0.745))

# 7. Coffee & Microwave Credenza along south wall (x = 6.20..8.36)
CX0, CX1 = 6.20, 8.36
wm.box((CX0, Y0 + 0.02, F), (CX1, Y0 + 0.64, F + 0.86), PAINT_T, (118, 86, 58))
wm.box((CX0, Y0 + 0.02, F), (CX1, Y0 + 0.66, F + 0.10), PAINT_T, (52, 46, 40))  # kickplate
wm.box((CX0 - 0.02, Y0 + 0.02, F + 0.86), (CX1 + 0.02, Y0 + 0.66, F + 0.90), WOOD_T, (216, 194, 158))  # top
# 1992 beige countertop microwave with dark window & green clock
wm.box((6.34, Y0 + 0.12, F + 0.90), (6.94, Y0 + 0.54, F + 1.24), PAINT_T, (224, 212, 188))
wm.box((6.38, Y0 + 0.535, F + 0.96), (6.78, Y0 + 0.55, F + 1.18), PAINT_T, (40, 44, 48))
wm.box((6.81, Y0 + 0.535, F + 1.11), (6.90, Y0 + 0.55, F + 1.16), PAINT_T, (72, 196, 108), light=1.4)
# Yellow thermos water cooler
wm.rod((7.60, Y0 + 0.34, F + 0.90), (7.60, Y0 + 0.34, F + 1.26), 0.14, PAINT_T, (216, 168, 46), sides=12)
wm.rod((7.60, Y0 + 0.34, F + 1.26), (7.60, Y0 + 0.34, F + 1.32), 0.15, PAINT_T, (238, 238, 232), sides=12)
# Small vintage 1992 boombox/shop radio sitting on the east end of the credenza
wm.box((7.90, Y0 + 0.24, F + 0.90), (8.28, Y0 + 0.44, F + 1.10), PAINT_T, (44, 48, 54))
wm.face([(7.90, Y0 + 0.445, F + 0.92), (8.28, Y0 + 0.445, F + 0.92), (8.28, Y0 + 0.445, F + 1.08), (7.90, Y0 + 0.445, F + 1.08)],
        (0, 1, 0), 'iflv_radio_face', uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.0)
wm.solid((CX0, Y0 + 0.02, F), (CX1, Y0 + 0.66, F + 0.90))

# 8. Foreman's Steel Dispatch Desk (against north partition wall, east end — clear of east door swing!)
DX0, DX1 = 7.42, 8.76
wm.box((DX0, PY0 - 0.64, F), (DX1, PY0 - 0.02, F + 0.72), PAINT_T, (108, 114, 112))
# Knee space cutout (solid pedestal left, legs right)
wm.box((DX0, PY0 - 0.64, F), (DX0 + 0.42, PY0 - 0.02, F + 0.72), PAINT_T, (94, 102, 100))
wm.box((DX0 - 0.02, PY0 - 0.66, F + 0.72), (DX1 + 0.02, PY0 - 0.02, F + 0.76), WOOD_T, (192, 158, 116))
# Steel cash box & delivery ledger on desk
wm.box((7.56, PY0 - 0.44, F + 0.76), (7.84, PY0 - 0.22, F + 0.88), PAINT_T, (52, 74, 96))
wm.box((8.02, PY0 - 0.50, F + 0.76), (8.34, PY0 - 0.20, F + 0.79), PAINT_T, (162, 56, 48))
wm.solid((DX0, PY0 - 0.66, F), (DX1, PY0 - 0.02, F + 0.76))

# 9. Three crisp 1992 wall calendars, cork pinboard & round industrial wall clock! (UVs flipped left-to-right per wall normal)
# Two calendars side-by-side above the radiator on the south wall (facing +y)
wm.face([(4.34, Y0 + 0.02, F + 1.24), (4.86, Y0 + 0.02, F + 1.24), (4.86, Y0 + 0.02, F + 1.92), (4.34, Y0 + 0.02, F + 1.92)],
        (0, 1, 0), 'iflv_cal1', uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.08)
wm.face([(5.12, Y0 + 0.02, F + 1.24), (5.64, Y0 + 0.02, F + 1.24), (5.64, Y0 + 0.02, F + 1.92), (5.12, Y0 + 0.02, F + 1.92)],
        (0, 1, 0), 'iflv_cal2', uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.08)
# Third calendar right beside the foreman's desk on the partition wall (facing -y)
wm.face([(8.82, PY0 - 0.02, F + 1.28), (9.32, PY0 - 0.02, F + 1.28), (9.32, PY0 - 0.02, F + 1.94), (8.82, PY0 - 0.02, F + 1.94)],
        (0, -1, 0), 'iflv_cal3', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
# Cork notice board above the coffee credenza (south wall, facing +y)
wm.face([(6.52, Y0 + 0.02, F + 1.38), (8.02, Y0 + 0.02, F + 1.38), (8.02, Y0 + 0.02, F + 2.30), (6.52, Y0 + 0.02, F + 2.30)],
        (0, 1, 0), 'iflv_cork', uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.08)
# Round industrial clock above the foreman's desk (facing -y)
wm.face([(7.84, PY0 - 0.02, F + 2.00), (8.34, PY0 - 0.02, F + 2.00), (8.34, PY0 - 0.02, F + 2.50), (7.84, PY0 - 0.02, F + 2.50)],
        (0, -1, 0), 'iflv_clock', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)

# 10. Warm amber industrial enamel dish lamps (NOT kb_lightshade!)
for lx in (4.65, 7.65):
    ly = -10.12
    wm.rod((lx, ly, C), (lx, ly, C - 0.28), 0.015, STEEL_T, (64, 68, 72), sides=6)
    wm.rod((lx, ly, C - 0.28), (lx, ly, C - 0.34), 0.14, PAINT_T, (68, 86, 72), end_radius=0.30, sides=12)
    wm.rod((lx, ly, C - 0.34), (lx, ly, C - 0.36), 0.075, PAINT_T, (255, 224, 152), sides=10)

warm.mesh.make()

# Small game props & fittings (mugs, coffee maker, telephone, chairs!)
def prop(number, x, y, facing, z=F, collide=True):
    s = sets.Set(p, 'prop %d %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


# Break table mugs (3 ceramic mugs!)
sets.cup(p, (TX - 0.05, TY + 0.22, F + 0.745), 0, (238, 234, 222), mug=True, seed=1)
sets.cup(p, (TX + 0.22, TY + 0.20, F + 0.745), 40, (74, 118, 154), mug=True, seed=2)
sets.cup(p, (TX - 0.18, TY - 0.22, F + 0.745), 180, (192, 94, 66), mug=True, seed=3)

# Coffee brewer on credenza & telephone on foreman's desk
prop(2500, 7.22, Y0 + 0.34, 90, z=F + 0.90, collide=False)
sets.telephone(p, (8.52, PY0 - 0.30, F + 0.76), 270, (48, 52, 56))

# Chairs facing their tables/desk (1720 rest_chair: front is -y in model space!)
CHAIR_N = (TX - 0.22, TY + 0.68)      # facing south toward break table
CHAIR_S = (TX + 0.18, TY - 0.68)      # facing north toward break table
CHAIR_W = (TX - 0.98, TY + 0.02)      # facing east toward break table
CHAIR_DESK = (8.10, PY0 - 0.92)       # facing north toward foreman's desk
CHAIR_WIN = (9.16, -11.45)            # spare break chair under east window facing west
prop(1720, *CHAIR_N, 270)
prop(1720, *CHAIR_S, 90)
prop(1720, *CHAIR_W, 0)
prop(1720, *CHAIR_DESK, 90)           # sturdy crew chair facing foreman's desk (front -y -> 90 faces +y!)
prop(1720, *CHAIR_WIN, 180)           # faces west (-x) into the warm break room (front -y -> 180 faces -x!)

# ---------------------------------------------------------------------------------------------------- people: 3 men in thick jackets (life.Home)
h = life.Home(p, radius=45)
h.point('street', 12.10, DOOR_S_C, F - 0.08)
h.point('door_s_out', 10.65, DOOR_S_C, F - 0.08)
h.point('break_e', 8.95, DOOR_S_C, F)
h.point('break_c', 6.20, -9.85, F)
h.point('break_ne', 6.20, -8.68, F)
h.point('break_n', 4.56, -8.68, F)
h.point('break_nw', 2.86, -8.68, F)
h.point('break_w', 2.86, -10.20, F)
h.point('break_se', 5.95, -11.42, F)
h.point('break_s', 4.96, -11.42, F)
h.point('break_coffee', 7.20, -11.10, F)
h.point('portal_s', 6.20, -8.50, F)
h.point('portal_n', 6.20, -6.95, F)
h.point('cold_c', 6.20, -5.05, F)
h.point('cold_saw', 5.85, -4.75, F)
h.point('cold_chute', 7.62, -4.55, F)
h.point('cold_rail', 4.10, -4.85, F)
h.point('door_n_in', 9.00, DOOR_N_C, F)
h.point('door_n_out', 10.65, DOOR_N_C, F - 0.08)

h.link('street', 'door_s_out', 'break_e', 'break_c', 'portal_s', 'portal_n', 'cold_c', 'door_n_in', 'door_n_out')
h.link('break_c', 'break_ne', 'break_n', 'break_nw', 'break_w')
h.link('break_c', 'break_se', 'break_s')
h.link('break_c', 'break_coffee')
h.link('cold_c', 'cold_saw')
h.link('cold_c', 'cold_chute')
h.link('cold_c', 'cold_rail')

# Spots (seated + standing factory duties — distinct actions & 100% clear straight approaches!)
h.spot('saw_work', 'cold_saw', (5.85, -4.58), (0, 1), 'stand', F)
h.spot('bag_chute', 'cold_chute', (7.62, -4.22), (0, 1), 'look', F)
h.spot('rail_check', 'cold_rail', (4.10, -4.52), (0, 1), 'stand', F)
h.spot('coffee', 'break_coffee', (7.20, -11.36), (0, -1), 'look', F)
h.spot('table_chat', 'break_c', (5.92, -10.18), (-1, 0), 'talk', F)
h.spot('locker_check', 'break_w', (2.68, -10.20), (-1, 0), 'look', F)
h.spot('warm_up', 'break_coffee', (CHAIR_WIN[0] - 0.02, CHAIR_WIN[1]), (-1, 0), 'sit', F, up=0.04)

# Away point behind the south blue container stack (completely out of sight from both windows!)
h.away(14.5, -24.0, F - 0.08)

# 3 men in thick work jackets / coveralls / flannel on staggered shifts (zero duplicate spots or animations!)
h.person(32, 'man', {6: 'saw_work', 9: 'warm_up', 11: 'rail_check', 13: 'table_chat', 15: 'bag_chute', 16: 'out'})       # Hank (olive canvas jacket & cap)
h.person(50, 'man', {7: 'bag_chute', 10: 'table_chat', 12: 'saw_work', 14: 'coffee', 16: 'out'})                        # Eddie (dark grey heavy coveralls)
h.person(161, 'man', {8: 'locker_check', 9: 'coffee', 11: 'bag_chute', 13: 'rail_check', 15: 'warm_up', 17: 'out'})     # Ray (heavy plaid flannel)

# ---------------------------------------------------------------------------------------------------- openings, street & goals
p.street = local(13.0, DOOR_S_C, F + 0.25)
p.opening((X1, DOOR_N[0], F), (OUT_X, DOOR_N[1], DOOR_N[2]), axis=0)
p.opening((X1, DOOR_S[0], F), (OUT_X, DOOR_S[1], DOOR_S[2]), axis=0)
p.opening((X1, WIN_N[0], WIN_N_Z0), (OUT_X, WIN_N[1], WIN_N_Z1), axis=0)
p.opening((X1, WIN_S[0], WIN_S_Z0), (OUT_X, WIN_S[1], WIN_S_Z1), axis=0)

p.zone_numbers = 'Rotation=0.000'
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, C + 0.25))
p.ini = '''[Indoor.IceFactoryLV]
Box=%s
Rotation=0.0000
Sky=4
Windows=1
''' % box

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'break room door inside': (8.90, DOOR_S_C),
    'cold room door inside': (8.90, DOOR_N_C),
    'cold room door outside': (11.20, DOOR_N_C),
    'freezer strip portal': (6.20, -7.80),
    'band saw': (5.85, -4.80),
    'bag chute': (7.62, -4.40),
    'ice block rail': (4.10, -4.80),
    'brine tank': (3.20, -5.60),
    'ice pallet': (8.80, -4.60),
    'break table': (4.78, -9.15),
    'space heater': (3.24, -11.30),
    'coffee station': (7.20, -11.15),
    'crew lockers': (2.75, -10.20),
    'foreman desk': (8.10, -9.35),
}.items()}

EYES = [local(*q) for q in (
    (8.90, DOOR_S_C, F + 1.65), (8.90, DOOR_N_C, F + 1.65),
    (6.20, -9.85, F + 1.65), (3.45, -10.22, F + 1.65), (7.20, -11.10, F + 1.65),
    (6.20, -6.20, F + 1.65), (4.20, -5.40, F + 1.65), (7.40, -5.20, F + 1.65),
    (6.20, -8.80, F + 1.65), (8.10, -9.40, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=74, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((23.5, -7.8, F + 2.3), (10.0, -7.5, F + 2.0), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((5.75, -7.50, C + 16.5), (5.75, -7.48, F), (1280, 800), 54, cut=B.position[2] - 0.55)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((8.85, -6.70, F + 1.68), (4.30, -3.55, F + 1.25), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((8.95, -9.25, F + 1.68), (3.60, -10.65, F + 1.15), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    portal_view = look((6.20, -10.35, F + 1.62), (6.15, -3.85, F + 1.25), (1280, 800), 76)
    portal_view.save(os.path.join(folder, 'portal.png'))
    cold_chute = look((3.85, -5.85, F + 1.62), (7.65, -3.35, F + 1.15), (1280, 800), 78)
    cold_chute.save(os.path.join(folder, 'chute.png'))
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
