"""Retain the existing crown and far atlas. Set each apse wall parallel to
its corresponding column of LOD0 window panes in local metres."""
from pathlib import Path
from review import j,save
from surface import Asset,normal
from anchor_faces import fbx
from rays import Mesh,unit,points,samples4
from loft import panel,fill_ring,footprint_ring
from guard8 import unsafe
from window_match import corr,support
import numpy as np
import sys
H='Columbia/HavemeyerHall'
S='Columbia/SchermerhornHall'
def item(root,k,l,s=''):
    return Asset(root/'staged',root/'cache',k,j(root/'index.json')[k]['base'],l,s)
def zone(k,t):
    x,y,z=t.mean(1).T
    return (y>7.3)&(x<8.8)&(x>-14)&(z<20) if k==H else (y>10.7)&(x<10)&(x>-11)&(z<17)
def planes(k,w):
    sel=zone(k,w.tri)
    assert sel.sum()==(102 if k==H else 119)
    n=normal(w.tri)
    a=np.rad2deg(np.arctan2(n[:,0],n[:,1])).round()
    result=[]
    for d in sorted(set(a[sel]),reverse=True):
        ids=np.where(sel&(a==d))[0]
        v=w.tri[ids].reshape(-1,3)
        # All panes have horizontal sills. Fit the principal direction in plan
        # after removing each face centre (two different window reveals).
        tmp=w.tri[ids,:,:2]
        p=tmp-tmp.mean(axis=1,keepdims=True)
        _,_,M=np.linalg.svd(p.reshape(-1,2),full_matrices=False)
        vec=M[1]*np.sign(M[1,1])
        assert (n[ids,:2]@vec>.99999).all() and len(ids)==17
        proj=v[:,:2]@vec
        level=(np.max(proj)+np.min(proj))*.5
        assert abs(abs(proj-level)-.09).max()<.00002
        result.append((vec,level,ids))
    if k==H:
        n,b,_=result[-1]
        n=n*[-1,1];b+=2*(-1.85)*n[0]
        result.insert(0,(n,b,np.empty(0,dtype=int)))
    return result
def perimeter(root,k,offset):
    w=item(root,k,0,'_Win');m=item(root,k,2)
    g=m.group(12 if k==H else 36)
    t=m.tri[g]
    order=np.unique(t[:,:,:2].round(4).reshape(-1,2),axis=0)[::-1]
    assert len(order)==9 and abs(order[-1,1]-order[0,1])<.0001
    y=round(float(order[0,1]),3)
    old=order
    pl=planes(k,w)
    mid=item(root,k,1)
    v=mid.tri[mid.group(123)]
    plan=np.unique(v[:,:,:2].round(4).reshape(-1,2),axis=0)[::-1]
    assert len(plan)==15
    win=[];P=[old[0]]
    for i,(n,h,ids)in enumerate(pl):
        if k==H and i==0:
            # Entire sill line there is obscured by the projecting east wing.
            # Fit the hidden return against 1,441 radial samples of LOD1.
            assert np.max(abs(plan[[0,2]]-[[10.2,7.4],[9.006,10.676]]))<.025
            P.append(np.array([9.781,9.434]))
            continue
        T=np.array([-n[1],n[0]])
        center=plan[2*i+1];w2=offset[min(i,6-i)][0]
        depth=h+offset[min(i,6-i)][1]
        center=center+(depth-center@n)*n
        P.extend((center-w2*T,center+w2*T))
        z=w.tri[ids].copy()
        x=z[:,:,:2]@n
        z[:,:,:2]+=(depth+.018-x)[:,:,None]*n
        extent=(z[:,:,:2]-center)@T
        assert abs(extent).max()<w2-.064
        win.append((z,w.q[ids]))
    P=np.array([*P,old[-1]])
    assert np.all(np.diff(P[:,0])<0)
    return w,m,g,old,P,win
from glass_metrics import measure
def radialpt(points,center,u):
    d=points-center
    ang=np.arctan2(d[:,1],d[:,0])
    j=int(np.searchsorted(ang,u).clip(1,len(ang)-1))-1
    ray=np.r_[np.cos(u),np.sin(u)]
    alpha=np.linalg.solve(np.stack([points[j+1]-points[j],-ray],axis=1),-d[j])[0]
    assert -.00001<=alpha<=1.00001
    return j,max(0.,min(1.,alpha))
def remap(m,g,k,old,P):
    # Split the one far atlas seam at its original plan bearing. The window
    # centres and arc subdivision have their own bearings, independent of UV.
    xyz=m.tri[g]
    ht=round(float(xyz[:,:,2].max()),3)
    C=.5*(old[0]+old[-1])
    U=np.arctan2(*(old-C).T[::-1])
    seam=7 if k==H else 3
    i,t=radialpt(P,C,U[seam])
    B=(1-t)*P[i]+t*P[i+1]
    P=np.insert(P,i+1,B,axis=0)
    assert len(P)==(16 if k==H else 17)
    fn=normal(xyz)
    arcs=[]
    for p,r in zip(old,np.roll(old,-1,axis=0)):
        dx=np.linalg.norm(xyz[:,:,:2]-p,axis=2)<.00018
        dy=np.linalg.norm(xyz[:,:,:2]-r,axis=2)<.00018
        ids=(dx|dy).all(1)
        assert ids.sum()==2
        z=xyz[ids,:,2];q=m.q[g[ids]]
        uv=np.array([[q[mask[ids]&(abs(z-Z)<.0001)].mean(0)for Z in (0,ht)]for mask in (dx,dy)])
        arcs.append(uv)
    jumps=[j for j in range(1,8) if abs(arcs[j-1][1]-arcs[j][0]).max()>1e-4]
    assert jumps==[seam],jumps
    points=[]
    for a,b in zip(P[:-1],P[1:]):
        points.append(panel([np.r_[a,-.012],np.r_[b,-.012],np.r_[b,ht+.012],np.r_[a,ht+.012]]))
    qside=[]
    for rank in range(len(P)-1):
        uv=[]
        for d in [rank,rank+1]:
            u=np.arctan2(*(P[d]-C)[::-1])
            idx,alpha=radialpt(old,C,u)
            if d==i+1:idx,alpha=(seam-1,1.)if d==rank+1 else (seam,0.)
            uv.append((1-alpha)*arcs[idx][0]+alpha*arcs[idx][1])
        qside.append(panel([uv[0][0],uv[1][0],uv[1][1],uv[0][1]]))
    if k==H:
        # The two original missing underside triangles are recoverable from
        # reflected measured corner positions on the opposite overhang.
        tri=m.tri[m.group(89)]
        rim=np.unique(tri[abs(tri[:,:,2]-ht)<.0001].round(5),axis=0)
        rim=rim[np.argsort(rim[:,0])]
        assert len(rim) in (15,16),len(rim)
        lid=panel([[*rim[-1]],[-1.85,7.4,ht],[*rim[-3]],[*rim[-2]]])
        assert min(-normal(lid)[:,2])>.999
        use=m.group(89)
        sel=use[(normal(m.tri[use])[:,2]<-.999)]
        tri=m.tri[sel];t=m.q[sel]
        left=lid.copy();left[:,:,0]=-3.7-left[:,:,0]
        # Map each corner to the nearest counterpart on the same underside.
        d=np.linalg.norm(left[:,:,None]-tri.reshape(-1,3),axis=3)
        assert d.min(2).max()<.0001
        extra=t.reshape(-1,2)[d.argmin(2)]
        points.append(lid);qside.append(extra)
    Q=np.vstack(qside)
    assert not unsafe(Q).any()
    return np.vstack(points),Q,P
def run(root,dest,k):
    offset=([(1.01,-.095),(1.15,-.067),(1.26,-.049),(1.32,-.045)] if k==H else [(1.17,-.075)]*3+[(.89,0.)])
    w,m,g,old,P,cols=perimeter(root,k,offset)
    xyz,uv,pts=remap(m,g,k,old,P)
    assert len(xyz)==len(g)
    far=item(root,k,2,'_Win')
    ind=np.where(zone(k,far.tri))[0]
    X=np.concatenate([t for t,q in cols]);Q=np.concatenate([q for t,q in cols])
    alluv=np.concatenate([np.delete(far.q,ind,axis=0),Q])
    for a in [alluv,alluv.astype('f2').astype('f8')]:
        checks=measure(a)
        assert not checks['intersections'] and not checks['small'],checks
    assert not unsafe(alluv).any()
    edits=dest/'edits'
    assert not (edits/k).exists()
    body=m.write(edits,g,xyz,uv)
    panes=far.write(edits,ind,X,Q)
    rec=dict(columns_m=offset,old_plan=old.tolist(),new_plan=pts.tolist(),levels_m=[0.,float(xyz[:,:,2].max())],
            apse_columns=len(X)//17,body=body,panes=panes,scope='Existing UV seam, LOD0 reveals merged only in the far silhouette. Other geometry, maps and settings untouched.')
    save(dest/'records'/(k+'.json'),rec)
    print(k,body['after'],panes['after'],body['after_topology'],panes['delta_bytes'],flush=True)
if __name__=='__main__':
    for k in (H,S):run(*map(Path,sys.argv[1:3]),k)
