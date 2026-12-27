import sys,math,re,numpy as np; sys.path.insert(0,'REPOSITORY/walk-in-rooms/kit')
import scene
R=[]
for l in open('SCRATCHPAD/fleet/_base/TAKEN.txt'):
    if l[0]!='#': q=l.split(','); R.append((float(q[1]),float(q[2])))
O=[tuple(map(float,m)) for m in re.findall(r'(?m)^Box=(-?[\d.]+),(-?[\d.]+)',open('C:/Path/To/Game/modloader/OSA/OSAScripts.ini',errors='replace').read())]
for t,x,y,r in [('Dillimore',715,-540,190),('Montgomery',1290,300,230),('Blueberry',210,-140,260),('Palomino',2340,40,230),('Fort Carson',-150,1090,260),('El Quebrados',-1500,2610,170),('Barrancas',-810,1520,140),('Bayside',-2450,2330,260)]:
    if len(sys.argv)>1 and sys.argv[1] not in t: continue
    print('==',t); seen=set(); n=0
    for q in scene.around(x,y,r,lod=False):
        if not q.parts: continue
        w=np.vstack([q.world(p.v) for p in q.parts]); s=np.ptp(w,axis=0); c=(w.min(0)+w.max(0))/2
        if not (5<s[0]<45 and 5<s[1]<45 and 3.4<s[2]<14) or any(math.hypot(a-c[0],b-c[1])<9 for a,b in R+O): continue
        if re.search(r'tree|fir_|elm|fence|pole|bush|road|wall|ground|land|bit|spray|crane|tank|rock|cloth|grass|pylon|wire|sign|lamp|bridge|track|canopy',q.name,re.I): continue
        k=(q.name,round(c[0]),round(c[1]))
        if k in seen: continue
        seen.add(k); n+=1
        if n<=30: print('  %s (%.0f, %.0f) %.0f x %.0f x %.0f m'%(q.name,c[0],c[1],*s))
