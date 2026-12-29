"""Confirm the window and masonry profiles on the exported files, in the same metric frame."""
from seat_report import *
from layer_sweep import sweep
from tip_fit import verify as edges
from scipy.spatial import cKDTree
from glass_metrics import measure
from shapely import polygons,union_all,box
H='Columbia/HavemeyerHall'
S='Columbia/SchermerhornHall'
F='Columbia/FayerweatherHall'
L='Columbia/LowMemorialLibrary'
def panel(a,w,l):
    # Check cuts on the reopened window, including the two new cut boundaries and the old UV law.
    q=w.tri[924:];origin=w.uv[924:]
    assert len(q)==4
    sect=union_all(polygons(q[:,:,[0,2]]))
    ref=box(-8.8,8.1,-7.3,11.2).difference(box(-9.884,7.404,-8.004,10.81))
    diff=ref.symmetric_difference(sect).area
    assert diff<.00008,diff
    assert np.abs(q[:,:,1]-q[0,0,1]).max()<.00004
    x,z=np.meshgrid(np.linspace(-8.799,-8.005,121),np.linspace(8.101,10.809,211))
    p=np.c_[x.ravel(),np.full(x.size,-24.),z.ravel()]
    f,h,b=a.cast(p,np.broadcast_to([0.,1.,0.],p.shape))
    assert (f>=0).all() and max(h+p[:,1])<q[0,0,1]-.08
    for tp in ['f2','f4']:
        r=measure(w.uv.astype(tp).astype('f8'))
        assert r['intersections']==0 and r['small']==0
    return dict(rays=len(f),uncovered_m2=round(sect.area,7),profile_error_m2=round(diff,9),
                station_m=round(float(q[0,0,1]),7),front_clearance_mm=round(float(q[0,0,1]-max(h+p[:,1]))*1000.,4))
def closed(a,l):
    # Match the rakes without relying on face numbers after export.
    t=a.tri
    band=(t[:,:,1].max(1)<-11.757)&(t[:,:,1].min(1)>-11.946)&(t[:,:,2].min(1)>25.97)&(t[:,:,0].min(1)>-9.901)&(t[:,:,0].max(1)<10.001)
    contour=np.array([[x,y,z+e]for x,z in ((-9.90,26.15),(.05,31.08),(10.,26.15))
                      for y,e in ((-11.945,-.17),(-11.945,.14),(-11.758,.16),(-11.76,0.))])
    band&=(cKDTree(contour).query(t)[0]<.00003).all(1)& (np.abs(t[:,:,1]+11.76).max(1)>.0001)
    q=t[band]
    p=cKDTree(q.reshape(-1,3))
    ref=np.array([[-9.9,-11.76,26.15],[.05,-11.76,31.08],[10.,-11.76,26.15]])
    dist,order=p.query(ref)
    assert dist.max()<.00003
    at=np.where(~band)[0];r=cKDTree(t[at].reshape(-1,3)).query(ref)[0]
    assert r.max()<.00003
    # Boundary edges of the folded trim must pair in opposite directions.
    v=t[band].reshape(-1,3);pairs=cKDTree(v).query_ball_point(v,.000016)
    ids=np.array([min(s)for s in pairs]).reshape(-1,3)
    C=Counter(zip(ids.ravel(),np.roll(ids,1,1).ravel()))
    assert len(q)==20 and all(c==1 and C[(j,i)]==1 for (i,j),c in C.items()),(len(q),len(C))
    return dict(closed_faces=len(q),closed_edges=len(C)//2,trim_at_roof_mm=(1000.*dist).round(5).tolist(),roof_mm=(1000.*r).round(5).tolist())
def oval(a,l):
    t=a.tri
    ring=(abs(t[:,:,1]+7.832)<.00003).all(1)&(abs(t[:,:,0])<.726).all(1)&(abs(t[:,:,2]-13.493)<.841).all(1)
    assert ring.sum()==[24,16,12][l]
    other=cKDTree(t[~ring].reshape(-1,3))
    pts=t[ring].reshape(-1,3);pts=pts[(abs(pts[:,0])+abs(pts[:,2]-13.493))>.25]
    mismatch=other.query(pts)[0]
    assert mismatch.max()<.000025
    result=dict(ring_stations=int(ring.sum()),largest_gap_mm=round(float(mismatch.max()*1000.),6))
    if l==2:
        # Stand on the landing and cast forward at both masonry parapets.
        for left,right,side in [(-12.3,-1.6,'left'),(1.6,12.3,'right')]:
            x,z=np.meshgrid(np.linspace(left+.001,right-.001,711),np.linspace(6.401,7.399,67))
            p=np.c_[x.ravel(),np.full(x.size,-12.723),z.ravel()]
            i,h,_=a.cast(p,np.broadcast_to([0.,-1.,0.],p.shape))
            assert min(i)>=0 and abs(h-.027).max()<.00003 and a.n[i,1].min()>.99999
            result[side]=dict(samples=len(i),deviation_mm=round(float(abs(h-.027).max()*1000),6))
    return result
def datum(k,a,b,p):
    # A 5 cm foundation is bounded by the declared lot, not by the roof eaves.
    # Keep projecting overhanging strips independently of the footprint.
    def limit(m):
        t=m.tri[(m.n[:,2]<-.9999)&(m.tri[:,:,2].max(1)<-.04996)]
        assert len(t)==2
        return np.round(np.asarray(bounds(t))[:,:2],4)
    lo,hi=limit(a);assert np.array_equal([lo,hi],limit(b))
    interior=((p[:,:2]>=lo)&(p[:,:2]<=hi)).all(1)
    g=shoot(b,p[interior],np.array([0.,0.,1.]),cut=(-.05002,-.04998))
    assert not(g['miss']+g['off_target']+g['wrong_orientation']),(k,g)
    r=dict(apron_m=np.array([lo,hi]).tolist(),n_all=len(p),inside=g,outside_count=int(sum(~interior)))
    if not interior.all():
        q=p[~interior];both=[]
        for x,m in [('before',a),('after',b)]:
            f,h,_=m.cast(q,np.broadcast_to([0.,0.,1.],q.shape))
            good=f>=0;z=h[good]-1.
            both.append(h)
            r[x]=dict(open=int(sum(~good)),at_zero=int(sum(abs(z)<.00004)),above=int(sum(z>.00004)),below=int(sum(z<-.00004)),
                     z_m=[float(z.min()),float(z.max())]if len(z)else None)
        assert np.array_equal(np.isfinite(both[0]),np.isfinite(both[1]))
        ok=np.isfinite(both[0])
        r['change_max_mm']=round(float(max(abs(both[0][ok]-both[1][ok]),default=0.))*1000.,5)
        assert r['change_max_mm']<.1
    return r
def certificate(d,e,keys=None):
    result={}
    keys=set(keys or j(e/'index.json'))
    if L in keys:result.update(edges(d,e,[L]))
    for k in sorted(keys-{L}):
        rec=result[k]={}
        ref=readmesh(d,k,0);lo,hi=bounds(ref.tri)
        q=xy(lo[0]+.001,hi[0]-.001,lo[1]+.001,hi[1]-.001,z=-1.,n=587,m=389)
        for l in range(3):
            a,b=[readmesh(r,k,l)for r in (d,e)]
            w,v=[readmesh(r,k,l,'_Win')for r in (d,e)]
            before,after=body(d,k,l),body(e,k,l)
            r=rec[str(l)]=dict(before=before,after=after)
            assert not after['off_grade_islands']
            if k==H:
                assert np.array_equal(w.tri[:924],v.tri[:924]) and canonical(w.uv[:924])==canonical(v.uv[:924])
                r['portal']=panel(b,v,l)
            else:
                assert np.array_equal(w.tri,v.tri) and canonical(w.uv)==canonical(v.uv)
                if k==S:r['clock']=closed(b,l)
                elif k==F:r['ellipse']=oval(b,l)
            if l<2:
                s=r['window_cuts']=compare(a,b,v)
                assert not s['nonplanar']and s['new_length_m']==0.,(k,l,s)
            r['underside']=datum(k,a,b,q);g=r['underside']['inside']
            print(k,l,before['off_grade_islands'],after['off_grade_islands'],before['sides']['backs'],after['sides']['backs'],after['planes'],g['miss'],g['off_target'],g['wrong_orientation'],after['window']['edges']['interior_over_1mm'],flush=True)
        for name,root in [('baseline',d),('candidate',e)]:
            ev=evidence(root,k,N=512,top_N=1536,street=(1.,7.,23.),naz=12)
            rec[name]=row(ev)
            rec[name+'_distant']=json.loads(json.dumps(sweep(root,k)))
            print(k,name,*[rec[name]['mf_full_'+n]for n in ['roof','integral','iou']],rec[name+'_distant']['summary']['visible'],flush=True)
    return result
if __name__=='__main__':
    d,e=map(P,sys.argv[1:3]);savej(sys.argv[3],certificate(d,e,sys.argv[4:]or j(e/'subset.json')))
