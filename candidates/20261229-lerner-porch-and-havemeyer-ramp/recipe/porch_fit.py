"""Reopen each complete facade. Trace inscription, ramp, abutments, grade and the three layers."""
from seat_report import *
from layer_sweep import sweep
from backcheck import measure_surfaces
from north_fit import H,datum,panel
from lerner_sign import K,closed
from glass_metrics import measure
from scipy.spatial import cKDTree
from shapely import polygons,union_all
def inscription(d,l):
    a=readmesh(d,K,l)
    letters=np.where(np.max(abs(a.tri[:,:,1]+35.43),axis=1)<.00006)[0]
    assert len(letters)==180
    p=a.tri[letters].mean(1)
    probes=[]
    for x in (-.56,0,.56):
        v=np.broadcast_to([x,-1.,0.],p.shape)
        hit=np.zeros(len(p),bool)
        for tag in ['','_Win','_Gls']:
            b=a if not tag else readmesh(d,K,l,tag)
            if b is None:continue
            f,t,_=b.cast(p+.00025*v,v)
            hit|=(f>=0)
        probes.append(int(hit.sum()))
    v=np.broadcast_to([0.,1.,0.],p.shape)
    f,h,_=a.cast(p+.00025*v,v)
    return dict(faces=len(p),angles_deg=np.rad2deg(np.arctan([-.56,0,.56])).round(5).tolist(),
                blocked=probes,unsupported=int(((f<0)|(abs(h-.02975)>.00003)).sum()),back_mm=(1000.*(h+.00025)).round(4)[[h.argmin(),h.argmax()]].tolist())
def footprints(a,b,q,l):
    masks=[];heights=[];areas=[]
    for u in (a,b):
        f,h,_=u.cast(q,np.broadcast_to([0.,0.,1.],q.shape))
        ground=abs(h-1.)<.00005
        assert np.all(u.n[f[ground],2]<-.999)
        masks.append(ground);heights.append(h)
        faces=u.tri[np.max(abs(u.tri[:,:,2]),1)<.00005]
        areas.append(union_all(polygons(faces[:,:,:2]),grid_size=.000001))
    old,now=heights
    grade=masks[0]^masks[1]
    ok=np.isfinite(old)&np.isfinite(now)
    shifted=np.isfinite(old)^np.isfinite(now)
    shifted[ok]=abs(old[ok]-now[ok])>.00005
    arc=(np.linalg.norm(q[:,:2]-[26.,-33.7],axis=1)<2.0001)&(q[:,1]<-33.6999)
    piers=np.minimum(*[np.linalg.norm(q[:,:2]-[x,-34.1],axis=1)for x in (19.8,30.4)])
    ring=(piers<.9001)&(piers>.8692)
    assert not(grade&~ring).any() and not(shifted&~(arc|ring)).any(),(l,sum(grade&~ring),sum(shifted&~(arc|ring)))
    assert not (grade|shifted&ring).any()or l==2
    if (shifted&arc).any():assert np.max(abs(now[shifted&arc]-4.6))<.00007
    diff=areas[0].symmetric_difference(areas[1])
    assert diff.area<.00001 and not grade.any(),diff.area
    return dict(n=len(q),before=int(sum(masks[0])),after=int(sum(masks[1])),changed_grade=int(sum(grade)),
                first_hit_changed_under_arc=int(sum(shifted&arc)),first_hit_changed_at_piers=int(sum(shifted&ring)),
                outside_changed=int(sum(shifted&~(arc|ring))),areas_m2=[round(float(t.area),7)for t in areas],
                symmetric_difference_m2=round(float(diff.area),7))
def arc_body(m):
    group(m)
    ids=[l for l in m.groups.values()if len(l)==48 and np.max(abs(np.r_[bounds(m.tri[l])]-[24.,-35.7,3.6,28.,-33.7,18.2]))<.0001]
    assert len(ids)==1
    f=ids[0];E=closed(m.tri[f])
    t=np.linspace(-np.pi+.001,-.001,305)
    x,z=np.meshgrid(t,np.linspace(3.601,18.199,121));v=np.c_[np.cos(x.ravel()),np.sin(x.ravel()),np.zeros(x.size)]
    p=np.c_[np.full(x.size,26.),np.full(x.size,-33.7),z.ravel()]+v*3.
    member=Mesh(m.p,m.t[f]);f,h,_=member.cast(p,-v)
    assert (f>=0).all() and np.sum(member.n[f]*v,1).min()>.991
    assert np.all((h>.99993)&(h<1.0173)),(h.min(),h.max())
    return dict(closed_edges=E,rays=len(f),sag_mm_max=round(float(max(h-1.)*1000.),5))
def pier_sections(m):
    z,t=np.meshgrid(np.linspace(.004,7.146,89),np.arange(601)*2.*np.pi/601.)
    dr=np.c_[np.cos(t.ravel()),np.sin(t.ravel()),np.zeros(t.size)]
    group(m);members=[]
    for x in (19.8,30.4):
        ix=[v for v in m.groups.values()if len(v)==56 and np.max(abs(np.r_[bounds(m.tri[v])]-[x-.9,-35.,0.,x+.9,-33.2,7.15]))<.00005]
        assert len(ix)==1
        mesh=Mesh(m.p,m.t[ix[0]]);edge_count=closed(mesh.tri)
        origin=np.c_[np.full(z.size,x),np.full(z.size,-34.1),z.ravel()]
        f,h,_=mesh.cast(origin,dr)
        assert (f>=0).all()and (mesh.n[f]*dr).sum(1).min()>.965
        assert h.min()>.86922 and h.max()<.90004,(h.min(),h.max())
        members.append(dict(center_x_m=x,edges=edge_count,count=len(f),radius_min_m=round(float(h.min()),7),radius_max_m=round(float(h.max()),7)))
    return members
def verify(d,e):
    result={}
    for k in [H,K]:
        rec=result[k]={}
        ref=readmesh(d,k,0);lo,hi=bounds(ref.tri)
        p=xy(lo[0]+.001,hi[0]-.001,lo[1]+.001,hi[1]-.001,z=-1.,n=587,m=389)
        for l in range(3):
            a,b=[readmesh(r,k,l)for r in (d,e)]
            w,v=[readmesh(r,k,l,'_Win')for r in (d,e)]
            before,after=[body(r,k,l)for r in (d,e)]
            r=rec[str(l)]=dict(before=before,after=after)
            assert not after['off_grade_islands'] and not after['sides']['backs']
            assert not after['window']['edges']['interior_over_1mm']
            if k==H:
                assert np.array_equal(w.tri,v.tri) and np.array_equal(w.uv,v.uv)
                r['portal']=panel(b,v,l);r['underside']=datum(k,a,b,p)
            else:
                r['underside']=footprints(a,b,p,l)
                r['cylinder']=arc_body(b)
                if l==2:r['piers']=pier_sections(b)
                if l<2:
                    r['sign']=[inscription(f,l)for f in (d,e)]
                    assert not any(r['sign'][1]['blocked'])and not r['sign'][1]['unsupported']
                for typ in ('f2','f4'):
                    s=measure(v.uv.astype(typ).astype('f8'))
                    assert not any(s[name]for name in ['intersections','small','zero'])
                    r['window_uv_'+typ]=s
            print(k,l,before['off_grade_islands'],after['off_grade_islands'],before['sides']['backs'],after['sides']['backs'],after['planes'],after['window']['edges']['interior_over_1mm'],flush=True)
        for label,root in [('baseline',d),('candidate',e)]:
            rec[label]=row(evidence(root,k,N=512,top_N=1536,street=(1.,7.,23.),naz=12))
            rec[label+'_far']=json.loads(json.dumps(sweep(root,k)))
            q=rec[label+'_faces']=measure_surfaces(readmesh(root,k,2))
            if label=='candidate':assert q['sum_back']==0
            print(k,label,*[rec[label]['mf_full_'+n]for n in ['roof','integral','iou']],rec[label+'_far']['summary']['visible'],q['sum_back'],flush=True)
    return result
if __name__=='__main__':savej(sys.argv[3],verify(*map(P,sys.argv[1:3])))
