"""Beauty Supply Studio in Willowfield, Los Santos: a 1992 neighbourhood beauty salon inside sanpedbeaut.

Features dusty rose-pink and seafoam turquoise walls (one solid colour per wall), a small terrazzo-pattern vinyl floor,
three Hollywood styling stations along a real continuous mirror framed with round vanity bulbs, a row of three retro
dome hood dryers where two regulars sit and talk, a manicure/nail table with polish bottles and lamp, sculpted wig heads
and beauty-supply shelves, a double shampoo basin, a reception counter with cash register and a loud boombox playing
Bounce FM, fanned 1992 hair magazines, and real double storefront doors and windows cut cleanly under the existing
green BEAUTY SUPPLY STUDIO mural.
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

p = Place('BeautyLS', 'sanpedbeaut', (1931, -1871), 102000, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of sanpedbeaut (rotated -180 deg around Z: local -y faces WORLD +y / north street!):
# Outer building: x = -15.297..+15.273, y = -6.234..+6.180, z = -3.523..+3.531.
# Ground (snpedland1_las) highest vertex under building is -3.2786 (at door ~ -3.29).
F = -3.22                          # 5.9 cm above highest ground face; gentle 7 cm step from street
H = -0.02                          # 3.20 m ceiling height
X0, X1 = -10.40, 0.40              # 10.80 m wide cozy salon centered under BEAUTY SUPPLY STUDIO sign
Y0, Y1 = -6.02, 1.40               # 7.42 m deep (closed back wall avoids empty warehouse hall)
FRONT_OUT = -6.234                 # outer face of front street wall

# Exact existing painted double door (alleydoor4): x = -3.656..-1.312, z = -3.523..-0.664
DOOR_RAW = (-3.656, -1.312, -0.664)
DOOR_C = (DOOR_RAW[0] + DOOR_RAW[1]) / 2.0      # -2.484
DOOR_W = 0.95                                   # shop_narrow leaf width
DOOR_LEFT_H = DOOR_C - DOOR_W - 0.002           # -3.436
DOOR_RIGHT_H = DOOR_C + DOOR_W + 0.002          # -1.532
DOOR_TOP = F + 2.10                             # -1.120

# Two real storefront windows strictly BELOW the green BEAUTY SUPPLY STUDIO lettering (which starts at z = +0.844!)
SILL = F + 0.88                                 # -2.34
HEAD = F + 2.52                                 # -0.70
FRONT_WINDOWS = ((-9.60, -7.20), (-6.60, -4.20))
FRONT_GLASS = -6.16

# ---------------------------------------------------------------------------------------------------- colours & textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# Single-colour matte walls (subtle plaster grain so they look used and believable, not flat cartoon fills)
def matte_wall(name, rgb, seed, noise=4.5, scuff=True):
    rng = np.random.RandomState(seed)
    arr = np.zeros((128, 128, 3), float)
    arr[:, :] = rgb
    arr += rng.normal(0, noise, (128, 128, 1))
    # Subtle soft plaster brush clouds (very low contrast, still clearly ONE solid colour)
    gy, gx = np.mgrid[:128, :128]
    cloud = 3.5 * np.sin(gx * 2 * np.pi / 64.0) * np.cos(gy * 2 * np.pi / 64.0)
    arr += cloud[:, :, None]
    if scuff:
        # Very faint bottom wear gradient
        wear = np.linspace(0, 1, 128)[:, None, None] ** 4 * 9.0
        arr -= wear
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# Dusty rose pink & faded seafoam turquoise (one solid colour per wall!)
PINK_COL = (212, 146, 158)
TURQ_COL = (104, 174, 170)
CREAM_COL = (238, 231, 214)
CREAM_TRIM = (228, 220, 204)
ROSE_DARK = (164, 96, 108)
TURQ_DARK = (64, 122, 120)
INK = (40, 34, 34)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK

PINK_WALL = matte_wall('bs_pink_wall', PINK_COL, seed=101, noise=3.5, scuff=False)
TURQ_WALL = matte_wall('bs_turq_wall', TURQ_COL, seed=102, noise=3.5, scuff=False)
PAINT = matte_wall('bs_paint', (240, 236, 226), seed=103, noise=2.5, scuff=False)
CEIL_T = matte_wall('bs_ceiling', (242, 238, 230), seed=104, noise=2.2, scuff=False)

# Small terrazzo-pattern vinyl floor (classic 1992 neighbourhood salon sheet vinyl)
def make_terrazzo():
    rng = np.random.RandomState(202)
    base = np.full((256, 256, 3), (222, 215, 202), dtype=float)
    base += rng.normal(0, 3.0, (256, 256, 1))
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # Subtle tile seam grid (2x2 vinyl tiles per repeat)
    for g in (0, 128):
        d.line((0, g, 255, g), fill=(186, 179, 166), width=2)
        d.line((g, 0, g, 255), fill=(186, 179, 166), width=2)
    palette = [
        (196, 122, 134),  # dusty pink chips
        (82, 152, 148),   # turquoise chips
        (106, 98, 92),    # charcoal chips
        (182, 154, 114),  # warm ochre chips
        (242, 238, 226),  # bright quartz chips
        (152, 144, 134),  # soft stone chips
    ]
    for _ in range(950):
        x, y = rng.randint(2, 253), rng.randint(2, 253)
        r = int(rng.choice([1, 2, 2, 3, 3, 4]))
        col = palette[rng.randint(0, len(palette))]
        pts = [(x + rng.randint(-r, r + 1), y + rng.randint(-r, r + 1)) for _ in range(4)]
        d.polygon(pts, fill=col)
    return p.texture('bs_terrazzo', img, plain=True)


FLOOR_T = make_terrazzo()

# Ribbed dark doormat
mat = Image.new('RGB', (64, 64), (62, 56, 54))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(38, 34, 34))
MAT_T = p.texture('bs_mat', mat, plain=True)

# Rubber anti-fatigue mat under styling chairs
rmat = np.full((64, 64, 3), (42, 42, 44), float) + np.random.RandomState(203).normal(0, 3, (64, 64, 1))
RMAT_T = p.texture('bs_rmat', Image.fromarray(np.clip(rmat, 0, 255).astype(np.uint8)), plain=True)

# Price list board (1992 Los Santos neighbourhood salon prices)
def make_prices():
    img = Image.new('RGB', (512, 512), CREAM_COL)
    d = ImageDraw.Draw(img)
    d.rectangle((8, 8, 503, 503), outline=TURQ_DARK, width=8)
    d.rectangle((18, 18, 493, 493), outline=PINK_COL, width=4)
    d.rectangle((22, 22, 489, 102), fill=TURQ_DARK)
    d.text((256, 62), 'SALON SERVICES', font=font(40, 'georgiab'), fill=CREAM_COL, anchor='mm')
    rows = [
        ('Shampoo & Set', '$18'),
        ('Haircut & Blow Dry', '$15'),
        ('Press & Curl', '$22'),
        ('Body Wave / Perm', '$35'),
        ('Box Braids', '$45'),
        ('Manicure', '$12'),
        ('Wig Cut & Style', '$20'),
    ]
    for i, (label, price) in enumerate(rows):
        y = 142 + i * 44
        d.text((46, y), label, font=font(26, 'arialbd'), fill=INK, anchor='lm')
        d.text((466, y), price, font=font(26, 'arialbd'), fill=ROSE_DARK, anchor='rm')
        d.line((46, y + 21, 466, y + 21), fill=(214, 206, 192), width=2)
    d.text((256, 462), 'Walk-ins Welcome  -  Tue-Sat 9am-8pm', font=font(18, 'arialbd'), fill=TURQ_DARK, anchor='mm')
    return p.texture('bs_prices', img)


PRICE_T = make_prices()

# Vintage 1992 hairstyle wall chart
def make_style_chart():
    img = Image.new('RGB', (512, 512), (244, 236, 224))
    d = ImageDraw.Draw(img)
    d.rectangle((8, 8, 503, 503), outline=ROSE_DARK, width=8)
    d.rectangle((16, 16, 495, 84), fill=PINK_COL)
    d.text((256, 50), '1992 CLASSIC STYLES', font=font(32, 'georgiab'), fill=(255, 250, 246), anchor='mm')
    labels = ['THE BOB', 'CURLY PERM', 'HIGH TOP', 'SOFT WAVE', 'BOX BRAIDS', 'PAGEBOY']
    hairs = [(58, 36, 28), (118, 72, 42), (38, 30, 28), (168, 126, 70), (46, 32, 26), (92, 54, 34)]
    skins = [(186, 134, 98), (144, 98, 70), (162, 112, 82), (218, 174, 142), (128, 84, 58), (204, 158, 126)]
    for i in range(6):
        cx = 92 + (i % 3) * 164
        cy = 196 + (i // 3) * 194
        d.rectangle((cx - 68, cy - 88, cx + 68, cy + 78), fill=(228, 240, 238), outline=TURQ_DARK, width=3)
        hc, sc = hairs[i], skins[i]
        # Simple clean stylized silhouette portrait
        if i == 0:  # Bob
            d.pieslice((cx - 38, cy - 66, cx + 38, cy + 20), 170, 370, fill=hc)
            d.rectangle((cx - 38, cy - 22, cx + 38, cy + 18), fill=hc)
        elif i == 1:  # Curly perm
            for dx, dy in [(-26, -38), (0, -52), (26, -38), (-32, -10), (32, -10), (-24, 14), (24, 14)]:
                d.ellipse((cx + dx - 18, cy + dy - 18, cx + dx + 18, cy + dy + 18), fill=hc)
        elif i == 2:  # High top
            d.rectangle((cx - 28, cy - 72, cx + 28, cy - 20), fill=hc)
        elif i == 3:  # Soft wave
            d.ellipse((cx - 42, cy - 62, cx + 42, cy + 26), fill=hc)
        elif i == 4:  # Box braids
            d.ellipse((cx - 32, cy - 62, cx + 32, cy + 4), fill=hc)
            for bx in range(-32, 34, 9):
                d.rectangle((cx + bx - 2, cy - 20, cx + bx + 2, cy + 38), fill=hc)
        else:  # Pageboy
            d.ellipse((cx - 36, cy - 64, cx + 36, cy + 18), fill=hc)
        d.ellipse((cx - 22, cy - 38, cx + 22, cy + 20), fill=sc)
        d.rectangle((cx - 9, cy + 16, cx + 9, cy + 36), fill=sc)
        d.pieslice((cx - 36, cy + 28, cx + 36, cy + 78), 180, 360, fill=PINK_COL if i % 2 else TURQ_DARK)
        d.text((cx, cy + 60), labels[i], font=font(14, 'arialbd'), fill=CREAM_COL, anchor='mm')
    return p.texture('bs_chart', img)


CHART_T = make_style_chart()

# The one small joke/story: handwritten taped note near the hood dryers
def make_gossip_note():
    img = Image.new('RGB', (256, 128), (232, 212, 132))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 255, 127), outline=(168, 148, 86), width=4)
    d.rectangle((98, 0, 158, 14), fill=(214, 204, 182))  # masking tape strip
    d.text((128, 38), 'NO GOSSIPING', font=font(25, 'arialbd'), fill=(158, 38, 52), anchor='mm')
    d.text((128, 76), "(unless it's good)", font=font(20, 'georgiab'), fill=INK, anchor='mm')
    d.text((128, 108), '- Management', font=font(13, 'arialbd'), fill=(74, 62, 50), anchor='mm')
    return p.texture('bs_gossip', img)


GOSSIP_T = make_gossip_note()

# Small crisp exterior OPEN transom sign above the double door (does not touch the original BEAUTY SUPPLY STUDIO mural)
def make_ext_sign():
    img = Image.new('RGB', (512, 128), TURQ_DARK)
    d = ImageDraw.Draw(img)
    d.rectangle((4, 4, 507, 123), outline=CREAM_COL, width=4)
    d.text((256, 44), 'OPEN  ·  WALK-INS WELCOME', font=font(30, 'georgiab'), fill=CREAM_COL, anchor='mm')
    d.text((256, 92), 'HAIR   ·   NAILS   ·   WIGS   ·   SUPPLY', font=font(22, 'arialbd'), fill=(246, 202, 210), anchor='mm')
    return p.texture('bs_ext_sign', img)


EXT_SIGN_T = make_ext_sign()

# Salon beauty-supply product bottle label texture (no real brands!)
def make_supply_labels():
    img = Image.new('RGB', (256, 128), CREAM_COL)
    d = ImageDraw.Draw(img)
    items = [
        ('CURL', 'ACTIVATOR', (198, 96, 118), CREAM_COL),
        ('SETTING', 'LOTION', (74, 150, 146), CREAM_COL),
        ('SHEEN', 'SPRAY', (218, 174, 82), INK),
        ('HOLD', 'MOUSSE', (124, 98, 160), CREAM_COL),
    ]
    for i, (t1, t2, bg, fg) in enumerate(items):
        x0 = i * 64
        d.rectangle((x0 + 2, 2, x0 + 61, 125), fill=bg, outline=CREAM_COL, width=2)
        d.text((x0 + 32, 42), t1, font=font(11, 'arialbd'), fill=fg, anchor='mm')
        d.text((x0 + 32, 62), t2, font=font(9, 'arialbd'), fill=fg, anchor='mm')
        d.rectangle((x0 + 12, 82, x0 + 52, 92), fill=fg)
    return p.texture('bs_labels', img)


LABELS_T = make_supply_labels()

# Hair magazine covers (4 distinct 1992 covers!)
def make_mag(name, title, subtitle, bg, accent):
    img = Image.new('RGB', (128, 128), bg)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 127, 30), fill=accent)
    d.text((64, 15), title, font=font(18, 'georgiab'), fill=CREAM_COL, anchor='mm')
    # Stylized hair portrait
    d.ellipse((34, 36, 94, 96), fill=(52, 34, 28))
    d.ellipse((46, 48, 82, 92), fill=(176, 124, 90))
    d.ellipse((52, 70, 76, 76), fill=accent)
    d.text((64, 110), subtitle, font=font(10, 'arialbd'), fill=INK if sum(bg) > 380 else CREAM_COL, anchor='mm')
    d.rectangle((2, 2, 125, 125), outline=accent, width=2)
    return p.texture(name, img)


MAG_TS = [
    make_mag('bs_mag1', 'CURLS', "FALL '92 ISSUE", (244, 224, 228), ROSE_DARK),
    make_mag('bs_mag2', 'GLOW', 'BRAIDS & WAVES', (214, 236, 234), TURQ_DARK),
    make_mag('bs_mag3', 'SHINE', 'NAIL TRENDS', (244, 234, 204), (178, 118, 46)),
    make_mag('bs_mag4', 'STYLE', 'SALON GUIDE', (232, 222, 238), (112, 74, 136)),
]

# Wall clock face (~2:15 PM)
def make_clock():
    img = Image.new('RGB', (128, 128), CREAM_COL)
    d = ImageDraw.Draw(img)
    d.ellipse((4, 4, 123, 123), fill=CREAM_COL, outline=TURQ_DARK, width=8)
    for k in range(12):
        a = math.radians(k * 30 - 90)
        x0, y0 = 64 + 44 * math.cos(a), 64 + 44 * math.sin(a)
        x1, y1 = 64 + 52 * math.cos(a), 64 + 52 * math.sin(a)
        d.line((x0, y0, x1, y1), fill=INK, width=3 if k % 3 == 0 else 2)
    # 2:15 hands
    d.line((64, 64, 64 + 26 * math.cos(math.radians(-22)), 64 + 26 * math.sin(math.radians(-22))), fill=INK, width=5)
    d.line((64, 64, 102, 64), fill=INK, width=3)
    d.ellipse((59, 59, 69, 69), fill=ROSE_DARK)
    return p.texture('bs_clock', img)


CLOCK_T = make_clock()

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, wall_tex, holes=()):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, wall_tex, (255, 255, 255), 3.2)
            z = max(z, g1)
    # Cream skirting board and cornice (avoiding openings)
    for z0, z1, col, thick in ((F, F + 0.11, CREAM_TRIM, 0.022), (H - 0.09, H, CREAM_COL, 0.026)):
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
                w0, w1 = sorted((at, at + 0.09 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Vinyl terrazzo floor + doorway threshold extending to outer wall line so no seam shows
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 0.90)
flat(DOOR_RAW[0] - 0.02, FRONT_OUT - 0.06, DOOR_RAW[1] + 0.02, Y0 + 0.02, F, True, FLOOR_T, 0.90)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 2.4, light=1.16)
m.solid((X0 - 0.15, FRONT_OUT - 0.06, F - 0.12), (X1 + 0.15, Y1 + 0.15, F))

front_holes = [(DOOR_LEFT_H, DOOR_RIGHT_H, F, DOOR_RAW[2])] + [(a, b, SILL, HEAD) for a, b in FRONT_WINDOWS]
# West wall & Front wall = SOLID DUSTY ROSE PINK
wall(0, X0, Y0, Y1, 1, PINK_WALL)
wall(1, Y0, X0, X1, 1, PINK_WALL, front_holes)
# North (back) wall & East wall = SOLID SEAFOAM TURQUOISE
wall(1, Y1, X0, X1, -1, TURQ_WALL)
wall(0, X1, Y0, Y1, -1, TURQ_WALL)

solid_wall(0, X0, Y0, Y1, -1)
solid_wall(1, Y0, X0, X1, -1, front_holes)
solid_wall(1, Y1, X0, X1, 1)
solid_wall(0, X1, Y0, Y1, 1)
m.make()

# ---------------------------------------------------------------------------------------------------- windows & double door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
ALUM = (176, 180, 182)


def build_front_window(x0, x1):
    # Outer aluminium/cream storefront frame + vertical center mullion
    def fbox(a0, a1, z0, z1, deep=0.04, col=TURQ_DARK):
        frames.mesh.box((a0, FRONT_GLASS - deep, z0), (a1, FRONT_GLASS + deep, z1), PAINT, col)

    fbox(x0, x1, SILL, SILL + 0.05)
    fbox(x0, x1, HEAD - 0.05, HEAD)
    fbox(x0, x0 + 0.05, SILL, HEAD)
    fbox(x1 - 0.05, x1, SILL, HEAD)
    mid = (x0 + x1) / 2
    fbox(mid - 0.025, mid + 0.025, SILL + 0.05, HEAD - 0.05, deep=0.025, col=ALUM)
    # Clear glass pane
    glass.mesh.face([(x0 + 0.05, FRONT_GLASS, SILL + 0.05), (x1 - 0.05, FRONT_GLASS, SILL + 0.05),
                     (x1 - 0.05, FRONT_GLASS, HEAD - 0.05), (x0 + 0.05, FRONT_GLASS, HEAD - 0.05)],
                    (0, 1, 0), 'a51_glass', (218, 228, 234), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((x0, FRONT_GLASS - 0.02, SILL), (x1, FRONT_GLASS + 0.02, HEAD))
    # Cream interior sill & neat painted exterior sill
    frames.mesh.box((x0 - 0.04, Y0 - 0.01, SILL - 0.04), (x1 + 0.04, Y0 + 0.06, SILL + 0.01), PAINT, CREAM_COL)
    frames.mesh.box((x0 - 0.04, FRONT_OUT - 0.03, SILL - 0.04), (x1 + 0.04, FRONT_OUT + 0.01, SILL + 0.01), PAINT, TURQ_DARK)


for a, b in FRONT_WINDOWS:
    build_front_window(a, b)

# Jamb & transom infill around the double shop_narrow doors (overlap closed leaves by 3 cm cleanly, zero slits/backfaces)
frames.mesh.box((DOOR_RAW[0] - 0.02, FRONT_OUT - 0.01, F - 0.06), (DOOR_LEFT_H + 0.03, Y0 + 0.01, DOOR_RAW[2] + 0.03), PAINT, ALUM, solid=True)
frames.mesh.box((DOOR_RIGHT_H - 0.03, FRONT_OUT - 0.01, F - 0.06), (DOOR_RAW[1] + 0.02, Y0 + 0.01, DOOR_RAW[2] + 0.03), PAINT, ALUM, solid=True)
# Header bar + glazed transom above doors
frames.mesh.box((DOOR_LEFT_H - 0.02, FRONT_OUT - 0.01, DOOR_TOP - 0.03), (DOOR_RIGHT_H + 0.02, Y0 + 0.01, DOOR_TOP + 0.05), PAINT, ALUM, solid=True)
frames.mesh.box((DOOR_LEFT_H - 0.02, FRONT_OUT - 0.01, DOOR_RAW[2] - 0.05), (DOOR_RIGHT_H + 0.02, Y0 + 0.01, DOOR_RAW[2] + 0.03), PAINT, ALUM, solid=True)
# Neat exterior door threshold lip covering cut edge below sill
frames.mesh.box((DOOR_RAW[0] - 0.02, FRONT_OUT - 0.02, F - 0.10), (DOOR_RAW[1] + 0.02, Y0 + 0.02, F + 0.002), PAINT, (128, 128, 130), solid=True)
glass.mesh.face([(DOOR_LEFT_H, FRONT_GLASS, DOOR_TOP + 0.05), (DOOR_RIGHT_H, FRONT_GLASS, DOOR_TOP + 0.05),
                 (DOOR_RIGHT_H, FRONT_GLASS, DOOR_RAW[2] - 0.05), (DOOR_LEFT_H, FRONT_GLASS, DOOR_RAW[2] - 0.05)],
                (0, 1, 0), 'a51_glass', (218, 228, 234), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((DOOR_LEFT_H, FRONT_GLASS - 0.02, DOOR_TOP + 0.05), (DOOR_RIGHT_H, FRONT_GLASS + 0.02, DOOR_RAW[2] - 0.05))
frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging double storefront doors (each 0.95 x 2.10 m)
door_l = p.door('shop_narrow', (DOOR_LEFT_H, FRONT_GLASS + 0.04, F), 0)
door_r = p.door('shop_narrow', (DOOR_RIGHT_H, FRONT_GLASS + 0.04, F), 180)

# Exterior OPEN sign mounted cleanly just above the double door frame (below the parapet, clear of mural!)
_sw, _sh, _sd = 2.34, 0.44, 0.04
_sv = np.array([
    [-_sw / 2, -_sd, 0.0], [_sw / 2, -_sd, 0.0], [_sw / 2, -_sd, _sh], [-_sw / 2, -_sd, _sh],
    [-_sw / 2, 0.01, 0.0], [_sw / 2, 0.01, 0.0], [_sw / 2, 0.01, _sh], [-_sw / 2, 0.01, _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('bs_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*TURQ_DARK, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (DOOR_C, FRONT_OUT, DOOR_RAW[2] + 0.06))

# ---------------------------------------------------------------------------------------------------- cut sanpedbeaut
vis_holes = [((DOOR_RAW[0], FRONT_OUT - 0.08, F - 0.18), (DOOR_RAW[1], Y0 + 0.04, DOOR_RAW[2] + 0.02))]
vis_holes += [((a, FRONT_OUT - 0.04, SILL), (b, Y0 + 0.02, HEAD)) for a, b in FRONT_WINDOWS]
col_holes = [((DOOR_RAW[0], FRONT_OUT - 0.12, F - 0.25), (DOOR_RAW[1], Y0 + 0.04, DOOR_RAW[2] + 0.02))]
col_holes += [((a, FRONT_OUT - 0.08, SILL), (b, Y0 + 0.02, HEAD)) for a, b in FRONT_WINDOWS]

ROOM = ((X0 - 0.02, Y0 - 0.02, F - 0.30), (X1 + 0.02, Y1 + 0.02, H + 0.12))
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
# Reveal frames matching exterior wall texture (start doorway frame 8 cm below F so zero floor flicker!)
for a, b in FRONT_WINDOWS:
    parts.append(cut.frame((a, FRONT_OUT, SILL), (b, Y0, HEAD), 1, 'newcut2_las', uv=0.25))
parts.append(cut.frame((DOOR_RAW[0], FRONT_OUT, F - 0.08), (DOOR_RAW[1], Y0, DOOR_RAW[2]), 1, 'newcut2_las', uv=0.25))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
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


def bulb(mesh, x, y, z, r=0.036):
    """A glowing round Hollywood vanity mirror bulb."""
    mesh.box((x - r, y - r, z - r), (x + r, y + r, z + r), PAINT, (255, 246, 208), light=1.7)


# ---------------------------------------------------------------------------------------------------- 3 HOLLYWOOD STYLING STATIONS (west pink wall)
# Continuous real mirror plane along west wall X0 = -10.40 spanning 3 styling stations
STATION_YS = (-4.25, -2.25, -0.25)
MIR_Y0, MIR_Y1 = -5.15, 0.65
MIR_Z0, MIR_Z1 = F + 0.90, F + 2.12
# Real mirror in world space: bottom-left to bottom-right for someone looking west (-x) into the mirror is MIR_Y0 -> MIR_Y1
p.mirror('salon_mirror', [
    local(X0 + 0.045, MIR_Y0, MIR_Z0),
    local(X0 + 0.045, MIR_Y1, MIR_Z0),
    local(X0 + 0.045, MIR_Y1, MIR_Z1),
    local(X0 + 0.045, MIR_Y0, MIR_Z1),
])

st = sets.Set(p, 'styling_wall', (0, 0, 0), 270, 30)
sm = st.mesh
# Cream frame border around the whole mirror wall + 2 slim vertical dividers between the 3 stations
sm.box((X0, MIR_Y0 - 0.09, MIR_Z0 - 0.09), (X0 + 0.075, MIR_Y1 + 0.09, MIR_Z0), PAINT, CREAM_COL)
sm.box((X0, MIR_Y0 - 0.09, MIR_Z1), (X0 + 0.075, MIR_Y1 + 0.09, MIR_Z1 + 0.09), PAINT, CREAM_COL)
sm.box((X0, MIR_Y0 - 0.09, MIR_Z0), (X0 + 0.075, MIR_Y0, MIR_Z1), PAINT, CREAM_COL)
sm.box((X0, MIR_Y1, MIR_Z0), (X0 + 0.075, MIR_Y1 + 0.09, MIR_Z1), PAINT, CREAM_COL)
for dy in (-3.25, -1.25):
    sm.box((X0, dy - 0.045, MIR_Z0), (X0 + 0.075, dy + 0.045, MIR_Z1), PAINT, CREAM_COL)
# Round glowing Hollywood bulbs around top and sides of each mirror frame
for yc in STATION_YS:
    for by in np.linspace(yc - 0.80, yc + 0.80, 6):
        bulb(sm, X0 + 0.095, by, MIR_Z1 + 0.045, r=0.036)
for dy in (MIR_Y0 - 0.045, -3.25, -1.25, MIR_Y1 + 0.045):
    for bz in np.linspace(MIR_Z0 + 0.14, MIR_Z1 - 0.14, 4):
        bulb(sm, X0 + 0.095, dy, bz, r=0.034)

# Continuous laminate vanity counter shelf with drawers and chrome pulls
sm.box((X0, MIR_Y0 - 0.10, F + 0.72), (X0 + 0.44, MIR_Y1 + 0.10, F + 0.86), PAINT, CREAM_COL)
sm.box((X0, MIR_Y0 - 0.11, F + 0.86), (X0 + 0.46, MIR_Y1 + 0.11, F + 0.90), PAINT, TURQ_COL)
sm.solid((X0, MIR_Y0 - 0.11, F + 0.72), (X0 + 0.46, MIR_Y1 + 0.11, F + 0.90))
# Slim chrome support brackets under counter
for by in (-4.85, -3.25, -1.25, 0.35):
    sm.box((X0, by - 0.025, F + 0.44), (X0 + 0.36, by + 0.025, F + 0.72), STEEL, (168, 174, 178))
# Drawers + chrome pulls + folded towels + spray bottles + comb jars at each station
for i, yc in enumerate(STATION_YS):
    for dy in (-0.42, 0.42):
        sm.box((X0 + 0.44, yc + dy - 0.28, F + 0.745), (X0 + 0.455, yc + dy + 0.28, F + 0.84), PAINT, (224, 216, 200))
        sm.box((X0 + 0.455, yc + dy - 0.08, F + 0.785), (X0 + 0.475, yc + dy + 0.08, F + 0.80), STEEL, (196, 202, 206))
    # Folded turquoise/pink hand towels stacked neatly
    tcol = TURQ_COL if i % 2 == 0 else PINK_COL
    sm.box((X0 + 0.08, yc - 0.66, F + 0.90), (X0 + 0.36, yc - 0.40, F + 0.94), PAINT, tcol)
    sm.box((X0 + 0.10, yc - 0.64, F + 0.94), (X0 + 0.34, yc - 0.42, F + 0.975), PAINT, CREAM_COL)
    # Ceramic comb & brush jar with sticking brushes
    sm.rod((X0 + 0.22, yc + 0.56, F + 0.90), (X0 + 0.22, yc + 0.56, F + 1.03), 0.048, PAINT, TURQ_DARK, sides=8)
    sm.rod((X0 + 0.21, yc + 0.54, F + 0.98), (X0 + 0.24, yc + 0.58, F + 1.13), 0.012, PAINT, (58, 42, 34), sides=6)
    sm.rod((X0 + 0.24, yc + 0.57, F + 0.98), (X0 + 0.19, yc + 0.54, F + 1.11), 0.010, PAINT, ROSE_DARK, sides=6)
    # Dark rubber anti-fatigue mat under each styling chair
    sm.face([(X0 + 0.62, yc - 0.52, F + 0.006), (X0 + 1.66, yc - 0.52, F + 0.006),
             (X0 + 1.66, yc + 0.52, F + 0.006), (X0 + 0.62, yc + 0.52, F + 0.006)],
            (0, 0, 1), RMAT_T, fit=True)
    # Rolling stylist trolley cart beside station #1 and #3 (keeps clear of doorway and chair swings)
    if i == 1:
        tx, ty = X0 + 0.56, -1.25
        sm.box((tx - 0.18, ty - 0.24, F + 0.80), (tx + 0.18, ty + 0.24, F + 0.84), STEEL, (64, 68, 72))
        sm.box((tx - 0.18, ty - 0.24, F + 0.44), (tx + 0.18, ty + 0.24, F + 0.47), STEEL, (64, 68, 72))
        for dx in (-0.15, 0.15):
            for dy in (-0.21, 0.21):
                sm.rod((tx + dx, ty + dy, F + 0.04), (tx + dx, ty + dy, F + 0.80), 0.014, STEEL, (182, 186, 190), sides=6)
        sm.box((tx - 0.10, ty - 0.14, F + 0.84), (tx + 0.10, ty + 0.08, F + 0.90), PAINT, (238, 226, 200))  # perm roller tray
        sm.rod((tx + 0.06, ty + 0.14, F + 0.84), (tx + 0.06, ty + 0.14, F + 1.00), 0.032, PAINT, PINK_COL, sides=8)  # spray bottle
        sm.solid((tx - 0.18, ty - 0.24, F), (tx + 0.18, ty + 0.24, F + 0.90))

sm.make()

# Real GTA SA salon props on the styling counters + 3 barber/styling chairs (2343 front is +x -> facing=90 puts +x to -x, facing mirror!)
for i, yc in enumerate(STATION_YS):
    prop(2343, X0 + 1.15, yc, 90, z=F)
    # Real hairspray cans, cream jar & blow dryer on the vanity shelf
    prop(2749, X0 + 0.22, yc + 0.30, 0, z=F + 0.90, collide=False)
    prop(2752, X0 + 0.30, yc + 0.40, 20, z=F + 0.90, collide=False)
    prop(2751, X0 + 0.24, yc - 0.24, 0, z=F + 0.90, collide=False)
    if i != 1:
        prop(2750, X0 + 0.26, yc - 0.04, 90, z=F + 0.90, collide=False)

# ---------------------------------------------------------------------------------------------------- ROW OF 3 HOOD DRYERS (back turquoise wall)
# Iconic 1992 row of 3 retro dome hood dryers with wheeled chrome stands + dusty-rose cushioned chairs facing -y (south, into room)
DRYER_XS = (-6.25, -4.90, -3.55)
DRYER_Y = Y1 - 0.68
dr = sets.Set(p, 'hood_dryers', (0, 0, 0), 270, 40)
dm_ = dr.mesh

for i, dx in enumerate(DRYER_XS):
    # Wheeled star base + chrome telescoping column behind chair
    for ang in (0, 72, 144, 216, 288):
        ar = math.radians(ang)
        dm_.rod((dx, Y1 - 0.22, F + 0.06), (dx + 0.24 * math.cos(ar), Y1 - 0.22 + 0.24 * math.sin(ar), F + 0.04), 0.014, STEEL, (186, 190, 194), sides=6)
        dm_.rod((dx + 0.24 * math.cos(ar), Y1 - 0.22 + 0.24 * math.sin(ar), F), (dx + 0.24 * math.cos(ar), Y1 - 0.22 + 0.24 * math.sin(ar), F + 0.045), 0.022, PAINT, (44, 44, 48), sides=6)
    dm_.rod((dx, Y1 - 0.22, F + 0.06), (dx, Y1 - 0.22, F + 1.66), 0.028, STEEL, (194, 198, 204), sides=8)
    # Angled swan-neck arm reaching forward over seated customer's head
    dm_.rod((dx, Y1 - 0.22, F + 1.66), (dx, DRYER_Y + 0.08, F + 1.80), 0.024, STEEL, (194, 198, 204), sides=8)
    # Classic dome hair dryer hood (slightly tilted forward with recessed dark visor interior, high enough to slide in cleanly!)
    hood_col = (242, 232, 218) if i % 2 == 0 else (238, 210, 216)
    dm_.rod((dx, DRYER_Y + 0.14, F + 1.74), (dx, DRYER_Y - 0.02, F + 1.62), 0.21, PAINT, hood_col, sides=12, end_radius=0.25)
    dm_.rod((dx, DRYER_Y + 0.14, F + 1.74), (dx, DRYER_Y + 0.22, F + 1.80), 0.13, PAINT, hood_col, sides=12)
    # Tinted outer visor rim + dark recessed interior shadow circle so the hood reads clearly as open/hollow
    dm_.rod((dx, DRYER_Y - 0.02, F + 1.62), (dx, DRYER_Y - 0.10, F + 1.57), 0.252, PAINT, (152, 126, 118), sides=12, end_radius=0.24)
    dm_.rod((dx, DRYER_Y - 0.09, F + 1.575), (dx, DRYER_Y - 0.105, F + 1.565), 0.20, PAINT, (64, 52, 50), sides=12, end_radius=0.19)
    # Timer control knob box on right side of column
    dm_.box((dx + 0.04, Y1 - 0.29, F + 1.32), (dx + 0.15, Y1 - 0.15, F + 1.48), PAINT, (230, 224, 212))
    dm_.rod((dx + 0.095, Y1 - 0.29, F + 1.40), (dx + 0.095, Y1 - 0.315, F + 1.40), 0.022, PAINT, ROSE_DARK, sides=8)

    # Cushioned dusty-rose vinyl salon dryer chair (facing -y / into room!)
    dm_.box((dx - 0.28, DRYER_Y - 0.24, F + 0.42), (dx + 0.28, DRYER_Y + 0.24, F + 0.50), PAINT, ROSE_DARK)  # seat cushion
    dm_.box((dx - 0.27, DRYER_Y + 0.18, F + 0.50), (dx + 0.27, DRYER_Y + 0.28, F + 0.96), PAINT, ROSE_DARK)  # backrest
    dm_.box((dx - 0.33, DRYER_Y - 0.20, F + 0.62), (dx - 0.27, DRYER_Y + 0.22, F + 0.68), PAINT, (58, 52, 54))  # left armrest
    dm_.box((dx + 0.27, DRYER_Y - 0.20, F + 0.62), (dx + 0.33, DRYER_Y + 0.22, F + 0.68), PAINT, (58, 52, 54))  # right armrest
    # Chrome tubular chair legs
    for lx in (-0.25, 0.25):
        for ly in (-0.18, 0.18):
            dm_.rod((dx + lx, DRYER_Y + ly, F), (dx + lx, DRYER_Y + ly, F + 0.42), 0.018, STEEL, (186, 190, 194), sides=6)
    # Realistic collisions: seat base, backrest, and stand behind chair (keeps seat front clear for seats check!)
    dm_.solid((dx - 0.33, DRYER_Y - 0.24, F), (dx + 0.33, DRYER_Y + 0.24, F + 0.50))
    dm_.solid((dx - 0.33, DRYER_Y + 0.18, F + 0.50), (dx + 0.33, DRYER_Y + 0.28, F + 0.96))
    dm_.solid((dx - 0.22, Y1 - 0.36, F), (dx + 0.22, Y1, F + 1.72))

# Small side table beside dryer #3 with stacked hair magazines & coffee mug
ST_X, ST_Y = -2.42, Y1 - 0.58
dm_.box((ST_X - 0.26, ST_Y - 0.22, F + 0.52), (ST_X + 0.26, ST_Y + 0.22, F + 0.56), PAINT, CREAM_COL)
for lx in (-0.22, 0.22):
    for ly in (-0.18, 0.18):
        dm_.rod((ST_X + lx, ST_Y + ly, F), (ST_X + lx, ST_Y + ly, F + 0.52), 0.016, STEEL, (182, 186, 190), sides=6)
dm_.box((ST_X - 0.16, ST_Y - 0.12, F + 0.56), (ST_X + 0.04, ST_Y + 0.12, F + 0.578), MAG_TS[0], (255, 255, 255), fit=True)
dm_.box((ST_X - 0.12, ST_Y - 0.10, F + 0.578), (ST_X + 0.08, ST_Y + 0.14, F + 0.594), MAG_TS[2], (255, 255, 255), fit=True)
dm_.solid((ST_X - 0.26, ST_Y - 0.22, F), (ST_X + 0.26, ST_Y + 0.22, F + 0.56))
dm_.make()
sets.cup(p, (ST_X + 0.16, ST_Y - 0.08, F + 0.56), 270, PINK_COL, mug=True, seed=42)

# ---------------------------------------------------------------------------------------------------- DOUBLE SHAMPOO STATION (back-left)
SH_X0, SH_X1 = -9.25, -7.25
sh = sets.Set(p, 'shampoo_station', (0, 0, 0), 270, 45)
shm = sh.mesh
shm.box((SH_X0, Y1 - 0.58, F), (SH_X1, Y1 - 0.02, F + 0.86), PAINT, CREAM_COL)
shm.box((SH_X0, Y1 - 0.59, F), (SH_X1, Y1 - 0.56, F + 0.10), PAINT, TURQ_DARK)
shm.box((SH_X0 - 0.02, Y1 - 0.62, F + 0.86), (SH_X1 + 0.02, Y1 - 0.02, F + 0.91), PAINT, (216, 210, 198))
# Two deep dark ceramic shampoo bowls with neck cutout & chrome taps
for bx in (-8.72, -7.78):
    shm.box((bx - 0.28, Y1 - 0.54, F + 0.86), (bx + 0.28, Y1 - 0.10, F + 0.94), PAINT, (44, 46, 50))
    shm.rod((bx, Y1 - 0.32, F + 0.94), (bx, Y1 - 0.32, F + 0.946), 0.036, STEEL, (168, 172, 176), sides=8)
    # Reclining wash chair right in front of each basin (facing -y / away from bowl? Wait: in wash station client reclines back into bowl -> facing -y!)
    shm.box((bx - 0.26, Y1 - 1.18, F + 0.42), (bx + 0.26, Y1 - 0.66, F + 0.49), PAINT, (64, 118, 116))
    shm.box((bx - 0.26, Y1 - 0.72, F + 0.49), (bx + 0.26, Y1 - 0.60, F + 0.82), PAINT, (64, 118, 116))
    for lx in (-0.22, 0.22):
        for ly in (-1.12, -0.74):
            shm.rod((bx + lx, Y1 + ly, F), (bx + lx, Y1 + ly, F + 0.42), 0.018, STEEL, (186, 190, 194), sides=6)
# Wall shelf above shampoo bowls with folded towels and pump bottles
shm.box((SH_X0 + 0.06, Y1 - 0.30, F + 1.56), (SH_X1 - 0.06, Y1 - 0.02, F + 1.60), PAINT, CREAM_COL)
for sdx in (-8.88, -7.62):
    shm.box((sdx - 0.025, Y1 - 0.24, F + 1.44), (sdx + 0.025, Y1 - 0.02, F + 1.56), STEEL, (168, 174, 178))
for tx, col in ((-8.95, PINK_COL), (-8.52, CREAM_COL), (-8.08, PINK_COL)):
    shm.box((tx - 0.16, Y1 - 0.26, F + 1.60), (tx + 0.16, Y1 - 0.05, F + 1.66), PAINT, col)
    shm.box((tx - 0.15, Y1 - 0.25, F + 1.66), (tx + 0.15, Y1 - 0.06, F + 1.71), PAINT, TURQ_COL)
for bx, col in ((-7.62, (198, 96, 118)), (-7.46, (74, 150, 146)), (-7.30, (218, 174, 82))):
    shm.rod((bx, Y1 - 0.15, F + 1.60), (bx, Y1 - 0.15, F + 1.80), 0.042, PAINT, col, sides=8)
    shm.rod((bx, Y1 - 0.15, F + 1.80), (bx, Y1 - 0.15, F + 1.85), 0.015, PAINT, CREAM_COL, sides=6)
# Broom leaning quietly in the back-left corner
shm.rod((-9.88, Y1 - 0.24, F + 0.08), (-9.68, Y1 - 0.08, F + 1.48), 0.015, WOOD, (186, 148, 98), sides=6)
shm.box((-9.98, Y1 - 0.30, F), (-9.78, Y1 - 0.18, F + 0.14), PAINT, (184, 166, 116))
shm.solid((SH_X0, Y1 - 1.22, F), (SH_X1, Y1, F + 0.96))
shm.make()
for bx in (-8.72, -7.78):
    sets.tap(p, (bx, Y1 - 0.12, F + 0.91), 270, seed=46)

# ---------------------------------------------------------------------------------------------------- NAIL TABLE (central manicure station)
NT_X, NT_Y = -5.45, -2.05
nt = sets.Set(p, 'nail_table', (0, 0, 0), 270, 50)
nm = nt.mesh
# Slim cream/pink laminate manicure tabletop (1.28 x 0.48 m, 0.75 m high)
nm.box((NT_X - 0.64, NT_Y - 0.24, F + 0.71), (NT_X + 0.64, NT_Y + 0.24, F + 0.75), PAINT, CREAM_COL)
nm.box((NT_X - 0.65, NT_Y - 0.25, F + 0.73), (NT_X + 0.65, NT_Y + 0.25, F + 0.755), PAINT, PINK_COL)
# Side drawer pedestals
for sx in (-0.48, 0.48):
    nm.box((NT_X + sx - 0.14, NT_Y - 0.20, F + 0.04), (NT_X + sx + 0.14, NT_Y + 0.20, F + 0.71), PAINT, (230, 224, 212))
    nm.box((NT_X + sx - 0.13, NT_Y - 0.21, F + 0.50), (NT_X + sx + 0.13, NT_Y - 0.195, F + 0.66), PAINT, TURQ_COL)
    nm.box((NT_X + sx - 0.13, NT_Y - 0.21, F + 0.30), (NT_X + sx + 0.13, NT_Y - 0.195, F + 0.46), PAINT, TURQ_COL)
# Padded pink wrist rest cushion in the center
nm.box((NT_X - 0.18, NT_Y - 0.06, F + 0.755), (NT_X + 0.18, NT_Y + 0.06, F + 0.805), PAINT, ROSE_DARK)
# Tiny nail polish bottles in a neat row
polishes = [(214, 58, 92), (242, 134, 156), (176, 42, 62), (104, 174, 170), (228, 178, 198), (156, 72, 138)]
for i, pcol in enumerate(polishes):
    px = NT_X - 0.50 + i * 0.055
    nm.box((px - 0.016, NT_Y + 0.08, F + 0.755), (px + 0.016, NT_Y + 0.115, F + 0.80), PAINT, pcol)
    nm.rod((px, NT_Y + 0.097, F + 0.80), (px, NT_Y + 0.097, F + 0.835), 0.009, PAINT, (38, 36, 38), sides=6)
# Cotton ball jar + polish remover bottle
nm.rod((NT_X + 0.40, NT_Y + 0.06, F + 0.755), (NT_X + 0.40, NT_Y + 0.06, F + 0.865), 0.045, PAINT, (240, 238, 234), sides=8)
nm.rod((NT_X + 0.40, NT_Y + 0.06, F + 0.865), (NT_X + 0.40, NT_Y + 0.06, F + 0.885), 0.048, STEEL, (198, 202, 206), sides=8)
nm.rod((NT_X + 0.52, NT_Y - 0.02, F + 0.755), (NT_X + 0.52, NT_Y - 0.02, F + 0.88), 0.030, PAINT, (218, 236, 236), sides=8)
# Articulated chrome manicure desk lamp on left edge
nm.rod((NT_X - 0.54, NT_Y - 0.14, F + 0.755), (NT_X - 0.54, NT_Y - 0.14, F + 0.78), 0.065, STEEL, (186, 190, 196), sides=8)
nm.rod((NT_X - 0.54, NT_Y - 0.14, F + 0.78), (NT_X - 0.40, NT_Y - 0.08, F + 1.08), 0.012, STEEL, (194, 198, 204), sides=6)
nm.box((NT_X - 0.42, NT_Y - 0.12, F + 1.05), (NT_X - 0.14, NT_Y - 0.02, F + 1.10), PAINT, CREAM_COL, light=1.45)
nm.solid((NT_X - 0.64, NT_Y - 0.24, F), (NT_X + 0.64, NT_Y + 0.24, F + 0.76))
nm.make()

# Two facing salon chairs at the nail table (1720 front is -y: north chair facing 270=-y, south chair facing 90=+y)
prop(1720, NT_X, NT_Y + 0.72, 270)
prop(1720, NT_X, NT_Y - 0.72, 90)

# ---------------------------------------------------------------------------------------------------- WIG HEADS & BEAUTY SUPPLY DISPLAY (east turquoise wall)
# Stepped turquoise & cream cabinet holding 5 sculpted wig heads + labelled salon bottles
wg = sets.Set(p, 'wig_display', (0, 0, 0), 270, 60)
wm = wg.mesh
WY0, WY1 = -1.65, 1.05
wm.box((X1 - 0.44, WY0, F), (X1 - 0.02, WY1, F + 0.92), PAINT, CREAM_COL)
wm.box((X1 - 0.46, WY0, F), (X1 - 0.43, WY1, F + 0.10), PAINT, TURQ_DARK)
wm.box((X1 - 0.46, WY0 - 0.02, F + 0.92), (X1 - 0.02, WY1 + 0.02, F + 0.96), PAINT, PINK_COL)
# Upper wall shelves for beauty supply bottles & wig heads
for sz in (F + 1.38, F + 1.84):
    wm.box((X1 - 0.36, WY0 + 0.02, sz), (X1 - 0.02, WY1 - 0.02, sz + 0.04), PAINT, CREAM_COL)
    for by in (WY0 + 0.12, (WY0 + WY1) / 2, WY1 - 0.12):
        wm.box((X1 - 0.30, by - 0.025, sz - 0.12), (X1 - 0.02, by + 0.025, sz), STEEL, (168, 174, 178))

# 5 sculpted Wig Heads on turned wooden/cream mannequin stands along the counter top (F+0.96)
wig_styles = [
    (-1.25, (36, 26, 24), 'afro', (206, 166, 134)),
    (-0.78, (128, 54, 34), 'bob', (224, 188, 158)),
    (-0.30, (198, 150, 82), 'perm', (232, 200, 172)),
    (0.18, (42, 28, 24), 'braids', (168, 118, 86)),
    (0.66, (88, 44, 30), 'flip', (214, 172, 140)),
]
for wy, hcol, style, skin in wig_styles:
    wx = X1 - 0.24
    # Pedestal stand
    wm.rod((wx, wy, F + 0.96), (wx, wy, F + 0.985), 0.072, PAINT, CREAM_COL, sides=8)
    wm.rod((wx, wy, F + 0.985), (wx, wy, F + 1.13), 0.020, WOOD, (178, 138, 92), sides=6)
    # Styrofoam head & neck
    wm.rod((wx, wy, F + 1.11), (wx, wy, F + 1.17), 0.048, PAINT, skin, sides=8)
    wm.rod((wx, wy, F + 1.17), (wx, wy, F + 1.34), 0.078, PAINT, skin, sides=10, end_radius=0.068)
    # Sculpted wig hairstyles (slightly fuller so they read clearly across the salon)
    if style == 'afro':
        wm.rod((wx, wy, F + 1.24), (wx, wy, F + 1.41), 0.145, PAINT, hcol, sides=10, end_radius=0.112)
    elif style == 'bob':
        wm.rod((wx + 0.01, wy, F + 1.17), (wx, wy, F + 1.37), 0.110, PAINT, hcol, sides=10, end_radius=0.100)
        wm.box((wx - 0.045, wy - 0.108, F + 1.14), (wx + 0.095, wy + 0.108, F + 1.30), PAINT, hcol)
    elif style == 'perm':
        for dy, dz in [(-0.07, 0.04), (0.07, 0.04), (0, 0.10), (-0.06, -0.02), (0.06, -0.02), (0, -0.04)]:
            wm.rod((wx + 0.02, wy + dy, F + 1.25 + dz), (wx + 0.02, wy + dy, F + 1.33 + dz), 0.064, PAINT, hcol, sides=8)
    elif style == 'braids':
        wm.rod((wx, wy, F + 1.25), (wx, wy, F + 1.38), 0.098, PAINT, hcol, sides=10)
        for by in (-0.07, -0.035, 0.0, 0.035, 0.07):
            wm.rod((wx + 0.055, wy + by, F + 1.05), (wx + 0.042, wy + by, F + 1.29), 0.018, PAINT, hcol, sides=6)
    else:  # flip
        wm.rod((wx + 0.01, wy, F + 1.21), (wx, wy, F + 1.38), 0.106, PAINT, hcol, sides=10)
        wm.box((wx - 0.025, wy - 0.118, F + 1.12), (wx + 0.102, wy + 0.118, F + 1.22), PAINT, hcol)

# Beauty supply bottles & jars on the two upper shelves (clean custom non-brand labels!)
bottle_cols = [(198, 96, 118), (74, 150, 146), (218, 174, 82), (124, 98, 160)]
for sz in (F + 1.42, F + 1.88):
    for j, by in enumerate(np.linspace(WY0 + 0.18, WY1 - 0.18, 9)):
        u0 = (j % 4) * 0.25
        h = 0.20 + (j % 3) * 0.03
        bcol = bottle_cols[j % 4]
        wm.box((X1 - 0.24, by - 0.045, sz), (X1 - 0.14, by + 0.045, sz + h), PAINT, bcol)
        wm.face([(X1 - 0.242, by + 0.042, sz + 0.02), (X1 - 0.242, by - 0.042, sz + 0.02),
                 (X1 - 0.242, by - 0.042, sz + h - 0.02), (X1 - 0.242, by + 0.042, sz + h - 0.02)],
                (-1, 0, 0), LABELS_T, (255, 255, 255), uv=[(u0, 1), (u0 + 0.25, 1), (u0 + 0.25, 0), (u0, 0)])
        wm.rod((X1 - 0.19, by, sz + h), (X1 - 0.19, by, sz + h + 0.028), 0.022, PAINT, CREAM_COL, sides=6)

wm.solid((X1 - 0.46, WY0, F), (X1, WY1, F + 2.15))
wm.make()

# ---------------------------------------------------------------------------------------------------- RECEPTION COUNTER & LOUD RADIO (east side near door)
RC_X = -1.05
RC_Y0, RC_Y1 = -4.55, -2.35
rc = sets.Set(p, 'reception_desk', (0, 0, 0), 270, 70)
rm = rc.mesh
rm.box((RC_X - 0.28, RC_Y0, F), (RC_X + 0.28, RC_Y1, F + 0.90), PAINT, CREAM_COL)
rm.box((RC_X - 0.29, RC_Y0, F), (RC_X - 0.27, RC_Y1, F + 0.10), PAINT, TURQ_DARK)
rm.box((RC_X - 0.295, RC_Y0 + 0.06, F + 0.44), (RC_X - 0.275, RC_Y1 - 0.06, F + 0.62), PAINT, PINK_COL)
rm.box((RC_X - 0.32, RC_Y0 - 0.03, F + 0.90), (RC_X + 0.32, RC_Y1 + 0.03, F + 0.945), PAINT, (228, 220, 206))
# Appointment book, tip jar, business card stack
rm.box((RC_X - 0.12, -3.55, F + 0.945), (RC_X + 0.18, -3.18, F + 0.975), PAINT, TURQ_DARK)
rm.box((RC_X - 0.10, -3.52, F + 0.975), (RC_X + 0.16, -3.21, F + 0.985), PAINT, CREAM_COL)
rm.vessel((RC_X - 0.14, -3.80, F + 0.945), 0.12, 0.055, 0.008, 0.03, (230, 238, 238), (118, 168, 118))  # tip jar
rm.box((RC_X - 0.16, -3.02, F + 0.945), (RC_X - 0.04, -2.92, F + 0.975), PAINT, PINK_COL)  # cards
rm.solid((RC_X - 0.32, RC_Y0 - 0.03, F), (RC_X + 0.32, RC_Y1 + 0.03, F + 0.95))
rc.occupies((RC_X - 0.32, RC_Y0 - 0.03, F), (RC_X + 0.32, RC_Y1 + 0.03, F + 1.25))
rm.make()

# Cash register (2422 cj_ff_till, keys at +y -> facing=180 puts keys toward +x clerk!)
prop(2422, RC_X + 0.04, -3.98, 180, z=F + 0.945, collide=False)
sets.telephone(p, (RC_X + 0.06, -3.02, F + 0.945), 0, (58, 56, 58), seed=71)
sets.cup(p, (RC_X + 0.16, -4.34, F + 0.945), 180, TURQ_COL, mug=True, seed=72)

# LOUD RETRO BOOMBOX RADIO (2226 low_hi_fi_3) playing Bounce FM!
RADIO_POS = (RC_X - 0.02, -2.58, F + 0.945)
prop(2226, RADIO_POS[0], RADIO_POS[1], 180, z=RADIO_POS[2], collide=False)
music.add(p, 'radio', (RADIO_POS[0] - 0.16, RADIO_POS[1], RADIO_POS[2] + 0.18), 'Bounce FM', hours=(9, 20), volume=0.72, reach=18.0)

# ---------------------------------------------------------------------------------------------------- SUNNY WAITING BENCH & HAIR MAGAZINES (under Window 2)
wt = sets.Set(p, 'waiting_area', (0, 0, 0), 270, 80)
wmm = wt.mesh
# Low turquoise vinyl waiting bench right under front Window 2 (height 0.78 m < window sill 0.88 m!)
BX0, BX1, BY0, BY1 = -6.30, -4.45, Y0 + 0.10, Y0 + 0.62
wmm.box((BX0, BY0, F + 0.38), (BX1, BY1, F + 0.46), PAINT, TURQ_COL)
wmm.box((BX0, BY0, F + 0.46), (BX1, BY0 + 0.10, F + 0.78), PAINT, TURQ_COL)
for lx in (BX0 + 0.08, BX1 - 0.08):
    for ly in (BY0 + 0.08, BY1 - 0.08):
        wmm.rod((lx, ly, F), (lx, ly, F + 0.38), 0.02, STEEL, (186, 190, 194), sides=6)
wmm.solid((BX0, BY0, F), (BX1, BY1, F + 0.78))

# Low cream/rose-trimmed coffee table in front of bench with fanned 1992 hair magazines!
CT_X, CT_Y = -5.38, Y0 + 1.15
wmm.box((CT_X - 0.48, CT_Y - 0.27, F + 0.42), (CT_X + 0.48, CT_Y + 0.27, F + 0.46), PAINT, ROSE_DARK)
wmm.box((CT_X - 0.44, CT_Y - 0.23, F + 0.455), (CT_X + 0.44, CT_Y + 0.23, F + 0.465), PAINT, CREAM_COL)
for lx in (-0.40, 0.40):
    for ly in (-0.20, 0.20):
        wmm.rod((CT_X + lx, CT_Y + ly, F), (CT_X + lx, CT_Y + ly, F + 0.42), 0.018, STEEL, (186, 190, 194), sides=6)
# 4 fanned hair magazines lying naturally on the coffee table
mag_pos = [(-0.26, -0.02, 0.010, MAG_TS[0]), (-0.08, 0.05, 0.018, MAG_TS[1]),
           (0.12, -0.04, 0.012, MAG_TS[2]), (0.28, 0.04, 0.022, MAG_TS[3])]
for mdx, mdy, mz, mt in mag_pos:
    wmm.box((CT_X + mdx - 0.10, CT_Y + mdy - 0.12, F + 0.465 + mz - 0.008),
            (CT_X + mdx + 0.10, CT_Y + mdy + 0.12, F + 0.465 + mz), mt, (255, 255, 255), fit=True)
wmm.solid((CT_X - 0.48, CT_Y - 0.27, F), (CT_X + 0.48, CT_Y + 0.27, F + 0.47))
wmm.make()

# ---------------------------------------------------------------------------------------------------- WALL ART, CLOCK, PLANTS, BINS, MAT
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign_' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.025, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# Price list board on east turquoise wall behind reception clerk (512x512 square aspect!)
hang(X1 - 0.005, -3.45, F + 1.82, 180, PRICE_T, 1.12, 1.12, 'prices')
# Vintage 1992 hairstyle poster chart above the hood dryers (512x512 square aspect!)
hang(-4.90, Y1 - 0.005, F + 2.38, 270, CHART_T, 1.24, 1.24, 'chart')
# The ONE small joke note taped beside the hood dryers (slightly tilted!)
hang(-2.72, Y1 - 0.005, F + 1.72, 270, GOSSIP_T, 0.56, 0.35, 'gossip', tilt=-3.5)
# Wall clock above the doorway inside
hang(DOOR_C, Y0 + 0.005, F + 2.74, 90, CLOCK_T, 0.42, 0.42, 'clock')

# Potted plants & small wastebins (Set.game rests model bottom directly on z=F!)
prop(2253, -0.10, -5.50, 0, z=F)     # front-right corner
prop(2244, -0.95, 0.95, 45, z=F)     # back-right corner beside wig display
prop(2253, -9.85, 0.85, 110, z=F)    # back-left corner near shampoo
prop(2613, X0 + 0.38, -5.45, 0, z=F)        # small salon bin near styling chair 1
prop(2613, -6.28, -2.05, 0, z=F)            # tiny bin tucked beside nail table

# Ribbed salon doormat inside the double door
mats = sets.Set(p, 'doormat', (0, 0, 0), 270, 90)
mats.mesh.face([(DOOR_C - 0.92, Y0 + 0.04, F + 0.006), (DOOR_C + 0.92, Y0 + 0.04, F + 0.006),
                (DOOR_C + 0.92, Y0 + 0.88, F + 0.006), (DOOR_C - 0.92, Y0 + 0.88, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Sleek flush round frosted-opal ceiling lights (no cords, classic 1992 strip-mall salon ceiling!)
cl = sets.Set(p, 'ceiling_lights', (0, 0, 0), 270, 95)
clm = cl.mesh
for lx in (-8.30, -5.00, -1.70):
    for ly in (-4.10, -0.75):
        clm.rod((lx, ly, H - 0.04), (lx, ly, H - 0.005), 0.25, STEEL, (192, 196, 200), sides=12)
        clm.rod((lx, ly, H - 0.14), (lx, ly, H - 0.04), 0.21, PAINT, (255, 248, 226), sides=12, end_radius=0.23)
clm.make()

# ---------------------------------------------------------------------------------------------------- PEOPLE (4 locals + dynamic shoppers)
CLERK = (-0.22, -3.45)
PAY = (-1.85, -3.45)
NODES = [
    (DOOR_C, -7.25),          # 1 street outside door
    (DOOR_C, -4.55),          # 2 inside entrance
    (-2.45, -3.45),           # 3 reception aisle
    (PAY[0], PAY[1]),         # 4 pay spot
    (-3.20, -1.00),           # 5 near dryers
    (-4.20, -3.65),           # 6 front center aisle (clear of nail table)
    (-7.45, -2.25),           # 7 styling aisle
    (-1.45, -0.35),           # 8 wig display browse spot
    (-7.45, -0.25),           # 9 back styling / shampoo aisle
    (-7.35, -3.65),           # 10 walkway south of nail table
]
LINKS = '1-2,2-3,3-4,3-5,2-6,6-10,10-7,3-8,5-8,7-9,5-9'
# Exits tucked close beside the exterior wall far past the windows (out of sight from inside, legs < 20 m!)
EXITS = [(-17.5, -6.95), (12.5, -6.95)]
SPOTS = [(4, 0), (8, 0), (5, 90), (7, 180)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.BeautyLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.BeautyLS]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=148, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (box, ANGLE % 360, node(-5.20, -2.30), *local(*CLERK, F + 1.0), turn(90), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(270))

# 3 women inside: 2 regulars seated under the hood dryers talking, 1 young woman seated at the nail table!
# Building rotated -180 deg: world heading 0 deg (north) = building -y (toward street/door). So turn(180) = world 0 = facing -y!
CROWD = [
    (9, (DRYER_XS[0], DRYER_Y - 0.14), 205, 'PED, SEAT_idle'),   # seated under dryer #1, angled toward dryer #2 to talk
    (38, (DRYER_XS[1], DRYER_Y - 0.14), 155, 'PED, SEAT_idle'),  # seated under dryer #2, angled toward dryer #1 to talk
    (41, (NT_X, NT_Y + 0.56), 180, 'PED, SEAT_idle'),            # seated at nail table facing -y (south toward table)
]
p.ini += '\n[Crowd.BeautyLS]\nRadius=45\nCenter=%s\n' % node(-5.20, -2.30) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_C, -8.50, F + 0.4)
p.opening((DOOR_LEFT_H + 0.03, FRONT_OUT, F), (DOOR_RIGHT_H - 0.03, Y0, DOOR_TOP - 0.03), axis=1)
p.opening((DOOR_LEFT_H, FRONT_OUT, DOOR_TOP + 0.05), (DOOR_RIGHT_H, Y0, DOOR_RAW[2] - 0.05), axis=1)
for a, b in FRONT_WINDOWS:
    p.opening((a, FRONT_OUT, SILL), (b, Y0, HEAD), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (DOOR_C, -4.55),
    'reception checkout': PAY,
    'behind reception': CLERK,
    'hood dryers': (-4.90, -0.55),
    'styling chair 1': (-7.95, -4.25),
    'styling chair 2': (-7.95, -2.25),
    'styling chair 3': (-7.95, -0.25),
    'shampoo bowls': (-8.25, -0.25),
    'nail table': (NT_X, NT_Y - 1.35),
    'wig display': (-1.15, -0.35),
    'waiting bench': (-5.38, -4.10),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_C, -4.55, F + 1.65), (-2.2, -3.45, F + 1.65), (-4.5, -3.45, F + 1.65),
    (-7.4, -4.25, F + 1.65), (-7.4, -2.25, F + 1.65), (-7.4, -0.25, F + 1.65),
    (-4.9, -0.55, F + 1.65), (-1.4, -0.35, F + 1.65), (-3.2, -1.0, F + 1.65),
    (-7.8, -0.9, F + 1.65), (-5.4, -3.9, F + 1.65), (-2.4, -1.5, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-5.0, -21.5, F + 2.6), (-5.0, FRONT_OUT, F + 2.2), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-5.0, -2.35, F + 15.8), (-5.0, -2.32, F), (1280, 800), 50, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-2.48, -5.25, F + 1.68), (-6.65, -0.45, F + 1.25), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-8.25, -4.85, F + 1.68), (-1.65, -0.60, F + 1.25), (1280, 800), 82)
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
