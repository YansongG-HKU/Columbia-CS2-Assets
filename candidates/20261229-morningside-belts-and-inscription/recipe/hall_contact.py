"""Recheck grades, occupied UV coordinates, and the new sections on the imported meshes."""
from distance_proof import *
from actual_foot import alpha_grade
from reg_witness import windows,vertical,xy,shoot
from reg_pixel import face_check
from cross_ledger import scan
from hall_guard import sight
from precision import overlap
from visibility import Wgrid
def retain(ref,w):
    weights=Wgrid(15)
    xyz=(weights@w.tri).reshape(-1,3)
    N=np.repeat(w.n,len(weights),axis=0)
    f,h,b=ref.cast(xyz+.00075*N,-N)
    valid=(f>=0)&(abs(h-.00075)<.000032)&((N*ref.n[f]).sum(1)>.999999)
    err=abs(np.einsum('nij,ni->nj',ref.uv[f],b)-(weights@w.uv).reshape(-1,2)).max(1)
    r=dict(samples=len(xyz),unpaired=int(sum(~valid)),max_uv=round(float(err[valid].max()),10),
            max_plane_um=round(float(abs(h[valid]-.00075).max()*1.e6),5))
    assert valid.all() and err.max()<.000008,r
    return r
def layer(r,d,k,l,extra):
    m=readmesh(d,k,l)
    w=readmesh(d,k,l,'_Win')
    sets=test(m)
    sec=scan(d,k,l)
    count={key:[t['count'],round(float(t['pairwise_m2']),9)]for key,t in sets.items()}
    v=rows(d,k,l,551,16,(.2,1.,7.,19.,34.,58.,82.))[1]
    contacts=windows(m,w,38)
    result=dict(site=extra(d,k,l,m,w),frames=contacts,window_faces=sec,stack=count,
                shell=topology(m.p,m.t,1.e-5),detached=len(loose(m)[1]),views=v,
                room_overlap=[overlap(w.uv.astype(t).astype('f8'))for t in ('f4','f2')])
    print(d,k,l,count,len(sec['hits']),v['above_1mm'],v['through_above_1mm'],result['detached'],contacts['standoff_mm'],contacts['nearest_frame_mm'],contacts['below_7mm'],flush=True)
    if r!=d:
        result['retained']=retain(readmesh(r,k,l,'_Win'),w)
        result['hidden']=sight(r,d,k,l)
        assert not any(x['escaped'] for x in result['hidden'].values())
    return result
def proof(d,e,k,extra):
    report={}
    for i,folder in enumerate((d,e)):
        t=report[('before','after')[i]]=status(folder,k)
        t['floor']=alpha_grade(folder,k)
        t['elevation']=[layer(d,folder,k,l,extra)for l in range(3)]
        if i:
            for l,a in enumerate(t['elevation']):
                b=a['frames']
                old=report['before']['elevation'][l]
                assert a['detached']<=old['detached']
                assert not a['window_faces']['hits'] and not a['window_faces']['curved'] and not b['edges']['interior_over_1mm']
                assert not b['no_support'] and not b['rear_bad'] and not b['near'] and not b['below_7mm']
                assert not any(item['pairs_gt_1e_minus_9'] for item in a['room_overlap'])
                assert a['views']['through_above_1mm']<=old['views']['through_above_1mm']
            assert t['interfaces']['body']<=500 and not t['clusters']
            t['views240']=face_check(readmesh(e,k,2),1009,24,(.1,1.,3.1,9.,16.,25.,35.,54.,76.,88.))
            assert not any(item['pairs_gt_1e_minus_9']for item in t['uv'])
            print('far240',t['views240']['verified_back_hits'],flush=True)
    report['tops']=[vertical([readmesh(r,k,l) for r in [d,e]for l in [1,2]],s) for s in (900,1320,2400)]
    return json.loads(json.dumps(report,allow_nan=False))
