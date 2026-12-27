import sys,math,collections,re,json; import numpy as np
sys.path.insert(0,'REPOSITORY/walk-in-rooms/kit'); import contents,garages,scene
R='REPOSITORY/walk-in-rooms/'; fin=set(open(R+'finished.txt').read().split())
P=[p for p in contents.all_points() if p[1]!='map icon' and ('main.scm' in p[0] or 'script.img' in p[0])]
for l in open(sys.argv[1]+'/_base/TAKEN.txt'):
    if l[0]=='#' or not l.strip(): continue
    n,x,y,m=[v.strip() for v in l.split(',',3)]; x,y=float(x),float(y)
    if n not in fin or not (sys.argv[1] and __import__('os').path.isdir(sys.argv[1]+'/'+n)): continue
    d=json.load(open(R+'out/%s/place.json'%n))['space']; L=[q for q in scene.around(x,y,30,lod=False) if q.name==m.split()[0] and q.parts]
    if not L: print(n,'model not found',m); continue
    q=min(L,key=lambda t:math.dist(t.position[:2],(x,y))); v=np.vstack([q.world(p.v) for p in q.parts]); low,high=v.min(0),v.max(0)
    g=[a for a,x0,x1,y0,y1 in garages.garages() if x0<high[0] and x1>low[0] and y0<high[1] and y1>low[1]]
    inb=collections.Counter(); room=[]
    a=math.radians(d[2] if abs(d[2])<=360 else 0)
    for name,what,px,py,pz in P:
        if low[0]-1<px<high[0]+1 and low[1]-1<py<high[1]+1 and low[2]-2<pz<high[2]+2:
            inb[what]+=1; r=math.hypot(px-d[0],py-d[1])
            if r<max(d[3:5])+1.5: room.append((what,round(px,1),round(py,1),round(pz,1),name))
    if g or inb: print(n,m,'| garage',g,'|',dict(inb),'| AT THE ROOM:',room[:4])
