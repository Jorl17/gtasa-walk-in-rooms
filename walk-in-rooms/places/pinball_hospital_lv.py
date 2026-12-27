"""The Pinball Hospital: a workshop in a row of small business units in the south-east of Las Venturas (model shop06_lvs, the
second unit of the east front, on a side street). Worn out pinball tables, slot machines from before the war and arcade cabinets wait
here in rows with a card on the leg. One lies open under the lamp. Machine number 7 stands by the window and anybody may play it for a
nickel: the owner and his wife met at it, and they still keep their score on its side.

The building is not turned, so the frame of the building is the frame of the world. Inside this file a point of the room is (u, w, h):
u metres from the front wall into the room, w metres from the south wall to the north wall, h metres over the floor."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import cut
import dff
import film
import life
import moving
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('PinballHospitalLV', 'shop06_lvs', (2387, 993), 100340)

# ------------------------------------------------------------------------------------------------ measures, in the frame of the building
GROUND = -4.0                     # the pavement
F = GROUND + 0.08                 # our floor
TALL = 3.05
FACE, INNER = 30.0, 29.78         # the outer and the inner face of the front wall
SOUTH, NORTH = -18.85, -8.65      # the side walls
DEEP, WIDE = 6.6, NORTH - SOUTH
BACK = INNER - DEEP
# What the painted front of this unit shows, along y. We open exactly these.
DOOR_A = (-18.56, -16.81)         # the painted door with a slit: our patients come in here
DOOR_B = (-16.15, -14.45)         # the painted glass door: our front door
PANE = (-13.80, -9.45)            # the painted window
HEAD = -1.03 - F                  # the top of the painted window and of the lights over the doors, over our floor
SILL = -3.42 - F
A_MID, B_MID = -17.69, -15.30
A_HOLE, B_HOLE = (A_MID - 0.445, A_MID + 0.445), (B_MID - 0.72, B_MID + 0.72)
DOOR_X = 29.93

W, WOOD, STEEL = 'pb_white', 'pb_wood', 'pb_steel'
INK, CREAM, PAPER, BRASS, CHROME = (40, 34, 44), (232, 222, 196), (244, 238, 222), (214, 170, 80), (196, 200, 208)


def at(u, w, h):
    return np.array((INNER - u, SOUTH + w, F + h), float)


# ------------------------------------------------------------------------------------------------ pictures
def font(size, name='arialbd'):
    return ImageFont.truetype(name + '.ttf', size)


def fitted(d, x, y, text, face, size, colour, width, **options):
    while d.textlength(text, font=font(size, face)) > width:
        size -= 1
    d.text((x, y), text, font=font(size, face), fill=colour, anchor='mm', **options)


def worn(im, seed, amount=1.0):
    a = np.asarray(im.convert('RGB'), float)
    rng = np.random.default_rng(seed)
    soft = np.asarray(Image.fromarray((rng.random((max(2, a.shape[0] // 16), max(2, a.shape[1] // 16))) * 255).astype(np.uint8)).resize(
        (a.shape[1], a.shape[0]), Image.BICUBIC), float)
    a = a * (1 + amount * (soft[..., None] - 128) / 128 * 0.07) + rng.normal(0, 3 * amount, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def game_art(archive, name, size, key_white=False):
    """A texture of the game. key_white: the white around a figure becomes see-through."""
    if archive == 'particle' or archive.startswith('ld_'):
        import assets
        import glob
        path = glob.glob(assets.GAME + 'models/%s.txd' % archive) + glob.glob(assets.GAME + 'models/txd/%s.txd' % archive)
        data = open(path[0], 'rb').read() if path else assets.files().get(archive + '.txd')
        im = txd.decode(txd.textures(data)[name])
    else:
        im = txd.decode(txd.find(archive, name))
    im = im.convert('RGBA')
    if key_white:
        marked = im.convert('RGB')
        for corner in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1), (im.width // 4, 0), (3 * im.width // 4, 0)):
            if sum(marked.getpixel(corner)) > 700:
                ImageDraw.floodfill(marked, corner, (255, 0, 255), thresh=30)
        a = np.array(im)
        a[(np.asarray(marked) == (255, 0, 255)).all(2), 3] = 0
        im = Image.fromarray(a)
    return im.resize(size, Image.LANCZOS)


def put(sheet, art, xy, angle=0, shine=False):
    art = art.rotate(angle, expand=True, resample=Image.BICUBIC)
    if shine:       # black is see-through, as for the moon and the lights of the game
        a = np.array(art)
        a[..., 3] = np.clip(a[..., :3].max(2).astype(int) * 2, 0, 255)
        art = Image.fromarray(a)
    sheet.paste(art, (int(xy[0]), int(xy[1])), art)


STARS = game_art('ld_spac', 'backgnd', (256, 256)).convert('RGB')


def title(d, y, text, colour, edge=(20, 10, 30), size=40):
    fitted(d, 128, y, text, 'ariblk', size, colour, 232,
           stroke_width=4, stroke_fill=edge)


def frame_lines(d, colour):
    d.rectangle((3, 3, 252, 252), outline=colour, width=6)
    d.rectangle((12, 12, 243, 243), outline=(20, 14, 30), width=3)


def glass_rocket():
    im = STARS.copy()
    put(im, game_art('ld_spac', 'ex2', (90, 90)), (40, 165))
    put(im, game_art('ld_spac', 'ex1', (62, 62)), (30, 195))
    put(im, game_art('ld_spac', 'rockshp', (150, 150)), (55, 62), -32)
    put(im, game_art('particle', 'coronamoon', (54, 54)), (188, 74), shine=True)
    d = ImageDraw.Draw(im)
    title(d, 40, 'BLAST OFF!', (255, 196, 60))
    frame_lines(d, (230, 90, 40))
    return im


def glass_moon():
    im = Image.fromarray((np.asarray(STARS, float) * (0.6, 0.7, 1.3) + (8, 6, 34)).clip(0, 255).astype(np.uint8))
    put(im, game_art('particle', 'coronamoon', (176, 176)), (40, 62), shine=True)
    for x, y, s in ((18, 80, 46), (196, 190, 60), (200, 66, 30)):
        put(im, game_art('particle', 'coronastar', (s, s)), (x, y), shine=True)
    d = ImageDraw.Draw(im)
    title(d, 40, 'MOONLIGHT', (210, 226, 255), (30, 30, 90))
    title(d, 228, 'MAMBO', (255, 150, 200), (60, 20, 70), 34)
    frame_lines(d, (130, 140, 220))
    return im


def glass_cowboy():
    im = pictures.photo((-300.0, 1460.0, 77.0), (-200.0, 1560.0, 90.0), (256, 256), radius=250).convert('RGB')
    a = np.asarray(im, float) * (1.15, 0.85, 0.6) + (30, 8, 0)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
    put(im, game_art('vgnfremntsgn', 'averysign1_256', (196, 196), key_white=True), (30, 60))
    d = ImageDraw.Draw(im)
    title(d, 40, 'HIGH NOON', (255, 236, 170), (110, 40, 20))
    frame_lines(d, (190, 130, 50))
    return im.convert('RGB')


def pin_part(x, y, lean=0.0):
    """One bowling pin, 38 cm, turned on a lathe: the profile of a real one."""
    profile = ((0.0, 0.026), (0.03, 0.045), (0.11, 0.060), (0.18, 0.047), (0.25, 0.023), (0.29, 0.026), (0.34, 0.032), (0.375, 0.02), (0.385, 0.0))
    v, t, mats = [], [], []
    for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
        for k in range(14):
            a, b = 2 * math.pi * k / 14, 2 * math.pi * (k + 1) / 14
            n = len(v)
            v += [(x + r * math.cos(q) + lean * z, y + r * math.sin(q), z) for z, r, q in ((z0, r0, a), (z0, r0, b), (z1, r1, b), (z1, r1, a))]
            t += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
            mats += [1 if 0.24 < (z0 + z1) / 2 < 0.29 else 0] * 2
    v = np.array(v)
    normal = v - np.stack([np.full(len(v), x), np.full(len(v), y), v[:, 2]], 1)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True) + 1e-9
    shade = (190 + 60 * np.clip(normal @ np.array((0.4, -0.8, 0.45)), 0, 1)).astype(np.uint8)
    day = np.stack([shade, shade, shade, np.full(len(v), 255)], 1).astype(np.uint8)
    materials = [dff.material('', (244, 240, 230, 255)), dff.material('', (190, 40, 40, 255))]
    return dff.Part(v, np.array(t), np.array(mats), materials, np.zeros((len(v), 2)), normal, day, day)


def glass_bowling():
    parts = [pin_part(0, 0), pin_part(-0.17, 0.2), pin_part(0.17, 0.2), pin_part(-0.34, 0.4, -0.45), pin_part(0.34, 0.42, 0.55)]
    things = [scene.Thing('pins', '', (0, 0, 0), np.eye(3), parts)]
    shot = scene.picture(things, (0.02, -0.95, 0.33), (0.02, 0.1, 0.2), (512, 512), 52)
    a = np.array(shot.convert('RGBA'))
    a[(abs(a[..., :3].astype(int) - (150, 185, 215)) <= 4).all(2), 3] = 0
    cutout = Image.fromarray(a).resize((256, 256), Image.LANCZOS)
    im = Image.new('RGB', (256, 256), (26, 74, 110))
    d = ImageDraw.Draw(im)
    for k in range(18):
        d.pieslice((-120, -10, 376, 486), k * 20, k * 20 + 10, fill=(34, 110, 140))
    put(im, cutout, (0, 10))
    d = ImageDraw.Draw(im)
    title(d, 40, 'PERFECT TEN', (255, 220, 90), (120, 30, 30))
    frame_lines(d, (220, 70, 60))
    return im


def glass_bees():
    im = game_art('ld_grav', 'sky', (256, 256)).convert('RGB')
    put(im, game_art('ld_grav', 'hon', (130, 150)), (63, 98))
    put(im, game_art('ld_grav', 'bee1', (86, 86)), (8, 72), -25)
    put(im, game_art('ld_grav', 'bee2', (78, 78)), (170, 96), 30)
    d = ImageDraw.Draw(im)
    title(d, 40, 'HONEY MONEY', (255, 200, 40), (60, 30, 10))
    frame_lines(d, (230, 160, 30))
    return im


def glass_sweethearts():
    im = Image.new('RGB', (256, 256), (96, 18, 52))
    d = ImageDraw.Draw(im)
    for k in range(24):
        d.pieslice((-130, -100, 386, 416), k * 15, k * 15 + 7, fill=(130, 28, 66))
    put(im, game_art('ld_slot', 'cherry', (120, 90), key_white=True), (68, 92))
    put(im, game_art('ld_slot', 'bell', (74, 56), key_white=True), (12, 178))
    put(im, game_art('ld_slot', 'bell', (74, 56), key_white=True), (170, 178))
    d = ImageDraw.Draw(im)
    title(d, 40, 'SWEETHEARTS', (255, 226, 230), (150, 20, 60))
    fitted(d, 128, 224, '7', 'ariblk', 42, (255, 220, 90), 60, stroke_width=3, stroke_fill=(60, 10, 30))
    frame_lines(d, (235, 190, 90))
    return im


def playfield(seed, ground, ring):
    """The painted board under the glass of a table: lanes, targets and lamps. Drawn, as the printer of such boards did it."""
    im = Image.new('RGB', (128, 256), ground)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for k in range(12):
        d.pieslice((-40, 40, 168, 248), k * 30, k * 30 + 13, fill=tuple(int(c * 0.75) for c in ground))
    d.arc((6, 6, 122, 120), 180, 360, fill=ring, width=4)
    d.line((112, 60, 112, 250), fill=(30, 20, 20), width=3)
    for x in (30, 52, 74, 96):
        d.line((x, 22, x, 42), fill=CREAM, width=3)
    for x, y in ((38, 78), (86, 78), (62, 108)):
        d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=ring, outline=CREAM, width=4)
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(250, 230, 120))
    for k in range(5):
        d.ellipse((24 + 16 * k, 148, 34 + 16 * k, 158), fill=(250, 220, 90) if rng.random() > 0.4 else (200, 60, 50))
    for y in range(174, 214, 12):
        d.rectangle((8, y, 15, y + 8), fill=CREAM)
    d.polygon([(10, 200), (40, 232), (10, 232)], fill=ring)
    d.polygon([(108, 200), (78, 232), (108, 232)], fill=ring)
    d.line((36, 228, 56, 240), fill=(235, 235, 235), width=7)
    d.line((82, 228, 62, 240), fill=(235, 235, 235), width=7)
    d.ellipse((55, 244, 63, 252), fill=(12, 8, 8))
    return worn(im, seed, 1.0)


def tag(lines, seed, ink=(36, 40, 92)):
    """A card of the workshop: card stock with a hole for the string, written with a pen."""
    im = Image.new('RGB', (256, 160), (232, 214, 164))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 68, 30, 88), fill=(150, 130, 90), outline=(120, 90, 50), width=3)
    d.rectangle((40, 8, 248, 152), outline=(160, 120, 80), width=3)
    y = 80 - 22 * (len(lines) - 1)
    for line in lines:
        fitted(d, 144, y, line, 'segoeprb', 34, ink, 190)
        y += 44
    return worn(im, seed, 1.2).resize((192, 120), Image.LANCZOS)


def paper_note(lines, seed, size=(256, 192), paper=PAPER, face='segoepr', head=None):
    im = Image.new('RGB', size, paper)
    d = ImageDraw.Draw(im)
    y = 28
    if head:
        fitted(d, size[0] / 2, y, head, 'georgiab', 30, (130, 30, 30), size[0] - 24)
        y += 42
    for line in lines:
        fitted(d, size[0] / 2, y, line, face, 26, (40, 36, 60), size[0] - 24)
        y += 33
    return worn(im, seed, 0.8)


def score_card():
    im = Image.new('RGB', (192, 256), (238, 232, 208))
    d = ImageDraw.Draw(im)
    fitted(d, 96, 24, 'FRIDAYS', 'segoeprb', 30, (40, 36, 80), 170)
    d.line((16, 46, 176, 46), fill=(160, 60, 60), width=3)
    d.line((96, 46, 96, 190), fill=(160, 60, 60), width=3)
    fitted(d, 52, 66, 'Doris', 'segoepr', 28, (150, 30, 70), 76)
    fitted(d, 142, 66, 'Walt', 'segoepr', 28, (30, 50, 120), 76)
    for x0 in (20, 110):
        rows = 4 if x0 == 20 else 3
        for r in range(rows):
            y = 90 + 26 * r
            for k in range(4):
                d.line((x0 + 10 * k, y, x0 + 10 * k - 3, y + 18), fill=INK, width=3)
            d.line((x0 - 8, y + 14, x0 + 36, y + 3), fill=INK, width=3)
    fitted(d, 96, 222, 'she lets me win', 'segoepr', 22, (30, 50, 120), 170)
    d.text((96, 244), 'she does not', font=font(16, 'segoepr'), fill=(150, 30, 70), anchor='mm')
    return worn(im, 31, 1.0)


def drawer_front():
    """Twenty-four small drawers with a brass holder and a label each."""
    im = Image.new('RGB', (512, 512), (90, 62, 40))
    d = ImageDraw.Draw(im)
    names = ('BUMPERS', 'SPRINGS', 'LAMPS 6 V', 'RUBBERS', 'COILS', 'FUSES', 'BALLS', 'FLIPPERS', 'SCREWS', 'KEYS', 'RELAYS', 'ODD ONES',
             'PLUNGERS', 'TARGETS', 'LAMPS 12 V', 'GLASS CLIPS', 'LEGS', 'BOLTS', 'SOLDER', 'SOCKETS', 'COIN SLIDES', 'TOKENS', 'BELLS', 'WALT ONLY')
    for k, name in enumerate(names):
        x, y = 6 + (k % 4) * 126, 6 + (k // 4) * 83
        d.rectangle((x, y, x + 120, y + 76), fill=(150 - 4 * (k % 3), 104, 64), outline=(58, 36, 22), width=4)
        d.rectangle((x + 14, y + 12, x + 106, y + 36), fill=CREAM, outline=(160, 120, 50), width=3)
        fitted(d, x + 60, y + 24, name, 'courbd', 19, INK, 84)
        d.ellipse((x + 50, y + 48, x + 70, y + 66), fill=(206, 166, 84), outline=(90, 66, 30), width=3)
    return worn(im, 33, 1.3)


def sign_front():
    im = Image.new('RGB', (1024, 128), (238, 228, 198))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, 1019, 123), outline=(150, 30, 34), width=9)
    for x in (62, 962):
        d.ellipse((x - 40, 24, x + 40, 104), fill=CHROME, outline=(70, 70, 80), width=4)
        d.ellipse((x - 24, 38, x - 4, 56), fill=(250, 250, 255))
    fitted(d, 512, 50, 'THE PINBALL HOSPITAL', 'georgiab', 70, (150, 30, 34), 800)
    fitted(d, 512, 102, 'TABLES  -  CABINETS  -  OLD MACHINES MADE WELL', 'arialbd', 26, (40, 50, 90), 800)
    return worn(im, 35, 1.6)


def linoleum():
    """Old workshop linoleum: two close browns in squares, scuffed."""
    im = Image.new('RGB', (128, 128))
    d = ImageDraw.Draw(im)
    for i in range(2):
        for j in range(2):
            d.rectangle((i * 64, j * 64, i * 64 + 63, j * 64 + 63), fill=(128, 100, 76) if (i + j) % 2 else (146, 118, 90))
    return worn(im, 36, 3.0)


def speckle(base, dots, seed, n=260, r=(2, 6)):
    im = Image.new('RGB', (128, 128), base)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x, y, s = rng.integers(0, 122), rng.integers(0, 122), rng.integers(*r)
        c = dots[int(rng.integers(len(dots)))]
        d.ellipse((x, y, x + s * 2, y + s * 2), fill=c, outline=tuple(int(q * 0.55) for q in c))
    return im


def steel_picture():
    a = np.random.default_rng(37).normal(204, 3, (64, 1)).repeat(64, 1) + np.random.default_rng(38).normal(0, 3, (64, 64))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGB')


def pack(images, size):
    """All pictures on one sheet. Returns the sheet and name -> texture points (lower left, lower right, upper right, upper left)."""
    sheet, places, rows = Image.new('RGB', size, (30, 28, 36)), {}, []
    for name, im in sorted(images.items(), key=lambda item: (-item[1].height, -item[1].width)):
        row = next((r for r in rows if r[1] >= im.height and r[2] + im.width <= size[0]), None)
        if row is None:
            row = [rows[-1][0] + rows[-1][1] + 2 if rows else 0, im.height, 0]
            assert row[0] + im.height <= size[1], 'the sheet is full at %s' % name
            rows.append(row)
        x, y = row[2], row[0]
        row[2] += im.width + 2
        sheet.paste(im.convert('RGB'), (x, y))
        a, b, c, d = (x + 1) / size[0], (y + 1) / size[1], (x + im.width - 1) / size[0], (y + im.height - 1) / size[1]
        places[name] = [(a, d), (c, d), (c, b), (a, b)]
    return sheet, places


ART = {'rocket': glass_rocket(), 'moon': glass_moon(), 'cowboy': glass_cowboy(), 'bowling': glass_bowling(), 'bees': glass_bees(),
       'hearts': glass_sweethearts()}
ART = {name: im.resize((252, 252), Image.LANCZOS) for name, im in ART.items()}     # four to a row of their sheet
ART['drawers'] = drawer_front()
PAPERS = {
    'field1': playfield(1, (40, 70, 140), (220, 60, 50)), 'field2': playfield(2, (46, 120, 90), (240, 170, 40)),
    'field3': playfield(3, (170, 70, 60), (60, 90, 180)), 'field7': playfield(7, (130, 30, 70), (230, 190, 90)),
    'tag_tilt': tag(('tilts for', 'no reason'), 11), 'tag_sing': tag(('sings', 'at night'), 12), 'tag_nickel': tag(('eats every', 'third nickel'), 13),
    'tag_flip': tag(('left flipper', 'is tired'), 14), 'tag_coil': tag(('new coil', 'then test'), 15), 'tag_snow': tag(('shows only', 'snow'), 16),
    'tag_cherry': tag(('stuck on', 'cherries'), 17), 'tag_1938': tag(('from 1938', 'go gently'), 18),
    'playme': paper_note(('5 cents a game', 'anybody may play', 'not for sale'), 21, (256, 176), (248, 226, 120), 'arialbd', 'No. 7'),
    'scores': score_card(),
    'prices': paper_note(('Look at it   $5', 'Flipper   $18', 'Back glass  ask', 'House call  $30', 'No estimates on Friday'), 22, (256, 256),
                         head='THE FEES', face='courbd'),
    'ledger': paper_note(('Mon  2 coils, Rocket', 'Tue  glass for Moon', 'Wed  Mrs. Ito, $18', 'Thu  nickel jar: full'), 23, (256, 192)),
    'soon': paper_note(('Do not switch on', 'the one on the table.', 'It bites.  -D'), 24, (256, 144), (250, 240, 150)),
    'patients': paper_note(('TRADE DOOR',), 25, (256, 96), (232, 226, 204), 'georgiab', 'PATIENTS'),
}
UV, ON = {}, {}
for sheet_name, members, size in (('pb_glass', ART, (1024, 1024)), ('pb_paper', PAPERS, (1024, 1024))):
    sheet, places = pack(members, size)
    p.texture(sheet_name, sheet)
    UV.update(places)
    ON.update(dict.fromkeys(places, sheet_name))
p.texture(W, Image.new('RGB', (16, 16), (244, 244, 240)), plain=True)
p.texture(STEEL, steel_picture(), plain=True)
p.texture('cj_coinop2', like=('cj_coin_op', 'cj_coinop2'))
p.texture(WOOD, like=('contachou1_lae2', 'cj_wood1'), plain=True)
p.texture('pb_lino', linoleum(), plain=True)
p.texture('pb_coins', speckle((70, 60, 40), ((206, 170, 90), (200, 200, 205), (170, 110, 70), (228, 196, 110)), 39), plain=True)
p.texture('pb_glassy', Image.new('RGBA', (16, 16), (170, 200, 205, 45)), plain=True)
p.texture('pb_sign', sign_front())


# ------------------------------------------------------------------------------------------------ the building
def open_the_building():
    """Cut the painted doors and the painted window out of the front, and take out the collision where the room is."""
    holes = [(y0, y1, GROUND - 0.05, F + HEAD) for y0, y1 in (DOOR_A, DOOR_B)] + [(PANE[0], PANE[1], F + SILL, F + HEAD)]
    parts = []
    for q in p.building.parts:
        for y0, y1, z0, z1 in holes:
            q = cut.part(q, (29.6, y0, z0), (30.4, y1, z1))
        parts.append(q)
    solid = p.building.collision
    solid = cut.collision(solid, (BACK - 0.1, SOUTH - 0.1, F - 0.05), (30.3, NORTH + 0.1, F + TALL))
    solid.name, solid.model = p.building.collision.name, p.building.collision.model
    p.change_building(parts=parts, collision=solid)


open_the_building()
base = sets.Set(p, 'room', (0, 0, 0), -90, 0)    # its frame is the frame of the building
m = base.mesh
lit = sets.Set(p, 'lit', (0, 0, 0), -90, 0).mesh          # things that glow in the dark
glass = sets.Set(p, 'glass', (0, 0, 0), -90, 0).mesh


def corners(u0, w0, h0, u1, w1, h1):
    a, b = at(u0, w0, h0), at(u1, w1, h1)
    return np.minimum(a, b), np.maximum(a, b)


def box(u0, w0, h0, u1, w1, h1, texture=W, colour=(255, 255, 255), solid=False, mesh=None, **options):
    low, high = corners(u0, w0, h0, u1, w1, h1)
    (mesh or m).box(low, high, texture, colour, **options)
    if solid:
        m.solid(low, high)


def solid(u0, w0, h0, u1, w1, h1):
    m.solid(*corners(u0, w0, h0, u1, w1, h1))


def occupies(u0, w0, u1, w1, h=1.6):
    base.occupies(*corners(u0, w0, 0, u1, w1, h))


def rod(a, b, radius, texture=STEEL, colour=(255, 255, 255), mesh=None, **options):
    (mesh or m).rod(at(*a), at(*b), radius, texture, colour, **options)


def tube(points, colour, radius=0.006, mesh=None):
    for a, b in zip(points, points[1:]):
        rod(a, b, radius, W, colour, mesh=mesh, sides=4, caps=False)


def quad(name, points, normal, mesh=None, light=1.05):
    """A picture of a sheet on four corners, given as lower left, lower right, upper right, upper left for who looks at it."""
    (mesh or m).face(points, normal, ON[name], uv=UV[name], light=light)


def on_wall(name, u, w, h, facing, width, height, lift=0.012, mesh=None, turn=0.0, light=1.05):
    """A picture on an upright face. facing: (du, dw) of its front. turn: degrees, for a paper that hangs crooked."""
    n = np.array((-facing[0], facing[1], 0.0))
    right = np.cross((0, 0, 1), n)
    up = np.array((0, 0, 1.0))
    a = math.radians(turn)
    right, up = right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a)
    c = at(u, w, h) + n * lift
    quad(name, [c + right * i * width / 2 + up * j * height / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], n, mesh, light)


def flat(name, u, w, h, width, depth, toward=(1, 0), mesh=None):
    """A paper that lies flat. toward: (du, dw) from the reader to the far side of the paper."""
    far = np.array((-toward[0], toward[1], 0.0))
    right = np.cross(far, (0, 0, 1))
    c = at(u, w, h)
    quad(name, [c + right * i * width / 2 + far * j * depth / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 0, 1), mesh)


class Table:
    """The frame of a pinball table: a across from left to right for the player, b from its front end away from the player."""

    def __init__(self, u, w, forward):
        self.f = np.array((forward[0], forward[1], 0.0))     # in (u, w, h)
        self.f_b = np.array((-forward[0], forward[1], 0.0))  # in the frame of the building
        self.r_b = np.cross(self.f_b, (0, 0, 1))
        self.o = at(u, w, 0)

    def __call__(self, a, b, h):
        return self.o + self.r_b * a + self.f_b * b + np.array((0, 0, h))

    def box(self, a0, b0, h0, a1, b1, h1, texture=W, colour=(255, 255, 255), is_solid=False, mesh=None, **options):
        x, y = self(a0, b0, h0), self(a1, b1, h1)
        low, high = np.minimum(x, y), np.maximum(x, y)
        (mesh or m).box(low, high, texture, colour, **options)
        if is_solid:
            m.solid(low, high)

    def quad(self, name, a0, b0, h0, a1, b1, h1, normal, mesh=None, light=1.05):
        """From (a0, b0, h0), the lower left, to (a1, b1, h1), the upper right. normal: 'up' or 'player'."""
        if normal == 'up':
            points = [self(a0, b0, h0), self(a1, b0, h0), self(a1, b1, h1), self(a0, b1, h1)]
            n = (0, 0, 1)
        else:
            points = [self(a0, b0, h0), self(a1, b0, h0), self(a1, b1, h1), self(a0, b1, h1)]
            n = -self.f_b
        quad(name, points, n, mesh, light)


HALF, LONG = 0.30, 1.32
SEVEN = 2.0                          # how far from the front wall machine number 7 stands
FRONT_TOP, BACK_TOP = 0.93, 1.05


def pinball(t, art, field, body, trim, card, on=False, head=True):
    """A pinball table with four legs, a painted board, a back box with its painted glass and a card on the front right leg.
    on: it is switched on, and its glass glows."""
    lo_f, lo_b = 0.70, 0.78
    # Legs: the back ones are longer.
    for a in (-HALF + 0.035, HALF - 0.035):
        for b, h in ((0.07, lo_f), (LONG - 0.09, lo_b)):
            m.rod(t(a, b, 0), t(a, b, h + 0.05), 0.022, STEEL, CHROME, sides=6, caps=False)
            m.rod(t(a, b, 0), t(a, b, 0.025), 0.038, STEEL, (90, 90, 96), sides=6)
    # The cabinet: a box that rises to the back.
    for a, n in ((-HALF, -t.r_b), (HALF, t.r_b)):
        side = [t(a, 0, lo_f), t(a, LONG, lo_b), t(a, LONG, BACK_TOP), t(a, 0, FRONT_TOP)]
        m.face(side, n, W, body, light=0.95)
        stripe = a + (0.002 if a > 0 else -0.002)
        m.face([t(stripe, 0.12, 0.76), t(stripe, LONG - 0.1, 0.86), t(stripe, LONG - 0.1, 0.93), t(stripe, 0.12, 0.83)], n, W, trim, light=1.0)
    m.face([t(-HALF, 0, lo_f), t(HALF, 0, lo_f), t(HALF, 0, FRONT_TOP), t(-HALF, 0, FRONT_TOP)], -t.f_b, W, body, light=1.0)
    m.face([t(-HALF, LONG, lo_b), t(HALF, LONG, lo_b), t(HALF, LONG, BACK_TOP), t(-HALF, LONG, BACK_TOP)], t.f_b, W, body, light=0.8)
    m.face([t(-HALF, 0, lo_f), t(HALF, 0, lo_f), t(HALF, LONG, lo_b), t(-HALF, LONG, lo_b)], (0, 0, -1), W, body, light=0.6)
    t.quad(field, -HALF, 0.02, FRONT_TOP - 0.011, HALF, LONG, BACK_TOP - 0.012, 'up', lit if on else None, 1.25 if on else 1.0)
    for a0, a1 in ((-HALF - 0.004, -HALF + 0.03), (HALF - 0.03, HALF + 0.004)):     # the rails of the glass
        top = [t(a0, 0, FRONT_TOP + 0.014), t(a1, 0, FRONT_TOP + 0.014), t(a1, LONG, BACK_TOP + 0.014), t(a0, LONG, BACK_TOP + 0.014)]
        m.face(top, (0, 0, 1), STEEL, CHROME)
        for a, n in ((a0, -t.r_b), (a1, t.r_b)):
            m.face([t(a, 0, FRONT_TOP - 0.02), t(a, LONG, BACK_TOP - 0.02), t(a, LONG, BACK_TOP + 0.014), t(a, 0, FRONT_TOP + 0.014)], n, STEEL, CHROME, light=0.85)
    t.box(-HALF, -0.025, FRONT_TOP - 0.035, HALF, 0.05, FRONT_TOP + 0.022, STEEL, CHROME)
    for x, z in ((-0.21, 0.82), (0.21, 0.82)):          # the coin door and the buttons at the sides
        m.rod(t(np.sign(x) * HALF, 0.11, 0.86), t(np.sign(x) * (HALF + 0.025), 0.11, 0.86), 0.022, W, (200, 40, 40), sides=8)
    t.box(-0.09, -0.012, 0.73, 0.09, 0.0, 0.87, STEEL, (150, 150, 158), skip='')
    m.rod(t(0.21, 0.0, 0.83), t(0.21, -0.09, 0.83), 0.01, STEEL, CHROME, sides=6)      # the plunger
    m.rod(t(0.21, -0.09, 0.83), t(0.21, -0.13, 0.83), 0.026, W, (30, 30, 34), sides=8)
    for i in range(4):     # the collision rises with the table
        t.box(-HALF, i * LONG / 4, 0, HALF, (i + 1) * LONG / 4, FRONT_TOP + (BACK_TOP - FRONT_TOP) * (i + 0.5) / 4, is_solid=True, skip='xXyYzZ')
    if head:
        t.box(-0.33, LONG - 0.19, BACK_TOP, 0.33, LONG, 1.74, W, body)
        t.box(-0.345, LONG - 0.205, 1.74, 0.345, LONG + 0.005, 1.775, STEEL, CHROME)
        front = LONG - 0.196
        t.quad(art, -0.295, front, 1.09, 0.295, front, 1.70, 'player', lit if on else m, 1.35 if on else 0.92)
        solid_box = [t(-0.345, LONG - 0.205, BACK_TOP), t(0.345, LONG, 1.775)]
        m.solid(np.minimum(*solid_box), np.maximum(*solid_box))
    if card:
        x = HALF - 0.035
        m.rod(t(x, 0.045, 0.66), t(x, 0.03, 0.56), 0.0025, W, (180, 150, 100), sides=4, caps=False)
        t.quad(card, x - 0.11, 0.028, 0.43, x + 0.07, 0.028, 0.56, 'player')
    both = [t(-HALF - 0.04, -0.14, 0), t(HALF + 0.04, LONG, 1.8)]
    base.occupies(np.minimum(*both), np.maximum(*both))


# ------------------------------------------------------------------------------------------------ the room
WALL, DADO, FRAME = (214, 206, 180), (78, 112, 104), (108, 132, 172)


def upright(axis, value, span, z0, z1, facing, colour, texture=W):
    """An upright rectangle of a wall in the frame of the building."""
    q = np.zeros((4, 3))
    q[:, axis] = value
    q[:, 1 - axis] = (span[0], span[1], span[1], span[0])
    q[:, 2] = (z0, z0, z1, z1)
    n = np.zeros(3)
    n[axis] = facing
    m.face(q, n, texture, colour, tile=2.0, light=0.95 if axis else 0.88)


def painted(axis, value, a, b, facing, z0=F, z1=F + TALL):
    for low, high, colour in ((z0, min(z1, F + 1.1), DADO), (max(z0, F + 1.1), min(z1, F + 1.16), (60, 74, 70)), (max(z0, F + 1.16), z1, WALL)):
        if high - low > 0.002:
            upright(axis, value, (a, b), low, high, facing, colour)


def pane(y0, y1, z0, z1, x=29.94):
    """Glass in the front, with a painted steel frame."""
    for a, b, c, d in ((y0, y0 + 0.045, z0, z1), (y1 - 0.045, y1, z0, z1), (y0 + 0.045, y1 - 0.045, z0, z0 + 0.045), (y0 + 0.045, y1 - 0.045, z1 - 0.045, z1)):
        m.box((x - 0.03, a, c), (x + 0.03, b, d), W, FRAME)
    glass.face([(x, y0 + 0.045, z0 + 0.045), (x, y1 - 0.045, z0 + 0.045), (x, y1 - 0.045, z1 - 0.045), (x, y0 + 0.045, z1 - 0.045)], (1, 0, 0),
               'pb_glassy', (215, 215, 215))
    m.solid((x - 0.03, y0, z0), (x + 0.03, y1, z1))


def shell():
    # Floor and ceiling in strips, so that no face is too long for the light of the game.
    for x0, x1 in zip(np.linspace(BACK, INNER, 4), np.linspace(BACK, INNER, 4)[1:]):
        for y0, y1 in zip(np.linspace(SOUTH, NORTH, 5), np.linspace(SOUTH, NORTH, 5)[1:]):
            m.face([(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)], (0, 0, 1), 'pb_lino', (232, 228, 220), tile=0.8)
            m.face([(x0, y0, F + TALL), (x1, y0, F + TALL), (x1, y1, F + TALL), (x0, y1, F + TALL)], (0, 0, -1), W, (182, 174, 160))
    m.solid((BACK, SOUTH, F - 0.12), (INNER, NORTH, F))
    m.solid((BACK, SOUTH, F + TALL), (FACE, NORTH, F + TALL + 0.06))
    for y, facing in ((SOUTH, 1), (NORTH, -1)):
        for x0, x1 in zip(np.linspace(BACK, INNER, 4), np.linspace(BACK, INNER, 4)[1:]):
            painted(1, y, x0, x1, facing)
        m.solid((BACK - 0.1, min(y, y - 0.1 * facing), F), (INNER, max(y, y - 0.1 * facing), F + TALL))
    for y0, y1 in zip(np.linspace(SOUTH, NORTH, 5), np.linspace(SOUTH, NORTH, 5)[1:]):
        painted(0, BACK, y0, y1, 1)
    m.solid((BACK - 0.12, SOUTH - 0.1, F), (BACK, NORTH + 0.1, F + TALL))
    # The front wall, with its holes.
    holes = [(*A_HOLE, F, F + 2.07), (*B_HOLE, F, F + 2.39), (B_HOLE[0], B_HOLE[1], F + 2.45, F + HEAD), (*PANE, F + SILL, F + HEAD)]
    holes = [(a + 0.0, b - 0.0, c, d) for a, b, c, d in holes]
    cuts = sorted({SOUTH, NORTH, *[v for h in holes for v in h[:2]]})
    for a, b in zip(cuts, cuts[1:]):
        bands = [(F, F + TALL)]
        for h0, h1, z0, z1 in holes:
            if h0 - 1e-6 <= (a + b) / 2 <= h1 + 1e-6:
                bands = [(lo, hi) for low, high in bands for lo, hi in ((low, min(high, z0)), (max(low, z1), high)) if hi - lo > 0.001]
        for low, high in bands:
            painted(0, INNER, a, b, -1, low, high)
            m.solid((INNER, a, low), (FACE - 0.01, b, high))
    for a, b, z0, z1 in holes:      # the sides of the holes, out to the face of the building
        for y, n in ((a, 1), (b, -1)):
            m.face([(INNER, y, z0), (FACE, y, z0), (FACE, y, z1), (INNER, y, z1)], (0, n, 0), W, (206, 202, 190))
        m.face([(INNER, a, z1), (FACE, a, z1), (FACE, b, z1), (INNER, b, z1)], (0, 0, -1), W, (186, 182, 170))
        m.face([(INNER, a, z0), (FACE, a, z0), (FACE, b, z0), (INNER, b, z0)], (0, 0, 1), STEEL if z0 < F + 0.1 else W,
               (150, 150, 150) if z0 < F + 0.1 else (206, 202, 190))
    # The step in front of the two doors, down to the pavement.
    for a, b in (A_HOLE, B_HOLE):
        m.face([(FACE, a, GROUND), (FACE, b, GROUND), (FACE, b, F), (FACE, a, F)], (1, 0, 0), STEEL, (120, 120, 120))
        m.solid((INNER, a, F - 0.12), (FACE, b, F))
    # Where the painted door A was wider than our door: painted boards with a blue frame, and a lintel up to the old top.
    for a, b in ((DOOR_A[0], A_HOLE[0]), (A_HOLE[1], DOOR_A[1])):
        m.box((29.9, a, GROUND), (30.012, b, F + HEAD), W, (184, 184, 180))
        m.solid((29.9, a, F), (30.012, b, F + HEAD))
    m.box((29.9, A_HOLE[0], F + 2.07), (30.012, A_HOLE[1], F + HEAD), W, (184, 184, 180))
    c = np.array((30.016, A_MID, F + 2.36))
    quad('patients', [c + (0, i * 0.34, j * 0.12) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (1, 0, 0))
    for a, b in ((DOOR_B[0], B_HOLE[0]), (B_HOLE[1], DOOR_B[1])):
        m.box((29.9, a, GROUND), (30.012, b, F + HEAD), W, FRAME)
    m.box((29.9, B_HOLE[0], F + 2.39), (30.012, B_HOLE[1], F + 2.45), W, FRAME)
    pane(B_HOLE[0], B_HOLE[1], F + 2.45, F + HEAD)
    # The window of four lights with the thin bars of the painted one.
    edges = np.linspace(PANE[0], PANE[1], 5)
    for a, b in zip(edges, edges[1:]):
        pane(a, b, F + SILL, F + HEAD)
    for z in np.linspace(F + SILL, F + HEAD, 5)[1:-1]:
        m.box((29.955, PANE[0] + 0.03, z - 0.005), (29.97, PANE[1] - 0.03, z + 0.005), STEEL, (70, 74, 84), skip='yY')
    m.box((INNER - 0.09, PANE[0] - 0.04, F + SILL - 0.05), (INNER, PANE[1] + 0.04, F + SILL), WOOD, (170, 132, 96))


def pendant(u, w, drop=0.55, shade=(58, 92, 74)):
    rod((u, w, TALL - drop), (u, w, TALL), 0.008, STEEL, (60, 60, 64), sides=4, caps=False)
    rod((u, w, TALL - drop - 0.17), (u, w, TALL - drop), 0.21, W, shade, sides=10, end_radius=0.05, caps=False, inside=True)
    rod((u, w, TALL - drop - 0.16), (u, w, TALL - drop - 0.08), 0.055, W, (255, 240, 190), mesh=lit, sides=8, end_radius=0.04)


def patients():
    """The row along the back wall. Each has its card."""
    for w, art, field, body, trim, card, on in (
            (3.75, 'rocket', 'field1', (40, 62, 130), (240, 150, 40), 'tag_tilt', False),
            (4.75, 'moon', 'field2', (48, 40, 96), (200, 210, 255), 'tag_sing', True),
            (5.75, 'cowboy', 'field3', (140, 70, 36), (250, 220, 130), 'tag_nickel', False),
            (6.75, 'bowling', 'field1', (170, 44, 44), (240, 236, 220), 'tag_flip', False),
            (7.75, 'bees', 'field2', (220, 164, 30), (60, 40, 30), 'tag_coil', False)):
        pinball(Table(DEEP - LONG - 0.02, w, (1, 0)), art, field, body, trim, card, on=on)
    # Spare painted glasses on the wall over the row, which glow.
    for w, art, h in ((3.9, 'bees', 2.36), (5.1, 'hearts', 2.4), (6.3, 'rocket', 2.36), (7.5, 'cowboy', 2.4)):
        box(DEEP - 0.035, w - 0.34, h - 0.34, DEEP, w + 0.34, h + 0.34, WOOD, (100, 70, 48))
        on_wall(art, DEEP - 0.036, w, h, (-1, 0), 0.6, 0.6, mesh=lit, light=1.3)


def number_seven():
    """The machine that works, by the window, with its back to the north wall."""
    t = Table(SEVEN, WIDE - LONG - 0.03, (0, 1))
    pinball(t, 'hearts', 'field7', (128, 26, 62), (236, 196, 96), None, on=True)
    t.quad('playme', -0.17, LONG - 0.2, 1.785, 0.17, LONG - 0.2, 2.02, 'player')
    # The score card on its far side, which only somebody sees who walks round the machine.
    x = -HALF - 0.004
    m.face([t(x, 0.70, 0.75), t(x, 0.50, 0.73), t(x, 0.50, 0.98), t(x, 0.70, 1.0)], -t.r_b, W, (236, 230, 210), light=1.0)
    quad('scores', [t(x - 0.002, 0.70, 0.75), t(x - 0.002, 0.50, 0.73), t(x - 0.002, 0.50, 0.98), t(x - 0.002, 0.70, 1.0)], -t.r_b)
    for k in (-1, 1):
        m.rod(t(k * 0.2, LONG - 0.1, 1.775), t(k * 0.2, LONG - 0.1, 1.8), 0.035, W, (250, 90, 110), sides=8)


def waiting_corner():
    """Three stools that look at number 7, and a small table with the jar of nickels."""
    u = 1.0
    for w in (7.75, 8.6, 9.45):
        rod((u, w, 0.42), (u, w, 0.48), 0.165, W, (150, 40, 46), sides=12)
        rod((u, w, 0.40), (u, w, 0.42), 0.17, STEEL, CHROME, sides=12)
        for du, dw in ((0.11, 0.11), (-0.11, 0.11), (0.11, -0.11), (-0.11, -0.11)):
            rod((u + du * 1.35, w + dw * 1.35, 0), (u + du * 0.7, w + dw * 0.7, 0.41), 0.014, STEEL, (150, 150, 158), sides=4)
        solid(u - 0.17, w - 0.17, 0, u + 0.17, w + 0.17, 0.48)
        occupies(u - 0.17, w - 0.17, u + 0.17, w + 0.17, 0.5)
    u, w = 0.45, 6.9
    rod((u, w, 0), (u, w, 0.03), 0.2, STEEL, (80, 80, 86), sides=10)
    rod((u, w, 0.03), (u, w, 0.72), 0.03, STEEL, CHROME, sides=6)
    rod((u, w, 0.72), (u, w, 0.75), 0.3, WOOD, (180, 130, 90), sides=14)
    solid(u - 0.27, w - 0.27, 0, u + 0.27, w + 0.27, 0.75)
    occupies(u - 0.3, w - 0.3, u + 0.3, w + 0.3, 0.8)
    jar(u + 0.02, w + 0.05, 0.75, 0.085, 0.17)
    for du, dw in ((-0.15, -0.1), (-0.11, -0.16), (0.14, -0.13)):
        rod((u + du, w + dw, 0.75), (u + du, w + dw, 0.754), 0.018, W, (206, 200, 190), sides=8)
    # Magazines for those who wait.
    for k, colour in enumerate(((180, 60, 50), (60, 90, 150), (210, 190, 90))):
        box(u - 0.14, w - 0.2 + 0.02 * k, 0.75 + 0.006 * k, u + 0.06, w + 0.06 + 0.02 * k, 0.756 + 0.006 * k, W, colour)


def jar(u, w, h, radius, height, fill=0.7):
    """A glass jar of old coins: the coins, the glass above them and a lid."""
    rod((u, w, h), (u, w, h + height * fill), radius, 'pb_coins', sides=10)
    rod((u, w, h + height * fill), (u, w, h + height), radius * 0.99, 'pb_glassy', mesh=glass, sides=10, caps=False)
    rod((u, w, h + height), (u, w, h + height + 0.022), radius * 0.86, STEEL, BRASS, sides=10)


def workbench(u0, w0, u1, w1, height=0.9, shelf=True):
    box(u0, w0, height - 0.06, u1, w1, height, WOOD, (176, 128, 88))
    for u in (u0 + 0.03, u1 - 0.09):
        for w in (w0 + 0.03, w1 - 0.09):
            box(u, w, 0, u + 0.06, w + 0.06, height - 0.06, STEEL, (90, 104, 100), skip='zZ')
    if shelf:
        box(u0 + 0.04, w0 + 0.04, 0.24, u1 - 0.04, w1 - 0.04, 0.28, WOOD, (140, 100, 70))
    solid(u0, w0, 0, u1, w1, height)
    occupies(u0, w0, u1, w1, height + 0.3)


def operating_table():
    """A table without its head and legs on two trestles, its board propped up and its wires out, under a lamp of its own."""
    u0, u1, w0, w1 = 2.9, 4.22, 5.2, 5.84
    for u in (u0 + 0.22, u1 - 0.22):
        for w, lean in ((w0 + 0.06, -0.08), (w1 - 0.06, 0.08)):
            rod((u, w + lean, 0), (u, w, 0.64), 0.028, WOOD, (196, 150, 104), sides=4)
        box(u - 0.05, w0 - 0.04, 0.64, u + 0.05, w1 + 0.04, 0.70, WOOD, (196, 150, 104))
    body = (56, 92, 66)
    box(u0, w0, 0.70, u1, w1, 0.72, WOOD, (150, 112, 74))
    for a, b, c, d in ((u0, w0, u1, w0 + 0.025), (u0, w1 - 0.025, u1, w1), (u0, w0, u0 + 0.025, w1), (u1 - 0.025, w0, u1, w1)):
        box(a, b, 0.72, c, d, 0.94, W, body)
    solid(u0, w0, 0, u1, w1, 0.95)
    # Inside the box: coils, relays and a loom of wires.
    colours = ((220, 50, 50), (60, 110, 230), (240, 210, 50), (70, 180, 90), (235, 235, 235), (240, 130, 40))
    rng = np.random.default_rng(51)
    for k in range(10):
        u, w = u0 + 0.12 + 0.115 * k, w0 + 0.1 + float(rng.uniform(0, 0.4))
        rod((u, w, 0.72), (u, w, 0.80), 0.028, W, (170, 96, 60), sides=8)
        rod((u, w, 0.80), (u, w, 0.815), 0.032, STEEL, CHROME, sides=8)
    for k in range(9):
        a = (u0 + 0.06, w0 + 0.08 + 0.06 * k, 0.735)
        b = (u0 + 0.3 + 0.1 * (k % 5), w0 + 0.1 + 0.05 * ((k * 3) % 9), 0.76 + 0.01 * (k % 4))
        c = (u1 - 0.1, w0 + 0.12 + 0.045 * ((k * 5) % 9), 0.74)
        tube([a, b, c], colours[k % 6])
    # Wires that hang over the side to the meter on a box.
    tube([(u0 + 0.4, w0 + 0.1, 0.8), (u0 + 0.42, w0 - 0.01, 0.95), (u0 + 0.45, w0 - 0.07, 0.6), (u0 + 0.55, w0 - 0.12, 0.3)], colours[0])
    tube([(u0 + 0.5, w0 + 0.1, 0.8), (u0 + 0.55, w0 - 0.01, 0.95), (u0 + 0.62, w0 - 0.09, 0.55), (u0 + 0.62, w0 - 0.14, 0.3)], (36, 36, 40))
    box(u0 + 0.46, w0 - 0.28, 0, u0 + 0.72, w0 - 0.08, 0.3, STEEL, (190, 150, 60), solid=True)
    box(u0 + 0.5, w0 - 0.285, 0.14, u0 + 0.68, w0 - 0.279, 0.26, W, (240, 236, 220), skip='xXzZ')
    # The board, hinged at the front end and propped up at the back, its painted side to who comes in.
    hinge_u, hinge_h, length, rise = u0 + 0.05, 0.94, 1.18, math.radians(46)
    far = (hinge_u + length * math.cos(rise), hinge_h + length * math.sin(rise))
    bl, br = at(far[0], w0 + 0.04, far[1]), at(far[0], w1 - 0.04, far[1])
    hl, hr = at(hinge_u, w0 + 0.04, hinge_h), at(hinge_u, w1 - 0.04, hinge_h)
    normal = np.cross(br - bl, hl - bl)
    normal = normal / np.linalg.norm(normal) * (1 if normal[2] > 0 else -1)
    viewer_left, viewer_right = (bl, br) if (br - bl)[1] > 0 else (br, bl)
    hinge_left, hinge_right = (hl, hr) if (hr - hl)[1] > 0 else (hr, hl)
    quad('field2', [hinge_left, hinge_right, viewer_right, viewer_left], normal)
    m.face([bl, br, hr, hl], -normal, WOOD, (196, 156, 108), light=0.8)
    for k, colour in enumerate(colours[:5]):     # its underside has wires too
        s0, s1 = 0.15 + 0.14 * k, 0.55 + 0.08 * k
        pts = [(hinge_u + length * s * math.cos(rise) + 0.012, w0 + 0.1 + 0.1 * k + d, hinge_h + length * s * math.sin(rise) - 0.014) for s, d in ((s0, 0), (s1, 0.06))]
        tube(pts, colour)
    rod((u1 - 0.35, w1 - 0.05, 0.94), (hinge_u + length * 0.7 * math.cos(rise), w1 - 0.05, hinge_h + length * 0.7 * math.sin(rise)), 0.009, STEEL, CHROME, sides=4)
    flat('soon', u0 + 0.16, w0 + 0.13, 0.944, 0.22, 0.12, (1, 0))
    occupies(u0, w0 - 0.3, u1, w1, 1.5)
    pendant(3.15, 4.72, 0.75, (150, 60, 44))
    # A tray with the parts that came out, on a stool beside it.
    u, w = 3.1, 6.3
    rod((u, w, 0.60), (u, w, 0.64), 0.19, WOOD, (170, 120, 80), sides=10)
    for du, dw in ((0.12, 0.12), (-0.12, 0.12), (0.12, -0.12), (-0.12, -0.12)):
        rod((u + du, w + dw, 0), (u + du * 0.6, w + dw * 0.6, 0.6), 0.015, WOOD, (150, 104, 70), sides=4)
    box(u - 0.14, w - 0.12, 0.64, u + 0.14, w + 0.12, 0.655, STEEL, (150, 160, 170))
    for k, (du, dw, colour) in enumerate(((-0.08, -0.05, (210, 50, 50)), (0.0, 0.04, (240, 200, 60)), (0.07, -0.04, (60, 110, 220)))):
        rod((u + du, w + dw, 0.655), (u + du, w + dw, 0.70), 0.034, W, colour, sides=8)
        rod((u + du, w + dw, 0.70), (u + du, w + dw, 0.712), 0.042, STEEL, CHROME, sides=8)
    solid(u - 0.19, w - 0.19, 0, u + 0.19, w + 0.19, 0.66)


def soldering_place():
    """Along the south wall: the iron in its stand, a magnifying lamp, the reel of tin, the radio and the ledger."""
    u0, u1, w1 = 3.45, 5.35, 0.68
    workbench(u0, 0.0, u1, w1, 0.9)
    top = 0.9
    box(u0 + 0.3, 0.3, top, u0 + 0.5, 0.48, top + 0.05, STEEL, (60, 62, 70))
    rod((u0 + 0.34, 0.39, top + 0.05), (u0 + 0.44, 0.39, top + 0.15), 0.025, STEEL, CHROME, sides=8, end_radius=0.035)
    rod((u0 + 0.40, 0.39, top + 0.11), (u0 + 0.55, 0.39, top + 0.26), 0.016, W, (40, 90, 150), sides=8)
    rod((u0 + 0.36, 0.39, top + 0.07), (u0 + 0.40, 0.39, top + 0.11), 0.005, STEEL, CHROME, sides=4)
    tube([(u0 + 0.55, 0.39, top + 0.26), (u0 + 0.62, 0.22, top + 0.05), (u0 + 0.75, 0.05, top + 0.02)], (30, 30, 34))
    rod((u0 + 0.14, 0.42, top), (u0 + 0.14, 0.42, top + 0.06), 0.05, STEEL, (200, 200, 208), sides=12)
    # A board with its parts, in a small vice.
    box(u0 + 0.78, 0.36, top, u0 + 0.92, 0.5, top + 0.07, STEEL, (50, 90, 130))
    box(u0 + 0.74, 0.3, top + 0.07, u0 + 0.96, 0.56, top + 0.09, W, (60, 130, 80))
    for k in range(8):
        du, dw = 0.77 + 0.05 * (k % 4), 0.34 + 0.11 * (k // 4)
        box(u0 + du, dw, top + 0.09, u0 + du + 0.025, dw + 0.06, top + 0.11, W, ((40, 40, 44), (190, 160, 110), (180, 50, 40))[k % 3])
    # The magnifying lamp on its arm.
    tube([(u0 + 1.25, 0.06, top), (u0 + 1.2, 0.1, top + 0.55), (u0 + 0.95, 0.38, top + 0.45)], (210, 212, 216), 0.012)
    box(u0 + 1.2, 0.02, top, u0 + 1.3, 0.12, top + 0.03, STEEL, (90, 90, 96))
    rod((u0 + 0.9, 0.42, top + 0.43), (u0 + 0.9, 0.42, top + 0.47), 0.085, W, (60, 100, 76), sides=12)
    rod((u0 + 0.9, 0.42, top + 0.425), (u0 + 0.9, 0.42, top + 0.43), 0.07, W, (255, 244, 200), mesh=lit, sides=12)
    # The radio, its front into the room.
    box(u0 + 1.4, 0.06, top, u0 + 1.78, 0.24, top + 0.22, WOOD, (130, 80, 50))
    box(u0 + 1.43, 0.24, top + 0.03, u0 + 1.6, 0.243, top + 0.19, STEEL, (110, 100, 80), skip='z')
    box(u0 + 1.63, 0.24, top + 0.12, u0 + 1.75, 0.243, top + 0.18, W, (250, 226, 150), mesh=lit, skip='z')
    for du in (1.66, 1.72):
        rod((u0 + du, 0.24, top + 0.06), (u0 + du, 0.265, top + 0.06), 0.018, STEEL, CHROME, sides=8)
    rod((u0 + 1.73, 0.1, top + 0.22), (u0 + 1.86, 0.1, top + 0.6), 0.004, STEEL, CHROME, sides=4)
    flat('ledger', u0 + 1.3, 0.47, top + 0.002, 0.3, 0.22, (0, -1))
    # The tool board on the wall.
    box(u0 + 0.05, 0.0, 1.35, u0 + 1.75, 0.03, 2.1, WOOD, (206, 170, 120))
    for k, (grip, long) in enumerate(zip(((190, 50, 40), (230, 180, 40), (40, 80, 130), (190, 50, 40), (230, 180, 40), (40, 80, 130)),
                                         (0.36, 0.3, 0.26, 0.33, 0.28, 0.22))):
        u = u0 + 0.18 + 0.12 * k
        rod((u, 0.05, 1.96), (u, 0.05, 1.84), 0.019, W, grip, sides=6)
        rod((u, 0.05, 1.84), (u, 0.05, 1.96 - long), 0.006, STEEL, CHROME, sides=4)
    for k, y in enumerate((1.0, 1.2, 1.4, 1.6)):
        u = u0 + y
        for side in (-0.03, 0.03):
            rod((u + side, 0.05, 1.6), (u - side * 0.5, 0.05, 1.79), 0.011, W, (190, 50, 40) if k % 2 else (40, 80, 130), sides=4)
            rod((u - side * 0.5, 0.05, 1.79), (u + side * 0.2, 0.05, 1.92), 0.008, STEEL, CHROME, sides=4)
    # Under the bench: crates.
    for k, u in enumerate((u0 + 0.15, u0 + 0.75, u0 + 1.35)):
        box(u, 0.1, 0.28, u + 0.42, 0.55, 0.52 + 0.04 * (k % 2), WOOD, (190, 156, 110))
    pendant(4.4, 0.75, 0.6)


def drawers():
    """The cabinet of small drawers in the back left corner, with jars on it and three of its drawers pulled out."""
    d0, w0, w1, high = DEEP - 0.5, 0.05, 2.45, 1.32
    box(d0, w0, 0, DEEP, w1, high, WOOD, (130, 92, 62))
    solid(d0, w0, 0, DEEP, w1, high)
    occupies(d0, w0, DEEP, w1, 1.7)
    on_wall('drawers', d0, (w0 + w1) / 2, 0.69, (-1, 0), w1 - w0 - 0.08, 1.2, 0.004)
    top = high
    # A drawer that is out, full of small lamps, one with springs and one with bumpers.
    for w, h, what in ((0.55, 0.97, 'lamps'), (1.35, 1.13, 'springs'), (2.05, 0.82, 'bumpers')):
        box(d0 - 0.24, w - 0.19, h - 0.09, d0, w + 0.19, h - 0.07, WOOD, (170, 124, 82))
        for a, b, c, d in ((d0 - 0.26, w - 0.2, d0 - 0.24, w + 0.2), (d0 - 0.24, w - 0.2, d0, w - 0.19), (d0 - 0.24, w + 0.19, d0, w + 0.2)):
            box(a, b, h - 0.09, c, d, h + 0.02, WOOD, (170, 124, 82))
        rod((d0 - 0.265, w, h - 0.03), (d0 - 0.285, w, h - 0.03), 0.018, STEEL, BRASS, sides=8)
        for i in range(3):
            for j in range(5):
                u, v = d0 - 0.2 + 0.065 * i, w - 0.14 + 0.07 * j
                if what == 'lamps':
                    rod((u, v, h - 0.07), (u, v, h - 0.045), 0.012, STEEL, BRASS, sides=5, caps=False)
                    rod((u, v, h - 0.045), (u, v, h - 0.01), 0.016, W, ((255, 90, 80), (255, 230, 120), (120, 220, 130), (130, 180, 255), (250, 250, 250))[(i + j) % 5],
                        mesh=lit, sides=5, end_radius=0.006)
                elif what == 'springs' and (i + j) % 2 == 0:
                    for k in range(3):
                        rod((u - 0.025, v, h - 0.06 + 0.008 * k), (u + 0.025, v + 0.012, h - 0.056 + 0.008 * k), 0.004, STEEL, CHROME, sides=4, caps=False)
                elif what == 'bumpers' and j % 2 == 0 and i < 2:
                    rod((u + 0.02, v, h - 0.07), (u + 0.02, v, h - 0.03), 0.03, W, ((220, 50, 50), (240, 200, 60))[i], sides=8)
    for k, (w, r, h) in enumerate(((0.3, 0.09, 0.22), (0.54, 0.07, 0.17), (0.75, 0.085, 0.2))):
        jar(DEEP - 0.24, w, top, r, h, 0.75 - 0.15 * k)
    # A glass that waits for its machine leans on the wall.
    for w, art in ((1.35, 'moon'), (2.05, 'bowling')):
        bl, br = at(DEEP - 0.2, w - 0.29, top), at(DEEP - 0.2, w + 0.29, top)
        tl, tr = at(DEEP - 0.04, w - 0.29, top + 0.58), at(DEEP - 0.04, w + 0.29, top + 0.58)
        quad(art, [bl, br, tr, tl], (0.96, 0, 0.27), lit, 1.2)
    on_wall('prices', DEEP, 1.0, 2.35, (-1, 0), 0.55, 0.55, turn=1.5)


def fruit_machine(u, w, h, body, card):
    """A one-armed bandit from before the war, on a bench against the north wall, its front to the south."""
    front = w - 0.19
    solid(u - 0.2, w - 0.17, h, u + 0.24, w + 0.19, h + 0.66)
    box(u - 0.22, w - 0.18, h, u + 0.22, w + 0.19, h + 0.1, WOOD, (120, 72, 44))
    box(u - 0.18, w - 0.15, h + 0.1, u + 0.18, w + 0.17, h + 0.54, W, body)
    for x0, x1 in ((u - 0.19, u - 0.16), (u + 0.16, u + 0.19)):       # the cast columns at the corners
        box(x0, front - 0.012, h + 0.1, x1, w - 0.15, h + 0.54, STEEL, BRASS)
    rod((u, w - 0.146, h + 0.54), (u, w + 0.17, h + 0.54), 0.18, STEEL, BRASS, sides=14)     # the round cast head
    rod((u, w - 0.16, h + 0.55), (u, w - 0.15, h + 0.55), 0.13, W, body, sides=14)
    box(u - 0.15, front - 0.008, h + 0.31, u + 0.15, w - 0.15, h + 0.48, STEEL, (60, 50, 44))
    symbols = (('cherry', 'bell', 'grapes'), ('bar1_o', 'cherry', 'cherry'), ('bell', 'bell', 'bar2_o'))[round((u - 4.05) / 0.6) % 3]
    for k, name in enumerate(symbols):
        c = at(u - 0.092 + 0.092 * k, front - 0.012, h + 0.395)
        m.face([c + np.array((i * 0.042, 0, j * 0.065)) for i, j in ((1, -1), (-1, -1), (-1, 1), (1, 1))], (0, -1, 0), 'pb_' + name,
               fit=True, light=1.15)
    box(u - 0.12, front - 0.035, h + 0.11, u + 0.12, w - 0.15, h + 0.17, STEEL, CHROME)     # the cup for the coins
    box(u - 0.08, front - 0.002, h + 0.2, u + 0.08, w - 0.15, h + 0.27, STEEL, BRASS)
    box(u - 0.008, front - 0.008, h + 0.215, u + 0.008, front - 0.002, h + 0.255, W, (30, 20, 16))   # the slot for a nickel
    rod((u + 0.19, w, h + 0.3), (u + 0.235, w, h + 0.3), 0.045, STEEL, CHROME, sides=8)
    rod((u + 0.225, w, h + 0.3), (u + 0.225, w - 0.03, h + 0.7), 0.013, STEEL, CHROME, sides=6)
    rod((u + 0.225, w - 0.03, h + 0.69), (u + 0.225, w - 0.033, h + 0.76), 0.036, W, (200, 30, 30), sides=8, end_radius=0.022)
    if card:
        on_wall(card, u - 0.04, WIDE - 0.562, h - 0.108,    # hangs from the edge of the bench, in front of it
                (0, -1), 0.17, 0.11, 0.0, turn=-4)


for name in ('cherry', 'bell', 'grapes', 'bar1_o', 'bar2_o'):
    p.texture('pb_' + name, game_art('ld_slot', name, (64, 64)).convert('RGB'), plain=True)


def old_machines():
    workbench(3.75, WIDE - 0.55, 5.55, WIDE, 0.75, shelf=False)
    for u, body, card in ((4.05, (132, 30, 36), 'tag_cherry'), (4.65, (30, 40, 66), 'tag_1938'), (5.25, (30, 86, 70), None)):
        fruit_machine(u, WIDE - 0.27, 0.75, body, card)
    for u in (4.0,):
        box(u - 0.2, WIDE - 0.45, 0.0, u + 0.25, WIDE - 0.08, 0.26, WOOD, (180, 148, 104))
    # A shelf over them: jars of old coins and the caps of bumpers.
    box(3.75, WIDE - 0.26, 1.78, 5.55, WIDE, 1.82, WOOD, (150, 104, 70))
    for u in (3.9, 5.4):
        box(u - 0.015, WIDE - 0.22, 1.62, u + 0.015, WIDE, 1.78, STEEL, (90, 90, 96), skip='Z')
    for k, (u, r, high) in enumerate(((3.92, 0.09, 0.24), (4.16, 0.07, 0.18), (4.38, 0.085, 0.2), (4.6, 0.06, 0.15))):
        jar(u, WIDE - 0.13, 1.82, r, high, 0.8 - 0.14 * k)
    for k, colour in enumerate(((220, 50, 50), (240, 200, 60), (60, 110, 220), (230, 230, 225), (220, 50, 50), (70, 180, 90))):
        u = 4.85 + 0.12 * k
        rod((u, WIDE - 0.14, 1.82), (u, WIDE - 0.14, 1.87), 0.048, W, colour, sides=8)
        rod((u, WIDE - 0.14, 1.87), (u, WIDE - 0.14, 1.885), 0.056, STEEL, CHROME, sides=8)


def open_cabinet():
    """An arcade cabinet in the back right corner that was taken apart: its box, its tube on the floor beside it, its boards."""
    u0, u1, w0, w1 = DEEP - 0.72, DEEP, 9.28, 10.01
    side = (40, 40, 48)
    for w in (w0, w1 - 0.03):
        box(u0, w, 0, u1, w + 0.03, 1.72, W, side)
    box(u1 - 0.03, w0, 0, u1, w1, 1.72, WOOD, (120, 90, 60))
    for h in (0.05, 0.78, 1.68):
        box(u0 + 0.04, w0 + 0.03, h, u1 - 0.03, w1 - 0.03, h + 0.035, WOOD, (170, 130, 90))
    box(u0, w0 + 0.03, 1.48, u0 + 0.04, w1 - 0.03, 1.68, W, (230, 190, 60))
    box(u1 - 0.3, w0 + 0.1, 0.82, u1 - 0.27, w1 - 0.1, 1.3, W, (60, 120, 70))
    rng = np.random.default_rng(61)
    for _ in range(16):
        w, h = rng.uniform(w0 + 0.13, w1 - 0.18), rng.uniform(0.85, 1.22)
        box(u1 - 0.315, w, h, u1 - 0.30, w + 0.05, h + 0.03, W, ((30, 30, 34), (200, 170, 110), (190, 60, 50))[int(rng.integers(3))])
    for k, colour in enumerate(((220, 50, 50), (60, 110, 230), (240, 210, 50), (70, 180, 90))):
        tube([(u1 - 0.32, w0 + 0.2 + 0.1 * k, 0.9), (u0 + 0.1, w0 + 0.15 + 0.12 * k, 0.7 - 0.05 * k), (u0 + 0.3, w0 + 0.3 + 0.08 * k, 0.1)], colour)
    box(u0 + 0.02, w0 - 0.008, 0.1, u1 - 0.02, w0, 1.65, 'cj_coinop2', fit=True)
    on_wall('tag_snow', u0, w0 + 0.015, 1.2, (-1, 0), 0.17, 0.11, turn=5)
    solid(u0, w0, 0, u1, w1, 1.72)
    occupies(u0, w0, u1, w1, 1.8)
    # Its picture tube on a folded blanket, the screen towards the room.
    u, w = 5.0, 9.9
    box(u - 0.3, w - 0.26, 0, u + 0.3, w + 0.1, 0.07, W, (110, 60, 70), solid=True)
    box(u - 0.23, w - 0.22, 0.07, u + 0.23, w - 0.13, 0.43, STEEL, (90, 96, 98))       # the rim of the glass
    box(u - 0.19, w - 0.228, 0.11, u + 0.19, w - 0.22, 0.39, W, (44, 72, 66), skip='')
    rod((u, w - 0.13, 0.25), (u, w + 0.03, 0.25), 0.2, W, (70, 70, 76), sides=8, end_radius=0.05)    # the funnel
    rod((u, w + 0.03, 0.25), (u, w + 0.1, 0.25), 0.075, W, (184, 104, 52), sides=8)    # the copper coil on its neck
    solid(u - 0.23, w - 0.23, 0, u + 0.23, w + 0.1, 0.43)


def counter_things():
    top = 1.04
    jar(2.0, 0.95, top, 0.075, 0.16)
    flat('ledger', 1.95, 1.85, top + 0.006, 0.26, 0.2, (1, 0))


def frames():
    """The painted glass on the south wall behind the counter, a few spare legs and a parts crate."""
    for u, h, art in ((1.95, 1.9, 'moon'), (2.75, 1.9, 'bowling')):
        box(u - 0.33, 0.0, h - 0.33, u + 0.33, 0.035, h + 0.33, WOOD, (100, 70, 48))
        on_wall(art, u, 0.036, h, (0, 1), 0.58, 0.58, mesh=lit, light=1.25)
    # A patient that has just come in, stood on its end on a hand truck.
    u, w = 4.45, 0.4
    s = 2.05     # how far from the south wall
    for du in (-0.24, 0.24):
        rod((u + du, s + 0.12, 0.05), (u + du, s + 0.05, 1.25), 0.018, STEEL, (190, 60, 50), sides=6)
        rod((u + du * 1.25, s + 0.1, 0.09), (u + du * 1.6, s + 0.1, 0.09), 0.09, W, (36, 36, 40), sides=10)
    box(u - 0.27, s + 0.08, 0.02, u + 0.27, s + 0.75, 0.05, STEEL, (190, 60, 50))
    box(u - 0.3, s + 0.16, 0.05, u + 0.3, s + 0.62, 1.37, W, (60, 70, 120))
    box(u - 0.24, s + 0.62, 0.15, u + 0.24, s + 0.625, 1.27, W, (230, 190, 80), skip='z')
    on_wall('field3', u, s + 0.627, 0.72, (0, 1), 0.4, 0.95)
    for side in (-0.325, 0.325):      # its legs, taken off and strapped to its sides
        for dw in (0.26, 0.48):
            rod((u + side, s + dw, 0.12), (u + side, s + dw, 1.3), 0.022, STEEL, CHROME, sides=6)
    box(u - 0.09, s + 0.152, 0.45, u + 0.09, s + 0.16, 0.75, STEEL, (170, 170, 178), skip='')     # the coin door
    box(u - 0.32, s + 0.14, 0.95, u + 0.32, s + 0.64, 1.0, W, (110, 90, 60))        # the strap
    on_wall('tag_coil', u + 0.05, s + 0.66, 0.9, (0, 1), 0.18, 0.11, turn=6)
    solid(u - 0.33, s, 0, u + 0.33, s + 0.75, 1.4)
    occupies(u - 0.33, s, u + 0.33, s + 0.75, 1.4)


def clock(w, h):
    rod((DEEP, w, h), (DEEP - 0.05, w, h), 0.19, STEEL, (80, 80, 86), sides=14)
    rod((DEEP - 0.05, w, h), (DEEP - 0.056, w, h), 0.165, W, (244, 240, 226), sides=14)
    for dw, dh in ((0.07, 0.035), (-0.012, -0.13)):
        rod((DEEP - 0.062, w, h), (DEEP - 0.062, w + dw, h + dh), 0.008, W, (20, 20, 20), sides=4)


def outside():
    """The name over the window."""
    mid = (PANE[0] + PANE[1]) / 2
    z0, z1 = F + HEAD + 0.02, F + HEAD + 0.47
    part = sets.Mesh(sets.Set(p, 'front', (0, 0, 0), -90, 0))
    part.face([(30.035, mid - 1.85, z0), (30.035, mid + 1.85, z0), (30.035, mid + 1.85, z1), (30.035, mid - 1.85, z1)], (1, 0, 0), 'pb_sign', fit=True, light=1.05)
    part.box((30.0, mid - 1.87, z0 - 0.015), (30.03, mid + 1.87, z1 + 0.015), W, (100, 30, 34), skip='x')
    made = part.part()
    where = np.array((30.0, mid, z0))
    made.v = made.v - where
    p.wall_sign([made], where, name='pb_board')


shell()
patients()
number_seven()
waiting_corner()
operating_table()
soldering_place()
drawers()
old_machines()
open_cabinet()
frames()
counter_things()
for u, w, drop in ((1.5, 2.6, 0.45), (1.9, 6.3, 0.45), (5.3, 4.2, 0.4), (5.3, 7.3, 0.4)):
    pendant(u, w, drop)
clock(2.95, 2.35)
box(0.25, B_MID - SOUTH - 0.55, 0.0, 1.05, B_MID - SOUTH + 0.55, 0.008, W, (80, 62, 50), skip='z')      # the mat
outside()

# The counter, between the two doors and the soldering place. The owner stands behind it.
COUNTER = at(2.45, 1.75, 0)
sets.counter(p, tuple(COUNTER), 0, width=1.7, front=WOOD, front_colour=(120, 150, 140), top_colour=(196, 160, 120), style='panels',
             items=('bell', 'papers'), seed=7)

glass.make(glass=True)
m.make()
glow = lit.part()
glow.day = glow.night = np.hstack([np.clip(glow.day[:, :3].astype(float) * 255 / 185, 0, 255).astype(np.uint8), glow.day[:, 3:]])
p.make([glow], (0, 0, 0), name='pb_lit')


# ------------------------------------------------------------------------------------------------ furniture of the game
def game(number, u, w, spin=0, h=0.0):
    """A model of the game with the middle of its footprint at (u, w) and its lowest point at h."""
    thing = p.add(number, (0, 0, 0))
    thing.rows = sets.turn(spin) @ p.building.rows
    v = np.vstack([thing.world(q.v) for q in thing.parts])
    low, high = v.min(0), v.max(0)
    want = p.world(at(u, w, h))[0]
    thing.position = thing.position + want - np.array(((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]))
    size = high - low
    base.occupies(*corners(u - size[0] / 2, w - size[1] / 2, h, u + size[0] / 2, w + size[1] / 2, h + size[2]))
    return thing


# A cabinet that waits for its repair. It gets a number of our own, so no game of the scripts starts on it.
p.model(game(2778, DEEP - 0.48, 2.95, spin=90))
# The one that is well again, between number 7 and the old machines: the arcade machine of the game, which CJ can play.
game(2779, 3.1, WIDE - 0.55)

# ------------------------------------------------------------------------------------------------ the wedding photo of two who met at number 7
def wedding_photo():
    """The shop on a day of June: the two of them beside the machine, as it was then."""
    bride = film.person('wfyri', p.world(at(2.55, 8.45, 0))[0], p.world(at(1.7, 6.6, 0))[0])
    groom = film.person('somybu', p.world(at(1.45, 8.45, 0))[0], p.world(at(1.8, 6.6, 0))[0])
    bride.position[2] -= 0.025              # the thin heels of this model leave the soles of her shoes above the floor
    shot = scene.picture(p.things() + [bride, groom], p.world(at(1.75, 6.55, 1.55))[0], p.world(at(2.0, 8.9, 1.15))[0], (640, 768), 56)
    shot = shot.resize((200, 240), Image.LANCZOS)
    im = Image.new('RGB', (256, 320), (238, 230, 206))
    a = np.asarray(shot.convert('L'), float)
    tone = np.stack([a * 0.92 + 40, a * 0.82 + 30, a * 0.66 + 20], 2).clip(0, 255).astype(np.uint8)
    im.paste(Image.fromarray(tone), (28, 24))
    d = ImageDraw.Draw(im)
    d.rectangle((27, 23, 228, 264), outline=(120, 100, 70), width=2)
    fitted(d, 128, 284, 'D. and W.', 'segoepr', 26, (60, 40, 30), 210)
    fitted(d, 128, 308, 'we met at No. 7', 'segoepr', 20, (60, 40, 30), 220)
    return worn(im, 71, 1.2).resize((256, 256), Image.LANCZOS)   # the frame on the wall gives it its shape back


p.texture('pb_wed', wedding_photo())
late = sets.Set(p, 'photo', (0, 0, 0), -90, 0).mesh


def framed_photo(u, h):
    n = np.array((0, -1.0, 0))
    c = at(u, WIDE, h) + n * 0.03
    low, high = corners(u - 0.19, WIDE - 0.025, h - 0.23, u + 0.19, WIDE, h + 0.23)
    late.box(low, high, WOOD, (196, 150, 70), skip='Y')
    right = np.cross((0, 0, 1), n)
    late.face([c + right * i * 0.16 + np.array((0, 0, j * 0.20)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], n, 'pb_wed',
              uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.1)


framed_photo(0.95, 1.62)
late.make()

# The fan under the ceiling.
blades = sets.Mesh(sets.Set(p, 'fan', (0, 0, 0), -90, 0))
for k in range(4):
    a = k * math.pi / 2
    far, side = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    quad_ = [far * 0.1 - side * 0.05, far * 0.62 - side * 0.085, far * 0.62 + side * 0.085, far * 0.1 + side * 0.05]
    for n in ((0, 0, 1), (0, 0, -1)):
        blades.face(quad_, n, WOOD, (150, 106, 72), light=0.9)
blades.rod((0, 0, -0.05), (0, 0, 0.06), 0.11, STEEL, BRASS, sides=10)
FAN = at(3.0, 3.6, TALL - 0.22)
fan = p.make([blades.part()], FAN, name='pb_fan')
rod((3.0, 3.6, TALL - 0.16), (3.0, 3.6, TALL), 0.015, STEEL, BRASS, sides=6)
m2 = sets.Mesh(sets.Set(p, 'fanrod', (0, 0, 0), -90, 0))
m2.rod(at(3.0, 3.6, TALL - 0.17), at(3.0, 3.6, TALL), 0.015, STEEL, BRASS, sides=6)
m2.make()
moving.turn(p, fan, 'z', 160, hours=(8, 22))

# The doors. The handle of each is at the end away from its hinge: the two open away from each other.
p.door('steel', (DOOR_X, A_HOLE[0] - 0.03, F), degrees=90, limits=(-90, 90))
p.door('shop', (DOOR_X, B_HOLE[1] + 0.03, F), degrees=270, limits=(-90, 90))
p.opening((INNER, A_HOLE[0], F), (FACE, A_HOLE[1], F + 2.07), axis=0)
p.opening((INNER, B_HOLE[0], F), (FACE, B_HOLE[1], F + 2.39), axis=0)
p.opening((INNER, B_HOLE[0], F + 2.45), (FACE, B_HOLE[1], F + HEAD), axis=0)
p.opening((INNER, PANE[0], F + SILL), (FACE, PANE[1], F + HEAD), axis=0)

# Two occluders of the game stand inside this building and would hide the room. The building itself hides what they hid.
p.map_lines += ['NoOccluder=2387.45, 973.266, 0.770373', 'NoOccluder=2407.43, 992.708, 0.770373']

music.add(p, 'radio', tuple(at(5.1, 0.3, 1.02)), 'SF-UR', hours=(10, 20), volume=0.35, reach=14)

# ------------------------------------------------------------------------------------------------ the people
h = life.Home(p)


def xy(u, w):
    return tuple(at(u, w, 0)[:2])


Q = {'door': (0.7, 3.55), 'mid': (2.1, 3.55), 'aisle': (2.9, 3.9), 'side': (2.9, 4.55), 'table': (3.55, 4.55), 'back': (4.8, 4.2),
     'near': (2.0, 7.3), 'stool': (1.75, 7.4), 'counter': (1.35, 2.55), 'behind': (2.85, 2.95), 'clerk': (2.85, 1.75), 'bench': (3.6, 1.6),
     'row': (4.8, 6.6), 'drawers': (5.5, 1.55), 'old': (4.6, 8.6), 'window': (1.0, 5.6)}
h.point('street', FACE + 1.0, B_MID, GROUND)
for name, (u, w) in Q.items():
    h.point(name, *xy(u, w), F)
h.link('street', 'door', 'mid', 'aisle', 'side', 'table', 'back', 'row', 'old')
h.link('mid', 'counter')
h.link('mid', 'window', 'near', 'stool')
h.link('aisle', 'near')
h.link('aisle', 'behind', 'clerk')
h.link('behind', 'bench', 'drawers')
h.link('back', 'drawers')
h.spot('clerk', 'clerk', xy(2.8, 1.75), (1, 0), 'stand', F)
h.spot('operate', 'table', xy(3.5, 4.8), (0, 1), 'look', F)
h.spot('solder', 'bench', xy(4.35, 1.05), (0, -1), 'wash', F)
h.spot('sort', 'drawers', xy(5.75, 1.3), (-1, 0), 'look', F)
h.spot('row', 'row', xy(4.95, 6.7), (-1, 0), 'look', F)
h.spot('play', 'near', xy(2.0, 8.45), (0, 1), 'stand', F)
h.spot('wait', 'stool', xy(1.0, 8.6), (-1, 0), 'sit', F, up=0.11)
h.spot('old', 'old', xy(4.6, 9.15), (0, 1), 'look', F)
h.away(FACE + 1.6, -34.0, GROUND)
h.away(FACE + 1.6, 4.0, GROUND)
h.person(158, 'man', {9: 'operate', 12: 'clerk', 13: 'operate', 16: 'row', 17: 'operate', 19: 'play', 20: 'out'})     # Walt, the owner
h.person(192, 'woman', {9: 'solder', 12: 'sort', 13: 'solder', 15: 'clerk', 16: 'solder', 18: 'out'})              # the helper
h.person(23, 'man', {11: 'play', 12: 'wait', 13: 'out', 15: 'wait', 16: 'play', 19: 'out'})                        # the visitor

p.ini = '''[Indoor.PinballHospitalLV]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Sky=4
Windows=1
''' % (*p.world(at(DEEP, 0, -0.4))[0], *p.world((FACE, NORTH, F + TALL + 0.1))[0])

# ------------------------------------------------------------------------------------------------ what must work
p.street = p.world((FACE + 2.0, B_MID, GROUND + 0.6))[0]


def goal(u, w):
    return p.world(at(u, w, 0.6))[0]


p.goals = {'inside the front door': goal(0.9, 3.55), 'inside the patients door': goal(0.9, 1.15), 'at the counter': goal(1.3, 1.9),
           'behind the counter': goal(2.85, 1.7), 'the open table': goal(3.45, 4.6), 'the row of patients': goal(4.8, 6.7),
           'the soldering place': goal(4.35, 1.2), 'the drawers': goal(5.6, 1.4), 'number 7': goal(2.0, 8.4), 'the old machines': goal(4.6, 8.9),
           'the healthy cabinet': goal(3.1, 8.6)}
EYES = [p.world(at(u, w, 1.65))[0] for u, w in ((0.6, 3.55), (0.8, 1.2), (1.8, 4.5), (0.8, 6.4), (2.0, 8.4), (0.5, 9.0), (2.9, 2.2),
                                              (4.4, 1.3), (5.5, 1.5), (4.1, 3.0), (4.8, 4.4), (4.8, 8.4), (3.2, 7.6), (5.2, 2.7))]


def look(eye, target, size=(1600, 1000), fov=75, **kw):
    return scene.picture(kw.pop('things', p.things()), p.world(at(*eye))[0], p.world(at(*target))[0], size, fov, **kw)


def at_night(thing):
    other = copy.copy(thing)
    other.parts = [copy.copy(part) for part in thing.parts]
    for part in other.parts:
        if part.night is not None:
            part.day = part.night
    return other


VIEWS = {'street': ((-9.0, 8.5, 1.9), (0.0, 5.0, 1.2), 62),
         'entry': ((0.35, 3.3, 1.65), (4.5, 6.0, 0.9), 90),
         'row': ((1.9, 3.0, 1.8), (6.0, 6.4, 1.1), 75),
         'operate': ((1.9, 4.1, 1.8), (3.9, 5.6, 0.85), 70),
         'seven': ((0.6, 5.7, 1.65), (2.0, 9.4, 0.9), 75),
         'stools': ((3.0, 6.2, 1.7), (0.7, 8.8, 0.6), 75),
         'scores': ((2.75, 8.5, 1.4), (2.3, 9.45, 0.87), 60),
         'photo': ((0.95, 9.0, 1.55), (0.95, 10.2, 1.6), 50),
         'bench': ((2.9, 2.6, 1.75), (4.6, 0.2, 1.05), 75),
         'counter': ((0.5, 3.0, 1.65), (3.2, 1.0, 0.9), 75),
         'drawers': ((4.4, 2.8, 1.75), (6.5, 1.0, 1.0), 75),
         'old': ((2.9, 7.4, 1.65), (4.9, 10.1, 1.05), 75),
         'corner': ((3.8, 7.4, 1.7), (6.4, 9.6, 0.9), 75),
         'to_street': ((5.0, 5.0, 1.75), (0.0, 4.2, 1.1), 90),
         'south': ((3.4, 3.4, 1.8), (1.4, 0.0, 1.1), 80)}


def views(names):
    folder = p.save()
    txd._Pictures.__call__.__defaults__ = (1024,)     # the kit draws small textures; the game shows ours whole
    txd.image.cache_clear()
    for name, (eye, target, fov) in VIEWS.items():
        if not names or name in names:
            look(eye, target, fov=fov).save(os.path.join(folder, 'view_%s.png' % name))
    sheet = Image.new('RGB', (1600, 900))
    for i, name in enumerate(('street', 'entry', 'row', 'operate', 'seven', 'bench')):
        eye, target, fov = VIEWS[name]
        sheet.paste(look(eye, target, (533, 450), fov), (533 * (i % 3), 450 * (i // 3)))
    sheet.save(os.path.join(folder, 'progress.png'))
    look((3.3, 5.099, 11.3), (3.3, 5.1, 0), (1400, 1200), 66, cut=p.world(at(0, 0, 2.2))[0][2], swings=p).save(os.path.join(folder, 'plan.png'))
    dark = [at_night(t) for t in p.things()]
    night = Image.new('RGB', (1600, 500))
    night.paste(look(*VIEWS['street'][:2], (800, 500), 62, things=dark), (0, 0))
    night.paste(look(*VIEWS['entry'][:2], (800, 500), 90, things=dark), (800, 0))
    night.save(os.path.join(folder, 'night.png'))


if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES) + h.check()
    print('\n'.join(problems) or 'every check passed')
    print(p.save(), 'zone:', getattr(p, 'zone_numbers', ''))
    if '--noviews' not in sys.argv:
        views([a for a in sys.argv[1:] if not a.startswith('-')])
