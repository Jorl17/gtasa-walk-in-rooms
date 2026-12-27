"""Meridian Casting in Los Santos: the south bungalow of studoff_law (studio lot off Vinewood/Market).

A 1992 small independent film casting office with clean beige berber carpet, warm taupe-cream painted plaster walls,
two large real rehearsal mirrors, a waiting row of five chairs with hopeful actors holding headshots and portfolios,
a full south-wall gallery of 24 framed black-and-white and sepia actor headshots rendered from real San Andreas faces,
a corkboard call sheet, a curved seamless grey paper cyclorama backdrop with gaffer-tape T-mark, a 1992 VHS camcorder
on a telescoping tripod, two barn-door Fresnel studio spotlights, a clapperboard on an apple box, and a tired casting
director behind a tempered-glass desk.

The north door (alleydoor4 on the open concrete ramp) and all six painted windows (four north, two west) are real and
cut to match studoff_law exactly. The east and south walls face the solid studio lot perimeter wall and stay closed.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

import assets
import cut
import dff
import pictures
import scene
import sets
import txd
from place import Place

p = Place('CastingLS', 'studoff_law', (919, -1292), 102280, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of studoff_law (aligned with world axes, angle 0.0 deg):
# South wing outer walls: x = -4.438..10.820, y = -13.914..-6.422, roof soffit bottom at z = 1.164.
# Concrete door landing outside: y = -6.633..-3.781, z = -1.836. Courtyard asphalt: z = -2.383.
F, H = -1.78, 1.08                      # 5.6 cm above concrete landing (-1.836), 60 cm above asphalt; 2.86 m ceiling
X0, X1 = -4.22, 10.60                   # inner faces (14.82 m wide)
Y0, Y1 = -13.70, -6.62                  # inner faces (7.08 m deep)
PART_X0, PART_X1 = 3.55, 3.71           # studio partition wall separating waiting lobby from casting stage
PART_DOOR_Y0, PART_DOOR_Y1 = -8.70, -7.81   # 0.89 m soundproof office doorway (30 cm clear of front door swing!)
PART_DOOR_Z1 = F + 2.07                     # 2.07 m clear opening height for 'office' door

# Exact painted door (alleydoor4, recessed at y = -6.633) and window bounds measured from studoff_law UVs:
DOOR_RAW = (2.125, 3.516, 0.297)
DOOR_C = 2.82
DOOR = (DOOR_C - 0.445, DOOR_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening; top 0.29 matches raw 0.297

N_SILL, N_HEAD, N_GLASS = -0.745, 0.667, -6.50
NORTH_WINDOWS = ((-3.774, -1.959), (0.039, 1.854), (3.852, 5.667), (7.665, 9.480))

W_SILL, W_HEAD, W_GLASS = -1.034, 0.599, -4.34
WEST_WINDOWS = ((-12.600, -11.220), (-8.679, -7.299))

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign_tex(name, size, background, texts, border=None, face='arialbd', border_w=None):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        bw = border_w if border_w is not None else max(3, h // 32)
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=bw)
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (242, 236, 224)
PLASTER_COL = (226, 218, 204)
CHARCOAL = (44, 46, 50)
WALNUT = (96, 68, 48)
WALNUT_LIGHT = (146, 108, 76)
BRONZE = (72, 66, 60)
BRASS = (196, 166, 98)
NAVY = (44, 58, 76)
TEAL_MUTED = (74, 104, 112)
RUST = (148, 66, 48)
STEEL = sets.STEEL
DARK = sets.DARK
WHITE = sets.WHITE

# Clean beige commercial low-pile berber carpet (subtle weave, NOT looking like dirt)
rng_c = np.random.RandomState(1992)
carp = np.zeros((128, 128, 3), dtype=float)
carp[:, :] = (196, 182, 160)
for y in range(0, 128, 2):
    carp[y, :, :] += 5.0 if (y // 2) % 2 == 0 else -4.0
for x in range(0, 128, 4):
    carp[:, x, :] -= 4.0
speck = rng_c.normal(0, 5.5, (128, 128, 1))
warm = rng_c.normal(0, 2.0, (128, 128, 3))
CARPET_T = p.texture('cl_carpet', Image.fromarray(np.clip(carp + speck + warm, 0, 255).astype(np.uint8)), plain=True)

# Warm taupe-cream matte interior plaster paint
rng_p = np.random.RandomState(202)
plaster = np.zeros((64, 64, 3), dtype=float) + (232, 225, 212)
plaster += rng_p.normal(0, 2.8, (64, 64, 1))
PLASTER_T = p.texture('cl_plaster', Image.fromarray(np.clip(plaster, 0, 255).astype(np.uint8)), plain=True)

# Smooth matte off-white plaster ceiling
rng_cl = np.random.RandomState(203)
ceil_arr = np.zeros((64, 64, 3), dtype=float) + (238, 235, 228) + rng_cl.normal(0, 2.0, (64, 64, 1))
CEIL_T = p.texture('cl_ceil', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)

# Subtle matte photographer's grey seamless paper roll
rng_g = np.random.RandomState(204)
paper_arr = np.zeros((64, 64, 3), dtype=float) + (134, 138, 144) + rng_g.normal(0, 2.2, (64, 64, 1))
SWEEP_T = p.texture('cl_sweep', Image.fromarray(np.clip(paper_arr, 0, 255).astype(np.uint8)), plain=True)

# Walnut grain texture for frames, coffee table, ledges, trim
rng_w = np.random.RandomState(205)
wood_arr = np.zeros((128, 128, 3), dtype=float) + (122, 86, 58)
for y in range(128):
    wood_arr[y, :, :] += math.sin(y * 0.22) * 8.0 + rng_w.uniform(-3.0, 3.0)
wood_arr += rng_w.normal(0, 3.0, (128, 128, 1))
WOOD_T = p.texture('cl_walnut', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed dark commercial entrance mat
mat = Image.new('RGB', (64, 64), (58, 54, 50))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(38, 35, 32))
MAT_T = p.texture('cl_mat', mat, plain=True)

# Corkboard texture
rng_ck = np.random.RandomState(206)
cork_arr = np.zeros((128, 128, 3), dtype=float) + (176, 132, 86)
cork_arr += rng_ck.normal(0, 12.0, (128, 128, 1))
cork_arr += rng_ck.uniform(-10, 10, (128, 128, 3))
CORK_T = p.texture('cl_cork', Image.fromarray(np.clip(cork_arr, 0, 255).astype(np.uint8)), plain=True)

# Frosted pale-sage tempered glass desktop texture (subtle diagonal reflection sheen, no see-through-floor artifact!)
dg_img = Image.new('RGB', (128, 128), (168, 198, 196))
ddg = ImageDraw.Draw(dg_img)
ddg.polygon([(18, 128), (58, 128), (128, 42), (128, 0)], fill=(196, 222, 220))
ddg.polygon([(0, 102), (14, 102), (96, 0), (80, 0)], fill=(186, 214, 212))
dg_arr = np.asarray(dg_img, float) + np.random.RandomState(208).normal(0, 2.0, (128, 128, 1))
DESKGLASS_T = p.texture('cl_deskglass', Image.fromarray(np.clip(dg_arr, 0, 255).astype(np.uint8)), plain=True)

# Framed indie movie poster for the east studio wall
poster = Image.new('RGB', (256, 384), (24, 34, 48))
dpo = ImageDraw.Draw(poster)
dpo.rectangle((8, 8, 247, 375), outline=BRASS, width=4)
for sy in range(56, 220, 4):
    t = (sy - 56) / 164.0
    col = (int(62 + 168 * t), int(58 + 78 * t), int(92 - 20 * t))
    dpo.rectangle((22, sy, 233, sy + 4), fill=col)
dpo.ellipse((88, 148, 168, 228), fill=(242, 188, 108))
dpo.rectangle((22, 200, 233, 250), fill=(22, 30, 44))
for px in range(36, 220, 26):
    dpo.rectangle((px, 184, px + 6, 250), fill=(16, 20, 28))
dpo.rectangle((22, 178, 233, 186), fill=(16, 20, 28))
dpo.text((128, 282), 'HARBOR HEAT', font=font(28, 'georgiab'), fill=CREAM, anchor='mm')
dpo.text((128, 316), 'A MERIDIAN PICTURES FILM', font=font(12, 'arialbd'), fill=BRASS, anchor='mm')
dpo.text((128, 344), 'CASTING NOW  -  LOS SANTOS', font=font(12, 'arial'), fill=(198, 206, 214), anchor='mm')
POSTER_T = p.texture('cl_poster', poster.resize((256, 256), Image.Resampling.LANCZOS))

# ---------------------------------------------------------------------------------------------------- headshot atlas (real GTA faces!)
HEADSHOT_CAST = [
    ('wfybu', 'C. VANCE'), ('bfybu', 'D. BROOKS'), ('sofybu', 'M. SATO'), ('wfori', 'E. HARPER'),
    ('ofori', 'H. CHEN'), ('hfori', 'R. DELGADO'), ('bfori', 'T. BELL'), ('wmybu', 'P. MONROE'),
    ('bmybu', 'A. GRANT'), ('wmyri', 'J. FOSTER'), ('bmyri', 'D. HAYES'), ('hmyri', 'C. ORTEGA'),
    ('omyri', 'K. TANAKA'), ('hfyst', 'L. RIVERA'), ('bfyri', 'N. COLE'), ('swmyhp1', 'M. DOYLE'),
]


def build_headshot_atlas():
    """Render 16 real GTA civilian ped portraits into one 1024x1024 silver-gelatin / sepia 8x10 headshot sheet."""
    atlas = Image.new('RGB', (1024, 1024), (242, 238, 230))
    da = ImageDraw.Draw(atlas)
    bg_sky = np.array([150, 185, 215], float)
    for idx, (ped_name, caption) in enumerate(HEADSHOT_CAST):
        col, row = idx % 4, idx // 4
        cx0, cy0 = col * 256, row * 256
        try:
            parts = dff.read(assets.files().get(ped_name + '.dff'))
            vs = np.vstack([q.v for q in parts])
            z_top = float(vs[:, 2].max())
            # Peds face +x in their .dff space; camera at +x looking at -x puts them straight-on facing the lens
            eye = (1.12, 0.0, z_top - 0.16)
            tgt = (0.0, 0.0, z_top - 0.18)
            thing = scene.Thing(ped_name, ped_name, np.zeros(3), np.eye(3), parts, None, 0)
            shot = scene.picture([thing], eye, tgt, (224, 212), 34)
        except Exception:
            shot = Image.new('RGB', (224, 212), (170, 166, 160))

        # Replace renderer sky with soft grey studio portrait gradient
        arr = np.asarray(shot, float)
        sky = (np.abs(arr - bg_sky) <= 5).all(2)
        grad = np.linspace(198, 128, arr.shape[0])[:, None, None]
        if idx % 3 == 0:
            studio = grad + np.array([4, 2, -2])
        else:
            studio = grad
        arr = np.where(sky[..., None], studio, arr)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        gray = ImageOps.grayscale(im)
        gray = ImageOps.autocontrast(gray, cutoff=1)
        if idx % 4 == 1:
            # Subtle warm vintage sepia-silver print
            photo = ImageOps.colorize(gray, (32, 26, 22), (242, 232, 216))
        else:
            # Classic crisp 1992 B&W silver-gelatin headshot
            photo = ImageOps.colorize(gray, (24, 24, 26), (240, 240, 238))
        photo = ImageEnhance.Contrast(photo).enhance(1.16)
        # White 8x10 print margin & tiny actor name
        atlas.paste(photo, (cx0 + 16, cy0 + 14))
        da.rectangle((cx0 + 16, cy0 + 14, cx0 + 239, cy0 + 225), outline=(92, 88, 82), width=2)
        da.text((cx0 + 128, cy0 + 240), caption, font=font(14, 'arialbd'), fill=(36, 34, 32), anchor='mm')
        da.rectangle((cx0 + 4, cy0 + 4, cx0 + 251, cy0 + 251), outline=(218, 212, 202), width=2)
    return p.texture('cl_hs_atlas', atlas)


HS_ATLAS_T = build_headshot_atlas()


def hs_uv(idx, flip=False):
    col, row = idx % 4, idx // 4
    u0, u1 = col / 4.0 + 0.008, (col + 1) / 4.0 - 0.008
    v0, v1 = row / 4.0 + 0.008, (row + 1) / 4.0 - 0.008
    if flip:
        return [(u1, v1), (u0, v1), (u0, v0), (u1, v0)]
    return [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]


# ---------------------------------------------------------------------------------------------------- signs & paper props
sign_tex('cl_ext_sign', (512, 128), CHARCOAL, [
    (0.42, 'MERIDIAN CASTING', .44, CREAM),
    (0.76, 'STAGE B  -  SUITE 2  -  AUDITIONS', .17, BRASS),
], border=BRASS, face='georgiab', border_w=4)

sign_tex('cl_wall_hdr', (512, 128), WALNUT, [
    (0.50, 'TALENT ON FILE   -   1992', .46, CREAM),
], border=BRASS, face='georgiab', border_w=3)

# Call sheet / today's audition board
csheet = Image.new('RGB', (384, 512), (242, 238, 228))
dc = ImageDraw.Draw(csheet)
dc.rectangle((0, 0, 383, 86), fill=NAVY)
dc.text((192, 32), "TODAY'S CALL", font=font(30, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((192, 64), 'MERIDIAN CASTING  -  LS', font=font(17, 'arialbd'), fill=BRASS, anchor='mm')
dc.text((192, 118), 'PROJECT: "HARBOR HEAT"', font=font(20, 'arialbd'), fill=RUST, anchor='mm')
dc.line((28, 140, 356, 140), fill=(150, 144, 134), width=2)
slots = [
    ('09:30', 'Dock Foreman (40s)'),
    ('10:30', 'Night Reporter (20s-30s)'),
    ('11:45', 'Diner Waitress (any)'),
    ('13:30', 'Cab Driver (30s-50s)'),
    ('14:45', 'Desk Clerk (50s+)'),
    ('16:00', 'Open Call - Extras'),
]
for i, (tm, role) in enumerate(slots):
    yy = 172 + i * 44
    dc.text((34, yy), tm, font=font(19, 'arialbd'), fill=NAVY, anchor='lm')
    dc.text((104, yy), role, font=font(19, 'arial'), fill=CHARCOAL, anchor='lm')
    dc.line((30, yy + 22, 354, yy + 22), fill=(214, 208, 198), width=1)
dc.rectangle((28, 434, 356, 488), fill=(236, 224, 190), outline=WALNUT, width=2)
dc.text((192, 453), 'SIGN IN AT FRONT TABLE', font=font(17, 'arialbd'), fill=CHARCOAL, anchor='mm')
dc.text((192, 474), 'Leave 8x10 headshot & resume', font=font(15, 'arial'), fill=CHARCOAL, anchor='mm')
dc.rectangle((4, 4, 379, 507), outline=WALNUT, width=5)
CALL_T = p.texture('cl_callsheet', csheet.resize((512, 512), Image.Resampling.LANCZOS))

# Open sign-in sheet & script pages
signin = Image.new('RGB', (256, 256), (244, 240, 232))
dsi = ImageDraw.Draw(signin)
dsi.rectangle((10, 10, 246, 44), fill=NAVY)
dsi.text((128, 27), 'AUDITION SIGN-IN', font=font(18, 'arialbd'), fill=CREAM, anchor='mm')
names = ['1. R. Morales  9:15', '2. T. Vance    9:22', '3. P. Monroe   9:31', '4. D. Hayes    9:40', '5. K. Tanaka   9:52', '6. ____________']
for i, nm in enumerate(names):
    yy = 66 + i * 28
    dsi.text((22, yy), nm, font=font(15, 'courbd' if i < 5 else 'arial'), fill=(42, 48, 86) if i < 5 else (110, 106, 98), anchor='lm')
    dsi.line((18, yy + 14, 238, yy + 14), fill=(190, 198, 210), width=1)
SIGNIN_T = p.texture('cl_signin', signin)

# Casting script cover
script_im = Image.new('RGB', (256, 320), (222, 186, 126))
dsc = ImageDraw.Draw(script_im)
dsc.rectangle((18, 18, 238, 302), outline=(92, 74, 52), width=3)
dsc.text((128, 72), 'HARBOR HEAT', font=font(24, 'courbd'), fill=(32, 30, 28), anchor='mm')
dsc.text((128, 108), 'REVISED SIDES', font=font(16, 'courbd'), fill=RUST, anchor='mm')
dsc.line((44, 134, 212, 134), fill=(62, 56, 48), width=2)
dsc.text((128, 166), 'SCENE 14B - EXT. PIER', font=font(13, 'courbd'), fill=(44, 42, 40), anchor='mm')
dsc.text((128, 200), 'CALL BACKS:', font=font(14, 'courbd'), fill=(44, 42, 40), anchor='mm')
dsc.text((128, 224), 'THURSDAY 10 AM', font=font(14, 'courbd'), fill=(44, 42, 40), anchor='mm')
dsc.text((128, 266), 'DO NOT REMOVE', font=font(13, 'arialbd'), fill=RUST, anchor='mm')
SCRIPT_T = p.texture('cl_script', script_im.resize((256, 256), Image.Resampling.LANCZOS))

# Classic striped clapperboard (the one subtle joke: TAKE 47)
clap = Image.new('RGB', (256, 256), (30, 32, 36))
dcp = ImageDraw.Draw(clap)
for x in range(-64, 320, 44):
    dcp.polygon([(x, 0), (x + 22, 0), (x + 42, 52), (x + 20, 52)], fill=(240, 238, 230))
dcp.rectangle((0, 52, 255, 62), fill=(210, 206, 198))
dcp.line((10, 118, 246, 118), fill=(224, 222, 216), width=2)
dcp.line((10, 174, 246, 174), fill=(224, 222, 216), width=2)
dcp.line((128, 118, 128, 230), fill=(224, 222, 216), width=2)
dcp.text((128, 90), 'NIGHT OF THE PALMS', font=font(20, 'arialbd'), fill=(244, 240, 228), anchor='mm')
dcp.text((68, 134), 'SCENE', font=font(13, 'arialbd'), fill=(190, 190, 186), anchor='mm')
dcp.text((68, 156), '14B', font=font(26, 'courbd'), fill=(246, 244, 238), anchor='mm')
dcp.text((192, 134), 'TAKE', font=font(13, 'arialbd'), fill=(190, 190, 186), anchor='mm')
dcp.text((192, 156), '47', font=font(26, 'courbd'), fill=(238, 198, 92), anchor='mm')
dcp.text((68, 196), 'ROLL: B12', font=font(16, 'arialbd'), fill=(226, 224, 218), anchor='mm')
dcp.text((192, 196), 'DIR. KELLER', font=font(15, 'arialbd'), fill=(226, 224, 218), anchor='mm')
dcp.text((128, 236), 'MERIDIAN PICTURES  1992', font=font(13, 'arial'), fill=(186, 184, 178), anchor='mm')
CLAP_T = p.texture('cl_clap', clap)

# Desk nameplate
sign_tex('cl_nameplate', (256, 64), (36, 36, 40), [
    (0.38, 'L. MORALES', .42, BRASS),
    (0.76, 'CASTING DIRECTOR', .24, CREAM),
], border=BRASS, face='georgiab', border_w=2)

# Archive box label
sign_tex('cl_archive', (256, 128), (192, 162, 122), [
    (0.38, 'HEADSHOTS', .26, CHARCOAL),
    (0.68, '1989 - 1991', .22, RUST),
], border=CHARCOAL, face='arialbd', border_w=3)

# Hours sign beside entrance
sign_tex('cl_hours', (256, 256), CREAM, [
    (0.18, 'OFFICE HOURS', .16, NAVY),
    (0.42, 'Mon - Fri  9 - 5', .11, CHARCOAL),
    (0.58, 'By Appointment', .10, CHARCOAL),
    (0.74, 'Drop-off Box Only', .10, RUST),
    (0.88, 'No Phone Inquiries', .09, NAVY),
], border=NAVY, face='arialbd', border_w=4)

# Analog studio wall clock
clk = Image.new('RGB', (256, 256), (242, 238, 228))
dck = ImageDraw.Draw(clk)
dck.ellipse((8, 8, 248, 248), outline=CHARCOAL, width=12, fill=(246, 243, 236))
for i in range(12):
    ang = math.radians(i * 30 - 90)
    r0 = 96 if i % 3 == 0 else 104
    dck.line((128 + r0 * math.cos(ang), 128 + r0 * math.sin(ang), 128 + 112 * math.cos(ang), 128 + 112 * math.sin(ang)),
             fill=CHARCOAL, width=6 if i % 3 == 0 else 3)
# 10:12 AM
for ang_deg, length, w, col in ((216, 62, 8, CHARCOAL), (-18, 92, 5, CHARCOAL), (84, 98, 2, RUST)):
    a = math.radians(ang_deg)
    dck.line((128, 128, 128 + length * math.cos(a), 128 + length * math.sin(a)), fill=col, width=w)
dck.ellipse((120, 120, 136, 136), fill=CHARCOAL)
CLOCK_T = p.texture('cl_clock', clk)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    """Full-height warm taupe-cream plaster wall with slim walnut skirting and crown moulding."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, PLASTER_T, (242, 236, 224), 1.4)
            z = max(z, g1)
    # Dark walnut skirting board & slim off-white cornice trim
    for z0, z1, tex, col, thick in (
        (F, F + 0.10, WOOD_T, (186, 152, 122), 0.018),
        (H - 0.06, H, CEIL_T, (238, 232, 222), 0.022),
    ):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, tex, col)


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


# Floor, solid threshold step spanning down to concrete landing (-1.836), ceiling, solid floor slab
flat(X0, Y0, X1, Y1, F, True, CARPET_T, 0.90)
m.box((DOOR_RAW[0] - 0.02, -6.64, -1.85), (DOOR_RAW[1] + 0.02, -6.38, F + 0.004), STEEL, (148, 148, 146), solid=True)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.35, light=1.18)
m.solid((X0 - 0.22, Y0 - 0.22, F - 0.14), (X1 + 0.22, Y1 + 0.22, F))

north_holes = [(DOOR[0], DOOR[1], F, DOOR[2])] + [(a, b, N_SILL, N_HEAD) for a, b in NORTH_WINDOWS]
west_holes = [(a, b, W_SILL, W_HEAD) for a, b in WEST_WINDOWS]

wall(1, Y1, X0, X1, -1, north_holes)
wall(0, X0, Y0, Y1, 1, west_holes)
wall(1, Y0, X0, X1, 1)
wall(0, X1, Y0, Y1, -1)
solid_wall(1, Y1, X0, X1, 1, north_holes)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(1, Y0, X0, X1, -1)
solid_wall(0, X1, Y0, Y1, 1)

# Full-height soundproof studio partition wall with real 0.89 x 2.07 m doorway between lobby & casting stage
m.box((PART_X0, Y0, F), (PART_X1, PART_DOOR_Y0, H), PLASTER_T, (238, 232, 220), solid=True)
m.box((PART_X0, PART_DOOR_Y1, F), (PART_X1, Y1, H), PLASTER_T, (238, 232, 220), solid=True)
m.box((PART_X0, PART_DOOR_Y0, PART_DOOR_Z1), (PART_X1, PART_DOOR_Y1, H), PLASTER_T, (238, 232, 220), solid=True)
# Walnut skirting, cornice & door casing trim around the studio doorway
m.box((PART_X0 - 0.015, Y0, F), (PART_X1 + 0.015, PART_DOOR_Y0 + 0.01, F + 0.10), WOOD_T, (186, 152, 122))
m.box((PART_X0 - 0.015, PART_DOOR_Y1 - 0.01, F), (PART_X1 + 0.015, Y1, F + 0.10), WOOD_T, (186, 152, 122))
m.box((PART_X0 - 0.015, Y0, H - 0.06), (PART_X1 + 0.015, Y1, H), CEIL_T, (238, 232, 222))
m.box((PART_X0 - 0.016, PART_DOOR_Y0 - 0.04, F), (PART_X1 + 0.016, PART_DOOR_Y0 + 0.01, PART_DOOR_Z1 + 0.04), WOOD_T, (162, 122, 92))
m.box((PART_X0 - 0.016, PART_DOOR_Y1 - 0.01, F), (PART_X1 + 0.016, PART_DOOR_Y1 + 0.04, PART_DOOR_Z1 + 0.04), WOOD_T, (162, 122, 92))
m.box((PART_X0 - 0.016, PART_DOOR_Y0 - 0.04, PART_DOOR_Z1), (PART_X1 + 0.016, PART_DOOR_Y1 + 0.04, PART_DOOR_Z1 + 0.045), WOOD_T, (162, 122, 92))

# Small dark entrance threshold mat right inside the door
m.face([(DOOR_C - 0.56, Y1 - 0.86, F + 0.006), (DOOR_C + 0.56, Y1 - 0.86, F + 0.006),
        (DOOR_C + 0.56, Y1 - 0.04, F + 0.006), (DOOR_C - 0.56, Y1 - 0.04, F + 0.006)],
       (0, 0, 1), MAT_T, fit=True)

m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
FRAME_COL = (232, 230, 224)
JAMB_COL = (112, 114, 118)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, mullions=2, blinds=True):
    def fbox(u0, u1, w0, w1, deep=0.03, at=pane_at, colour=FRAME_COL):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, CEIL_T, colour)

    fbox(a0, a1, z0, z0 + 0.04)
    fbox(a0, a1, z1 - 0.04, z1)
    fbox(a0, a0 + 0.04, z0, z1)
    fbox(a1 - 0.04, a1, z0, z1)
    for k in range(1, mullions):
        um = a0 + (a1 - a0) * k / mullions
        fbox(um - 0.018, um + 0.018, z0, z1, deep=0.025)
    # Transom bar echoing exterior steel windows
    fbox(a0, a1, z1 - 0.34, z1 - 0.31, deep=0.022)
    # Subtle raised beige Venetian mini-blinds along the top 28% of the window
    if blinds:
        inward = 0.05 if axis == 0 else -0.05
        b_at = inner - inward * 0.65
        for bz in np.linspace(z1 - 0.36, z1 - 0.05, 7):
            low, high = [0, 0, bz - 0.004], [0, 0, bz + 0.004]
            low[axis], high[axis] = b_at - 0.016, b_at + 0.016
            low[1 - axis], high[1 - axis] = a0 + 0.04, a1 - 0.04
            frames.mesh.box(low, high, CEIL_T, (226, 220, 206))
        fbox(a0 + 0.03, a1 - 0.03, z1 - 0.06, z1 - 0.02, deep=0.024, at=b_at, colour=(206, 200, 188))

    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (1, 0, 0) if axis == 0 else (0, -1, 0)
    glass.mesh.face(q, normal, 'a51_glass', (216, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Warm walnut interior windowsill
    low, high = [0, 0, z0 - 0.038], [0, 0, z0 + 0.004]
    low[axis], high[axis] = sorted((inner, inner + (0.06 if axis == 0 else -0.06)))
    low[1 - axis], high[1 - axis] = a0 - 0.04, a1 + 0.04
    frames.mesh.box(low, high, WOOD_T, (194, 158, 126))


for a, b in NORTH_WINDOWS:
    build_window(1, a, b, N_SILL, N_HEAD, N_GLASS, Y1, mullions=3, blinds=True)
for a, b in WEST_WINDOWS:
    build_window(0, a, b, W_SILL, W_HEAD, W_GLASS, X0, mullions=2, blinds=True)

# Aluminum sidelight jamb panels filling the exact difference between raw alleydoor4 (1.39 m) and shop_narrow (0.89 m)
frames.mesh.box((DOOR_RAW[0] - 0.04, Y1 + 0.01, -1.85), (DOOR[0], -6.40, DOOR_RAW[2] + 0.03), STEEL, JAMB_COL, solid=True)
frames.mesh.box((DOOR[1], Y1 + 0.01, -1.85), (DOOR_RAW[1] + 0.04, -6.40, DOOR_RAW[2] + 0.03), STEEL, JAMB_COL, solid=True)
frames.mesh.box((DOOR[0], Y1 + 0.01, DOOR[2]), (DOOR[1], -6.40, DOOR_RAW[2] + 0.03), STEEL, JAMB_COL, solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# Swinging clear-glass aluminium door centered in the alleydoor4 recess, swings both ways (-90, 90)
front_door = p.door('shop_narrow', (DOOR_C - 0.475, -6.54, F), 0)
# Real soundproof red-brown wood office door between waiting lobby & casting studio (swings both ways, clears front door!)
studio_door = p.door('office', (3.63, PART_DOOR_Y0 - 0.03, F), 90)

# Exterior sign above the front door on the north courtyard facade (proud of wall face to prevent z-fighting!)
_sw, _sh, _sd = 1.68, 0.40, 0.045
_sv = np.array([
    [-_sw / 2, _sd, 2.18], [_sw / 2, _sd, 2.18], [_sw / 2, _sd, 2.18 + _sh], [-_sw / 2, _sd, 2.18 + _sh],
    [-_sw / 2, 0.012, 2.18], [_sw / 2, 0.012, 2.18], [_sw / 2, 0.012, 2.18 + _sh], [-_sw / 2, 0.012, 2.18 + _sh],
], float)
_st = np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [0, 7, 3], [0, 4, 7], [1, 6, 5], [1, 2, 6], [3, 6, 2], [3, 7, 6], [0, 5, 4], [0, 1, 5]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, 1, 0]] * 4 + [[0, -1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('cl_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(CEIL_T, (*CHARCOAL, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (DOOR_C, -6.415, F))

# ---------------------------------------------------------------------------------------------------- cut studoff_law
parts = []
vis_holes = [((DOOR_RAW[0], Y1 - 0.02, -1.84), (DOOR_RAW[1], -6.40, DOOR_RAW[2] + 0.01))]
vis_holes += [((a, Y1 - 0.02, N_SILL), (b, -6.40, N_HEAD)) for a, b in NORTH_WINDOWS]
vis_holes += [((-4.46, a, W_SILL), (X0 + 0.02, b, W_HEAD)) for a, b in WEST_WINDOWS]

# Collision cuts extend past outer wall box (y=-6.093 north, x=-4.44 west), keeping door landing floor (-1.836) intact!
col_holes = [((DOOR_RAW[0], Y1 - 0.02, -1.82), (DOOR_RAW[1], -6.02, DOOR_RAW[2] + 0.02))]
col_holes += [((a, Y1 - 0.02, N_SILL), (b, -6.02, N_HEAD)) for a, b in NORTH_WINDOWS]
col_holes += [((-4.52, a, W_SILL), (X0 + 0.02, b, W_HEAD)) for a, b in WEST_WINDOWS]

ROOM = ((X0 - 0.02, Y0 - 0.02, F - 0.02), (X1 + 0.02, Y1 + 0.02, H + 0.06))
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Return reveals matching the warm tan stucco exterior of studoff_law
STUCCO_UV = 0.25
parts.append(cut.frame((DOOR_RAW[0], Y1, -1.836), (DOOR_RAW[1], -6.422, DOOR_RAW[2]), 1, 'studoff02_law', uv=STUCCO_UV))
for a, b in NORTH_WINDOWS:
    parts.append(cut.frame((a, Y1, N_SILL), (b, -6.422, N_HEAD), 1, 'studoff02_law', uv=STUCCO_UV))
for a, b in WEST_WINDOWS:
    parts.append(cut.frame((-4.438, a, W_SILL), (X0, b, W_HEAD), 0, 'studoff01_law', uv=STUCCO_UV))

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
        if number in (1721, 1806):
            # GTA chair models 1721 (no collision) and 1806 (low seat box only) need full chair collision
            s.mesh.solid((-0.26, -0.10, 0.0), (0.28, 0.42, 0.90))
        else:
            s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def hang_flat(x, y, z, facing, texture, width, height, name, tilt=0.0, uv=None, frame_col=None, depth=0.025):
    """Hang a crisp framed photo, board or poster flush on a wall (`facing` points into the room)."""
    s = sets.Set(p, name, (x, y, F), facing, 10)
    a = math.radians(tilt)
    ca, sa = math.cos(a), math.sin(a)
    u_vec = (ca, 0, sa)
    v_vec = (-sa, 0, ca)
    def pt(u, v, d):
        return (u * u_vec[0] + v * v_vec[0], d, z - F + u * u_vec[2] + v * v_vec[2])
    if frame_col is not None:
        fw = 0.028
        for du0, du1, dv0, dv1 in (
            (-width/2 - fw, width/2 + fw, -height/2 - fw, -height/2),
            (-width/2 - fw, width/2 + fw, height/2, height/2 + fw),
            (-width/2 - fw, -width/2, -height/2, height/2),
            (width/2, width/2 + fw, -height/2, height/2),
        ):
            q = [pt(du0, dv0, -depth), pt(du1, dv0, -depth), pt(du1, dv1, -depth), pt(du0, dv1, -depth)]
            s.mesh.face(q, (0, -1, 0), WOOD_T if frame_col == WALNUT else CEIL_T, frame_col, 0.5)
    q = [pt(-width / 2, -height / 2, -depth + 0.002), pt(width / 2, -height / 2, -depth + 0.002),
         pt(width / 2, height / 2, -depth + 0.002), pt(-width / 2, height / 2, -depth + 0.002)]
    s.mesh.face(q, (0, -1, 0), texture, uv=uv or [(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- TWO BIG REAL MIRRORS
def build_mirror(name, corners_local, axis, inner_x_or_y, sign, bulbs=True):
    """Add a real planar mirror with oak frame, bottom shelf ledge, and Hollywood vanity bulbs."""
    c_world = [local(*c) for c in corners_local]
    p.mirror(name, c_world, deep=4.0)
    ms = sets.Set(p, name + '_frm', (0, 0, 0), 270, 30)
    mm = ms.mesh
    c = np.array(corners_local, float)
    z0, z1 = c[:, 2].min(), c[:, 2].max()
    u_ax = 1 - axis
    u0, u1 = c[:, u_ax].min(), c[:, u_ax].max()
    fw, fd = 0.065, 0.04
    def mbox(ua, ub, za, zb, d0, d1, tex, col):
        lo, hi = [0, 0, za], [0, 0, zb]
        lo[axis], hi[axis] = sorted((inner_x_or_y + d0 * sign, inner_x_or_y + d1 * sign))
        lo[u_ax], hi[u_ax] = ua, ub
        mm.box(lo, hi, tex, col)
    mbox(u0 - fw, u1 + fw, z0 - fw, z0, 0.0, fd, WOOD_T, (186, 152, 120))      # bottom rail
    mbox(u0 - fw, u1 + fw, z1, z1 + fw, 0.0, fd, WOOD_T, (186, 152, 120))      # top rail
    mbox(u0 - fw, u0, z0, z1, 0.0, fd, WOOD_T, (186, 152, 120))                # left rail
    mbox(u1, u1 + fw, z0, z1, 0.0, fd, WOOD_T, (186, 152, 120))                # right rail
    # Slim actor ledge underneath for placing script / hairbrush
    mbox(u0 - fw, u1 + fw, z0 - fw - 0.02, z0 - fw + 0.005, 0.0, 0.13, WOOD_T, (198, 162, 130))
    if bulbs:
        # Subtle frosted warm vanity bulb strips on left/right oak jambs
        for ub in (u0 - fw / 2, u1 + fw / 2):
            for bz in np.linspace(z0 + 0.16, z1 - 0.16, 5):
                lo, hi = [0, 0, bz - 0.028], [0, 0, bz + 0.028]
                lo[axis], hi[axis] = sorted((inner_x_or_y + fd * sign, inner_x_or_y + (fd + 0.036) * sign))
                lo[u_ax], hi[u_ax] = ub - 0.026, ub + 0.026
                mm.box(lo, hi, WHITE, (255, 244, 212), light=1.45)
    mm.make()


# Mirror 1: huge 2.00 x 1.92 m rehearsal mirror on WEST lobby wall between WW1 (-11.22) and WW2 (-8.68)
# Viewer looks WEST (-x): left is -y, right is +y -> normal is (+1, 0, 0) east!
build_mirror('CastingLS_MirW', [
    (X0 + 0.015, -10.95, F + 0.30), (X0 + 0.015, -8.95, F + 0.30),
    (X0 + 0.015, -8.95, F + 2.22), (X0 + 0.015, -10.95, F + 2.22),
], axis=0, inner_x_or_y=X0, sign=1, bulbs=True)

# Mirror 2: huge 2.00 x 1.80 m audition check mirror on EAST face of partition wall facing the casting stage
# Viewer looks WEST (-x) at x=3.71: left is -y, right is +y -> normal is (+1, 0, 0) east!
build_mirror('CastingLS_MirP', [
    (PART_X1 + 0.015, -12.60, F + 0.38), (PART_X1 + 0.015, -10.60, F + 0.38),
    (PART_X1 + 0.015, -10.60, F + 2.18), (PART_X1 + 0.015, -12.60, F + 2.18),
], axis=0, inner_x_or_y=PART_X1, sign=1, bulbs=True)

# ---------------------------------------------------------------------------------------------------- HEAD-SHOT GALLERY WALL (south lobby wall!)
# One single mesh + single atlas texture = 1 draw call for all 24 framed headshots!
gallery = sets.Set(p, 'headshots', (0, 0, 0), 270, 40)
gm = gallery.mesh
hs_rng = np.random.RandomState(92)
idx_ptr = 0
for row_i, z_mid in enumerate((F + 1.24, F + 1.66, F + 2.08)):
    xs = np.linspace(-3.55, 2.95, 8)
    for col_i, hx in enumerate(xs):
        tilt = hs_rng.uniform(-3.0, 3.0) if (row_i + col_i) % 3 == 0 else hs_rng.uniform(-0.8, 0.8)
        a = math.radians(tilt)
        ca, sa = math.cos(a), math.sin(a)
        hw, hh = 0.165, 0.175
        def hp(u, v, d):
            return (hx + u * ca - v * sa, Y0 + d, z_mid + u * sa + v * ca)
        fw = 0.022
        # Dark slim frame backing box
        fcol = CHARCOAL if (row_i + col_i) % 2 == 0 else WALNUT
        gm.face([hp(-hw - fw, -hh - fw, 0.020), hp(hw + fw, -hh - fw, 0.020),
                 hp(hw + fw, hh + fw, 0.020), hp(-hw - fw, hh + fw, 0.020)], (0, 1, 0), CEIL_T, fcol, 0.5)
        gm.face([hp(-hw, -hh, 0.028), hp(hw, -hh, 0.028),
                 hp(hw, hh, 0.028), hp(-hw, hh, 0.028)], (0, 1, 0), HS_ATLAS_T, uv=hs_uv(idx_ptr % len(HEADSHOT_CAST), flip=True), light=1.05)
        idx_ptr += 1

# Header plaque above the headshot gallery
gm.face([(-1.40, Y0 + 0.020, F + 2.34), (0.80, Y0 + 0.020, F + 2.34),
         (0.80, Y0 + 0.020, F + 2.66), (-1.40, Y0 + 0.020, F + 2.66)], (0, 1, 0), 'cl_wall_hdr', uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.05)
gm.make()

# West face of partition wall: Call Sheet board + corkboard with pinned Polaroids + office clock
hang_flat(PART_X0 - 0.004, -12.15, F + 1.56, 180, CALL_T, 0.96, 1.28, 'callsheet', frame_col=WALNUT, depth=0.024)
# Corkboard with 4 pinned headshots
cs = sets.Set(p, 'corkboard', (PART_X0 - 0.004, -10.82, F), 180, 42)
cm = cs.mesh
cm.box((-0.44, -0.025, 1.02), (0.44, 0.0, 2.08), WOOD_T, (192, 158, 124))
cm.box((-0.40, -0.032, 1.06), (0.40, -0.024, 2.04), CORK_T, (255, 255, 255))
for px, pz, idx, tl in ((-0.20, 1.76, 1, -4), (0.19, 1.72, 5, 3), (-0.17, 1.32, 8, 2), (0.18, 1.28, 12, -5)):
    a = math.radians(tl)
    ca, sa = math.cos(a), math.sin(a)
    pw, ph = 0.135, 0.145
    q = [(px + u * ca - v * sa, -0.038, pz + u * sa + v * ca)
         for u, v in ((-pw, -ph), (pw, -ph), (pw, ph), (-pw, ph))]
    cm.face(q, (0, -1, 0), HS_ATLAS_T, uv=hs_uv(idx), light=1.05)
    cm.box((px - 0.012, -0.048, pz + ph - 0.02), (px + 0.012, -0.038, pz + ph + 0.004), CEIL_T, (196, 48, 42))
cm.make()

# Wall clock centered above the call sheet / corkboard + framed movie poster closer to passage
hang_flat(PART_X0 - 0.004, -11.48, F + 2.48, 180, CLOCK_T, 0.36, 0.36, 'clock', depth=0.022)
hang_flat(PART_X0 - 0.004, -9.55, F + 1.62, 180, POSTER_T, 0.82, 1.18, 'poster_w', frame_col=CHARCOAL, depth=0.024)
# Second framed movie poster on the south wall above the filing cabinets
hang_flat(8.15, Y0 + 0.012, F + 2.08, 90, POSTER_T, 0.72, 1.04, 'poster_e', frame_col=CHARCOAL, depth=0.022)
# Office hours sign just west of the front door (between door jamb and W2!)
hang_flat(2.00, Y1 - 0.005, F + 1.62, 270, 'cl_hours', 0.32, 0.32, 'hours', frame_col=NAVY, depth=0.020)

# ---------------------------------------------------------------------------------------------------- WAITING ROW & LOBBY FURNITURE
# 5 steel-and-upholstered waiting chairs (1721: front is +y -> Set facing 270 looks NORTH +y!)
WAIT_XS = (-2.85, -1.95, -1.05, -0.15, 0.75)
WAIT_Y = -12.92
for wx in WAIT_XS:
    prop(1721, wx, WAIT_Y, 270)

# Low walnut coffee / magazine table in front of waiting row (clean 1.5 m clear from chairs!)
cof = sets.Set(p, 'coffee table', (-1.05, -11.20, F), 270, 50)
cfm = cof.mesh
cfm.box((-0.78, -0.34, 0.40), (0.78, 0.34, 0.44), WOOD_T, (196, 160, 128))
for lx in (-0.70, 0.64):
    for ly in (-0.28, 0.22):
        cfm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.40), CEIL_T, (52, 54, 58))
# Manila headshot envelopes & fanned 8x10 prints on coffee table
for ex, ey, ez, col, sz in (
    (-0.46, -0.06, 0.44, (224, 198, 146), (0.28, 0.22)),
    (-0.38, 0.02, 0.452, (216, 188, 134), (0.28, 0.22)),
):
    cfm.box((ex - sz[0]/2, ey - sz[1]/2, ez), (ex + sz[0]/2, ey + sz[1]/2, ez + 0.01), CEIL_T, col)
# Visible portrait photo peeking out of envelope
cfm.face([(-0.30, -0.14, 0.465), (-0.06, -0.14, 0.465), (-0.06, 0.12, 0.465), (-0.30, 0.12, 0.465)],
         (0, 0, 1), HS_ATLAS_T, uv=hs_uv(7), light=1.0)
# Casting sides script packet
cfm.face([(0.10, -0.16, 0.445), (0.34, -0.16, 0.445), (0.34, 0.14, 0.445), (0.10, 0.14, 0.445)],
         (0, 0, 1), SCRIPT_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
# Second fanned headshot
cfm.face([(0.40, -0.10, 0.447), (0.64, -0.10, 0.447), (0.64, 0.16, 0.447), (0.40, 0.16, 0.447)],
         (0, 0, 1), HS_ATLAS_T, uv=hs_uv(13), light=1.0)
# Charming small ceramic terracotta pot with mini tabletop fern leaves (properly proportioned!)
cfm.rod((0.58, 0.18, 0.44), (0.58, 0.18, 0.56), 0.068, CEIL_T, (166, 94, 68), sides=10, end_radius=0.085)
for la in range(0, 360, 60):
    rad = math.radians(la)
    cfm.rod((0.58, 0.18, 0.555), (0.58 + 0.11 * math.cos(rad), 0.18 + 0.11 * math.sin(rad), 0.66),
            0.016, CEIL_T, (72, 114, 66), sides=5, end_radius=0.005)
cfm.solid((-0.78, -0.34, 0), (0.78, 0.34, 0.44))
cof.occupies((-0.78, -0.34, 0), (0.78, 0.34, 0.68))
cfm.make()
sets.cup(p, (-1.62, -11.02, F + 0.44), 40, (240, 234, 222), mug=True, seed=51)

# Sign-in side table under NW window W1 (height 0.76 m < window sill 1.035!)
sign_tbl = sets.Set(p, 'signin table', (-2.86, -6.96, F), 270, 52)
stm = sign_tbl.mesh
stm.box((-0.72, -0.28, 0.72), (0.72, 0.28, 0.76), WOOD_T, (198, 162, 128))
for lx in (-0.66, 0.61):
    for ly in (-0.23, 0.18):
        stm.box((lx, ly, 0.0), (lx + 0.045, ly + 0.045, 0.72), CEIL_T, CHARCOAL)
stm.box((-0.66, -0.22, 0.24), (0.66, 0.22, 0.265), WOOD_T, (176, 140, 108))
# Open sign-in clipboard & pen cup
stm.face([(-0.34, -0.16, 0.765), (-0.04, -0.16, 0.765), (-0.04, 0.16, 0.765), (-0.34, 0.16, 0.765)],
         (0, 0, 1), SIGNIN_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
stm.rod((0.18, 0.04, 0.76), (0.18, 0.04, 0.86), 0.04, CEIL_T, NAVY, sides=8)
stm.rod((0.17, 0.04, 0.82), (0.15, 0.08, 0.91), 0.006, CEIL_T, (228, 194, 62), sides=5)
stm.rod((0.19, 0.03, 0.82), (0.21, 0.0, 0.90), 0.006, CEIL_T, (42, 74, 142), sides=5)
# Tissue box & stack of blank headshot drop-off envelopes
stm.box((0.36, -0.14, 0.76), (0.58, 0.06, 0.85), CEIL_T, (172, 200, 192))
stm.box((-0.64, -0.18, 0.76), (-0.42, 0.14, 0.83), CEIL_T, (224, 198, 146))
stm.solid((-0.72, -0.28, 0), (0.72, 0.28, 0.76))
sign_tbl.occupies((-0.72, -0.28, 0), (0.72, 0.28, 0.92))
stm.make()

# Water cooler, wastebin, and potted office plants in the lobby
prop(1808, -3.86, -6.96, 270)       # water cooler in NW corner
prop(2613, -3.86, -7.52, 0)         # wastebin beside cooler
prop(2194, -3.80, -13.18, 0)        # potted floor plant SW corner
prop(2194, 1.98, -7.06, 180)        # potted plant left of entrance (clear of door swing!)
prop(2194, 3.16, -13.18, 90)        # potted plant SE lobby corner

# ---------------------------------------------------------------------------------------------------- EAST CASTING STAGE
# Curved seamless grey paper cyclorama backdrop sweep against the east wall (x = 10.35, y = -12.10..-8.30)
SW_Y0, SW_Y1 = -12.10, -8.30
SW_WALL_X = 10.34
sweep = sets.Set(p, 'grey sweep', (0, 0, 0), 270, 60)
swm = sweep.mesh
# Tall vertical seamless paper drop from crossbar at z = H - 0.18 down to curve start at z = F + 0.56
BAR_Z = H - 0.22
CURVE_R = 0.58
swm.face([(SW_WALL_X, SW_Y0, F + CURVE_R), (SW_WALL_X, SW_Y1, F + CURVE_R),
          (SW_WALL_X, SW_Y1, BAR_Z), (SW_WALL_X, SW_Y0, BAR_Z)], (-1, 0, 0), SWEEP_T, (216, 220, 226), 1.4)
# Smooth 8-segment cyclorama cove curving onto the beige carpet
segs = 8
prev_x, prev_z = SW_WALL_X, F + CURVE_R
for i in range(1, segs + 1):
    ang = (i / segs) * (math.pi / 2)
    nx = (SW_WALL_X - CURVE_R) + CURVE_R * math.cos(ang)
    nz = (F + CURVE_R) - CURVE_R * math.sin(ang)
    mid_ang = ((i - 0.5) / segs) * (math.pi / 2)
    nrm = (-math.cos(mid_ang), 0, math.sin(mid_ang))
    swm.face([(prev_x, SW_Y0, prev_z), (prev_x, SW_Y1, prev_z),
              (nx, SW_Y1, nz), (nx, SW_Y0, nz)], nrm, SWEEP_T, (212, 216, 222), 1.4)
    prev_x, prev_z = nx, nz
# Flat seamless floor run out to x = 8.45
FLOOR_END_X = 8.45
swm.face([(FLOOR_END_X, SW_Y0, F + 0.006), (prev_x, SW_Y0, F + 0.006),
          (prev_x, SW_Y1, F + 0.006), (FLOOR_END_X, SW_Y1, F + 0.006)], (0, 0, 1), SWEEP_T, (206, 210, 216), 1.4)
# White/yellow gaffer-tape audition T-mark on the sweep floor at (9.15, -10.20)
swm.box((9.11, -10.34, F + 0.007), (9.19, -10.06, F + 0.011), CEIL_T, (238, 208, 72))
swm.box((8.94, -10.24, F + 0.007), (9.14, -10.16, F + 0.011), CEIL_T, (238, 208, 72))
# Heavy matte-black crossbar & two steel C-stands holding the grey paper roll
swm.rod((SW_WALL_X, SW_Y0 - 0.16, BAR_Z), (SW_WALL_X, SW_Y1 + 0.16, BAR_Z), 0.048, SWEEP_T, (176, 180, 186), sides=10)
swm.rod((SW_WALL_X, SW_Y0 - 0.22, BAR_Z), (SW_WALL_X, SW_Y1 + 0.22, BAR_Z), 0.022, STEEL, (42, 44, 48), sides=8)
for sy in (SW_Y0 - 0.20, SW_Y1 + 0.20):
    swm.rod((SW_WALL_X, sy, F), (SW_WALL_X, sy, BAR_Z + 0.06), 0.022, STEEL, (54, 56, 62), sides=8)
    for leg_a in (135, 225, 315):
        la = math.radians(leg_a)
        swm.rod((SW_WALL_X, sy, F + 0.14), (SW_WALL_X + 0.26 * math.cos(la), sy + 0.26 * math.sin(la), F + 0.01),
                0.014, STEEL, (42, 44, 48), sides=6)
# Two spare seamless paper rolls leaning neatly in the NE corner (solid + capped, clear of north window W4!)
swm.rod((10.36, -6.92, F + 0.02), (10.22, -7.06, F + 2.38), 0.056, CEIL_T, (228, 222, 206), sides=10)
swm.rod((10.38, -7.18, F + 0.02), (10.24, -7.28, F + 2.38), 0.056, CEIL_T, (124, 146, 162), sides=10)
swm.solid((10.16, -7.38, F), (10.50, -6.82, F + 2.40))
# Wooden studio apple box + solid striped clapperboard standing cleanly on top near (9.76, -12.94)
swm.box((9.50, -13.18, F), (10.02, -12.68, F + 0.32), WOOD_T, (186, 152, 114), solid=True)
swm.box((9.73, -13.11, F + 0.32), (9.79, -12.75, F + 0.68), CEIL_T, CHARCOAL,
        faces={'x': dict(texture='cl_clap', colour=(255, 255, 255), fit=True),
               'X': dict(texture='cl_clap', colour=(255, 255, 255), fit=True)})
swm.solid((SW_WALL_X - 0.06, SW_Y0 - 0.25, F), (SW_WALL_X + 0.22, SW_Y1 + 0.25, BAR_Z))
sweep.occupies((SW_WALL_X - 0.28, SW_Y0 - 0.35, F), (SW_WALL_X + 0.12, SW_Y1 + 0.35, BAR_Z + 0.1))
swm.make()

# ---------------------------------------------------------------------------------------------------- VIDEO CAMERA ON TRIPOD
CAM_X, CAM_Y = 7.05, -10.20
cam = sets.Set(p, 'video camera', (CAM_X, CAM_Y, F), 0, 62)   # facing +x east toward T-mark at (9.15, -10.20)
cmm = cam.mesh
# Heavy three-leg telescoping matte-black tripod (apex at z = 1.38 m)
APEX = 1.38
for k in range(3):
    ang = math.radians(k * 120 + 60)
    fx, fy = 0.44 * math.cos(ang), 0.44 * math.sin(ang)
    cmm.rod((0.0, 0.0, APEX), (fx, fy, 0.015), 0.017, STEEL, (42, 44, 48), sides=7)
    cmm.rod((0.0, 0.0, 0.56), (fx * 0.62, fy * 0.62, 0.54), 0.011, STEEL, (58, 60, 66), sides=5)   # spreader
    cmm.rod((fx, fy, 0.0), (fx, fy, 0.032), 0.026, CEIL_T, (32, 32, 36), sides=6)                  # rubber foot
# Fluid pan head & tilted handle
cmm.rod((0.0, 0.0, APEX - 0.05), (0.0, 0.0, APEX + 0.06), 0.068, STEEL, (52, 54, 60), sides=10)
cmm.box((-0.11, -0.065, APEX + 0.06), (0.11, 0.065, APEX + 0.105), STEEL, (42, 44, 48))
cmm.rod((0.0, -0.06, APEX + 0.02), (0.0, -0.34, APEX - 0.10), 0.011, STEEL, (38, 40, 44), sides=6)
cmm.rod((0.0, -0.34, APEX - 0.10), (0.0, -0.44, APEX - 0.14), 0.018, CEIL_T, (32, 32, 34), sides=6)
# 1992 boxy VHS studio camcorder pointing +y? Wait: Sets with facing=0 have local -y pointing +x!
# Let's build the lens pointing along local -y (so facing=0 points it straight EAST +x at the grey backdrop!)
BY0, BY1, BZ0, BZ1 = -0.22, 0.24, APEX + 0.105, APEX + 0.34
cmm.box((-0.09, BY0, BZ0), (0.09, BY1, BZ1), STEEL, (46, 48, 54))                       # main camera body
cmm.box((-0.098, -0.04, BZ0 + 0.03), (0.098, 0.18, BZ1 - 0.04), STEEL, (68, 70, 76))    # side VHS tape deck door
cmm.box((-0.032, -0.14, BZ1), (0.032, 0.16, BZ1 + 0.042), STEEL, (50, 52, 58))          # top handle
# Lens barrel & wide matte box hood facing local -y (+x east)
cmm.rod((0.0, BY0, APEX + 0.22), (0.0, BY0 - 0.16, APEX + 0.22), 0.062, STEEL, (34, 36, 40), sides=12)
cmm.box((-0.095, BY0 - 0.24, APEX + 0.14), (0.095, BY0 - 0.14, APEX + 0.30), CEIL_T, (28, 28, 32))
cmm.rod((0.0, BY0 - 0.16, APEX + 0.22), (0.0, BY0 - 0.17, APEX + 0.22), 0.048, STEEL, (96, 126, 148), sides=10)
# Shotgun mic with grey foam windscreen on top
cmm.rod((0.055, -0.02, BZ1 + 0.065), (0.055, -0.26, BZ1 + 0.065), 0.022, CEIL_T, (112, 114, 118), sides=8)
# Tiny glowing red REC tally light facing BOTH actor (-y) and operator (+y)
cmm.box((-0.018, BY0 - 0.012, BZ1 - 0.035), (0.018, BY0 + 0.005, BZ1 - 0.008), WHITE, (238, 42, 36), light=1.7)
# Operator eyepiece viewfinder at rear (+y)
cmm.rod((-0.05, BY1, APEX + 0.26), (-0.05, BY1 + 0.11, APEX + 0.26), 0.032, CEIL_T, (32, 34, 38), sides=8)
# Power cord dropping down to carpet + two yellow gaffer-tape strips holding it flat
cmm.rod((0.04, 0.22, APEX + 0.12), (0.18, 0.26, 0.02), 0.009, CEIL_T, (28, 28, 30), sides=5)
cmm.rod((0.18, 0.26, 0.012), (1.10, 0.88, 0.012), 0.009, CEIL_T, (28, 28, 30), sides=5)
cmm.box((0.52, 0.44, 0.008), (0.64, 0.56, 0.018), CEIL_T, (232, 202, 68))
cmm.solid((-0.34, -0.34, 0.0), (0.34, 0.34, 1.72))
cam.occupies((-0.44, -0.44, 0.0), (0.44, 0.44, 1.80))
cmm.make()

# ---------------------------------------------------------------------------------------------------- TWO STUDIO SPOTLIGHTS
def spotlight(x, y, facing, seed=0):
    """Barn-door Fresnel tungsten studio spotlight on a tall telescoping steel tripod stand."""
    sp = sets.Set(p, 'spotlight %d' % seed, (x, y, F), facing, seed)
    sm = sp.mesh
    TOP = 1.92
    for k in range(3):
        ang = math.radians(k * 120 + 30)
        fx, fy = 0.38 * math.cos(ang), 0.38 * math.sin(ang)
        sm.rod((0.0, 0.0, 0.46), (fx, fy, 0.015), 0.015, STEEL, (46, 48, 54), sides=6)
        sm.rod((0.0, 0.0, 0.18), (fx * 0.56, fy * 0.56, 0.18), 0.010, STEEL, (58, 60, 66), sides=5)
    sm.rod((0.0, 0.0, 0.12), (0.0, 0.0, TOP - 0.12), 0.018, STEEL, (68, 70, 76), sides=8)
    # Yoke bracket
    sm.box((-0.18, -0.02, TOP - 0.10), (0.18, 0.02, TOP + 0.08), STEEL, (44, 46, 52))
    sm.box((-0.18, -0.02, TOP - 0.12), (0.18, 0.02, TOP - 0.08), STEEL, (44, 46, 52))
    # Ribbed lamp housing aimed along local -y
    sm.rod((0.0, 0.14, TOP + 0.05), (0.0, -0.16, TOP + 0.03), 0.125, STEEL, (48, 50, 56), sides=10)
    # Glowing warm tungsten Fresnel lens
    sm.rod((0.0, -0.155, TOP + 0.03), (0.0, -0.175, TOP + 0.03), 0.105, WHITE, (255, 240, 198), sides=10)
    sm.face([(0.095 * math.cos(a), -0.177, TOP + 0.03 + 0.095 * math.sin(a)) for a in np.arange(10) * math.pi / 5],
            (0, -1, 0), WHITE, (255, 244, 206), light=1.55)
    # Four flared black metal barn doors
    sm.box((-0.14, -0.32, TOP + 0.16), (0.14, -0.16, TOP + 0.18), CEIL_T, (30, 32, 36))
    sm.box((-0.14, -0.32, TOP - 0.12), (0.14, -0.16, TOP - 0.10), CEIL_T, (30, 32, 36))
    sm.box((-0.16, -0.32, TOP - 0.10), (-0.14, -0.16, TOP + 0.16), CEIL_T, (30, 32, 36))
    sm.box((0.14, -0.32, TOP - 0.10), (0.16, -0.16, TOP + 0.16), CEIL_T, (30, 32, 36))
    sm.solid((-0.30, -0.30, 0), (0.30, 0.30, TOP + 0.18))
    sp.occupies((-0.38, -0.38, 0), (0.38, 0.38, TOP + 0.22))
    sm.make()


spotlight(7.55, -8.35, 318, seed=64)    # front-left spot aimed SE toward T-mark
spotlight(7.55, -12.05, 42, seed=65)    # front-right spot aimed NE toward T-mark

# ---------------------------------------------------------------------------------------------------- GLASS DESK (casting director!)
# Positioned at (5.38, -11.98), E-W: 1.72 m wide x 0.78 m deep x 0.74 m high, casting lady sits/stands at south side looking NORTH!
DESK_X, DESK_Y = 5.38, -11.98
dk = sets.Set(p, 'glass desk', (DESK_X, DESK_Y, F), 90, 70)    # facing 90: local -y points +y north (front of desk)
dm = dk.mesh
# Brushed matte-black steel trestle frame & crossbars + chrome standoff pucks
for lx in (-0.80, 0.76):
    dm.box((lx, -0.35, 0.0), (lx + 0.04, -0.31, 0.715), STEEL, (42, 44, 50))
    dm.box((lx, 0.31, 0.0), (lx + 0.04, 0.35, 0.715), STEEL, (42, 44, 50))
    dm.box((lx, -0.35, 0.12), (lx + 0.04, 0.35, 0.155), STEEL, (48, 50, 56))
    dm.box((lx, -0.35, 0.68), (lx + 0.04, 0.35, 0.715), STEEL, (48, 50, 56))
    # Chrome glass standoff discs
    for py in (-0.28, 0.28):
        dm.rod((lx + 0.02, py, 0.715), (lx + 0.02, py, 0.73), 0.024, STEEL, (198, 204, 210), sides=8)
# Slim frosted steel front modesty panel (keeps desk looking executive & hides legs nicely)
dm.box((-0.76, -0.33, 0.24), (0.76, -0.31, 0.66), CEIL_T, (182, 190, 194))
# Rear steel stretcher beam
dm.box((-0.76, 0.31, 0.18), (0.76, 0.35, 0.215), STEEL, (48, 50, 56))

# Clutter on the tempered glass desk (sits at z = 0.745):
# Open casting script binder, stacked headshots with one visible real face, manila folder, nameplate
dm.face([(-0.58, -0.02, 0.748), (-0.30, -0.02, 0.748), (-0.30, 0.28, 0.748), (-0.58, 0.28, 0.748)],
        (0, 0, 1), SCRIPT_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
dm.box((-0.24, -0.18, 0.745), (0.04, 0.12, 0.768), CEIL_T, (224, 198, 146))
dm.face([(-0.22, -0.16, 0.770), (0.02, -0.16, 0.770), (0.02, 0.10, 0.770), (-0.22, 0.10, 0.770)],
        (0, 0, 1), HS_ATLAS_T, uv=hs_uv(2), light=1.0)
# Brass/charcoal nameplate facing visitors (-y = north!)
dm.box((-0.64, -0.32, 0.745), (-0.28, -0.26, 0.805), CEIL_T, CHARCOAL,
       faces={'y': dict(texture='cl_nameplate', colour=(255, 255, 255), fit=True)})
# Slim black halogen desk lamp on far right (+x = west/left? check facing 90 -> +x is east!)
dm.rod((0.62, 0.14, 0.745), (0.62, 0.14, 0.77), 0.085, STEEL, (38, 40, 44), sides=10)
dm.rod((0.62, 0.14, 0.77), (0.58, 0.06, 1.06), 0.011, STEEL, (46, 48, 54), sides=6)
dm.rod((0.58, 0.06, 1.06), (0.44, -0.02, 1.12), 0.010, STEEL, (46, 48, 54), sides=6)
dm.box((0.36, -0.07, 1.10), (0.48, 0.03, 1.135), STEEL, (38, 40, 44))
dm.box((0.38, -0.05, 1.094), (0.46, 0.01, 1.102), WHITE, (255, 240, 198), light=1.45)

dm.solid((-0.86, -0.39, 0), (0.86, 0.39, 0.748))
dk.occupies((-0.86, -0.39, 0), (0.86, 0.39, 1.14))
dm.make()

# Frosted pale-sage tempered-glass tabletop (zero see-through-floor warning, crisp glossy office look!)
dglass = sets.Set(p, 'desk glass', (DESK_X, DESK_Y, F), 90, 71)
dglass.mesh.box((-0.86, -0.39, 0.728), (0.86, 0.39, 0.745), DESKGLASS_T, (255, 255, 255), fit=True)
dglass.mesh.make()

# Desk phone & tired casting director's coffee mug
sets.telephone(p, (DESK_X + 0.34, DESK_Y - 0.14, F + 0.745), 270, colour=(220, 212, 192), seed=72)
sets.cup(p, (DESK_X - 0.56, DESK_Y - 0.12, F + 0.745), 180, (148, 66, 48), mug=True, seed=73)
# Wastebin beside desk leg
prop(2613, DESK_X + 1.12, DESK_Y - 0.10, 0)
# Casting director's swivel office chair (1806: front is +y -> Set facing 270 looks NORTH +y squarely at desk!)
prop(1806, DESK_X + 0.42, DESK_Y - 0.88, 270)

# Two clean centered metal filing cabinets along the south casting wall + archive boxes on top (no overlap!)
prop(2065, 7.62, -13.34, 270)   # 2065 filing cabinet (cream/walnut drawers facing north +y)
prop(2066, 8.38, -13.34, 270)   # 2066 filing cabinet (green-grey steel drawers facing north +y)
p.explain('backwards: the front of cj_m_fileing2',
          'model 2066 is not in fronts.backs so the checker assumes back=+y; inside_2.png confirms its three drawer fronts face north (+y) into the room')
abox = sets.Set(p, 'archive boxes', (0, 0, 0), 270, 75)
abox.mesh.box((7.38, -13.48, F + 1.42), (7.86, -13.06, F + 1.72), CEIL_T, (186, 156, 116),
              faces={'Y': dict(texture='cl_archive', colour=(255, 255, 255), fit=True)})
abox.mesh.box((8.14, -13.48, F + 1.42), (8.62, -13.06, F + 1.70), CEIL_T, (192, 162, 122),
              faces={'Y': dict(texture='cl_archive', colour=(255, 255, 255), fit=True)})
abox.mesh.make()

# ---------------------------------------------------------------------------------------------------- CEILING LIGHTING
# Flush warm brass-bezel domes in the waiting lobby (NO cone shades!)
sets.ceiling_lamps(p, (-0.85, -9.85, F), 270, H - F, rows=2, columns=2, spacing=(3.2, 3.6), style='dome', colour=(255, 240, 206), seed=80)
# Clean fluorescent studio office tubes in the east casting area
sets.ceiling_lamps(p, (6.95, -9.85, F), 270, H - F, rows=2, columns=2, spacing=(2.9, 3.4), style='tube', colour=(244, 248, 240), seed=81)

# ---------------------------------------------------------------------------------------------------- PEOPLE (4 total!)
# Tired casting lady (150 WFYBU) standing behind her glass desk facing north toward lobby & stage
CLERK = (DESK_X - 0.16, DESK_Y - 0.84)
# Customers enter via ramp, sign in at front table, check call sheet, or approach casting desk
PAY = (DESK_X - 0.05, DESK_Y + 0.96)
NODES = [
    (DOOR_C, -4.40),                # 1: bottom/mid of concrete landing outside door
    (DOOR_C, -8.25),                # 2: inside lobby aligned straight with studio office door!
    (0.85, -8.30),                  # 3: center lobby walkway
    (-2.86, -8.05),                 # 4: at sign-in table under W1
    (2.35, -10.80),                 # 5: looking at call sheet / headshot wall
    (4.65, -8.25),                  # 6: straight through studio office door into casting room
    (5.33, -11.02),                 # 7: front of casting lady's glass desk
    (6.55, -8.90),                  # 8: beside tripod / studio check spot
    (4.65, -9.85),                  # 9: clear inside studio before desk & partition mirror
]
LINKS = '1-2,2-3,3-4,2-5,3-5,2-6,6-9,9-7,6-8,5-3'
# Exits tucked out of sight along the blank bungalow front wall between the windows (walkable & hidden!)
EXITS = [(-0.90, -5.80), (-1.40, -5.80)]
SPOTS = [(7, 180), (4, 0), (5, 90), (8, 90)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.2), *local(X1, Y1, H + 0.25))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.CastingLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.CastingLS]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=25,50
Clerk=150, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=7, %.0f
''' % (box, ANGLE % 360, node(2.8, -10.0), *local(*CLERK, F + 1.0), turn(0), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(180))

# Three hopeful waiting actors in the lobby (two seated on the waiting row, one checking herself in the big west mirror!)
CROWD = [
    (147, (WAIT_XS[0], WAIT_Y + 0.45), 0, 'PED, SEAT_idle'),       # young actor in jacket, seated chair 1
    (98,  (WAIT_XS[2], WAIT_Y + 0.45), 0, 'PED, SEAT_idle'),       # hopeful actor, seated chair 3
    (216, (-3.15, -9.95), 90, 'COP_AMBIENT, Copbrowse_loop'),      # young actress checking her look in west mirror
]
p.ini += '\n[Crowd.CastingLS]\nRadius=45\nCenter=%s\n' % node(2.8, -10.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_C, -2.50, -2.0)
p.opening((DOOR[0], Y1, F), (DOOR[1], -6.422, DOOR[2]), axis=1)
for a, b in NORTH_WINDOWS:
    p.opening((a, Y1, N_SILL), (b, -6.422, N_HEAD), axis=1)
for a, b in WEST_WINDOWS:
    p.opening((-4.438, a, W_SILL), (X0, b, W_HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (DOOR_C, -8.25),
    'sign in table': (-2.86, -8.05),
    'west mirror': (-3.15, -9.95),
    'waiting row': (-1.05, -12.00),
    'headshot wall': (1.55, -12.00),
    'call sheet': (2.55, -11.95),
    'casting desk': PAY,
    'behind desk': CLERK,
    'camera tripod': (5.95, -10.20),
    'grey sweep mark': (9.05, -10.20),
    'partition mirror': (4.65, -10.80),
    'filing cabinets': (8.05, -12.10),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_C, -7.60, F + 1.65), (0.85, -8.60, F + 1.65), (-2.60, -9.80, F + 1.65), (-1.05, -10.40, F + 1.65),
    (2.35, -11.40, F + 1.65), (4.65, -9.20, F + 1.65), (5.38, -10.60, F + 1.65), (6.50, -9.40, F + 1.65),
    (8.60, -9.60, F + 1.65), (8.60, -11.40, F + 1.65), (6.20, -7.60, F + 1.65), (-1.80, -7.60, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((DOOR_C, 4.8, -0.3), (DOOR_C, -6.5, -0.6), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((3.2, -10.16, 15.5), (3.2, -10.14, -1.5), (1280, 800), 54, cut=B.position[2] + 0.90)
    above.save(os.path.join(folder, 'above.png'))
    # Inside 1: from just inside the front door sweeping west across waiting row, headshot wall, big mirror & lobby
    inside_1 = look((2.75, -7.35, F + 1.62), (-2.60, -11.80, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    # Inside 2: from the lobby doorway looking east across glass desk, tripod camcorder, spotlights & grey backdrop
    inside_2 = look((3.95, -7.45, F + 1.62), (8.65, -10.85, F + 1.12), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    # Extra inspection shots
    stage = look((5.00, -8.10, F + 1.55), (9.20, -10.50, F + 1.15), (1280, 800), 74)
    stage.save(os.path.join(folder, 'stage.png'))
    headshots = look((-0.40, -9.40, F + 1.55), (-0.40, -13.68, F + 1.48), (1280, 800), 76)
    headshots.save(os.path.join(folder, 'headshots.png'))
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
