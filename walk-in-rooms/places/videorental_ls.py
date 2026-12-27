"""Starlight Video Rental in Los Santos: north bays of lastripx1_las (1932, -2123).

A 1992 neighborhood video rental shop with thick dark blue flecked carpet, a matte black painted ceiling studded with
small recessed spotlights, twin pink-and-cyan neon stripes wrapping the dark indigo walls, tall double-sided cassette
aisles and wall racks packed with invented 1992 VHS titles, a laminate checkout counter with till and rewinder stack,
a 24-hour wall returns slot with drop bin, a retro countertop popcorn machine, a Sprunk vending machine, a preview
CRT TV/VCR kiosk that plays nighttime movie stills via kit/film.py, a viewing sofa, and six life-size illustrated
film posters.

Both the east glass storefront entrance (swapped gen_doorext11 -> 'shop') and the north painted emergency exit door
('push') are real and swing both ways.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import film
import scene
import sets
import txd
from place import Place

p = Place('VideoRentalLS', 'lastripx1_las', (1932, -2123), 102020, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of lastripx1_las (axis-aligned with world axes):
# Main outer box: x = -5.133 .. 7.234, y = -11.477 .. 11.164, z = -3.250 .. 0.688
# Checkered exterior sidewalk sits at z = -3.250.
F, H = -3.20, 0.30              # floor 5 cm above sidewalk (-3.250); 3.50 m ceiling under roof (0.688)
X0, X1 = -4.93, 7.03            # inner faces of west and east walls (11.96 m wide)
Y0, Y1 = 0.50, 10.96            # south partition wall to north outer wall (10.46 m deep)

# East glass entrance (gen_doorext11 at x=7.086..7.320, y=6.648..8.148, z=-3.266..-0.846 after swap to 'shop' 1.50x2.42)
# Leave 3 cm overlap on left, right, and top so the door overlaps its frame cleanly.
DOOR_E_Y0, DOOR_E_Y1, DOOR_E_TOP = 6.678, 8.118, -0.875
DOOR_E_C = (DOOR_E_Y0 + DOOR_E_Y1) / 2

# North painted emergency exit (lasnude7 at x=-4.109..-3.117, y=11.164, z=-3.250..-1.242)
# push door is 0.95 m wide x 2.10 m tall (hinge at x=-4.089, z=F=-3.20 -> x=-4.089..-3.139, top=-1.10)
DOOR_N_RAW0, DOOR_N_RAW1, DOOR_N_RAW_TOP = -4.109, -3.117, -1.07
DOOR_N_X0, DOOR_N_X1, DOOR_N_TOP = -4.060, -3.168, F + 2.070
DOOR_N_C = (DOOR_N_X0 + DOOR_N_X1) / 2

# ---------------------------------------------------------------------------------------------------- colors & fonts
NEON_PINK = (255, 62, 174)
NEON_CYAN = (46, 232, 245)
NEON_AMBER = (255, 196, 68)
WALL_COL = (40, 44, 68)
TRIM_DARK = (20, 22, 34)
RACK_DARK = (28, 30, 42)
COUNTER_COL = (36, 40, 58)
TOP_COL = (56, 60, 74)
BRASS = (212, 172, 74)
RED_POP = (182, 34, 42)
CREAM = (242, 236, 218)
STEEL = sets.STEEL
DARK = sets.DARK


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# ---------------------------------------------------------------------------------------------------- textures
# 1. Thick dark blue flecked carpet (authentic 1992 video store carpet, not plain, not checked)
rng = np.random.RandomState(92)
carb = np.zeros((128, 128, 3), dtype=float)
carb[:, :] = (24, 38, 76)
carb += rng.normal(0, 7.5, (128, 128, 3)) * np.array([0.8, 0.9, 1.3])
# Subtle woven carpet speckles (cyan, royal blue, tiny magenta flecks)
for _ in range(180):
    sy, sx = rng.randint(0, 128), rng.randint(0, 128)
    col = [(42, 92, 146), (34, 124, 152), (118, 46, 98), (16, 24, 52)][rng.randint(0, 4)]
    sz = rng.randint(1, 3)
    carb[sy:sy + sz, sx:sx + sz] = col
CARPET_T = p.texture('vr_carpet', Image.fromarray(np.clip(carb, 0, 255).astype(np.uint8)), plain=True)

# 2. Matte black painted ceiling with faint roller texture
ceil_arr = np.random.RandomState(93).normal(26, 3.0, (64, 64, 3))
ceil_arr[:, :, 2] += 5
CEIL_T = p.texture('vr_ceiling', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)

# 3. Matte dark indigo-slate drywall paint
wall_arr = np.random.RandomState(94).normal(0, 3.0, (64, 64, 1)).repeat(3, 2) + np.array([44, 48, 74])
WALL_T = p.texture('vr_wall', Image.fromarray(np.clip(wall_arr, 0, 255).astype(np.uint8)), plain=True)

# 4. Brushed dark laminate texture for counter & racks + pure white texture for bright tinted neons/popcorn/brass
lam_arr = np.zeros((64, 64, 3), dtype=float) + np.array([42, 46, 62])
lam_arr += np.random.RandomState(95).normal(0, 3.0, (64, 1, 1))
lam_arr += np.random.RandomState(96).normal(0, 1.5, (64, 64, 1))
LAM_T = p.texture('vr_lam', Image.fromarray(np.clip(lam_arr, 0, 255).astype(np.uint8)), plain=True)
WHITE_T = p.texture('vr_white', Image.new('RGB', (16, 16), (255, 255, 255)), plain=True)
# Popcorn kernel texture so the mound inside the machine looks fluffy and buttered instead of smooth yellow cubes
pc_rng = np.random.RandomState(97)
pc_arr = np.zeros((64, 64, 3), dtype=float) + np.array([236, 192, 74])
for _ in range(180):
    py, px = pc_rng.randint(1, 63), pc_rng.randint(1, 63)
    kcol = [(255, 240, 178), (248, 214, 102), (218, 160, 48), (255, 232, 146)][pc_rng.randint(0, 4)]
    r_k = pc_rng.randint(1, 3)
    pc_arr[max(0, py - r_k):min(64, py + r_k), max(0, px - r_k):min(64, px + r_k)] = kcol
POPCORN_T = p.texture('vr_popcorn', Image.fromarray(np.clip(pc_arr, 0, 255).astype(np.uint8)), plain=True)

# 5. Ribbed dark blue entrance mat
mat_img = Image.new('RGB', (64, 64), (20, 24, 38))
dm = ImageDraw.Draw(mat_img)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(32, 38, 56))
MAT_T = p.texture('vr_mat', mat_img, plain=True)


# 6. Dense 1992 VHS cassette rack textures (invented film titles & bright varied slipcase covers/spines!)
def make_vhs_sheet(name, seed, titles):
    r = np.random.RandomState(seed)
    img = Image.new('RGB', (512, 512), (20, 22, 32))
    d = ImageDraw.Draw(img)
    palette = [
        (198, 42, 62), (38, 96, 178), (224, 148, 36), (48, 152, 118),
        (132, 54, 162), (218, 86, 38), (34, 162, 198), (74, 66, 138),
        (172, 48, 108), (214, 186, 52), (56, 78, 112), (146, 62, 46),
    ]
    rows = 4
    row_h = 512 // rows
    t_idx = 0
    for row in range(rows):
        y0 = row * row_h
        # Shelf plank + recessed dark back
        d.rectangle((0, y0, 511, y0 + row_h - 14), fill=(18, 20, 30))
        d.rectangle((0, y0 + row_h - 14, 511, y0 + row_h - 1), fill=(52, 56, 74))
        d.line((0, y0 + row_h - 14, 511, y0 + row_h - 14), fill=(88, 96, 122), width=2)
        x = 6
        while x < 498:
            # Mix of front-facing slipcases (wide) and spine-out stacks (narrow)
            is_front = (r.rand() < 0.62) and (x + 56 < 508)
            if is_front:
                bw = 54
                bh = row_h - 24 + r.randint(-6, 4)
                top = y0 + row_h - 14 - bh
                bg = palette[r.randint(0, len(palette))]
                accent = palette[r.randint(0, len(palette))]
                # Bright slipcase box with art band and invented title
                d.rectangle((x, top, x + bw, y0 + row_h - 15), fill=bg, outline=(18, 18, 24), width=2)
                d.rectangle((x + 3, top + 20, x + bw - 3, top + bh - 22), fill=accent)
                # Stylized graphic motif inside cover art
                kind = r.randint(0, 3)
                if kind == 0:
                    d.ellipse((x + 12, top + 28, x + bw - 12, top + 58), fill=(244, 212, 92))
                elif kind == 1:
                    d.polygon([(x + 8, top + bh - 26), (x + 26, top + 30), (x + bw - 8, top + bh - 26)], fill=(238, 232, 224))
                else:
                    d.line((x + 6, top + 48, x + bw - 6, top + 36), fill=(250, 245, 220), width=4)
                d.rectangle((x + 2, top + 2, x + bw - 2, top + 18), fill=(18, 20, 28))
                title = titles[t_idx % len(titles)]
                t_idx += 1
                d.text((x + bw / 2, top + 10), title[:8], font=font(8), fill=(244, 238, 220), anchor='mm')
                d.text((x + bw / 2, y0 + row_h - 23), 'VHS', font=font(7), fill=(224, 228, 236), anchor='mm')
                x += bw + 4
            else:
                # 3 spine-out cassettes side by side
                for _ in range(3):
                    if x + 13 > 508:
                        break
                    bw = 12
                    bh = row_h - 24 + r.randint(-5, 3)
                    top = y0 + row_h - 14 - bh
                    bg = palette[r.randint(0, len(palette))]
                    d.rectangle((x, top, x + bw, y0 + row_h - 15), fill=bg, outline=(16, 16, 22), width=1)
                    d.rectangle((x + 2, top + 6, x + bw - 2, top + 14), fill=(242, 238, 222))
                    d.rectangle((x + 3, top + 24, x + bw - 3, y0 + row_h - 28), fill=(28, 28, 36))
                    x += bw + 2
                x += 3
    return p.texture(name, img, plain=True)


VHS_ACTION = make_vhs_sheet('vr_vhs_1', 101, [
    'VIPER 9', 'HEATWAVE', 'IRON RUN', 'DEADLINE', 'COBRA 2', 'TURBO', 'NIGHTCOP', 'OUTLAW',
    'THUNDER', 'JETFIRE', 'CROSSOUT', 'STEELMAN', 'RED LINE', 'SKYHAWK', 'GRIT', 'OVERKILL',
])
VHS_SCIFI = make_vhs_sheet('vr_vhs_2', 202, [
    'STARDRIF', 'ORBIT 4', 'SOLARIS', 'CYBER 92', 'PHANTOM', 'MOONBASE', 'COMET X', 'QUANTUM',
    'NEBULA', 'WARP ONE', 'DRIFTER', 'ASTRO', 'PULSAR', 'VECTOR', 'ECLIPSE', 'HORIZON',
])
VHS_MIX = make_vhs_sheet('vr_vhs_3', 303, [
    'CAMP 13', 'FOG BAY', 'SUNSET', 'DUSTBOWL', 'CANYON', 'RALLY 92', 'ROADTRIP', 'SLAPSHOT',
    'GHOSTLY', 'HOWLER', 'CREEPER', 'HIGHWAY', 'PISTOL', 'DRIFT', 'BIG TOP', 'HOME RUN',
])


# 7. Crisp sign helper
def make_sign(name, size, bg, lines, border=None, face='arialbd'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=max(3, h // 22))
    for y, text, tall, col in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, img)


make_sign('vr_ext_sign', (512, 128), (22, 24, 42), [
    (0.38, 'STARLIGHT VIDEO', .34, NEON_CYAN),
    (0.76, 'RENTALS  •  VHS  •  POPCORN', .18, NEON_PINK),
], border=NEON_PINK)
make_sign('vr_open', (256, 128), (18, 20, 32), [(0.5, 'OPEN', .56, NEON_PINK)], border=NEON_CYAN)
make_sign('vr_g_new', (512, 128), (26, 20, 44), [(0.5, 'NEW RELEASES', .52, NEON_PINK)], border=NEON_CYAN)
make_sign('vr_g_act', (512, 128), (22, 28, 48), [(0.5, 'ACTION & SCI-FI', .50, NEON_CYAN)], border=NEON_AMBER)
make_sign('vr_g_hor', (512, 128), (34, 18, 28), [(0.5, 'HORROR & THRILLER', .48, (255, 112, 92))], border=NEON_PINK)
make_sign('vr_g_fam', (512, 128), (20, 32, 54), [(0.5, 'COMEDY • WESTERNS • FAMILY', .38, NEON_AMBER)], border=NEON_CYAN)
make_sign('vr_drop_sign', (256, 128), (22, 24, 42), [
    (0.32, '24-HR RETURNS', .26, NEON_CYAN),
    (0.68, 'SLIDE TAPES IN', .22, NEON_PINK),
], border=NEON_CYAN)
make_sign('vr_pop_sign', (256, 128), RED_POP, [(0.5, 'FRESH POPCORN', .36, NEON_AMBER)], border=CREAM)
make_sign('vr_dave', (256, 256), (248, 232, 126), [
    (0.24, 'PLEASE REWIND!', .16, (32, 26, 22)),
    (0.50, '50c fee per tape.', .13, (152, 34, 34)),
    (0.76, '(We mean you, Dave.)', .12, (40, 38, 34)),
], border=(186, 168, 72))
make_sign('vr_hours', (256, 256), (22, 26, 44), [
    (0.18, 'STARLIGHT VIDEO', .12, NEON_CYAN),
    (0.36, 'OPEN DAILY', .14, NEON_PINK),
    (0.54, '10 AM - 11 PM', .13, CREAM),
    (0.72, 'Fri & Sat till Midnight', .09, NEON_AMBER),
    (0.87, 'Member Card Required', .08, (186, 198, 224)),
], border=NEON_PINK)


# 8. Six crisp life-size illustrated 1992 film posters (100% invented titles, zero real brands/people, nothing sexual!)
def poster(name, title, subtitle, tagline, art_kind, bg_top, bg_bot, accent1, accent2):
    w, h = 384, 576
    arr = np.zeros((h, w, 3), dtype=float)
    t = np.linspace(0, 1, h)[:, None, None]
    arr = np.broadcast_to(np.array(bg_top) * (1 - t) + np.array(bg_bot) * t, (h, w, 3)).copy()
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # Crisp retro illustration per poster
    if art_kind == 'scifi':
        # Starfield, giant ringed planet, sleek rocket silhouette
        r = np.random.RandomState(11)
        for _ in range(95):
            sx, sy = r.randint(10, w - 10), r.randint(10, 380)
            sz = r.randint(1, 3)
            d.ellipse((sx, sy, sx + sz, sy + sz), fill=(244, 248, 255))
        d.ellipse((78, 128, 306, 356), fill=accent1, outline=(255, 224, 180), width=4)
        d.arc((18, 200, 366, 290), start=0, end=360, fill=accent2, width=10)
        d.polygon([(192, 130), (164, 300), (192, 274), (220, 300)], fill=(238, 244, 255))
        d.polygon([(178, 286), (192, 388), (206, 286)], fill=(255, 196, 68))
        for y in range(400, 468, 14):
            d.line((0, y, w, y), fill=accent2, width=2)
    elif art_kind == 'desert':
        # Giant desert sun, red mesas, highway perspective lines
        d.ellipse((96, 120, 288, 312), fill=accent1)
        for sy in range(195, 312, 16):
            d.rectangle((92, sy, 292, sy + 5), fill=bg_bot)
        d.polygon([(0, 320), (68, 245), (146, 245), (174, 320)], fill=(48, 20, 26))
        d.polygon([(220, 320), (252, 232), (336, 232), (384, 320)], fill=(48, 20, 26))
        d.polygon([(0, 320), (w, 320), (w, 465), (0, 465)], fill=(32, 16, 24))
        d.polygon([(176, 320), (208, 320), (318, 465), (66, 465)], fill=(54, 46, 56))
        for k in range(5):
            yy = 330 + k * 28
            d.rectangle((189, yy, 195, yy + 14), fill=accent2)
    elif art_kind == 'city':
        # Neon city skyline & diagonal laser beam
        d.ellipse((110, 96, 274, 260), fill=(255, 62, 164))
        bldgs = [(0, 250, 58), (58, 196, 108), (108, 265, 162), (162, 142, 224),
                 (224, 222, 284), (284, 178, 336), (336, 244, 384)]
        for bx0, by0, bx1 in bldgs:
            d.rectangle((bx0, by0, bx1, 465), fill=(18, 18, 34), outline=accent2, width=2)
            for wy in range(by0 + 18, 420, 22):
                for wx in range(bx0 + 10, bx1 - 12, 16):
                    if (wx + wy) % 3:
                        d.rectangle((wx, wy, wx + 8, wy + 10), fill=accent1 if (wx * wy) % 2 else accent2)
        d.line((0, 410, 384, 180), fill=(255, 228, 92), width=4)
    elif art_kind == 'reef':
        # Deep ocean waves, lighthouse beam, moon
        d.ellipse((238, 108, 318, 188), fill=(214, 244, 255))
        d.polygon([(112, 348), (130, 170), (156, 170), (174, 348)], fill=(238, 236, 228))
        d.rectangle((124, 152, 162, 170), fill=(255, 228, 118))
        d.polygon([(162, 160), (384, 92), (384, 238)], fill=(120, 242, 248))
        d.rectangle((0, 338, w, 465), fill=(14, 48, 76))
        for wy in range(348, 458, 20):
            d.line((0, wy, w, wy + 4), fill=accent2, width=3)
    elif art_kind == 'highway':
        # Rain-slick night highway, twin tail lights
        for s in range(0, w, 26):
            d.line((s, 0, s - 45, 420), fill=(68, 86, 128), width=1)
        d.polygon([(0, 290), (w, 290), (w, 465), (0, 465)], fill=(20, 24, 36))
        d.polygon([(166, 290), (218, 290), (350, 465), (34, 465)], fill=(38, 42, 54))
        d.ellipse((116, 376, 168, 404), fill=accent1)
        d.ellipse((216, 376, 268, 404), fill=accent1)
        d.rectangle((112, 356, 272, 386), fill=(24, 28, 40), outline=accent2, width=2)
    else:
        # Giant retro steel ridge / sci-fi horizon
        d.ellipse((84, 108, 300, 324), fill=accent1)
        d.polygon([(0, 390), (92, 210), (192, 340), (288, 188), (384, 390)], fill=(28, 30, 42))
        d.line((0, 390, w, 390), fill=accent2, width=5)
        for gx in range(-80, 480, 44):
            d.line((192, 390, gx, 470), fill=accent2, width=2)
    # Framing & title bars
    d.rectangle((0, 0, w - 1, 92), fill=(16, 18, 28))
    d.rectangle((0, 462, w - 1, h - 1), fill=(16, 18, 28))
    d.rectangle((8, 8, w - 9, h - 9), outline=accent2, width=5)
    d.text((w / 2, 34), subtitle, font=font(18), fill=accent2, anchor='mm')
    ts = 48
    while ts > 16 and d.textlength(title, font=font(ts, 'impact')) > w - 34:
        ts -= 2
    d.text((w / 2, 70), title, font=font(ts, 'impact'), fill=CREAM, anchor='mm')
    d.text((w / 2, 502), tagline, font=font(17), fill=accent1, anchor='mm')
    d.text((w / 2, 540), 'NOW ON VHS  •  RENT TONIGHT', font=font(15), fill=(198, 206, 224), anchor='mm')
    return p.texture(name, img.resize((256, 512), Image.Resampling.LANCZOS))


POSTERS = [
    poster('vr_p_star', 'STARDRIFT 9', 'BEYOND THE OUTER RING', 'ONE SHIP. NO RETURN.', 'scifi',
           (14, 16, 46), (52, 22, 82), (82, 162, 232), NEON_CYAN),
    poster('vr_p_des', 'DESERT THUNDER', 'SPEED HAS NO MERCY', 'TWO THOUSAND MILES OF DUST', 'desert',
           (42, 18, 34), (196, 78, 42), NEON_AMBER, (255, 118, 66)),
    poster('vr_p_neon', 'NEON TIGER', 'DOWNTOWN 1992', 'THE CITY NEVER SLEEPS', 'city',
           (22, 14, 52), (96, 28, 92), NEON_AMBER, NEON_CYAN),
    poster('vr_p_reef', 'PHANTOM REEF', 'DONT LOOK BELOW', 'SOMETHING WAITS BY THE LIGHT', 'reef',
           (12, 26, 48), (22, 72, 92), (168, 240, 248), (74, 212, 228)),
    poster('vr_p_hwy', 'MIDNIGHT HWY', 'AFTER THE RAIN', 'NO EXIT BEFORE DAWN', 'highway',
           (18, 20, 42), (46, 36, 74), (255, 62, 78), NEON_CYAN),
    poster('vr_p_iron', 'IRON CANYON', 'HEAVY METAL FRONTIER', 'HOLD THE LAST RIDGE', 'horizon',
           (36, 20, 28), (118, 52, 36), (242, 152, 58), NEON_AMBER),
]

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, WALL_T, (255, 255, 255), 1.4)
            z = max(z, g1)
    # Dark baseboard, slim ceiling cove, and twin glowing neon stripes around every wall!
    bands = (
        (F, F + 0.12, TRIM_DARK, 0.025, 1.0, LAM_T),
        (H - 0.10, H, TRIM_DARK, 0.025, 1.0, LAM_T),
        (F + 2.48, F + 2.54, NEON_PINK, 0.032, 1.9, WHITE_T),
        (F + 2.66, F + 2.72, NEON_CYAN, 0.032, 1.9, WHITE_T),
    )
    for z0, z1, col, thick, light, btex in bands:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, btex, col, light=light)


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


# Floor, doorway thresholds (stop right before swapped east door sill x=7.102 to avoid floor overlap), and black ceiling
flat(X0, Y0, X1, Y1, F, True, CARPET_T, 1.35)
flat(X1, DOOR_E_Y0, 7.095, DOOR_E_Y1, F, True, CARPET_T, 1.35)
flat(DOOR_N_X0, Y1, DOOR_N_X1, 11.155, F, True, CARPET_T, 1.35)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.6, light=1.0)
m.solid((X0 - 0.18, Y0 - 0.18, F - 0.14), (X1 + 0.06, Y1 + 0.18, F))

east_holes = [(DOOR_E_Y0, DOOR_E_Y1, F, DOOR_E_TOP)]
north_holes = [(DOOR_N_X0, DOOR_N_X1, F, DOOR_N_TOP)]
wall(0, X0, Y0, Y1, 1)
wall(0, X1, Y0, Y1, -1, east_holes)
wall(1, Y0, X0, X1, 1)
wall(1, Y1, X0, X1, -1, north_holes)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(1, Y0, X0, X1, -1)
solid_wall(1, Y1, X0, X1, 1, north_holes)

# Small recessed ceiling spotlights (4 x 3 grid — NOT cone shades!)
for sx in (-3.2, -0.4, 2.4, 5.2):
    for sy in (2.5, 5.8, 9.0):
        m.rod((sx, sy, H - 0.045), (sx, sy, H), 0.13, STEEL, (48, 52, 62), sides=10)
        m.box((sx - 0.075, sy - 0.075, H - 0.056), (sx + 0.075, sy + 0.075, H - 0.042), WHITE_T, (255, 246, 212), light=2.4)

# Doorway reveal jamb liners (wrap tightly across the cut seams so zero slit shows)
m.box((X1 + 0.008, 6.642, F - 0.04), (7.224, DOOR_E_Y0, -0.725), LAM_T, TRIM_DARK)
m.box((X1 + 0.008, DOOR_E_Y1, F - 0.04), (7.224, 8.170, -0.725), LAM_T, TRIM_DARK)
m.box((X1 - 0.01, DOOR_E_Y0 - 0.01, DOOR_E_TOP - 0.01), (7.230, DOOR_E_Y1 + 0.01, -0.720), LAM_T, TRIM_DARK)
m.box((DOOR_N_RAW0, Y1 + 0.008, F - 0.04), (DOOR_N_X0, 11.154, DOOR_N_RAW_TOP), LAM_T, TRIM_DARK)
m.box((DOOR_N_X1, Y1 + 0.008, F - 0.04), (DOOR_N_RAW1, 11.154, DOOR_N_RAW_TOP), LAM_T, TRIM_DARK)
m.box((DOOR_N_X0, Y1 + 0.008, DOOR_N_TOP), (DOOR_N_X1, 11.154, DOOR_N_RAW_TOP), LAM_T, TRIM_DARK)

# Entrance floor mat inside the east glass door
m.face([(5.98, DOOR_E_C - 0.72, F + 0.006), (7.00, DOOR_E_C - 0.72, F + 0.006),
        (7.00, DOOR_E_C + 0.72, F + 0.006), (5.98, DOOR_E_C + 0.72, F + 0.006)],
       (0, 0, 1), MAT_T, fit=True)

m.make()

# ---------------------------------------------------------------------------------------------------- doors & cut building
east_door = p.swap_door('gen_doorext11', 'shop')
north_door = p.door('push', (DOOR_N_RAW0 + 0.02, 11.06, F), 0)

# Exterior illuminated sign mounted cleanly BELOW the teal canopy overhang above the east storefront entrance
_sw, _sh, _sd = 2.15, 0.36, 0.045
_sv = np.array([
    [0.0, -_sw / 2, 0.0], [0.0, _sw / 2, 0.0], [0.0, _sw / 2, _sh], [0.0, -_sw / 2, _sh],
    [_sd, -_sw / 2, 0.0], [_sd, _sw / 2, 0.0], [_sd, _sw / 2, _sh], [_sd, -_sw / 2, _sh],
], float)
_st = np.array([[4, 5, 6], [4, 6, 7], [0, 3, 2], [0, 2, 1], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[-1, 0, 0]] * 4 + [[1, 0, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('vr_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(LAM_T, (*TRIM_DARK, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (7.238, DOOR_E_C - 0.12, -0.73))

# Cut our interior box + exact recessed vestibule + exact east doorway + exact north emergency exit out of lastripx1_las
parts = []
ROOM = ((X0 - 0.02, Y0 - 0.02, -3.245), (X1 + 0.02, Y1 + 0.02, H + 0.12))
vis_holes = [
    ((3.95, 6.40, -3.245), (7.09, 8.40, -0.72)),                           # false interior doorway vestibule
    ((7.08, 6.648, -3.245), (7.30, 8.164, -0.74)),                         # exact east doorway opening
    ((DOOR_N_RAW0, Y1 - 0.02, -3.245), (DOOR_N_RAW1, 11.24, DOOR_N_RAW_TOP)),  # exact north emergency exit
]
col_holes = [
    ((3.95, 6.40, -3.28), (7.09, 8.40, -0.70)),
    ((7.08, 6.648, -3.28), (7.38, 8.164, -0.72)),
    ((DOOR_N_RAW0, Y1 - 0.04, -3.28), (DOOR_N_RAW1, 11.30, DOOR_N_RAW_TOP + 0.02)),
]
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
# Clean trim frames around the cut north door opening in the building wall
parts.append(cut.frame((DOOR_N_RAW0, Y1, -3.25), (DOOR_N_RAW1, 11.164, DOOR_N_RAW_TOP), 1, 'lasnude2', uv=0.3))
parts.append(cut.frame((X1, 6.648, -3.25), (7.234, 8.164, -0.750), 0, 'lasnude2', uv=0.3))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def vhs_box(mesh, x0, y0, x1, y1, z, col, facing_axis='y'):
    mesh.box((x0, y0, z), (x1, y1, z + 0.026), LAM_T, col)


def vhs_wall_rack(cx, cy, facing, width, height=2.12, tex=VHS_MIX, sign_tex=None, seed=0):
    """Single-sided tall video rental wall rack packed with colorful VHS slipcases."""
    s = sets.Set(p, 'vhs wall rack %d' % seed, (cx, cy, F), facing, seed)
    rm = s.mesh
    rm.box((-width / 2, -0.30, 0.0), (width / 2, -0.01, height), LAM_T, RACK_DARK,
           faces={'y': dict(texture=tex, colour=(255, 255, 255), fit=True)})
    # Side cheeks & kickplate
    rm.box((-width / 2, -0.33, 0.0), (-width / 2 + 0.04, -0.01, height + 0.04), LAM_T, (44, 48, 66))
    rm.box((width / 2 - 0.04, -0.33, 0.0), (width / 2, -0.01, height + 0.04), LAM_T, (44, 48, 66))
    rm.box((-width / 2, -0.34, 0.0), (width / 2, -0.01, 0.10), LAM_T, TRIM_DARK)
    rm.box((-width / 2, -0.33, height), (width / 2, -0.01, height + 0.05), WHITE_T, NEON_CYAN, light=1.5)
    if sign_tex:
        rm.box((-min(width * 0.42, 1.35), -0.33, height + 0.06), (min(width * 0.42, 1.35), -0.28, height + 0.34),
               LAM_T, TRIM_DARK, faces={'y': dict(texture=sign_tex, colour=(255, 255, 255), fit=True)})
    rm.solid((-width / 2, -0.33, 0), (width / 2, 0, height + 0.05))
    s.occupies((-width / 2, -0.33, 0), (width / 2, 0, height + 0.35))
    rm.make()


def vhs_gondola(cx, cy, length, tex, sign_tex, accent=NEON_PINK, seed=0):
    """Double-sided tall island cassette gondola running E-W (along x)."""
    s = sets.Set(p, 'vhs gondola %d' % seed, (cx, cy, F), 270, seed)
    gm = s.mesh
    hl, hd, hh = length / 2, 0.28, 1.88
    gm.box((-hl, -hd, 0.10), (hl, hd, hh), LAM_T, RACK_DARK,
           faces={
               'y': dict(texture=tex, colour=(255, 255, 255), fit=True),
               'Y': dict(texture=tex, colour=(255, 255, 255), fit=True),
           })
    # End caps with bright movie display face + base kickplate
    gm.box((-hl - 0.05, -hd - 0.02, 0.0), (-hl, hd + 0.02, hh + 0.04), LAM_T, (48, 52, 72))
    gm.box((hl, -hd - 0.02, 0.0), (hl + 0.05, hd + 0.02, hh + 0.04), LAM_T, (48, 52, 72),
           faces={'X': dict(texture=tex, colour=(255, 255, 255), fit=True)})
    gm.box((-hl, -hd - 0.02, 0.0), (hl, hd + 0.02, 0.10), LAM_T, TRIM_DARK)
    # Top cornice & glowing neon accent strip
    gm.box((-hl - 0.05, -hd - 0.03, hh), (hl + 0.05, hd + 0.03, hh + 0.05), WHITE_T, accent, light=1.5)
    # Double-sided genre header sign mounted on two slim chrome posts
    for px in (-0.85, 0.85):
        gm.rod((px, 0, hh + 0.05), (px, 0, hh + 0.22), 0.022, STEEL, (186, 192, 204), sides=8)
    gm.box((-1.08, -0.03, hh + 0.22), (1.08, 0.03, hh + 0.56), LAM_T, TRIM_DARK,
           faces={
               'y': dict(texture=sign_tex, colour=(255, 255, 255), fit=True),
               'Y': dict(texture=sign_tex, colour=(255, 255, 255), fit=True),
           })
    gm.solid((-hl - 0.05, -hd - 0.02, 0), (hl + 0.05, hd + 0.02, hh + 0.05))
    s.occupies((-hl - 0.05, -hd - 0.02, 0), (hl + 0.05, hd + 0.02, hh + 0.58))
    gm.make()


def hang_poster(x, y, facing, tex, width=1.06, height=1.60, z=F + 1.32, name=''):
    s = sets.Set(p, 'poster ' + name, (x, y, F), facing, 40)
    pm = s.mesh
    # Sleek black frame backing with thin cyan/pink glow lip
    pm.box((-width / 2 - 0.04, -0.045, z - F - height / 2 - 0.04),
           (width / 2 + 0.04, -0.004, z - F + height / 2 + 0.04),
           LAM_T, TRIM_DARK)
    pm.face([(-width / 2, -0.048, z - F - height / 2), (width / 2, -0.048, z - F - height / 2),
             (width / 2, -0.048, z - F + height / 2), (-width / 2, -0.048, z - F + height / 2)],
            (0, -1, 0), tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.18)
    pm.make()


# ---------------------------------------------------------------------------------------------------- shelving aisles
# Three parallel tall double-sided gondolas running E-W (x = -2.25 .. +1.55)
# Aisles between them are 1.64 m wide (comfortably > 0.90 m!). West corridor is 2.38 m wide!
vhs_gondola(-0.35, 2.43, 3.80, VHS_SCIFI, 'vr_g_fam', accent=NEON_AMBER, seed=10)
vhs_gondola(-0.35, 4.63, 3.80, VHS_ACTION, 'vr_g_act', accent=NEON_CYAN, seed=11)
vhs_gondola(-0.35, 6.83, 3.80, VHS_MIX, 'vr_g_new', accent=NEON_PINK, seed=12)

# Wall racks along South wall & West wall (stopping well short of North emergency exit!)
vhs_wall_rack(-0.50, Y0, 90, width=5.60, height=2.12, tex=VHS_MIX, sign_tex='vr_g_hor', seed=20)
vhs_wall_rack(X0, 4.25, 0, width=5.80, height=2.12, tex=VHS_ACTION, sign_tex='vr_g_act', seed=21)

# ---------------------------------------------------------------------------------------------------- checkout counter
# Runs N-S at x = 3.55..4.35, y = 2.65..5.65 (3.00 m long). Customer front faces EAST (+x); clerk stands at x = 2.95.
CTR_X, CTR_Y = 3.95, 4.15
cs = sets.Set(p, 'checkout counter', (CTR_X, CTR_Y, F), 0, 30)
cm = cs.mesh
# Set facing 0: local -y is EAST (customer front), +y is WEST (clerk), +x is NORTH, -x is SOUTH
cm.box((-1.50, -0.38, 0.0), (1.50, 0.36, 0.90), LAM_T, COUNTER_COL)
cm.box((-1.50, -0.40, 0.0), (1.50, -0.36, 0.11), LAM_T, TRIM_DARK)
# Glowing neon accent bands across the customer-facing front
cm.box((-1.48, -0.405, 0.72), (1.48, -0.375, 0.755), WHITE_T, NEON_CYAN, light=1.9)
cm.box((-1.48, -0.405, 0.24), (1.48, -0.375, 0.275), WHITE_T, NEON_PINK, light=1.9)
# Countertop
cm.box((-1.54, -0.43, 0.90), (1.54, 0.40, 0.95), LAM_T, TOP_COL)
# VHS rewinder & returned tape stack on north half of counter
cm.box((0.55, -0.18, 0.95), (0.86, 0.08, 1.03), LAM_T, (28, 30, 38))
cm.box((0.60, -0.14, 1.03), (0.81, 0.04, 1.055), LAM_T, (64, 68, 82))
for i, (dx, col) in enumerate(((0.02, (198, 42, 62)), (0.04, (38, 96, 178)), (0.0, (224, 148, 36)), (0.03, (48, 152, 118)))):
    vhs_box(cm, 0.94 + dx, -0.16, 1.15 + dx, 0.06, 0.95 + i * 0.027, col)
# Member-card index box
cm.box((-0.68, -0.16, 0.95), (-0.42, 0.12, 1.06), LAM_T, (176, 182, 194))
# Candy/impulse box display on south edge of counter
cm.box((-1.36, -0.34, 0.95), (-0.82, -0.06, 1.09), LAM_T, (44, 48, 68))
for i, col in enumerate(((212, 54, 62), (232, 196, 48), (64, 176, 112), (218, 112, 42))):
    cm.box((-1.30 + i * 0.12, -0.32, 1.09), (-1.20 + i * 0.12, -0.10, 1.15), LAM_T, col)
# Tiny handwritten sticky note sign ("We mean you, Dave.")
cm.box((0.28, -0.31, 0.95), (0.52, -0.28, 1.14), LAM_T, TRIM_DARK,
       faces={'y': dict(texture='vr_dave', colour=(255, 255, 255), fit=True)})
cm.solid((-1.54, -0.43, 0), (1.54, 0.40, 0.95))
cs.occupies((-1.54, -0.43, 0), (1.54, 0.40, 1.16))
cs.mesh.make()

# Till 2422 (keys at +y -> facing 0 puts keys toward WEST clerk side!)
prop(2422, CTR_X - 0.05, CTR_Y - 0.18, 0, z=F + 0.95, collide=False)

# ---------------------------------------------------------------------------------------------------- returns slot (East wall)
# Positioned at y = 3.85 (well south of east door swing y = 5.15!)
ret = sets.Set(p, 'returns slot', (X1, 3.85, F), 180, 35)
rm = ret.mesh
# Chrome chute surround + glowing neon frame + recessed flap
rm.box((-0.44, -0.08, 1.08), (0.44, -0.005, 1.56), STEEL, (192, 198, 206))
rm.box((-0.34, -0.095, 1.18), (0.34, -0.04, 1.44), LAM_T, (18, 20, 28))
rm.box((-0.36, -0.098, 1.41), (0.36, -0.07, 1.45), STEEL, (148, 154, 166))  # hinged metal slot flap
rm.box((-0.46, -0.085, 1.56), (0.46, -0.005, 1.60), WHITE_T, NEON_CYAN, light=1.9)
rm.box((-0.46, -0.085, 1.04), (0.46, -0.005, 1.08), WHITE_T, NEON_PINK, light=1.9)
# Sign above returns slot
rm.box((-0.46, -0.05, 1.68), (0.46, -0.005, 2.08), LAM_T, TRIM_DARK,
       faces={'y': dict(texture='vr_drop_sign', colour=(255, 255, 255), fit=True)})
# Padded dark blue rolling return bin sitting beneath slot with returned cassettes piled inside
rm.box((-0.42, -0.58, 0.08), (0.42, -0.04, 0.80), LAM_T, (32, 46, 86))
rm.box((-0.45, -0.61, 0.78), (0.45, -0.02, 0.84), STEEL, (158, 164, 174))
for wx in (-0.32, 0.32):
    for wy in (-0.48, -0.14):
        rm.rod((wx, wy, 0.0), (wx, wy, 0.08), 0.045, STEEL, (38, 40, 48), sides=8)
for i, (dx, dy, col) in enumerate((
    (-0.18, -0.34, (198, 42, 62)), (0.12, -0.28, (38, 96, 178)),
    (-0.04, -0.40, (224, 148, 36)), (0.16, -0.42, (132, 54, 162)),
)):
    vhs_box(rm, dx - 0.11, dy - 0.08, dx + 0.11, dy + 0.08, 0.84 + i * 0.028, col)
rm.solid((-0.45, -0.61, 0), (0.45, 0, 0.86))
ret.occupies((-0.45, -0.61, 0), (0.45, 0, 2.10))
rm.make()

# ---------------------------------------------------------------------------------------------------- popcorn machine (South wall)
pop = sets.Set(p, 'popcorn machine', (4.80, Y0, F), 90, 38)
pm = pop.mesh
# Red rolling base cart + brass legs/wheels (rich cinema red & warm golden buttered popcorn)
pm.box((-0.40, -0.58, 0.14), (0.40, -0.04, 0.84), WHITE_T, RED_POP, light=0.72)
pm.box((-0.42, -0.60, 0.80), (0.42, -0.02, 0.86), WHITE_T, BRASS, light=0.85)
pm.box((-0.34, -0.595, 0.24), (0.34, -0.57, 0.72), WHITE_T, CREAM,
       faces={'y': dict(texture='vr_pop_sign', colour=(255, 255, 255), fit=True)})
for wx in (-0.30, 0.30):
    pm.rod((wx, -0.50, 0.0), (wx, -0.50, 0.14), 0.075, STEEL, (42, 44, 52), sides=10)
    pm.rod((wx, -0.14, 0.0), (wx, -0.14, 0.14), 0.075, STEEL, (42, 44, 52), sides=10)
# Glass popper cabinet frame + bright brass corner posts + red canopy roof
for cx_p in (-0.36, 0.34):
    for cy_p in (-0.54, -0.08):
        pm.box((cx_p, cy_p, 0.86), (cx_p + 0.04, cy_p + 0.04, 1.56), WHITE_T, BRASS, light=0.85)
pm.box((-0.40, -0.58, 1.56), (0.40, -0.04, 1.84), WHITE_T, RED_POP, light=0.72)
pm.box((-0.42, -0.60, 1.54), (0.42, -0.02, 1.57), WHITE_T, BRASS, light=0.85)
pm.box((-0.34, -0.595, 1.59), (0.34, -0.57, 1.82), WHITE_T, RED_POP,
       faces={'y': dict(texture='vr_pop_sign', colour=(255, 255, 255), fit=True)})
# Glowing warm interior bulb + suspended steel popping kettle + golden popcorn mound!
pm.rod((0, -0.31, 1.24), (0, -0.31, 1.44), 0.12, STEEL, (214, 218, 224), sides=12, end_radius=0.14)
pm.rod((0, -0.31, 1.44), (0, -0.31, 1.56), 0.02, STEEL, (162, 166, 174), sides=6)
pm.box((0.14, -0.35, 1.45), (0.22, -0.27, 1.53), WHITE_T, (255, 232, 148), light=2.0)
# Mound of popped buttered corn at the bottom of the case
for bx, by, h_c, col in (
    (-0.18, -0.32, 0.18, (250, 236, 198)), (0.0, -0.30, 0.25, (255, 246, 218)),
    (0.18, -0.34, 0.16, (242, 224, 180)), (-0.06, -0.22, 0.14, (248, 232, 192)),
):
    pm.box((bx - 0.14, by - 0.14, 0.86), (bx + 0.14, by + 0.14, 0.86 + h_c), POPCORN_T, col, tile=0.22, light=1.05)
# Striped popcorn buckets stacked on cart side handle
for i in range(3):
    pm.rod((0.50, -0.31, 0.86 + i * 0.06), (0.50, -0.31, 0.92 + i * 0.06), 0.065, WHITE_T,
           RED_POP if i % 2 == 0 else CREAM, sides=10, end_radius=0.075)
pm.solid((-0.42, -0.60, 0), (0.42, 0, 1.86))
pop.occupies((-0.42, -0.60, 0), (0.42, 0, 1.90))
pm.make()

# Sprunk vending machine on east wall south of returns slot
sets.drinks_machine(p, (X1, 1.78, F), 180, kinds=('sprunk',), seed=39)

# ---------------------------------------------------------------------------------------------------- playing preview TV & sofa (North wall)
# Floor-standing retro CRT TV/VCR kiosk facing SOUTH (-y) at (0.95, 10.96)
TV_X, TV_Y = 0.95, Y1
tvk = sets.Set(p, 'tv kiosk', (TV_X, TV_Y, F), 270, 44)
tm = tvk.mesh
# Pedestal cabinet with VCR deck slot
tm.box((-0.78, -0.58, 0.0), (0.78, -0.02, 0.88), LAM_T, TRIM_DARK)
tm.box((-0.72, -0.59, 0.60), (0.72, -0.56, 0.78), LAM_T, (42, 46, 58))   # VCR deck front
tm.box((-0.46, -0.60, 0.68), (0.14, -0.58, 0.73), LAM_T, (18, 22, 30))   # tape slot
tm.box((0.26, -0.60, 0.68), (0.36, -0.58, 0.72), WHITE_T, NEON_CYAN, light=2.0)  # VCR LED clock
tm.box((-0.76, -0.60, 0.06), (0.76, -0.56, 0.10), WHITE_T, NEON_PINK, light=1.8)
# Large chunky CRT television bezel framing the live playing screen
tm.box((-0.76, -0.62, 0.88), (0.76, -0.04, 1.90), LAM_T, (30, 32, 42))
tm.box((-0.68, -0.64, 0.96), (-0.62, -0.60, 1.82), LAM_T, (48, 52, 66))
tm.box((0.62, -0.64, 0.96), (0.68, -0.60, 1.82), LAM_T, (48, 52, 66))
tm.box((-0.68, -0.64, 1.76), (0.68, -0.60, 1.82), LAM_T, (48, 52, 66))
tm.box((-0.68, -0.64, 0.96), (0.68, -0.60, 1.02), LAM_T, (48, 52, 66))
tm.solid((-0.78, -0.62, 0), (0.78, 0, 1.90))
tvk.occupies((-0.78, -0.62, 0), (0.78, 0, 1.95))
tm.make()

# Dedicated single-texture screen model for kit/film.py (plays 4 nighttime Los Santos movie stills!)
_sw_scr, _sh_scr = 1.24, 0.74
_scr_v = np.array([
    [-_sw_scr / 2, 0.0, -_sh_scr / 2],
    [_sw_scr / 2, 0.0, -_sh_scr / 2],
    [_sw_scr / 2, 0.0, _sh_scr / 2],
    [-_sw_scr / 2, 0.0, _sh_scr / 2],
], float)
_scr_t = np.array([[0, 1, 2], [0, 2, 3]])
_scr_uv = np.array([[0, 1], [1, 1], [1, 0], [0, 0]], float)
_scr_n = np.array([[0, -1, 0]] * 4, float)
_scr_col = np.full((4, 4), 255, np.uint8)

# Render 4 moody nighttime stills of Los Santos for the playing VHS movie using kit/film.py
_movie_set = film.Set((1932, -2123, 13.5), radius=140)
_stills = []
for i, (eye, tgt, lamps) in enumerate((
    ((1948, -2102, 14.4), (1936, -2122, 14.8), [film.Lamp((1944, -2112, 16.5), NEON_CYAN, 11.0, glow=0.35),
                                                 film.Lamp((1941, -2118, 13.6), NEON_PINK, 9.0, glow=0.25)]),
    ((1954, -2136, 14.2), (1935, -2120, 15.2), [film.Lamp((1948, -2124, 15.8), film.WARM, 12.0, glow=0.35)]),
    ((1946, -2116, 13.8), (1964, -2138, 14.4), [film.Lamp((1952, -2126, 14.2), film.HEADLIGHT, 13.0, glow=0.28)]),
    ((1939, -2140, 14.5), (1934, -2115, 16.0), [film.Lamp((1936, -2126, 16.5), NEON_PINK, 10.0, glow=0.3)]),
)):
    _stills.append((_movie_set.still(eye, tgt, lamps=lamps, size=(256, 128), fov=60, moon=1.25, seed=i + 5), 5))

_scr_tex = p.texture('vr_scr_0', _stills[0][0], plain=True)
_scr_part = dff.Part(_scr_v, _scr_t, np.array([0, 0]), [dff.material(_scr_tex, (255, 255, 255, 255), (1.0, 0.0, 1.0))],
                     _scr_uv, _scr_n, _scr_col, _scr_col)
screen_thing = p.make([_scr_part], (TV_X, TV_Y - 0.628, F + 1.39), name='vr_screen')
film.show(p, screen_thing, _stills, light=(TV_X, TV_Y - 1.35, F + 1.40), reach=5.5)

# Viewing sofa (1713 kb_couch04, front at -y -> facing 90 turns front to +y NORTH toward the TV!)
SOFA_AT = (TV_X, 8.20)
prop(1713, SOFA_AT[0], SOFA_AT[1], 90)

# ---------------------------------------------------------------------------------------------------- life-size film posters & signs
hang_poster(X1 - 0.005, 9.65, 180, 'vr_p_star', name='stardrift')
hang_poster(3.45, Y1 - 0.005, 270, 'vr_p_des', name='desert')
hang_poster(5.45, Y1 - 0.005, 270, 'vr_p_neon', name='neon_tiger')
hang_poster(-1.60, Y1 - 0.005, 270, 'vr_p_reef', name='phantom_reef')
hang_poster(X0 + 0.005, 9.05, 0, 'vr_p_hwy', name='midnight_hwy')
hang_poster(3.15, Y0 + 0.005, 90, 'vr_p_iron', name='iron_canyon')

# Small neon OPEN & HOURS signs inside beside the glass front door
s_op = sets.Set(p, 'open sign', (X1 - 0.005, 8.62, F), 180, 48)
s_op.mesh.face([(-0.34, -0.02, 1.56), (0.34, -0.02, 1.56), (0.34, -0.02, 1.90), (-0.34, -0.02, 1.90)],
               (0, -1, 0), 'vr_open', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=2.2)
s_op.mesh.make()

s_hr = sets.Set(p, 'hours sign', (X1 - 0.005, 5.75, F), 180, 49)
s_hr.mesh.face([(-0.28, -0.02, 1.24), (0.28, -0.02, 1.24), (0.28, -0.02, 1.80), (-0.28, -0.02, 1.80)],
               (0, -1, 0), 'vr_hours', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.2)
s_hr.mesh.make()

# ---------------------------------------------------------------------------------------------------- people (clerk + customers + 1 seated viewer)
# In GTA SA [Crowd.] / [Shop.] headings: 0 = +y (north), 90 = -x (west), 180 = -y (south), 270 = +x (east).
CLERK = (2.88, 4.05)
PAY = (5.05, 4.05)
NODES = [
    (9.20, 13.40),            # 1: just north-east of the building corner (clear of canopy column, hides exits!)
    (8.60, DOOR_E_C - 0.10),  # 2: sidewalk outside east door
    (5.65, DOOR_E_C),         # 3: just inside doorway
    (5.05, 6.20),             # 4: lobby south of doorway
    (5.05, 4.05),             # 5: checkout pay spot
    (2.35, 5.72),             # 6: aisle between racks 2 & 3 (east end)
    (-0.40, 5.72),            # 7: browsing mid-aisle 2/3
    (2.35, 3.55),             # 8: aisle between racks 1 & 2 (east end)
    (-0.40, 3.55),            # 9: browsing mid-aisle 1/2
    (-3.35, 5.72),            # 10: west corridor by wall rack
    (-3.35, 9.65),            # 11: near north emergency exit
]
LINKS = '1-2,2-3,3-4,4-5,4-6,6-7,6-8,8-9,7-10,10-11'
# Exits tucked straight west behind the north wall (y=11.16) so they are 100% hidden from Node 2 and inside!
EXITS = [(4.50, 13.40), (2.00, 13.40)]
SPOTS = [(5, 90), (7, 0), (9, 180), (10, 90)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.4), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.VideoRentalLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.VideoRentalLS]
Center=%s
Radius=45
PickRadius=30
Max=3
Interval=14,30
Clerk=170, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(1.0, 5.5), *local(*CLERK, F + 1.0), turn(270), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))

# One local seated on the preview sofa facing NORTH (heading 0) watching the playing screen
CROWD = [
    (198, (SOFA_AT[0], SOFA_AT[1] + 0.12), 0, 'PED, SEAT_idle'),
]
p.ini += '\n[Crowd.VideoRentalLS]\nRadius=45\nCenter=%s\n' % node(1.0, 5.5) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(11.0, DOOR_E_C, -2.9)
p.opening((X1, DOOR_E_Y0, F), (7.234, DOOR_E_Y1, DOOR_E_TOP), axis=0)
p.opening((DOOR_N_X0, Y1, F), (DOOR_N_X1, 11.164, DOOR_N_TOP), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'east door inside': (5.65, DOOR_E_C),
    'north door inside': (DOOR_N_C, 9.70),
    'checkout': PAY,
    'behind counter': CLERK,
    'returns slot': (6.05, 3.85),
    'popcorn machine': (4.80, 1.85),
    'sprunk machine': (5.95, 1.78),
    'aisle 1': (-0.40, 3.55),
    'aisle 2': (-0.40, 5.72),
    'west wall rack': (-3.35, 4.25),
    'tv preview': (TV_X, 9.55),
}.items()}

EYES = [local(*q) for q in (
    (5.65, DOOR_E_C, F + 1.65), (DOOR_N_C, 9.70, F + 1.65), (5.05, 4.05, F + 1.65),
    (2.60, 5.72, F + 1.65), (-0.40, 5.72, F + 1.65), (-0.40, 3.55, F + 1.65),
    (-3.35, 4.25, F + 1.65), (-3.35, 8.80, F + 1.65), (0.95, 9.35, F + 1.65),
    (3.80, 9.10, F + 1.65), (2.95, 4.05, F + 1.65), (5.45, 2.25, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((15.5, 5.45, -1.65), (7.1, 7.25, -1.80), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((1.05, 5.73, 18.0), (1.05, 5.76, F), (1280, 800), 48, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((6.20, 7.35, F + 1.68), (-1.20, 4.65, F + 1.35), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-3.85, 9.35, F + 1.72), (3.65, 2.85, F + 1.25), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    counter_v = look((5.75, 5.85, F + 1.65), (3.85, 2.65, F + 1.15), (1280, 800), 75)
    counter_v.save(os.path.join(folder, 'counter.png'))
    tv_v = look((-1.40, 7.80, F + 1.62), (1.15, 10.65, F + 1.30), (1280, 800), 72)
    tv_v.save(os.path.join(folder, 'tv.png'))
    north_v = look((-3.6, 17.5, -1.75), (-3.6, 11.0, -2.05), (1280, 800), 58)
    north_v.save(os.path.join(folder, 'north_exit.png'))
    ret_v = look((4.65, 5.10, F + 1.58), (7.02, 3.65, F + 1.18), (1280, 800), 68)
    ret_v.save(os.path.join(folder, 'returns.png'))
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
