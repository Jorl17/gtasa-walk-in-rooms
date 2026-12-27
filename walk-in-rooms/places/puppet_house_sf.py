"""A puppet theatre in the front room of a house in Calton Heights, San Fierro.

The building is a long block of Victorian houses (vicstu69_sfe). We use the ground floor behind one painted garage and the painted
door two places to its right: the garage becomes the window of the theatre, the door becomes the front door. Inside: a small foyer
with a cash box and the small coats of the children, the front room with sixteen chairs that do not match and a stage one metre
wide, behind a curtain the bridge of the players with their marionettes and the workbench, and their kitchen.

The story that one can find: a chair in the front row is kept for Nina, a small red coat hangs apart in the foyer, and at the
kitchen table sits a puppet in a red coat with a cup of its own size, beside a postcard from Liberty City."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

import col
import cut
import dff
import life
import pictures
import scene
import sets
import txd
from place import Place

p = Place('PuppetHouseSF', 'vicstu69_sfe', (-2187, 1012), 100540)
B = p.building
ORIGIN = B.position

# ---------------------------------------------------------------------------------------------------------------- measures
PAVE = -10.49                       # the pavement, flat along the whole front
F = PAVE + 0.06                     # floor
C = F + 3.35                        # ceiling
FACE, RECESS = 67.38, 67.04         # the front of the building, and our front inside the recesses of the painted doors
GARAGE = (-19.453, -15.587)         # the painted garage, 3 mm wider than the recess
PAINTED = (-23.273, -21.337)        # the painted door
TOP = -6.52                         # the top of both recesses
X0, X1 = -23.6, -15.4               # inner faces of the west and east wall, in the frame of the building
Y0, Y1 = 57.6, 66.86                # inner faces of the back and front wall
HINGE = (-22.77, 66.95)
DOOR = (HINGE[0] + 0.03, HINGE[0] + 0.92)
DOOR_HEAD = F + 2.07
WIN = (-18.85, -16.25)              # the window of the front room
WIN_SILL, WIN_HIGH = 0.95, 1.45
PW = (61.30, 61.42)                 # the wall with the stage
STAGE = (-18.5, -17.5, 0.82, 1.92)  # its opening: x from, x to, and from and to over the floor
CURTAIN = (-20.7, -19.5, 2.2)       # the way behind the curtain
KX = -21.05                         # the wall between the kitchen and the workshop, 0.1 thick
KDOOR = (59.3, 60.4, 2.15)
FX = -21.0                          # the wall between the foyer and the front room
FY = 64.2                           # the back wall of the foyer
FDOOR = (64.45, 65.55, 2.2)


def local(x, y, z):
    return p.world((x, y, z))[0]


# ---------------------------------------------------------------------------------------------------------------- textures
def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paper(size, colour, seed, grain=4):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


def centred(d, x, y, text, size, colour, width, name='georgiab'):
    """Text with its middle at (x, y), made smaller until it has a margin in `width`."""
    while d.textlength(text, font=font(size, name)) > width * 0.9:
        size -= 1
    d.text((x, y), text, font=font(size, name), fill=colour, anchor='mm')


for name, archive in (('mp_diner_wood', 'burg_1'), ('cj_wood5', 'cj_office'), ('whiteceil_int', 'svvgmid')):
    p.texture(name, like=(archive, name))
p.texture('cj_wood1', like=(sets.TEXTURES['cj_wood1'], 'cj_wood1'))
sets.glass(p, 'a51_glass')
grain = np.random.default_rng(3).normal(0, 7, (1, 64, 1)) + np.random.default_rng(4).normal(0, 3, (64, 64, 1))
p.texture('pp_white', Image.fromarray(np.clip(np.array((226, 224, 220)) + grain, 0, 255).astype(np.uint8)), plain=True)

# Wallpaper: narrow stripes with small sprigs.
wp = paper((128, 128), (188, 164, 122), 5, 4)
d = ImageDraw.Draw(wp)
for x in range(0, 128, 32):
    d.rectangle((x, 0, x + 9, 127), fill=(174, 148, 108))
    d.line((x + 12, 0, x + 12, 127), fill=(160, 128, 92))
for x, y in ((22, 16), (54, 48), (86, 80), (118, 112), (22, 80), (54, 112), (86, 16), (118, 48)):
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
        d.ellipse((x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2), fill=(146, 74, 62))
    d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(216, 184, 110))
p.texture('pp_wall', wp, plain=True)
velvet = np.random.default_rng(6).normal(0, 6, (64, 64, 1)) + 26 * np.sin(np.arange(64) * 2 * math.pi / 16)[None, :, None]
p.texture('pp_velvet', Image.fromarray(np.clip(np.array((134, 34, 40)) + velvet * (1.0, 0.4, 0.4), 0, 255).astype(np.uint8)), plain=True)

night = paper((64, 64), (14, 12, 22), 9, 2)
p.texture('pp_dark', night, plain=True)

# Cloth for the puppets and the coats: sixteen patterns.
cloth = Image.new('RGB', (256, 256))
d = ImageDraw.Draw(cloth)
rng = np.random.default_rng(11)


def patch(i, base, draw=None):
    one = paper((64, 64), base, 20 + i, 7)
    if draw:
        draw(ImageDraw.Draw(one))
    cloth.paste(one, (64 * (i % 4), 64 * (i // 4)))


def stripes(colour, wide=8, upright=True):
    return lambda q: [q.rectangle((x, 0, x + wide - 1, 63) if upright else (0, x, 63, x + wide - 1), fill=colour) for x in range(0, 64, 2 * wide)]


def dots(colour, r=3, step=16):
    return lambda q: [q.ellipse((x - r, y - r, x + r, y + r), fill=colour) for x in range(8, 64, step) for y in range(8, 64, step)]


def checks_(colour):
    return lambda q: [q.rectangle((x, y, x + 7, y + 7), fill=colour) for x in range(0, 64, 8) for y in range(0, 64, 8) if (x + y) // 8 % 2]


def brocade(q):
    for x in range(0, 65, 16):
        for y in range(0, 65, 16):
            q.polygon([(x, y - 6), (x + 5, y), (x, y + 6), (x - 5, y)], outline=(236, 204, 110))
    for x in (0, 32):
        q.line((x + 8, 0, x + 8, 63), fill=(214, 176, 90))


def scales(q):
    for row in range(9):
        for x in range(-8, 72, 12):
            q.arc((x + 6 * (row % 2), row * 8 - 8, x + 6 * (row % 2) + 12, row * 8 + 6), 0, 180, fill=(44, 84, 46), width=2)


CLOTHS = [((150, 40, 44), brocade), ((222, 218, 206), None), ((226, 222, 210), stripes((46, 52, 70))), ((60, 122, 70), scales),
          ((34, 32, 38), None), ((52, 74, 128), dots((236, 232, 220))), ((158, 60, 54), checks_((206, 170, 120))), ((190, 40, 40), None),
          ((60, 90, 70), stripes((150, 130, 80), 5)), ((200, 150, 60), None), ((110, 70, 120), brocade), ((70, 110, 140), None),
          ((150, 120, 90), checks_((110, 86, 66))), ((226, 224, 216), dots((190, 60, 50), 2, 12)), ((90, 90, 96), stripes((60, 60, 66), 3)),
          ((214, 178, 130), None)]
for i, (base, draw) in enumerate(CLOTHS):
    patch(i, base, draw)
p.texture('pp_cloth', cloth, plain=True)
BROCADE, LINEN, STRIPED, SCALES, BLACKCLOTH, SPOTTED, CHECKED, RED, TICKING, OCHRE, PURPLE, BLUE, TWEED, SPRIG, GREY, BUFF = range(16)

# Faces of the heads, sixteen in one texture. 0 to 5 go from very sad to very happy.
SKIN = (228, 180, 140)


def face(skin=SKIN, mood=0.5, beard=None, hair=None, mask=False, glasses=False, freckles=False, moustache=None, eye=(60, 40, 30)):
    s = 4
    im = paper((64 * s, 64 * s), skin, 40, 3)
    d = ImageDraw.Draw(im)

    def box(x0, y0, x1, y1):
        return (x0 * s, y0 * s, x1 * s, y1 * s)
    if hair:
        d.pieslice(box(-6, -22, 70, 34), 180, 360, fill=hair)
        d.rectangle(box(0, 6, 7, 40), fill=hair)
        d.rectangle(box(57, 6, 64, 40), fill=hair)
    for x in (10, 54):
        d.ellipse(box(x - 7, 35, x + 7, 47), fill=tuple(int(a * 0.55 + b * 0.45) for a, b in zip((214, 90, 80), skin)))
    if mask:
        d.rounded_rectangle(box(2, 17, 62, 35), 8 * s, fill=(28, 26, 30))
    for x, side in ((21, -1), (43, 1)):
        d.ellipse(box(x - 8, 20, x + 8, 33), fill=(248, 244, 236), outline=(60, 36, 24), width=s)
        d.ellipse(box(x - 4, 22, x + 4, 31), fill=eye)
        d.ellipse(box(x - 1, 23, x + 2, 26), fill=(250, 250, 250))
        tilt = (0.5 - mood) * 7
        d.line((x * s - 9 * s, (15 + tilt / 2) * s, x * s + 9 * s, (15 - tilt / 2) * s) if side < 0 else
               (x * s - 9 * s, (15 - tilt / 2) * s, x * s + 9 * s, (15 + tilt / 2) * s), fill=(84, 54, 34), width=3 * s)
    d.polygon([(32 * s, 30 * s), (27 * s, 42 * s), (37 * s, 42 * s)], fill=tuple(int(v * 0.86) for v in skin))
    if beard:
        d.pieslice(box(4, 24, 60, 68), 0, 180, fill=beard)
    bend = (mood - 0.5) * 18
    pts = [(x * s, (51 - bend / 2 + bend * (1 - ((x - 32) / 13) ** 2)) * s) for x in range(19, 46, 2)]
    d.line(pts, fill=(140, 44, 40), width=4 * s)
    if moustache:
        d.ellipse(box(16, 42, 33, 49), fill=moustache)
        d.ellipse(box(31, 42, 48, 49), fill=moustache)
    if glasses:
        for x in (21, 43):
            d.ellipse(box(x - 11, 16, x + 11, 37), outline=(150, 120, 60), width=2 * s)
        d.line(box(31, 25, 33, 25), fill=(150, 120, 60), width=2 * s)
    if freckles:
        for x, y in ((15, 37), (19, 40), (23, 37), (41, 37), (45, 40), (49, 37)):
            d.ellipse(box(x - 1, y - 1, x + 1, y + 1), fill=(160, 96, 60))
    return im.resize((128, 128), Image.LANCZOS)


GREEN_SKIN, BONE, FUR = (100, 160, 84), (232, 230, 220), (212, 148, 70)
FACES = [face(mood=0.0), face(mood=0.2), face(mood=0.4), face(mood=0.6), face(mood=0.8), face(mood=1.0),
         face(mood=0.55, beard=(196, 190, 180), hair=(196, 190, 180), moustache=(214, 208, 196)),
         face((236, 192, 158), 0.75, hair=(150, 90, 40)), face((220, 160, 126), 0.8, moustache=(90, 56, 34)),
         face((214, 172, 138), 0.7, mask=True, hair=(70, 46, 30)), face(BONE, 0.75, eye=(30, 30, 40)),
         face((208, 150, 112), 0.65, hair=(40, 30, 24), beard=(96, 66, 46)), face(GREEN_SKIN, 0.7, eye=(170, 120, 20)),
         face((236, 196, 162), 0.9, hair=(120, 60, 30), freckles=True), face(mood=0.7, glasses=True, hair=(208, 204, 198)),
         face(FUR, 0.6, moustache=(240, 232, 214), eye=(60, 110, 50))]
SKINS = [SKIN] * 7 + [(236, 192, 158), (220, 160, 126), (214, 172, 138), BONE, (208, 150, 112), GREEN_SKIN, (236, 196, 162), SKIN, FUR]
KING, QUEEN, COOK, THIEF, DEATH, SAILOR, DRAGON, NINA, GRAN, CAT = range(6, 16)
atlas = Image.new('RGB', (512, 512))
for i, one in enumerate(FACES):
    atlas.paste(one, (128 * (i % 4), 128 * (i // 4)))
p.texture('pp_faces', atlas, plain=True)

# The painted harbour: a picture of the real harbour of the city, with the colours of a painter.
shore = pictures.photo((-2180, 2480, 28), (-2290, 2350, 5), (768, 384), radius=330, fov=62, lod=True).crop((0, 52, 768, 222))
water = np.array(ImageOps.flip(shore).resize((768, 130))).astype(float) * 0.45 + np.array((44, 92, 140)) * 0.55
rng_ = np.random.default_rng(4)
for row in range(130):     # the reflection breaks into ripples
    water[row] = np.roll(water[row], int(rng_.integers(-3, 4) * (1 + row / 25)), axis=0)
    if rng_.random() < 0.16:
        x = int(rng_.integers(0, 700))
        water[row:row + 2, x:x + int(rng_.integers(20, 70))] += 55
harbour = Image.new('RGB', (768, 300))
harbour.paste(shore, (0, 0))
harbour.paste(Image.fromarray(water.clip(0, 255).astype(np.uint8)), (0, 170))
harbour = ImageEnhance.Color(harbour.filter(ImageFilter.ModeFilter(5)).filter(ImageFilter.SMOOTH)).enhance(1.6)
harbour = ImageOps.posterize(ImageEnhance.Brightness(harbour).enhance(1.12), 5).crop((190, 0, 640, 300))
p.texture('pp_harbour', harbour.resize((512, 512), Image.LANCZOS), plain=True)

# Everything with words is on one texture of 1024 x 1024. SHEET: name -> its box in pixels.
sheet = Image.new('RGB', (1024, 1024), (236, 228, 204))
SHEET = {}
d = ImageDraw.Draw(sheet)


def card(name, box, ground=(236, 228, 204), rim=(120, 90, 50)):
    SHEET[name] = box
    sheet.paste(paper((box[2] - box[0], box[3] - box[1]), ground, len(SHEET) + 60, 3), box[:2])
    if rim:
        d.rectangle((box[0] + 5, box[1] + 5, box[2] - 6, box[3] - 6), outline=rim, width=4)
    return box[0], box[1], box[2] - box[0], box[3] - box[1]


def lines(name, box, texts, ground=(236, 228, 204), rim=(120, 90, 50)):
    """texts: (share of the height, text, size, colour, font)."""
    x, y, w, h = card(name, box, ground, rim)
    for at, text, size, colour, f in texts:
        centred(d, x + w / 2, y + h * at, text, size, colour, w, f)


PLUM, GOLD, INK, BLUEINK = (72, 30, 46), (228, 196, 116), (40, 30, 24), (28, 36, 90)
lines('sign', (0, 0, 1024, 176), ((0.38, 'THE FRONT ROOM', 92, GOLD, 'georgiab'), (0.78, 'MARIONETTES  \u00b7  SIXTEEN SEATS', 40, (238, 228, 196), 'georgia')),
      PLUM, GOLD)
x, y, w, h = card('programme', (0, 176, 512, 880), (38, 52, 44), (150, 110, 70))
centred(d, x + 256, y + 60, 'THIS WEEK', 62, (244, 240, 228), w, 'Inkfree')
for i, (day, play) in enumerate((('Mon', 'we rest'), ('Tue', 'The King Who Lost His Spoon'), ('Wed', 'Three Thieves, One Sausage'),
                                 ('Thu', 'The Dragon of Pier Four'), ('Fri', "The Cook's Wedding"), ('Sat', 'The Lighthouse Cat'),
                                 ('Sun', 'Mister Death is Early'))):
    d.text((x + 30, y + 128 + 74 * i), day, font=font(36, 'Inkfree'), fill=(236, 206, 130))
    one = 36
    while d.textlength(play, font=font(one, 'Inkfree')) > 376:
        one -= 1
    d.text((x + 112, y + 128 + 74 * i), play, font=font(one, 'Inkfree'), fill=(244, 240, 228))
centred(d, x + 256, y + 662, 'Curtain at 8. Children at 3 on Saturday.', 30, (206, 214, 200), w, 'Inkfree')
lines('cash', (512, 176, 1024, 336), ((0.3, 'SEATS  $2', 62, INK, 'georgiab'), (0.68, 'Dragons pay for four.', 40, BLUEINK, 'segoepr')))
lines('tonight', (512, 336, 768, 592), ((0.2, 'TONIGHT', 46, PLUM, 'georgiab'), (0.45, "The Cook's", 38, INK, 'georgiai'), (0.62, 'Wedding', 38, INK, 'georgiai'),
                                        (0.83, 'at 8 \u00b7 knock', 30, INK, 'georgia')))
lines('reserved', (768, 336, 1024, 464), ((0.32, 'kept for', 34, INK, 'segoepr'), (0.68, 'Nina', 56, (150, 34, 34), 'segoepr')))
lines('tag', (768, 464, 1024, 592), ((0.5, 'N.', 80, BLUEINK, 'segoepr'),), (222, 204, 160))
lines('postcard', (512, 592, 1024, 880), ((0.14, 'Liberty City, Sunday', 36, BLUEINK, 'segoepr'), (0.33, 'Dear Mum and Dad,', 40, BLUEINK, 'segoepr'),
                                          (0.51, 'the snow is dirty here.', 38, BLUEINK, 'segoepr'), (0.68, 'Is my seat still free?', 38, BLUEINK, 'segoepr'),
                                          (0.86, 'Home in spring.  N.', 38, BLUEINK, 'segoepr')))
for i, (name, text) in enumerate((('l0', 'THE KING'), ('l1', 'THE THIEVES'), ('l2', 'THE DRAGON'), ('l3', 'THE COOK'), ('l4', 'MR. DEATH'),
                                  ('l5', 'THE CAT'))):
    lines(name, (340 * (i % 3), 880 + 72 * (i // 3), 340 * (i % 3) + 340, 952 + 72 * (i // 3)), ((0.52, text, 38, INK, 'segoepr'),))
p.texture('pp_words', sheet)

# The notes on the piano, and under them the labels of the jars in the kitchen.
JARS = ('TEA', 'SALT', 'OATS', 'RICE', 'JAM', 'BEANS')
notes = Image.new('RGB', (512, 512), (238, 232, 212))
d2 = ImageDraw.Draw(notes)
d2.line((256, 6, 256, 250), fill=(150, 130, 100), width=3)
rng2 = random.Random(5)
centred(d2, 130, 26, "The Cook's Waltz", 30, INK, 230, 'georgiai')
for page in (0, 256):
    for top in (58, 122, 186):
        for k in range(5):
            d2.line((page + 14, top + 9 * k, page + 242, top + 9 * k), fill=INK, width=2)
        for i in range(8):
            x, y = page + 34 + 26 * i, top + rng2.randrange(2, 9) * 4.5
            d2.ellipse((x, y - 5, x + 12, y + 5), fill=INK)
            d2.line((x + 11, y, x + 11, y - 26), fill=INK, width=3)
        d2.line((page + 138, top, page + 138, top + 36), fill=INK, width=2)
for i, word in enumerate(JARS):
    d2.rectangle((i * 85 + 3, 262, i * 85 + 81, 378), fill=(246, 242, 228), outline=(130, 60, 40), width=4)
    centred(d2, i * 85 + 42, 320, word, 34, INK, 70, 'arialbd')
p.texture('pp_notes', notes)


def words(name):
    x0, y0, x1, y1 = SHEET[name]
    return [(x0 / 1024, y1 / 1024), (x1 / 1024, y1 / 1024), (x1 / 1024, y0 / 1024), (x0 / 1024, y0 / 1024)]


def poster(name, title, sub, ground, ink, photo_of, seed):
    im = paper((256, 384), ground, seed, 4)
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 247, 375), outline=ink, width=3)
    for i, word in enumerate(title):
        centred(d, 128, 42 + 40 * i, word, 36, ink, 250)
    im.paste(photo_of.resize((200, 200), Image.LANCZOS), (28, 122))
    d.rectangle((28, 122, 227, 321), outline=ink, width=3)
    centred(d, 128, 348, sub, 24, ink, 240, 'georgiai')
    p.texture(name, im.resize((256, 512), Image.LANCZOS))


def framed_head(i, ground):
    im = paper((128, 128), ground, 70 + i, 5)
    mask = Image.new('L', (128, 128), 0)
    ImageDraw.Draw(mask).ellipse((18, 8, 110, 122), fill=255)
    im.paste(FACES[i], (0, 0), mask)
    return im


poster('pp_poster1', ('THE DRAGON', 'OF PIER FOUR'), 'in four parts', (222, 206, 160), (60, 40, 30), framed_head(DRAGON, (150, 60, 50)), 81)
poster('pp_poster2', ('THE KING WHO', 'LOST HIS SPOON'), 'every Tuesday', (196, 210, 204), (30, 44, 70), framed_head(KING, (222, 180, 90)), 82)

# ---------------------------------------------------------------------------------------------------------------- meshes
LAMPS = ((-22.3, 65.5, 0.95), (-22.3, 62.8, 0.9), (-18.0, 63.9, 0.7), (-18.1, 59.0, 0.9), (-22.3, 59.4, 1.0))
WHITE = (255, 255, 255)


def light_at(q):
    """How bright it is at a point: warm lamps over each room, and the front room darker than the rest, as in a theatre."""
    if q[1] > PW[0] and q[0] > FX:
        zone = 2
    elif q[1] > PW[0]:
        zone = 0 if q[1] > FY else 1
    else:
        zone = 3 if q[0] > KX + 0.05 else 4
    x, y, strength = LAMPS[zone]
    d = math.hypot(q[0] - x, q[1] - y)
    k = 0.56 + 0.3 * strength * math.exp(-(d / 2.2) ** 2) - 0.10 * max(0.0, 0.4 - (q[2] - F))
    if zone == 2 and q[1] < 62.3 and abs(q[0] + 18) < 1.6:
        k += 0.14         # the footlights
    return k


class Mesh:
    """One model of ours from flat faces in the frame of the building. Solid faces and the boxes of stop() are its collision."""

    def __init__(self):
        self.v, self.t, self.mat, self.uv, self.normal, self.day, self.night = [], [], [], [], [], [], []
        self.textures, self.boxes, self.solid_v, self.solid_t = [], [], [], []

    def face(self, points, normal, texture='pp_white', colour=WHITE, tile=1.0, fit=False, uv=None, solid=False, light=1.0, glow=False,
             outside=False, both=False):
        q, n = np.asarray(points, float), np.asarray(normal, float)
        if np.linalg.norm(n) < 1e-9:
            return
        n = n / np.linalg.norm(n)
        turned = sum(np.cross(q[i], q[(i + 1) % len(q)]) for i in range(len(q))) @ n < 0
        if turned:
            q = q[::-1]
        if uv is None:
            across = np.cross((0, 0, 1), n) if abs(n[2]) < 0.9 else np.array((1.0, 0, 0))
            across = across / np.linalg.norm(across)
            uv = np.stack([q @ across, -(q @ np.cross(n, across))], 1)
            uv = (uv - uv.min(0)) / np.maximum(np.ptp(uv, axis=0), 1e-6) if fit else uv / tile
        else:
            uv = np.asarray(uv, float)[::-1] if turned else np.asarray(uv, float)
        if texture not in self.textures:
            self.textures.append(texture)
        start, m = len(self.v), self.textures.index(texture)
        side = 1.0 if n[2] > 0.7 else 0.82 if n[2] < -0.7 else 0.97 if abs(n[0]) > 0.7 else 0.9
        for c, t in zip(q, uv):
            self.v.append(c)
            self.uv.append(t)
            self.normal.append(n)
            base = np.asarray(colour, float) / 255
            if outside:
                self.day.append(base * 150 * light)
                self.night.append(base * np.array((52, 56, 72)) * light)
            else:
                k = 1.25 if glow else light_at(c) * side * light
                self.day.append(base * 196 * k)
                self.night.append(base * np.array((180, 166, 142)) * k)
        for k in range(1, len(q) - 1):
            self.t.append((start, start + k, start + k + 1))
            self.mat.append(m)
        if solid:
            for k in range(1, len(q) - 1):
                for tri in ((q[0], q[k], q[k + 1]), (q[k + 1], q[k], q[0])):
                    self.solid_t.append([len(self.solid_v) + i for i in range(3)])
                    self.solid_v += list(tri)
        if both:
            self.face(q, -n, texture, colour, tile, fit, None if fit else uv, False, light, glow, outside)

    def stop(self, low, high):
        self.boxes.append((*np.array(low, float), *np.array(high, float), 0, 0, 187, 0))

    def box(self, low, high, texture='pp_white', colour=WHITE, skip='', stop=False, **kw):
        """A box between two corners. skip: faces to leave out, of 'xXyYzZ' (small letter for the low side)."""
        low, high = np.minimum(low, high), np.maximum(low, high)
        for i, letter in enumerate('xXyYzZ'):
            if letter in skip:
                continue
            axis, side = divmod(i, 2)
            a, b = [k for k in range(3) if k != axis]
            c = np.tile(np.array(low, float), (4, 1))
            c[:, axis] = (low, high)[side][axis]
            c[:, a] = [low[a], high[a], high[a], low[a]]
            c[:, b] = [low[b], low[b], high[b], high[b]]
            normal = np.zeros(3)
            normal[axis] = 2 * side - 1
            self.face(c, normal, texture, colour, **kw)
        if stop:
            self.stop(low, high)

    def rod(self, start, end, radius, texture='pp_white', colour=WHITE, sides=5, end_radius=None, caps=False, **kw):
        a, b = np.asarray(start, float), np.asarray(end, float)
        axis = (b - a) / np.linalg.norm(b - a)
        x = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        far = radius if end_radius is None else end_radius
        ring = [x * math.cos(k) + y * math.sin(k) for k in np.arange(sides + 1) * 2 * math.pi / sides]
        for u, v in zip(ring, ring[1:]):
            self.face([a + u * radius, a + v * radius, b + v * far, b + u * far], u + v, texture, colour, **kw)
        if caps:
            for centre, r, n in ((a, radius, -axis), (b, far, axis)):
                if r > 0.001:
                    self.face([centre + u * r for u in ring[:-1]], n, texture, colour, **{k: v for k, v in kw.items() if k != 'uv'})

    def plain_cloth(self, low, high, pattern, **kw):
        """A box with one of the sixteen cloths."""
        self.box(low, high, 'pp_cloth', uv=cell(pattern), **kw)

    def thread(self, a, b, colour=(196, 190, 176), wide=0.0018):
        """A string: a narrow strip that is seen from both sides."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        axis = b - a
        side = np.cross(axis, (0, 1.0, 0))
        if np.linalg.norm(side) < 1e-6:
            side = np.cross(axis, (1.0, 0, 0))
        side = side / np.linalg.norm(side) * wide
        self.face([a - side, a + side, b + side, b - side], np.cross(side, axis), 'pp_white', colour, both=True, light=1.3)

    def card(self, points, normal, name, light=1.15, **kw):
        """A paper with words. points: bottom left, bottom right, top right, top left, for who reads it."""
        self.face(points, normal, 'pp_words', uv=words(name), light=light, **kw)

    def make(self, name):
        day, night = (np.hstack([np.clip(np.array(k), 0, 255), np.full((len(k), 1), 255)]).astype(np.uint8) for k in (self.day, self.night))
        part = dff.Part(np.array(self.v), self.t, self.mat, [dff.material(n) for n in self.textures], np.array(self.uv),
                        np.array(self.normal), day, night)
        c = col.Collision('new', 0)
        c.boxes = self.boxes
        if self.solid_t:
            c.add_faces(np.array(self.solid_v), np.array(self.solid_t), 0)
        return p.make([part], (0, 0, 0), c, name=name)


def cell(i, n=4, inset=0.04):
    """The four texture points of a cell of an atlas of n x n."""
    u, v = i % n, i // n
    return [((u + inset) / n, (v + 1 - inset) / n), ((u + 1 - inset) / n, (v + 1 - inset) / n), ((u + 1 - inset) / n, (v + inset) / n),
            ((u + inset) / n, (v + inset) / n)]


def rects(u0, u1, v0, v1, holes):
    """The rectangle without the holes, as rectangles."""
    us = sorted({u0, u1, *(min(max(q, u0), u1) for h in holes for q in h[:2])})
    vs = sorted({v0, v1, *(min(max(q, v0), v1) for h in holes for q in h[2:])})
    for a, b in zip(us, us[1:]):
        for c, e in zip(vs, vs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + e) / 2 < h[3] for h in holes):
                yield a, b, c, e


def wall(m, axis, at, facing, u0, u1, z0, z1, texture='pp_wall', holes=(), **kw):
    normal = np.zeros(3)
    normal[axis] = facing
    for a, b, c, e in rects(u0, u1, z0, z1, holes):
        pts = [(at, u, z) if axis == 0 else (u, at, z) for u, z in ((a, c), (b, c), (b, e), (a, e))]
        m.face(pts, normal, texture, solid=True, **kw)


# ---------------------------------------------------------------------------------------------------------------- the building
parts = B.parts
CUTS = (((GARAGE[0], RECESS - 0.2, PAVE - 0.07), (GARAGE[1], RECESS - 0.01, TOP + 0.02)),
        ((PAINTED[0], RECESS - 0.2, PAVE - 0.07), (PAINTED[1], RECESS - 0.01, TOP + 0.02)))
for low, high in CUTS:
    parts = [cut.part(q, low, high) for q in parts]
solid = cut.collision(B.collision, (X0 - 0.05, Y0 - 0.05, PAVE - 0.3), (X1 + 0.05, FACE + 0.1, C + 0.05))
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------------------- the shell
shell = Mesh()
PAPER = dict(tile=1.1)
front_holes = [(DOOR[0], DOOR[1], F, DOOR_HEAD), (WIN[0], WIN[1], F + WIN_SILL, F + WIN_SILL + WIN_HIGH)]
stage_hole = (STAGE[0], STAGE[1], F + STAGE[2], F + STAGE[3])
curtain_hole = (CURTAIN[0], CURTAIN[1], F, F + CURTAIN[2])
# Outer walls.
wall(shell, 1, Y1, -1, X0, X1, F, C, holes=front_holes, **PAPER)
wall(shell, 1, Y0, 1, X0, KX, F, C, texture='pp_white', colour=(206, 214, 186), tile=1.0)
wall(shell, 1, Y0, 1, KX + 0.1, X1, F, C, texture='cj_wood1', colour=(120, 100, 88), tile=1.6)
wall(shell, 0, X0, 1, PW[1], Y1, F, C, **PAPER)
wall(shell, 0, X0, 1, Y0, PW[0], F, C, texture='pp_white', colour=(206, 214, 186), tile=1.0)
wall(shell, 0, X1, -1, PW[1], Y1, F, C, **PAPER)
wall(shell, 0, X1, -1, Y0, PW[0], F, C, texture='pp_white', colour=(190, 176, 156), tile=1.0)
# The wall with the stage.
wall(shell, 1, PW[1], 1, FX + 0.0, X1, F, C, holes=[stage_hole, curtain_hole], colour=(150, 130, 140), **PAPER)
wall(shell, 1, PW[1], 1, X0, FX, F, C, **PAPER)
wall(shell, 1, PW[0], -1, KX + 0.1, X1, F, C, texture='cj_wood1', holes=[stage_hole, curtain_hole], colour=(130, 108, 92), tile=1.6)
wall(shell, 1, PW[0], -1, X0, KX, F, C, texture='pp_white', colour=(206, 214, 186), tile=1.0)
# Between the kitchen and the workshop.
kdoor = (KDOOR[0], KDOOR[1], F, F + KDOOR[2])
wall(shell, 0, KX, -1, Y0, PW[0], F, C, texture='pp_white', holes=[kdoor], colour=(206, 214, 186), tile=1.0)
wall(shell, 0, KX + 0.1, 1, Y0, PW[0], F, C, texture='cj_wood1', holes=[kdoor], colour=(130, 108, 92), tile=1.6)
# Around the foyer.
fdoor = (FDOOR[0], FDOOR[1], F, F + FDOOR[2])
for at, facing in ((FX - 0.05, -1), (FX + 0.05, 1)):
    wall(shell, 0, at, facing, FY - 0.05, Y1, F, C, holes=[fdoor], **PAPER)
for at, facing in ((FY - 0.05, -1), (FY + 0.05, 1)):
    wall(shell, 1, at, facing, X0, FX - 0.05, F, C, **PAPER)
wall(shell, 1, FY - 0.05, -1, FX - 0.05, FX + 0.05, F, C, **PAPER)
# The sides and tops of the ways through the walls.
WOOD = dict(texture='cj_wood5', tile=0.8, solid=True)
for x0, x1, y0, y1, head in ((CURTAIN[0], CURTAIN[1], PW[0], PW[1], CURTAIN[2]),):
    for x, f in ((x0, 1), (x1, -1)):
        shell.face([(x, y0, F), (x, y1, F), (x, y1, F + head), (x, y0, F + head)], (f, 0, 0), **WOOD)
    shell.face([(x0, y0, F + head), (x1, y0, F + head), (x1, y1, F + head), (x0, y1, F + head)], (0, 0, -1), **WOOD)
for x0, x1, y0, y1, head in ((KX, KX + 0.1, *KDOOR), (FX - 0.05, FX + 0.05, *FDOOR)):
    for y, f in ((y0, 1), (y1, -1)):
        shell.face([(x0, y, F), (x1, y, F), (x1, y, F + head), (x0, y, F + head)], (0, f, 0), **WOOD)
    shell.face([(x0, y0, F + head), (x1, y0, F + head), (x1, y1, F + head), (x0, y1, F + head)], (0, 0, -1), **WOOD)
# The way through the front wall to the door.
for x, f in ((DOOR[0], 1), (DOOR[1], -1)):
    shell.face([(x, Y1, F), (x, RECESS, F), (x, RECESS, DOOR_HEAD), (x, Y1, DOOR_HEAD)], (f, 0, 0), **WOOD)
shell.face([(DOOR[0], Y1, DOOR_HEAD), (DOOR[1], Y1, DOOR_HEAD), (DOOR[1], RECESS, DOOR_HEAD), (DOOR[0], RECESS, DOOR_HEAD)], (0, 0, -1), **WOOD)
shell.face([(DOOR[0], Y1, F), (DOOR[1], Y1, F), (DOOR[1], RECESS, F), (DOOR[0], RECESS, F)], (0, 0, 1), **WOOD)
# Floor, ceiling, skirting. The floor is in pieces, so that the light of the lamps shows.
XS = [X0, -22.3, KX, KX + 0.1, -19.6, -18.0, -16.6, X1]
YS = [Y0, 58.9, 60.2, PW[0], PW[1], 62.6, FY, 65.5, Y1]
for x0, x1 in zip(XS, XS[1:]):
    for y0, y1 in zip(YS, YS[1:]):
        kitchen = x1 <= KX + 0.01 and y1 <= PW[0] + 0.01
        shell.face([(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)], (0, 0, 1), 'mp_diner_wood', (178, 196, 170) if kitchen else (214, 186, 160),
                   tile=1.4, solid=True)
        dark = y1 <= PW[0] + 0.01 and x0 >= KX + 0.09
        shell.face([(x0, y0, C), (x1, y0, C), (x1, y1, C), (x0, y1, C)], (0, 0, -1), 'whiteceil_int',
                   (70, 66, 70) if dark else (232, 222, 204), tile=2.0, solid=True)


def skirting(axis, at, facing, u0, u1, holes=()):
    for a, b, *_ in rects(u0, u1, 0, 1, [(h[0], h[1], 0, 1) for h in holes]):
        lo, hi = sorted((at, at + facing * 0.018))
        box = [(lo, a, F), (hi, b, F + 0.11)] if axis == 0 else [(a, lo, F), (b, hi, F + 0.11)]
        shell.box(*box, 'cj_wood5', (190, 160, 140), skip='z', tile=0.8)


skirting(1, Y1, -1, FX + 0.05, X1)
skirting(1, Y1, -1, X0, FX - 0.05, [DOOR])
skirting(0, X0, 1, PW[1], FY - 0.05)
skirting(0, X0, 1, FY + 0.05, Y1)
skirting(0, X1, -1, PW[1], Y1)
skirting(1, PW[1], 1, X0, X1, [CURTAIN])
shell.make('ar_pp_shell')

# ---------------------------------------------------------------------------------------------------------------- the front
front = Mesh()
PLUMC, CREAMC = (112, 48, 70), (222, 208, 170)
OUT = dict(outside=True)


def boards(x0, x1, z0, z1, holes=()):
    for a, b, c, e in rects(x0, x1, z0, z1, holes):
        front.face([(a, RECESS, c), (b, RECESS, c), (b, RECESS, e), (a, RECESS, e)], (0, 1, 0), 'cj_wood1', PLUMC, tile=1.1, solid=True, **OUT)


boards(GARAGE[0], GARAGE[1], PAVE - 0.02, TOP + 0.02, holes=[front_holes[1]])
boards(PAINTED[0], PAINTED[1], PAVE - 0.02, TOP + 0.02, holes=[front_holes[0]])
# The floor of the two recesses, which we have taken out with the painted doors: a stone step.
for x0, x1 in (GARAGE, PAINTED):
    front.face([(x0, RECESS, PAVE + 0.035), (x1, RECESS, PAVE + 0.035), (x1, FACE - 0.002, PAVE + 0.035), (x0, FACE - 0.002, PAVE + 0.035)], (0, 0, 1), 'pp_white', (130, 126, 120),
               solid=True, **OUT)
# Frames around the window and the door, the name, the bill for tonight and two posters.
for (x0, x1, z0, z1) in ((WIN[0], WIN[1], F + WIN_SILL, F + WIN_SILL + WIN_HIGH), (DOOR[0], DOOR[1], F, DOOR_HEAD)):
    for a, b in (((x0 - 0.09, z0), (x0, z1)), ((x1, z0), (x1 + 0.09, z1)), ((x0 - 0.09, z1), (x1 + 0.09, z1 + 0.1))):
        front.box((a[0], RECESS, a[1]), (b[0], RECESS + 0.035, b[1]), colour=CREAMC, skip='y', **OUT)
front.box((WIN[0] - 0.14, RECESS, F + WIN_SILL - 0.09), (WIN[1] + 0.14, RECESS + 0.14, F + WIN_SILL), colour=CREAMC, skip='y', **OUT)
sign = (-19.15, -15.9, F + 2.68, F + 3.24)
front.box((sign[0] - 0.07, RECESS, sign[2] - 0.07), (sign[1] + 0.07, RECESS + 0.05, sign[3] + 0.07), colour=(206, 170, 90), skip='y', **OUT)
front.card([(sign[1], RECESS + 0.055, sign[2]), (sign[0], RECESS + 0.055, sign[2]), (sign[0], RECESS + 0.055, sign[3]), (sign[1], RECESS + 0.055, sign[3])],
           (0, 1, 0), 'sign', light=1.0, outside=True)
front.card([(-22.88, RECESS + 0.01, F + 1.14), (-23.22, RECESS + 0.01, F + 1.14), (-23.22, RECESS + 0.01, F + 1.48), (-22.88, RECESS + 0.01, F + 1.48)],
           (0, 1, 0), 'tonight', light=1.0, outside=True)
for x, texture in ((-19.09, 'pp_poster1'), (-15.77, 'pp_poster2')):
    front.face([(x + 0.13, RECESS + 0.012, F + 1.1), (x - 0.13, RECESS + 0.012, F + 1.1), (x - 0.13, RECESS + 0.012, F + 1.5),
                (x + 0.13, RECESS + 0.012, F + 1.5)], (0, 1, 0), texture, fit=True, light=1.0, outside=True)
# A lamp on a bracket over the door.
front.rod((-22.3, RECESS, F + 2.55), (-22.3, RECESS + 0.22, F + 2.55), 0.012, colour=(40, 36, 34), **OUT)
front.rod((-22.3, RECESS + 0.22, F + 2.55), (-22.3, RECESS + 0.22, F + 2.35), 0.02, colour=(250, 214, 140), end_radius=0.085, sides=8, glow=True, both=True)
front.face([(DOOR[0], RECESS, PAVE), (DOOR[1], RECESS, PAVE), (DOOR[1], RECESS, F), (DOOR[0], RECESS, F)], (0, 1, 0), 'cj_wood5', tile=0.6, **OUT)
front.make('ar_pp_front').outside = True

sets.window(p, ((WIN[0] + WIN[1]) / 2, Y1, F), 270, width=WIN[1] - WIN[0], sill=WIN_SILL, height=WIN_HIGH, wall=RECESS - Y1, panes=3,
            frame=(222, 208, 170), drapes='half', cloth='ah_curtains1', cloth_colour=(170, 60, 60), seed=7)
p.texture('ah_curtains1', like=(sets.TEXTURES['ah_curtains1'], 'ah_curtains1'))
door = p.door('panel', (HINGE[0], HINGE[1], F), 0)


# ---------------------------------------------------------------------------------------------------------------- puppets
def puppet(m, x, y, z, look, head, cloth_cell, hat=None, scale=1.0, strings=None, robe=False, sit=False, hat_colour=(222, 180, 70)):
    """A marionette, 40 cm high, with its feet at z. look: (x, y) where its face looks. head: a cell of the faces.
    strings: the height of the cross that holds it, or None."""
    f = np.array((look[0], look[1], 0.0))
    f /= np.linalg.norm(f)
    r = np.array((-f[1], f[0], 0.0))       # to the right for who looks at the puppet
    s, o = scale, np.array((x, y, z), float)
    at = lambda a, b, c: o + (r * a + f * b + np.array((0, 0, c))) * s
    skin = SKINS[head]
    tint = tuple(min(255, int(v * 1.05)) for v in skin)
    # The head: a box with cut corners, the face in front.
    ring = [(-0.048, 0.0), (-0.03, 0.04), (0.03, 0.04), (0.048, 0.0), (0.03, -0.04), (-0.03, -0.04)]
    z0, z1 = 0.285, 0.39
    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        if i != 1:
            out = r * (a[0] + b[0]) + f * (a[1] + b[1])
            m.face([at(*a, z0), at(*b, z0), at(*b, z1), at(*a, z1)], out, colour=tint)
    m.face([at(*q, z1) for q in ring], (0, 0, 1), colour=tint)
    m.face([at(-0.03, 0.041, z0), at(0.03, 0.041, z0), at(0.03, 0.041, z1), at(-0.03, 0.041, z1)], f, 'pp_faces', uv=cell(head, inset=0.1), light=1.12)
    # The body and the limbs.
    low, wide = (0.02, 0.085) if robe else (0.13, 0.068)
    body = [(-1, -0.7), (-1, 0.7), (1, 0.7), (1, -0.7)]
    uv = cell(cloth_cell)
    for a, b in zip(body, body[1:] + body[:1]):
        out = r * (a[0] + b[0]) + f * (a[1] + b[1])
        m.face([at(a[0] * wide, a[1] * wide * 0.7, low), at(b[0] * wide, b[1] * wide * 0.7, low), at(b[0] * 0.036, b[1] * 0.036, 0.285),
                at(a[0] * 0.036, a[1] * 0.036, 0.285)], out, 'pp_cloth', uv=uv)
    m.face([at(a * wide, b * wide * 0.7, low) for a, b in body], (0, 0, -1), 'pp_cloth', uv=uv)     # people look up into it
    hands = []
    for side in (-1, 1):
        hand = at(side * 0.11, 0.035, 0.175)
        hands.append(hand)
        m.rod(at(side * 0.035, 0, 0.27), hand, 0.014 * s, 'pp_cloth', sides=3, end_radius=0.012 * s, uv=uv)
        m.box(hand - 0.012 * s, hand + 0.012 * s, colour=tint, skip='z')
        if not robe:
            foot = at(side * 0.04, 0.13, 0.14) if sit else at(side * 0.038, 0, 0.012)
            hip = at(side * 0.03, 0, 0.14)
            m.rod(hip, foot, 0.016 * s, 'pp_cloth', sides=3, uv=cell(TWEED if cloth_cell != TWEED else GREY))
            m.box(at(side * 0.038 - 0.02, -0.015, 0) if not sit else foot - (0.02, 0.02, 0.012), at(side * 0.038 + 0.02, 0.045, 0.02) if not sit
                  else foot + (0.02, 0.02, 0.012), colour=(70, 46, 34), skip='z')
    if hat == 'crown':
        for a, b in zip(ring, ring[1:] + ring[:1]):
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            out = r * mid[0] + f * mid[1]
            m.face([at(*a, z1), at(*b, z1), at(*b, z1 + 0.02), at(*mid, z1 + 0.055), at(*a, z1 + 0.02)], out, colour=hat_colour, both=True)
    elif hat == 'toque':
        m.rod(at(0, 0, z1), at(0, 0, z1 + 0.055), 0.035 * s, colour=(246, 244, 238), sides=7)
        m.rod(at(0, 0, z1 + 0.055), at(0, 0, z1 + 0.09), 0.055 * s, colour=(246, 244, 238), sides=7, caps=True)
    elif hat == 'cap':
        m.box(at(-0.05, -0.043, z1 - 0.006), at(0.05, 0.043, z1 + 0.022), colour=hat_colour, skip='z')
        m.face([at(-0.04, 0.042, z1), at(0.04, 0.042, z1), at(0.032, 0.075, z1 - 0.004), at(-0.032, 0.075, z1 - 0.004)], (0, 0, 1), colour=hat_colour, both=True)
    elif hat == 'point':
        m.rod(at(0, -0.005, z1), at(0.02, -0.02, z1 + 0.1), 0.046 * s, colour=hat_colour, sides=6, end_radius=0.002)
    elif hat == 'hood':
        for a, b in (((-0.056, 0.035), (-0.056, -0.048)), ((-0.056, -0.048), (0.056, -0.048)), ((0.056, -0.048), (0.056, 0.035))):
            out = r * (a[0] + b[0]) + f * (a[1] + b[1])
            m.face([at(*a, z0 - 0.01), at(*b, z0 - 0.01), at(*b, z1 + 0.012), at(*a, z1 + 0.012)], out, colour=(36, 34, 40), both=True)
        m.face([at(-0.056, 0.035, z1 + 0.012), at(0.056, 0.035, z1 + 0.012), at(0.056, -0.048, z1 + 0.012), at(-0.056, -0.048, z1 + 0.012)], (0, 0, 1),
               colour=(36, 34, 40), both=True)
    elif hat == 'ears':
        for side in (-1, 1):
            m.face([at(side * 0.045, 0.02, z1), at(side * 0.012, 0.02, z1), at(side * 0.038, 0.01, z1 + 0.045)], f, colour=skin, both=True)
    elif hat == 'hair':
        m.box(at(-0.052, -0.048, z0 + 0.01), at(0.052, -0.035, z1 + 0.012), colour=hat_colour, skip='z')
        m.box(at(-0.052, -0.048, z1), at(0.052, 0.035, z1 + 0.016), colour=hat_colour, skip='z')
    if strings is not None:
        cross = np.array((x, y, strings))
        for end in (at(0, 0, z1), *hands):
            m.thread(end, cross + r * float((end - o) @ r) * 0.6)
        m.box(cross - np.abs(r) * 0.08 - np.abs(f) * 0.012 - (0, 0, 0.012), cross + np.abs(r) * 0.08 + np.abs(f) * 0.012, 'cj_wood5', tile=0.3)


def bow_tie(m, at, look):
    f = np.array((look[0], look[1], 0.0))
    r = np.array((-f[1], f[0], 0.0))
    at = np.asarray(at, float)
    for side in (-1, 1):
        m.face([at, at + r * side * 0.035 + (0, 0, 0.018), at + r * side * 0.035 - (0, 0, 0.018)], f, colour=(210, 34, 34), both=True, light=1.3)


def dragon(m, x, y, z, look, strings, part):
    """One of the four parts of the dragon: 0 the head, 1 and 2 the body, 3 the tail."""
    f = np.array((look[0], look[1], 0.0))
    r = np.array((-f[1], f[0], 0.0))
    o = np.array((x, y, z), float)
    at = lambda a, b, c: o + r * a + f * b + np.array((0, 0, c))
    green, gold = (104, 164, 86), (224, 180, 70)
    box = lambda a, b, colour=green, texture='pp_white': m.box(at(*a), at(*b), texture, colour)
    if part == 0:
        box((-0.06, -0.05, 0.0), (0.06, 0.05, 0.11))
        box((-0.045, 0.05, 0.0), (0.045, 0.12, 0.055))
        m.face([at(-0.06, 0.052, 0.04), at(0.06, 0.052, 0.04), at(0.06, 0.052, 0.11), at(-0.06, 0.052, 0.11)], f, 'pp_faces',
               uv=[(0.04 / 4 + 0, 3.55 / 4), (0.96 / 4, 3.55 / 4), (0.96 / 4, 3.1 / 4), (0.04 / 4, 3.1 / 4)], light=1.2)
        for side in (-1, 1):
            m.rod(at(side * 0.04, -0.01, 0.11), at(side * 0.06, -0.05, 0.17), 0.014, colour=gold, end_radius=0.002, sides=4)
    elif part == 3:
        m.rod(at(-0.1, 0, 0.05), at(0.11, 0, 0.09), 0.05, 'pp_cloth', sides=5, end_radius=0.006, caps=True, uv=cell(SCALES))
        m.face([at(0.1, 0, 0.09), at(0.16, 0, 0.14), at(0.13, 0, 0.07)], f, colour=gold, both=True)
    else:
        m.rod(at(-0.09, 0, 0.06), at(0.09, 0, 0.06), 0.06, 'pp_cloth', sides=6, caps=True, uv=[(0.76, 0.24), (0.99, 0.24), (0.99, 0.01), (0.76, 0.01)])
        for side in (-1, 1):
            box((side * 0.05 - 0.018, -0.02, -0.035), (side * 0.05 + 0.018, 0.03, 0.01))
    if part in (1, 2, 3):
        for a in (-0.05, 0.02):
            m.face([at(a, 0, 0.11), at(a + 0.06, 0, 0.11), at(a + 0.03, 0, 0.16)], f, colour=gold, both=True)
    for a in (-0.04, 0.04):
        m.thread(at(a, 0, 0.1), (*(o + r * a)[:2], strings))
    m.box(np.array((x, y, strings)) - np.abs(r) * 0.07 - (0.012, 0.012, 0.012), np.array((x, y, strings)) + np.abs(r) * 0.07 + (0.012, 0.012, 0.0), 'cj_wood5', tile=0.3)


# ---------------------------------------------------------------------------------------------------------------- backstage: the rails
rail = Mesh()
RY = Y0 + 0.22
HANG = F + 2.2
rail.rod((KX + 0.18, RY, HANG + 0.03), (X1 - 0.02, RY, HANG + 0.03), 0.022, 'cj_wood5', sides=6)
rail.rod((KX + 0.18, RY, HANG - 0.62), (X1 - 0.02, RY, HANG - 0.62), 0.018, 'cj_wood5', sides=6)


def rail_two(u, row):
    return (u, RY + 0.0, HANG) if row == 0 else (u, RY + 0.07, HANG - 0.65)


# Sorted by play. Each entry: ('p', head, cloth, hat, colour of the hat) or ('d', part) or ('m') for Mister Death.
man = lambda head, cl, hat=None, col_=(222, 180, 70): ('p', head, cl, hat, col_)
PLAYS = [
    ('l0', [man(KING, BROCADE, 'crown'), man(QUEEN, PURPLE, 'crown'), man(4, BLUE, 'point', (60, 90, 150)), man(2, OCHRE, 'cap', (90, 60, 40)),
            man(GRAN, SPRIG, 'hair', (200, 196, 190)), man(5, TICKING, 'point', (200, 60, 50)), man(1, GREY)]),
    ('l1', [man(THIEF, STRIPED, 'cap', (50, 48, 54))] * 3 + [man(3, BLUE, 'cap', (40, 56, 100)), man(8, CHECKED, 'hair', (90, 60, 40))]),
    ('l3', [man(COOK, LINEN, 'toque'), man(7, SPOTTED, 'hair', (150, 90, 40)), man(COOK, CHECKED), man(QUEEN, LINEN, 'hair', (150, 90, 40)),
            man(3, TWEED, 'cap', (120, 96, 70)), man(1, BUFF, 'hair', (80, 60, 40))]),
    ('l2', [('d', 0), ('d', 1), ('d', 2), ('d', 3), man(SAILOR, STRIPED, 'cap', (230, 228, 220)), man(4, RED)]),
    ('l4', [('m',), man(0, GREY, 'hair', (90, 80, 70)), man(5, OCHRE), man(GRAN, PURPLE, 'hair', (220, 216, 210)), man(2, TWEED, 'cap', (60, 60, 66))]),
    ('l5', [man(CAT, OCHRE, 'ears'), man(SAILOR, BLUE, 'cap', (40, 50, 90)), man(CAT, BLACKCLOTH, 'ears'), man(4, SPRIG, 'hair', (60, 40, 30)),
            man(11, TWEED, 'point', (90, 110, 80))]),
]


def hang_up(entry, x, row, m, y=None, look=(0, 1)):
    z = HANG - 0.55 if row == 0 else HANG - 1.2
    top = HANG + 0.02 if row == 0 else HANG - 0.63
    y = RY if y is None else y
    if entry[0] == 'd':
        dragon(m, x, y, z + 0.18, look, top, entry[1])
    elif entry[0] == 'm':
        puppet(m, x, y, z, look, DEATH, BLACKCLOTH, 'hood', strings=top, robe=True)
        bow_tie(m, (x, y + 0.055, z + 0.268), look)
    else:
        _, head, cl, hat, hc = entry
        puppet(m, x, y, z, look, head, cl, hat, strings=top, hat_colour=hc)


# Three plays on the upper rail, three on the lower one.
PUPPETS = 0
span = (KX + 0.26, X1 - 0.1)
for row, plays in enumerate((PLAYS[:3], PLAYS[3:])):
    count = sum(len(q) for _, q in plays)
    step = (span[1] - span[0] - 2 * 0.1) / (count - 1)
    x = span[0]
    for label, group in plays:
        start = x
        for entry in group:
            hang_up(entry, x, row, rail)
            x += step
            PUPPETS += 1
        x += 0.1
        mid, z = (start + x - step - 0.1) / 2, HANG + 0.09 if row == 0 else HANG - 0.6
        rail.card([(mid + 0.22, RY + 0.075, z), (mid - 0.22, RY + 0.075, z), (mid - 0.22, RY + 0.075, z + 0.095), (mid + 0.22, RY + 0.075, z + 0.095)],
                  (0, 1, 0), label)
# Six more on a short rail on the wall of the kitchen: the ones that play the crowd.
WX = KX + 0.1 + 0.16
rail.rod((WX, Y0 + 0.35, F + 2.2), (WX, 59.15, F + 2.2), 0.02, 'cj_wood5', sides=6)
for i in range(6):
    y = Y0 + 0.5 + 0.2 * i
    puppet(rail, WX, y, F + 1.63, (1, 0), (1, 3, 8, 4, 2, 7)[i], (TWEED, SPRIG, GREY, CHECKED, OCHRE, BLUE)[i], (None, 'hair', 'cap', None, 'point', 'hair')[i],
           strings=F + 2.19, hat_colour=(110, 80, 60))
    PUPPETS += 1
rail.stop((KX + 0.1, Y0, F + 1.0), (X1, Y0 + 0.36, F + 2.3))
rail.make('ar_pp_rail')

# ---------------------------------------------------------------------------------------------------------------- the stage
stage = Mesh()
SX0, SX1 = STAGE[0], STAGE[1]
SZ0, SZ1 = F + STAGE[2], F + STAGE[3]
BACK = 60.66
# The floor of the little stage, and its box behind the wall.
stage.box((SX0 - 0.12, BACK, SZ0 - 0.05), (SX1 + 0.12, PW[1] + 0.14, SZ0), 'cj_wood5', (200, 170, 140), tile=0.6, skip='y')   # its back edge would be in the canvas
for x, f in ((SX0 - 0.1, 1), (SX1 + 0.1, -1)):
    stage.face([(x, BACK, SZ0), (x, PW[0], SZ0), (x, PW[0], SZ1 + 0.15), (x, BACK, SZ1 + 0.15)], (f, 0, 0), 'pp_dark')
    # boards outside, for the players
    stage.face([(x - 0.004 * f, BACK, SZ0 - 0.05), (x - 0.004 * f, PW[0], SZ0 - 0.05), (x - 0.004 * f, PW[0], SZ1 + 0.16),
                (x - 0.004 * f, BACK, SZ1 + 0.16)], (-f, 0, 0), 'cj_wood5', (190, 160, 130), tile=0.5)
stage.face([(SX0 - 0.1, BACK, SZ1 + 0.15), (SX1 + 0.1, BACK, SZ1 + 0.15), (SX1 + 0.1, PW[0], SZ1 + 0.15), (SX0 - 0.1, PW[0], SZ1 + 0.15)], (0, 0, -1),
           'pp_dark')
stage.face([(SX0 - 0.104, BACK, SZ1 + 0.16), (SX1 + 0.104, BACK, SZ1 + 0.16), (SX1 + 0.104, PW[0], SZ1 + 0.16), (SX0 - 0.104, PW[0], SZ1 + 0.16)],
           (0, 0, 1), 'cj_wood5', (190, 160, 130), tile=0.5)
for x, f in ((SX0, 1), (SX1, -1)):
    stage.face([(x, PW[0], SZ0), (x, PW[1], SZ0), (x, PW[1], SZ1), (x, PW[0], SZ1)], (f, 0, 0), 'cj_wood5', tile=0.5)
stage.face([(SX0, PW[0], SZ1), (SX1, PW[0], SZ1), (SX1, PW[1], SZ1), (SX0, PW[1], SZ1)], (0, 0, -1), 'cj_wood5', tile=0.5)
# The painted harbour, and the dark above it where the strings go.
drop = F + 1.7
stage.face([(SX0 - 0.1, BACK + 0.012, SZ0), (SX1 + 0.1, BACK + 0.012, SZ0), (SX1 + 0.1, BACK + 0.012, drop), (SX0 - 0.1, BACK + 0.012, drop)],
           (0, 1, 0), 'pp_harbour', fit=True, light=1.35)
stage.face([(SX0 - 0.1, BACK + 0.012, drop), (SX1 + 0.1, BACK + 0.012, drop), (SX1 + 0.1, BACK + 0.012, SZ1 + 0.15), (SX0 - 0.1, BACK + 0.012, SZ1 + 0.15)],
           (0, 1, 0), 'pp_dark')
# The back of the flat that the players see: canvas on a frame, down to the floor.
stage.face([(SX0 - 0.14, BACK, F), (SX1 + 0.14, BACK, F), (SX1 + 0.14, BACK, SZ1 + 0.16), (SX0 - 0.14, BACK, SZ1 + 0.16)], (0, -1, 0), colour=(150, 126, 92), both=True)
for (x0, z0), (x1, z1) in (((SX0 - 0.12, F + 0.36), (-18.02, F + 1.02)), ((-17.98, F + 0.36), (SX1 + 0.12, F + 1.02))):
    stage.rod((x0, BACK - 0.018, z0), (x1, BACK - 0.018, z1), 0.018, 'cj_wood5', sides=4)
for x, z, r, hue in ((-18.32, 1.38, 0.07, (60, 120, 170)), (-18.2, 1.3, 0.04, (60, 120, 170)), (-17.66, 0.62, 0.05, (90, 130, 70)),
                     (-17.78, 1.46, 0.035, (214, 170, 80))):
    stage.face([(x + r * math.cos(a), BACK - 0.004, F + z + r * math.sin(a) * (0.7 + 0.3 * (i % 2))) for i, a in enumerate(np.linspace(0, 2 * math.pi, 8)[:-1])],
               (0, -1, 0), colour=hue)
for x in (SX0 - 0.14, -18.0, SX1 + 0.14):
    stage.box((x - 0.025, BACK - 0.03, F), (x + 0.025, BACK, F + 1.74), 'cj_wood5', tile=0.5, skip='Y')
for z in (F + 0.3, F + 1.68):
    stage.box((SX0 - 0.16, BACK - 0.03, z), (SX1 + 0.16, BACK, z + 0.06), 'cj_wood5', tile=0.5, skip='Y')
stage.stop((SX0 - 0.16, BACK - 0.03, F), (SX1 + 0.16, PW[0], F + 2.1))
# Players on the stage.
puppet(stage, -18.24, 61.05, SZ0, (0.2, 1), SAILOR, STRIPED, 'cap', strings=SZ1 + 0.14, hat_colour=(232, 230, 224))
puppet(stage, -17.74, 61.15, SZ0, (-0.3, 1), CAT, OCHRE, 'ears', scale=0.75, strings=SZ1 + 0.14)
# The front of the stage: a gilt frame, velvet on both sides and above, a skirt below.
Y = PW[1]
GILT = (206, 148, 34)
for a, b in (((SX0 - 0.07, SZ0 - 0.05), (SX0, SZ1 + 0.07)), ((SX1, SZ0 - 0.05), (SX1 + 0.07, SZ1 + 0.07)), ((SX0, SZ1), (SX1, SZ1 + 0.07))):
    stage.box((a[0], Y, a[1]), (b[0], Y + 0.04, b[1]), colour=GILT, skip='y')


def drape(m, x0, x1, y, z0, z1, folds=5, deep=0.05, axis=0, texture='pp_velvet'):
    """A curtain in folds that faces +y."""
    xs = np.linspace(x0, x1, folds * 2 + 1)
    ys = [y + deep * (i % 2) for i in range(len(xs))]
    for i in range(len(xs) - 1):
        n = (-(ys[i + 1] - ys[i]), xs[i + 1] - xs[i], 0)
        m.face([(xs[i], ys[i], z0), (xs[i + 1], ys[i + 1], z0), (xs[i + 1], ys[i + 1], z1), (xs[i], ys[i], z1)], n, texture, tile=0.5, both=True)


drape(stage, SX0 - 0.42, SX0 - 0.07, Y + 0.03, F + 0.04, SZ1 + 0.12, 4)
drape(stage, SX1 + 0.07, SX1 + 0.42, Y + 0.03, F + 0.04, SZ1 + 0.12, 4)
drape(stage, SX0 - 0.46, SX1 + 0.46, Y + 0.085, SZ1 + 0.09, SZ1 + 0.38, 11, 0.035)
stage.box((SX0 - 0.5, Y, SZ1 + 0.38), (SX1 + 0.5, Y + 0.15, SZ1 + 0.44), 'cj_wood5', (220, 180, 140), skip='y', tile=0.5)
drape(stage, SX0 - 0.07, SX1 + 0.07, Y + 0.09, F + 0.04, SZ0 - 0.05, 9, 0.03)
# Footlights: five shells along the lip.
for i in range(5):
    x = SX0 + 0.1 + 0.2 * i
    stage.rod((x, Y + 0.12, SZ0), (x, Y + 0.13, SZ0 + 0.035), 0.022, colour=(140, 100, 40), end_radius=0.034, sides=6, both=True)
    stage.face([(x - 0.02, Y + 0.108, SZ0 + 0.004), (x + 0.02, Y + 0.108, SZ0 + 0.004), (x + 0.015, Y + 0.104, SZ0 + 0.032), (x - 0.015, Y + 0.104, SZ0 + 0.032)],
               (0, -1, 0), colour=(255, 226, 150), glow=True)
stage.stop((SX0 - 0.5, Y, F), (SX1 + 0.5, Y + 0.16, SZ0))
# The curtain of the way behind the stage, drawn to both sides.
for x0, x1 in ((CURTAIN[0] - 0.14, CURTAIN[0] + 0.1), (CURTAIN[1] - 0.1, CURTAIN[1] + 0.14)):
    drape(stage, x0, x1, Y + 0.02, F + 0.03, F + CURTAIN[2] + 0.06, 3, 0.06)
stage.rod((CURTAIN[0] - 0.2, Y + 0.08, F + CURTAIN[2] + 0.09), (CURTAIN[1] + 0.2, Y + 0.08, F + CURTAIN[2] + 0.09), 0.018, colour=(196, 156, 80))
drape(stage, CURTAIN[0] - 0.14, CURTAIN[1] + 0.14, Y + 0.02, F + CURTAIN[2] - 0.12, F + CURTAIN[2] + 0.08, 9, 0.04)
# The bridge of the players: a low platform and the rail that they lean on.
stage.box((-19.05, 59.55, F), (-16.95, 60.6, F + 0.2), 'mp_diner_wood', (190, 160, 130), skip='z', tile=1.0, stop=True)
stage.rod((-19.05, 60.48, F + 1.68), (-16.95, 60.48, F + 1.68), 0.028, 'cj_wood5', sides=6, caps=True)
for x in (-19.0, -17.0):
    stage.rod((x, 60.48, F + 0.2), (x, 60.48, F + 1.68), 0.025, 'cj_wood5', sides=6)
    stage.stop((x - 0.03, 60.45, F + 0.2), (x + 0.03, 60.51, F + 1.7))
for x, hue in ((-18.55, (150, 40, 40)), (-17.35, (60, 100, 70))):    # two spare control crosses on the rail
    stage.box((x - 0.1, 60.45, F + 1.71), (x + 0.1, 60.51, F + 1.73), colour=hue)
    stage.box((x - 0.012, 60.38, F + 1.73), (x + 0.012, 60.56, F + 1.75), colour=hue)
stage.make('ar_pp_stage')

# ---------------------------------------------------------------------------------------------------------------- the chairs
chairs = Mesh()
HUES = [(150, 104, 66), (110, 62, 40), (206, 190, 156), (70, 110, 104), (168, 60, 50), (222, 214, 196), (78, 96, 140), (188, 144, 72),
        (96, 120, 70), (60, 44, 36), (182, 110, 96), (128, 128, 132), (140, 84, 46), (214, 172, 80), (102, 62, 96), (172, 146, 112)]
COLUMNS = (-19.02, -18.34, -17.66, -16.98)
ROWS = (62.75, 63.6, 64.45, 65.3)
KINDS = (2, 0, 1, 3, 1, 3, 0, 2, 0, 2, 3, 1, 3, 1, 2, 0)


def chair(m, x, y, kind, hue, pad):
    """A chair that looks at the stage, towards -y."""
    wood = dict(texture='cj_wood5', colour=tuple(min(255, int(v * 1.25)) for v in hue))
    paint = dict(texture='pp_white', colour=hue)
    look = wood if kind in (0, 3) else paint
    w, front_, back = 0.22, y - 0.21, y + 0.21
    for lx in (x - w + 0.025, x + w - 0.025):
        for ly in (front_ + 0.025, back - 0.025):
            if kind == 3:       # crossed legs of a folding chair
                m.rod((lx, ly, F), (lx, y - (ly - y) * 0.8, F + 0.43), 0.012, colour=(96, 100, 106), sides=4)
            else:
                m.box((lx - 0.022, ly - 0.022, F), (lx + 0.022, ly + 0.022, F + 0.42), skip='zZ', **look)
    m.box((x - w, front_, F + 0.42), (x + w, back, F + 0.46), **look)
    if kind == 2:       # a cushion, and a padded back
        m.plain_cloth((x - w + 0.02, front_ + 0.02, F + 0.46), (x + w - 0.02, back - 0.05, F + 0.5), pad, skip='z')
    for lx in (x - w + 0.025, x + w - 0.025):
        m.box((lx - 0.022, back - 0.045, F + 0.46), (lx + 0.022, back, F + (0.98 if kind == 1 else 0.88)), skip='z', **look)
    if kind == 0:       # two boards
        for z in (0.62, 0.78):
            m.box((x - w + 0.045, back - 0.035, F + z), (x + w - 0.045, back - 0.012, F + z + 0.08), **look)
    elif kind == 1:     # spindles under a round rail
        m.box((x - w, back - 0.04, F + 0.9), (x + w, back - 0.008, F + 0.99), **look)
        for lx in (-0.09, 0.0, 0.09):
            m.rod((x + lx, back - 0.025, F + 0.46), (x + lx, back - 0.025, F + 0.9), 0.009, colour=hue, sides=4)
    elif kind == 2:
        m.plain_cloth((x - w + 0.045, back - 0.05, F + 0.56), (x + w - 0.045, back - 0.01, F + 0.86), pad)
    else:
        m.box((x - w + 0.045, back - 0.03, F + 0.7), (x + w - 0.045, back - 0.008, F + 0.87), **paint)
    m.stop((x - w, front_, F), (x + w, back, F + 0.45))
    m.stop((x - w, back - 0.05, F + 0.45), (x + w, back, F + 0.95))


for j, y in enumerate(ROWS):
    for i, x in enumerate(COLUMNS):
        k = j * 4 + i
        chair(chairs, x, y, KINDS[k], HUES[(k * 7 + 3) % 16], (BROCADE, CHECKED, BLUE, SPRIG, OCHRE, PURPLE)[k % 6])
# The chair that is kept: a ribbon on its back and a card on the seat.
kx, ky = COLUMNS[1], ROWS[0]
chairs.box((kx - 0.24, ky + 0.155, F + 0.8), (kx + 0.24, ky + 0.225, F + 0.85), colour=(196, 34, 40))
chairs.card([(kx + 0.1, ky + 0.06, F + 0.47), (kx - 0.1, ky + 0.06, F + 0.47), (kx - 0.1, ky - 0.04, F + 0.47), (kx + 0.1, ky - 0.04, F + 0.47)], (0, 0, 1), 'reserved')
chairs.make('ar_pp_chairs')

# ---------------------------------------------------------------------------------------------------------------- the workshop
bench = Mesh()
BX = X1 - 0.62
BY0, BY1 = 58.35, 60.55
bench.box((BX, BY0, F + 0.82), (X1, BY1, F + 0.88), 'cj_wood5', (230, 200, 160), tile=0.6)
for x in (BX + 0.05, X1 - 0.07):
    for y in (BY0 + 0.05, BY1 - 0.07):
        bench.box((x - 0.03, y - 0.03, F), (x + 0.03, y + 0.03, F + 0.82), 'cj_wood1', skip='zZ', tile=0.6)
bench.box((BX + 0.04, BY0 + 0.05, F + 0.2), (X1, BY1 - 0.05, F + 0.23), 'cj_wood1', tile=0.8)
bench.stop((BX, BY0, F), (X1, BY1, F + 0.9))
T = F + 0.88
LIME = (246, 222, 172)
for x, y, w, d_, h in ((-15.62, 58.5, 0.11, 0.11, 0.2), (-15.52, 58.68, 0.09, 0.09, 0.15), (-15.72, 58.72, 0.2, 0.08, 0.07), (-15.6, 58.9, 0.08, 0.14, 0.06)):
    bench.box((x - w / 2, y - d_ / 2, T), (x + w / 2, y + d_ / 2, T + h), 'cj_wood5', LIME, skip='z', tile=0.3)
for x, y in ((-15.6, 58.0 + 0.5),):
    bench.box((-15.7, 60.05, F + 0.23), (-15.45, 60.45, F + 0.45), 'cj_wood5', LIME, tile=0.3)
# A head that is half carved, in the vise.
bench.box((BX - 0.02, 59.28, T - 0.03), (BX + 0.16, 59.34, T + 0.05), colour=(70, 74, 80))
bench.box((BX - 0.02, 59.46, T - 0.03), (BX + 0.16, 59.52, T + 0.05), colour=(70, 74, 80))
bench.box((BX + 0.02, 59.34, T), (BX + 0.12, 59.46, T + 0.12), 'cj_wood5', LIME, tile=0.3)
bench.face([(BX + 0.018, 59.445, T + 0.02), (BX + 0.018, 59.355, T + 0.02), (BX + 0.018, 59.355, T + 0.11), (BX + 0.018, 59.445, T + 0.11)],
           (-1, 0, 0), 'pp_faces', uv=cell(2, inset=0.14), colour=(236, 232, 200))
# A tray of eyes.
bench.box((-15.95, 59.62, T), (-15.7, 59.92, T + 0.02), 'cj_wood1', tile=0.5)
for i in range(4):
    for j in range(3):
        x, y = -15.9 + 0.07 * j, 59.66 + 0.075 * i
        bench.rod((x, y, T + 0.02), (x, y, T + 0.036), 0.022, colour=(250, 248, 240), sides=6, caps=True)
        bench.rod((x, y, T + 0.036), (x, y, T + 0.039), 0.009, colour=((60, 90, 150), (90, 60, 30), (60, 110, 60))[j], sides=5, caps=True)
# Pairs of tiny shoes.
for i, hue in enumerate(((150, 40, 40), (40, 36, 34), (60, 80, 130), (170, 130, 60))):
    y = 59.98 + 0.13 * i
    for dy in (0, 0.05):
        bench.box((-15.9, y + dy, T), (-15.82, y + dy + 0.035, T + 0.03), colour=hue, skip='z')
        bench.box((-15.875, y + dy, T + 0.03), (-15.82, y + dy + 0.035, T + 0.055), colour=hue, skip='z')
# Chisels and knives in a row, pots of paint with brushes.
for i, long_ in enumerate((0.2, 0.17, 0.22, 0.15, 0.19)):
    y = 58.55 + 0.085 * i
    bench.rod((BX + 0.04, y, T + 0.014), (BX + 0.13, y, T + 0.014), 0.014, 'cj_wood5', sides=5, caps=True)
    bench.rod((BX + 0.13, y, T + 0.014), (BX + long_ + 0.05, y, T + 0.01), 0.006, colour=(190, 196, 204), sides=4)
for i, hue in enumerate(((200, 50, 40), (232, 190, 160), (50, 70, 130), (40, 40, 40))):
    x, y = -15.48, 59.12 + 0.11 * i
    bench.rod((x, y, T), (x, y, T + 0.08), 0.04, colour=(190, 190, 186), sides=7)
    bench.rod((x, y, T + 0.07), (x, y, T + 0.072), 0.036, colour=hue, sides=7, caps=True)
    bench.rod((x, y, T + 0.05), (x - 0.06, y + 0.02, T + 0.19), 0.006, 'cj_wood5', sides=4)
# The wall of heads: from sad at the left to happy at the right. Who stands before the bench looks to +x, so left is +y.
for row, z in enumerate((F + 1.35, F + 1.75)):
    bench.box((X1 - 0.1, BY0 + 0.05, z - 0.03), (X1, BY1 - 0.05, z), 'cj_wood5', tile=0.6, skip='X')
    for i in range(6):
        y = 60.3 - 0.35 * i
        mood = i
        x0 = X1 - 0.1
        tint = tuple(min(255, v + 8) for v in SKINS[mood])
        if row:
            bench.box((x0, y - 0.06, z), (X1 - 0.02, y + 0.06, z + 0.15), colour=tint, skip='zxX')
            bench.face([(x0, y + 0.06, z), (x0, y - 0.06, z), (x0, y - 0.06, z + 0.15), (x0, y + 0.06, z + 0.15)], (-1, 0, 0), 'pp_faces',
                       uv=cell(mood), light=1.2)
        else:
            bench.box((x0 + 0.01, y - 0.045, z), (X1 - 0.02, y + 0.045, z + 0.11), colour=tint, skip='zx')
            bench.face([(x0 + 0.01, y + 0.045, z), (x0 + 0.01, y - 0.045, z), (x0 + 0.01, y - 0.045, z + 0.11), (x0 + 0.01, y + 0.045, z + 0.11)],
                       (-1, 0, 0), 'pp_faces', uv=cell(mood), light=1.2)
bench.stop((X1 - 0.12, BY0, F + 1.3), (X1, BY1, F + 1.95))
# A costume trunk under the rail, and a stool at the bench.
bench.box((-20.5, Y0, F), (-19.5, Y0 + 0.5, F + 0.45), 'cj_wood1', (150, 100, 70), skip='z', tile=0.8, stop=True)
for x in (-20.35, -19.65):
    bench.box((x - 0.04, Y0, F + 0.005), (x + 0.04, Y0 + 0.51, F + 0.465), colour=(80, 76, 72), skip='z')
bench.face([(-20.1, Y0 + 0.44, F + 0.47), (-19.9, Y0 + 0.44, F + 0.47), (-19.95, Y0 + 0.62, F + 0.3), (-20.15, Y0 + 0.62, F + 0.32)], (0, 1, 1),
           'pp_cloth', uv=cell(BROCADE), both=True)
SX, SY = -16.7, 60.55
bench.rod((SX, SY, F + 0.42), (SX, SY, F + 0.47), 0.17, 'cj_wood5', sides=9, caps=True)
for dx, dy in ((-0.11, -0.11), (0.11, -0.11), (-0.11, 0.11), (0.11, 0.11)):
    bench.rod((SX + dx * 1.2, SY + dy * 1.2, F), (SX + dx * 0.6, SY + dy * 0.6, F + 0.43), 0.018, 'cj_wood5', sides=4)
bench.stop((SX - 0.17, SY - 0.17, F), (SX + 0.17, SY + 0.17, F + 0.45))
# Shavings on the floor.
for i in range(16):
    rng_ = np.random.default_rng(100 + i)
    x, y = -16.0 - rng_.random() * 0.7, 58.6 + rng_.random() * 1.7
    a = rng_.random() * 6.3
    u, v = np.array((math.cos(a), math.sin(a), 0)) * 0.05, np.array((-math.sin(a), math.cos(a), 0)) * 0.014
    at = np.array((x, y, F + 0.006 + 0.0002 * i))
    bench.face([at - u - v, at + u - v, at + u + v, at - u + v], (0, 0, 1), 'cj_wood5', LIME)
bench.make('ar_pp_bench')

# ---------------------------------------------------------------------------------------------------------------- the foyer
foyer = Mesh()
# The table with the cash box, against the front wall beside the door.
TX0, TX1 = -21.72, -21.1
foyer.box((TX0, Y1 - 0.45, F + 0.72), (TX1, Y1, F + 0.76), 'cj_wood5', tile=0.6)
foyer.box((TX0 - 0.01, Y1 - 0.46, F + 0.3), (TX1 + 0.01, Y1, F + 0.72), 'pp_velvet', skip='zZY', tile=0.5)
for x in (TX0 + 0.04, TX1 - 0.04):
    for y in (Y1 - 0.4, Y1 - 0.05):
        foyer.box((x - 0.025, y - 0.025, F), (x + 0.025, y + 0.025, F + 0.3), 'cj_wood1', skip='zZ', tile=0.6)
foyer.stop((TX0, Y1 - 0.46, F), (TX1, Y1, F + 0.78))
foyer.box((-21.5, Y1 - 0.34, F + 0.76), (-21.22, Y1 - 0.12, F + 0.86), colour=(56, 96, 74))
foyer.box((-21.4, Y1 - 0.345, F + 0.79), (-21.32, Y1 - 0.34, F + 0.82), colour=(220, 190, 100))
foyer.rod((-21.62, Y1 - 0.28, F + 0.76), (-21.62, Y1 - 0.28, F + 0.83), 0.05, colour=(232, 180, 190), sides=9, caps=True)     # a roll of tickets
foyer.card([(-21.62, Y1 - 0.02, F + 1.02), (-21.2, Y1 - 0.02, F + 1.02), (-21.2, Y1 - 0.02, F + 1.15), (-21.62, Y1 - 0.02, F + 1.15)], (0, -1, 0), 'cash')
# The rack of small coats on the west wall, at the height of children.
HOOKS = F + 1.15
foyer.box((X0, 64.55, HOOKS - 0.03), (X0 + 0.035, 66.1, HOOKS + 0.07), 'cj_wood5', tile=0.6, skip='x')


def coat(m, x, y, z, hue, patch_=None):
    """A small coat that hangs on a wall that faces +x. z: the hook."""
    tex = dict(texture='pp_cloth', uv=cell(patch_)) if patch_ is not None else dict(texture='pp_white', colour=hue)
    m.rod((x - 0.07, y, z), (x, y, z), 0.008, colour=(190, 190, 190), sides=4)
    ring = [(y - 0.15, z - 0.52), (y + 0.15, z - 0.52), (y + 0.1, z - 0.02), (y - 0.1, z - 0.02)]
    m.face([(x, a, b) for a, b in ring], (1, 0, 0), **tex)
    for (a0, b0), (a1, b1) in zip(ring, ring[1:] + ring[:1]):
        m.face([(x, a0, b0), (x, a1, b1), (x - 0.05, a1, b1), (x - 0.05, a0, b0)], (0, a0 + a1 - 2 * y, b0 + b1 - 2 * (z - 0.27)), colour=hue)
    for side in (-1, 1):
        m.rod((x - 0.02, y + side * 0.09, z - 0.07), (x - 0.01, y + side * 0.17, z - 0.36), 0.035, colour=hue, sides=5, end_radius=0.028, caps=True)
    for k in range(3):
        m.rod((x, y, z - 0.14 - 0.1 * k), (x + 0.008, y, z - 0.14 - 0.1 * k), 0.012, colour=(40, 32, 30), sides=5, caps=True)


for y, hue, patch_ in ((64.75, (70, 100, 150), None), (65.08, (200, 150, 50), None), (65.41, (90, 120, 80), TWEED)):
    coat(foyer, X0 + 0.085, y, HOOKS + 0.02, hue, patch_)
coat(foyer, X0 + 0.085, 65.9, HOOKS + 0.02, (190, 36, 40))
foyer.card([(X0 + 0.04, 65.82, HOOKS + 0.1), (X0 + 0.04, 65.98, HOOKS + 0.1), (X0 + 0.04, 65.98, HOOKS + 0.18), (X0 + 0.04, 65.82, HOOKS + 0.18)], (1, 0, 0), 'tag')
foyer.stop((X0, 64.55, F + 0.5), (X0 + 0.14, 66.1, F + 1.2))
# A basket for umbrellas and a bench for boots under the coats.
foyer.box((X0, 64.6, F + 0.22), (X0 + 0.28, 65.55, F + 0.27), 'cj_wood5', tile=0.6)
for y in (64.65, 65.5):
    foyer.box((X0 + 0.02, y - 0.02, F), (X0 + 0.26, y + 0.02, F + 0.22), 'cj_wood1', skip='zZ', tile=0.6)
for y, hue in ((64.8, (210, 170, 40)), (64.92, (210, 170, 40)), (65.25, (60, 110, 70)), (65.37, (60, 110, 70))):
    foyer.box((X0 + 0.06, y - 0.045, F), (X0 + 0.22, y + 0.045, F + 0.06), colour=hue, skip='z')
    foyer.box((X0 + 0.06, y - 0.045, F + 0.06), (X0 + 0.13, y + 0.045, F + 0.19), colour=hue, skip='z')
foyer.stop((X0, 64.6, F), (X0 + 0.28, 65.55, F + 0.28))
# The programme of the week on the back wall of the foyer.
Y = FY + 0.05
foyer.box((-22.87, Y, F + 0.93), (-21.9, Y + 0.025, F + 2.23), 'cj_wood5', tile=0.6, skip='y')
foyer.card([(-21.95, Y + 0.03, F + 0.98), (-22.82, Y + 0.03, F + 0.98), (-22.82, Y + 0.03, F + 2.18), (-21.95, Y + 0.03, F + 2.18)], (0, 1, 0), 'programme', light=1.25)


def mat(m, x0, x1, y0, y1, hue, edge):
    for k, (inset, colour) in enumerate(((0, edge), (0.07, hue))):
        m.face([(x0 + inset, y0 + inset, F + 0.008 + 0.004 * k), (x1 - inset, y0 + inset, F + 0.008 + 0.004 * k),
                (x1 - inset, y1 - inset, F + 0.008 + 0.004 * k), (x0 + inset, y1 - inset, F + 0.008 + 0.004 * k)], (0, 0, 1), 'pp_cloth' if k else 'pp_white',
               colour, uv=cell(TICKING if x1 - x0 > 2 else CHECKED) if k else None)


mat(foyer, -22.85, -21.75, 64.9, 66.3, WHITE, (90, 40, 34))
foyer.make('ar_pp_foyer')

# ---------------------------------------------------------------------------------------------------------------- the front room
room = Mesh()
# The corner of the living room: the piano, its stool, a lamp and the books.
PY0, PY1 = 61.75, 63.2
DARK = dict(texture='cj_wood1', colour=(120, 78, 56), tile=0.8)
room.box((X0, PY0, F), (X0 + 0.42, PY1, F + 1.2), skip='xz', stop=True, **DARK)
room.box((X0 + 0.42, PY0 + 0.05, F + 0.68), (X0 + 0.66, PY1 - 0.05, F + 0.76), **DARK)
for y in (PY0 + 0.07, PY1 - 0.07):
    room.box((X0 + 0.55, y - 0.035, F), (X0 + 0.62, y + 0.035, F + 0.68), skip='zZ', **DARK)
room.box((X0 + 0.45, PY0 + 0.11, F + 0.76), (X0 + 0.62, PY1 - 0.11, F + 0.775), colour=(240, 236, 222))
for i in range(20):
    if i % 7 not in (2, 6):
        y = PY0 + 0.15 + 0.06 * i
        room.box((X0 + 0.45, y, F + 0.775), (X0 + 0.55, y + 0.026, F + 0.787), colour=(26, 22, 22), skip='z')
room.stop((X0 + 0.42, PY0, F + 0.6), (X0 + 0.66, PY1, F + 0.8))
room.box((X0 + 0.42, PY0 + 0.45, F + 0.86), (X0 + 0.44, PY1 - 0.45, F + 1.12), colour=(236, 228, 204), skip='x')
room.face([(X0 + 0.442, PY0 + 0.46, F + 0.87), (X0 + 0.442, PY1 - 0.46, F + 0.87), (X0 + 0.442, PY1 - 0.46, F + 1.11),
           (X0 + 0.442, PY0 + 0.46, F + 1.11)], (1, 0, 0), 'pp_notes', uv=[(0, 0.5), (1, 0.5), (1, 0), (0, 0)], light=1.15)
for y, hue in ((PY0 + 0.25, (190, 140, 70)), (PY1 - 0.3, (90, 120, 110))):
    room.rod((X0 + 0.2, y, F + 1.2), (X0 + 0.2, y, F + 1.36), 0.05, colour=hue, end_radius=0.025, sides=8, caps=True)
puppet(room, X0 + 0.22, 62.48, F + 1.07, (1, 0), 3, SPOTTED, 'point', hat_colour=(70, 110, 160), sit=True)
# The stool of the piano.
room.box((X0 + 0.98, 62.25, F + 0.42), (X0 + 1.32, 62.7, F + 0.5), 'pp_velvet', tile=0.5)
for x in (X0 + 1.01, X0 + 1.29):
    for y in (62.28, 62.67):
        room.box((x - 0.02, y - 0.02, F), (x + 0.02, y + 0.02, F + 0.42), skip='zZ', **DARK)
room.stop((X0 + 0.98, 62.25, F), (X0 + 1.32, 62.7, F + 0.5))
# A standard lamp in the corner, and a shelf of books under the programme wall.
room.rod((-23.3, 63.75, F), (-23.3, 63.75, F + 0.03), 0.16, colour=(60, 50, 44), sides=9, caps=True)
room.rod((-23.3, 63.75, F), (-23.3, 63.75, F + 1.45), 0.018, colour=(176, 140, 74), sides=6)
room.rod((-23.3, 63.75, F + 1.4), (-23.3, 63.75, F + 1.68), 0.2, colour=(246, 202, 130), end_radius=0.12, sides=10, glow=True, both=True)
room.stop((-23.45, 63.6, F), (-23.15, 63.9, F + 1.7))
SB0, SB1 = -22.7, -21.3
BY = FY - 0.05
for x in (SB0, SB1 - 0.03):
    room.box((x, BY - 0.28, F), (x + 0.03, BY, F + 1.5), skip='zY', **DARK)
for z in (0.1, 0.55, 1.0, 1.47):
    room.box((SB0, BY - 0.28, F + z), (SB1, BY, F + z + 0.03), skip='Y', **DARK)
rng_ = np.random.default_rng(7)
for z in (0.13, 0.58, 1.03):
    x = SB0 + 0.05
    while x < SB1 - 0.1:
        w, h = 0.03 + rng_.random() * 0.035, 0.24 + rng_.random() * 0.12
        hue = HUES[int(rng_.integers(16))]
        room.box((x, BY - 0.22 - rng_.random() * 0.03, F + z), (x + w - 0.004, BY - 0.02, F + z + h), colour=hue, skip='zY')
        x += w + (0.09 if rng_.random() < 0.08 else 0)
room.stop((SB0, BY - 0.28, F), (SB1, BY, F + 1.55))
puppet(room, -21.65, BY - 0.14, F + 1.37, (0, -1), KING, BROCADE, 'crown', sit=True)
mat(room, -19.45, -16.55, 61.75, 62.45, WHITE, (60, 30, 40))
# Posters on the east wall, and a shelf with a paper boat of the harbour play.
for y, texture in ((62.6, 'pp_poster1'), (64.3, 'pp_poster2')):
    room.box((X1 - 0.025, y - 0.36, F + 1.18), (X1, y + 0.36, F + 2.22), 'cj_wood5', tile=0.6, skip='X')
    room.face([(X1 - 0.03, y + 0.32, F + 1.22), (X1 - 0.03, y - 0.32, F + 1.22), (X1 - 0.03, y - 0.32, F + 2.18), (X1 - 0.03, y + 0.32, F + 2.18)],
              (-1, 0, 0), texture, fit=True, light=1.2)
# A low chest under the window, with the cushions for the children who sit on the floor.
room.box((-18.6, Y1 - 0.42, F), (-16.5, Y1, F + 0.45), 'cj_wood1', (170, 120, 86), skip='zY', tile=0.8, stop=True)
for i, patch_ in enumerate((SPOTTED, CHECKED, TICKING, SPRIG)):
    x = -18.4 + 0.5 * i
    room.plain_cloth((x - 0.19, Y1 - 0.38, F + 0.45), (x + 0.19, Y1 - 0.04, F + 0.53 + 0.02 * (i % 2)), patch_, skip='z')
# Paper lanterns.
for x, y, hue in ((-22.3, 65.5, (250, 214, 150)), (-22.3, 62.8, (250, 214, 150)), (-18.0, 64.0, (240, 160, 110)), (-18.1, 58.9, (250, 232, 190))):
    room.thread((x, y, C), (x, y, C - 0.35), (60, 50, 40), 0.004)
    room.rod((x, y, C - 0.6), (x, y, C - 0.48), 0.08, colour=hue, end_radius=0.17, sides=10, glow=True, both=True)
    room.rod((x, y, C - 0.48), (x, y, C - 0.36), 0.17, colour=hue, end_radius=0.08, sides=10, glow=True, both=True)
# A string of little flags along the front room.
for i in range(14):
    x = -20.6 + 0.36 * i
    z = C - 0.14 - 0.12 * math.sin(math.pi * (i + 0.5) / 14)
    hue = ((196, 60, 50), (228, 190, 80), (70, 120, 120), (222, 214, 196))[i % 4]
    room.face([(x, 62.4, z), (x + 0.26, 62.4, z), (x + 0.13, 62.4, z - 0.19)], (0, 1, 0), colour=hue, both=True)
    room.thread((x, 62.4, z), (x + 0.36, 62.4, C - 0.14 - 0.12 * math.sin(math.pi * (i + 1.5) / 14)), (90, 80, 60), 0.004)
room.make('ar_pp_room')

# ---------------------------------------------------------------------------------------------------------------- the kitchen
sets.kitchen(p, (X0, 59.3, F), 0, units=('fridge', 'cooker', 'sink'), style='green', splash=None, wall_shelf=False, things=0, seed=3)
kit_ = Mesh()
# The table stands against the wall with the stage. Two chairs for the players, and a high chair for the third.
TXa, TXb, TYa, TYb = -22.45, -21.8, PW[0] - 0.72, PW[0]
kit_.plain_cloth((TXa, TYa, F + 0.71), (TXb, TYb, F + 0.74), CHECKED)
kit_.box((TXa + 0.03, TYa + 0.03, F + 0.63), (TXb - 0.03, TYb - 0.03, F + 0.71), 'cj_wood5', tile=0.6, skip='zZ')
for x in (TXa + 0.07, TXb - 0.07):
    for y in (TYa + 0.07, TYb - 0.07):
        kit_.box((x - 0.025, y - 0.025, F), (x + 0.025, y + 0.025, F + 0.63), 'cj_wood5', skip='zZ', tile=0.6)
kit_.stop((TXa, TYa, F), (TXb, TYb, F + 0.75))


def kitchen_chair(m, x, y, face_, hue):
    """face_: the direction in which someone on it looks, along x or y."""
    f = np.array((face_[0], face_[1], 0.0))
    r = np.array((-f[1], f[0], 0.0))
    at = lambda a, b, c: np.array((x, y, F)) + r * a + f * b + (0, 0, c)
    for a in (-0.18, 0.18):
        for b in (-0.18, 0.18):
            m.box(at(a - 0.02, b - 0.02, 0), at(a + 0.02, b + 0.02, 0.43), 'cj_wood5', hue, skip='zZ', tile=0.6)
        m.box(at(a - 0.02, -0.2, 0.46), at(a + 0.02, -0.16, 0.9), 'cj_wood5', hue, skip='z', tile=0.6)
    m.box(at(-0.21, -0.21, 0.43), at(0.21, 0.21, 0.46), 'cj_wood5', hue, tile=0.6)
    m.box(at(-0.18, -0.195, 0.72), at(0.18, -0.17, 0.86), 'cj_wood5', hue, tile=0.6)
    m.stop(np.minimum(at(-0.21, -0.21, 0), at(0.21, 0.21, 0)), np.maximum(at(-0.21, -0.21, 0.46), at(0.21, 0.21, 0.46)))


kitchen_chair(kit_, -22.15, TYa - 0.22, (0, 1), (220, 190, 150))
kitchen_chair(kit_, -21.34, 60.95, (-1, 0), (150, 190, 170))
# The third chair, at the end of the table: a high chair with cushions, and the puppet in her red coat, who looks at the door.
NX, NY = -22.63, 60.98
for a in (-0.14, 0.14):
    for b in (-0.15, 0.15):
        kit_.box((NX + a - 0.018, NY + b - 0.018, F), (NX + a + 0.018, NY + b + 0.018, F + 0.6), 'cj_wood5', skip='zZ', tile=0.6)
    kit_.box((NX - 0.158, NY + a - 0.018, F + 0.6), (NX - 0.12, NY + a + 0.018, F + 0.98), 'cj_wood5', skip='z', tile=0.6)
kit_.box((NX - 0.17, NY - 0.18, F + 0.6), (NX + 0.17, NY + 0.18, F + 0.63), 'cj_wood5', tile=0.6)
kit_.box((NX - 0.12, NY - 0.14, F + 0.63), (NX + 0.12, NY + 0.14, F + 0.67), 'pp_velvet', tile=0.4)
kit_.box((NX - 0.155, NY - 0.16, F + 0.86), (NX - 0.125, NY + 0.16, F + 0.96), 'cj_wood5', tile=0.6)
kit_.stop((NX - 0.17, NY - 0.18, F), (NX + 0.17, NY + 0.18, F + 0.66))
puppet(kit_, NX + 0.04, NY, F + 0.52, (1, -0.25), NINA, RED, 'hair', scale=1.15, sit=True, hat_colour=(150, 70, 36))
T = F + 0.74


def mug(m, x, y, z, hue, s=1.0):
    m.rod((x, y, z), (x, y, z + 0.095 * s), 0.042 * s, colour=hue, sides=9, both=True)
    m.rod((x, y, z), (x, y, z + 0.08 * s), 0.038 * s, colour=(96, 58, 34), sides=9, caps=True)
    m.box((x + 0.04 * s, y - 0.008 * s, z + 0.025 * s), (x + 0.064 * s, y + 0.008 * s, z + 0.07 * s), colour=hue)


mug(kit_, -22.15, TYa + 0.14, T, (90, 130, 150))
mug(kit_, -21.93, 60.92, T, (188, 90, 60))
mug(kit_, -22.38, 60.93, T, (196, 40, 40), 0.42)      # the cup of the puppet
kit_.rod((-22.05, 61.03, T), (-22.05, 61.03, T + 0.13), 0.085, colour=(226, 220, 204), end_radius=0.06, sides=10, caps=True)    # the teapot
kit_.rod((-21.98, 61.03, T + 0.04), (-21.87, 61.03, T + 0.12), 0.018, colour=(226, 220, 204), sides=5)
kit_.rod((-22.05, 61.03, T + 0.13), (-22.05, 61.03, T + 0.155), 0.02, colour=(150, 60, 50), sides=6, caps=True)
kit_.card([(-22.11, TYa + 0.1, T + 0.002), (-21.85, TYa + 0.07, T + 0.002), (-21.83, TYa + 0.22, T + 0.002), (-22.09, TYa + 0.25, T + 0.002)],
          (0, 0, 1), 'postcard')
# A plank shelf with jars over the table, a kettle, a rag rug and a lamp.
kit_.box((-22.6, PW[0] - 0.18, F + 1.45), (-21.4, PW[0], F + 1.48), 'cj_wood5', tile=0.6, skip='Y')
for i, hue in enumerate(((180, 60, 50), (210, 170, 80), (90, 130, 90), (226, 220, 200), (150, 90, 50), (90, 110, 150))):
    x = -22.5 + 0.2 * i
    kit_.rod((x, PW[0] - 0.09, F + 1.48), (x, PW[0] - 0.09, F + 1.62 + 0.03 * (i % 3)), 0.06, colour=hue, sides=8, caps=True)
    y, u0, u1 = PW[0] - 0.154, i * 85 / 512, (i * 85 + 84) / 512
    kit_.face([(x - 0.038, y, F + 1.505), (x + 0.038, y, F + 1.505), (x + 0.038, y, F + 1.595), (x - 0.038, y, F + 1.595)], (0, -1, 0),
              'pp_notes', uv=[(u0, 0.74), (u1, 0.74), (u1, 0.51), (u0, 0.51)], light=1.15)
# Plates on a rack and a herb window painted shut on the back wall.
kit_.box((-22.75, Y0, F + 1.35), (-21.55, Y0 + 0.12, F + 1.38), 'cj_wood5', tile=0.6, skip='y')
for i in range(5):
    x = -22.62 + 0.24 * i
    kit_.rod((x, Y0 + 0.02, F + 1.5), (x, Y0 + 0.05, F + 1.5), 0.11, colour=((46, 74, 140), (168, 72, 44))[i % 2], sides=10, caps=True)
    kit_.rod((x, Y0 + 0.05, F + 1.5), (x, Y0 + 0.053, F + 1.5), 0.065, colour=(244, 240, 226), sides=10, caps=True)
kit_.box((-21.65, Y0, F), (-21.15, Y0 + 0.45, F + 0.82), 'cj_wood1', (170, 140, 100), skip='zy', tile=0.7, stop=True)
kit_.rod((-21.4, Y0 + 0.22, F + 0.82), (-21.4, Y0 + 0.22, F + 0.96), 0.1, colour=(70, 100, 140), end_radius=0.07, sides=9, caps=True)
mat(kit_, -23.0, -21.45, 58.65, 59.85, WHITE, (70, 90, 80))
kit_.thread((-22.0, 60.3, C), (-22.0, 60.3, F + 2.25), (40, 36, 30), 0.004)
kit_.rod((-22.0, 60.3, F + 2.05), (-22.0, 60.3, F + 2.25), 0.24, colour=(236, 196, 90), end_radius=0.06, sides=10, glow=True, both=True)
kit_.make('ar_pp_kitchen')

# We remove the occluder of the map in the middle of this block, because the room is inside it.
p.map_lines.append('NoOccluder=-2199.1, 1070.1, 65.7492')

# ---------------------------------------------------------------------------------------------------------------- the zone
low, high = p.box()
p.ini = '''[Indoor.PuppetHouseSF]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=The Front Room
Sky=4
Windows=1
''' % (*np.minimum(low, high), *np.maximum(low, high))

# ---------------------------------------------------------------------------------------------------------------- the people
h = life.Home(p)
for name, x, y, z in (('street', -22.3, 68.5, PAVE), ('doorstep', -22.3, 67.25, PAVE), ('inside', -22.3, 66.2, F), ('foyer', -22.0, 65.0, F),
                      ('through', -20.3, 65.0, F), ('aisle back', -20.2, 63.9, F), ('aisle front', -20.1, 62.1, F),
                      ('curtain', -20.1, 61.8, F), ('behind', -20.1, 60.7, F), ('workshop', -19.8, 59.85, F), ('bridge foot', -19.5, 59.2, F),
                      ('bridge', -18.2, 59.9, F + 0.2), ('rail side', -18.3, 58.55, F), ('bench side', -16.55, 58.8, F),
                      ('kitchen door', -20.7, 59.85, F), ('kitchen', -21.5, 59.85, F), ('table', -21.6, 59.75, F), ('table right', -21.4, 60.0, F),
                      ('cooker', -22.3, 59.15, F), ('piano side', -21.6, 63.45, F), ('keys', -22.55, 63.45, F),
                      ('seat one', -17.66, 62.2, F), ('seat two', -16.98, 62.2, F), ('cash', -21.6, 66.0, F)):
    h.point(name, x, y, z)
h.link('street', 'doorstep', 'inside', 'foyer', 'through', 'aisle back', 'aisle front', 'curtain', 'behind', 'workshop', 'kitchen door', 'kitchen', 'table right')
h.link('workshop', 'bridge foot', 'bridge')
h.link('bridge foot', 'rail side', 'bench side')
h.link('kitchen', 'table')
h.link('kitchen', 'cooker')
h.link('aisle back', 'piano side', 'keys')
h.link('aisle front', 'seat one', 'seat two')
h.link('inside', 'cash')
h.spot('at the bridge', 'bridge', (-18.4, 60.15), (0, 1), 'stand', F + 0.2)
h.spot('at the bench', 'bench side', (-16.3, 59.4), (1, 0), 'wash', F)
h.spot('at the rail', 'rail side', (-18.3, 58.45), (0, -1), 'look', F)
h.spot('at the cooker', 'cooker', (-22.45, 59.15), (-1, 0), 'stand', F)
h.spot('by the table', 'table', (-21.65, 60.05), (-0.4, 1), 'talk', F)
h.spot('her chair', 'table right', (-21.34, 60.95), (-1, 0), 'at_table', F, up=0.09)
h.spot('piano', 'keys', (X0 + 1.15, 62.48), (-1, 0), 'sit', F, up=0.13)
h.spot('cash box', 'cash', (-21.5, 65.95), (-1, 0), 'stand', F)
h.spot('first guest', 'seat one', (COLUMNS[2], ROWS[0]), (0, -1), 'sit', F, up=0.09)
h.spot('second guest', 'seat two', (COLUMNS[3], ROWS[0]), (0, -1), 'at_table', F, up=0.09)
h.away(-6.0, 69.5, PAVE)
h.away(-38.0, 69.5, PAVE)
# He carves and plays, she cooks, plays the piano and takes the money. Two guests come in the evening.
h.person(15, 'man', {0: 'out', 8: 'by the table', 9: 'at the bench', 13: 'by the table', 14: 'at the rail', 17: 'at the bench', 19: 'at the bridge',
                     22: 'by the table', 23: 'out'})
h.person(31, 'woman', {0: 'out', 8: 'at the cooker', 9: 'her chair', 11: 'piano', 13: 'at the cooker', 15: 'piano', 18: 'her chair',
                       19: 'cash box', 20: 'at the rail', 23: 'out'})
h.person(17, 'man', {0: 'out', 19: 'first guest', 22: 'out'})
h.person(141, 'woman', {0: 'out', 19: 'second guest', 22: 'out'})

# ---------------------------------------------------------------------------------------------------------------- what must work
p.explain('seats: new at', 'the front row sits 1.3 m before the little stage, and looks at it')
p.street = local(-22.3, 68.8, PAVE + 0.1)
p.opening((DOOR[0], Y1 - 0.02, F), (DOOR[1], RECESS + 0.02, DOOR_HEAD))
p.goals = {n: local(x, y, z + 0.2) for n, (x, y, z) in {
    'inside the door': (-22.3, 66.1, F), 'at the coats': (-22.9, 65.2, F), 'at the programme': (-22.3, 64.7, F), 'front room': (-20.2, 64.0, F),
    'at the stage': (-18.0, 61.95, F), 'at the window chest': (-19.3, 66.0, F), 'east aisle': (-16.1, 63.0, F), 'at the piano': (-21.9, 63.4, F),
    'behind the curtain': (-20.1, 60.6, F), 'on the bridge': (-18.0, 59.9, F + 0.2), 'at the workbench': (-16.6, 59.0, F),
    'at the marionettes': (-18.3, 58.4, F), 'in the kitchen': (-21.9, 59.5, F)}.items()}
EYES = [local(x, y, F + z) for x, y, z in ((-22.3, 66.0, 1.6), (-22.3, 65.0, 1.6), (-20.2, 65.8, 1.6), (-18.0, 66.0, 1.6), (-16.0, 63.0, 1.6),
                                            (-18.0, 62.0, 1.4), (-22.4, 62.9, 1.6), (-20.1, 60.5, 1.6), (-18.0, 59.3, 1.7), (-16.3, 58.6, 1.6),
                                            (-21.6, 58.9, 1.6), (-22.6, 60.2, 1.6))]


def look(eye, target, size=(800, 500), fov=80, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


E = F + 1.65
VIEWS = {'street': ((-13.0, 75.5, F + 2.2), (-19.5, 67.0, F + 1.4), 70),
         'front': ((-19.3, 73.8, E), (-19.3, 67.0, F + 1.5), 68),
         'window': ((-17.6, 68.9, E), (-18.4, 61.5, F + 0.9), 62),
         'from the door': ((-22.3, 66.6, E), (-22.3, 63.0, F + 0.9), 95),
         'foyer': ((-21.2, 64.5, E), (-23.2, 66.4, F + 0.8), 92),
         'cash': ((-22.9, 64.7, E), (-21.3, 66.9, F + 0.7), 80),
         'into the room': ((-20.7, 65.6, E), (-17.4, 61.9, F + 0.8), 88),
         'last row': ((-17.7, 66.3, F + 1.45), (-18.1, 61.4, F + 1.1), 70),
         'stage': ((-18.0, 62.9, F + 1.35), (-18.0, 61.3, F + 1.25), 62),
         'back to window': ((-19.8, 61.9, E), (-17.2, 66.6, F + 0.6), 90),
         'east wall': ((-20.4, 63.4, E), (-15.4, 63.3, F + 1.3), 80),
         'piano': ((-21.2, 61.7, E), (-23.4, 63.4, F + 0.8), 92),
         'books': ((-22.5, 61.7, E), (-21.6, 64.2, F + 0.8), 82),
         'backstage': ((-20.6, 60.9, F + 1.75), (-17.4, 58.2, F + 0.9), 90),
         'marionettes': ((-18.2, 60.4, F + 1.75), (-18.2, 57.6, F + 1.35), 82),
         'marionettes left': ((-18.4, 59.0, F + 1.6), (-16.5, 57.6, F + 1.4), 72),
         'workbench': ((-17.4, 59.0, F + 1.7), (-15.4, 59.5, F + 1.1), 75),
         'bridge': ((-19.6, 59.0, F + 1.85), (-17.7, 60.55, F + 1.05), 78),
         'kitchen': ((-21.25, 58.4, F + 1.75), (-22.5, 60.9, F + 0.7), 88),
         'table': ((-21.35, 59.7, F + 1.4), (-22.45, 61.05, F + 0.75), 68),
         'kitchen units': ((-21.3, 59.9, E), (-23.5, 58.8, F + 0.8), 88)}


def plan(z, size=(1500, 1500)):
    import swings
    return scene.picture(p.things() + swings.marks(p), local(-19.5, 62.2, F + 10.5), local(-19.5, 62.2, F), size, 56, cut=ORIGIN[2] + z, up=(0, -1, 0))


def pictures_out():
    folder = p.save()
    tmp = os.path.join(folder, 'tmp')
    os.makedirs(tmp, exist_ok=True)
    wanted = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--view=')]
    for name, (eye, target, fov) in VIEWS.items():
        if not wanted or name in wanted[0].split(','):
            look(eye, target, (1600, 1000), fov).save(os.path.join(tmp, name.replace(' ', '_') + '.png'))
    if wanted:
        return
    out = Image.new('RGB', (1600, 666), (20, 20, 20))
    for i, name in enumerate(('front', 'into the room', 'stage', 'marionettes', 'workbench', 'table')):
        out.paste(Image.open(os.path.join(tmp, name.replace(' ', '_') + '.png')).resize((533, 333), Image.LANCZOS), (533 * (i % 3), 333 * (i // 3)))
    out.save(os.path.join(folder, 'progress.png'))
    plan(F + 2.1).save(os.path.join(folder, 'plan.png'))


if __name__ == '__main__':
    for thing in p.things():     # txd fails when two threads unpack the same new texture
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])
    if '--quick' not in sys.argv:
        print('\n'.join(p.check(EYES)) or 'every check passed')
    print('marionettes on the rails:', PUPPETS)
    if '--plan' in sys.argv:
        plan(F + 2.1).save(os.path.join(p.save(), 'plan.png'))
    else:
        pictures_out()
    print(p.save(), 'numbers used:', p.used)
