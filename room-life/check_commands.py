"""Compare the arguments of every command in the add-on with the command library of the game's scripts (sa.json of Sanny Builder).

    python check_commands.py <sa.json>"""
import json
import os
import re
import sys

here = os.path.dirname(os.path.abspath(__file__))
library = {c['id']: c for e in json.load(open(sys.argv[1], encoding='utf8'))['extensions'] for c in e['commands'] if e['name'] == 'default'}
numbers = dict(re.findall(r'^    (\w+) = 0x(\w+),', open(here + '/game.h').read(), re.M))
source = ''.join(open('%s/%s' % (here, f)).read() for f in ('music.c', 'life.c', 'person.c', 'crowd.c', 'visitor.c', 'passer.c', 'errand.c', 'room.c', 'film.c'))
failed = 0
for name, types in sorted(set(re.findall(r'command\(([A-Z_]+), "(\w*)"', source))):
    c = library[numbers[name].upper()]
    want = ''.join('f' if a['type'] == 'float' else 's' if a['type'] == 'string' else 'i' for a in c.get('input', []))
    ok = types.replace('p', 'i') == want
    failed += not ok
    print('%s %s %-28s ours %-10s theirs %-10s %s' % ('ok    ' if ok else 'FAILED', numbers[name], name, types, want, c['name']))
print(failed, 'failed')
sys.exit(failed > 0)
