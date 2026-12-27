"""Draw the installed places on the map of the game: python map_of_places.py [how many lines of finished.txt] [how many of them are old]"""
import glob
import re
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path[:0] = ['kit']
import pictures

COUNT, OLD = (int(v) for v in (sys.argv[1:3] or (90, 21)))
WORDS = {'LV': 'Las Venturas', 'SF': 'San Fierro', 'LS': 'Los Santos', 'TV': 'TV'}
where = {}
for path in glob.glob('places/*.py'):
    text = open(path, encoding='utf-8').read()
    for m in re.finditer(r"Place\('(\w+)', *'[^']+', *\((-?[\d.]+), *(-?[\d.]+)", text):
        where[m.group(1)] = float(m.group(2)), float(m.group(3))
names = [n.strip() for n in open('finished.txt', encoding='utf-8') if n.strip() and not n.startswith('#')][:COUNT]
print('without a point:', [n for n in names if n not in where])


def words(name):
    return ' '.join(WORDS.get(w, w) for w in re.findall(r'TV|LV|SF|LS|[A-Z][a-z]+', name))


S, LEFT = 1800, 620
sheet = Image.new('RGB', (S + LEFT, S), (28, 32, 40))
ground = pictures.state_map(size=(S, S)).convert('RGB')
sheet.paste(Image.blend(ground, Image.new('RGB', (S, S), (20, 24, 32)), 0.35), (0, 0))
d = ImageDraw.Draw(sheet)
small, big = (ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', k) for k in (15, 24))
at = lambda n: ((where[n][0] + 3000) / 6000 * S, (3000 - where[n][1]) / 6000 * S)
for n in names[:OLD]:
    x, y = at(n)
    d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(190, 195, 205), outline=(0, 0, 0))
new = sorted(names[OLD:], key=lambda n: (-round(where[n][1] / 750), where[n][0]))
taken = []
for i, n in enumerate(new, 1):
    x, y = at(n)
    px, py = x, y
    for step in range(60):  # move a number aside that would cover another one
        if all(abs(px - a) > 23 or abs(py - b) > 21 for a, b in taken):
            break
        px, py = x + (step // 8 + 1) * 13 * [1, 1, 0, -1, -1, -1, 0, 1][step % 8], y + (step // 8 + 1) * 13 * [0, 1, 1, 1, 0, -1, -1, -1][step % 8]
    taken.append((px, py))
    d.line((x, y, px, py), fill=(255, 200, 60), width=2)
    d.rounded_rectangle((px - 11, py - 10, px + 11, py + 10), 5, fill=(255, 200, 60), outline=(0, 0, 0))
    d.text((px, py - 1), str(i), font=small, fill=(0, 0, 0), anchor='mm')
d.text((S + 24, 20), 'New since you last played', font=big, fill=(255, 200, 60))
d.text((S + 24, 52), 'Grey dots: the %d places from before' % OLD, font=small, fill=(190, 195, 205))
for i, n in enumerate(new, 1):
    d.text((S + 24, 84 + (i - 1) * 1700 / len(new)), '%2d  %s' % (i, words(n)), font=small, fill=(235, 238, 245))
sheet.save('out/_map/new_places.png')
print(len(new), 'new')
