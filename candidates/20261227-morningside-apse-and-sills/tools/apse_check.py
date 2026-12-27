"""Validate the exported arc, contact surfaces, window anchorage and the front
fanlight omitted in the older distant model. No assumed game opacity."""
from apse_sills import H,S,item,zone,normal,fbx,j,save,Path
from window_match import measures
from rays import samples4,points,Mesh
from glass_metrics import measure
from guard8 import unsafe
from ortho import axes,raster,project
import shapely as sh
import numpy as np,sys
from apse_profiles import radial
def validate(old,new,k):
    # Use the actual read-back vertex positions, including FBX applied transforms.
    m=fbx(new,k,2)[1];b=fbx(old,k,2)[1]
    idx=12 if k==H else 36
    a=item(old,k,2);g=a.group(idx)
    keep=np.setdiff1d(np.arange(len(a.tri)),g)
    assert np.array_equal(m.tri[:len(keep)],b.tri[keep]) and np.array_equal(b.uv[keep],m.uv[:len(keep)])
    assert len(keep)==468 and len(m.tri)==len(b.tri)==500
    h=20. if k==H else 17.
    wall=m.tri[468:(498 if k==H else 500)]
    P=np.vstack([wall[::2,0,:2],wall[-2,1,:2]])
    oldplan=np.unique(b.tri[g,:,:2].round(4).reshape(-1,2),axis=0)[::-1]
    midRaw=item(new,k,1);mid=fbx(new,k,1)[1]
    midplan=np.unique(mid.tri[midRaw.group(123),:,:2].round(4).reshape(-1,2),axis=0)[::-1]
    C=.5*(oldplan[0]+oldplan[-1]);ang=np.linspace(.00001,np.pi-.00001,1441)
    assert np.max(abs(P[[0,-1]]-oldplan[[0,-1]]))<.00003
    def fit(x):
        dist=abs(radial(x,C,ang)-radial(midplan,C,ang))
        return np.r_[dist.mean(),np.percentile(dist,[50,95,100])].round(7).tolist()
    stats=dict(radial_count=len(ang),fields=['mean_absolute_m','median_m','p95_m','max_m'],prior=fit(oldplan),new=fit(P))
    plan=sh.Polygon(P)
    assert plan.is_valid
    def cap(target,sign):
        take=(abs(m.tri[:,:,2]-target).max(1)<.00008)&(sign*m.n[:,2]>.99999)
        seat=sh.union_all(sh.polygons(m.tri[take,:,:2]),grid_size=.0001)
        missing=float(plan.difference(seat.buffer(.00014)).area)
        assert missing<1e-8,missing
        return {'z':target,'missing_m2':missing,'triangles':int(take.sum())}
    base=cap(0,1);soffit=cap(h,-1)
    extent=[float(-wall[:,:,2].min()),float(wall[:,:,2].max()-h)]
    assert min(extent)>.01197 and max(extent)<.01203
    # Trace along the entire chord from the previous rear cap to the
    # retained, outward-facing masonry. Include seams in the top and bottom.
    kept=Mesh(m.p,m.t[:468])
    x,z=np.meshgrid(np.linspace(P[-1,0]+.0003,P[0,0]-.0003,431),np.linspace(.0003,h-.0003,301))
    a=np.c_[x.ravel(),np.full(x.size,C[1]),z.ravel()]
    forward=np.broadcast_to([0.,1.,0.],a.shape)
    i,d,_=kept.cast(a,forward)
    assert min(i)>=0 and min(d)>.149 and min(kept.n[i,1])>.99,(min(i),min(d),min(kept.n[i,1]))
    cover=dict(base=base,underside=soffit,rim_inset_m=np.round(extent,6).tolist(),rear_samples=len(a),min_rear_cover_m=round(float(min(d)),6),new_footprint_m2=round(float(plan.area),6))
    W=fbx(new,k,2,'_Win')[1];oldW=fbx(old,k,2,'_Win')[1];near=fbx(new,k,0,'_Win')[1]
    p,n,area=points(W,samples4())
    i,d,w=m.closest(p,n,cutoff=.25,angle=.97)
    assert min(i)>=0 and abs(d+.018).max()<.000025
    # Additional barycentric tests include all corners and edges on the new faces.
    u=zone(k,W.tri)
    tri=W.tri[u];N=W.n[u]
    grid=np.array([[a,b,9-a-b]for a in range(10)for b in range(10-a)])/9.
    q=(grid@tri).reshape(-1,3)
    v=np.repeat(N,len(grid),axis=0)
    ids,ds,_=m.cast(q,-v)
    assert ids.min()>=468 and abs(ds-.018).max()<.000035,(ids.min(),ds.min(),ds.max())
    before=measures(oldW,near);after=measures(W,near);inverse=measures(near,W)
    assert not after['no_match_m2'] and not after['different_uv_m2'] and not inverse['different_uv_m2']
    for uv in (W.uv,W.uv.astype('f2').astype('f8')):
        check=measure(uv)
        assert not check['small'] and not check['intersections']
    for uv in (W.uv,m.uv):assert not unsafe(uv).any()
    record=dict(four_point_count=len(d),min_max_backing_m=[float(min(-d)),float(max(-d))],
        arc_full_perimeter_count=len(ds),arc_clearance=[float(min(ds)),float(max(ds))],earlier_far_to_near=before,
        far_to_near=after,near_to_far=inverse)
    # The 13-surface front fanlight is a separate, inherited LOD omission.
    t=item(new,k,0,'_Win');indices=t.group(430 if k==H else 269)
    assert len(indices)==13 and len(t.t)-len(indices)==len(W.t) or (k==H and len(t.t)-len(indices)<len(W.t))
    f=Mesh(near.p,near.t[indices])
    origins=(grid@f.tri).reshape(-1,3);dr=np.repeat(f.n,len(grid),axis=0)
    fan=[]
    for l in (0,1,2):
        body=fbx(new,k,l)[1]
        c,r,_=body.cast(origins,dr)
        fan.append(dict(level=l,rays=len(c),straight_out_unblocked=int(sum(c<0)),first_distance_m=np.round(np.percentile(r[c>=0],[0,50,100]),6).tolist()))
    return dict(asset=k,arc_profile=stats,joined_surfaces=cover,windows=record,front_fanlight_normal_only=fan,
        interpretation='Reverse projection has a separate front fanlight under the existing portico. No physical visibility through glass is inferred.')
def run(old,new,out):
    for k in (H,S):
        r=validate(old,new,k);save(out/(k+'.json'),r)
        print(k,r['arc_profile'],r['joined_surfaces']['min_rear_cover_m'],[v['straight_out_unblocked']for v in r['front_fanlight_normal_only']],flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
