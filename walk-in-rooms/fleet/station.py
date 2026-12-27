"""Add the radio of a new place to the table in BRIEF.md.   python station.py <Place> <file>"""
import re,sys
F='SCRATCHPAD/fleet/'; B='REPOSITORY/walk-in-rooms/BRIEF.md'
n,f=sys.argv[1:3]; t=open('%s%s/walk-in-rooms/places/%s.py'%(F,n,f),encoding='utf-8').read(); s=open(B,encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in s else '\n'
m=re.search(r"music\.add\(p, '([^']+)',.*?'([A-Z][^']+)',\s*hours=\((\d+), (\d+)\)",t,re.S)
if m and '| %s |'%n not in s:
    towns={'SF':'San Fierro','LS':'Los Santos','LV':'Las Venturas'}; town=towns.get(n[-2:]) or re.search(r'in ([A-Z][\w ]+?)[,.\s]*\n',open('%s%s/walk-in-rooms/TASK.md'%(F,n),encoding='utf-8').read())[1].strip()
    rows=[l for l in s.split(nl) if re.match(r'\| \w+ \| %s'%re.escape(town),l)] or [l for l in s.split(nl) if l.startswith('| SmallBuildingAngelPine')]
    # In a city, a place more than 1 km from every other one with the same station gets a district, here its own name.
    import json,math,os
    O='REPOSITORY/walk-in-rooms/out/'; at=lambda k: json.load(open(O+k+'/place.json'))['space'][:2]
    same=[l.split('|')[1].strip() for l in s.split(nl) if l.startswith('| ') and l.split('|')[2].strip().startswith(town) and l.split('|')[4].strip()==m[2]]
    x=re.search(r'at about (-?\d+), (-?\d+)',open('%s%s/walk-in-rooms/TASK.md'%(F,n),encoding='utf-8').read())
    if n[-2:] in towns and same and all(os.path.exists(O+k+'/place.json') and math.dist(at(k),(float(x[1]),float(x[2])))>1050 for k in same): town+=' (%s)'%n
    h='by hand' if m[3]==m[4] else '%s-%s'%(m[3],m[4]); row='| %s | %s | %s | %s | %s |'%(n,town,m[1],m[2],h)
    open(B,'w',encoding='utf-8',newline='').write(s.replace(rows[-1]+nl,rows[-1]+nl+row+nl,1)); print(row)
