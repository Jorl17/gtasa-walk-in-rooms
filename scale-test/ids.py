import sys,re,os,glob,collections
sys.path.insert(0,'../walk-in-rooms/kit')
import assets
used=set()
for path,sec,q in assets._lines('*.ide'):
    if sec in('objs','tobj','anim','hier','weap','cars','peds') and q and q[0].isdigit(): used.add(int(q[0]))
for p in glob.glob(assets.GAME+'data/*.ide'):
    s=None
    for l in open(p,encoding='latin1'):
        l=l.split('#')[0].strip()
        if l and ',' not in l: s=l.lower()
        elif l and s in('objs','tobj','anim','hier','weap','cars','peds'):
            n=l.split(',')[0].strip()
            if n.isdigit(): used.add(int(n))
f=assets.files().found
print('models used',len(used),'max',max(used),'free below 20000',20000-len([u for u in used if u<20000]))
free=[i for i in range(1,20000) if i not in used]
runs=[];a=free[0];b=a
for i in free[1:]+[10**9]:
    if i==b+1: b=i
    else: runs.append((b-a+1,a,b)); a=b=i
print(sorted(runs,reverse=True)[:30])
print('free that are not 1..400:',len([i for i in free if i>700]))
txd={n[:-4] for n in f if n.endswith('.txd')}
ide={q[1] for q in assets.models().values()}
print('txd files',len(txd),'| from IDE',len(ide),'| union',len(txd|ide|set(assets.parents())|set(assets.parents().values())))
print('col',len([n for n in f if n.endswith('.col')]),'ipl',len([n for n in f if n.endswith('.ipl')]),'ifp',len([n for n in f if n.endswith('.ifp')]))
pl=assets.placements(); print('placements',len(pl),'text',len([p for p in pl if not re.search('stream',p[4])]))
c=collections.Counter(p[4] for p in pl if 'stream' not in p[4]); print(c.most_common(6), sum(c.values()))
