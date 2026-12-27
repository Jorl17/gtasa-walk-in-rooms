"""Build the ice works of 1926, a wooden shed in the dry hills of Bone County where ice is still sold by the block.

The shed model des_westrn7_03 is on the map once. We replace its two painted doors with real ones and rebuild the front wall
around them with the boards of the shed. Inside, the loading floor with the chute is at the front, the brine tank is along the
west wall, the compressor with its flywheel is along the east wall, and the card table is in the middle. Behind a wall at the
back are the cold store (west) and the office (east).

All points are in the frame of the building, where the street door faces -y."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import col
import cut
import dff
import life
import moving
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('IceFactoryDesert', 'des_westrn7_03', (512.0, 1111.8), 100420)
building = p.building
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'IceFactoryDesert')

F = 0.54  # the floor height, just above the highest ground under the shed (0.53)
XW, XE, YF, YB = -3.25, 2.34, -3.30, 5.20  # inner faces of the outer walls
EAVE, RIDGE_X, RIDGE = 3.05, -0.43, 4.30  # the ceiling is just under the roof
OUTER, DOOR_Y = -3.516, -3.41  # the outer face of the front wall, and the plane of the doors
BIG = (-2.31, 0.04)  # the opening for the two loading doors
SMALL = (0.975, 1.865)  # the opening for the street door
BIG_TOP, SMALL_TOP = F + 2.16, F + 2.07
WALL = (2.95, 3.07)  # the wall to the back rooms
COLD_DOOR, OFFICE_DOOR = (-1.22, -0.32), (0.05, 0.98)
BACK_PART = (-0.19, -0.07)  # the wall between the cold store and the office


def ceiling(x):
    if x <= RIDGE_X:
        return EAVE + (RIDGE - EAVE) * (x - XW) / (RIDGE_X - XW)
    return EAVE + (RIDGE - EAVE) * (XE - x) / (XE - RIDGE_X)


# ---------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, seed=1, amount=6):
    noise = np.random.default_rng(seed).normal(0, amount, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image.convert('RGB')) + noise, 0, 255).astype(np.uint8))


def smooth_noise(size, cells, seed):
    """Soft spots between 0 and 1 that repeat at the edges."""
    rng = np.random.default_rng(seed)
    small = rng.random((cells, cells))
    big = Image.fromarray((np.tile(small, (3, 3)) * 255).astype(np.uint8)).resize((3 * size, 3 * size), Image.BICUBIC)
    return np.asarray(big.crop((size, size, 2 * size, 2 * size)), float) / 255


def boards(name, colour, seed, gap=(70, 62, 52), width=32, wear=26):
    """Upright planks that repeat at the edges, with worn paint."""
    rng = random.Random(seed)
    im = Image.new('RGB', (256, 256), colour)
    d = ImageDraw.Draw(im)
    for x in range(0, 256, width):
        shade = rng.randint(-12, 8)
        d.rectangle((x, 0, x + width - 1, 255), fill=tuple(int(np.clip(c + shade, 0, 255)) for c in colour))
        d.line((x, 0, x, 255), fill=gap, width=2)
        for _ in range(3):
            gx = x + rng.randint(5, width - 5)
            d.line((gx, 0, gx + rng.randint(-2, 2), 255), fill=tuple(c - 16 for c in colour), width=1)
        y = rng.randint(20, 230)
        for dx in (6, width - 7):
            d.ellipse((x + dx - 1, y, x + dx + 1, y + 2), fill=(80, 60, 45))
    spots = smooth_noise(256, 9, seed + 1)[..., None]
    a = np.asarray(im, float) - np.clip(spots - 0.45, 0, 1) * wear * 2 * np.array((0.7, 1.0, 1.2))
    out = grain(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), seed, 5)
    p.texture(name, out, plain=True)
    return out


boards('ic_white', (206, 210, 204), 3)
boards('ic_ceil', (150, 126, 98), 4, gap=(60, 46, 34), wear=18)
PLANK = boards('ic_plank', (168, 128, 86), 5, gap=(62, 44, 30), wear=22)


def sawdust_floor():
    rng = np.random.default_rng(7)
    planks = np.rot90(np.asarray(PLANK, float)) * 0.82
    dust = np.array((198, 166, 112), float)
    cover = np.clip((smooth_noise(256, 11, 8) * 0.5 + smooth_noise(256, 37, 9) * 0.5 - 0.2) * 1.1, 0.15, 0.85)[..., None]
    flecks = rng.random((256, 256))
    for name, a in (('ic_sawfloor', planks * (1 - cover) + dust * cover), ('ic_sawdust', np.tile(dust, (256, 256, 1)))):
        a = a + rng.normal(0, 7, (256, 256, 1))
        a[flecks > 0.965] = (222, 198, 148)
        a[flecks < 0.02] = (132, 100, 66)
        p.texture(name, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), plain=True)


sawdust_floor()


def ice(name, seed, alpha=104, frost=False):
    """Clear blue ice with cracks, bubbles and white edges. frost: the white crust of pipes and cans."""
    rng = random.Random(seed)
    size = 256
    n = smooth_noise(size, 6, seed)[..., None]
    base = np.array((150, 205, 236), float) + (n - 0.5) * np.array((70, 50, 30))
    a = np.dstack([base, np.full((size, size), alpha, float)])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for _ in range(7):  # cracks
        x, y = rng.randint(20, 236), rng.randint(20, 236)
        angle = rng.uniform(0, 6.28)
        for k in range(rng.randint(3, 6)):
            angle += rng.uniform(-0.9, 0.9)
            nx, ny = x + 17 * math.cos(angle), y + 17 * math.sin(angle)
            d.line((x, y, nx, ny), fill=(236, 248, 255, 190), width=2 if k < 2 else 1)
            x, y = nx, ny
    for _ in range(46):  # bubbles
        x, y, r = rng.randint(18, 238), rng.randint(18, 238), rng.choice((1, 2, 2, 3, 4, 6))
        d.ellipse((x - r, y - r, x + r, y + r), outline=(240, 250, 255, 200), width=1)
        d.point((x - r // 2, y - r // 2), fill=(255, 255, 255, 240))
    # White edges that fade to the inside, and a slanting glint.
    a = np.asarray(im, float)
    y, x = np.mgrid[0:size, 0:size]
    edge = np.clip(1 - np.minimum(np.minimum(x, size - 1 - x), np.minimum(y, size - 1 - y)) / 16, 0, 1)[..., None]
    glint = (np.clip(1 - np.abs((x + y) - 150) / 16, 0, 1) + np.clip(1 - np.abs((x + y) - 185) / 6, 0, 1))[..., None] * 0.5
    white = np.clip(edge ** 1.5 + glint, 0, 1)
    a = a * (1 - white) + np.array((244, 252, 255, 232)) * white
    p.texture(name, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), plain=True)


ice('ic_ice', 11)
rime = np.array((214, 232, 242), float) + (smooth_noise(128, 24, 12)[..., None] - 0.5) * 90
p.texture('ic_frost', grain(Image.fromarray(np.clip(rime, 0, 255).astype(np.uint8)), 13, 14), plain=True)

weave = Image.new('RGB', (128, 128), (168, 164, 158))
d = ImageDraw.Draw(weave)
for k in range(0, 128, 4):
    d.line((0, k, 127, k), fill=(140, 136, 130))
    d.line((k, 0, k, 127), fill=(182, 178, 170))
p.texture('ic_cloth', grain(weave, 14, 14), plain=True)
p.texture('ic_plain', grain(Image.new('RGB', (64, 64), (236, 234, 230)), 15, 5), plain=True)
straw = Image.new('RGB', (128, 128), (214, 186, 118))
d = ImageDraw.Draw(straw)
for k in range(0, 128, 6):
    d.line((0, k, 127, k), fill=(178, 148, 88), width=2)
    for x in range((k // 6) % 2 * 4, 128, 9):
        d.line((x, k, x + 3, k + 6), fill=(236, 212, 150), width=2)
p.texture('ic_straw', grain(straw, 16, 8), plain=True)

# Game pictures: a fish, a flower, playing cards.
fish = txd.decode(txd.find('fish3', 'fish1')).convert('RGBA')
p.texture('ic_fish', fish.crop(fish.getbbox()).resize((128, 128), Image.LANCZOS), plain=True)
flower = txd.decode(txd.find('csflower', 'cj_flower')).convert('RGBA')
p.texture('ic_flower', flower.crop(flower.getbbox()).resize((128, 128), Image.LANCZOS), plain=True)

# We put all signs and papers on one sheet of 1024 x 1024 to draw them in one call.
SHEET = {}
sheet = Image.new('RGB', (1024, 1024), (228, 218, 186))
draw = ImageDraw.Draw(sheet)


def cell(name, left, top, width, height, ground=(232, 224, 196)):
    SHEET[name] = (left, top, width, height)
    draw.rectangle((left, top, left + width - 1, top + height - 1), fill=ground)
    return left, top, width, height


def centred(x, y, words, face, fill, width):
    assert draw.textlength(words, font=face) <= width * 0.92, (words, 'runs over its paper')
    draw.text((x, y), words, font=face, fill=fill, anchor='mm')


BLUE, RED, INK = (26, 58, 98), (150, 40, 30), (40, 34, 30)
x, y, w, h = cell('sign', 0, 0, 672, 192, (222, 232, 236))
draw.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=BLUE, width=7)
centred(x + w / 2, y + 68, 'BASIN ICE WORKS', font(54, 'georgiab'), BLUE, w)
centred(x + w / 2, y + 140, 'ICE BY THE BLOCK - SINCE 1926', font(32, 'georgiab'), RED, w)

x, y, w, h = cell('prices', 672, 0, 352, 448, (232, 228, 210))
draw.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=BLUE, width=6)
centred(x + w / 2, y + 48, 'ICE BY WEIGHT', font(34, 'georgiab'), BLUE, w)
draw.line((x + 30, y + 76, x + w - 30, y + 76), fill=BLUE, width=3)
for i, (weight, price) in enumerate((('10 lb', '25c'), ('25 lb', '50c'), ('50 lb', '90c'), ('100 lb', '$1.60'), ('300 lb block', '$4.00'), ('Crushed, sack', '75c'))):
    draw.text((x + 30, y + 112 + 44 * i), weight, font=font(28, 'georgia'), fill=INK, anchor='lm')
    draw.text((x + w - 30, y + 112 + 44 * i), price, font=font(28, 'georgiab'), fill=INK, anchor='rm')
centred(x + w / 2, y + 384, 'Bring your own sack.', font(24, 'georgiai'), INK, w)
centred(x + w / 2, y + 414, 'No ice on credit.', font(24, 'georgiai'), INK, w)

x, y, w, h = cell('first', 0, 192, 384, 224, (214, 198, 156))
draw.ellipse((x + w / 2 - 8, y + 8, x + w / 2 + 8, y + 24), fill=(70, 60, 50))
centred(x + w / 2, y + 68, 'First block', font(46, 'Inkfree'), (44, 30, 30), w)
centred(x + w / 2, y + 122, 'June 3rd, 1926', font(40, 'Inkfree'), (44, 30, 30), w)
centred(x + w / 2, y + 180, 'NOT FOR SALE', font(36, 'Inkfree'), RED, w)

x, y, w, h = cell('photo_label', 384, 192, 256, 64)
centred(x + w / 2, y + 32, 'Opening day, 1926', font(28, 'Inkfree'), INK, w)

x, y, w, h = cell('joke', 384, 256, 288, 160, (236, 232, 214))
for i, line in enumerate(('Sitting near the ice', '5 cents an hour.', '(Neighbors: pay up.)')):
    centred(x + w / 2, y + 34 + 46 * i, line, font(28, 'Inkfree'), (30, 30, 70), w)


def thermometer(name, left, reading, note):
    x, y, w, h = cell(name, left, 448, 128, 448, (238, 236, 226))
    draw.rectangle((x + 4, y + 4, x + w - 5, y + h - 5), outline=(120, 90, 50), width=6)
    centred(x + w / 2, y + 30, '\u00b0F', font(30), INK, w)
    zero, step = y + 372, 2.4  # pixels for each degree
    for t in range(0, 130, 10):
        yy = zero - t * step
        draw.line((x + 70, yy, x + 88, yy), fill=INK, width=3)
        if t % 20 == 0:
            draw.text((x + 108, yy), str(t), font=font(18), fill=INK, anchor='mm')
    draw.rounded_rectangle((x + 46, y + 50, x + 62, zero + 20), 8, outline=(90, 90, 90), width=2)
    draw.rectangle((x + 50, zero - reading * step, x + 58, zero + 20), fill=(196, 30, 24))
    draw.ellipse((x + 40, zero + 12, x + 68, zero + 40), fill=(196, 30, 24))
    centred(x + w / 2, y + 428, note, font(19), INK, w)


thermometer('therm_out', 0, 114, 'OUTSIDE')
thermometer('therm_in', 128, 27, 'INSIDE')

x, y, w, h = cell('calendar', 256, 448, 224, 288, (236, 232, 220))
draw.rectangle((x, y, x + w - 1, y + 70), fill=BLUE)
centred(x + w / 2, y + 36, 'JULY 1992', font(30), (240, 240, 232), w)
for k in range(31):
    cx, cy = x + 24 + 29 * ((k + 3) % 7), y + 104 + 36 * ((k + 3) // 7)
    draw.text((cx, cy), str(k + 1), font=font(17, 'arial'), fill=INK, anchor='mm')
centred(x + w / 2, y + 268, 'Basin Ice Works', font(20, 'georgiai'), INK, w)

x, y, w, h = cell('ledger', 480, 448, 352, 240, (230, 224, 200))
draw.line((x + w / 2, y, x + w / 2, y + h), fill=(120, 100, 76), width=4)
for k in range(40, h, 26):
    draw.line((x + 8, y + k, x + w - 8, y + k), fill=(150, 168, 190))
hand = font(17, 'Inkfree')
for i, line in enumerate(('Motel  200 lb', 'Diner  100 lb', 'Bait man  50 lb', 'Mrs. Ortega 10 lb', 'Sheriff  25 lb', 'Diner  100 lb')):
    draw.text((x + 12, y + 30 + 26 * i), line, font=hand, fill=(34, 36, 80), anchor='lm')
    draw.text((x + w / 2 + 12, y + 30 + 26 * i), ('paid', 'paid', 'owes 90c', 'paid', 'paid', 'paid')[i], font=hand, fill=(34, 36, 80), anchor='lm')

x, y, w, h = cell('gauge', 832, 448, 160, 160, (236, 234, 224))
draw.ellipse((x + 4, y + 4, x + w - 5, y + h - 5), outline=(120, 90, 50), width=10)
for k in range(9):
    a = math.radians(210 - 30 * k)
    draw.line((x + 80 + 52 * math.cos(a), y + 80 - 52 * math.sin(a), x + 80 + 64 * math.cos(a), y + 80 - 64 * math.sin(a)), fill=(30, 30, 30), width=4)
draw.line((x + 80, y + 80, x + 114, y + 46), fill=(180, 28, 20), width=6)
draw.ellipse((x + 72, y + 72, x + 88, y + 88), fill=(40, 40, 40))
centred(x + w / 2, y + 116, 'PSI', font(22), INK, w)

x, y, w, h = cell('scale', 256, 736, 192, 192, (236, 234, 224))      # the dial of the spring scales
draw.ellipse((x + 4, y + 4, x + w - 5, y + h - 5), outline=(120, 90, 50), width=12)
for k in range(11):
    a = math.radians(240 - 30 * k)
    draw.line((x + 96 + 70 * math.cos(a), y + 96 - 70 * math.sin(a), x + 96 + 80 * math.cos(a), y + 96 - 80 * math.sin(a)), fill=(30, 30, 30), width=4)
    draw.text((x + 96 + 52 * math.cos(a), y + 96 - 52 * math.sin(a)), str(10 * k), font=font(17), fill=INK, anchor='mm')
draw.line((x + 96, y + 96, x + 140, y + 71), fill=(180, 28, 20), width=6)
draw.ellipse((x + 86, y + 86, x + 106, y + 106), fill=(40, 40, 40))
draw.text((x + 96, y + 128), 'lb', font=font(26), fill=INK, anchor='mm')

x, y, w, h = cell('dial', 832, 624, 160, 80, (206, 176, 112))
for k in range(11):
    draw.line((x + 14 + 13 * k, y + 16, x + 14 + 13 * k, y + 40 - 8 * (k % 2)), fill=(50, 36, 20), width=3)
draw.line((x + 98, y + 10, x + 98, y + 52), fill=(170, 30, 24), width=4)
centred(x + w / 2, y + 64, '88  98  108', font(18), (50, 36, 20), w)


def paste_card(name, left, archive, texture):
    cell(name, left, 736, 96, 144)
    sheet.paste(txd.decode(txd.find(archive, texture)).convert('RGB').resize((96, 144), Image.LANCZOS), (left, 736))


paste_card('card_a', 480, 'csplaycards01', 'cscard04')
paste_card('card_k', 576, 'cscard', 'cscard01')
paste_card('card_9', 672, 'csplaycards01', 'cscard06')
paste_card('card_back', 768, 'cscard', 'deck_cards')

# A brown photo of this very shed, for the office.
photo = pictures.photo(p.world((-7.5, -13.0, 2.6))[0], p.world((0.0, -1.0, 2.2))[0], size=(256, 192), old=True, lod=True)
cell('photo', 0, 896, 256, 128)
sheet.paste(photo.crop((0, 32, 256, 160)), (0, 896))
p.texture('ic_sheet', sheet)


def uv_of(name):
    x, y, w, h = SHEET[name]
    return ((x + 1) / 1024, (y + 1) / 1024, (x + w - 1) / 1024, (y + h - 1) / 1024)


# ---------------------------------------------------------------------------------------------- the outside of the shed
def front_of_building():
    """Return the shed parts with openings in the front wall where the painted doors are, with the texture and light of the old wall."""
    q = building.parts[0]
    tri = q.v[q.t]
    names = [q.texture(i) for i in range(len(q.t))]
    front = [i for i in range(len(q.t)) if names[i] == 'des_woodslats1' and np.ptp(tri[i][:, 1]) < 0.05 and tri[i][:, 1].max() < -3.45]
    recess = [i for i in range(len(q.t)) if tri[i][:, 1].min() > -3.54 and tri[i][:, 1].max() < -3.34 and tri[i][:, 2].max() < 3.0
              and tri[i][:, 0].min() > BIG[0] - 0.1 and tri[i][:, 0].max() < SMALL[1] + 0.1]
    drop = set(front) | set(recess) | {i for i in range(len(q.t)) if names[i] in ('des_adobedoor3', 'sjmbigold5')}
    # The picture and the light of the old wall, as a plane over x and z.
    ids = sorted({int(k) for i in front for k in q.t[i]})
    basis = np.c_[q.v[ids][:, 0], q.v[ids][:, 2], np.ones(len(ids))]
    fit = lambda values: np.linalg.lstsq(basis, np.asarray(values, float)[ids], rcond=None)[0]
    uv_m, day_m, night_m = fit(q.uv), fit(q.day), fit(q.night)
    corners, faces = [], []

    # Use the corners of the old wall, so that there is no slit at the side walls.
    old = q.v[ids]
    east, foot, top = old[:, 0].max(), old[old[:, 2] < 0.1], old[old[:, 2] > 3.4]

    def left(z):
        x0, x1 = foot[:, 0].min(), top[:, 0].min()
        return x0 + (x1 - x0) * z / top[:, 2].max()

    def quad(x0, x1, z0, z1, x0_top=None):
        base = len(corners)
        corners.extend([(x0, OUTER, z0), (x1, OUTER, z0), (x1, OUTER, z1), (x0 if x0_top is None else x0_top, OUTER, z1)])
        faces.extend([(base, base + 1, base + 2), (base, base + 2, base + 3)])

    for z0, z1, spans in ((0.0, SMALL_TOP, ((None, BIG[0]), (BIG[1], SMALL[0]), (SMALL[1], east))),
                          (SMALL_TOP, BIG_TOP, ((None, BIG[0]), (BIG[1], east))),
                          (BIG_TOP, 3.45, ((None, east),))):
        for a, b in spans:
            if a is None:
                quad(left(z0), b, z0, z1, left(z1))
            else:
                quad(a, b, z0, z1)
    v = np.array(corners, float)
    at = np.c_[v[:, 0], v[:, 2], np.ones(len(v))]
    n = len(q.v)
    q_new = q.keep([i for i in range(len(q.t)) if i not in drop])
    material = next(k for k, m in enumerate(q_new.materials) if m['texture'] == 'des_woodslats1')
    add = dff.Part(v, np.array(faces), np.full(len(faces), material), q_new.materials, at @ uv_m, np.tile((0.0, -1.0, 0.0), (len(v), 1)),
                   np.clip(at @ day_m, 0, 255).astype(np.uint8), np.clip(at @ night_m, 0, 255).astype(np.uint8), flags=q_new.flags)
    merged = dff.merge([q_new, add])
    merged.extension, merged.render = q.extension, q.render
    return [merged] + list(building.parts[1:])


solid = building.collision
for low, high in (((XW - 0.02, YF - 0.02, 0.02), (XE + 0.02, YB + 0.02, 3.1)),
                  ((BIG[0], -3.75, 0.02), (BIG[1], -3.2, BIG_TOP)), ((SMALL[0], -3.75, 0.02), (SMALL[1], -3.2, SMALL_TOP))):
    solid = cut.collision(solid, low, high)
# Collision for the sides of the two passages, so that nobody can walk into the wall.
for a, b in ((BIG[0] - 0.06, BIG[0]), (BIG[1], SMALL[0]), (SMALL[1], SMALL[1] + 0.06)):
    side = cut.frame((a, OUTER, F - 0.04), (b, YF, BIG_TOP), 1, 'des_woodslats1')
    solid.add_faces(side.v, side.t, int(solid.mat[0]))
p.change_building(front_of_building(), solid)

# ---------------------------------------------------------------------------------------------- our own models
kit = sets.Set(p, 'works', (0, 0, 0), -90, 26)  # with this yaw, the points of the set are points of the building
m = kit.mesh
glassy = sets.Set(p, 'ice', (0, 0, 0), -90, 27)
g = glassy.mesh
rnd = random.Random(1926)
WOOD, STEEL = sets.WOOD, sets.STEEL
for name in (WOOD, STEEL):
    kit.texture(name)


def box(low, high, texture=WOOD, colour=(255, 255, 255), solid=False, tile=1.0, **more):
    m.box(low, high, texture, colour, tile, solid, **more)


def rod(a, b, r, colour=(255, 255, 255), texture=STEEL, sides=6, **more):
    m.rod(tuple(a), tuple(b), r, texture, colour, sides=sides, **more)


def pipe(points, radius, texture=STEEL, colour=(255, 255, 255), sides=6):
    for a, b in zip(points, points[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        along = (b - a) / max(np.linalg.norm(b - a), 1e-6) * radius * 0.7  # we lengthen each piece by this to close the bends
        m.rod(tuple(a - along), tuple(b + along), radius, texture, colour, sides=sides, caps=False)


def disc(c, radius, texture, colour=(255, 255, 255), sides=10, axis=2, way=1, mesh=None):
    a, b = [k for k in range(3) if k != axis]
    ring = []
    for k in range(sides):
        q = list(c)
        q[a] += radius * math.cos(k * 2 * math.pi / sides)
        q[b] += radius * math.sin(k * 2 * math.pi / sides)
        ring.append(q)
    n = [0, 0, 0]
    n[axis] = way
    (mesh or m).face(ring, n, texture, colour, 0.6)


def paper(name, middle, facing, width, height, mesh=None, lean=0.0):
    """A picture of the sheet, upright, seen from `facing` degrees (0 is +x)."""
    a = math.radians(facing)
    out = np.array((math.cos(a), math.sin(a), 0.0))
    right = np.array((-out[1], out[0], 0.0))
    middle = np.asarray(middle, float)
    up = np.array((0, 0, height / 2)) - out * lean / 2
    q = [middle - right * width / 2 - up, middle + right * width / 2 - up, middle + right * width / 2 + up, middle - right * width / 2 + up]
    u0, v0, u1, v1 = uv_of(name)
    uv = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
    if name in ('gauge', 'scale'):          # round dials
        ring = [(0.95 * math.cos(k * math.pi / 6), 0.95 * math.sin(k * math.pi / 6)) for k in range(12)]
        q = [middle + right * x * width / 2 + (0, 0, y * height / 2) for x, y in ring]
        uv = [((u0 + u1) / 2 + x * (u1 - u0) / 2, (v0 + v1) / 2 - y * (v1 - v0) / 2) for x, y in ring]
    (mesh or m).face(q, out, 'ic_sheet', uv=uv, light=1.0)


def lying(name, x, y, z, width, depth, turn=0.0):
    """A paper of the sheet that lies flat. turn 0: read by someone who looks towards +y."""
    a = math.radians(turn)
    right, up = np.array((math.cos(a), math.sin(a), 0)) * width / 2, np.array((-math.sin(a), math.cos(a), 0)) * depth / 2
    c = np.array((x, y, z), float)
    u0, v0, u1, v1 = uv_of(name)
    m.face([c - right - up, c + right - up, c + right + up, c - right + up], (0, 0, 1), 'ic_sheet', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


# ---- floor, walls and ceiling
def flat_face(mesh, points, normal, texture, tile=1.6, light=None, colour=(255, 255, 255)):
    mesh.face(points, normal, texture, colour, tile, light=light)


flat_face(m, [(XW, YF, F), (XE, YF, F), (XE, YB, F), (XW, YB, F)], (0, 0, 1), 'ic_sawfloor', 1.9)
m.solid((XW, YF, F - 0.3), (XE, YB, F))
# The thresholds of the two doors.
for a, b in (BIG, SMALL):
    box((a, OUTER, F - 0.3), (b, YF, F + 0.004), 'ic_plain', (112, 104, 94), solid=True, tile=1.2)

for x, way in ((XW, 1), (XE, -1)):
    flat_face(m, [(x, YF, F), (x, YB, F), (x, YB, EAVE), (x, YF, EAVE)], (way, 0, 0), 'ic_white', light=0.9)
    m.solid((x - 0.12 if way > 0 else x, YF, F), (x if way > 0 else x + 0.12, YB, EAVE))


def gable_wall(y, x0, x1, way, holes=(), texture='ic_white', light=0.93):
    """A wall across the shed up to the sloping ceiling. holes: (from, to, top)."""
    cuts = sorted({x0, x1} | {v for h in holes for v in h[:2] if x0 < v < x1} | ({RIDGE_X} if x0 < RIDGE_X < x1 else set()))
    for a, b in zip(cuts, cuts[1:]):
        low = next((h[2] for h in holes if h[0] <= (a + b) / 2 <= h[1]), F)
        m.face([(a, y, low), (b, y, low), (b, y, ceiling(b)), (a, y, ceiling(a))], (0, way, 0), texture, (255, 255, 255), 1.6, light=light)


front_holes = ((*BIG, BIG_TOP), (*SMALL, SMALL_TOP))
gable_wall(YF, XW, XE, 1, front_holes)
gable_wall(YB, XW, XE, -1)
m.solid((XW, YB, F), (XE, YB + 0.12, EAVE + 0.5))
for a, b, low in ((XW, BIG[0], F), (BIG[1], SMALL[0], F), (SMALL[1], XE, F), (*BIG, BIG_TOP), (*SMALL, SMALL_TOP)):
    m.solid((a, YF - 0.1, low), (b, YF, EAVE))
for (a, b), top in ((BIG, BIG_TOP), (SMALL, SMALL_TOP)):  # the four sides of the passages
    for x, way in ((a, 1), (b, -1)):
        m.face([(x, OUTER, F), (x, YF, F), (x, YF, top), (x, OUTER, top)], (way, 0, 0), 'ic_plank', (200, 180, 160), 1.2)
    m.face([(a, OUTER, top), (b, OUTER, top), (b, YF, top), (a, YF, top)], (0, 0, -1), 'ic_plank', (170, 150, 130), 1.2)
    for x0, x1 in ((a - 0.09, a), (b, b + 0.09)):
        box((x0, YF, F), (x1, YF + 0.025, top + 0.09), 'ic_plank', (150, 120, 92))
    box((a, YF, top), (b, YF + 0.025, top + 0.09), 'ic_plank', (150, 120, 92))
for xa, xb in ((XW, RIDGE_X), (RIDGE_X, XE)):
    m.face([(xa, YF, ceiling(xa)), (xb, YF, ceiling(xb)), (xb, YB, ceiling(xb)), (xa, YB, ceiling(xa))],
           ((RIDGE - EAVE) if xa == XW else -(RIDGE - EAVE), 0, -3.0), 'ic_ceil', (255, 255, 255), 2.0, light=0.82)
# Beams: the ridge, two tie beams, and posts on the walls.
box((RIDGE_X - 0.08, YF, RIDGE - 0.15), (RIDGE_X + 0.08, WALL[0], RIDGE - 0.02), colour=(120, 92, 66))
for y in (-1.75, 1.95):
    box((XW, y - 0.07, EAVE - 0.1), (XE, y + 0.07, EAVE + 0.06), colour=(128, 98, 70))
    rod((RIDGE_X, y, EAVE), (RIDGE_X, y, RIDGE - 0.1), 0.05, (128, 98, 70), WOOD, 4, caps=False)
for y in (-1.75, 0.15, 1.95):
    for x0, x1 in ((XW, XW + 0.06), (XE - 0.06, XE)):
        box((x0, y - 0.07, F), (x1, y + 0.07, EAVE), colour=(132, 102, 74))

# ---- the wall to the back rooms
back_holes = ((*COLD_DOOR, F + 2.07), (*OFFICE_DOOR, F + 2.07))
gable_wall(WALL[0], XW, XE, -1, back_holes)
gable_wall(WALL[1], XW, BACK_PART[0], 1, back_holes)
gable_wall(WALL[1], BACK_PART[1], XE, 1, back_holes)
for a, b, low in ((XW, COLD_DOOR[0], F), (COLD_DOOR[1], OFFICE_DOOR[0], F), (OFFICE_DOOR[1], XE, F),
                  (*COLD_DOOR, F + 2.07), (*OFFICE_DOOR, F + 2.07)):
    m.solid((a, WALL[0], low), (b, WALL[1], EAVE + 0.4))
for (a, b), thick in ((COLD_DOOR, 0.07), (OFFICE_DOOR, 0.02)):
    for x, way in ((a, 1), (b, -1)):
        m.face([(x, WALL[0], F), (x, WALL[1], F), (x, WALL[1], F + 2.07), (x, WALL[0], F + 2.07)], (way, 0, 0), WOOD, (130, 100, 72), 1.0)
    m.face([(a, WALL[0], F + 2.07), (b, WALL[0], F + 2.07), (b, WALL[1], F + 2.07), (a, WALL[1], F + 2.07)], (0, 0, -1), WOOD, (110, 84, 62), 1.0)
    for y0, y1 in ((WALL[0] - thick, WALL[0]), (WALL[1], WALL[1] + 0.02)):  # the thick frames
        for x0, x1 in ((a - 0.09, a), (b, b + 0.09)):
            box((x0, y0, F), (x1, y1, F + 2.16), colour=(118, 90, 64))
        box((a, y0, F + 2.07), (b, y1, F + 2.16), colour=(118, 90, 64))
x0, x1 = BACK_PART
for x, way in ((x0, -1), (x1, 1)):
    m.face([(x, WALL[1], F), (x, YB, F), (x, YB, ceiling(x)), (x, WALL[1], ceiling(x))], (way, 0, 0), 'ic_white', (255, 255, 255), 1.6, light=0.88)
m.solid((x0, WALL[1], F), (x1, YB, EAVE + 0.4))

# The thick door of the cold store stands open, flat against the wall, with its iron straps and its lever.
DX0, DX1, DY = -2.24, -1.33, WALL[0] - 0.13
box((DX0, DY, F + 0.02), (DX1, WALL[0] - 0.03, F + 2.06), 'ic_plank', (214, 190, 160), solid=True, tile=1.2)
for z in (F + 0.35, F + 1.72):
    box((DX0 + 0.3, DY - 0.012, z), (DX1 + 0.09, DY, z + 0.07), STEEL, (66, 62, 60))
    rod((DX1 + 0.09, DY - 0.01, z - 0.02), (DX1 + 0.09, DY - 0.01, z + 0.09), 0.02, (50, 48, 46))
box((DX0 + 0.04, DY - 0.015, F + 1.02), (DX0 + 0.14, DY, F + 1.24), STEEL, (60, 58, 56))
rod((DX0 + 0.09, DY - 0.05, F + 1.13), (DX0 + 0.42, DY - 0.05, F + 1.24), 0.018, (188, 188, 192))
rod((DX0 + 0.09, DY, F + 1.13), (DX0 + 0.09, DY - 0.06, F + 1.13), 0.025, (80, 78, 76))
rod((DX0 + 0.42, DY - 0.05, F + 1.24), (DX0 + 0.47, DY - 0.05, F + 1.256), 0.03, (150, 40, 30))


# ---- the street doors (kit/doors.py)
p.door('barn', (BIG[0] - 0.03, DOOR_Y, F), 0)
p.door('barn', (BIG[1] + 0.03, DOOR_Y, F), 180)
p.door('dark', (SMALL[1] + 0.03, DOOR_Y, F), 180)


# ---- ice
def block(x0, y0, z0, x1, y1, z1, slope=0.0, solid=False, colour=(255, 255, 255)):
    """A block of clear ice. slope: how much higher its +y end is than its -y end."""
    c = lambda x, y, z: (x, y, z + (slope if y == y1 else 0.0))
    for pts, n in (([c(x0, y0, z0), c(x1, y0, z0), c(x1, y0, z1), c(x0, y0, z1)], (0, -1, 0)),
                   ([c(x1, y1, z0), c(x0, y1, z0), c(x0, y1, z1), c(x1, y1, z1)], (0, 1, 0)),
                   ([c(x0, y1, z0), c(x0, y0, z0), c(x0, y0, z1), c(x0, y1, z1)], (-1, 0, 0)),
                   ([c(x1, y0, z0), c(x1, y1, z0), c(x1, y1, z1), c(x1, y0, z1)], (1, 0, 0)),
                   ([c(x0, y0, z1), c(x1, y0, z1), c(x1, y1, z1), c(x0, y1, z1)], (0, 0, 1))):
        g.face(pts, n, 'ic_ice', colour, fit=True, light=1.12)
    if solid:
        g.solid((x0, y0, z0), (x1, y1, z1 + slope))


def frozen(name, x, y, z, w, h):
    """A picture of the game inside a block, seen from +x and from -x."""
    for way in (1, -1):
        q = [(x, y - way * w / 2, z - h / 2), (x, y + way * w / 2, z - h / 2), (x, y + way * w / 2, z + h / 2), (x, y - way * w / 2, z + h / 2)]
        g.face(q, (way, 0, 0), name, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.1)


# ---- the chute from the tank down to the loading doors, with three blocks to look at
CX0, CX1 = -2.86, -2.24
CY0, CY1 = -2.02, -0.55
CZ0, CZ1 = F + 0.56, F + 0.82
rise = lambda y: CZ0 + (CZ1 - CZ0) * (y - CY0) / (CY1 - CY0)
m.face([(CX0, CY0, CZ0), (CX1, CY0, CZ0), (CX1, CY1, CZ1), (CX0, CY1, CZ1)], (0, 0, 1), 'ic_plank', (214, 186, 150), 1.0)
m.face([(CX0, CY0, CZ0 - 0.03), (CX1, CY0, CZ0 - 0.03), (CX1, CY1, CZ1 - 0.03), (CX0, CY1, CZ1 - 0.03)], (0, 0, -1), 'ic_plank', (130, 110, 90), 1.0)
for x in (CX0, CX1 - 0.035):
    for xx, way in ((x, -1), (x + 0.035, 1)):
        m.face([(xx, CY0, CZ0 - 0.04), (xx, CY1, CZ1 - 0.04), (xx, CY1, CZ1 + 0.06), (xx, CY0, CZ0 + 0.06)], (way, 0, 0), WOOD, (156, 118, 82), 1.0)
    m.face([(x, CY0, CZ0 + 0.06), (x + 0.035, CY0, CZ0 + 0.06), (x + 0.035, CY1, CZ1 + 0.06), (x, CY1, CZ1 + 0.06)], (0, 0, 1), WOOD, (176, 138, 98), 1.0)
for y in (CY0 + 0.08, CY1 - 0.12):
    for x in (CX0 + 0.04, CX1 - 0.04):
        box((x - 0.035, y - 0.035, F), (x + 0.035, y + 0.035, rise(y) - 0.03), colour=(128, 96, 68))
    box((CX0 + 0.04, y - 0.02, F + 0.2), (CX1 - 0.04, y + 0.02, F + 0.26), colour=(128, 96, 68))
box((CX0, CY0 - 0.04, CZ0 - 0.05), (CX1, CY0, CZ0 + 0.08), colour=(120, 88, 60))  # the stop at the low end
m.solid((CX0, CY0 - 0.05, F), (CX1, CY1, CZ1 + 0.3))
BX0, BX1, TALL = CX0 + 0.14, CX1 - 0.14, 0.33
slots = [(-1.95, -1.58), (-1.49, -1.12), (-1.03, -0.66)]
for y0, y1 in slots:
    block(BX0, y0, rise(y0) + 0.006, BX1, y1, rise(y0) + TALL, slope=rise(y1) - rise(y0))
middle = lambda s: ((BX0 + BX1) / 2, (s[0] + s[1]) / 2, rise((s[0] + s[1]) / 2) + 0.165)
# Somebody's reading glasses in the front block.
gx, gy, gz = middle(slots[0])
for side in (-1, 1):
    ring = [(gx + 0.02, gy + side * 0.062 + 0.05 * math.cos(k * math.pi / 5), gz + 0.034 * math.sin(k * math.pi / 5)) for k in range(11)]
    for a, b in zip(ring, ring[1:]):
        rod(a, b, 0.006, (30, 24, 22), sides=4, caps=False)
    rod((gx + 0.02, gy + side * 0.112, gz + 0.008), (gx - 0.09, gy + side * 0.135, gz - 0.02), 0.005, (30, 24, 22), sides=4)
rod((gx + 0.02, gy - 0.014, gz + 0.012), (gx + 0.02, gy + 0.014, gz + 0.012), 0.005, (30, 24, 22), sides=4)
fx, fy, fz = middle(slots[1])
frozen('ic_fish', fx + 0.02, fy, fz, 0.27, 0.21)
fx, fy, fz = middle(slots[2])
frozen('ic_flower', fx + 0.02, fy, fz + 0.02, 0.21, 0.21)
rod((fx + 0.02, fy, fz - 0.07), (fx + 0.02, fy + 0.03, fz - 0.14), 0.007, (70, 120, 50), sides=4)

# ---- the brine tank with its rows of can lids
TX0, TX1, TY0, TY1, TZ = XW, -1.55, -0.55, 2.72, F + 0.82
box((TX0, TY0, F), (TX1, TY1, TZ - 0.03), 'ic_plank', (178, 150, 122), solid=True, skip='Zx', tile=1.2)
for z in (F + 0.14, F + 0.62):  # iron bands
    box((TX1, TY0 - 0.012, z), (TX1 + 0.012, TY1, z + 0.05), STEEL, (78, 70, 66), skip='x')
    box((TX0, TY0 - 0.012, z), (TX1, TY0, z + 0.05), STEEL, (78, 70, 66), skip='Y')
box((TX0, TY0, TZ - 0.03), (TX1, TY1, TZ), colour=(150, 118, 86))
COLS, ROWS = 3, 7
LW, LD = (TX1 - TX0 - 0.1) / COLS, (TY1 - TY0 - 0.1) / ROWS
GONE = (2, 4)  # the can that hangs on the hoist
for i in range(COLS):
    for j in range(ROWS):
        x, y = TX0 + 0.05 + LW * i, TY0 + 0.05 + LD * j
        if (i, j) == GONE:  # the open well with the brine
            box((x + 0.05, y + 0.05, TZ + 0.002), (x + LW - 0.05, y + LD - 0.05, TZ + 0.006), 'ic_plain', (40, 92, 96), skip='z')
            continue
        box((x + 0.02, y + 0.02, TZ), (x + LW - 0.02, y + LD - 0.02, TZ + 0.035), colour=(196 - 14 * ((i + j) % 2), 158, 112), skip='z')
        rod((x + LW / 2 - 0.08, y + LD / 2, TZ + 0.035), (x + LW / 2 - 0.08, y + LD / 2, TZ + 0.075), 0.009, (90, 88, 86), sides=4, caps=False)
        rod((x + LW / 2 + 0.08, y + LD / 2, TZ + 0.035), (x + LW / 2 + 0.08, y + LD / 2, TZ + 0.075), 0.009, (90, 88, 86), sides=4, caps=False)
        rod((x + LW / 2 - 0.085, y + LD / 2, TZ + 0.075), (x + LW / 2 + 0.085, y + LD / 2, TZ + 0.075), 0.011, (120, 118, 114), sides=4)

# ---- the chain hoist on its beam, with a frosted can just out of the brine
HX = TX0 + 0.05 + LW * (GONE[0] + 0.5)
HY = TY0 + 0.05 + LD * (GONE[1] + 0.5)
box((HX - 0.06, YF, 3.16), (HX + 0.06, WALL[0], 3.3), colour=(104, 80, 58))
box((HX - 0.09, HY - 0.08, 3.08), (HX + 0.09, HY + 0.08, 3.16), STEEL, (60, 58, 58))  # the trolley
disc((HX, HY - 0.085, 2.98), 0.11, STEEL, (150, 80, 44), 12, axis=1, way=-1)
disc((HX, HY + 0.085, 2.98), 0.11, STEEL, (150, 80, 44), 12, axis=1, way=1)
rod((HX, HY - 0.08, 2.98), (HX, HY + 0.08, 2.98), 0.09, (110, 64, 40), sides=10, caps=False)
CAN0, CAN1 = TZ + 0.14, TZ + 0.98
box((HX - 0.17, HY - 0.11, CAN0), (HX + 0.17, HY + 0.11, CAN1), 'ic_frost', (236, 244, 250))
box((HX - 0.18, HY - 0.12, CAN1), (HX + 0.18, HY + 0.12, CAN1 + 0.04), STEEL, (130, 132, 136))
for sx in (-0.14, 0.14):
    rod((HX + sx, HY, CAN1 + 0.04), (HX, HY, CAN1 + 0.3), 0.009, (70, 68, 66), sides=4, caps=False)
rod((HX, HY, CAN1 + 0.3), (HX, HY, 2.9), 0.012, (90, 88, 86), sides=4, caps=False)
for dx in (0.09, 0.13):  # the hand chain that hangs in a loop beside the tank
    rod((HX + 0.02, HY - 0.085, 3.0), (TX1 + dx, HY - 0.3, F + 1.25), 0.007, (120, 118, 116), sides=4, caps=False)
rod((TX1 + 0.09, HY - 0.3, F + 1.25), (TX1 + 0.13, HY - 0.3, F + 1.25), 0.007, (120, 118, 116), sides=4)
m.solid((HX - 0.2, HY - 0.13, CAN0), (HX + 0.2, HY + 0.13, CAN1 + 0.1))


# ---- tongs, saws and picks on the wall above the tank
def on_wall(y, z, d=0.02):
    return (XW + d, y, z)


box((XW, -0.45, F + 1.93), (XW + 0.035, 2.55, F + 2.02), colour=(128, 96, 68))


def tongs(y):
    for side in (-1, 1):
        pts = [on_wall(y - side * 0.07, F + 1.97, 0.05), on_wall(y + side * 0.012, F + 1.72, 0.05), on_wall(y + side * 0.17, F + 1.5, 0.05),
               on_wall(y + side * 0.14, F + 1.33, 0.05), on_wall(y + side * 0.07, F + 1.28, 0.05)]
        pipe(pts, 0.013, STEEL, (52, 50, 50), 4)
    rod(on_wall(y - 0.02, F + 1.72, 0.07), on_wall(y + 0.02, F + 1.72, 0.07), 0.02, (150, 148, 144))


def saw(y, length=0.82):
    top = F + 1.93
    handle = (170, 128, 84)
    rod(on_wall(y - 0.11, top - 0.04, 0.05), on_wall(y + 0.11, top - 0.04, 0.05), 0.022, handle, WOOD)
    blade = [on_wall(y - 0.07, top - 0.05, 0.04), on_wall(y + 0.07, top - 0.05, 0.04), on_wall(y + 0.025, top - length, 0.04), on_wall(y - 0.025, top - length, 0.04)]
    m.face(blade, (1, 0, 0), STEEL, (196, 202, 208), 0.6)
    for k in range(9):  # the big teeth of an ice saw
        z0, z1 = top - 0.12 - k * (length - 0.14) / 9, top - 0.12 - (k + 1) * (length - 0.14) / 9
        edge = lambda z: y + 0.07 - 0.045 * (top - 0.05 - z) / (length - 0.05)
        m.face([on_wall(edge(z0), z0, 0.04), on_wall(edge(z1) + 0.045, z1, 0.04), on_wall(edge(z1), z1, 0.04)], (1, 0, 0), STEEL, (196, 202, 208), 0.6)


tongs(-0.2)
saw(0.3)
tongs(0.85)
saw(1.4, 0.72)
tongs(1.95)
rod(on_wall(2.38, F + 1.95, 0.05), on_wall(2.38, F + 1.45, 0.05), 0.022, (170, 128, 84), WOOD)
rod(on_wall(2.38, F + 1.45, 0.05), on_wall(2.38, F + 1.22, 0.05), 0.012, (160, 160, 164), end_radius=0.002)

# ---- frost on the pipes: from the compressor along the wall to the tank
for z, r in ((F + 2.3, 0.05), (F + 2.14, 0.035)):
    pipe([(2.08, 2.15, F + 0.92), (2.08, 2.15, z), (2.08, WALL[0] - 0.12, z), (-2.75, WALL[0] - 0.12, z), (-2.75, 2.45, z), (-2.75, 2.45, TZ)], r, 'ic_frost', sides=7)
for x in (-2.3, -0.9, 0.6):
    box((x - 0.02, WALL[0] - 0.17, F + 2.08), (x + 0.02, WALL[0], F + 2.36), STEEL, (80, 76, 72))
for k in range(16):  # icicles under the lower pipe
    x = -2.5 + 0.27 * k + rnd.uniform(-0.05, 0.05)
    g.rod((x, WALL[0] - 0.12, F + 2.11), (x, WALL[0] - 0.12, F + 2.11 - rnd.uniform(0.04, 0.13)), 0.012, 'ic_frost', (235, 248, 255), sides=4, caps=False, end_radius=0.001)

# ---- the compressor along the east wall
GREEN, IRON = (74, 108, 86), (62, 60, 58)
box((1.5, 0.62, F), (XE - 0.02, 2.62, F + 0.14), 'ic_plain', (132, 128, 122), solid=True)
box((1.93, 0.95, F + 0.14), (2.3, 1.55, F + 0.96), STEEL, GREEN)  # the bed with the bearing
rod((1.55, 1.25, F + 0.8), (1.93, 1.25, F + 0.8), 0.045, (170, 170, 176), sides=8)
box((1.82, 1.1, F + 0.62), (1.93, 1.4, F + 0.96), STEEL, GREEN)
rod((2.1, 1.55, F + 0.7), (2.1, 2.45, F + 0.7), 0.2, GREEN, sides=10)
rod((2.1, 1.72, F + 0.7), (2.1, 1.82, F + 0.7), 0.235, IRON, sides=10)
rod((2.1, 2.36, F + 0.7), (2.1, 2.48, F + 0.7), 0.235, IRON, sides=10)
box((1.95, 1.75, F + 0.14), (2.25, 2.3, F + 0.52), STEEL, GREEN)
rod((1.86, 1.25, F + 0.8), (1.86, 1.42, F + 0.9), 0.035, (150, 44, 32), sides=6)  # the crank
rod((1.86, 1.42, F + 0.9), (2.04, 1.8, F + 0.74), 0.028, (188, 188, 194), sides=6)  # the rod to the cylinder
rod((1.84, 1.42, F + 0.9), (1.9, 1.42, F + 0.9), 0.045, (200, 170, 100), sides=8)
for y in (1.95, 2.3):  # the two valves with red wheels
    rod((2.1, y, F + 0.9), (2.1, y, F + 1.16), 0.035, IRON)
    disc((2.1, y, F + 1.16), 0.085, STEEL, (170, 40, 30), 10)
    disc((2.1, y, F + 1.155), 0.085, STEEL, (120, 30, 24), 10, way=-1)
pipe([(2.1, 1.95, F + 1.02), (2.1, 2.15, F + 1.02), (2.1, 2.3, F + 1.02)], 0.035, STEEL, (150, 110, 70))
for y, z in ((1.68, F + 1.22), (1.4, F + 1.3)):
    rod((2.2, y, F + 0.9), (2.2, y, z - 0.08), 0.022, (170, 140, 90), sides=6, caps=False)
    disc((2.17, y, z), 0.09, STEEL, (150, 120, 70), 12, axis=0, way=1)
    paper('gauge', (2.165, y, z), 180, 0.15, 0.15)
box((1.95, 0.64, F + 0.14), (2.28, 0.9, F + 0.34), STEEL, (120, 90, 60))  # an oil box
rod((2.05, 0.75, F + 0.34), (2.05, 0.75, F + 0.46), 0.05, (168, 170, 60), end_radius=0.03)
rod((2.05, 0.75, F + 0.45), (1.86, 0.75, F + 0.54), 0.008, (168, 170, 60), sides=4)
m.solid((1.5, 0.62, F), (XE - 0.02, 2.62, F + 1.2))

# The flywheel is a separate model, which the add-on turns around x.
HUB = (1.66, 1.25, F + 0.8)
fly = sets.Set(p, 'flywheel', HUB, -90, 28)
w = fly.mesh
R, N = 0.64, 20
ring = lambda r, x, k: (x, r * math.cos(k * 2 * math.pi / N), r * math.sin(k * 2 * math.pi / N))
RIM = (54, 52, 52)
for k in range(N):
    for x, way in ((-0.06, -1), (0.06, 1)):
        w.face([ring(R, x, k), ring(R, x, k + 1), ring(R - 0.11, x, k + 1), ring(R - 0.11, x, k)], (way, 0, 0), STEEL, RIM, 0.6)
    mid = (k + 0.5) * 2 * math.pi / N
    out = (0, math.cos(mid), math.sin(mid))
    w.face([ring(R, -0.06, k), ring(R, -0.06, k + 1), ring(R, 0.06, k + 1), ring(R, 0.06, k)], out, STEEL, (150, 148, 146), 0.6)
    w.face([ring(R - 0.11, -0.06, k), ring(R - 0.11, -0.06, k + 1), ring(R - 0.11, 0.06, k + 1), ring(R - 0.11, 0.06, k)], tuple(-v for v in out), STEEL, RIM, 0.6)
for k in range(6):
    a = k * math.pi / 3
    w.rod((0, 0.08 * math.cos(a), 0.08 * math.sin(a)), (0, (R - 0.09) * math.cos(a), (R - 0.09) * math.sin(a)), 0.045, STEEL, (150, 44, 32), sides=6, caps=False)
w.rod((-0.11, 0, 0), (0.09, 0, 0), 0.12, STEEL, (150, 44, 32), sides=10)
w.rod((-0.13, 0, 0), (-0.11, 0, 0), 0.05, STEEL, (200, 170, 100), sides=8)
wheel = p.make([w.part()], HUB, col.Collision('new', 0))
moving.turn(p, wheel, 'x', 140, hours=(6, 18))
m.solid((1.54, HUB[1] - R, F), (1.78, HUB[1] + R, HUB[2] + R))

# ---- the card table with three chairs
TX, TY, TOP = -0.45, 0.5, F + 0.74
disc((TX, TY, TOP), 0.44, 'ic_cloth', (70, 116, 74), 16)
for k in range(16):
    a, b = k * math.pi / 8, (k + 1) * math.pi / 8
    q = [(TX + 0.44 * math.cos(t), TY + 0.44 * math.sin(t), z) for t, z in ((a, TOP - 0.05), (b, TOP - 0.05), (b, TOP), (a, TOP))]
    m.face(q, (math.cos((a + b) / 2), math.sin((a + b) / 2), 0), WOOD, (150, 108, 72), 0.6)
rod((TX, TY, F), (TX, TY, TOP - 0.05), 0.05, (120, 88, 62), WOOD, 8, caps=False)
for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    rod((TX, TY, F + 0.06), (TX + 0.3 * dx, TY + 0.3 * dy, F + 0.02), 0.03, (120, 88, 62), WOOD, 4)
m.solid((TX - 0.2, TY - 0.2, F), (TX + 0.2, TY + 0.2, TOP))
for name, x, y, turn in (('card_a', 0.04, -0.03, 14), ('card_k', -0.05, 0.02, -24), ('card_9', 0.0, -0.11, 40), ('card_back', 0.02, 0.14, 8)):
    lying(name, TX + x, TY + y, TOP + 0.003 + rnd.uniform(0, 0.003), 0.063, 0.092, turn)
for seat in (0, 120, 240):  # the hand that each one has put down
    for k in range(3):
        a = math.radians(seat + 9 * (k - 1))
        lying('card_back', TX + 0.31 * math.cos(a), TY + 0.31 * math.sin(a), TOP + 0.003 + 0.001 * k, 0.063, 0.092, seat + 90 + 9 * (k - 1))
for angle, colour in ((155, (190, 50, 40)), (35, (60, 90, 150)), (275, (226, 220, 200))):  # a mug beside each hand
    x, y = 0.33 * math.cos(math.radians(angle)), 0.33 * math.sin(math.radians(angle))
    rod((TX + x, TY + y, TOP), (TX + x, TY + y, TOP + 0.085), 0.038, colour, 'ic_plain', 8, caps=False)
    disc((TX + x, TY + y, TOP + 0.075), 0.036, 'ic_plain', (80, 50, 30), 8)
    pipe([(TX + x + 0.037, TY + y, TOP + 0.065), (TX + x + 0.064, TY + y, TOP + 0.045), (TX + x + 0.037, TY + y, TOP + 0.022)], 0.006, 'ic_plain', colour, 4)
rod((TX + 0.08, TY + 0.2, TOP), (TX + 0.08, TY + 0.2, TOP + 0.24), 0.045, (170, 44, 36), sides=10)
rod((TX + 0.08, TY + 0.2, TOP + 0.24), (TX + 0.08, TY + 0.2, TOP + 0.29), 0.033, (200, 200, 204), sides=10)
for k in range(5):
    disc((TX + 0.2 + 0.028 * (k % 2), TY - 0.13 - 0.02 * k, TOP + 0.004 + 0.002 * k), 0.016, STEEL, (214, 170, 80), 8)


def chair(x, y, look):
    """A dining chair of the game, which has its front at -x, turned so that a person on it looks towards `look` degrees."""
    thing = kit.game(2120, x, y, F, look - 180)
    kit.solid_game(thing, x, y)


# With the chairs at even angles around the table, people can walk to each one.
CHAIRS = {name: ((TX + 0.72 * math.cos(math.radians(a)), TY + 0.72 * math.sin(math.radians(a))), (a + 180) % 360)
          for name, a in (('chair_e', 0), ('chair_nw', 120), ('chair_sw', 240))}
for at, look in CHAIRS.values():
    chair(*at, look)

# ---- the sales counter before the east wall
KX0, KX1, KY0, KY1, KZ = 1.34, 1.74, -0.95, 0.36, F + 0.93
box((KX0, KY0, F), (KX1, KY1, KZ - 0.05), 'ic_plank', (188, 158, 128), solid=True, tile=1.0, skip='Z')
box((KX0 - 0.05, KY0 - 0.04, KZ - 0.05), (KX1 + 0.04, KY1 + 0.04, KZ), colour=(204, 160, 110), solid=True)
for k in range(3):
    y = KY0 + 0.06 + k * (KY1 - KY0 - 0.12) / 3
    box((KX0 - 0.012, y + 0.02, F + 0.1), (KX0, y + (KY1 - KY0 - 0.12) / 3 - 0.02, KZ - 0.13), colour=(150, 116, 84), skip='X')
# A cash box of tin, with its lock to the seller.
box((1.4, -0.86, KZ), (1.68, -0.52, KZ + 0.12), STEEL, (70, 100, 130))
box((1.68, -0.72, KZ + 0.05), (1.692, -0.65, KZ + 0.1), STEEL, (220, 190, 90))
box((1.39, -0.87, KZ + 0.085), (1.69, -0.51, KZ + 0.095), STEEL, (40, 62, 86))
rod((1.54, -0.75, KZ + 0.125), (1.54, -0.63, KZ + 0.125), 0.012, (200, 200, 205))
# A spring scale with a hook for the blocks, on an iron arm.
rod((1.62, 0.2, KZ), (1.62, 0.2, KZ + 0.06), 0.09, IRON)
box((1.55, 0.1, KZ + 0.06), (1.69, 0.3, KZ + 0.3), STEEL, (172, 52, 40))
paper('scale', (1.545, 0.2, KZ + 0.18), 180, 0.13, 0.13)
rod((1.62, 0.2, KZ + 0.3), (1.62, 0.2, KZ + 0.34), 0.02, (180, 180, 184))
disc((1.62, 0.2, KZ + 0.34), 0.13, STEEL, (190, 190, 196), 10)
disc((1.62, 0.2, KZ + 0.338), 0.13, STEEL, (110, 110, 116), 10, way=-1)
# The radio.
box((1.42, -0.4, KZ), (1.66, -0.02, KZ + 0.24), colour=(124, 74, 42))
paper('dial', (1.414, -0.15, KZ + 0.15), 180, 0.16, 0.08)
box((1.41, -0.37, KZ + 0.04), (1.42, -0.26, KZ + 0.2), 'ic_cloth', (170, 146, 110))
for y in (-0.19, -0.09):
    rod((1.42, y, KZ + 0.06), (1.395, y, KZ + 0.06), 0.022, (50, 34, 26))
music.add(p, 'radio', (1.4, -0.21, KZ + 0.12), 'Master Sounds 98.3', hours=(8, 20), volume=0.3, reach=11)
# The price list and the handwritten card on the east wall, above the counter.
box((XE - 0.02, -0.66, F + 1.2), (XE, 0.14, F + 2.16), colour=(100, 74, 52), skip='X')
paper('prices', (XE - 0.025, -0.26, F + 1.68), 180, 0.72, 0.9)
paper('joke', (XE - 0.012, 0.4, F + 1.36), 180, 0.34, 0.19)


# ---- coats, mittens and the sun hat on hooks beside the street door
def coat(y, colour, long=0.95):
    top = F + 1.75
    x = XE - 0.11
    rod((XE, y, top + 0.04), (XE - 0.09, y, top + 0.02), 0.012, IRON, sides=4)
    profile = ((top, 0.035, 0.05), (top - 0.09, 0.17, 0.085), (top - 0.45, 0.14, 0.09), (top - long, 0.19, 0.095))
    for (z0, w0, d0), (z1, w1, d1) in zip(profile, profile[1:]):
        a = [(x - d0, y - w0, z0), (x - d0, y + w0, z0), (x + d0, y + w0, z0), (x + d0, y - w0, z0)]
        b = [(x - d1, y - w1, z1), (x - d1, y + w1, z1), (x + d1, y + w1, z1), (x + d1, y - w1, z1)]
        for i, n in enumerate(((-1, 0, 0), (0, 1, 0), (1, 0, 0), (0, -1, 0))):
            j = (i + 1) % 4
            m.face([a[i], a[j], b[j], b[i]], n, 'ic_cloth', colour, 0.35)
    m.face([(x - 0.095, y - 0.19, top - long), (x + 0.095, y - 0.19, top - long), (x + 0.095, y + 0.19, top - long), (x - 0.095, y + 0.19, top - long)], (0, 0, -1), 'ic_cloth', tuple(c // 2 for c in colour), 0.35)
    for side in (-1, 1):  # the sleeves
        rod((x - 0.02, y + side * 0.15, top - 0.1), (x - 0.05, y + side * 0.215, top - 0.66), 0.048, colour, 'ic_cloth', 6, caps=True, end_radius=0.038)
        m.face([(x - 0.089, y + side * 0.005, top - 0.02), (x - 0.098, y + side * 0.1, top - 0.08), (x - 0.098, y + side * 0.012, top - 0.3)], (-1, 0, 0), 'ic_cloth', tuple(min(255, c + 45) for c in colour), 0.35)
    for k in range(4):
        disc((x - 0.098, y, top - 0.36 - 0.13 * k), 0.016, 'ic_plain', (40, 34, 30), 6, axis=0, way=-1)


coat(-2.2, (126, 92, 62))
coat(-1.72, (62, 76, 108), 1.05)
coat(-1.24, (84, 104, 70), 0.86)


def mitten(y, z, colour):
    """A mitten that hangs on the wall by its cuff."""
    box((XE - 0.05, y - 0.045, z), (XE - 0.02, y + 0.045, z + 0.16), 'ic_cloth', colour)
    rod((XE - 0.035, y + 0.035, z + 0.09), (XE - 0.035, y + 0.09, z + 0.04), 0.018, colour, 'ic_cloth')
    box((XE - 0.055, y - 0.05, z + 0.16), (XE - 0.018, y + 0.05, z + 0.2), 'ic_cloth', (230, 226, 216))


box((XE - 0.025, -2.75, F + 1.78), (XE, -0.78, F + 1.85), colour=(128, 96, 68), skip='X')  # the rail of the hooks
for y in (-2.62, -2.49):
    mitten(y, F + 1.56, (176, 44, 36))
for y, turn in ((0.02, 1), (0.13, -1)):  # a pair that somebody has left on the counter
    box((1.42, y - 0.045, KZ), (1.56, y + 0.045, KZ + 0.028), 'ic_cloth', (44, 84, 140))
    rod((1.48, y - 0.035 * turn, KZ + 0.012), (1.43, y - 0.085 * turn, KZ + 0.012), 0.016, (44, 84, 140), 'ic_cloth')
    box((1.56, y - 0.05, KZ), (1.6, y + 0.05, KZ + 0.032), 'ic_cloth', (230, 226, 216))
# The sun hat among the winter things.
HAT = (XE - 0.07, -0.86, F + 1.63)
rod((XE, HAT[1], HAT[2] + 0.1), (XE - 0.09, HAT[1], HAT[2] + 0.08), 0.012, IRON, sides=4)
disc((XE - 0.055, HAT[1], HAT[2]), 0.2, 'ic_straw', (255, 255, 255), 14, axis=0, way=-1)
rod((XE - 0.06, HAT[1], HAT[2]), (XE - 0.16, HAT[1], HAT[2]), 0.1, (255, 255, 255), 'ic_straw', 12, caps=False, end_radius=0.085)
disc((XE - 0.16, HAT[1], HAT[2]), 0.085, 'ic_straw', (255, 250, 240), 12, axis=0, way=-1)
rod((XE - 0.065, HAT[1], HAT[2]), (XE - 0.09, HAT[1], HAT[2]), 0.104, (150, 40, 34), 'ic_cloth', 12, caps=False)

# ---- the delivery cart in the corner by the loading doors
GY = -2.72
RED_PAINT = (158, 64, 44)
box((-3.14, -3.18, F + 0.42), (-2.52, -2.3, F + 0.47), colour=RED_PAINT)
for x in (-3.14, -2.56):
    box((x, -3.18, F + 0.47), (x + 0.04, -2.3, F + 0.6), colour=RED_PAINT)
box((-3.14, -3.18, F + 0.47), (-2.52, -3.14, F + 0.6), colour=RED_PAINT)
for x in (-3.19, -2.47):  # spoked wheels
    hub = (x, GY, F + 0.3)
    pts = [(x, GY + 0.3 * math.cos(k * math.pi / 7), F + 0.3 + 0.3 * math.sin(k * math.pi / 7)) for k in range(15)]
    for a, b in zip(pts, pts[1:]):
        rod(a, b, 0.022, (60, 50, 44), sides=4, caps=False)
    for k in range(0, 14, 2):
        rod(hub, pts[k], 0.012, RED_PAINT, WOOD, 4, caps=False)
    rod((x - 0.03, GY, F + 0.3), (x + 0.03, GY, F + 0.3), 0.05, IRON, sides=8)
rod((-3.19, GY, F + 0.3), (-2.47, GY, F + 0.3), 0.018, IRON)
for x in (-3.08, -2.58):
    rod((x, -2.32, F + 0.45), (x, -2.14, F + 0.72), 0.022, RED_PAINT, WOOD)
    rod((x, -3.1, F + 0.42), (x, -3.1, F), 0.025, RED_PAINT, WOOD)
rod((-3.08, -2.14, F + 0.72), (-2.58, -2.14, F + 0.72), 0.022, (186, 140, 92), WOOD)
block(-3.06, -3.06, F + 0.475, -2.62, -2.42, F + 0.8)
box((-3.09, -3.09, F + 0.8), (-2.59, -2.7, F + 0.83), 'ic_cloth', (180, 148, 96))  # sacking thrown over one end
m.face([(-2.59, -3.09, F + 0.83), (-2.59, -2.7, F + 0.83), (-2.57, -2.72, F + 0.56), (-2.57, -3.07, F + 0.6)], (1, 0, 0), 'ic_cloth', (170, 138, 90), 0.4)
m.solid((-3.24, -3.26, F), (-2.42, -2.1, F + 0.86))

# ---- thermometers: one inside on the back wall, one outside (with the sign, below)
box((-0.235, WALL[0] - 0.02, F + 1.14), (-0.045, WALL[0], F + 1.82), colour=(110, 80, 54), skip='Y')
paper('therm_in', (-0.14, WALL[0] - 0.024, F + 1.48), 270, 0.17, 0.6)


# ---- the cold store: blocks in sawdust, and in the far corner the first one
def heap(x, y, rx, ry, h):
    """A low heap of sawdust."""
    top = (x, y, F + h)
    pts = [(x + rx * math.cos(k * math.pi / 5) * rnd.uniform(0.8, 1.1), y + ry * math.sin(k * math.pi / 5) * rnd.uniform(0.8, 1.1), F + 0.004) for k in range(10)]
    pts = [(min(max(a, XW), BACK_PART[0]), min(b, YB), c) for a, b, c in pts]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        mid = ((a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - y)
        m.face([a, b, top], (mid[0] * 0.3, mid[1] * 0.3, 0.3), 'ic_sawdust', (255, 248, 232), 0.9, light=1.05)


for row, count, z in ((0, 4, F + 0.05), (1, 4, F + 0.41), (2, 3, F + 0.77)):
    for k in range(count):
        x = -2.33 + 0.5 * k + (0.24 if row == 2 else 0) + rnd.uniform(-0.012, 0.012)
        block(x, 4.66 + rnd.uniform(-0.02, 0.02), z, x + 0.46, 5.14, z + 0.35)
m.solid((-2.36, 4.62, F), (BACK_PART[0], YB, F + 1.12))
heap(-1.4, 4.66, 1.15, 0.3, 0.13)
heap(-0.45, 3.5, 0.28, 0.32, 0.3)
rod((-0.45, 3.5, F + 0.22), (-0.3, 3.32, F + 1.1), 0.018, (170, 128, 84), WOOD)  # a shovel in the heap
box((-0.52, 3.46, F + 0.14), (-0.38, 3.56, F + 0.3), STEEL, (140, 140, 146))
m.solid((-0.55, 3.3, F), (-0.25, 3.6, F + 1.1))
# The first block of the works, on two beams under sacking, with its card. It is not visible from the shop.
for y in (4.45, 4.9):
    box((-3.2, y, F), (-2.6, y + 0.1, F + 0.09), colour=(96, 74, 54))
block(-3.16, 4.42, F + 0.095, -2.68, 5.04, F + 0.44, solid=True, colour=(244, 232, 196))
SACK = (158, 128, 82)
m.face([(-3.19, 4.66, F + 0.47), (-2.66, 4.58, F + 0.452), (-2.66, 5.08, F + 0.475), (-3.19, 5.08, F + 0.46)], (0, 0, 1), 'ic_cloth', SACK, 0.4)
hem = [(4.58, 0.36), (4.68, 0.25), (4.8, 0.2), (4.94, 0.24), (5.08, 0.14)]  # along the front side: y and height
for (y0, z0), (y1, z1) in zip(hem, hem[1:]):
    m.face([(-2.66, y0, F + 0.452 + (y0 - 4.58) * 0.046), (-2.66, y1, F + 0.452 + (y1 - 4.58) * 0.046), (-2.655, y1, F + z1), (-2.655, y0, F + z0)],
           (1, 0, 0), 'ic_cloth', (148, 118, 76), 0.4)
paper('first', (-2.655, 4.84, F + 0.33), 0, 0.3, 0.175)
heap(-2.92, 4.3, 0.36, 0.2, 0.1)
# A coil of frosted pipe on the west wall of the cold store.
coil = []
for k in range(6):
    z = F + 1.25 + 0.17 * k
    coil += [(XW + 0.09, 3.3, z), (XW + 0.09, 5.0, z)] if k % 2 == 0 else [(XW + 0.09, 5.0, z), (XW + 0.09, 3.3, z)]
pipe(coil, 0.038, 'ic_frost', sides=6)

# ---- the office: a desk with the ledger, a fan that nobody needs, a cabinet, the calendar and the old photo
DYB = 4.62
box((0.6, DYB, F + 0.7), (1.86, YB - 0.02, F + 0.75), colour=(150, 104, 66), solid=True)
box((0.62, DYB + 0.04, F), (0.98, YB - 0.04, F + 0.7), colour=(130, 90, 58), solid=True)
for z in (F + 0.12, F + 0.32, F + 0.52):
    box((0.66, DYB + 0.026, z), (0.94, DYB + 0.04, z + 0.16), colour=(166, 120, 78), skip='Y')
    box((0.76, DYB + 0.012, z + 0.07), (0.84, DYB + 0.026, z + 0.09), STEEL, (200, 170, 100))
for y in (DYB + 0.05, YB - 0.1):
    box((1.78, y, F), (1.83, y + 0.05, F + 0.7), colour=(130, 90, 58))
chair_thing = kit.game(2356, 1.34, 3.98, F, 0)
kit.solid_game(chair_thing, 1.34, 3.98)
lying('ledger', 1.34, 4.8, F + 0.756, 0.42, 0.29, 0)
rod((1.62, 4.74, F + 0.757), (1.7, 4.88, F + 0.757), 0.007, (40, 50, 110), sides=4)
rod((1.72, 4.96, F + 0.75), (1.72, 4.96, F + 0.85), 0.04, (236, 232, 222), 'ic_plain', 8)
# The fan. We make the blades a separate model, which the add-on turns around y.
FAN = (0.8, 4.84, F + 1.05)
rod((FAN[0], FAN[1] + 0.06, F + 0.75), (FAN[0], FAN[1] + 0.06, F + 0.78), 0.1, (60, 62, 70))
rod((FAN[0], FAN[1] + 0.06, F + 0.78), (FAN[0], FAN[1] + 0.06, FAN[2]), 0.022, (90, 94, 104))
rod((FAN[0], FAN[1] + 0.01, FAN[2]), (FAN[0], FAN[1] + 0.14, FAN[2]), 0.06, (60, 62, 70), sides=10)
for y in (FAN[1] - 0.055, FAN[1]):  # the cage
    pts = [(FAN[0] + 0.19 * math.cos(k * math.pi / 8), y, FAN[2] + 0.19 * math.sin(k * math.pi / 8)) for k in range(17)]
    for a, b in zip(pts, pts[1:]):
        rod(a, b, 0.006, (190, 194, 200), sides=4, caps=False)
for k in range(8):
    a = k * math.pi / 4
    q = (FAN[0] + 0.19 * math.cos(a), FAN[1] - 0.055, FAN[2] + 0.19 * math.sin(a))
    rod((FAN[0], FAN[1] - 0.055, FAN[2]), q, 0.0035, (190, 194, 200), sides=3, caps=False)
    rod(q, (q[0], FAN[1], q[2]), 0.005, (190, 194, 200), sides=3, caps=False)
m.solid((FAN[0] - 0.2, FAN[1] - 0.06, F + 0.75), (FAN[0] + 0.2, FAN[1] + 0.14, F + 1.25))
blades = sets.Set(p, 'fan blades', FAN, -90, 29)
b = blades.mesh
for k in range(4):
    a = k * math.pi / 2 + 0.3
    at = lambda r, t: (r * math.cos(a + t), -0.028 + 0.012 * t, r * math.sin(a + t))
    q = [at(0.03, -0.35), at(0.165, -0.33), at(0.17, 0.35), at(0.03, 0.35)]
    for way in (-1, 1):
        b.face(q, (0, way, 0), STEEL, (210, 160, 90), 0.4)
b.rod((0, -0.045, 0), (0, -0.01, 0), 0.035, STEEL, (200, 170, 100), sides=8)
fan = p.make([b.part()], FAN, col.Collision('new', 0))
moving.turn(p, fan, 'y', 700, hours=(8, 18))
# A filing cabinet, the calendar, the photo of the first day and a shelf of account books.
box((1.93, 4.62, F), (XE - 0.02, YB - 0.02, F + 1.3), STEEL, (104, 124, 116), solid=True)
for k in range(3):
    z = F + 0.08 + 0.4 * k
    box((1.96, 4.605, z), (XE - 0.05, 4.62, z + 0.36), STEEL, (124, 146, 136), skip='Y')
    box((2.07, 4.59, z + 0.24), (2.21, 4.605, z + 0.27), STEEL, (210, 210, 214))
paper('calendar', (XE - 0.012, 3.9, F + 1.55), 180, 0.34, 0.44)
box((0.98, YB - 0.025, F + 1.28), (1.78, YB - 0.005, F + 1.76), colour=(96, 66, 42), skip='Y')
paper('photo', (1.38, YB - 0.03, F + 1.54), 270, 0.72, 0.36)
paper('photo_label', (1.38, YB - 0.03, F + 1.22), 270, 0.36, 0.09)
box((XE - 0.28, 3.25, F + 1.2), (XE, 3.75, F + 1.23), colour=(128, 96, 68))
for k in range(3):
    box((XE - 0.25, 3.27 + 0.15 * k, F + 1.23), (XE - 0.04, 3.39 + 0.15 * k, F + 1.5), 'ic_cloth', ((140, 60, 46), (70, 96, 80), (90, 84, 130))[k])


# ---- lamps: bulbs under enamel shades
def lamp(x, y, z):
    rod((x, y, z + 0.14), (x, y, ceiling(x)), 0.006, (40, 40, 40), sides=4, caps=False)
    m.rod((x, y, z + 0.16), (x, y, z + 0.02), 0.04, STEEL, (60, 104, 84), sides=10, caps=False, end_radius=0.19, inside=True)
    rod((x, y, z + 0.06), (x, y, z - 0.01), 0.04, (255, 240, 180), 'ic_plain', 8)


lamp(TX, TY, F + 1.95)
lamp(-1.1, -1.55, F + 2.2)
lamp(0.55, 1.95, F + 2.25)
lamp(-1.7, 3.95, F + 2.3)
lamp(1.1, 4.1, F + 2.1)

m.make()
g.make(glass=True)

# ---------------------------------------------------------------------------------------------- the sign and the thermometer outside
outside = sets.Set(p, 'sign outside', (0, 0, 0), -90, 30)
o = outside.mesh
o.box((-2.26, OUTER - 0.03, 2.77), (0.1, OUTER - 0.005, 3.43), WOOD, (96, 72, 52), skip='Y')
paper('sign', (-1.08, OUTER - 0.034, 3.1), 270, 2.3, 0.6, mesh=o)
o.box((0.42, OUTER - 0.022, 1.42), (0.62, OUTER - 0.002, 2.14), WOOD, (110, 80, 54), skip='Y')
paper('therm_out', (0.52, OUTER - 0.026, 1.78), 270, 0.18, 0.63, mesh=o)
front_sign = p.make([o.part()], (0, 0, 0), col.Collision('new', 0))
front_sign.outside = True

# ---------------------------------------------------------------------------------------------- Open San Andreas and the people
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))


def turned_box(x0, y0, x1, y1):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + F - 0.2,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + RIDGE + 0.1)


p.ini = '''[Indoor.IceFactoryDesert]
Box=%s
Rotation=%.2f
Name=SVCUNT
Sky=4
''' % (turned_box(XW, YF, XE, YB), ((ANGLE + 90) % 180) - 90)

h = life.Home(p)


def ground_at(x, y):
    q = p.world((x, y, 3))[0]
    return max(z for t in p.context if t is not p.building and 'tree' not in t.name for found in [scene.heights(t, [q])] for _, z in found if z < q[2] + 3) - building.position[2]


for name, x, y in (('street', 1.42, -4.7), ('door', 1.42, -2.75), ('bay', 0.75, -1.9), ('aisle', 0.85, -0.3), ('aisle2', 0.75, 1.15), ('north', 0.55, 2.0),
                   ('office door', 0.5, 2.6), ('office', 0.5, 3.55), ('desk side', 0.94, 4.36), ('behind bay', 2.0, -1.55),
                   ('chute side', -1.45, -1.3), ('tank side', -1.05, 2.0), ('compressor side', 0.95, 1.9), ('south of table', -0.24, 0.02), ('north of table', -0.24, 1.0),
                   ('table north', -0.45, 2.15)):
    h.point(name, x, y, ground_at(x, y) if name == 'street' else F)
h.link('street', 'door', 'bay', 'aisle', 'aisle2', 'north', 'office door', 'office', 'desk side')
h.link('bay', 'behind bay')
h.link('bay', 'chute side')
h.link('north', 'compressor side')
h.link('north', 'table north', 'tank side')
h.link('bay', 'south of table', 'aisle')
h.link('aisle2', 'north of table', 'north')


def spot(name, point, at, look, action, up=0.0):
    a = math.radians(look)
    h.spot(name, point, at, (math.cos(a), math.sin(a)), action, F, up=up)


spot('chair_sw', 'south of table', *CHAIRS['chair_sw'], 'at_table', up=0.08)
spot('chair_e', 'south of table', *CHAIRS['chair_e'], 'at_table', up=0.08)
spot('chair_nw', 'north of table', *CHAIRS['chair_nw'], 'at_table', up=0.08)
spot('desk', 'desk side', (1.34, 4.0), 90, 'at_table', up=0.1)
spot('counter', 'behind bay', (1.62, -1.32), 200, 'stand')
spot('tank', 'tank side', (-1.15, 1.9), 180, 'look')
spot('compressor', 'compressor side', (1.12, 1.85), 0, 'wash')
spot('chute', 'chute side', (-1.85, -1.3), 180, 'stand')
for x, y in ((-12.0, -13.0), (-16.0, -3.0)):
    h.away(x, y, ground_at(x, y))
h.person(129, 'woman', {7: 'desk', 9: 'counter', 12: 'chair_nw', 14: 'counter', 17: 'desk', 19: 'out'})
h.person(158, 'man', {6: 'tank', 10: 'compressor', 12: 'chair_sw', 14: 'chute', 16: 'tank', 18: 'out'})
h.person(261, 'man', {12: 'chair_e', 15: 'out'})

# ---------------------------------------------------------------------------------------------- what must work
p.street = p.world((1.42, -6.5, ground_at(1.42, -6.5) + 0.1))[0]
p.opening((BIG[0], OUTER, F), (BIG[1], YF, BIG_TOP))
p.opening((SMALL[0], OUTER, F), (SMALL[1], YF, SMALL_TOP))
at = lambda x, y: p.world((x, y, F + 0.2))[0]
p.goals = {'inside the street door': at(1.42, -2.6), 'behind the loading doors': at(-1.1, -1.9), 'at the chute': at(-1.6, -1.3),
           'at the card table': at(-0.45, -0.6), 'behind the counter': at(2.05, -0.3), 'at the compressor': at(1.0, 1.9),
           'at the tank': at(-1.1, 1.6), 'in the cold store': at(-0.8, 3.6), 'at the first block': at(-2.3, 3.9), 'in the office': at(0.5, 3.6),
           'before the street': p.world((1.42, -5.0, ground_at(1.42, -5.0) + 0.1))[0]}
EYES = [p.world((x, y, F + 1.62))[0] for x, y in ((1.42, -2.6), (-1.1, -2.3), (-1.1, -0.6), (0.75, -0.3), (0.7, 2.0), (-1.1, 2.2),
                                                  (-0.8, 3.6), (-2.4, 3.8), (0.5, 3.6), (1.7, 4.0), (2.0, -1.4))]

VIEWS = {
    'front': ((3.8, -10.5, 2.4), (-0.6, -3.0, 1.9)),
    'door': ((1.45, -3.15, F + 1.65), (-1.3, 0.3, F + 0.9)),
    'loading': ((0.9, -0.9, F + 1.7), (-3.0, -2.4, F + 0.6)),
    'chute': ((-0.9, -1.45, F + 1.45), (-2.55, -1.3, F + 0.75)),
    'tank': ((0.4, -1.2, F + 1.9), (-2.6, 1.4, F + 0.9)),
    'tools': ((-0.6, 0.9, F + 1.65), (-3.25, 1.0, F + 1.5)),
    'table': ((0.8, -1.3, F + 1.75), (-0.7, 0.9, F + 0.65)),
    'compressor': ((0.1, 2.55, F + 1.75), (2.0, 1.2, F + 0.75)),
    'counter': ((-0.1, -1.7, F + 1.7), (2.34, -0.4, F + 1.25)),
    'coats': ((-0.2, -0.8, F + 1.6), (2.34, -1.9, F + 1.35)),
    'back_wall': ((0.2, -0.8, F + 1.75), (-0.5, 3.0, F + 1.45)),
    'cold': ((-0.75, 3.15, F + 1.65), (-1.9, 5.0, F + 0.5)),
    'first_block': ((-1.5, 3.7, F + 1.5), (-2.9, 4.8, F + 0.3)),
    'office': ((0.3, 3.15, F + 1.7), (1.6, 4.9, F + 0.9)),
    'leaving': ((-0.6, 0.0, F + 1.7), (0.6, -3.3, F + 1.3)),
}


def draw_views(names=None, size=(1600, 1000)):
    for name, (eye, target) in VIEWS.items():
        if names is None or name in names:
            scene.picture(p.things(), p.world(eye)[0], p.world(target)[0], size, fov=80 if name != 'front' else 60, swings=p).save(os.path.join(OUT, 'view_%s.png' % name))


def plan():
    """The floor from above with the circles of the doors."""
    eye, target = p.world((-0.45, 0.9, 30.0))[0], p.world((-0.45, 0.9, 0.0))[0]
    up = p.world((0, 1, 0))[0] - p.world((0, 0, 0))[0]
    scene.picture(p.things(), eye, target, (1000, 1400), fov=22, cut=p.world((0, 0, F + 1.75))[0][2], up=up, swings=p).save(os.path.join(OUT, 'plan.png'))


def progress(names=('front', 'door', 'chute', 'tank', 'table', 'cold')):
    sheet_ = Image.new('RGB', (1600, 1500))
    for i, name in enumerate(names):
        sheet_.paste(Image.open(os.path.join(OUT, 'view_%s.png' % name)).resize((800, 500), Image.LANCZOS), (800 * (i % 2), 500 * (i // 2)))
    sheet_.save(os.path.join(OUT, 'progress.png'))


p.explain('window: des_ntwnwin2', 'the small window of the loft, above our ceiling. There is no floor up there to look into')
p.explain('seats: new at (-2.83', 'the delivery cart with its handle, not a seat')
p.explain('seats: new at (2.12', 'the oil box beside the compressor, not a seat')
p.explain('ic_ice is see-through', 'the tops of the blocks of ice on the chute, the cart and the stack. Nobody walks on them')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if 'views' in sys.argv:
        draw_views(sys.argv[sys.argv.index('views') + 1:] or None)
        plan()
        if len(sys.argv) == 2:
            progress()
    else:
        problems = sets.clashes(p) + p.check(EYES)
        for problem in problems:
            print(problem)
        print('triangles', sum(len(q.t) for t in p.room for q in t.parts))
        p.save()
        print('every check passed' if not problems else '%d problems' % len(problems))
        print(p.ini)
