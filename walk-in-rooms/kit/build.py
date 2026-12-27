"""Make the Mod Loader folder from every place in finished.txt.   python build.py <mod folder> [table of model numbers, for a test] [--streamed]

--streamed: see map_regions.py. It needs a test in the game first."""
import glob
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import assets
import col
import cost
import crowd
import dff
import ground
import icons
import leaves
import life
import map_regions
import model_numbers
import music
import txd
import visible
from place import OUT

ADD_ON = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../room-addon/')
ROOM_LIFE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../room-life/AppRecipes.RoomLife.asi')


def add_on_settings(places):
    """The text of the settings of our add-on. The comment at the top of room_addon.c explains it."""
    numbered = lambda what, lines: ''.join('%s%d=%s\n' % (what, n + 1, line) for n, line in enumerate(lines))
    counts = {'ICONS': sum(len(p['icons']) for p in places), 'CAMERAS': sum(len(p['cameras']) for p in places), 'DOORS': sum(len(p['dates']) for p in places),
              'ROOMS': len(places), 'OPENINGS': sum(len(p['openings']) for p in places), 'THINGS': sum(len(p['things']) for p in places)}
    missions = [(m, n + 1) for n, p in enumerate(places) for m in p.get('missions', [])]
    counts.update(MISSIONS=len(missions), MISSION_DOORS=sum(len(m[2]) for m, _ in missions))
    parts = [q for p in places for q in p.get('parts', [])]
    counts['ROOMS'] += len(parts)
    counts['THINGS'] += sum(len(q['things']) for q in parts)
    counts['VIEWS'] = sum(len(q['views']) for q in parts)
    limits = dict(re.findall(r'#define MOST_(\w+) (\d+)', open(ADD_ON + 'room_addon.c', encoding='utf-8').read()))
    for what, count in counts.items():
        assert count <= int(limits[what]), 'the rooms have %d %s, and the add-on takes %s. Raise MOST_%s in room_addon.c' % (count, what.lower(), limits[what], what)
    text = '[Icons]\n' + numbered('Icon', ('%d, %.3f, %.3f, %.3f' % tuple(i) for p in places for i in p['icons']))
    text += '[Cameras]\n' + numbered('Camera', ('%.3f, %.3f, %.3f, %d' % (*c, n + 1) for n, p in enumerate(places) for c in p['cameras']))
    text += '[Dates]\n' + numbered('Door', ('%s, %.3f, %.3f, %.3f' % tuple(d) for p in places for d in p['dates']))
    text += '[Saves]\n' + numbered('Save', (', '.join(at.split(',')) for p in places for at in re.findall(r'(?ms)^\[SavePoint\.[^\]]+\].*?^Pickup=([^\n]+)', p['ini'])))
    text += '[Missions]\n' + numbered('Mission', ('%s, %.3f, %.3f, %.3f, %s, %d' % (*m[0], m[1], room) for m, room in missions))
    text += numbered('Door', ('%d, %.3f, %.3f, %.3f, %d' % (*d, k + 1) for k, (m, _) in enumerate(missions) for d in m[2]))
    # The plants that the game grows by itself, from its own list.
    names = {l.split()[1].lower() for f in [assets.GAME + 'data/procobj.dat'] + glob.glob(assets.GAME + 'modloader/**/procobj.dat', recursive=True)
             for l in open(f, encoding='latin1') if l.strip() and l[0] != '#' and len(l.split()) > 5}
    text += '[Plants]\nModels=%s\n' % ', '.join(str(n) for n, m in sorted(assets.models().items()) if m[0] in names)
    for n, p in enumerate(places):
        text += '; %s\n[Room%d]\nSpace=%s\n' % (p['name'], n + 1, ', '.join('%.2f' % v for v in p['space']))
        text += ''.join('Opening=%.2f, %.2f, %.4f, %.4f, %.2f\n' % tuple(o) for o in p['openings'])
        text += ''.join('Thing=%d, %.4f, %.4f, %.4f, %d\n' % tuple(t) for t in p['things'])
    # The parts come after all places, because cameras and missions use the numbers of the places.
    for n, q in enumerate(parts):
        text += '[Room%d]\nSpace=%s\n' % (len(places) + n + 1, ', '.join('%.2f' % v for v in q['space']))
        text += ''.join('View=%s\n' % ', '.join('%.2f' % v for v in w) for w in q['views'])
        text += ''.join('Thing=%d, %.4f, %.4f, %.4f, %d\n' % tuple(t) for t in q['things'])
    return text


def prove_the_rest_is_unchanged(target, files, replaced):
    """Every file of ours that has the name of a file of the game replaces it completely. So it must be the one that the game loads without
    us, except for the buildings that we change. files: assets.Files, which does not contain our own mod."""
    folder = target + '/models/gta3.img/'
    for name in sorted(os.listdir(folder)):
        if name not in files.found:
            continue
        if name.endswith('.col'):
            with open(folder + name, 'rb') as f:
                ours, theirs = col.read(f.read()), col.read(files.get(name))
            assert list(ours) == list(theirs), '%s does not have the models of %s' % (name, files.where(name))
            same = lambda a, b: a.t.shape == b.t.shape and np.array_equal(a.v, b.v) and np.array_equal(a.t, b.t) and a.boxes == b.boxes \
                and a.spheres == b.spheres and a.model == b.model
            other = [m for m in ours if m not in replaced and not same(ours[m], theirs[m])]
            assert not other, '%s changes %s, which are not ours. The game has them from %s' % (name, other, files.where(name))
        else:
            assert name.endswith('.dff') and name[:-4] in replaced, '%s would replace %s' % (name, files.where(name))
    # Lines that we leave out of object.dat are gone for every mod.
    words = lambda path: {' '.join(l.split(';')[0].replace(',', ' ').split()).lower() for l in open(path, encoding='latin1') if l.split(';')[0].strip()}
    ours = words(target + '/data/object.dat') if os.path.exists(target + '/data/object.dat') else None
    if ours is not None:
        for path in [assets.GAME + 'data/object.dat'] + [p for m in assets.mods() for p in glob.glob(m + '/**/object.dat', recursive=True)]:
            named = {l.split()[0] for l in ours}
            gone = sorted(l.split()[0] for l in words(path) if l.split()[0] not in named and l[0] not in '#*')
            if gone:
                print('note: object.dat of %s has models that are not in ours: %s' % (os.path.relpath(path, assets.GAME), ', '.join(gone[:8])))


def map_lines(places):
    """The model and placement lines of all places. A place with a far pane has its glass linked to it, as the game links a building to its
    simple version for far away, and its own models are drawn less far."""
    ide, ipl = [], []
    for p in places:
        lines, first = list(p['ipl']), len(ipl)
        if p.get('far'):
            lines[p['far']['near']] = lines[p['far']['near']].rsplit(',', 1)[0] + ', %d' % (first + len(lines))
            lines.append(p['far']['ipl'])
            shorter = '%g' % round(visible.WITH_FAR_PANE / visible.IDE_FACTOR, 1)
            ide += [', '.join([*q[:3], shorter if float(q[3]) == visible.FAR else q[3], q[4]]) for q in (l.split(', ') for l in p['ide'])] + [p['far']['ide']]
        else:
            ide += p['ide']
        ipl += lines
    assets.check_tilt(ipl)
    return ide, ipl


STREAMED = '--streamed' in sys.argv
arguments = [a for a in sys.argv[1:] if a != '--streamed']
target = arguments[0]
finished = [l.strip() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'finished.txt')) if l.strip() and l[0] != '#']
places = [json.load(open(OUT + '/%s/place.json' % n)) for n in sorted(finished)]
# The place files have numbers of their own. From here on, everything has the numbers of the game.
table_path = arguments[1] if len(arguments) > 1 else model_numbers.TABLE
table = model_numbers.load(table_path)
model_numbers.assign(places, table)
places = [model_numbers.translate(p, table[p['name']]) for p in places]
own_models = model_numbers.names(places)
# When places share a building, each one continues with the building of the one before it. Only the last one has all changes.
continued = {p['after']: p for p in places if p.get('after')}
for p in places:
    later = p
    while later['name'] in continued:
        later = continued[later['name']]
        p['replace'] = [n for n in p['replace'] if n not in later['replace']]
scripts = {p['name']: ['%s/%s/%s.cs' % (OUT, p['name'], s) for s in p.get('scripts', [])] for p in places}
music_and_people = music.settings(places) + life.settings(places) + crowd.settings(places, scripts)
assert not music_and_people or os.path.exists(ROOM_LIFE), 'a place has music or people who live there, and the add-on for them is missing: ' + ROOM_LIFE
problems = icons.too_close(places)
assert not problems, '\n'.join(problems)
replaced = [n for p in places for n in p['replace']]
assert len(replaced) == len(set(replaced)), 'two places change the same building: %s' % sorted(n for n in set(replaced) if replaced.count(n) > 1)

if os.path.isdir(target):
    assert os.path.exists(target + '/App Recipes build.txt') or not os.listdir(target), 'this is not a folder of ours'
    shutil.rmtree(target)
os.makedirs(target + '/models/gta3.img')
os.makedirs(target + '/data/maps')
files = assets.files()

# The collision of a building is in an archive with the buildings around it.
archives = {}
for p in places:
    for name in p['replace']:
        shutil.copy('%s/%s/%s.dff' % (OUT, p['name'], name), target + '/models/gta3.img/')
        own = [f for f in files.found if f.endswith('.col') and f != 'peds.col' and name in col.read(files.get(f))]
        assert len(own) == 1, 'the collision of %s is in %s' % (name, own or 'no archive')
        archives.setdefault(own[-1], {})[name] = open('%s/%s/%s.col' % (OUT, p['name'], name), 'rb').read()
for archive, new in archives.items():
    b, o, out = files.get(archive), 0, b''
    while o + 32 <= len(b) and b[o:o + 3] == b'COL':
        size = 8 + int.from_bytes(b[o + 4:o + 8], 'little')
        name = b[o + 8:o + 30].split(b'\0')[0].decode('latin1').lower()
        if name in new:
            c = col.read(new[name])[name]
            c.model = int.from_bytes(b[o + 30:o + 32], 'little')
            out += col.write(c)
        else:
            out += b[o:o + size]
        o += size
    open(target + '/models/gta3.img/' + archive, 'wb').write(out)

# The game shows a model only while the sphere from its collision file is in view, so the sphere must cover the model.
for p in places:
    for name in p['replace'] + p['new']:
        folder = '%s/%s/' % (OUT, p['name'])
        c = col.read(open(folder + name + '.col', 'rb').read())[name]
        low, high = c.cover
        v = np.vstack([q.v for q in dff.read(open(folder + name + '.dff', 'rb').read())])
        far = np.linalg.norm(v - (low + high) / 2, axis=1).max() - np.linalg.norm(high - low) / 2
        assert far < 0.05, '%s would disappear at some camera angles: %.1f m of it are outside its bounds' % (name, far)

rooms = b''
for p in places:
    for path in scripts[p['name']]:
        os.makedirs(target + '/cleo', exist_ok=True)
        compiled, copy = model_numbers.in_script(crowd.own_script(path), table[p['name']], os.path.basename(path)), target + '/cleo/' + os.path.basename(path)
        # Places can share a script, for example the one for haircuts.
        assert not os.path.exists(copy) or open(copy, 'rb').read() == compiled, 'two places have different scripts with the name ' + os.path.basename(path)
        open(copy, 'wb').write(compiled)
    if p.get('textures'):
        shutil.copy('%s/%s/%s.txd' % (OUT, p['name'], p['textures']), target + '/models/gta3.img/')
    if p.get('far'):
        shutil.copy('%s/%s/%s.dff' % (OUT, p['name'], p['far']['name']), target + '/models/gta3.img/')
    for name in p['new']:
        shutil.copy('%s/%s/%s.dff' % (OUT, p['name'], name), target + '/models/gta3.img/')
        path = '%s/%s/%s.col' % (OUT, p['name'], name)
        if os.path.exists(path):
            rooms += model_numbers.in_collision(open(path, 'rb').read(), own_models)
styles = sorted({s for p in places for s in p.get('doors', [])})
door_lines = []
if styles:
    import doors
    for s in styles:
        parts, c, archive = doors.model(s)
        v = np.vstack([q.v for q in parts])
        c.cover = np.vstack([v.min(0), v.max(0)])
        open('%s/models/gta3.img/%s.dff' % (target, doors.NAMES[s]), 'wb').write(dff.write(parts, lambda texture: txd.see_through(archive, texture)))
        rooms += col.write(c)
        door_lines.append('%d, %s, %s, 100, %d' % (doors.NUMBERS[s], doors.NAMES[s], archive, doors.flags(s)))
    open('%s/models/gta3.img/%s.txd' % (target, doors.ARCHIVE), 'wb').write(txd.write(txd.own[doors.ARCHIVE]))
    # Mod Loader joins the object.dat of all mods. A file without the lines of OSA would remove those, so ours has them too.
    text = open(assets.GAME + 'modloader/OSA/OSA.generated/data/object.dat', encoding='latin1').read().rstrip('\n').split('\n')
    at = next(i for i, l in enumerate(text) if l.lower().startswith('osa_cd_door'))
    os.makedirs(target + '/data', exist_ok=True)
    open(target + '/data/object.dat', 'w', newline='\r\n', encoding='latin1').write('\n'.join(text[:at + 1] + doors.object_lines(styles) + text[at + 1:]) + '\n')
os.makedirs(target + '/models/coll')
open(target + '/models/coll/ar_rooms.col', 'wb').write(rooms)
write = lambda path, text: open(target + '/' + path, 'w', newline='\r\n', encoding='latin1').write(text)
if STREAMED:
    map_regions.write_files(target + '/models/gta3.img', map_regions.split(places, visible.movable()), files)
ide, ipl = map_lines(places)
long = [f for f in os.listdir(target + '/models/gta3.img') if len(os.path.splitext(f)[0]) > assets.MOST_LETTERS]
assert not long, 'the game does not load files with more than %d letters before the ending: %s' % (assets.MOST_LETTERS, long)
write('data/maps/ar_rooms.ide', 'objs\n' + '\n'.join(ide + door_lines) + '\nend\n')
write('data/maps/ar_rooms.ipl', 'inst\n' + '\n'.join(ipl) + '\nend\n'
      + ('cull\n' + '\n'.join(l for p in places for l in p.get('zones', [])) + '\nend\n' if any(p.get('zones') for p in places) else ''))
write('ar_rooms.txt', 'IDE DATA\\MAPS\\ar_rooms.ide\nCOLFILE 0 MODELS\\COLL\\ar_rooms.col\nIPL DATA\\MAPS\\ar_rooms.ipl\n')
write('OSAAddon.ini', '; Built by App Recipes. Open San Andreas reads this file from every folder next to its own.\n[Map]\n' + ''.join(
    '; %s\n%s\n' % (p['name'], '\n'.join(p['enex'])) for p in places) + '\n' + '\n'.join(p['ini'].strip() + '\n' for p in places))
shutil.copy(ADD_ON + 'AppRecipes.WalkInRooms.asi', target)
write('AppRecipes.WalkInRooms.ini', add_on_settings(places))
if music_and_people:
    shutil.copy(ROOM_LIFE, target)
    write('AppRecipes.RoomLife.ini', '[General]\nMusic=1\nPeople=1\nMostPeople=%d\nMusicVolume=1\n\n' % cost.MOST_PEOPLE + crowd.tables() + '\n' + music_and_people)
prove_the_rest_is_unchanged(target, files, replaced)
ground.finish(target, whole_plants=True)
leaves.check(target)
model_numbers.prove(target)
model_numbers.store(table, table_path)
write('App Recipes build.txt', 'App Recipes Walk-in Rooms 0.15.0\nAuthor: App Recipes. Buildings and rooms by Rockstar Games.\nNeeds Open San Andreas, which it does not change. Rooms without a loading screen: %s.\nPrivate for now: it has models from the installed mods.\n' % ', '.join(p['name'] for p in places))
# In a process of its own, because it starts others, and on Windows each of them would run this file again.
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guests.py'), target], check=True)
most, where = cost.crowded([p['ini'] for p in places])
if most > cost.MOST_PEOPLE:
    print('note: Open San Andreas can have %d customers and sellers at the same time at one point, more than %d: %s' % (most, cost.MOST_PEOPLE, ', '.join(where)))
print(len(places), 'places,', len(own_models), 'new models,', len(replaced), 'changed buildings,', len(archives), 'collision archives')
