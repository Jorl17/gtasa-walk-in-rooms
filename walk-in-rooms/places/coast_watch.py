"""The coast watch station of the volunteers: the long shed of a farm on the shore east of Flint County.

The sea is east of the shed, so the watch room has a long window in that wall. The door with its little porch is at the
road side. Behind the porch: the rescue gear and the photos. Behind a shut door: the gear store.
At the back: the kitchen with the soup and the bunk room with four
beds. The north end of the shed stays closed behind a wall.

All positions are in the frame of the building: +x is towards the sea, +y is towards the north end of the shed."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

import cut
import film
import flat
import life
import music
import pictures
import scene
import sets
from place import Place

p = Place('CoastWatch', 'cuntw_weefactory1_', (-280, -2167), 100280)
building = p.building

F = 0.08                        # our floor, a step of 0.21 m over the ground at the door
H = F + 2.75                    # ceiling
CEIL_PORCH = F + 2.28           # the porch has a low roof of its own
X0, X1 = -3.12, 6.28            # inner faces of the west and east wall
Y0, Y1 = -6.30, 2.20            # inner faces of the wall before the gear store and of the wall that closes the north end
OUT_W, OUT_E, OUT_S = -3.31, 6.48, -7.84
PX0, PY0, PY1 = -4.84, -6.12, -3.73     # the porch inside
DOOR_X = -4.91                  # the plane of the street door
DOOR = (-5.37, -4.48)           # its opening, 0.89 m
PASS = (-5.85, -3.98)           # the open way from the porch into the hall
MID = -1.50                     # the wall between the front rooms and the back rooms, 0.12 thick
WALL_A = 0.60                   # the wall between hall and watch room
WALL_B = 1.55                   # the wall between kitchen and bunk room
WIN_E = (-5.55, -2.15)          # the long window to the sea, along y
SILL_E, HEAD_E = F + 0.92, F + 2.30
WIN_W = (-0.35, 0.95)           # the kitchen window, along y
SILL_W, HEAD_W = F + 1.10, F + 2.05
WIN_B = (-0.05, 0.85)           # the small window of the bunk room
SILL_B, HEAD_B = F + 1.15, F + 2.05


# ---------------------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(image, seed, amount=6, stains=0):
    rng = np.random.default_rng(seed)
    w, h = image.size
    a = np.asarray(image.convert('RGB'), float) + rng.normal(0, amount, (h, w, 1))
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(stains):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(w / 30, w / 8)
        a *= 1 - 0.08 * np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def boards(name, colour, count, seed):
    x = np.tile(np.arange(128), (128, 1))
    shade = np.ones((128, 128))
    step = 128 // count
    shade[x % step < 2] *= .86
    shade[x % step == 2] *= 1.04
    shade *= 1 + np.random.default_rng(seed).normal(0, .015, count)[np.minimum(x // step, count - 1)]
    a = np.clip(np.array(colour, float) * shade[..., None], 0, 255)
    p.texture(name, worn(Image.fromarray(a.astype(np.uint8)), seed, 5, 2), plain=True)


boards('cw_white', (214, 208, 190), 8, 1)       # upper walls: matchboard, painted cream
boards('cw_blue', (62, 92, 112), 8, 2)          # the walls up to the hips
boards('cw_floor', (134, 100, 70), 6, 3)
boards('cw_wood', (150, 112, 76), 3, 4)
boards('cw_butter', (222, 196, 128), 8, 11)    # the kitchen
boards('cw_green', (96, 122, 96), 8, 12)
boards('cw_sage', (170, 186, 166), 8, 13)     # the bunk room
boards('cw_rust', (128, 76, 62), 8, 14)
boards('cw_ceil', (188, 182, 168), 5, 5)
p.texture('cw_paint', worn(Image.new('RGB', (64, 64), (232, 230, 222)), 6, 4, 2), plain=True)
p.texture('ws_stationfloor', like=('dr_gsnew', 'ws_stationfloor'))
p.texture('cw_brick', like=(building.archive, 'puttywall1'))
sets.glass(p)

# Everything with writing or a picture on it is on one sheet of 1024 x 1024, so that it costs one draw call.
SHEET = Image.new('RGB', (1024, 1024), (236, 232, 218))
CELLS = {}
INK, RED, BLUE, CREAM, NAVY = (34, 32, 34), (150, 34, 28), (30, 52, 112), (234, 224, 194), (28, 44, 74)


def cell(name, box, image):
    x0, y0, x1, y1 = box
    SHEET.paste(image.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))
    CELLS[name] = box


def writing(size, ground, lines, border=None, seed=3):
    """lines: (text, y as a share of the height, letter size, colour, font[, x share of the left end])."""
    w, h = size
    image = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=4)
    for text, y, letters, colour, face, *left in lines:
        f = font(letters, face)
        anchor, x = ('lm', left[0] * w) if left else ('mm', w / 2)
        while (x + d.textlength(text, font=f) if left else d.textlength(text, font=f) + .1 * w) > .94 * w and f.size > 7:
            f = font(f.size - 1, face)
        d.text((x, y * h), text, font=f, fill=colour, anchor=anchor)
    return worn(image, seed, 5, 2)


def chalkboard():
    image = Image.new('RGB', (512, 384), (38, 52, 46))
    d = ImageDraw.Draw(image)
    chalk, yellow = (226, 228, 220), (228, 208, 130)

    def put(x, y, text, size=26, colour=chalk, face='segoepr'):
        d.text((x, y), text, font=font(size, face), fill=colour, anchor='lm')
    put(20, 28, 'TONIGHT  -  SUN 27 DEC', 30, yellow, 'segoeprb')
    d.line((18, 52, 494, 50), fill=chalk, width=2)
    put(20, 76, 'HIGH  04:12   16:40', 25)
    put(20, 108, 'LOW   10:25   22:58', 25)
    put(330, 76, 'WIND  NE 6', 25)
    put(330, 108, 'rising', 24)
    d.line((18, 132, 494, 134), fill=chalk, width=2)
    put(20, 156, 'BOATS OUT', 26, yellow, 'segoeprb')
    put(270, 156, 'due in', 22, yellow)
    for i, (boat, due) in enumerate((('PATIENCE', '21:00'), ('SEA WIDOW', '23:30'), ('LITTLE ROSA', '01:00'), ('THE GULL II', 'morning'),
                                     ('DOROTHY M.', 'IN'))):
        put(20, 196 + 34 * i, boat, 24)
        put(270, 196 + 34 * i, due, 24)
    d.line((268, 331, 300, 333), fill=chalk, width=3)
    put(20, 368, 'Soup on. Who took the big ladle?', 19)
    return worn(image, 8, 7, 4)


def storms():
    """The card beside the barometer, with a pencil line at the lowest reading of each great storm."""
    image = Image.new('RGB', (256, 512), (228, 216, 184))
    d = ImageDraw.Draw(image)
    d.text((128, 26), 'LOWEST GLASS', font=font(24, 'timesbd'), fill=INK, anchor='mm')
    d.line((46, 56, 46, 492), fill=INK, width=3)
    top, low = 29.6, 28.4
    at = lambda v: 68 + (top - v) / (top - low) * 410
    for k in range(13):
        v = top - 0.1 * k
        d.line((36 if k % 2 == 0 else 41, at(v), 46, at(v)), fill=INK, width=2)
        if k % 2 == 0:
            d.text((32, at(v)), '%.1f' % v, font=font(13, 'times'), fill=INK, anchor='rm')
    for value, text in ((29.21, "Jan '58"), (29.02, "the Ada gale '64"), (28.86, "Mar '71"), (28.93, "'75, both piers"),
                        (28.61, "Nov '86"), (28.74, "Feb '91")):
        y = at(value)
        d.line((48, y, 244, y + 2), fill=(88, 88, 96), width=2)
        d.text((62, y - 11), text, font=font(19, 'segoepr'), fill=(62, 62, 72), anchor='lm')
    return worn(image, 9, 5, 3)


def log_book():
    """Two open pages. The same call, on the same night, written by a new hand each year."""
    image = Image.new('RGB', (512, 320), (236, 230, 208))
    d = ImageDraw.Draw(image)
    d.line((256, 4, 256, 316), fill=(140, 128, 100), width=3)
    for side in (0, 256):
        d.text((side + 128, 16), 'WATCH LOG  -  27 DECEMBER', font=font(15, 'timesbd'), fill=INK, anchor='mm')
        for y in range(34, 312, 23):
            d.line((side + 12, y + 11, side + 244, y + 11), fill=(176, 190, 208), width=1)
        d.line((side + 52, 28, side + 52, 312), fill=(196, 130, 130), width=1)
    entries = (('1987', 'segoepr', (28, 40, 110), ('02:10  old band, 2182.', '"Marigold, are you there"', 'No station known. D.W.')),
               ('1988', 'Inkfree', (30, 30, 34), ('02:10  same voice. Asks', 'for Marigold again.', 'No bearing. - Hal')),
               ('1989', 'comic', (20, 70, 60), ('0210 the Marigold call', 'I said we hear you.', 'It stopped. R.T.')),
               ('1990', 'segoesc', (90, 24, 24), ('2.10 a.m. he calls.', 'Told him: go on home,', 'we have the watch. J')),
               ('1991', 'segoepr', (60, 60, 66), ('02:10 answered him as', 'June did. "Thank you."', 'First time. - M.O.')),
               ('1992', 'arial', (40, 40, 44), ('02:10', '', '')))
    for i, (year, face, colour, lines) in enumerate(entries):
        side, row = (0, i) if i < 3 else (256, i - 3)
        y = 46 + 92 * row
        d.text((side + 14, y), year, font=font(14, face), fill=colour, anchor='lm')
        for k, line in enumerate(lines):
            if line:
                size = 16
                while d.textlength(line, font=font(size, face)) > 184:
                    size -= 1
                d.text((side + 58, y + 23 * k), line, font=font(size, face), fill=colour, anchor='lm')
    return worn(image, 10, 4, 3)


cell('board', (0, 0, 512, 384), chalkboard())
cell('log', (512, 0, 1024, 320), log_book())
cell('storms', (512, 320, 768, 832), storms())
cell('name', (0, 384, 512, 512), writing((512, 128), NAVY, [('COAST WATCH', .38, 62, CREAM, 'impact'),
     ('VOLUNTEER STATION  -  FLINT SHORE', .76, 24, CREAM, 'arialbd')], CREAM))
cell('gear', (0, 960, 256, 1024), writing((256, 64), (240, 236, 220), [('GEAR STORE', .52, 36, INK, 'impact')], INK))
cell('gun', (0, 512, 256, 576), writing((256, 64), (178, 142, 70), [('LINE THROWING GUN', .32, 22, (44, 30, 10), 'timesbd'),
     ('Used 31 times. 44 people ashore.', .72, 15, (44, 30, 10), 'times')]))
cell('keep', (256, 512, 512, 576), writing((256, 64), (240, 232, 190), [('Leave on 2182.', .32, 24, BLUE, 'segoepr'), ('All night. Please.', .72, 20, BLUE, 'segoepr')]))
cell('rota', (0, 576, 256, 832), writing((256, 256), (240, 238, 230), [('WATCH ROTA', .08, 26, INK, 'courbd')] + [
    ('%s  %s' % q, .21 + .096 * i, 19, INK, 'courbd', .08) for i, q in enumerate((('MON', 'June / Cal'), ('TUE', 'June / Cal'), ('WED', 'Hal  / Mo'),
     ('THU', 'June / Cal'), ('FRI', 'Hal  / Mo'), ('SAT', 'all hands'), ('SUN', 'June / Cal')))] + [('Bring your own socks.', .93, 20, RED, 'segoepr')]))
cell('blankets', (256, 576, 512, 704), writing((256, 128), (238, 234, 214), [('BLANKETS', .2, 30, INK, 'impact'),
     ('2 at the wash. Church', .52, 20, BLUE, 'segoepr'), ('has promised more.', .78, 20, BLUE, 'segoepr')]))
cell('freq', (256, 704, 512, 832), writing((256, 128), CREAM, [('CH 16  DISTRESS', .19, 22, RED, 'courbd'), ('CH 12  HARBOUR', .39, 22, INK, 'courbd'),
     ('CH  6  BOATS', .59, 22, INK, 'courbd'), ('LOG EVERY CALL', .79, 22, INK, 'arialbd')], INK))
for n, who in enumerate(('JUNE', 'CAL', 'HAL', 'MO', 'R. TATE')):
    cell('tag%d' % n, (n * 128, 832, n * 128 + 128, 896), writing((128, 64), (226, 220, 196), [(who, .52, 30, INK, 'arialbd')], INK, 20 + n))


def flag(n):
    """A signal flag. These are patterns of colour, as the real ones are."""
    red, blue, yellow, white, black = (190, 40, 34), (30, 56, 130), (232, 196, 40), (236, 236, 228), (30, 30, 34)
    image = Image.new('RGB', (64, 64), white)
    d = ImageDraw.Draw(image)
    if n == 0:
        d.rectangle((0, 0, 31, 63), fill=white)
        d.rectangle((32, 0, 63, 63), fill=blue)
    elif n == 1:
        d.rectangle((0, 0, 63, 63), fill=red)
    elif n == 2:
        for i in range(4):
            for j in range(4):
                if (i + j) % 2:
                    d.rectangle((16 * i, 16 * j, 16 * i + 15, 16 * j + 15), fill=blue)
    elif n == 3:
        d.rectangle((0, 0, 63, 63), fill=yellow)
        d.rectangle((20, 20, 43, 43), fill=black)
    elif n == 4:
        d.line((0, 0, 63, 63), fill=red, width=14)
        d.line((63, 0, 0, 63), fill=red, width=14)
    elif n == 5:
        d.polygon([(0, 0), (63, 0), (32, 32)], fill=yellow)
        d.polygon([(0, 63), (63, 63), (32, 32)], fill=black)
        d.polygon([(0, 0), (0, 63), (32, 32)], fill=red)
        d.polygon([(63, 0), (63, 63), (32, 32)], fill=blue)
    elif n == 6:
        for i in range(6):
            d.rectangle((0, 11 * i, 63, 11 * i + 10), fill=(blue, yellow)[i % 2])
    else:
        d.rectangle((0, 0, 63, 63), fill=blue)
        d.rectangle((12, 12, 51, 51), fill=white)
        d.rectangle((22, 22, 41, 41), fill=red)
    return worn(image, n + 40, 6)


for n in range(8):
    cell('flag%d' % n, (n * 64, 896, n * 64 + 64, 960), flag(n))
def dial():
    image = Image.new('RGB', (256, 256), (240, 236, 220))
    d = ImageDraw.Draw(image)
    d.ellipse((4, 4, 251, 251), outline=(150, 110, 50), width=10)
    for k in range(25):
        a = math.radians(225 - k * 11.25)
        r = 92 if k % 4 == 0 else 100
        d.line((128 + r * math.cos(a), 128 - r * math.sin(a), 128 + 110 * math.cos(a), 128 - 110 * math.sin(a)), fill=INK, width=3)
    for text, a in (('STORMY', 195), ('RAIN', 143), ('CHANGE', 90), ('FAIR', 37), ('DRY', -12)):
        t = math.radians(a)
        d.text((128 + 66 * math.cos(t), 128 - 66 * math.sin(t)), text, font=font(18, 'timesbd'), fill=INK, anchor='mm')
    a = math.radians(152)
    d.line((128, 128, 128 + 86 * math.cos(a), 128 - 86 * math.sin(a)), fill=(20, 20, 24), width=6)
    d.ellipse((117, 117, 139, 139), fill=(150, 110, 50))
    return image


cell('dial', (768, 320, 896, 448), dial())


def clock():
    image = Image.new('RGB', (256, 256), (240, 238, 228))
    d = ImageDraw.Draw(image)
    d.ellipse((3, 3, 252, 252), outline=(60, 44, 28), width=12)
    for k in range(12):
        a = math.radians(90 - 30 * (k + 1))
        d.text((128 + 92 * math.cos(a), 128 - 92 * math.sin(a)), str(k + 1), font=font(24, 'timesbd'), fill=INK, anchor='mm')
    for a, length, width in ((math.radians(90 - 65), 56, 9), (math.radians(90 - 60), 84, 5)):
        d.line((128, 128, 128 + length * math.cos(a), 128 - length * math.sin(a)), fill=INK, width=width)
    return image


cell('clock', (896, 320, 1024, 448), clock())


# ---------------------------------------------------------------------------------------------------------------- photographs
def snapshot(eye, target, people, size=(512, 384), fov=38, mono=True, seed=1):
    """A photo of people at a place near the station. people: (model, point, height of the ground)."""
    things = [t for t in scene.around(float(target[0]), float(target[1]), 130) if t.parts]
    for model, at in people:
        things.append(film.person(model, at, (eye[0], eye[1], at[2])))
    w, h = size
    image = scene.picture(things, eye, target, (w * 2, h * 2), fov).resize(size, Image.LANCZOS)
    a = np.asarray(image).astype(float)
    sky = (abs(a - (150, 185, 215)) <= 3).all(2)
    a = np.where(sky[..., None], (214, 214, 208), a)
    image = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    image = ImageEnhance.Contrast(ImageEnhance.Brightness(image).enhance(1.22)).enhance(1.1)
    if mono:
        image = ImageOps.colorize(ImageOps.grayscale(image), (38, 28, 20), (240, 230, 204))
    return worn(image, seed, 6, 2)


def ground_at(x, y):
    w = p.world((x, y, 0))[0]
    found = [h for t in scene.around(w[0], w[1], 90) for h in np.ravel(scene.heights(t, [w]))]
    below = [h for h in found if h < building.position[2] + 1.5]
    return max(below) if below else building.position[2]


def crew(name, box, models, centre, along, eye_at, caption, seed, mono=True):
    """People in a row at the local point `centre`, with the camera at the local point `eye_at`."""
    people = []
    rng = random.Random(seed)
    far = math.dist(centre, eye_at)
    toward = ((centre[0] - eye_at[0]) / far, (centre[1] - eye_at[1]) / far)
    for i, model in enumerate(models):
        k = i - (len(models) - 1) / 2
        back = 0.45 * (i % 2)
        x = centre[0] + along[0] * k * 0.40 + toward[0] * back + rng.uniform(-.04, .04)
        y = centre[1] + along[1] * k * 0.40 + toward[1] * back + rng.uniform(-.04, .04)
        at = p.world((x, y, 0))[0]
        at[2] = ground_at(x, y)
        people.append((model, at))
    z = people[0][1][2]
    eye, target = p.world((*eye_at, 0))[0], p.world((*centre, 0))[0]
    eye[2], target[2] = z + 1.5, z + 1.38
    w, h = box[2] - box[0], box[3] - box[1]
    image = snapshot(eye, target, people, (w, h - 30), seed=seed, mono=mono, fov=2 * math.degrees(math.atan(1.0 / far)))
    framed = Image.new('RGB', (w, h), (232, 226, 206))
    framed.paste(image, (0, 0))
    ImageDraw.Draw(framed).text((w / 2, h - 18), caption, font=font(16, 'segoepr'), fill=INK, anchor='mm')
    cell(name, box, framed)


PHOTOS = Image.new('RGB', (1024, 512))
_keep, SHEET = SHEET, PHOTOS
crew('crew1', (0, 0, 512, 256), ('wmori', 'wmotr1', 'bmori'), (9.5, -4.5), (0, 1), (14.5, -4.5), 'PATIENCE, three hands. March 1971', 11)
crew('crew2', (512, 0, 1024, 256), ('wfori', 'wmycr', 'hmori', 'wmost'), (10.0, -15.0), (0.3, 0.95), (16.0, -17.0), "the Ortega family off the Gull. '75", 12)
crew('crew3', (0, 256, 512, 512), ('wmyst', 'wfyst', 'wmymech'), (-9.5, -11.0), (0.6, -0.8), (-14.5, -14.5), 'DOROTHY M. All well. Nov 1986', 13, False)
crew('crew4', (512, 256, 1024, 512), ('wmygol1', 'wmyva', 'ofyri', 'omyri'), (1.0, -12.5), (1, 0), (1.0, -19.0), 'Sea Widow and volunteers, Feb 1991', 14)
SHEET = _keep
p.texture('cw_sheet', SHEET)
p.texture('cw_photos', PHOTOS)

# The model of the coast: the real land around the station, from its heights, with the map of the game on it.
LOW, HIGH = (-430, -2320), (-110, -2000)

# ---------------------------------------------------------------------------------------------------------------- the shell
m = flat.Model(p)
BL, WH = 'cw_blue', 'cw_white'
DADO = F + 1.0


def band(axis, at, span, facing, holes=(), top=H, lower=BL, upper=WH):
    """A wall in its two paints."""
    m.wall(axis, at, span, DADO, facing, lower, holes, v=(F, F + 1.0), uv=1.0, base=F)
    m.wall(axis, at, span, top, facing, upper, holes, uv=0.8, base=DADO)


def floor(x0, y0, x1, y1, texture, z=F, facing=1, uv=0.6, light=(165, 118)):
    m.rect(2, z, (x0, y0), (x1, y1), facing, texture, uv, light, solid=True)


win_e = (*WIN_E, SILL_E, HEAD_E)
win_w = (*WIN_W, SILL_W, HEAD_W)
win_b = (*WIN_B, SILL_B, HEAD_B)
pass_hole = (*PASS, F - 0.005, F + 2.14)
hall_kitchen = (-1.55, -0.55, F - 0.005, F + 2.14)     # along x, in the wall MID
watch_arch = (-4.55, -2.75, F - 0.005, F + 2.20)       # along y, in the wall WALL_A
bunk_door = (-0.34, 0.55, F - 0.005, F + 2.065)        # along y, in the wall WALL_B

KITCHEN, BUNKS = dict(lower='cw_green', upper='cw_butter'), dict(lower='cw_rust', upper='cw_sage')
# outer walls of the rooms
band(0, X0, (Y0, MID), 1, [pass_hole])
band(0, X0, (MID + 0.12, Y1), 1, [win_w], **KITCHEN)
band(1, Y0, (X0, WALL_A), 1)
band(1, Y0, (WALL_A + 0.10, X1), 1)
band(0, X1, (Y0, MID), -1, [win_e])
band(0, X1, (MID + 0.12, Y1), -1, [win_b], **BUNKS)
band(1, Y1, (X0, WALL_B), -1, **KITCHEN)
band(1, Y1, (WALL_B + 0.10, X1), -1, **BUNKS)
# inner walls
for x0, x1, holes in ((X0, WALL_A, [hall_kitchen]), (WALL_A + 0.10, X1, [])):
    band(1, MID, (x0, x1), -1, holes)
band(1, MID + 0.12, (X0, WALL_B), 1, [hall_kitchen], **KITCHEN)
band(1, MID + 0.12, (WALL_B + 0.10, X1), 1, **BUNKS)
band(0, WALL_A, (Y0, MID), -1, [watch_arch])
band(0, WALL_A + 0.10, (Y0, MID), 1, [watch_arch])
band(0, WALL_B, (MID + 0.12, Y1), -1, [bunk_door], **KITCHEN)
band(0, WALL_B + 0.10, (MID + 0.12, Y1), 1, [bunk_door], **BUNKS)
m.reveal(1, (*hall_kitchen[:2], F, hall_kitchen[3]), MID, MID + 0.12, 'cw_wood', floor='cw_floor')
m.reveal(0, (*watch_arch[:2], F, watch_arch[3]), WALL_A, WALL_A + 0.10, 'cw_wood', floor='cw_floor')
m.reveal(0, (*bunk_door[:2], F, bunk_door[3]), WALL_B, WALL_B + 0.10, 'cw_wood', floor='cw_floor')
# the passage to the porch, through the wall of the shed
m.reveal(0, (*PASS, F, F + 2.14), OUT_W - 0.10, X0, 'cw_wood', floor='ws_stationfloor')
# the porch
m.wall(0, PX0, (PY0, PY1), CEIL_PORCH, 1, WH, [(*DOOR, F - 0.005, F + 2.065)], uv=0.8, base=F)
m.wall(1, PY0, (PX0, OUT_W - 0.10), CEIL_PORCH, 1, WH, uv=0.8, base=F)
m.wall(1, PY1, (PX0, OUT_W - 0.10), CEIL_PORCH, -1, WH, uv=0.8, base=F)
m.wall(0, OUT_W - 0.10, (PY0, PY1), CEIL_PORCH, -1, WH, [pass_hole], uv=0.8, base=F)
m.reveal(0, (*DOOR, F, F + 2.065), -4.99, PX0, 'cw_paint', floor='ws_stationfloor')
floor(PX0, PY0, OUT_W - 0.10, PY1, 'ws_stationfloor', uv=0.7)
m.rect(2, CEIL_PORCH, (PX0, PY0), (OUT_W - 0.10, PY1), -1, 'cw_ceil', 0.6, (168, 122), solid=True)
# the sides of the three windows
m.reveal(0, win_e, X1, 6.48, 'cw_paint')
m.reveal(0, win_w, OUT_W, X0, 'cw_paint')
m.reveal(0, win_b, X1, 6.48, 'cw_paint')
# floors and ceilings
floor(X0, Y0, WALL_A, MID, 'ws_stationfloor', uv=0.7)
floor(WALL_A + 0.10, Y0, X1, MID, 'cw_floor')
floor(X0, MID + 0.12, WALL_B, Y1, 'ws_stationfloor', uv=0.7)
floor(WALL_B + 0.10, MID + 0.12, X1, Y1, 'cw_floor')
for x0, y0, x1, y1 in ((X0, Y0, WALL_A, MID), (WALL_A + 0.10, Y0, X1, MID), (X0, MID + 0.12, WALL_B, Y1), (WALL_B + 0.10, MID + 0.12, X1, Y1)):
    m.rect(2, H, (x0, y0), (x1, y1), -1, 'cw_ceil', 0.6, (170, 122), solid=True)
m.make('ar_coastw_room')

# ---------------------------------------------------------------------------------------------------------------- our things
s = sets.Set(p, 'room', (0, 0, 0), -90, 3)      # facing -90: the set has the axes of the building
q = s.mesh
PAINT, WOOD, STEEL, SHEETN, PHOTON = 'cw_paint', 'cw_wood', 'metalic_64', 'cw_sheet', 'cw_photos'
DARK, BLACK, CHROME, BRASS = (64, 62, 62), (34, 34, 36), (206, 210, 216), (214, 172, 90)
TRIM, WHITEP, OILY = (140, 104, 76), (238, 236, 228), (226, 186, 40)


def box(x0, y0, z0, x1, y1, z1, texture=PAINT, colour=(255, 255, 255), solid=False, skip='', tile=1.0):
    q.box((x0, y0, F + z0), (x1, y1, F + z1), texture, colour, tile, solid, skip)


def block(x0, y0, z0, x1, y1, z1):
    """Collision and the floor that a piece of furniture takes."""
    q.solid((x0, y0, F + z0), (x1, y1, F + z1))
    s.occupies((x0, y0, F + z0), (x1, y1, F + z1))


def rod(a, b, radius, texture=STEEL, colour=(255, 255, 255), sides=8, caps=True, end=None, inside=False):
    q.rod((a[0], a[1], F + a[2]), (b[0], b[1], F + b[2]), radius, texture, colour, sides, caps, end, inside)


def uv_of(name, sheet_size):
    x0, y0, x1, y1 = CELLS[name]
    w, h = sheet_size
    return [((x0 + 1) / w, (y1 - 1) / h), ((x1 - 1) / w, (y1 - 1) / h), ((x1 - 1) / w, (y0 + 1) / h), ((x0 + 1) / w, (y0 + 1) / h)]


def sheet(name, facing, at, along, z, width, height, out=0.012, tilt=0.0, both=False):
    """A paper, a board or a photo on a wall. facing: '+x', '-x', '+y' or '-y', the direction into the room. at: the wall."""
    axis = 0 if facing[1] == 'x' else 1
    sign = 1 if facing[0] == '+' else -1
    normal = np.zeros(3)
    normal[axis] = sign
    right = np.cross((0, 0, 1), normal)
    up = np.array((0.0, 0, 1))
    c, sn = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    right, up = right * c + up * sn, up * c - right * sn
    middle = np.zeros(3)
    middle[axis], middle[1 - axis], middle[2] = at + sign * out, along, F + z
    corners = [middle + right * i * width / 2 + up * j * height / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    photo_ = name.startswith('crew')
    q.face(corners, normal, PHOTON if photo_ else SHEETN, uv=uv_of(name, (1024, 512) if photo_ else (1024, 1024)), light=1.0)


def round_face(name, at, along, z, radius, out):
    """The face of a clock or a dial on the wall MID or Y0, as a disc. at: the wall, out: +1 or -1 along y."""
    x0, y0, x1, y1 = CELLS[name]
    cx, cy, r = (x0 + x1) / 2048, (y0 + y1) / 2048, (x1 - x0 - 2) / 2048
    rim = [(math.cos(k * math.pi / 8), math.sin(k * math.pi / 8)) for k in range(17)]
    for (a, b), (c, d) in zip(rim, rim[1:]):
        points = [(along, at, F + z)] + [(along - out * u * radius, at, F + z + v * radius) for u, v in ((a, b), (c, d))]
        q.face(points, (0, out, 0), SHEETN, uv=[(cx, cy), (cx + a * r, cy - b * r), (cx + c * r, cy - d * r)], light=1.0)


def lying(name, x, y, z, width, depth, towards):
    """A paper or a book that lies on a table. towards: the direction of the top of the page, '+x', '-x', '+y' or '-y'."""
    up = np.array({'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0)}[towards], float)
    right = np.cross(up, (0, 0, 1))
    middle = np.array((x, y, F + z))
    corners = [middle + right * i * width / 2 + up * j * depth / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    q.face(corners, (0, 0, 1), SHEETN, uv=uv_of(name, (1024, 1024)), light=1.0)


def game(number, x, y, z=0.0, spin=0, solid=True, height=None):
    thing = s.game(number, x, y, F + z, spin)
    if solid:
        s.solid_game(thing, x, y, height)
    return thing


def table(x0, y0, x1, y1, top, colour=(214, 178, 138), legs=DARK):
    box(x0, y0, top - 0.04, x1, y1, top, WOOD, colour)
    for x in (x0 + 0.03, x1 - 0.09):
        for y in (y0 + 0.03, y1 - 0.09):
            box(x, y, 0.0, x + 0.06, y + 0.06, top - 0.04, WOOD, legs, skip='zZ')
    q.solid((x0, y0, F), (x1, y1, F + top))
    s.occupies((x0, y0, F), (x1, y1, F + top))


def mug(x, y, z, colour):
    rod((x, y, z), (x, y, z + 0.095), 0.042, PAINT, colour, 8, caps=False, inside=True)
    rod((x, y, z), (x, y, z + 0.078), 0.038, PAINT, (90, 60, 40), 8)
    box(x + 0.040, y - 0.008, z + 0.022, x + 0.064, y + 0.008, z + 0.074, PAINT, colour)


# A rail between the two paints.
def rail(x0, y0, x1, y1):
    box(x0, y0, 0.99, x1, y1, 1.05, WOOD, TRIM)


rail(X0, Y0, WALL_A, Y0 + 0.025)
rail(WALL_A + 0.10, Y0, X1, Y0 + 0.025)
rail(X0, Y0 + 0.025, X0 + 0.025, PASS[0])
rail(X0, PASS[1], X0 + 0.025, MID)
rail(WALL_A - 0.025, Y0 + 0.025, WALL_A, watch_arch[0])
rail(WALL_A + 0.10, Y0 + 0.025, WALL_A + 0.125, watch_arch[0])
rail(WALL_A + 0.10, watch_arch[1], WALL_A + 0.125, MID)
# frames around the ways through the walls
for y in (watch_arch[0] - 0.07, watch_arch[1]):
    for x in (WALL_A - 0.02, WALL_A + 0.10):
        box(x, y, 0.0, x + 0.02, y + 0.07, 2.27, WOOD, TRIM)
for x in (WALL_A - 0.02, WALL_A + 0.10):
    box(x, watch_arch[0], 2.20, x + 0.02, watch_arch[1], 2.27, WOOD, TRIM)
for x0, x1, z0, z1 in ((-1.62, -1.55, 0, 2.21), (-0.55, -0.48, 0, 2.21), (-1.55, -0.55, 2.14, 2.21)):
    box(x0, MID - 0.02, z0, x1, MID, z1, WOOD, TRIM)
    box(x0, MID + 0.12, z0, x1, MID + 0.14, z1, WOOD, TRIM)

# ================================================================ the porch: coats come off here
for k, y in enumerate((PY0 + 0.14, PY0 + 0.44)):        # two pairs of sea boots beside the door to the hall
    x = -3.72 + 0.0 * k
    for dx in (0.0, 0.17):
        rod((x + dx - 0.35, y, 0.0), (x + dx - 0.35, y, 0.34), 0.062, PAINT, (44, 58, 48) if k else (38, 38, 40), 8)
        box(x + dx - 0.41, y - 0.055, 0.0, x + dx - 0.29, y + 0.13, 0.09, PAINT, (44, 58, 48) if k else (38, 38, 40))
box(PX0 + 0.05, PY1 - 0.34, 0.0, PX0 + 1.0, PY1 - 0.02, 0.44, WOOD, (170, 136, 100))       # a locker bench for boots
q.solid((PX0 + 0.05, PY1 - 0.34, F), (PX0 + 1.0, PY1 - 0.02, F + 0.60))
q.solid((PX0 + 0.21, PY1 - 0.27, F + 0.60), (PX0 + 0.39, PY1 - 0.09, F + 0.80))
rod((PX0 + 0.30, PY1 - 0.18, 0.44), (PX0 + 0.30, PY1 - 0.18, 0.72), 0.09, STEEL, (190, 60, 48), 10)        # a hand lamp
rod((PX0 + 0.30, PY1 - 0.18, 0.72), (PX0 + 0.30, PY1 - 0.18, 0.80), 0.06, STEEL, CHROME, 10)
box(PX0 + 0.55, PY1 - 0.30, 0.44, PX0 + 0.92, PY1 - 0.06, 0.52, PAINT, (196, 190, 160))    # folded towels
box(PX0 + 0.57, PY1 - 0.29, 0.52, PX0 + 0.90, PY1 - 0.07, 0.58, PAINT, (90, 120, 140))
box(PX0 + 0.02, PY0 + 0.05, 0.0, PX0 + 0.62, DOOR[0] - 0.03, 0.012, PAINT, (96, 82, 62), skip='z')

# ================================================================ the hall: oilskins, lifebelt, the gun, the photos
def oilskin(x, n, colour):
    """A long coat on a hook on the south wall, with its sou'wester above and a name tag."""
    y = Y0 + 0.03
    rod((x, Y0, 1.74), (x, y + 0.08, 1.74), 0.012, STEEL, BRASS, 5)
    dark = tuple(int(c * 0.82) for c in colour)

    def slab(z0, z1, low, high, depth, c):
        front = [(x - low, y + depth, F + z0), (x + low, y + depth, F + z0), (x + high, y + depth * 0.8, F + z1), (x - high, y + depth * 0.8, F + z1)]
        q.face(front, (0, 1, 0), PAINT, c)
        for side in (-1, 1):
            q.face([(x + side * low, y, F + z0), (x + side * low, y + depth, F + z0), (x + side * high, y + depth * 0.8, F + z1),
                    (x + side * high, y, F + z1)], (side, 0, 0), PAINT, dark)
        q.face([(x - high, y, F + z1), (x + high, y, F + z1), (x + high, y + depth * 0.8, F + z1), (x - high, y + depth * 0.8, F + z1)],
               (0, 0, 1), PAINT, c)
    slab(0.66, 1.46, 0.25, 0.20, 0.15, colour)
    slab(1.46, 1.68, 0.20, 0.09, 0.14, colour)
    for side in (-1, 1):
        rod((x + 0.19 * side, y + 0.09, 1.55), (x + 0.28 * side, y + 0.10, 0.96), 0.05, PAINT, dark, 7)
    box(x - 0.008, y + 0.145, 0.70, x + 0.008, y + 0.156, 1.45, PAINT, (80, 70, 40))
    for z in (0.92, 1.12, 1.32):
        box(x + 0.02, y + 0.15, z, x + 0.05, y + 0.16, z + 0.03, PAINT, BLACK)
    rod((x, y + 0.08, 1.75), (x, y + 0.08, 1.79), 0.17, PAINT, colour, 12)          # the brim of the hat
    rod((x, y + 0.08, 1.79), (x, y + 0.08, 1.90), 0.10, PAINT, dark, 10, end=0.06)
    sheet('tag%d' % n, '+y', Y0, x, 2.02, 0.24, 0.12, out=0.02)


box(-1.98, Y0, 1.71, WALL_A - 0.02, Y0 + 0.02, 1.79, WOOD, TRIM, skip='y')
for n, x in enumerate((-1.66, -1.18, -0.70, -0.22, 0.26)):
    oilskin(x, n, (OILY, (214, 120, 40), OILY, (86, 110, 80), OILY)[n])
    for dx in (-0.09, 0.09):
        box(x + dx - 0.06, Y0 + 0.06, 0.02, x + dx + 0.06, Y0 + 0.30, 0.12, PAINT, (40, 40, 42))
        box(x + dx - 0.055, Y0 + 0.06, 0.12, x + dx + 0.055, Y0 + 0.17, 0.42, PAINT, (48, 48, 50))
block(-1.90, Y0, 0.0, WALL_A - 0.04, Y0 + 0.32, 0.42)
# The door to the gear store behind this wall. It stays shut.
DX0, DX1 = -3.04, -2.12
box(DX0, Y0, 0.0, DX1, Y0 + 0.025, 2.06, PAINT, (96, 134, 130), skip='y')
for x0, x1 in ((DX0 - 0.07, DX0), (DX1, DX1 + 0.07)):
    box(x0, Y0, 0.0, x1, Y0 + 0.045, 2.13, WOOD, TRIM, skip='y')
box(DX0, Y0, 2.06, DX1, Y0 + 0.045, 2.13, WOOD, TRIM, skip='y')
for z0, z1 in ((0.20, 0.90), (1.10, 1.90)):
    box(DX0 + 0.14, Y0 + 0.025, z0, DX1 - 0.14, Y0 + 0.034, z1, PAINT, (78, 112, 110), skip='y')
rod((DX1 - 0.09, Y0 + 0.025, 1.00), (DX1 - 0.09, Y0 + 0.085, 1.00), 0.028, STEEL, BRASS, 8)
sheet('gear', '+y', Y0 + 0.034, (DX0 + DX1) / 2, 1.62, 0.52, 0.13, out=0.002)
q.solid((DX0, Y0, F), (DX1, Y0 + 0.045, F + 2.1))

# The line-throwing gun behind glass, on the west wall north of the way to the porch.
GY0, GY1 = -3.55, -1.85
box(X0, GY0, 0.0, X0 + 0.34, GY1, 0.80, WOOD, (140, 100, 70), solid=True, skip='x')
for y0, y1 in ((GY0 + 0.05, (GY0 + GY1) / 2 - 0.02), ((GY0 + GY1) / 2 + 0.02, GY1 - 0.05)):
    box(X0 + 0.34, y0, 0.08, X0 + 0.355, y1, 0.72, WOOD, (170, 128, 90), skip='x')
    box(X0 + 0.355, (y0 + y1) / 2 - 0.02, 0.56, X0 + 0.375, (y0 + y1) / 2 + 0.02, 0.60, STEEL, BRASS)
s.occupies((X0, GY0, F), (X0 + 0.36, GY1, F + 1.8))
q.solid((X0, GY0, F + 0.80), (X0 + 0.36, GY1, F + 1.76))
box(X0, GY0, 0.80, X0 + 0.012, GY1, 1.72, PAINT, (60, 92, 70), skip='x')            # green cloth behind the gun
for y in (GY0, GY1 - 0.04):
    box(X0, y, 0.80, X0 + 0.34, y + 0.04, 1.76, WOOD, (120, 84, 60))
box(X0, GY0, 1.72, X0 + 0.36, GY1, 1.78, WOOD, (120, 84, 60))
gx = X0 + 0.17
rod((gx, -3.20, 1.30), (gx, -2.30, 1.30), 0.055, STEEL, (90, 96, 104), 10)          # the barrel, with its wide mouth
rod((gx, -2.30, 1.30), (gx, -2.14, 1.30), 0.055, STEEL, (90, 96, 104), 10, end=0.085, inside=True)
rod((gx, -3.38, 1.24), (gx, -3.16, 1.29), 0.06, WOOD, (150, 96, 56), 8)             # the stock
box(gx - 0.035, -3.46, 1.12, gx + 0.035, -3.34, 1.28, WOOD, (150, 96, 56))
box(gx - 0.015, -3.08, 1.14, gx + 0.015, -3.00, 1.27, STEEL, DARK)
for y in (-3.0, -2.45):
    box(X0 + 0.012, y - 0.02, 1.21, gx, y + 0.02, 1.245, STEEL, BRASS)
for k, r in enumerate((0.17, 0.14, 0.11)):                                           # the coil of line
    for i in range(14):
        a0, a1 = i * math.pi / 7, (i + 1) * math.pi / 7
        rod((gx - 0.02 * k, -2.95 + r * math.cos(a0), 0.98 + r * 0.8 * math.sin(a0)),
            (gx - 0.02 * k, -2.95 + r * math.cos(a1), 0.98 + r * 0.8 * math.sin(a1)), 0.012, PAINT, (214, 196, 150), 4, caps=False)
rod((gx, -2.45, 0.84), (gx, -2.20, 0.84), 0.035, STEEL, BRASS, 8)                    # the rockets
rod((gx, -2.45, 0.93), (gx, -2.20, 0.93), 0.035, STEEL, (180, 50, 40), 8)
sheet('gun', '+x', X0, -2.70, 1.59, 0.64, 0.16, out=0.016)
glass_front = [(X0 + 0.345, GY0 + 0.04, F + 0.80), (X0 + 0.345, GY1 - 0.04, F + 0.80), (X0 + 0.345, GY1 - 0.04, F + 1.72), (X0 + 0.345, GY0 + 0.04, F + 1.72)]


def lifebelt(facing, at, along, z):
    axis, sign = (0 if facing[1] == 'x' else 1), (1 if facing[0] == '+' else -1)

    def pt(out, r, t):
        v = [0, 0, F + z + r * math.sin(t)]
        v[axis], v[1 - axis] = at + sign * out, along + r * math.cos(t)
        return v
    normal = [0, 0, 0]
    normal[axis] = sign
    for i in range(16):
        a0, a1 = i * math.pi / 8, (i + 1) * math.pi / 8
        colour = WHITEP if i % 4 in (0, 1) else (212, 68, 38)
        q.face([pt(0.09, r, t) for r, t in ((0.22, a0), (0.34, a0), (0.34, a1), (0.22, a1))], normal, PAINT, colour)
        for r, way in ((0.34, 1), (0.22, -1)):
            n = [0, 0, way * math.sin((a0 + a1) / 2)]
            n[1 - axis] = way * math.cos((a0 + a1) / 2)
            q.face([pt(0.0, r, a0), pt(0.09, r, a0), pt(0.09, r, a1), pt(0.0, r, a1)], n, PAINT, colour)
    for t in (0.5, 2.1, 3.64, 5.24):
        rod(pt(0.1, 0.35, t)[:2] + [z + 0.35 * math.sin(t)], pt(0.1, 0.35, t + 1.0)[:2] + [z + 0.35 * math.sin(t + 1.0)], 0.008, PAINT,
            (196, 176, 130), 4, caps=False)


lifebelt('-x', WALL_A, -2.05, 1.62)
# The photographs of the crews, on the hall side of the wall to the watch room.
for name, y, z, tilt in (('crew1', -5.84, 1.80, 1.0), ('crew2', -4.99, 1.76, -1.5), ('crew3', -5.82, 1.28, 0.5), ('crew4', -4.98, 1.24, -0.5)):
    box(WALL_A - 0.02, y - 0.41, z - 0.21, WALL_A, y + 0.41, z + 0.21, WOOD, (96, 66, 46), skip='X')
    sheet(name, '-x', WALL_A - 0.02, y, z, 0.78, 0.39, out=0.004, tilt=tilt)
sheet('rota', '+x', X0, -6.08, 1.35, 0.36, 0.36, tilt=-2.0)


def coil(axis, middle, radius, thick, colour, sides=12):
    """A coil of rope or hose. axis: 2 when it lies on the floor, 0 when it hangs on a wall across x."""
    u, v = [i for i in (0, 1, 2) if i != axis]
    for i in range(sides):
        ends = []
        for t in (i * 2 * math.pi / sides, (i + 1) * 2 * math.pi / sides):
            at = list(middle)
            at[u] += radius * math.cos(t)
            at[v] += radius * math.sin(t)
            ends.append(at)
        rod(ends[0], ends[1], thick, PAINT, colour, 4, caps=False)


# the rubber boat, rolled in its bag, under the photos
rod((0.36, -5.95, 0.21), (0.36, -4.75, 0.21), 0.21, PAINT, (150, 156, 150), 10)
for y in (-5.66, -5.04):
    rod((0.36, y - 0.03, 0.21), (0.36, y + 0.03, 0.21), 0.216, PAINT, (44, 46, 50), 10, caps=False)
block(0.15, -5.97, 0.0, 0.58, -4.73, 0.43)
for k, r in enumerate((0.24, 0.17)):                                                  # a coil of rope in the corner
    coil(2, (0.24, -1.86, 0.035 + 0.05 * k), r, 0.028, (206, 186, 140))
block(-0.04, -2.14, 0.0, 0.56, -1.54, 0.12)
box(WALL_A - 0.07, -2.14, 0.94, WALL_A, -1.96, 1.0, WOOD, TRIM, skip='X')            # the hose on its bracket
for r in (0.27, 0.22):
    coil(0, (WALL_A - 0.045, -2.05, 0.70), r, 0.028, (160, 48, 40))
q.solid((WALL_A - 0.08, -2.35, F + 0.40), (WALL_A, -1.75, F + 1.0))
for x in (-0.30, 0.02, 0.34):                                                        # fenders on their lanyards
    rod((x, MID - 0.11, 1.06), (x, MID - 0.11, 1.56), 0.10, PAINT, (232, 230, 220), 8)
    for z, z1 in ((1.06, 0.98), (1.56, 1.64)):
        rod((x, MID - 0.11, z), (x, MID - 0.11, z1), 0.10, PAINT, (40, 60, 110), 8, end=0.035)
    rod((x, MID - 0.11, 1.64), (x, MID - 0.01, 1.90), 0.008, PAINT, (196, 176, 130), 4)
q.solid((-0.42, MID - 0.22, F + 0.98), (0.46, MID, F + 1.66))

# The life jackets on their pegs.
box(-3.05, MID - 0.02, 1.66, -1.75, MID, 1.74, WOOD, TRIM, skip='Y')
for x in (-2.82, -2.40, -1.98):
    rod((x, MID, 1.70), (x, MID - 0.10, 1.70), 0.012, STEEL, BRASS, 5)
    for dx in (-0.095, 0.095):
        box(x + dx - 0.08, MID - 0.14, 1.02, x + dx + 0.08, MID - 0.03, 1.56, PAINT, (226, 110, 36))
        box(x + dx - 0.08, MID - 0.146, 1.24, x + dx + 0.08, MID - 0.14, 1.29, PAINT, (228, 228, 214), skip='Y')
        box(x + dx - 0.02, MID - 0.148, 1.02, x + dx + 0.02, MID - 0.14, 1.50, PAINT, BLACK, skip='Y')
    box(x - 0.175, MID - 0.11, 1.56, x + 0.175, MID - 0.04, 1.66, PAINT, (226, 110, 36))

# ================================================================ the watch room
# The watch desk under the long window.
table(5.62, -5.60, 6.26, -2.20, 0.76)
for y in (-3.32, -3.22):                                                             # binoculars
    rod((5.94, y, 0.80), (6.10, y, 0.80), 0.036, PAINT, BLACK, 10, end=0.028)
box(6.00, -3.31, 0.79, 6.06, -3.23, 0.815, PAINT, BLACK)
lying('log', 5.90, -3.92, 0.763, 0.58, 0.37, '+x')
rod((5.72, -4.32, 0.768), (5.90, -4.28, 0.768), 0.007, PAINT, BLUE, 5)
box(5.92, -2.53, 0.76, 6.14, -2.27, 0.83, PAINT, (152, 40, 34))                      # the telephone
box(5.97, -2.55, 0.845, 6.07, -2.25, 0.885, PAINT, (130, 32, 28))
for y in (-2.53, -2.31):
    box(5.965, y, 0.83, 6.075, y + 0.04, 0.85, PAINT, (130, 32, 28))
rod((6.12, -5.20, 0.76), (6.12, -5.20, 0.775), 0.09, STEEL, (64, 90, 72), 12)        # the desk lamp
rod((6.12, -5.20, 0.775), (6.10, -5.20, 1.08), 0.01, STEEL, (64, 90, 72), 6)
rod((6.10, -5.20, 1.08), (5.93, -5.06, 1.02), 0.03, STEEL, (64, 90, 72), 10, end=0.085, inside=True)
mug(5.78, -4.85, 0.76, (60, 90, 140))
q.solid((5.90, -5.30, F + 0.76), (6.18, -5.00, F + 1.10))
rod((6.10, -2.78, 0.76), (6.10, -2.78, 0.99), 0.05, STEEL, (80, 130, 90), 12)        # a thermos
rod((6.10, -2.78, 0.99), (6.10, -2.78, 1.05), 0.035, STEEL, CHROME, 12)
game(2356, 4.95, -3.90, 0.0, -90)

# The radios, on a bench along the south wall.
table(2.00, Y0 + 0.02, 5.20, Y0 + 0.63, 0.76, (186, 150, 112))


def radio(x0, x1, height, colour, dial_colour, knobs):
    y1 = Y0 + 0.46
    box(x0, Y0 + 0.08, 0.76, x1, y1, 0.76 + height, STEEL, colour, solid=True)
    box(x0 + 0.05, y1, 0.76 + height * 0.55, x0 + (x1 - x0) * 0.62, y1 + 0.006, 0.76 + height - 0.04, PAINT, dial_colour)
    box(x0 + 0.08, y1 + 0.006, 0.76 + height * 0.70, x0 + (x1 - x0) * 0.55, y1 + 0.008, 0.76 + height * 0.73, PAINT, BLACK)
    for i in range(knobs):
        x = x0 + 0.09 + (x1 - x0 - 0.18) * i / max(knobs - 1, 1)
        rod((x, y1, 0.76 + height * 0.27), (x, y1 + 0.03, 0.76 + height * 0.27), 0.028, STEEL, BLACK, 8)
    for k in range(4):
        box(x0 + (x1 - x0) * 0.70, y1, 0.76 + height * 0.55 + 0.03 * k, x1 - 0.05, y1 + 0.006, 0.76 + height * 0.55 + 0.03 * k + 0.012, STEEL, BLACK)


radio(2.15, 2.85, 0.30, (112, 126, 112), (246, 206, 122), 4)
radio(2.95, 3.55, 0.24, (70, 72, 78), (150, 214, 160), 3)
radio(4.55, 5.10, 0.38, (132, 90, 60), (240, 190, 100), 2)          # the old valve set, with its card
sheet('keep', '+y', Y0 + 0.468, 4.825, 1.02, 0.22, 0.055, out=0.001, tilt=-4.0)
q.solid((2.14, Y0 + 0.08, F + 1.06), (2.26, Y0 + 0.20, F + 1.4))
rod((2.20, Y0 + 0.14, 1.06), (2.20, Y0 + 0.14, 1.75), 0.006, STEEL, CHROME, 5)
rod((3.95, Y0 + 0.50, 0.76), (3.95, Y0 + 0.50, 0.785), 0.08, STEEL, BLACK, 12)       # the microphone
rod((3.95, Y0 + 0.50, 0.785), (3.95, Y0 + 0.54, 0.99), 0.009, STEEL, CHROME, 6)
rod((3.95, Y0 + 0.53, 0.99), (3.95, Y0 + 0.61, 1.01), 0.032, STEEL, DARK, 10)
box(3.45, Y0 + 0.36, 0.761, 3.75, Y0 + 0.56, 0.778, PAINT, (60, 80, 110))           # a pad
box(3.47, Y0 + 0.38, 0.778, 3.73, Y0 + 0.54, 0.782, PAINT, WHITEP)
for x in (4.18, 4.34):                                                               # headphones
    rod((x, Y0 + 0.55, 0.76), (x, Y0 + 0.55, 0.80), 0.045, PAINT, BLACK, 10)
box(4.18, Y0 + 0.54, 0.80, 4.34, Y0 + 0.56, 0.815, PAINT, BLACK)
game(2356, 3.60, Y0 + 1.37, 0.0, 180)
sheet('freq', '+y', Y0, 3.05, 1.55, 0.56, 0.28)
# The clock of the radio room, with the minutes of silence.
rod((4.15, Y0, 1.98), (4.15, Y0 + 0.05, 1.98), 0.20, WOOD, (110, 76, 52), 16)
round_face('clock', Y0 + 0.052, 4.15, 1.98, 0.175, 1)

# The model of the coast on the chart table.
TX0, TY0, TX1, TY1 = 2.30, -3.95, 3.60, -2.65
table(TX0, TY0, TX1, TY1, 0.82, (170, 132, 100), (110, 80, 58))
box(TX0 - 0.03, TY0 - 0.03, 0.79, TX1 + 0.03, TY0, 0.86, WOOD, TRIM)
box(TX0 - 0.03, TY1, 0.79, TX1 + 0.03, TY1 + 0.03, 0.86, WOOD, TRIM)
box(TX0 - 0.03, TY0, 0.79, TX0, TY1, 0.86, WOOD, TRIM)
box(TX1, TY0, 0.79, TX1 + 0.03, TY1, 0.86, WOOD, TRIM)
N = 20
xs, ys = np.linspace(LOW[0], HIGH[0], N + 1), np.linspace(LOW[1], HIGH[1], N + 1)
land = [t for t in scene.ground([(x, y) for x in xs[::4] for y in ys[::4]]) if t.parts]
heights = np.zeros((N + 1, N + 1))
for i, x in enumerate(xs):
    for j, y in enumerate(ys):
        found = [h for t in land for h in np.ravel(scene.heights(t, [(x, y, 0)]))]
        heights[i, j] = np.clip(max(found), 0.0, 70.0) if found else 0.0
# The colours of the model are a picture of the real land from high above, with the sea painted blue.
middle = ((LOW[0] + HIGH[0]) / 2, (LOW[1] + HIGH[1]) / 2)
height_of = math.degrees(2 * math.atan((HIGH[0] - LOW[0]) / 2 / 2000))
near = scene.around(middle[0], middle[1], 260)
above = scene.picture(near + [t for t in land if t.name not in {n.name for n in near}], (middle[0], middle[1] - 1.0, 2000.0), (*middle, 0.0), (256, 256), height_of)
sea_mask = Image.fromarray((heights[:, ::-1].T <= 0.05).astype(np.uint8) * 255).resize((256, 256), Image.BILINEAR)
above = Image.composite(Image.new('RGB', (256, 256), (86, 124, 164)), ImageEnhance.Brightness(above.convert('RGB')).enhance(1.35), sea_mask)
bare = (abs(np.asarray(above, float) - np.clip(np.array((150, 185, 215)) * 1.35, 0, 255)) <= 6).all(2)       # where nothing was drawn
above = Image.fromarray(np.where(bare[..., None], (120, 124, 84), np.asarray(above)).astype(np.uint8))
p.texture('cw_coastmap', above, plain=True)
# A bridge gives one sharp point on the land. Each height becomes the middle value of its neighbours.
padded = np.pad(heights, 1, mode='edge')
heights = np.median([padded[1 + a:N + 2 + a, 1 + b:N + 2 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)
# North of the map points to the north of the room, so the model lies as the coast does.
turned = -math.atan2(building.rows[0, 1], building.rows[0, 0])


def relief(i, j):
    u, v = i / N - 0.5, j / N - 0.5
    return ((TX0 + TX1) / 2 + u * (TX1 - TX0 - 0.04), (TY0 + TY1) / 2 + v * (TY1 - TY0 - 0.04), F + 0.823 + heights[i, j] * 0.0018)


for i in range(N):
    for j in range(N):
        for tri in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))):
            pts = [relief(a, b) for a, b in tri]
            n = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
            q.face(pts, n if n[2] > 0 else -n, 'cw_coastmap', uv=[(a / N, 1 - b / N) for a, b in tri], light=1.0 if n[2] * n[2] > 0.9 * n @ n else 0.86)
# little flags: the station and the wrecks
mark = lambda x, y: (int(round((x - LOW[0]) / (HIGH[0] - LOW[0]) * N)), int(round((y - LOW[1]) / (HIGH[1] - LOW[1]) * N)))
for (x, y), colour in (((-280, -2167), (200, 40, 30)), ((-190, -2120), (240, 210, 60)), ((-165, -2250), (240, 210, 60)), ((-150, -2040), WHITEP)):
    i, j = mark(x, y)
    px, py, pz = relief(i, j)
    rod((px, py, pz - F - 0.005), (px, py, pz - F + 0.09), 0.004, STEEL, CHROME, 4)
    box(px, py - 0.002, pz - F + 0.055, px + 0.055, py + 0.002, pz - F + 0.09, PAINT, colour)

# The board of the night, on the north wall.
box(1.95, MID - 0.03, 0.98, 4.35, MID, 2.66, WOOD, (130, 94, 64), skip='Y')
sheet('board', '-y', MID - 0.03, 3.15, 1.82, 2.24, 1.60, out=0.004)
box(2.0, MID - 0.09, 0.93, 4.3, MID - 0.02, 0.975, WOOD, TRIM)
box(2.4, MID - 0.075, 0.975, 2.5, MID - 0.06, 0.987, PAINT, WHITEP)
box(3.8, MID - 0.085, 0.975, 3.93, MID - 0.05, 1.01, PAINT, (90, 70, 60))
# The barometer and the card with the storms.
box(5.05, MID - 0.03, 1.05, 6.05, MID, 2.25, WOOD, (112, 76, 52), skip='Y')
rod((5.32, MID - 0.03, 1.78), (5.32, MID - 0.08, 1.78), 0.21, STEEL, BRASS, 16)
round_face('dial', MID - 0.082, 5.32, 1.78, 0.18, -1)
sheet('storms', '-y', MID - 0.03, 5.80, 1.65, 0.42, 0.84, out=0.004)
rod((5.62, MID - 0.05, 1.25), (5.62, MID - 0.05, 1.45), 0.006, PAINT, (230, 190, 60), 5)     # the pencil on its string

# Signal flags: a rack with pigeonholes, and two hung out to dry, on the wall to the hall.
FX = WALL_A + 0.10
box(FX, -6.25, 0.55, FX + 0.30, -4.75, 0.58, WOOD, (140, 100, 70))
box(FX, -6.25, 1.45, FX + 0.30, -4.75, 1.49, WOOD, (140, 100, 70))
for k in range(5):
    y = -6.25 + 1.47 * k / 4
    box(FX, y, 0.55, FX + 0.30, y + 0.03, 1.45, WOOD, (150, 108, 76))
box(FX, -6.25, 0.99, FX + 0.30, -4.75, 1.02, WOOD, (140, 100, 70))
block(FX, -6.25, 0.0, FX + 0.32, -4.72, 1.49)
box(FX, -6.25, 0.0, FX + 0.28, -4.75, 0.55, WOOD, (120, 88, 62), skip='x')
for k in range(8):
    y, z = -6.25 + 1.47 * (k % 4) / 4 + 0.20, 1.14 if k >= 4 else 0.70
    colour = ((190, 40, 34), (30, 56, 130), (232, 196, 40), WHITEP, BLACK)[(k * 3) % 5]
    rod((FX + 0.05, y, z), (FX + 0.29, y, z), 0.085, PAINT, colour, 8)
    rod((FX + 0.29, y, z), (FX + 0.296, y, z), 0.04, PAINT, ((232, 196, 40), WHITEP, (30, 56, 130), (190, 40, 34), WHITEP)[(k * 3) % 5], 8)
rod((FX + 0.04, -6.15, 2.25), (FX + 0.04, -4.80, 2.25), 0.012, STEEL, BRASS, 6)
for k, n in enumerate((0, 5, 2, 3)):
    sheet('flag%d' % n, '+x', FX, -5.96 + 0.36 * k, 1.99 - 0.015 * (k % 2), 0.30, 0.40, out=0.045, tilt=(-4, 3, -2, 5)[k])

# The heater under the window.
for k in range(14):
    y = -5.05 + 0.12 * k
    box(6.18, y, 0.10, 6.26, y + 0.075, 0.62, PAINT, (188, 182, 164))
for z in (0.12, 0.58):
    rod((6.22, -5.08, z), (6.22, -3.35, z), 0.024, PAINT, (170, 164, 148), 8)

# ================================================================ the kitchen
# The long cupboard with the sink along the north wall, the cooker with the enormous pot.
KY = Y1
box(-3.08, KY - 0.60, 0.0, -1.20, KY, 0.86, WOOD, (148, 176, 168), skip='Y')
box(-3.10, KY - 0.64, 0.86, -1.18, KY, 0.90, STEEL, (186, 190, 194))
for x0 in (-3.02, -2.40, -1.78):
    box(x0, KY - 0.615, 0.08, x0 + 0.54, KY - 0.60, 0.80, WOOD, (170, 196, 188), skip='Y')
    box(x0 + 0.24, KY - 0.635, 0.66, x0 + 0.30, KY - 0.615, 0.70, STEEL, DARK)
box(-2.72, KY - 0.54, 0.901, -2.12, KY - 0.12, 0.904, STEEL, (90, 96, 104))             # the sink
block(-3.10, KY - 0.64, 0.0, -1.18, KY, 0.90)
sets.tap(p, (-2.42, KY - 0.10, F + 0.90), 270)
for i in range(4):                                                                       # washed bowls
    rod((-1.55, KY - 0.30, 0.90 + 0.035 * i), (-1.55, KY - 0.30, 0.955 + 0.035 * i), 0.055, PAINT, ((230, 226, 214), (70, 110, 150))[i % 2], 10, end=0.085)
sets.cooker(p, (-0.72, KY, F), 270, (226, 222, 208), width=0.90)
px, py = -0.72, KY - 0.33
rod((px, py, 0.915), (px, py, 1.36), 0.27, STEEL, (168, 174, 182), 18, caps=False, inside=True)       # the pot
rod((px, py, 1.34), (px, py, 1.37), 0.285, STEEL, (190, 196, 204), 18, caps=False, inside=True)
rod((px, py, 1.28), (px, py, 1.285), 0.268, PAINT, (178, 100, 46), 18)                                 # the soup
for k in range(14):
    r = random.Random(50 + k)
    a, d = r.uniform(0, 6.28), r.uniform(0.02, 0.22)
    box(px + d * math.cos(a) - 0.02, py + d * math.sin(a) - 0.02, 1.283, px + d * math.cos(a) + 0.02, py + d * math.sin(a) + 0.02, 1.296,
        PAINT, ((230, 140, 40), (96, 130, 60), (228, 208, 150))[k % 3])
for side in (-1, 1):
    box(px + side * 0.27 - 0.03, py - 0.07, 1.22, px + side * 0.27 + 0.03, py + 0.07, 1.26, STEEL, DARK)
rod((px + 0.05, py - 0.05, 1.20), (px + 0.36, py - 0.20, 1.55), 0.014, STEEL, CHROME, 6)               # the ladle
box(-0.20, KY - 0.60, 0.0, 0.42, KY, 0.90, WOOD, (148, 176, 168), skip='Y')
box(-0.22, KY - 0.64, 0.90, 0.44, KY, 0.94, WOOD, (214, 178, 138))
block(-0.22, KY - 0.64, 0.0, 0.44, KY, 0.94)
for k in range(2):
    rod((0.02 + 0.22 * k, KY - 0.30 - 0.06 * k, 0.94), (0.02 + 0.22 * k, KY - 0.30 - 0.06 * k, 1.00), 0.09, PAINT, (196, 134, 70), 10, end=0.06)
rod((0.26, KY - 0.14, 0.94), (0.26, KY - 0.14, 1.14), 0.07, STEEL, CHROME, 12, end=0.05)               # kettle
box(-3.08, KY - 0.30, 1.55, -1.30, KY, 1.58, WOOD, TRIM, skip='Y')                                     # a shelf of tins
for i in range(12):
    x = -3.0 + 0.14 * i
    s.mesh.product('soup', i % 5, x, KY - 0.24, F + 1.58, 1)
game(2147, 1.08, KY - 0.40, 0.0, 0)                                                                    # the refrigerator
# The table with the bread and the chairs.
table(-1.55, -0.38, -0.20, 0.38, 0.74, (214, 200, 170), (110, 80, 58))
game(1810, -1.88, 0.17, 0.0, 90)
game(1810, 0.13, 0.17, 0.0, 270)
for x, y in ((-1.32, 0.02), (-0.45, -0.05), (-0.86, -0.22)):
    rod((x, y, 0.74), (x, y, 0.752), 0.11, PAINT, (232, 228, 214), 12)
    q.vessel((x, y, F + 0.752), 0.048, 0.05, 0.09, 0.03, (70, 110, 150), (178, 100, 46), PAINT)    # a bowl of soup
rod((-0.90, 0.20, 0.79), (-0.66, 0.24, 0.79), 0.055, PAINT, (188, 128, 66), 8)
box(-0.95, 0.14, 0.74, -0.60, 0.31, 0.755, WOOD, (190, 150, 110))
mug(-1.40, -0.30, 0.74, (190, 60, 50))
mug(-0.35, 0.30, 0.74, WHITEP)
# The radio of the kitchen on a shelf by the window side, south wall of the kitchen.
box(0.55, MID + 0.12, 1.18, 1.35, MID + 0.36, 1.215, WOOD, TRIM, skip='y')
box(0.70, MID + 0.14, 1.215, 1.14, MID + 0.30, 1.47, PAINT, (150, 46, 38))
box(0.74, MID + 0.30, 1.25, 0.96, MID + 0.306, 1.43, STEEL, BLACK)
box(1.00, MID + 0.30, 1.35, 1.10, MID + 0.306, 1.42, PAINT, (246, 206, 122))
for x in (1.02, 1.09):
    rod((x, MID + 0.30, 1.28), (x, MID + 0.325, 1.28), 0.022, STEEL, CHROME, 8)
rod((1.10, MID + 0.18, 1.47), (1.30, MID + 0.16, 1.92), 0.005, STEEL, CHROME, 4)

# ================================================================ the bunk room: four beds, two blankets
BX0, BX1 = 4.20, 6.26


def bunk(y0, y1, inner):
    """Two beds, one above the other, with the head at the sea wall. inner: the side of the room, -1 or 1 along y."""
    front = y0 if inner < 0 else y1
    for x in (BX0, BX1 - 0.07):
        for y in (y0, y1 - 0.07):
            box(x, y, 0.0, x + 0.07, y + 0.07, 1.90, WOOD, (130, 94, 66))
    for level, z in enumerate((0.34, 1.34)):
        box(BX0 + 0.04, y0 + 0.01, z, BX1 - 0.03, y1 - 0.01, z + 0.07, WOOD, (150, 112, 78))
        box(BX0 + 0.08, y0 + 0.04, z + 0.07, BX1 - 0.08, y1 - 0.04, z + 0.19, PAINT, (206, 200, 180))         # mattress
        for k in range(8):                                                                                  # its stripes
            x = BX0 + 0.14 + 0.24 * k
            box(x, y0 + 0.038, z + 0.07, x + 0.06, y1 - 0.038, z + 0.192, PAINT, (112, 124, 150), skip='z')
        box(BX1 - 0.50, y0 + 0.14, z + 0.19, BX1 - 0.14, y1 - 0.14, z + 0.29, PAINT, (232, 230, 220))     # pillow
    box(BX0 + 0.3, front - 0.015, 1.60, BX1 - 0.5, front + 0.015, 1.66, WOOD, (150, 112, 78))
    block(BX0, y0, 0.0, BX1, y1, 1.90)


bunk(Y1 - 0.92, Y1, -1)
bunk(MID + 0.12, MID + 1.04, 1)
for y0, y1, z, colour in ((Y1 - 0.92, Y1, 0.53, (128, 46, 40)), (MID + 0.12, MID + 1.04, 1.53, (84, 98, 68))):
    box(BX0 + 0.075, y0 + 0.02, z, BX1 - 0.62, y1 - 0.02, z + 0.045, PAINT, colour)
    for x in (BX0 + 0.25, BX0 + 0.34):
        box(x, y0 + 0.018, z, x + 0.04, y1 - 0.018, z + 0.047, PAINT, (40, 36, 40))
for k in range(2):                                                                       # the ladder of the upper beds
    y = (Y1 - 0.94, MID + 1.06)[k]
    for x in (BX0 + 0.10, BX0 + 0.44):
        rod((x, y, 0.05), (x, y, 1.60), 0.018, WOOD, TRIM, 6)
    for z in (0.35, 0.68, 1.01, 1.34):
        rod((BX0 + 0.10, y, z), (BX0 + 0.44, y, z), 0.014, WOOD, TRIM, 5)
for n in range(4):                                                                       # a locker for each bed
    x0 = 1.68 + 0.44 * n
    box(x0, Y1 - 0.45, 0.06, x0 + 0.43, Y1, 1.80, PAINT, (112, 138, 132), skip='Y')
    box(x0 + 0.425, Y1 - 0.454, 0.06, x0 + 0.43, Y1 - 0.45, 1.80, PAINT, (60, 76, 74), skip='Y')
    for k in range(3):
        box(x0 + 0.09, Y1 - 0.456, 1.52 + 0.05 * k, x0 + 0.34, Y1 - 0.45, 1.545 + 0.05 * k, STEEL, (60, 70, 72), skip='Y')
    box(x0 + 0.34, Y1 - 0.47, 0.96, x0 + 0.37, Y1 - 0.45, 1.10, STEEL, CHROME, skip='Y')
    sheet('tag%d' % n, '-y', Y1 - 0.45, x0 + 0.215, 1.40, 0.20, 0.10, out=0.004)
    box(x0 + 0.02, Y1 - 0.43, 0.0, x0 + 0.41, Y1, 0.06, STEEL, DARK, skip='Yz')
block(1.68, Y1 - 0.45, 0.0, 1.68 + 0.44 * 4 - 0.01, Y1, 1.80)
game(1810, 2.55, MID + 0.62, 0.0, 180)
box(3.20, MID + 0.14, 0.0, 3.70, MID + 0.58, 0.52, WOOD, (160, 122, 90))                  # a chest
block(3.20, MID + 0.14, 0.0, 3.70, MID + 0.58, 0.52)
rod((3.45, MID + 0.36, 0.52), (3.45, MID + 0.36, 0.545), 0.07, STEEL, DARK, 10)
rod((3.45, MID + 0.36, 0.545), (3.45, MID + 0.36, 0.80), 0.008, STEEL, DARK, 5)
rod((3.45, MID + 0.36, 0.72), (3.45, MID + 0.36, 0.88), 0.11, PAINT, (226, 200, 140), 10, end=0.07)
sheet('blankets', '+x', WALL_B + 0.10, 1.45, 1.55, 0.44, 0.22, tilt=3.0)
box(2.2, MID + 0.12, 1.50, 3.0, MID + 0.14, 1.58, WOOD, TRIM, skip='y')
for x, colour in ((2.34, (60, 80, 110)), (2.62, (150, 60, 50)), (2.88, (210, 190, 150))):
    rod((x, MID + 0.13, 1.54), (x, MID + 0.19, 1.54), 0.010, STEEL, CHROME, 5)
    box(x - 0.11, MID + 0.15, 0.95, x + 0.11, MID + 0.22, 1.52, PAINT, colour)
box(4.45, Y1 - 1.45, 0.0, 5.85, Y1 - 0.98, 0.012, 'cw_blue', (170, 150, 130), skip='z')
q.make()

pane = sets.Mesh(s)
pane.face(glass_front, (1, 0, 0), 'a51_glass', fit=True)
pane.make(glass=True)

sets.ceiling_lamps(p, (-1.25, -3.9, F), 0, ceiling=2.75, columns=1, style='panel')
sets.ceiling_lamps(p, (3.6, -3.9, F), 0, ceiling=2.75, columns=2, spacing=(2.6, 2.0), style='panel')
sets.ceiling_lamps(p, (-0.9, 0.3, F), 0, ceiling=2.75, columns=1, style='shade', colour=(255, 226, 170))
sets.ceiling_lamps(p, (3.3, 0.3, F), 0, ceiling=2.75, columns=1, style='shade', colour=(255, 214, 160))

# ---------------------------------------------------------------------------------------------------------------- the windows
w = sets.Set(p, 'sashes', (0, 0, 0), -90, 4)
sash, glass_ = w.mesh, sets.Mesh(w)
WHITEW = (226, 228, 220)


def window(y0, y1, z0, z1, x, panes):
    def bar(a, b, c, d, deep=0.03):
        sash.box((x - deep, a, c), (x + deep, b, d), PAINT, WHITEW)

    bar(y0, y0 + 0.06, z0, z1)
    bar(y1 - 0.06, y1, z0, z1)
    bar(y0 + 0.06, y1 - 0.06, z0, z0 + 0.06)
    bar(y0 + 0.06, y1 - 0.06, z1 - 0.06, z1)
    for k in range(1, panes):
        y = y0 + (y1 - y0) * k / panes
        bar(y - 0.025, y + 0.025, z0 + 0.06, z1 - 0.06, 0.02)
    glass_.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (1, 0, 0), 'a51_glass', fit=True)
    sash.solid((x - 0.03, y0, z0), (x + 0.03, y1, z1), 45)


window(*WIN_E, SILL_E, HEAD_E, 6.40, 4)
window(*WIN_W, SILL_W, HEAD_W, -3.24, 2)
window(*WIN_B, SILL_B, HEAD_B, 6.40, 2)
for y0, y1, z, x, inward in ((*WIN_E, SILL_E, X1, -1), (*WIN_W, SILL_W, X0, 1), (*WIN_B, SILL_B, X1, -1)):
    a, b = sorted((x, x + 0.08 * inward))
    sash.box((a, y0 - 0.06, z - 0.045), (b, y1 + 0.06, z), WOOD, (186, 148, 110))
# curtains at the kitchen and bunk windows
for y0, y1, z0, z1, x, out in ((*WIN_W, SILL_W, HEAD_W, X0 + 0.05, 1), (*WIN_B, SILL_B, HEAD_B, X1 - 0.05, -1)):
    for a, b in ((y0 - 0.16, y0 + 0.14), (y1 - 0.14, y1 + 0.16)):
        for k in range(4):
            t0, t1 = a + (b - a) * k / 4, a + (b - a) * (k + 1) / 4
            fold = [(x + out * 0.025 * (k % 2), t0, z0 - 0.08), (x + out * 0.025 * ((k + 1) % 2), t1, z0 - 0.08),
                    (x + out * 0.025 * ((k + 1) % 2), t1, z1 + 0.08), (x + out * 0.025 * (k % 2), t0, z1 + 0.08)]
            for side in (out, -out):    # people in the street see the other side of the curtain
                sash.face(fold, (side, 0, 0), PAINT, (160, 70, 54) if k % 2 else (136, 56, 44))
    sash.box((min(x, x + 0.03 * out), y0 - 0.2, z1 + 0.08), (max(x, x + 0.03 * out), y1 + 0.2, z1 + 0.105), WOOD, TRIM)
sash.make()
glass_.make(glass=True)

# ---------------------------------------------------------------------------------------------------------------- outside
o = sets.Set(p, 'outside', (0, 0, 0), -90, 5)
out = sets.Mesh(o)
# casings over the old door, the name board over it, the lamp, a lifebelt and the flagpole
for y0, y1, z0, z1 in ((-5.45, DOOR[0], F, F + 2.14), (DOOR[1], -4.40, F, F + 2.14), (DOOR[0], DOOR[1], F + 2.065, F + 2.14)):
    out.box((-5.045, y0, z0), (-4.99, y1, z1), PAINT, (214, 216, 212), skip='X')
BAND, PORCH = (30, 62, 132), (238, 238, 232)
for y0, y1, z0 in ((-6.335, -5.45, -0.25), (-4.40, -3.515, -0.25), (-5.45, -4.40, F + 2.14)):
    for low, high, colour in ((z0, F + 0.95, PORCH), (F + 0.95, F + 1.25, BAND), (F + 1.25, 2.50, PORCH)):
        if high > max(low, z0):
            out.face([(-5.025, y0, max(low, z0)), (-5.025, y1, max(low, z0)), (-5.025, y1, high), (-5.025, y0, high)], (-1, 0, 0), PAINT, colour)
for y, side in ((-6.335, -1), (-3.515, 1)):
    for z0, z1, colour in ((-0.25, F + 0.95, PORCH), (F + 0.95, F + 1.25, BAND)):
        out.face([(-5.025, y, z0), (-3.31, y, z0), (-3.31, y, z1), (-5.025, y, z1)], (0, side, 0), PAINT, colour)
    out.face([(-5.025, y, F + 1.25), (-3.31, y, F + 1.25), (-3.31, y, 2.77), (-5.025, y, 2.50)], (0, side, 0), PAINT, PORCH)
out.box((-3.38, -6.62, 2.88), (-3.31, -3.22, 3.76), PAINT, (236, 236, 230), skip='X')                 # the name board, above the porch
out.face([(-3.385, -3.30, 2.92), (-3.385, -6.54, 2.92), (-3.385, -6.54, 3.72), (-3.385, -3.30, 3.72)], (-1, 0, 0), SHEETN,
         uv=uv_of('name', (1024, 1024)), light=1.0)
out.rod((-4.99, -5.85, F + 1.95), (-5.10, -5.85, F + 1.95), 0.015, STEEL, BLACK, 6)
out.rod((-5.10, -5.85, F + 1.80), (-5.10, -5.85, F + 2.02), 0.055, PAINT, (246, 214, 140), 8)
out.rod((-5.10, -5.85, F + 2.02), (-5.10, -5.85, F + 2.08), 0.08, STEEL, BLACK, 8, end_radius=0.02)
for i in range(16):
    a0, a1 = i * math.pi / 8, (i + 1) * math.pi / 8
    colour = WHITEP if i % 4 == 0 else (212, 68, 38)
    ring = [(-5.06, -3.98 + r * math.cos(t), F + 1.45 + r * math.sin(t)) for r, t in ((0.21, a0), (0.32, a0), (0.32, a1), (0.21, a1))]
    out.face(ring, (-1, 0, 0), PAINT, colour)
    out.face([(-5.06, -3.98 + 0.32 * math.cos(a0), F + 1.45 + 0.32 * math.sin(a0)), (-4.99, -3.98 + 0.32 * math.cos(a0), F + 1.45 + 0.32 * math.sin(a0)),
              (-4.99, -3.98 + 0.32 * math.cos(a1), F + 1.45 + 0.32 * math.sin(a1)), (-5.06, -3.98 + 0.32 * math.cos(a1), F + 1.45 + 0.32 * math.sin(a1))],
             (0, math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2)), PAINT, colour)
# a concrete step before the door
out.box((-5.75, -5.65, -0.30), (-4.99, -4.20, F - 0.02), 'cw_brick', (170, 168, 160), 1.5, skip='z')
out.solid((-5.75, -5.65, -0.30), (-4.99, -4.20, F - 0.02))
# the signal mast beside the porch, with two flags on its yard, and the aerial on the roof
MX, MY = -5.9, -8.1
out.rod((MX, MY, -0.3), (MX, MY, 8.0), 0.08, PAINT, WHITEP, 8, end_radius=0.04)
out.rod((MX, MY - 1.15, 6.9), (MX, MY + 1.15, 6.9), 0.035, PAINT, WHITEP, 6)
out.solid((MX - 0.09, MY - 0.09, -0.3), (MX + 0.09, MY + 0.09, 2.5))
for y, layers in ((MY - 0.68, ((0.50, 0.40, (34, 62, 140)), (0.33, 0.27, WHITEP), (0.16, 0.13, (196, 44, 36)))),
                  (MY + 0.68, ((0.50, 0.40, (240, 200, 40)), (0.20, 0.16, BLACK)))):
    for n, (half, high, colour) in enumerate(layers):
        for side in (-1, 1):
            x = MX + side * (0.002 + 0.006 * n)
            out.face([(x, y - half * 0.9, 6.42 - high), (x, y + half * 0.9, 6.42 - high), (x, y + half * 0.9, 6.42 + high), (x, y - half * 0.9, 6.42 + high)],
                     (side, 0, 0), PAINT, colour)
    out.rod((MX, y, 6.82), (MX, y, 6.9), 0.01, STEEL, DARK, 4)
out.rod((1.49, -6.4, 5.2), (1.49, -6.4, 9.4), 0.035, STEEL, DARK, 6)
for z, half in ((8.5, 0.65), (9.0, 0.45), (9.35, 0.28)):
    out.rod((1.49, -6.4 - half, z), (1.49, -6.4 + half, z), 0.015, STEEL, CHROME, 5)
for y0, y1, z0, z1 in ((*WIN_E, SILL_E, HEAD_E), (*WIN_B, SILL_B, HEAD_B)):
    for a, b, c, d in ((y0 - 0.09, y0, z0 - 0.09, z1 + 0.09), (y1, y1 + 0.09, z0 - 0.09, z1 + 0.09), (y0, y1, z0 - 0.09, z0), (y0, y1, z1, z1 + 0.09)):
        out.box((6.36, a, c), (6.50, b, d), PAINT, (222, 224, 216), skip='x')
sign = p.wall_sign([out.part()], (0, 0, 0), name='ar_coastw_outside')
sign.collision.boxes += out.collision.boxes
p.sets.remove(o.note)

door = p.door('steel', (DOOR_X, DOOR[0] - 0.03, F), 90, (-95, 95))
p.door('panel', (WALL_B + 0.05, bunk_door[0] - 0.03, F), 90, (-95, 95))

# ---------------------------------------------------------------------------------------------------------------- the shed
holes = [((-5.06, DOOR[0], F - 0.005), (-4.70, DOOR[1], F + 2.065)),
         ((OUT_W - 0.2, PASS[0], F - 0.005), (-3.0, PASS[1], F + 2.14)),
         ((6.2, WIN_E[0], SILL_E), (6.56, WIN_E[1], HEAD_E)),
         ((6.2, WIN_B[0], SILL_B), (6.56, WIN_B[1], HEAD_B)),
         ((-3.40, WIN_W[0], SILL_W), (-3.05, WIN_W[1], HEAD_W))]
# Nothing of the old building may stay inside the rooms: the walls of the old porch reach a little way into the hall.
holes += [((X0 + 0.001, Y0 + 0.001, F - 0.02), (X1 - 0.001, Y1 - 0.001, H - 0.001)),
          ((PX0 + 0.001, PY0 + 0.001, F - 0.02), (X0 + 0.001, PY1 - 0.001, CEIL_PORCH - 0.001))]
parts = []
for part in building.parts:
    part = part.keep([i for i in range(len(part.t)) if part.texture(i) != 'corporate1'])  # the painted door
    for low, high in holes:
        part = cut.part(part, low, high)
    parts.append(part)
solid = building.collision
for low, high in [((-5.06, DOOR[0] - 0.08, F - 0.02), (-4.70, DOOR[1] + 0.08, F + 2.10))] + holes[1:]:
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------------------- the zone
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))
centre = p.world(((X0 + X1) / 2, (Y0 + Y1) / 2, 0))[0]
half_x, half_y = (X1 - X0) / 2 + 0.1, (Y1 - Y0) / 2 + 0.1
p.ini = '''[Indoor.CoastWatch]
; a shed of the farm that never had an enex; the box is turned with the shed
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Rotation=%.1f
NameText=Coast Watch Station
Sky=4
Windows=1
''' % (centre[0] - half_x, centre[1] - half_y, building.position[2] + F - 0.4, centre[0] + half_x, centre[1] + half_y,
       building.position[2] + H + 0.2, ANGLE)

# The radio of the kitchen, low. No neighbour has a station.
music.add(p, 'radio', (0.92, MID + 0.36, F + 1.33), 'WCTR', hours=(6, 23), volume=0.3, reach=10)

# ---------------------------------------------------------------------------------------------------------------- the people
G = F - 0.20
h = life.Home(p)
for name, x, y, z in (('street', -7.6, -4.92, G), ('step', -5.4, -4.92, F - 0.02), ('porch', -4.2, -4.92, F), ('hall', -2.2, -4.9, F),
                      ('hall_n', -1.05, -2.6, F), ('arch', 0.65, -3.65, F), ('watch', 1.6, -3.3, F), ('aisle', 2.0, -2.15, F),
                      ('by_board', 3.6, -2.1, F), ('by_desk', 5.0, -2.7, F), ('by_window', 4.9, -1.9, F), ('mid', 4.15, -3.6, F), ('by_radio', 4.35, -5.2, F),
                      ('k_door', -1.05, -1.0, F), ('west', -2.75, -0.8, F), ('kitchen', -2.65, 0.85, F), ('cook', -1.6, 0.9, F), ('head_w', -1.43, 1.0, F), ('head_e', -0.38, 0.95, F), ('corner', 0.75, 0.95, F),
                      ('bunk_o', 0.95, 0.1, F), ('bunk_i', 2.25, 0.1, F), ('bunk', 3.75, 0.1, F)):
    h.point(name, x, y, z)
h.link('street', 'step', 'porch', 'hall', 'hall_n', 'arch', 'watch', 'aisle', 'by_board', 'by_desk', 'by_window')
h.link('by_desk', 'mid', 'by_radio')
h.link('hall_n', 'k_door', 'west', 'kitchen', 'head_w', 'cook', 'head_e', 'corner', 'bunk_o', 'bunk_i', 'bunk')
for name, point, at, look, action, up in (
        ('desk', 'by_desk', (4.95, -3.90), (1, 0), 'at_table', 0.08),
        ('window', 'by_window', (5.30, -2.35), (1, -0.35), 'look', 0.0),
        ('radio', 'by_radio', (3.60, Y0 + 1.37), (0, -1), 'at_table', 0.08),
        ('board', 'by_board', (3.3, -1.9), (0, 1), 'look', 0.0),
        ('cook', 'cook', (-0.80, 1.20), (0, 1), 'stand', 0.0),
        ('sink', 'cook', (-2.40, 1.20), (0, 1), 'wash', 0.0),
        ('supper', 'head_w', (-1.88, 0.17), (1, 0), 'eat', 0.08),
        ('supper2', 'head_e', (0.13, 0.17), (-1, 0), 'eat', 0.08),
        ('bunk', 'bunk', (5.15, Y1 - 0.46), (0, -1), 'sleep_left', -0.19)):
    h.spot(name, point, at, look, action, F, up=up)
h.away_during('CPRACE')
h.away(-14.0, -24.0, G)
h.away(-17.0, 14.0, G)
h.person(157, 'woman', {6: 'sink', 7: 'board', 8: 'desk', 11: 'window', 12: 'cook', 13: 'supper', 14: 'out', 17: 'cook', 18: 'supper', 19: 'out'})
h.person(161, 'man', {0: 'desk', 2: 'window', 3: 'radio', 5: 'supper2', 6: 'bunk', 13: 'out', 16: 'radio', 18: 'supper2', 19: 'window', 22: 'radio'})

# ---------------------------------------------------------------------------------------------------------------- what must work
p.street = p.world((-7.6, -4.92, G + 0.4))[0]
p.opening((-4.99, DOOR[0], F - 0.005), (PX0, DOOR[1], F + 2.065), 0)
p.opening((6.50, WIN_E[0], SILL_E), (X1, WIN_E[1], HEAD_E), 0)
p.opening((6.50, WIN_B[0], SILL_B), (X1, WIN_B[1], HEAD_B), 0)
p.opening((OUT_W, WIN_W[0], SILL_W), (X0, WIN_W[1], HEAD_W), 0)
spot = lambda x, y: p.world((x, y, F + 0.1))[0]
p.goals = {'in the porch': spot(-4.2, -4.9), 'in the hall': spot(-1.2, -4.0), 'at the desk': spot(4.4, -3.2), 'at the radios': spot(4.4, -5.3),
           'at the barometer': spot(5.3, -2.3), 'at the pot': spot(-0.8, 0.9), 'at the sink': spot(-2.4, 0.9), 'at the bunks': spot(3.8, 0.1)}
eye = lambda x, y: p.world((x, y, F + 1.65))[0]
EYES = [eye(*v) for v in ((-4.3, -4.9), (-2.0, -4.9), (-0.4, -2.3), (1.4, -3.6), (4.6, -3.3), (5.2, -2.4), (2.0, -4.6), (-2.4, -0.4),
                          (-1.0, 1.0), (0.9, 0.2), (3.0, 0.1), (-4.4, -5.2))]

VIEWS = {  # name: (eye, target)
    'street': ((-19.0, -15.0, 3.6), (-4.0, -4.5, 3.0)),
    'sea': ((19.0, -12.0, 4.0), (4.0, -3.0, 2.0)),
    'door': ((-8.0, -5.2, F + 1.6), (-4.9, -4.8, F + 1.3)),
    'porch': ((-4.75, -4.9, F + 1.65), (-2.0, -5.0, F + 1.0)),
    'hall': ((-2.9, -1.9, F + 1.75), (-0.8, -6.3, F + 0.9)),
    'gear': ((-0.6, -2.6, F + 1.65), (-1.9, -6.3, F + 1.0)),
    'north': ((-1.8, -5.3, F + 1.7), (-0.2, -1.5, F + 0.9)),
    'gun': ((0.2, -4.2, F + 1.65), (-3.1, -2.6, F + 1.0)),
    'photos': ((-1.9, -5.4, F + 1.65), (0.6, -5.4, F + 1.4)),
    'arrive': ((0.0, -3.4, F + 1.65), (5.0, -4.0, F + 1.0)),
    'watch': ((1.1, -2.1, F + 2.0), (5.0, -5.2, F + 0.8)),
    'window': ((2.0, -3.4, F + 1.7), (6.4, -3.7, F + 1.3)),
    'radios': ((2.2, -3.4, F + 1.7), (3.9, -6.3, F + 0.9)),
    'flags': ((3.4, -4.4, F + 1.65), (0.7, -5.5, F + 1.3)),
    'board': ((3.0, -4.6, F + 1.65), (3.9, -1.5, F + 1.5)),
    'log': ((5.35, -3.92, F + 1.45), (5.95, -3.92, F + 0.76)),
    'model': ((1.7, -4.8, F + 1.75), (3.2, -3.3, F + 0.8)),
    'kitchen': ((-2.8, -1.1, F + 1.8), (0.2, 1.4, F + 0.8)),
    'table': ((1.2, 1.2, F + 1.8), (-1.6, -0.8, F + 0.6)),
    'bunks': ((2.0, 0.1, F + 1.7), (5.4, 0.3, F + 0.9)),
    'lockers': ((5.6, 0.0, F + 1.7), (2.2, 0.8, F + 0.9)),
}


def shot(name, size=(1600, 1000)):
    e, t = VIEWS[name]
    return scene.picture(p.things(), p.world(e)[0], p.world(t)[0], size, 60 if name in ('street', 'sea', 'log') else 75)


def plan():
    top = p.world((0.9, -2.1, F + 23))[0]
    return scene.picture(p.things(), top, p.world((0.91, -2.1, F))[0], (1600, 1400), 30, cut=p.building.position[2] + CEIL_PORCH - 0.1,
                         up=tuple(p.world((0, 1, 0))[0] - p.world((0, 0, 0))[0]), swings=p)


if __name__ == '__main__':
    folder = p.save()
    if 'pictures' not in sys.argv[1:]:
        problems = sets.clashes(p) + p.check(EYES) + h.check()
        print('\n'.join(problems) or 'every check passed')
        folder = p.save()
    print(folder)
    sheet_ = Image.new('RGB', (1600, 1500))
    for i, name in enumerate(('street', 'model', 'watch', 'hall', 'kitchen', 'bunks')):
        sheet_.paste(shot(name, (800, 500)), ((i % 2) * 800, (i // 2) * 500))
    sheet_.save(os.path.join(folder, 'progress.png'))
    plan().save(os.path.join(folder, 'plan.png'))
    if 'views' in sys.argv[1:]:
        os.makedirs(os.path.join(folder, 'views'), exist_ok=True)
        for name in VIEWS:
            shot(name).save(os.path.join(folder, 'views', name + '.png'))
        SHEET.save(os.path.join(folder, 'views', 'sheet_texture.png'))
        PHOTOS.save(os.path.join(folder, 'views', 'photos_texture.png'))
