"""Before a building is given to a builder: is it needed by the game?   python gate.py <model> <x> <y> [reason]
Exit code 1 stops next.sh. A garage, a building of the story and a container are never given out. Points of the scripts of the game in or at
the building stop it too, until somebody has looked at them and says in `reason` why the building is free."""
import collections,math,sys
import numpy as np
sys.path.insert(0,'REPOSITORY/walk-in-rooms/kit')
import contents,garages,scene
model,x,y=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); reason=' '.join(sys.argv[4:]); stop=[]; ask=[]
L=[q for q in scene.around(x,y,30,lod=False) if q.name==model and q.parts]
if not L: print('STOP: no %s at %.0f %.0f'%(model,x,y)); sys.exit(1)
q=min(L,key=lambda t:math.dist(t.position[:2],(x,y))); v=np.vstack([q.world(p.v) for p in q.parts]); low,high=v.min(0)-3,v.max(0)+3
if any(w in model for w in ('frates','cont0','frght')): stop.append('a freight container is no building')
stop+=['garage %s of the game'%n for n,a,b,c,d in garages.garages() if a<high[0] and b>low[0] and c<high[1] and d>low[1]]
stop+=['story: '+w for w,(a,b,r) in garages.STORY.items() if math.hypot(a-x,b-y)<r]
c=collections.Counter()
for name,what,a,b,z in contents.all_points():
    if what!='map icon' and low[0]<a<high[0] and low[1]<b<high[1] and low[2]-2<z<high[2]+2 and ('main.scm' in name or 'script.img' in name): c[what]+=1
if c: ask.append('points of the game at the building: '+', '.join('%d x %s'%(n,w) for w,n in c.most_common()))
for s in stop: print('STOP:',s)
for s in ask: print(('looked at: ' if reason else 'LOOK FIRST: ')+s+(' -> '+reason if reason else ''))
sys.exit(1 if stop or ask and not reason else 0)
