"""Every pickup, horseshoe, oyster, snapshot and tag of the game at a building that we change: is the ground under it still there, and is it free?"""
import sys,json,os,math,numpy as np; K='REPOSITORY/walk-in-rooms/'; sys.path.insert(0,K+'kit'); import col,scene,contents
W=('pickup','horseshoe','oyster','snapshot','tag','weapon','money','clothes','save')
P=[p for p in contents.all_points() if p[1]!='map icon' and any(w in p[1] for w in W)]
def hits(t,p):
    if not len(t): return np.zeros(0)
    a=t[:,0]; b=t[:,1]-a; c=t[:,2]-a; den=b[:,0]*c[:,1]-b[:,1]*c[:,0]; ok=abs(den)>1e-9; a,b,c,den=a[ok],b[ok],c[ok],den[ok]
    x,y=p[0]-a[:,0],p[1]-a[:,1]; u=(x*c[:,1]-y*c[:,0])/den; w=(y*b[:,0]-x*b[:,1])/den; k=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6); return (a[:,2]+u*b[:,2]+w*c[:,2])[k]
def rows(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def tri(c,R,o):
    T=[(c.v@R+o)[c.t[:,:3]]] if len(c.t) else []
    for b in c.boxes:
        v=[float(x) for x in np.ravel(np.array(b[:2],dtype=float) if hasattr(b[0],'__len__') else np.array(b[:6],dtype=float))]; lo,hi=v[:3],v[3:6]
        for z in (lo[2],hi[2]):
            q=np.array([[lo[0],lo[1],z],[hi[0],lo[1],z],[hi[0],hi[1],z],[lo[0],hi[1],z]])@R+o; T.append(np.array([[q[0],q[1],q[2]],[q[0],q[2],q[3]]]))
    return np.concatenate(T) if T else np.zeros((0,3,3))
bad=0; n=0
for name in [l.strip() for l in open(K+'finished.txt') if l.strip() and l[0]!='#']+['QuickWeddingLV']:
    d=json.load(open(K+'out/%s/place.json'%name)); s=d['space']; near=[p for p in P if math.hypot(p[2]-s[0],p[3]-s[1])<45 and s[5]-6<p[4]<s[6]+25]
    if not near: continue
    old=[t for t in scene.around(s[0],s[1],60,lod=False) if t.name in d['replace']]
    if not old: continue
    new=[tri(col.read(open(K+'out/%s/%s.col'%(name,t.name),'rb').read())[t.name],t.rows,t.position) for t in old]
    for l in d['ipl']:
        q=[v.strip() for v in l.split(',')]; f=K+'out/%s/%s.col'%(name,q[1])
        if os.path.exists(f): new.append(tri(col.read(open(f,'rb').read())[q[1]],rows(list(map(float,q[6:10]))),np.array(list(map(float,q[3:6])))))
    for p in {(q[1],round(q[2],1),round(q[3],1),round(q[4],1)) for q in near}:
        a=np.concatenate([hits(t.solid(),p[1:3]) for t in old]); b=np.concatenate([hits(t,p[1:3]) for t in new]); n+=1
        u=a[a<p[3]+.3]; v=b[b<p[3]+.3]; under=u.max() if len(u) else None; now=v.max() if len(v) else None
        if under is not None and p[3]-under<3 and (now is None or abs(now-under)>.35): bad+=1; print('GROUND GONE  ',name,p,'stood on %.2f, now %s'%(under,now))
        o1=b[(b>p[3]-.2)&(b<p[3]+1.2)]; o0=a[(a>p[3]-.2)&(a<p[3]+1.2)]
        if len(o1) and not len(o0): bad+=1; print('COVERED      ',name,p,o1.round(2))
print(n,'pickups looked at,',bad,'wrong')
