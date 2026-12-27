import sys,json,re,collections
sys.path.insert(0,'../walk-in-rooms/kit')
import assets,visible
c=collections.Counter();enex=0;occ=0;aud=0
for path,sec,q in assets._lines('*.ipl'):
    if sec=='cull':
        flags=int(q[9]) if len(q)>9 else 0
        kind='mirror' if len(q)>=14 else 'attr'
        c[kind]+=1
        c['tunnel']+=bool(flags&0x880) 
    elif sec=='enex': enex+=1
    elif sec=='occl': occ+=1
    elif sec=='auzo': aud+=1
print(c,'enex',enex,'occl',occ,'auzo',aud)
fin=[l.strip() for l in open('../walk-in-rooms/finished.txt') if l.strip() and l[0]!='#']
P=[json.load(open(f'../walk-in-rooms/out/{n}/place.json')) for n in fin]
z=[l for p in P for l in p['zones']]; print(len(z),z[:3], collections.Counter(len(l.split(',')) for l in z))
print('far',sum(bool(p.get('far')) for p in P),P[13].get('far'))
mv=visible.movable(); M=assets.models()
own={int(l.split(',')[0]):l.split(',')[1].strip() for p in P for l in p['ide']}
import doors
styles={doors.NUMBERS[s]:doors.NAMES[s] for s in doors.NUMBERS}
n=b=0
for p in P:
    for l in p['ipl']:
        q=l.split(','); k=int(q[0]); name=(own.get(k) or styles.get(k) or (M.get(k) or ('?',))[0]).lower()
        if name in mv or k in styles: n+=1
        else: b+=1
print('dummies',n,'buildings',b, 'music',sum(len([m for m in p.get('music',[]) if 'thing' in m]) for p in P),'home',sum(1 for p in P if p.get('home')),'other',collections.Counter(tuple(sorted(m))[:3] for p in P for m in p.get('music',[]) if 'thing' not in m))
cols=[n for n,(w,_,_) in assets.files().found.items() if n.endswith('.col') and ('.img' in w.lower())]
print('col in img',len(cols))
print('placements buildings vanilla text pool')
