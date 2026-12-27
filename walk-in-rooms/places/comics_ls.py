"""Four Color Comics in Los Santos: the middle yellow storefront unit of melrose09_law (1036, -1193).

A 1992 Melrose Ave comic book shop with matte bright yellow and charcoal-black walls, a worn dark slate commercial carpet,
exposed charcoal steel ceiling rafters with twin fluorescent fixtures and hanging model planes, glowing magenta/cyan/yellow
neon tubes, three loaded four-sided wire comic spinner racks, long boxes on raw-pine sawhorse trestles with category tabs,
a tabletop RPG games table with four folding chairs, a black-and-yellow checkout counter with an integrated glass showcase
and a tall illuminated toy-figure cabinet, and custom illustrated posters of invented 1992 superheroes.

The recessed front door (0.95 x 2.10 m swinging shop_narrow glass door with dark aluminum jambs and glazed transom) and
the angled and straight display bay windows are cut cleanly from melrose09_law so passersby see straight into the lit shop.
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
import scene
import sets
import txd
from place import Place

p = Place('ComicsLS', 'melrose09_law', (1036, -1193), 102300, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- building geometry
# melrose09_law is axis-aligned; yellow unit (melryel_law) spans y = -3.578 to +3.531, x = -4.602 to +7.453.
# bigbuillawn stands behind it at x = -3.77. We build a full 8.38 m x 6.83 m shop starting at X0 = -2.40.
# Sidewalk (road_lawn20, x >= 7.453) slopes from y=-17.73 (z=-5.09) to y=2.21 (z=-1.48).
# Door recessed at x = 6.117, y = -2.766 to -1.414; sill slopes -2.414 to -2.148; center y = -2.09 is -2.28.
# Interior hull below WIN_SILL stays strictly within melrose09_law's original solid box (x <= 6.116).
# Above WIN_SILL (-1.305), a sleek black window display ledge extends out to the glass bay (covered by p.opening).
F = -2.16                          # ~12 cm step up from sidewalk at door center; clean flat floor across room
H = 0.62                           # 2.78 m ceiling right beneath exterior soffit (0.648)
X0 = -2.40                         # west black accent wall (1.37 m east of bigbuillawn)
X_DOOR_OUT = 6.117                 # outer recessed door wall plane
X_DOOR_IN = 5.98                   # inner recessed door / bay knee-wall plane (strictly inside original collision)
X_WIN_OUT = 7.188                  # outer north display window plane
X_WIN_IN = 7.04                    # inner north display window plane
X_FRONT_OUT = 7.453                # outer front pier/fascia plane
Y0 = -3.44                         # inner south wall face (outer -3.578)
Y1 = 3.39                          # inner north wall face (outer +3.531)

# Angled bay window from (X_DOOR_OUT, -1.414) to (X_WIN_OUT, 0.289)
ANG_P0 = np.array([6.117, -1.414])
ANG_P1 = np.array([7.188, 0.289])
ANG_VEC = ANG_P1 - ANG_P0
ANG_LEN = float(np.linalg.norm(ANG_VEC))
ANG_DIR = ANG_VEC / ANG_LEN
ANG_OUT_N = np.array([ANG_DIR[1], -ANG_DIR[0]])   # (0.8465, -0.5324) outward
ANG_IN_N = -ANG_OUT_N                              # (-0.8465, 0.5324) inward
ANG_DEG = math.degrees(math.atan2(ANG_DIR[1], ANG_DIR[0]))  # ~57.83 deg

WIN_SILL = -1.305                  # 0.855 m above floor F (classic waist-height shop window display ledge!)
WIN_HEAD = H                       # floor-to-soffit display window

# Recessed doorway opening (0.89 m clear for 0.95 m shop_narrow door, 2.07 m clear height + glazed transom to WIN_HEAD)
DOOR_C = -2.09
DOOR_Y0 = DOOR_C - 0.445           # -2.535
DOOR_Y1 = DOOR_C + 0.445           # -1.645
DOOR_TOP = F + 2.07                # -0.09


def sidewalk_z(y):
    """Exact sloped elevation of road_lawn20 sidewalk along the storefront."""
    return max(-5.09, min(-1.48, -5.09 + (y + 17.73) * (-1.48 - (-5.09)) / (2.21 + 17.73)))


# Move the telegraph pole that originally pokes straight through the yellow unit's north-east display window/roof!
# Moving +5.3 m east seats it flush on the outer sidewalk curb (x=12.03, y=2.27, z=-1.48), clear of the shop.
p.move('telgrphpoleall', (1043.055, -1190.812), (5.3, 0.0, 0.0))

# ---------------------------------------------------------------------------------------------------- textures & art
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def draw_halftone(d, box, colour, step=14, r=3):
    x0, y0, x1, y1 = box
    for y in range(int(y0), int(y1), step):
        off = step // 2 if ((y - int(y0)) // step) % 2 else 0
        for x in range(int(x0) + off, int(x1), step):
            d.ellipse((x - r, y - r, x + r, y + r), fill=colour)


def draw_starburst(d, cx, cy, r_in, r_out, spikes, fill, outline=None, width=3):
    pts = []
    for i in range(spikes * 2):
        a = i * math.pi / spikes - math.pi / 2
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    d.polygon(pts, fill=fill, outline=outline)
    if outline and width > 1:
        d.line(pts + [pts[0]], fill=outline, width=width)


rng = np.random.RandomState(1992)

# Neutral off-white paint texture so tinted toy figures, neon tubes, divider tabs and model planes keep true colours
PAINT_T = p.texture('cm_paint', Image.fromarray(np.clip(rng.normal(244, 2.5, (32, 32, 1)).repeat(3, 2), 0, 255).astype(np.uint8)), plain=True)

# Worn matte bright yellow drywall (slight roller stipple + subtle tonal mottling, authentic 1992 not glossy cartoon)
yel = np.zeros((128, 128, 3), float)
yel[:, :] = (228, 190, 50)
yy, xx = np.mgrid[0:128, 0:128]
yel += (np.sin(xx * 0.19) * np.cos(yy * 0.15) * 6.0)[:, :, None]
yel += rng.normal(0, 4.8, (128, 128, 1))
YELLOW_T = p.texture('cm_yellow', Image.fromarray(np.clip(yel, 0, 255).astype(np.uint8)), plain=True)

# Matte charcoal-black painted accent wall & trim (shows soft shading in game lighting)
blk = np.zeros((128, 128, 3), float)
blk[:, :] = (40, 42, 48)
blk += rng.normal(0, 3.8, (128, 128, 1))
BLACK_T = p.texture('cm_black', Image.fromarray(np.clip(blk, 0, 255).astype(np.uint8)), plain=True)

# Worn speckled dark blue-grey commercial carpet (one muted colour — NOT checked, NOT dirt)
flr = np.zeros((256, 256, 3), float)
flr[:, :] = (68, 72, 80)
speck = rng.normal(0, 7.0, (256, 256, 1))
dots = rng.random((256, 256))
flr += speck
flr[dots > 0.96] += np.array([24, 26, 30])
flr[dots < 0.04] -= np.array([18, 20, 22])
FLOOR_T = p.texture('cm_floor', Image.fromarray(np.clip(flr, 0, 255).astype(np.uint8)), plain=True)

# Raw pine / plywood for sawhorse trestles
wood = np.zeros((128, 128, 3), float)
wood[:, :] = (178, 140, 94)
for x in range(0, 128, 2):
    wood[:, x:x + 2] += rng.uniform(-7, 7)
wood += rng.normal(0, 3.5, (128, 128, 1))
WOOD_T = p.texture('cm_wood', Image.fromarray(np.clip(wood, 0, 255).astype(np.uint8)), plain=True)

# Aged white corrugated cardboard comic long box texture
box_img = Image.new('RGB', (256, 256), (226, 220, 202))
dbx = ImageDraw.Draw(box_img)
dbx.rectangle((0, 0, 255, 42), fill=(214, 206, 186))
dbx.line((0, 42, 255, 42), fill=(156, 148, 128), width=3)
dbx.rounded_rectangle((88, 92, 168, 126), radius=14, fill=(44, 42, 38), outline=(146, 138, 118), width=2)
dbx.rectangle((56, 152, 200, 208), outline=(42, 42, 46), width=3)
dbx.text((128, 172), 'BACK ISSUES', font=font(18, 'arialbd'), fill=(36, 36, 40), anchor='mm')
dbx.text((128, 194), 'BAGGED & BOARDED', font=font(11, 'arialbd'), fill=(120, 42, 36), anchor='mm')
bx_arr = np.asarray(box_img, float) + rng.normal(0, 4.0, (256, 256, 1))
BOX_T = p.texture('cm_box', Image.fromarray(np.clip(bx_arr, 0, 255).astype(np.uint8)))

# Ribbed charcoal doormat (finer commercial ribs)
mat = Image.new('RGB', (64, 64), (52, 54, 58))
dmt = ImageDraw.Draw(mat)
for i in range(0, 64, 4):
    dmt.rectangle((0, i, 63, i + 1), fill=(28, 30, 34))
dmt.rectangle((0, 0, 63, 63), outline=(24, 26, 30), width=3)
MAT_T = p.texture('cm_mat', mat, plain=True)

STEEL_T = sets.STEEL

# Exterior fascia sign (1024 x 256): "FOUR COLOR COMICS" on black-bordered golden yellow with crisp starburst
ext = Image.new('RGB', (1024, 256), (236, 198, 42))
de = ImageDraw.Draw(ext)
de.rectangle((8, 8, 1015, 247), fill=(24, 26, 32), outline=(244, 208, 48), width=8)
draw_halftone(de, (24, 24, 1000, 232), (42, 46, 56), step=22, r=4)
draw_starburst(de, 118, 128, 46, 84, 11, (214, 58, 48), outline=(246, 212, 46), width=4)
de.text((118, 128), '#1', font=font(56, 'impact'), fill=(252, 248, 224), anchor='mm', stroke_width=3, stroke_fill=(16, 16, 20))
de.text((572, 102), 'FOUR COLOR COMICS', font=font(86, 'impact'), fill=(248, 212, 44), anchor='mm',
        stroke_width=4, stroke_fill=(12, 12, 16))
de.rectangle((242, 166, 902, 214), fill=(214, 58, 48))
de.text((572, 190), 'COMICS  •  CARDS  •  TOYS  •  GAMES', font=font(30, 'arialbd'), fill=(250, 246, 234), anchor='mm')
ext_arr = np.asarray(ext, float) + rng.normal(0, 4.0, (256, 1024, 1))
EXT_SIGN_T = p.texture('cm_ext_sign', Image.fromarray(np.clip(ext_arr, 0, 255).astype(np.uint8)))

# West black back wall graphic header (1024 x 512)
bw = Image.new('RGB', (1024, 512), (28, 30, 36))
dbw = ImageDraw.Draw(bw)
draw_halftone(dbw, (0, 0, 1024, 512), (46, 48, 56), step=20, r=4)
dbw.polygon([(0, 420), (1024, 290), (1024, 345), (0, 475)], fill=(238, 200, 44))
dbw.polygon([(0, 370), (1024, 240), (1024, 270), (0, 400)], fill=(210, 56, 62))
dbw.text((512, 145), 'FOUR COLOR', font=font(118, 'impact'), fill=(248, 214, 48), anchor='mm',
         stroke_width=5, stroke_fill=(10, 10, 14))
dbw.text((512, 245), 'MELROSE  •  LOS SANTOS', font=font(42, 'arialbd'), fill=(244, 242, 234), anchor='mm')
dbw.rectangle((220, 412, 804, 472), fill=(24, 26, 30), outline=(248, 214, 48), width=4)
dbw.text((512, 442), 'BUY  •  SELL  •  TRADE  •  BACK ISSUES', font=font(28, 'arialbd'), fill=(248, 214, 48), anchor='mm')
bw_arr = np.asarray(bw, float) + rng.normal(0, 3.0, (512, 1024, 1))
BACKWALL_T = p.texture('cm_backwall', Image.fromarray(np.clip(bw_arr, 0, 255).astype(np.uint8)))

# 2x2 Atlas of 4 invented 1992 superhero posters (1024 x 1024 -> each 512 x 512)
posters = Image.new('RGB', (1024, 1024), (20, 20, 24))
dp = ImageDraw.Draw(posters)


def make_poster(ox, oy, bg, title, sub, issue, accent, draw_hero):
    dp.rectangle((ox, oy, ox + 511, oy + 511), fill=bg, outline=(18, 18, 22), width=10)
    draw_halftone(dp, (ox + 16, oy + 16, ox + 495, oy + 495), tuple(max(0, c - 26) for c in bg), step=20, r=4)
    draw_hero(ox, oy)
    dp.rectangle((ox + 16, oy + 16, ox + 495, oy + 106), fill=(18, 20, 24), outline=accent, width=4)
    dp.text((ox + 286, oy + 62), title, font=font(46, 'impact'), fill=accent, anchor='mm')
    dp.rectangle((ox + 18, oy + 18, ox + 96, oy + 104), fill=(242, 238, 224), outline=(18, 18, 22), width=3)
    dp.text((ox + 57, oy + 42), issue, font=font(24, 'impact'), fill=(18, 18, 22), anchor='mm')
    dp.text((ox + 57, oy + 76), '$1.25', font=font(19, 'arialbd'), fill=(198, 42, 42), anchor='mm')
    dp.rectangle((ox + 16, oy + 448, ox + 495, oy + 495), fill=(18, 20, 24))
    dp.text((ox + 256, oy + 471), sub, font=font(22, 'arialbd'), fill=(248, 244, 228), anchor='mm')


def hero_voltage(ox, oy):
    draw_starburst(dp, ox + 256, oy + 280, 95, 225, 14, (244, 208, 46), outline=(22, 28, 48), width=4)
    dp.polygon([(ox + 150, oy + 448), (ox + 190, oy + 220), (ox + 330, oy + 220), (ox + 375, oy + 448)],
               fill=(206, 48, 48), outline=(16, 16, 20))
    dp.polygon([(ox + 178, oy + 235), (ox + 334, oy + 235), (ox + 298, oy + 448), (ox + 214, oy + 448)],
               fill=(28, 62, 148), outline=(16, 16, 20))
    dp.ellipse((ox + 220, oy + 148, ox + 292, oy + 234), fill=(28, 62, 148), outline=(16, 16, 20), width=4)
    dp.polygon([(ox + 236, oy + 168), (ox + 276, oy + 168), (ox + 264, oy + 186), (ox + 248, oy + 186)], fill=(250, 248, 220))
    dp.polygon([(ox + 266, oy + 252), (ox + 226, oy + 324), (ox + 260, oy + 324),
                (ox + 238, oy + 402), (ox + 298, oy + 308), (ox + 262, oy + 308)],
               fill=(252, 222, 48), outline=(16, 16, 20))


def hero_hawk(ox, oy):
    dp.ellipse((ox + 96, oy + 135, ox + 416, oy + 455), fill=(246, 162, 54), outline=(18, 18, 22), width=4)
    for bx, bw, bh in ((40, 48, 120), (96, 40, 175), (144, 56, 150), (210, 42, 198), (264, 54, 165), (330, 48, 210), (390, 56, 145), (446, 48, 115)):
        dp.rectangle((ox + bx, oy + 448 - bh, ox + bx + bw, oy + 448), fill=(28, 22, 28))
    dp.polygon([(ox + 256, oy + 290), (ox + 58, oy + 178), (ox + 108, oy + 260), (ox + 216, oy + 320)],
               fill=(176, 182, 192), outline=(18, 18, 22))
    dp.polygon([(ox + 256, oy + 290), (ox + 454, oy + 178), (ox + 404, oy + 260), (ox + 296, oy + 320)],
               fill=(176, 182, 192), outline=(18, 18, 22))
    dp.polygon([(ox + 256, oy + 210), (ox + 296, oy + 292), (ox + 256, oy + 368), (ox + 216, oy + 292)],
               fill=(208, 52, 44), outline=(18, 18, 22))
    dp.polygon([(ox + 256, oy + 228), (ox + 278, oy + 270), (ox + 256, oy + 286), (ox + 234, oy + 270)],
               fill=(248, 214, 62))


def hero_shadow(ox, oy):
    dp.ellipse((ox + 128, oy + 126, ox + 384, oy + 382), fill=(228, 66, 168), outline=(16, 14, 24), width=4)
    for rx in range(28, 490, 32):
        dp.line((ox + rx, oy + 112, ox + rx - 28, oy + 448), fill=(120, 86, 164), width=2)
    dp.polygon([(ox + 148, oy + 448), (ox + 186, oy + 244), (ox + 326, oy + 244), (ox + 368, oy + 448)],
               fill=(20, 18, 26), outline=(248, 108, 202))
    dp.polygon([(ox + 182, oy + 206), (ox + 332, oy + 206), (ox + 296, oy + 162), (ox + 218, oy + 162)], fill=(18, 16, 24))
    dp.ellipse((ox + 220, oy + 204, ox + 294, oy + 266), fill=(26, 22, 34))
    dp.polygon([(ox + 232, oy + 224), (ox + 250, oy + 230), (ox + 236, oy + 236)], fill=(252, 248, 228))
    dp.polygon([(ox + 282, oy + 224), (ox + 264, oy + 230), (ox + 278, oy + 236)], fill=(252, 248, 228))


def hero_ape(ox, oy):
    dp.ellipse((ox + 142, oy + 138, ox + 370, oy + 366), fill=(242, 198, 62), outline=(18, 18, 22), width=4)
    dp.arc((ox + 68, oy + 216, ox + 444, oy + 312), 185, 355, fill=(248, 240, 206), width=12)
    for sx, sy in ((64, 152), (430, 168), (82, 378), (442, 360), (146, 412), (382, 412)):
        draw_starburst(dp, ox + sx, oy + sy, 4, 12, 5, (250, 248, 232))
    dp.ellipse((ox + 184, oy + 190, ox + 328, oy + 336), fill=(198, 232, 244), outline=(18, 18, 22), width=5)
    dp.ellipse((ox + 208, oy + 216, ox + 304, oy + 312), fill=(128, 78, 48), outline=(18, 18, 22), width=3)
    dp.ellipse((ox + 228, oy + 258, ox + 284, oy + 304), fill=(212, 168, 122))
    dp.ellipse((ox + 232, oy + 236, ox + 246, oy + 250), fill=(18, 18, 22))
    dp.ellipse((ox + 266, oy + 236, ox + 280, oy + 250), fill=(18, 18, 22))
    dp.polygon([(ox + 168, oy + 448), (ox + 194, oy + 332), (ox + 318, oy + 332), (ox + 344, oy + 448)],
               fill=(228, 86, 48), outline=(18, 18, 22))
    dp.arc((ox + 68, oy + 216, ox + 444, oy + 312), 5, 175, fill=(248, 240, 206), width=12)


make_poster(0, 0, (42, 118, 202), 'CAPTAIN VOLTAGE', 'BORN IN A THUNDERSTORM!', 'NO. 1', (250, 218, 52), hero_voltage)
make_poster(512, 0, (176, 48, 44), 'IRON HAWK', 'SKIES OF LOS SANTOS', 'NO. 14', (248, 204, 72), hero_hawk)
make_poster(0, 512, (58, 34, 92), 'NEON SHADOW', 'MIDNIGHT ON MELROSE', 'NO. 3', (248, 96, 198), hero_shadow)
make_poster(512, 512, (36, 132, 138), 'ASTRO APE', 'ORBIT OR BUST!  •  1992', 'NO. 7', (248, 216, 62), hero_ape)
POSTERS_T = p.texture('cm_posters', posters)

# 3x2 Atlas of 6 vivid comic book covers for spinner racks & graded wall books (512 x 512)
covers = Image.new('RGB', (512, 512), (24, 24, 28))
dcov = ImageDraw.Draw(covers)
COVER_SPECS = [
    (0, 0, (218, 56, 52), (248, 218, 48), 'STAR\nVIXEN', '#4'),
    (1, 0, (38, 108, 192), (82, 228, 238), 'CYBER\nREX', '#12'),
    (2, 0, (44, 40, 68), (244, 198, 62), 'NIGHT\nOWL', '#9'),
    (0, 1, (54, 156, 72), (246, 238, 192), 'MUTANT\nFROG', '#2'),
    (1, 1, (186, 58, 148), (248, 222, 62), 'PLASMA\nKID', '#1'),
    (2, 1, (226, 132, 42), (248, 242, 222), 'ATOMIC\nJACK', '#21'),
]
CW, CH = 512 // 3, 256
for ci, ri, cbg, cac, ctitle, cno in COVER_SPECS:
    x0, y0 = ci * CW, ri * CH
    dcov.rectangle((x0 + 3, y0 + 3, x0 + CW - 4, y0 + CH - 4), fill=cbg, outline=(16, 16, 20), width=4)
    draw_starburst(dcov, x0 + CW // 2, y0 + 150, 32, 66, 9, cac, outline=(16, 16, 20), width=2)
    dcov.rectangle((x0 + 6, y0 + 6, x0 + CW - 7, y0 + 66), fill=(18, 20, 24))
    dcov.multiline_text((x0 + CW // 2, y0 + 36), ctitle, font=font(21, 'impact'), fill=cac, anchor='mm', align='center')
    dcov.rectangle((x0 + 8, y0 + 8, x0 + 46, y0 + 34), fill=(248, 244, 228))
    dcov.text((x0 + 27, y0 + 21), cno, font=font(14, 'arialbd'), fill=(18, 18, 22), anchor='mm')
    dcov.ellipse((x0 + CW // 2 - 26, y0 + 124, x0 + CW // 2 + 26, y0 + 176), fill=(24, 24, 30), outline=(248, 244, 228), width=3)
    dcov.rectangle((x0 + 8, y0 + CH - 30, x0 + CW - 9, y0 + CH - 8), fill=(18, 20, 24))
    dcov.text((x0 + CW // 2, y0 + CH - 19), 'FOUR COLOR $1.25', font=font(12, 'arialbd'), fill=(248, 244, 228), anchor='mm')
COVERS_T = p.texture('cm_covers', covers)

# Small signs & RPG hex battle map atlas (512 x 512, 4 quadrants of 256 x 256)
signs = Image.new('RGB', (512, 512), (242, 236, 220))
ds = ImageDraw.Draw(signs)
# TL (col=0, row=0): Window OPEN / Hours placard
ds.rectangle((8, 8, 247, 247), fill=(28, 30, 38), outline=(248, 212, 48), width=8)
ds.text((128, 62), 'OPEN', font=font(58, 'impact'), fill=(66, 238, 244), anchor='mm')
ds.text((128, 126), 'MON - SUN', font=font(24, 'arialbd'), fill=(248, 212, 48), anchor='mm')
ds.text((128, 166), '11 AM - 8 PM', font=font(24, 'arialbd'), fill=(246, 242, 232), anchor='mm')
ds.text((128, 212), 'NEW ISSUES WED!', font=font(18, 'arialbd'), fill=(242, 92, 168), anchor='mm')
# TR (col=1, row=0): Our ONE small comic-shop joke placard
ds.rectangle((264, 8, 503, 247), fill=(248, 222, 62), outline=(22, 22, 26), width=8)
ds.text((384, 58), 'RARE #1', font=font(42, 'impact'), fill=(208, 42, 42), anchor='mm')
ds.text((384, 114), 'MINT CONDITION', font=font(22, 'arialbd'), fill=(22, 22, 26), anchor='mm')
ds.text((384, 152), "DON'T EVEN", font=font(24, 'arialbd'), fill=(22, 22, 26), anchor='mm')
ds.text((384, 184), 'BREATHE ON IT', font=font(24, 'arialbd'), fill=(22, 22, 26), anchor='mm')
ds.text((384, 220), '$450.00 FIRM', font=font(20, 'arialbd'), fill=(208, 42, 42), anchor='mm')
# BL (col=0, row=1): Counter policy placard
ds.rectangle((8, 264, 247, 503), fill=(24, 26, 32), outline=(248, 212, 48), width=6)
ds.text((128, 314), 'PLEASE', font=font(32, 'impact'), fill=(248, 212, 48), anchor='mm')
ds.text((128, 360), 'NO READING', font=font(28, 'impact'), fill=(248, 244, 232), anchor='mm')
ds.text((128, 400), 'AT THE RACK', font=font(28, 'impact'), fill=(248, 244, 232), anchor='mm')
ds.text((128, 456), 'THIS IS NOT A LIBRARY', font=font(15, 'arialbd'), fill=(238, 86, 78), anchor='mm')
# BR (col=1, row=1): Tabletop RPG dungeon grid battle map
ds.rectangle((256, 256, 511, 511), fill=(214, 198, 162))
for gx in range(256, 512, 16):
    ds.line((gx, 256, gx, 511), fill=(166, 150, 118), width=1)
for gy in range(256, 512, 16):
    ds.line((256, gy, 511, gy), fill=(166, 150, 118), width=1)
ds.rectangle((276, 276, 376, 364), outline=(44, 38, 30), width=5)
ds.rectangle((396, 286, 492, 396), outline=(44, 38, 30), width=5)
ds.rectangle((288, 396, 388, 492), outline=(44, 38, 30), width=5)
ds.line((376, 326, 396, 326), fill=(214, 198, 162), width=10)
ds.line((336, 364, 336, 396), fill=(214, 198, 162), width=10)
ds.line((388, 444, 456, 492), fill=(72, 132, 176), width=12)
ds.text((326, 320), 'CRYPT', font=font(15, 'arialbd'), fill=(64, 48, 32), anchor='mm')
ds.text((444, 340), 'VAULT', font=font(15, 'arialbd'), fill=(64, 48, 32), anchor='mm')
SIGNS_T = p.texture('cm_signs', signs)


def poster_uv(col, row):
    u0, v0 = col * 0.5 + 0.008, row * 0.5 + 0.008
    u1, v1 = (col + 1) * 0.5 - 0.008, (row + 1) * 0.5 - 0.008
    return [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]


def cover_uv(idx):
    ci, ri = idx % 3, idx // 3
    u0, v0 = ci / 3.0 + 0.004, ri * 0.5 + 0.004
    u1, v1 = (ci + 1) / 3.0 - 0.004, (ri + 1) * 0.5 - 0.004
    return [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]


def sign_uv(col, row):
    u0, v0 = col * 0.5 + 0.008, row * 0.5 + 0.008
    u1, v1 = (col + 1) * 0.5 - 0.008, (row + 1) * 0.5 - 0.008
    return [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]


# ---------------------------------------------------------------------------------------------------- colours
FRAME_BLK = (38, 40, 46)
NEON_MAG = (255, 76, 198)
NEON_CYAN = (66, 238, 255)
NEON_YEL = (255, 224, 58)

# ---------------------------------------------------------------------------------------------------- room shell
# Floor stays strictly inside melrose09_law's original solid box (X0..X_DOOR_IN, Y0..Y1).
# Above WIN_SILL (-1.305), the sleek black display window ledge reaches straight out to the front & angled glass bay!
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh

m.face([(X0, Y0, F), (X_DOOR_IN, Y0, F), (X_DOOR_IN, Y1, F), (X0, Y1, F)], (0, 0, 1), FLOOR_T, (255, 255, 255), 1.4)
# Doorway threshold slab extending out to outer wall plane so zero gap shows from street
m.face([(X_DOOR_IN, DOOR_Y0, F), (X_DOOR_OUT, DOOR_Y0, F), (X_DOOR_OUT, DOOR_Y1, F), (X_DOOR_IN, DOOR_Y1, F)],
       (0, 0, 1), BLACK_T, (255, 255, 255), 0.8)
# Solid dark concrete step plinth tucked right beneath the doorway threshold (meets sloped vestibule floor cleanly)
m.box((X_DOOR_IN - 0.02, DOOR_Y0 - 0.14, F - 0.30), (X_DOOR_OUT + 0.01, DOOR_Y1 + 0.14, F), BLACK_T, (124, 126, 132), solid=True)

# Floor collision across main room
m.solid((X0 - 0.12, Y0 - 0.12, F - 0.16), (X_DOOR_IN + 0.06, Y1 + 0.12, F))

# Matte charcoal-black industrial ceiling + slightly lighter charcoal steel rafters running N-S
m.face([(X0, Y0, H), (X_DOOR_IN, Y0, H), (X_DOOR_IN, Y1, H), (X0, Y1, H)], (0, 0, -1), BLACK_T, (212, 216, 224), 1.8, light=0.88)
m.face([(X_DOOR_IN, -1.414, H), (X_WIN_IN + 0.10, 0.289, H), (X_WIN_IN + 0.10, Y1, H), (X_DOOR_IN, Y1, H)],
       (0, 0, -1), BLACK_T, (212, 216, 224), 1.8, light=0.88)
for bx in (-1.2, 0.8, 2.8, 4.8):
    m.box((bx - 0.07, Y0, H - 0.11), (bx + 0.07, Y1, H), PAINT_T, (64, 68, 76))


def room_wall(axis, at, a0, a1, facing, tex, col=(255, 255, 255), holes=(), stripe=True):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, tex, col, 1.5)
            z = max(z, g1)
    bands = ((F, F + 0.11, BLACK_T, (255, 255, 255), 0.018),
             (F + 2.28, F + 2.40, BLACK_T, (255, 255, 255), 0.012)) if stripe else ((F, F + 0.11, BLACK_T, (255, 255, 255), 0.018),)
    for z0, z1, bt, bc, thick in bands:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, bt, bc)


def wall_solid(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.14 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# West accent wall: bold matte CHARCOAL-BLACK with horizontal yellow graphic stripe
room_wall(0, X0, Y0, Y1, 1, BLACK_T, stripe=False)
m.box((X0, Y0, F + 2.28), (X0 + 0.014, Y1, F + 2.38), YELLOW_T, (255, 255, 255))
wall_solid(0, X0, Y0, Y1, -1)

# South & North walls: BRIGHT MATTE COMIC-SHOP YELLOW (up to X_DOOR_IN below WIN_SILL, full east bay above)
room_wall(1, Y0, X0, X_DOOR_IN, 1, YELLOW_T)
wall_solid(1, Y0, X0, X_DOOR_IN, -1)
room_wall(1, Y1, X0, X_DOOR_IN, -1, YELLOW_T)
wall_solid(1, Y1, X0, X_DOOR_IN, 1)

# East wall at X_DOOR_IN = 5.98: full height south of -1.414 (with doorway hole), knee-wall F..WIN_SILL north of -1.414!
east_holes = [
    (DOOR_Y0, DOOR_Y1, F, WIN_HEAD),          # door + glazed transom above
    (-1.414, Y1, WIN_SILL, WIN_HEAD),         # huge open shop window bay above display ledge!
]
room_wall(0, X_DOOR_IN, Y0, Y1, -1, YELLOW_T, holes=east_holes)
wall_solid(0, X_DOOR_IN, Y0, Y1, 1, holes=east_holes)

# Sleek black shop-window display ledge spanning from X_DOOR_IN (5.98) straight out to the front & angled glass bay!
m.face([(X_DOOR_IN, -1.414, WIN_SILL), (ANG_P0[0], ANG_P0[1], WIN_SILL),
        (ANG_P1[0], ANG_P1[1], WIN_SILL), (X_DOOR_IN, 0.289, WIN_SILL)],
       (0, 0, 1), BLACK_T, (186, 190, 198), 1.0)
m.face([(X_DOOR_IN, 0.289, WIN_SILL), (X_WIN_OUT, 0.289, WIN_SILL),
        (X_WIN_OUT, 2.680, WIN_SILL), (X_DOOR_IN, 2.680, WIN_SILL)],
       (0, 0, 1), BLACK_T, (186, 190, 198), 1.0)
# Front rounded lip on interior edge of window ledge
m.box((X_DOOR_IN - 0.04, -1.414, WIN_SILL - 0.045), (X_DOOR_IN + 0.02, Y1, WIN_SILL + 0.008), BLACK_T, FRAME_BLK)
# Small yellow return wall closing the north pillar edge beside the window (y = 2.680..Y1, x = X_DOOR_IN..X_WIN_OUT)
m.box((X_DOOR_IN, 2.680, WIN_SILL), (X_WIN_OUT, Y1, WIN_HEAD), YELLOW_T, (255, 255, 255), solid=True)
# Two slim comic-book display easels sitting right on the wide window ledge (facing OUT & visible from inside too!)
for ey, cidx in ((1.62, 0), (2.18, 4)):
    m.box((6.56, ey - 0.14, WIN_SILL + 0.005), (6.60, ey + 0.14, WIN_SILL + 0.36), BLACK_T, FRAME_BLK)
    m.face([(6.605, ey - 0.12, WIN_SILL + 0.02), (6.605, ey + 0.12, WIN_SILL + 0.02),
            (6.605, ey + 0.12, WIN_SILL + 0.34), (6.605, ey - 0.12, WIN_SILL + 0.34)],
           (1, 0, 0), COVERS_T, uv=cover_uv(cidx), light=1.15)
    m.face([(6.555, ey + 0.12, WIN_SILL + 0.02), (6.555, ey - 0.12, WIN_SILL + 0.02),
            (6.555, ey - 0.12, WIN_SILL + 0.34), (6.555, ey + 0.12, WIN_SILL + 0.34)],
           (-1, 0, 0), COVERS_T, uv=cover_uv((cidx + 1) % 6), light=1.08)

m.make()

# ---------------------------------------------------------------------------------------------------- windows, frames & door
sets.glass(p)
frames = sets.Set(p, 'window frames', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'window panes', (0, 0, 0), 270, 0)


def double_glass(q, n_out):
    glass.mesh.face(q, n_out, 'a51_glass', (218, 230, 238), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.face(list(reversed(q)), tuple(-v for v in n_out), 'a51_glass', (218, 230, 238),
                    uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])


# Straight north display window frame + mullion + clear double-sided glass
WIN_G_X = 7.13
for z0, z1 in ((WIN_SILL, WIN_SILL + 0.05), (WIN_HEAD - 0.05, WIN_HEAD)):
    frames.mesh.box((WIN_G_X - 0.04, 0.289, z0), (WIN_G_X + 0.04, 2.680, z1), BLACK_T, FRAME_BLK)
for wy in (0.289, 1.46, 2.63):
    frames.mesh.box((WIN_G_X - 0.04, wy, WIN_SILL), (WIN_G_X + 0.04, wy + 0.05, WIN_HEAD), BLACK_T, FRAME_BLK)
double_glass([(WIN_G_X, 0.289, WIN_SILL), (WIN_G_X, 2.680, WIN_SILL),
              (WIN_G_X, 2.680, WIN_HEAD), (WIN_G_X, 0.289, WIN_HEAD)], (1, 0, 0))
glass.mesh.solid((WIN_G_X - 0.02, 0.289, WIN_SILL), (WIN_G_X + 0.02, 2.680, WIN_HEAD))


# Angled bay display window frame + center mullion + clear double-sided glass (ALL 6 faces on beams!)
def ang_beam(t0, t1, z0, z1, thick=0.04):
    pa = ANG_P0 + ANG_VEC * t0 + ANG_IN_N * 0.06
    pb = ANG_P0 + ANG_VEC * t1 + ANG_IN_N * 0.06
    off = ANG_IN_N * thick
    v0, v1, v2, v3 = pa - off, pb - off, pb + off, pa + off
    frames.mesh.face([(v0[0], v0[1], z0), (v1[0], v1[1], z0), (v1[0], v1[1], z1), (v0[0], v0[1], z1)],
                     (ANG_OUT_N[0], ANG_OUT_N[1], 0), BLACK_T, FRAME_BLK, 1.0)
    frames.mesh.face([(v2[0], v2[1], z0), (v3[0], v3[1], z0), (v3[0], v3[1], z1), (v2[0], v2[1], z1)],
                     (ANG_IN_N[0], ANG_IN_N[1], 0), BLACK_T, FRAME_BLK, 1.0)
    frames.mesh.face([(v3[0], v3[1], z0), (v0[0], v0[1], z0), (v0[0], v0[1], z1), (v3[0], v3[1], z1)],
                     (-ANG_DIR[0], -ANG_DIR[1], 0), BLACK_T, FRAME_BLK, 1.0)
    frames.mesh.face([(v1[0], v1[1], z0), (v2[0], v2[1], z0), (v2[0], v2[1], z1), (v1[0], v1[1], z1)],
                     (ANG_DIR[0], ANG_DIR[1], 0), BLACK_T, FRAME_BLK, 1.0)
    frames.mesh.face([(v0[0], v0[1], z1), (v1[0], v1[1], z1), (v2[0], v2[1], z1), (v3[0], v3[1], z1)],
                     (0, 0, 1), BLACK_T, FRAME_BLK, 1.0)
    frames.mesh.face([(v0[0], v0[1], z0), (v3[0], v3[1], z0), (v2[0], v2[1], z0), (v1[0], v1[1], z0)],
                     (0, 0, -1), BLACK_T, FRAME_BLK, 1.0)


ang_beam(0.0, 1.0, WIN_SILL, WIN_SILL + 0.05)
ang_beam(0.0, 1.0, WIN_HEAD - 0.05, WIN_HEAD)
ang_beam(0.0, 0.032, WIN_SILL, WIN_HEAD)
ang_beam(0.484, 0.516, WIN_SILL, WIN_HEAD)
ang_beam(0.968, 1.0, WIN_SILL, WIN_HEAD)
ga = ANG_P0 + ANG_IN_N * 0.06
gb = ANG_P1 + ANG_IN_N * 0.06
double_glass([(ga[0], ga[1], WIN_SILL), (gb[0], gb[1], WIN_SILL),
              (gb[0], gb[1], WIN_HEAD), (ga[0], ga[1], WIN_HEAD)], (ANG_OUT_N[0], ANG_OUT_N[1], 0))
for k in range(4):
    t0, t1 = k / 4.0, (k + 1) / 4.0
    pa, pb = ga + (gb - ga) * t0, ga + (gb - ga) * t1
    glass.mesh.solid((min(pa[0], pb[0]) - 0.02, min(pa[1], pb[1]) - 0.02, WIN_SILL),
                     (max(pa[0], pb[0]) + 0.02, max(pa[1], pb[1]) + 0.02, WIN_HEAD))

# Recessed doorway opening: keep separate p.opening for door (top=DOOR_TOP) so shop_narrow covers top by 3.0 cm!
# Glazed transom sits in its own opening above the transom rail.
# Extend black door jambs to WIN_HEAD + 0.04 so zero 1 cm slit appears at the soffit seam; offset inner face 15 mm to kill z-fighting.
frames.mesh.box((X_DOOR_IN - 0.018, -1.47, F), (X_DOOR_OUT + 0.02, -1.34, WIN_HEAD + 0.04), BLACK_T, FRAME_BLK, solid=True)
frames.mesh.box((X_DOOR_IN - 0.015, -2.766, -2.42), (X_DOOR_OUT + 0.015, DOOR_Y0, WIN_HEAD + 0.04), BLACK_T, FRAME_BLK, solid=True)
frames.mesh.box((X_DOOR_IN - 0.015, DOOR_Y1, -2.42), (X_DOOR_OUT + 0.015, -1.414, WIN_HEAD + 0.04), BLACK_T, FRAME_BLK, solid=True)
frames.mesh.box((X_DOOR_IN - 0.015, DOOR_Y0, DOOR_TOP), (X_DOOR_OUT + 0.015, DOOR_Y1, DOOR_TOP + 0.055), BLACK_T, FRAME_BLK, solid=True)
frames.mesh.box((X_DOOR_IN - 0.015, DOOR_Y0, WIN_HEAD - 0.05), (X_DOOR_OUT + 0.015, DOOR_Y1, WIN_HEAD + 0.04), BLACK_T, FRAME_BLK, solid=True)
double_glass([(X_DOOR_IN + 0.08, DOOR_Y0, DOOR_TOP + 0.055), (X_DOOR_IN + 0.08, DOOR_Y1, DOOR_TOP + 0.055),
              (X_DOOR_IN + 0.08, DOOR_Y1, WIN_HEAD - 0.05), (X_DOOR_IN + 0.08, DOOR_Y0, WIN_HEAD - 0.05)], (1, 0, 0))

# Exterior OPEN placard hanging just inside the north display window facing Melrose Ave!
frames.mesh.face([(WIN_G_X - 0.08, 0.58, F + 1.62), (WIN_G_X - 0.08, 1.04, F + 1.62),
                  (WIN_G_X - 0.08, 1.04, F + 2.08), (WIN_G_X - 0.08, 0.58, F + 2.08)],
                 (1, 0, 0), SIGNS_T, uv=sign_uv(0, 0), light=1.5)
frames.mesh.face([(WIN_G_X - 0.086, 1.04, F + 1.62), (WIN_G_X - 0.086, 0.58, F + 1.62),
                  (WIN_G_X - 0.086, 0.58, F + 2.08), (WIN_G_X - 0.086, 1.04, F + 2.08)],
                 (-1, 0, 0), BLACK_T, (72, 74, 80))

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging shop door (shop_narrow: 0.95 x 2.10 m aluminium glass door), hinged at south jamb, swings ±90°!
front_door = p.door('shop_narrow', (X_DOOR_IN + 0.065, DOOR_C - 0.475, F), 90)

# Bold yellow-and-black exterior fascia sign facing east (+x) onto Melrose Ave!
_sw, _sh, _sd = 4.60, 1.15, 0.05
_sv = np.array([
    [_sd, -_sw / 2, 1.48], [_sd, _sw / 2, 1.48], [_sd, _sw / 2, 1.48 + _sh], [_sd, -_sw / 2, 1.48 + _sh],
    [-0.005, -_sw / 2, 1.48], [-0.005, _sw / 2, 1.48], [-0.005, _sw / 2, 1.48 + _sh], [-0.005, -_sw / 2, 1.48 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('cm_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(BLACK_T, (40, 42, 48, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (X_FRONT_OUT, -0.02, 0.0))

# ---------------------------------------------------------------------------------------------------- cut melrose09_law
# Surgically remove ONLY the yellow unit's painted glass triangles (smoothie) and door wall (patio1)
# plus the interior solid collision boxes! Keep the exterior fascia, roof, green knee-walls, and neighboring units intact.
orig_part = B.parts[0]
keep_idx = []
for ti in range(len(orig_part.t)):
    tri = orig_part.v[orig_part.t[ti]]
    tex = orig_part.materials[orig_part.mat[ti]]['texture']
    cy = tri[:, 1].mean()
    if tex == 'smoothie' and -1.6 <= cy <= 2.9:
        continue
    if tex == 'patio1' and -2.9 <= cy <= -1.2:
        continue
    keep_idx.append(ti)
kept_t = orig_part.t[keep_idx]
kept_mat = orig_part.mat[keep_idx]
trimmed = dff.Part(
    orig_part.v.copy(), kept_t, kept_mat, list(orig_part.materials),
    uv=orig_part.uv.copy() if orig_part.uv is not None else None,
    normal=orig_part.normal.copy() if orig_part.normal is not None else None,
    day=orig_part.day.copy() if orig_part.day is not None else None,
    night=orig_part.night.copy() if orig_part.night is not None else None,
    name=orig_part.name, extension=orig_part.extension, flags=orig_part.flags,
)

solid = B.collision
solid = cut.collision(solid, (X0 - 0.15, Y0 - 0.10, -2.65), (X_DOOR_IN + 0.08, Y1 + 0.10, 0.62), **p.in_building(B))
solid = cut.collision(solid, (X_DOOR_IN - 0.05, DOOR_Y0, -2.55), (X_DOOR_OUT + 0.12, DOOR_Y1, 0.62), **p.in_building(B))
solid = cut.collision(solid, (X_DOOR_IN - 0.05, -1.414, WIN_SILL), (X_WIN_OUT + 0.10, 2.680, 0.62), **p.in_building(B))
p.change_building([trimmed], solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def hang_poster(x, y, z, facing, col, row, w=0.86, h=1.12, name='poster', tilt=0.0):
    """Framed superhero poster flat against the wall. sets.Set facing=270 keeps local -y pointing south (-y);
    facing=90 turns local -y to north (+y)."""
    s = sets.Set(p, name, (x, y, F), facing, 10)
    a = math.radians(tilt)
    c, sn = math.cos(a), math.sin(a)

    def rot(u, v):
        return (u * c - v * sn, u * sn + v * c)

    fw, fh = w / 2 + 0.035, h / 2 + 0.035
    back = [(rot(u, v)[0], -0.015, z - F + rot(u, v)[1]) for u, v in ((-fw, -fh), (fw, -fh), (fw, fh), (-fw, fh))]
    back_r = [(rot(u, v)[0], -0.002, z - F + rot(u, v)[1]) for u, v in ((-fw, fh), (fw, fh), (fw, -fh), (-fw, -fh))]
    front = [(rot(u, v)[0], -0.028, z - F + rot(u, v)[1]) for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    s.mesh.face(back, (0, -1, 0), BLACK_T, (32, 34, 40), 1.0)
    s.mesh.face(back_r, (0, 1, 0), BLACK_T, (32, 34, 40), 1.0)
    s.mesh.face(front, (0, -1, 0), POSTERS_T, uv=poster_uv(col, row), light=1.12)
    s.mesh.make()


def neon_bar(name, p0, p1, colour, radius=0.024, wall_dir=(0, -1, 0)):
    """A glowing 1992 coloured neon tube mounted on dark standoffs with end caps."""
    ns = sets.Set(p, name, (0, 0, 0), 270, 5)
    nm = ns.mesh
    a, b = np.array(p0, float), np.array(p1, float)
    axis = b - a
    L = float(np.linalg.norm(axis))
    u = axis / max(L, 1e-6)
    ref = np.array([0, 0, 1.0]) if abs(u[2]) < 0.9 else np.array([1.0, 0, 0])
    v1 = np.cross(u, ref)
    v1 /= np.linalg.norm(v1)
    v2 = np.cross(u, v1)
    sides = 8
    ring_a = [a + (math.cos(2 * math.pi * k / sides) * v1 + math.sin(2 * math.pi * k / sides) * v2) * radius for k in range(sides)]
    ring_b = [b + (math.cos(2 * math.pi * k / sides) * v1 + math.sin(2 * math.pi * k / sides) * v2) * radius for k in range(sides)]
    for k in range(sides):
        kn = (k + 1) % sides
        ang = 2 * math.pi * (k + 0.5) / sides
        nrm = math.cos(ang) * v1 + math.sin(ang) * v2
        nm.face([tuple(ring_a[k]), tuple(ring_b[k]), tuple(ring_b[kn]), tuple(ring_a[kn])], tuple(nrm), PAINT_T, colour, 1.0, light=2.4)
    w = np.array(wall_dir, float)
    for pt in (a, b):
        nm.rod(tuple(pt), tuple(pt + w * 0.08), 0.012, BLACK_T, (28, 30, 34), sides=6)
        nm.rod(tuple(pt - axis * 0.015), tuple(pt + axis * 0.015), radius * 1.25, BLACK_T, (26, 26, 30), sides=8)
    nm.make()


def long_box_trestle(name, x, y, facing, count=5, seed=0):
    """Wooden sawhorse trestle table holding `count` white cardboard comic long boxes with colourful divider tabs."""
    bw = 0.24
    gap = 0.03
    length = max(1.15, count * (bw + gap) + 0.16)
    s = sets.Set(p, name, (x, y, F), facing, seed)
    tm = s.mesh
    tm.box((-length / 2, -0.68, 0.70), (length / 2, -0.02, 0.74), WOOD_T, (238, 224, 200))
    for sx in (-length / 2 + 0.22, length / 2 - 0.22):
        tm.box((sx - 0.035, -0.62, 0.63), (sx + 0.035, -0.08, 0.70), WOOD_T, (214, 194, 166))
        for ly_top, ly_bot in ((-0.54, -0.64), (-0.16, -0.06)):
            tm.rod((sx, ly_top, 0.66), (sx, ly_bot, 0.0), 0.026, WOOD_T, (206, 184, 152), sides=6)
        tm.box((sx - 0.025, -0.58, 0.22), (sx + 0.025, -0.12, 0.27), WOOD_T, (196, 174, 144))
    TAB_COLS = ((238, 202, 48), (222, 62, 56), (62, 184, 228), (242, 98, 182), (76, 192, 96))
    start_x = -((count * bw + (count - 1) * gap) / 2)
    for i in range(count):
        bx0 = start_x + i * (bw + gap)
        bx1 = bx0 + bw
        tm.box((bx0, -0.65, 0.74), (bx1, -0.05, 1.03), BOX_T, (255, 255, 255), fit=True)
        if i % 2 == 1:
            tm.box((bx0 - 0.008, -0.66, 0.99), (bx1 + 0.008, -0.04, 1.06), BOX_T, (242, 238, 224))
        else:
            tm.box((bx0 + 0.02, -0.62, 1.03), (bx1 - 0.02, -0.08, 1.055), BLACK_T, (226, 220, 204))
            for ty, tc_off in ((-0.52, 0), (-0.34, 2), (-0.16, 4)):
                col = TAB_COLS[(i + tc_off) % len(TAB_COLS)]
                tm.box((bx0 + 0.025, ty, 1.045), (bx1 - 0.025, ty + 0.015, 1.115), PAINT_T, col)
    tm.solid((-length / 2, -0.68, 0.0), (length / 2, 0.0, 1.06))
    s.occupies((-length / 2, -0.68, 0.0), (length / 2, 0.0, 1.16))
    tm.make()


def spinner_rack(name, cx, cy, seed=0):
    """A classic 1992 four-sided rotating wire comic book spinner rack loaded with double-sided comic covers."""
    s = sets.Set(p, name, (cx, cy, F), 270, seed)
    rm = s.mesh
    rm.box((-0.26, -0.025, 0.0), (0.26, 0.025, 0.035), STEEL_T, (176, 182, 190))
    rm.box((-0.025, -0.26, 0.0), (0.025, 0.26, 0.035), STEEL_T, (176, 182, 190))
    rm.rod((0, 0, 0.03), (0, 0, 1.66), 0.022, STEEL_T, (192, 198, 204), sides=8)
    for z in (0.48, 0.80, 1.12, 1.44):
        rm.box((-0.18, -0.18, z), (0.18, 0.18, z + 0.018), STEEL_T, (164, 170, 178))
    rot_a = math.radians((seed * 23) % 45)
    for tier_i, z0 in enumerate((0.50, 0.84, 1.18)):
        for side_i in range(4):
            a = rot_a + side_i * math.pi / 2
            ca, sa = math.cos(a), math.sin(a)
            nx, ny = ca, sa
            tx, ty = -sa, ca
            r_off = 0.195
            cw, ch = 0.11, 0.27
            p_bl = (nx * r_off - tx * cw, ny * r_off - ty * cw, z0)
            p_br = (nx * r_off + tx * cw, ny * r_off + ty * cw, z0)
            p_tr = (nx * (r_off - 0.025) + tx * cw, ny * (r_off - 0.025) + ty * cw, z0 + ch)
            p_tl = (nx * (r_off - 0.025) - tx * cw, ny * (r_off - 0.025) - ty * cw, z0 + ch)
            rm.face([p_bl, p_br, p_tr, p_tl], (nx, ny, 0.08), COVERS_T, uv=cover_uv((tier_i * 2 + side_i + seed) % 6), light=1.08)
            # Back face of each comic card so spinner racks never show single-sided backs from any angle
            rm.face([p_tl, p_tr, p_br, p_bl], (-nx, -ny, -0.08), BLACK_T, (38, 40, 46), 1.0)
    rm.box((-0.14, -0.14, 1.56), (0.14, 0.14, 1.66), BLACK_T, (30, 32, 36))
    rm.box((-0.145, -0.145, 1.60), (0.145, 0.145, 1.63), PAINT_T, (248, 212, 46))
    rm.solid((-0.26, -0.26, 0.0), (0.26, 0.26, 1.66))
    s.occupies((-0.28, -0.28, 0.0), (0.28, 0.28, 1.70))
    rm.make()


def toy_figure(mesh, cx, cy, z, body_col, accent_col, scale=1.0, style=0):
    """A chunky sculpted 1992 toy action figure / robot on a collector stand."""
    s = scale
    mesh.rod((cx, cy, z), (cx, cy, z + 0.015 * s), 0.048 * s, BLACK_T, (32, 34, 40), sides=8)
    mesh.box((cx - 0.030 * s, cy - 0.018 * s, z + 0.015 * s), (cx - 0.004 * s, cy + 0.018 * s, z + 0.105 * s), PAINT_T, body_col)
    mesh.box((cx + 0.004 * s, cy - 0.018 * s, z + 0.015 * s), (cx + 0.030 * s, cy + 0.018 * s, z + 0.105 * s), PAINT_T, body_col)
    mesh.box((cx - 0.042 * s, cy - 0.024 * s, z + 0.105 * s), (cx + 0.042 * s, cy + 0.024 * s, z + 0.195 * s), PAINT_T, accent_col)
    mesh.box((cx - 0.062 * s, cy - 0.016 * s, z + 0.115 * s), (cx - 0.042 * s, cy + 0.016 * s, z + 0.190 * s), PAINT_T, body_col)
    mesh.box((cx + 0.042 * s, cy - 0.016 * s, z + 0.115 * s), (cx + 0.062 * s, cy + 0.016 * s, z + 0.190 * s), PAINT_T, body_col)
    mesh.rod((cx, cy, z + 0.195 * s), (cx, cy, z + 0.245 * s), 0.026 * s, PAINT_T, body_col, sides=8)
    # Alternate helmet visor / shoulder pads / cape for authentic variety
    if style % 3 == 0:
        mesh.box((cx + 0.014 * s, cy - 0.020 * s, z + 0.212 * s), (cx + 0.032 * s, cy + 0.020 * s, z + 0.232 * s), BLACK_T, (38, 42, 48))
    elif style % 3 == 1:
        mesh.box((cx - 0.056 * s, cy - 0.036 * s, z + 0.175 * s), (cx - 0.032 * s, cy + 0.036 * s, z + 0.205 * s), PAINT_T, accent_col)
        mesh.box((cx + 0.032 * s, cy - 0.036 * s, z + 0.175 * s), (cx + 0.056 * s, cy + 0.036 * s, z + 0.205 * s), PAINT_T, accent_col)
    else:
        mesh.box((cx - 0.042 * s, cy - 0.040 * s, z + 0.045 * s), (cx - 0.026 * s, cy + 0.040 * s, z + 0.195 * s), PAINT_T, accent_col)


def model_plane(name, x, y, z, yaw_deg, wing_col, body_col, span=0.88, biplane=False):
    """A retro hanging model airplane with nose cone, tail cone, optional twin wing & propeller bar."""
    s = sets.Set(p, name, (x, y, z), yaw_deg, 9)
    pm = s.mesh
    L = span * 0.85
    # Tapered tail cone + main fuselage + nose cone
    pm.rod((-L * 0.56, 0, 0), (-L * 0.34, 0, 0), 0.016, PAINT_T, body_col, sides=8, end_radius=0.044)
    pm.rod((-L * 0.34, 0, 0), (L * 0.36, 0, 0), 0.044, PAINT_T, body_col, sides=8, end_radius=0.050)
    pm.rod((L * 0.36, 0, 0), (L * 0.54, 0, 0), 0.050, PAINT_T, (42, 46, 54), sides=8, end_radius=0.010)
    # Propeller bar on prop planes
    if biplane or 'stunt' in name or 'bomber' in name:
        pm.box((L * 0.51, -0.010, -0.115), (L * 0.53, 0.010, 0.115), PAINT_T, (44, 46, 52))
    # Main wing (plus upper wing + struts for biplane!)
    pm.box((-0.06, -span / 2, -0.012), (0.11, span / 2, 0.012), PAINT_T, wing_col)
    if biplane:
        pm.box((-0.04, -span / 2, 0.125), (0.13, span / 2, 0.148), PAINT_T, wing_col)
        for sy in (-span * 0.28, span * 0.28):
            pm.rod((0.03, sy, 0.01), (0.03, sy, 0.13), 0.008, BLACK_T, (44, 46, 52), sides=5)
    for sy in (-span * 0.34, span * 0.34):
        pm.box((-0.05, sy - 0.045, -0.016), (0.10, sy + 0.045, 0.016), PAINT_T, (244, 240, 224))
    pm.box((-L * 0.50, -span * 0.20, 0.0), (-L * 0.36, span * 0.20, 0.016), PAINT_T, wing_col)
    pm.box((-L * 0.50, -0.010, 0.01), (-L * 0.36, 0.010, 0.145), PAINT_T, wing_col)
    pm.box((0.02, -0.030, 0.035), (0.16, 0.030, 0.080), PAINT_T, (152, 206, 228))
    wire_top = H - z
    pm.rod((0.02, 0, 0.04), (0.02, 0, wire_top), 0.005, BLACK_T, (44, 44, 48), sides=5)
    pm.rod((-L * 0.30, 0, 0.02), (-L * 0.30, 0, wire_top), 0.005, BLACK_T, (44, 44, 48), sides=5)
    pm.make()


# ---------------------------------------------------------------------------------------------------- checkout counter + glass showcase
CTR_X0, CTR_X1 = -1.12, -0.38
CTR_Y0, CTR_Y1 = -3.00, -0.20
ctr = sets.Set(p, 'checkout counter', (0, 0, 0), 270, 20)
cm = ctr.mesh
cm.box((CTR_X0, CTR_Y0, F), (CTR_X1, CTR_Y1, F + 0.88), BLACK_T, (255, 255, 255))
cm.box((CTR_X1 - 0.02, CTR_Y0 + 0.05, F + 0.14), (CTR_X1 + 0.015, CTR_Y1 - 0.05, F + 0.82), YELLOW_T, (255, 255, 255))
for sy in (-2.12, -1.24):
    cm.box((CTR_X1 + 0.015, sy - 0.025, F + 0.14), (CTR_X1 + 0.028, sy + 0.025, F + 0.82), BLACK_T, (255, 255, 255))
cm.box((CTR_X0 - 0.03, CTR_Y0 - 0.03, F + 0.88), (CTR_X1 + 0.03, CTR_Y1 + 0.03, F + 0.93), BLACK_T, (72, 76, 84))

# Integrated glass display showcase on the NORTH half (y = -1.55 to -0.24)
GC_Y0, GC_Y1 = -1.55, -0.24
cm.box((CTR_X0, GC_Y0, F + 0.93), (CTR_X1, GC_Y0 + 0.035, F + 1.35), BLACK_T, FRAME_BLK)
cm.box((CTR_X0, GC_Y1 - 0.035, F + 0.93), (CTR_X1, GC_Y1, F + 1.35), BLACK_T, FRAME_BLK)
cm.box((CTR_X0, GC_Y0, F + 1.32), (CTR_X1, GC_Y1, F + 1.355), BLACK_T, FRAME_BLK)
cm.box((CTR_X0 + 0.03, GC_Y0 + 0.04, F + 1.12), (CTR_X1 - 0.04, GC_Y1 - 0.04, F + 1.135), STEEL_T, (186, 192, 198))
for i, cy in enumerate((-1.36, -1.06, -0.76, -0.46)):
    toy_figure(cm, (CTR_X0 + CTR_X1) / 2 + 0.04, cy, F + 0.93,
               ((218, 56, 52), (56, 118, 212), (242, 206, 48), (74, 178, 92))[i],
               ((248, 218, 52), (222, 66, 62), (38, 42, 52), (228, 98, 176))[i], scale=0.68, style=i)
for i, cy in enumerate((-1.32, -1.02, -0.72, -0.42)):
    cm.face([(CTR_X1 - 0.14, cy - 0.09, F + 1.14), (CTR_X1 - 0.14, cy + 0.09, F + 1.14),
             (CTR_X1 - 0.18, cy + 0.09, F + 1.30), (CTR_X1 - 0.18, cy - 0.09, F + 1.30)],
            (1, 0, 0), COVERS_T, uv=cover_uv(i), light=1.18)

# Checkout counter clutter (south half): comic bags stack, brass bell, correct "NO READING" placard (col=0, row=1!)
for i in range(4):
    cm.box((-0.92 + i * 0.01, -2.18, F + 0.93 + i * 0.022), (-0.64 + i * 0.01, -1.84, F + 0.95 + i * 0.022),
           BOX_T, (244, 240, 228))
cm.rod((-0.56, -1.72, F + 0.93), (-0.56, -1.72, F + 0.98), 0.045, STEEL_T, (222, 184, 72), sides=10)
cm.box((-0.58, -2.90, F + 0.93), (-0.54, -2.62, F + 1.21), BLACK_T, FRAME_BLK)
cm.face([(-0.535, -2.89, F + 0.94), (-0.535, -2.63, F + 0.94),
         (-0.535, -2.63, F + 1.20), (-0.535, -2.89, F + 1.20)],
        (1, 0, 0), SIGNS_T, uv=sign_uv(0, 1), light=1.12)

cm.solid((CTR_X0 - 0.02, CTR_Y0 - 0.02, F), (CTR_X1 + 0.02, CTR_Y1 + 0.02, F + 1.35))
ctr.occupies((CTR_X0 - 0.02, CTR_Y0 - 0.02, F), (CTR_X1 + 0.02, CTR_Y1 + 0.02, F + 1.36))
cm.make()

cg = sets.Set(p, 'counter glass', (0, 0, 0), 270, 21)
cg.mesh.face([(CTR_X1, GC_Y0 + 0.035, F + 0.93), (CTR_X1, GC_Y1 - 0.035, F + 0.93),
              (CTR_X1, GC_Y1 - 0.035, F + 1.32), (CTR_X1, GC_Y0 + 0.035, F + 1.32)],
             (1, 0, 0), 'a51_glass', (218, 228, 234), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
cg.mesh.make(glass=True)

# Till 2422 (cj_ff_till: keys at +y in model space -> facing=0 rotates +y to -x WEST, facing the clerk!)
prop(2422, -0.78, -2.52, 0, z=F + 0.93, collide=False)
sets.cup(p, (-0.55, -2.30, F + 0.93), 0, (244, 212, 56), mug=True, seed=4)

# ---------------------------------------------------------------------------------------------------- west black accent wall display
bw_s = sets.Set(p, 'backwall mural', (0, 0, 0), 270, 30)
bm = bw_s.mesh
bm.face([(X0 + 0.025, -2.95, F + 1.28), (X0 + 0.025, -0.35, F + 1.28),
         (X0 + 0.025, -0.35, F + 2.58), (X0 + 0.025, -2.95, F + 2.58)],
        (1, 0, 0), BACKWALL_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.15)
# Solid shelf behind the counter (X0+0.50) so boombox sits cleanly with zero wall clipping!
bm.box((X0 + 0.02, -3.05, F + 0.92), (X0 + 0.50, -0.25, F + 0.96), BLACK_T, (52, 56, 62), solid=True)
for i in range(6):
    wy = -2.80 + i * 0.42
    bm.box((X0 + 0.04, wy - 0.14, F + 0.96), (X0 + 0.07, wy + 0.14, F + 1.32), BLACK_T, FRAME_BLK)
    bm.face([(X0 + 0.075, wy - 0.12, F + 0.98), (X0 + 0.075, wy + 0.12, F + 0.98),
             (X0 + 0.075, wy + 0.12, F + 1.30), (X0 + 0.075, wy - 0.12, F + 1.30)],
            (1, 0, 0), COVERS_T, uv=cover_uv(i), light=1.12)
# Shipping boxes stacked neatly in the far south-west corner (leaves full 1.28 m clerk lane!)
bm.box((X0 + 0.06, -3.38, F), (X0 + 0.56, -2.90, F + 0.36), BOX_T, (255, 255, 255), solid=True, fit=True)
bm.box((X0 + 0.08, -3.36, F + 0.36), (X0 + 0.54, -2.92, F + 0.68), BOX_T, (242, 238, 224), solid=True, fit=True)
# Our ONE small comic-shop joke plaque right beside the "RARE #1" wall books (col=1, row=0)
bm.face([(X0 + 0.03, -0.20, F + 1.44), (X0 + 0.03, 0.28, F + 1.44),
         (X0 + 0.03, 0.28, F + 1.92), (X0 + 0.03, -0.20, F + 1.92)],
        (1, 0, 0), SIGNS_T, uv=sign_uv(1, 0), light=1.12)
bm.make()

# Retro 1992 boombox radio centered cleanly on the shelf facing east (+x) into the shop
prop(2103, X0 + 0.30, -0.58, 0, z=F + 0.96, collide=False)
music.add(p, 'radio', (X0 + 0.42, -0.58, F + 1.08), 'Radio X', hours=(10, 20), volume=0.35, reach=12)

# ---------------------------------------------------------------------------------------------------- tall glass toy-figure cabinet
TC_X0, TC_X1 = X0 + 0.02, X0 + 0.54
TC_Y0, TC_Y1 = 0.80, 2.50
tc = sets.Set(p, 'toy display case', (0, 0, 0), 270, 32)
tm = tc.mesh
tm.box((TC_X0, TC_Y0, F), (TC_X1, TC_Y1, F + 0.42), BLACK_T, (42, 46, 52))
tm.box((TC_X0, TC_Y0, F + 0.42), (TC_X0 + 0.04, TC_Y1, F + 2.08), PAINT_T, (238, 228, 194), light=1.22)
tm.box((TC_X0, TC_Y0, F + 2.00), (TC_X1, TC_Y1, F + 2.14), BLACK_T, FRAME_BLK)
for cx, cy in ((TC_X0, TC_Y0), (TC_X0, TC_Y1 - 0.04), (TC_X1 - 0.04, TC_Y0), (TC_X1 - 0.04, TC_Y1 - 0.04)):
    tm.box((cx, cy, F + 0.42), (cx + 0.04, cy + 0.04, F + 2.00), BLACK_T, FRAME_BLK)
FIG_COLS = [
    ((224, 52, 48), (248, 212, 48)),
    ((46, 118, 214), (218, 66, 62)),
    ((58, 178, 86), (246, 224, 56)),
    ((202, 74, 178), (74, 234, 242)),
    ((242, 148, 42), (48, 52, 62)),
]
for sh_i, sz in enumerate((F + 0.86, F + 1.28, F + 1.66)):
    tm.box((TC_X0 + 0.04, TC_Y0 + 0.04, sz), (TC_X1 - 0.04, TC_Y1 - 0.04, sz + 0.018), STEEL_T, (206, 214, 220))
    for fi in range(5):
        fy = TC_Y0 + 0.22 + fi * 0.31
        bc, ac = FIG_COLS[(fi + sh_i * 2) % len(FIG_COLS)]
        toy_figure(tm, (TC_X0 + TC_X1) / 2 + 0.04, fy, sz + 0.018, bc, ac,
                   scale=1.05 if sh_i != 1 else 0.92, style=fi + sh_i)
for bi, (by, col) in enumerate(((1.06, (214, 58, 52)), (1.52, (58, 128, 206)), (2.00, (242, 198, 48)))):
    tm.box((TC_X0 + 0.14, by - 0.14, F + 0.42), (TC_X1 - 0.08, by + 0.14, F + 0.72), PAINT_T, col)
    tm.box((TC_X1 - 0.085, by - 0.10, F + 0.48), (TC_X1 - 0.075, by + 0.10, F + 0.66), PAINT_T, (244, 240, 224))
tm.solid((TC_X0, TC_Y0, F), (TC_X1, TC_Y1, F + 2.14))
tc.occupies((TC_X0, TC_Y0, F), (TC_X1, TC_Y1, F + 2.15))
tm.make()

tcg = sets.Set(p, 'toy case glass', (0, 0, 0), 270, 33)
tcg.mesh.face([(TC_X1, TC_Y0 + 0.04, F + 0.42), (TC_X1, TC_Y1 - 0.04, F + 0.42),
               (TC_X1, TC_Y1 - 0.04, F + 2.00), (TC_X1, TC_Y0 + 0.04, F + 2.00)],
              (1, 0, 0), 'a51_glass', (220, 232, 238), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
tcg.mesh.make(glass=True)

# ---------------------------------------------------------------------------------------------------- tabletop games table + 4 folding chairs
GT_X, GT_Y = 1.65, 1.60
gt = sets.Set(p, 'games table', (GT_X, GT_Y, F), 270, 40)
gm = gt.mesh
gm.box((-0.78, -0.47, 0.70), (0.78, 0.47, 0.745), WOOD_T, (216, 186, 144))
gm.box((-0.79, -0.48, 0.68), (0.79, 0.48, 0.705), BLACK_T, (42, 44, 50))
for lx in (-0.68, 0.68):
    for ly in (-0.37, 0.37):
        gm.rod((lx, ly, 0.0), (lx, ly, 0.68), 0.022, STEEL_T, (56, 58, 64), sides=6)
gm.face([(-0.44, -0.34, 0.748), (0.44, -0.34, 0.748), (0.44, 0.34, 0.748), (-0.44, 0.34, 0.748)],
        (0, 0, 1), SIGNS_T, uv=sign_uv(1, 1), light=1.08)
gm.box((-0.66, -0.26, 0.745), (-0.635, 0.26, 0.96), PAINT_T, (198, 52, 48))
for tx, ty, col in ((-0.12, 0.08, (62, 168, 224)), (0.04, -0.06, (218, 56, 52)), (0.14, 0.12, (242, 206, 48)), (-0.06, -0.14, (74, 186, 92))):
    gm.rod((tx, ty, 0.748), (tx, ty, 0.785), 0.018, PAINT_T, col, sides=6)
for sx, sy in ((-0.50, 0.34), (0.50, -0.34), (0.52, 0.26)):
    gm.box((sx - 0.11, sy - 0.08, 0.746), (sx + 0.11, sy + 0.08, 0.750), PAINT_T, (246, 242, 232))
gm.rod((0.62, 0.14, 0.745), (0.62, 0.14, 0.865), 0.033, PAINT_T, (64, 168, 72), sides=8)
gm.rod((-0.56, -0.34, 0.745), (-0.56, -0.34, 0.865), 0.033, PAINT_T, (214, 52, 48), sides=8)
gm.solid((-0.78, -0.47, 0.0), (0.78, 0.47, 0.745))
gt.occupies((-0.78, -0.47, 0.0), (0.78, 0.47, 0.98))
gm.make()

# 4 folding chairs (1810 cj_foldchair: front is -y! facing=270 keeps -y south, facing=90 turns -y north!)
prop(1810, GT_X - 0.38, GT_Y + 0.84, 270)   # north-west chair facing south toward table
prop(1810, GT_X + 0.38, GT_Y + 0.84, 270)   # north-east chair facing south toward table
prop(1810, GT_X - 0.38, GT_Y - 0.84, 90)    # south-west chair facing north toward table
prop(1810, GT_X + 0.38, GT_Y - 0.84, 90)    # south-east chair facing north toward table

# ---------------------------------------------------------------------------------------------------- long boxes on trestles
long_box_trestle('south trestle 1', 1.45, Y0, 90, count=5, seed=50)
long_box_trestle('south trestle 2', 3.15, Y0, 90, count=5, seed=51)
long_box_trestle('island trestle', 1.75, -0.74, 270, count=6, seed=52)
long_box_trestle('north trestle 1', 3.85, Y1, 270, count=5, seed=53)
long_box_trestle('north trestle 2', 5.28, Y1, 270, count=3, seed=54)

# ---------------------------------------------------------------------------------------------------- 3 wire spinner racks
spinner_rack('spinner 1', 4.65, 1.38, seed=60)
spinner_rack('spinner 2', 5.25, 0.05, seed=61)
spinner_rack('spinner 3', 4.05, -0.82, seed=62)

# ---------------------------------------------------------------------------------------------------- superhero posters
# North yellow wall (facing south -y -> facing=270!); all 4 unique superheroes (col, row in 2x2 atlas)
hang_poster(-0.95, Y1 - 0.005, F + 1.62, 270, 0, 0, name='poster_voltage_n')
hang_poster(0.18, Y1 - 0.005, F + 1.62, 270, 1, 0, name='poster_hawk_n')
hang_poster(3.65, Y1 - 0.005, F + 1.76, 270, 0, 1, name='poster_shadow_n', tilt=-1.8)
hang_poster(5.05, Y1 - 0.005, F + 1.76, 270, 1, 1, name='poster_ape_n', tilt=1.4)
# South yellow wall (facing north +y -> facing=90!)
hang_poster(0.25, Y0 + 0.005, F + 1.66, 90, 1, 1, name='poster_ape_s')
hang_poster(1.85, Y0 + 0.005, F + 1.74, 90, 0, 0, name='poster_voltage_s', tilt=1.2)
hang_poster(3.45, Y0 + 0.005, F + 1.74, 90, 0, 1, name='poster_shadow_s')
hang_poster(4.85, Y0 + 0.005, F + 1.62, 90, 1, 0, name='poster_hawk_s')

# ---------------------------------------------------------------------------------------------------- glowing neon tubes & lamps
neon_bar('neon cyan window', (X_WIN_IN - 0.16, 0.58, F + 2.38), (X_WIN_IN - 0.16, 2.40, F + 2.38), NEON_CYAN, radius=0.026, wall_dir=(0, 0, 1))
neon_bar('neon magenta north', (0.65, Y1 - 0.10, F + 2.36), (3.05, Y1 - 0.10, F + 2.36), NEON_MAG, radius=0.025, wall_dir=(0, 1, 0))
neon_bar('neon yellow back', (X0 + 0.11, -2.75, F + 2.44), (X0 + 0.11, -0.55, F + 2.44), NEON_YEL, radius=0.025, wall_dir=(-1, 0, 0))
neon_bar('neon magenta south', (1.20, Y0 + 0.10, F + 2.38), (3.40, Y0 + 0.10, F + 2.38), NEON_MAG, radius=0.024, wall_dir=(0, -1, 0))

sets.ceiling_lamps(p, (1.60, 0.0, F), 270, H - F, rows=2, columns=2, spacing=(3.6, 3.0), style='tube', colour=(248, 250, 255))

# ---------------------------------------------------------------------------------------------------- 5 hanging model planes
model_plane('plane red biplane', 3.00, -1.85, H - 0.58, 25, (214, 48, 44), (244, 240, 224), span=0.84, biplane=True)
model_plane('plane silver jet', 4.65, 0.72, H - 0.52, -35, (194, 200, 212), (222, 62, 54), span=0.92)
model_plane('plane yellow stunt', 0.85, -0.10, H - 0.60, 140, (244, 208, 48), (44, 48, 56), span=0.80)
model_plane('plane teal rocket', 2.05, 1.55, H - 0.54, 70, (58, 194, 204), (238, 232, 214), span=0.86)
model_plane('plane olive bomber', 1.15, -2.55, H - 0.62, -160, (92, 112, 74), (112, 128, 86), span=0.96)

# ---------------------------------------------------------------------------------------------------- doormat & small props
mats = sets.Set(p, 'doormat', (0, 0, 0), 270, 70)
mats.mesh.face([(5.02, DOOR_C - 0.48, F + 0.006), (5.92, DOOR_C - 0.48, F + 0.006),
                (5.92, DOOR_C + 0.48, F + 0.006), (5.02, DOOR_C + 0.48, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

prop(2253, -2.02, 2.98, 270)
prop(1355, 5.45, -3.10, 0)

# ---------------------------------------------------------------------------------------------------- people (4 max locals!)
CLERK = (-1.62, -2.28)
PAY = (0.18, -2.20)
NODES = [
    (8.60, -2.09, sidewalk_z(-2.09)),     # 1 outside on sloped sidewalk
    (5.20, -2.09, F),                     # 2 just inside door
    (3.75, -2.09, F),                     # 3 main boulevard east
    (1.75, -2.09, F),                     # 4 main boulevard center
    (0.18, -2.20, F),                     # 5 checkout counter spot
    (0.18, 0.25, F),                      # 6 walkway west of island boxes (clear of trestle!)
    (3.45, 0.25, F),                      # 7 spinner rack 3 / bay area
    (4.05, 2.05, F),                      # 8 north spinner / window spot
    (0.18, 1.65, F),                      # 9 glass toy case viewing spot
]
LINKS = '1-2,2-3,3-4,4-5,5-6,3-7,7-8,6-9,6-7'
# Exits down the straight east sidewalk (17 m < 20 s, completely blocked from sight from every node inside!)
EXITS = [(9.00, -19.20, sidewalk_z(-19.20)), (10.60, -19.20, sidewalk_z(-19.20))]
SPOTS = [(5, 90), (7, 0), (8, 0), (9, 90)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y, z=F):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X_WIN_IN, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.ComicsLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.ComicsLS]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=101, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(2.0, -0.2), *local(*CLERK, F + 1.0), turn(270), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))

# Seated gamer on south-west folding chair (1810 at GT_Y-0.84 facing north -> heading 0 looks north +y!)
CROWD = [
    (170, (GT_X - 0.38, GT_Y - 0.84 + 0.42), 0, 'PED, SEAT_idle'),
]
p.ini += '\n[Crowd.ComicsLS]\nRadius=45\nCenter=%s\n' % node(2.0, -0.2) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(10.0, -2.09, sidewalk_z(-2.09) + 0.5)
p.opening((X_DOOR_IN, DOOR_Y0, F), (X_DOOR_OUT, DOOR_Y1, DOOR_TOP), axis=0)
p.opening((X_DOOR_IN, DOOR_Y0, DOOR_TOP + 0.055), (X_DOOR_OUT, DOOR_Y1, WIN_HEAD), axis=0)
p.opening((X_DOOR_IN, -1.414, WIN_SILL), (X_WIN_OUT, 2.680, WIN_HEAD), axis=0)
p.opening((0.0, -0.02, WIN_SILL), (ANG_LEN, 0.22, WIN_HEAD), axis=1, degrees=ANG_DEG, around=(ANG_P0[0], ANG_P0[1], 0))

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (5.15, DOOR_C),
    'checkout counter': PAY,
    'behind counter': CLERK,
    'toy figure case': (-1.15, 1.65),
    'games table': (1.65, 0.15),
    'south long boxes': (2.25, -2.10),
    'island long boxes': (1.75, -0.15),
    'north long boxes': (4.20, 2.15),
    'spinner racks': (3.75, 0.15),
}.items()}

EYES = [local(*q) for q in (
    (5.15, DOOR_C, F + 1.65), (3.55, -2.09, F + 1.65), (1.75, -2.09, F + 1.65), (0.18, -2.09, F + 1.65),
    (-1.60, -1.80, F + 1.65), (-0.80, 1.65, F + 1.65), (1.65, 0.0, F + 1.65), (3.55, 0.20, F + 1.65),
    (4.20, 2.05, F + 1.65), (5.55, 1.20, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((20.5, -1.5, -0.2), (6.5, 0.0, -0.3), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((2.2, 0.0, 13.5), (2.2, 0.02, F), (1280, 800), 50, cut=B.position[2] + H - 0.18)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((5.35, -2.20, F + 1.68), (-1.20, -0.35, F + 1.28), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-0.45, 2.75, F + 1.72), (3.60, -1.35, F + 1.15), (1280, 800), 82)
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
