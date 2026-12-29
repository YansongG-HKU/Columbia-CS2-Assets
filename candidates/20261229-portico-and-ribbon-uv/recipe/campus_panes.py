"""Preserve exact window UV corners and track room visibility by LOD.
Only the _Win files undergo editing. Body, _Gls, settings and texture references are locked.
"""
from geo import *
from panel_see import rays
from window_delta import diffidx,rows,delta,domains
from edge_class import classify
from surface import Asset,flat
from window_match import support
from precision import overlap
from visibility import Wgrid
from rays import Mesh
import shapely as sh
from scipy.spatial import cKDTree
def native(d,k,l):
    return Asset(d/'staged',d/'cache',k,j(d/'index.json')[k]['base'],l,'_Win')
def soup(t,q):
    m=Mesh(t.reshape(-1,3),np.arange(t.size//3).reshape(-1,3))
    m.uv=q
    return m
def visibility(b,w,ix,n=18,az=48):
    angles=(-87,-60,-40,-22,-10,-5,-1,-.1,.1,1,5,10,22,40,65,85,89)
    face=rays(b,w,ix,n,az,False,angles)
    return dict(grid=n,az=az,el=len(angles),indices=list(map(int,ix)),exposures=face.tolist())
def align(d,k,l,out):
    a=readmesh(d,k,0,'_Win');b=readmesh(d,k,l,'_Win')
    body=readmesh(d,k,l)
    ga=group(a);gb=group(b)
    aa=native(d,k,0);bb=native(d,k,l)
    missing,extra=diffidx(a,b)
    g=np.unique(ga[missing])
    assert len(missing)==sum(len(a.groups[i])for i in g)
    face=aa.tri.copy();uv=aa.q.copy();n=aa.n.copy()
    idx={r:i for i,r in enumerate(rows(b.uv))}
    # Retain both 3D and UV values of the corresponding surviving corners.
    for i,r in enumerate(rows(a.uv)):
        if r not in idx:continue
        m=idx[r]
        perm=np.linalg.norm(a.uv[i,:,None]-b.uv[m,None,:],axis=2).argmin(1)
        assert np.array_equal(b.uv[m,perm],a.uv[i]) and len(np.unique(perm))==3
        face[i]=bb.tri[m,perm];uv[i]=bb.q[m,perm];n[i]=bb.n[m,perm]
    adjust={}
    if k=='Columbia/UrisHall':
        # Each individual opening is contained within a simplified continuous strip.
        assert len(missing)==368 and len(extra)==58
        for i in g:
            ix=a.groups[i]
            norm=normal(aa.tri[ix[:1]])[0]
            assert len(ix)==2 and np.max(np.abs(a.n[ix]-norm))<.00005
            origin=aa.tri[ix].mean(1)
            target,dh,z=b.closest(origin,np.broadcast_to(norm,origin.shape),cutoff=.22,angle=.99)
            assert np.isin(target,extra).all(),(int(i),target)
            along=((bb.tri[target]-aa.tri[ix[0],0])@norm)
            assert np.ptp(along)<.00002,(int(i),along)
            offset=float(np.mean(along));assert abs(offset)<.14
            face[ix]+=offset*norm
            adjust[int(i)]=dict(target=target.tolist(),depth=offset)
    elif k=='Columbia/KentHall':
        assert l==2 and g.tolist()==[80,82,84,90,92,94] and len(extra)==12
        for i in g:
            ix=a.groups[i]
            old=b.tri[extra]
            c=int(extra[np.linalg.norm(old.mean(1)-a.tri[ix].mean((0,1)),axis=1).argmin()])
            ix0=b.groups[gb[c]];assert len(ix0)==2
            lo,hi=bounds(b.tri[ix0]);low,high=bounds(aa.tri[ix])
            assert abs(hi[2]-high[2])<.00005 and abs(lo[2]-low[2])<.00005
            assert .249<high[0]-low[0]-hi[0]+lo[0]<.301
            # Keep each existing far wall offset, including the 45 mm deeper portico step.
            y=bb.tri[ix0,:,1]
            assert np.ptp(y)<.00003
            face[ix,:,1]=y.mean()
            newlo,newhi=bounds(face[ix])
            adjust[int(i)]=dict(target=list(map(int,ix0)),prior=[lo.tolist(),hi.tolist()],restored=[newlo.tolist(),newhi.tolist()])
    else:raise ValueError(k)
    old=classify(body,b);new=soup(face,uv)
    hits=classify(body,new);support0=support(b,body);support1=support(new,body)
    print(k,l,old,hits,support1,flush=True)
    assert hits['interior']==0
    assert not any(support1[x]for x in ('no_match_m2','behind_by_1cm_m2','coplanar_within_1mm_m2','deeper_than_20cm_m2'))
    assert (normal(face)*normal(aa.tri)).sum(1).min()>.99999
    assert np.array_equal(uv.astype('f4'),a.uv)
    rec=bb.write(out/'edits',np.arange(len(bb.t)),face,uv,n,eps=1e-9)
    savej(out/'records'/(k+f'-{l}.json'),dict(export=rec,adjustment=adjust,old_edges=old,new_edges=hits,old_support=support0,new_support=support1))
def hidden(d,k,l,gids,out,n=18,num=48):
    src=readmesh(d,k,0,'_Win')
    w=readmesh(d,k,l,'_Win');b=readmesh(d,k,l);target=readmesh(d,k,2,'_Win')
    gt=group(src);gw=group(w)
    origin=np.unique(np.hstack([src.groups[g]for g in gids]))
    values=rows(w.uv);index={r:i for i,r in enumerate(values)}
    chosen=sorted([index[r]for r in rows(src.uv[origin])])
    ix=np.array(chosen)
    assert len(ix)==len(origin) and np.isin(gw,gw[ix]).sum()==len(ix)
    assert np.all(np.isin(ix,diffidx(w,target)[0]))
    # No positive-area match in the actual far layer, even if the topology changed.
    far=domains(target.uv)
    area=float(sh.area(sh.intersection(domains(w.uv[ix]),far)))
    assert area<1e-9,(k,area)
    proof=visibility(b,w,ix,n,num)
    hits=sum(proof['exposures'])
    print(k,l,len(ix),'outside',hits,flush=True)
    if hits:print('veto',k,l,sorted(map(int,np.unique(gw[ix[np.array(proof['exposures'])>0]]))),flush=True);return False
    rec=native(d,k,l).write(out/'edits',ix,[],[],[],eps=1e-9)
    savej(out/'records'/(k+f'-{l}.json'),dict(export=rec,main_groups=gids,far_overlap=area,removed=chosen,area_m2=float(w.area[ix].sum()),occlusion=proof))
    return True
selection={
    'Columbia/HavemeyerHall':[430],
    'Columbia/SchermerhornHall':[269],
}
def edit(d,out,k,n=18,num=48):
    if k in ('Columbia/KentHall','Columbia/UrisHall'):
        for l in ([1,2]if k.endswith('/UrisHall')else [2]):align(d,k,l,out)
    else:
        for l in [1,0]:assert hidden(d,k,l,selection[k],out,n,num)
if __name__=='__main__':
    d,out=map(P,sys.argv[1:3])
    for k in sys.argv[3:]:edit(d,out,key(k))
