"""What is solid over and under a point, from the files of a place: the game before, and with our models.   python up.py <Place> x y z"""
import sys,json,numpy as np; sys.path.insert(0,'REPOSITORY/walk-in-rooms/kit'); import col,scene
O='REPOSITORY/walk-in-rooms/out/'; n=sys.argv[1]; p=list(map(float,sys.argv[2:5])); d=json.load(open(O+n+'/place.json'))
def rows(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def hits(t):
    z=[]
    for a in t:
        v1,v2=a[1]-a[0],a[2]-a[0]; den=v1[0]*v2[1]-v1[1]*v2[0]
        if abs(den)<1e-9: continue
        x,y=p[0]-a[0][0],p[1]-a[0][1]; u=(x*v2[1]-y*v2[0])/den; w=(y*v1[0]-x*v1[1])/den
        if u>=-1e-6 and w>=-1e-6 and u+w<=1+1e-6: z.append(round(float(a[0][2]+u*v1[2]+w*v2[2]),2))
    return sorted(set(z))
def solid(name,R,o):
    c=col.read(open('%s%s/%s.col'%(O,n,name),'rb').read())[name]; T=[(c.v@R+o)[c.t[:,:3]]] if len(c.t) else []
    for b in ((x[:3],x[3:6]) if not hasattr(x[0],"__len__") else x for x in (tuple(np.ravel(np.array(y,dtype=object)[:2].tolist() if hasattr(y[0],"__len__") else y)) for y in c.boxes)):
        lo,hi=np.array(b[0]),np.array(b[1]); q=np.array([[lo[0],lo[1],hi[2]],[hi[0],lo[1],hi[2]],[hi[0],hi[1],hi[2]],[lo[0],hi[1],hi[2]]])@R+o; T.append(np.array([[q[0],q[1],q[2]],[q[0],q[2],q[3]]]))
        q=np.array([[lo[0],lo[1],lo[2]],[hi[0],lo[1],lo[2]],[hi[0],hi[1],lo[2]],[lo[0],hi[1],lo[2]]])@R+o; T.append(np.array([[q[0],q[1],q[2]],[q[0],q[2],q[3]]]))
    return hits(np.concatenate(T)) if T else []
for t in scene.around(p[0],p[1],45,lod=False):
    h=hits(t.solid())
    if h: print('before:',t.name,h)
import os
for l in d['ipl']:
    q=[v.strip() for v in l.split(',')]; o=np.array(list(map(float,q[3:6]))); R=rows(list(map(float,q[6:10])))
    if os.path.exists('%s%s/%s.col'%(O,n,q[1])):
        for lab,M in (('',R),('T',R.T)):
            h=solid(q[1],M,o)
            if h: print('ours  :',q[1],lab,h); break
for m in d['replace']:
    t=[t for t in scene.around(p[0],p[1],60,lod=False) if t.name==m][0]; print('ours  :',m,'(changed building)',solid(m,t.rows,t.position))
