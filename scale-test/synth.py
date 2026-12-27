"""Make the settings of a package with many places, from copies of the finished ones.   python synth.py <folder> <places>

Each copy is moved to another point of the map, so that places are as far apart as they would be with that number. The settings
have the form that kit/build.py writes. Models and textures are not written, because the add-ons and Open San Andreas read only text."""
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOMS = os.path.join(HERE, '..', 'walk-in-rooms')
HALF_MAP = 2900  # metres


def finished():
    names = [l.strip() for l in open(ROOMS + '/finished.txt') if l.strip() and l[0] != '#']
    return [json.load(open('%s/out/%s/place.json' % (ROOMS, n))) for n in sorted(names)]


def copies(places, count):
    """(place, suffix of its name, dx, dy) for each place of the package. The first ones are the originals."""
    rng = random.Random(1)
    for n in range(count):
        p = places[n % len(places)]
        if n < len(places):
            yield p, '', 0.0, 0.0
        else:
            yield p, str(n), rng.uniform(-HALF_MAP, HALF_MAP) - p['space'][0], rng.uniform(-HALF_MAP, HALF_MAP) - p['space'][1]


def room_settings(chosen):
    text = '[Icons]\n'
    n = 0
    for p, _, dx, dy in chosen:
        for i in p['icons']:
            n += 1
            text += 'Icon%d=%d, %.3f, %.3f, %.3f\n' % (n, i[0], i[1] + dx, i[2] + dy, i[3])
    n = 0
    text += '[Dates]\n'
    for p, _, dx, dy in chosen:
        for d in p['dates']:
            n += 1
            text += 'Door%d=%s, %.3f, %.3f, %.3f\n' % (n, d[0], d[1] + dx, d[2] + dy, d[3])
    text += '[Plants]\nModels=650, 747, 757, 759, 800, 801, 803, 804, 805, 807, 809, 815, 816, 820\n'
    for n, (p, suffix, dx, dy) in enumerate(chosen):
        s = p['space']
        text += '; %s%s\n[Room%d]\nSpace=%s\n' % (p['name'], suffix, n + 1, ', '.join('%.2f' % v for v in (s[0] + dx, s[1] + dy, *s[2:])))
        text += ''.join('Opening=%.2f, %.2f, %.4f, %.4f, %.2f\n' % (o[0] + dx, o[1] + dy, *o[2:]) for o in p['openings'])
        text += ''.join('Thing=%d, %.4f, %.4f, %.4f, %d\n' % (t[0], t[1] + dx, t[2] + dy, t[3], t[4]) for t in p['things'])
    return text


def shop_settings(chosen):
    """The text for Open San Andreas. Its coordinates stay, because the time to read them does not depend on them."""
    text = '; Built by App Recipes.\n[Map]\n' + ''.join('; %s\n%s\n' % (p['name'] + s, '\n'.join(p['enex'])) for p, s, _, _ in chosen)
    for p, suffix, _, _ in chosen:
        text += '\n' + re.sub(r'(?m)^(\[\w+\.\w+)\]', r'\g<1>%s]' % suffix, p['ini'].strip()) + '\n'
    return text


def main():
    folder, count = sys.argv[1], int(sys.argv[2])
    chosen = list(copies(finished(), count))
    os.makedirs(folder, exist_ok=True)
    for name, text in (('AppRecipes.WalkInRooms.ini', room_settings(chosen)), ('OSAAddon.ini', shop_settings(chosen))):
        with open(os.path.join(folder, name), 'w', newline='\r\n', encoding='latin1') as f:
            f.write(text)


if __name__ == '__main__':
    main()
