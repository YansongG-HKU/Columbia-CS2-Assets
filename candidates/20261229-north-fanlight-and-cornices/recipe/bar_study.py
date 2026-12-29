"""Classify edge hits relative to each actual window's local plane and identify intersecting transverse bars."""
from geo import *
from edge_class import impacts,edge_score
from seat_attach import fit
def crossings(a,w):
    A=Mesh(a.p,a.t)
    i,b,p=impacts(A,w)
    score=edge_score(w,b,p)
    valid=score>.0001
    i=i[valid];b=b[valid];p=p[valid]
    g=group(a)[i];h=group(w)[b]
    out={}
    for gid in np.unique(g):
        s=a.groups[gid];ix=np.where(g==gid)[0];t=a.tri[s];ids=b[ix]
        M=w.n[ids].mean(0)
        M/=np.linalg.norm(M);u=np.array([-M[1],M[0],0.]);u/=np.linalg.norm(u)
        orient=np.stack([u,M,np.cross(u,M)],1)
        V=t@orient;lo,hi=bounds(V)
        Q=w.tri[ids]@orient
        c=float(Q[:,:,1].mean())
        A0=float(np.min(w.n[ids]@M))
        out[int(gid)]=(s,ix,ids,M,hi-lo,c-lo[1],hi[1]-c,A0,np.ptp(Q[:,:,1]),np.unique(h[ix]))
    return out
def study(d,k,l):
    a=asset(d,k,l);w=readmesh(d,k,l,'_Win')
    if w is None:return
    if l<2:fit(a)
    H=Counter();sample={}
    for gid,(s,ix,ids,M,dims,b,f,ang,spread,windows) in crossings(a,w).items():
        x,y,z=dims
        row=(len(s),round(float(min(x,z)),3),round(float(y),3),round(float(b),4),round(float(f),4),float(round(ang,3)),len(windows),len(ix))
        H[row]+=1
        if row not in sample:sample[row]=(gid,int(windows[0]),desc(a.tri[s]),desc(w.tri[w.groups[windows[0]]]))
    print(k,l,sum(H.values()),len(H),sum(r[-1]*n for r,n in H.items()),flush=True)
    for r,n in H.most_common(14):
        print(' ',n,r,*sample[r],flush=True)
if __name__=='__main__':
 for k in sys.argv[2:]:
    for l in [1,0,2]:study(P(sys.argv[1]),k,l)
