"""Confirm suspect facet-edge samples with direct double-precision barycentric intersections."""
from geo import *
from section_views import traced
from visibility_street import directions,Wgrid
def direct(body,o,d,limit=150.):
    t=body.tri;n=body.n
    use=np.flatnonzero(n@d>.00001)
    a=t[use,0]
    depth=np.sum((a-o)*n[use],axis=1)/(n[use]@d)
    ids=use[(depth>.0000001)&(depth<limit)]
    if not len(ids):return None
    v=t[ids]
    D=(v[:,1:]-v[:,:1]).transpose(0,2,1)
    rhs=o-v[:,0]
    sol=np.linalg.solve(np.concatenate((D,np.broadcast_to(-d,(len(ids),3))[:,:,None]),axis=2),rhs[:,:,None])[:,:,0]
    inside=(sol[:,0]>=-2.e-8)&(sol[:,1]>=-2.e-8)&(sol[:,0]+sol[:,1]<=1.+2.e-8)
    if not np.any(inside):return None
    i=np.argmin(np.where(inside,sol[:,2],np.inf))
    return dict(face=int(ids[i]),range_m=round(float(sol[i,2]),7),barycentric=np.r_[sol[i,:2],1.-sol[i,:2].sum()].round(8).tolist())
def verify(body,T,n,res,steps):
    pts=(Wgrid(res)@T).reshape(-1,3)
    suspects=[];n_total=0;escaped=0
    for d in np.vstack([n,directions(steps)]):
        if n@d<.00001:continue
        live,h,_=traced(body,pts,d)
        n_total+=len(pts)
        for p in pts[live]:
            B=direct(body,p,d)
            if not B:escaped+=1
            if len(suspects)<20:suspects.append(dict(point=p.round(7).tolist(),eye=d.round(7).tolist(),intersection=B))
    return dict(count=n_total,escaped=escaped,examples=suspects)
