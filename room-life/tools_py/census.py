"""What the installed settings have: places, guests, ways, animations, homes. Only reads AppRecipes.RoomLife.ini."""
import collections, re, sys



def sections(path):
    out, name = {}, None
    for line in open(path, encoding='latin-1'):
        line = line.strip()
        if not line or line.startswith(';'):
            continue
        if line.startswith('['):
            name = line[1:-1]
            out[name] = []
        elif name and '=' in line:
            k, v = line.split('=', 1)
            out[name].append((k.strip(), v.strip()))
    return out


if __name__ == '__main__':
    s = sections(sys.argv[1])
    places = {k: v for k, v in s.items() if re.fullmatch(r'Place\d+', k)}
    homes = {k: v for k, v in s.items() if re.fullmatch(r'Home\d+', k)}
    anims = collections.Counter()
    models = collections.Counter()
    guests = ways = staff = held = shops = arrivals = scripts = sellers = 0
    no_way_places = []
    for name, kv in places.items():
        d = collections.defaultdict(list)
        for k, v in kv:
            d[re.sub(r'\d+$', '', k)].append((k, v))
        g = d['Guest']
        guests += len(g)
        ways += len(d['GuestWay'])
        st = int(dict(kv).get('Staff', 0))
        staff += st
        shops += 'Shop' in dict(kv)
        arrivals += bool(d['Arrival'])
        scripts += 'Script' in dict(kv)
        sellers += 'Sellers' in dict(kv)
        if len(g) > st and not d['GuestWay']:
            no_way_places.append(dict(kv)['Name'])
        for k, v in g:
            parts = [p.strip() for p in v.split(',')]
            models[parts[0]] += 1
            if len(parts) >= 9:
                anims[parts[7] + '/' + parts[8] + (' held' if len(parts) > 9 and parts[9] == '1' else '')] += 1
                held += len(parts) > 9 and parts[9] == '1'
            else:
                anims['(stands)'] += 1
    print('places', len(places), 'homes', len(homes))
    print('guests', guests, 'staff', staff, 'with a way', ways, 'held on a seat', held)
    print('places with Shop', shops, 'with Arrival', arrivals, 'Script', scripts, 'Sellers', sellers)
    print('places with visitors but no way:', len(no_way_places), no_way_places[:200])
    for a, n in anims.most_common():
        print('%4d %s' % (n, a))
    names = {dict(kv)['Name'] for kv in places.values()} | {dict(kv)['Name'] for kv in homes.values()}
    print('distinct names', len(names))
    pa = collections.Counter()
    for kv in homes.values():
        for k, v in kv:
            if k.startswith('Spot'):
                pa[v.split(',')[-1].strip()] += 1
    print('home actions', pa)
