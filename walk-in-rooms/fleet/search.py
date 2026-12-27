"""Free buildings on the whole map with the size of a shop or a house.   python search.py <x0> <x1> <y0> <y1> <file>"""
import sys,math,re,numpy as np; sys.path.insert(0,'REPOSITORY/walk-in-rooms/kit')
import scene
x0,x1,y0,y1=map(float,sys.argv[1:5]); out=open(sys.argv[5],'w'); F='SCRATCHPAD/fleet/_base/TAKEN.txt'
R=[(float(q[1]),float(q[2])) for q in (l.split(',') for l in open(F) if l.strip() and l[0]!='#')]
R+=[tuple(map(float,m)) for m in re.findall(r'(?m)^Box=(-?[\d.]+),(-?[\d.]+)',open('C:/Path/To/Game/modloader/OSA/OSAScripts.ini',errors='replace').read())]
import garages
R+=[((a+b)/2,(c+d)/2) for _,a,b,c,d in garages.garages()]
N=r'tree|fir_|elm|fence|pole|bush|road|wall|ground|land|bit|spray|crane|tank|rock|cloth|grass|pylon|wire|sign|lamp|bridge|track|canopy|alpha|roof|stair|skip|car|truck|boat|pier|pool|palm|billb|gate|step|escape|lod|frates|cont0'
seen=set(); S=170
for i in range(int((x1-x0)/S/1.4)+1):
    for j in range(int((y1-y0)/S/1.4)+1):
        x,y=x0+S*1.4*i,y0+S*1.4*j
        for q in scene.around(x,y,S,lod=False):
            k=(q.name,round(q.position[0]),round(q.position[1]))
            if k in seen or not q.parts or re.search(N,q.name,re.I): continue
            seen.add(k); w=np.vstack([q.world(p.v) for p in q.parts]); s=np.ptp(w,axis=0); c=(w.min(0)+w.max(0))/2
            if not (8<s[0]<40 and 8<s[1]<40 and 3.4<s[2]<18): continue
            d=min(math.hypot(a-c[0],b-c[1]) for a,b in R)
            if d<14: continue
            out.write('%-22s %6.0f %6.0f  %2.0f x %2.0f x %2.0f m, next of ours %4.0f m\n'%(q.name,c[0],c[1],*s,d)); out.flush()
