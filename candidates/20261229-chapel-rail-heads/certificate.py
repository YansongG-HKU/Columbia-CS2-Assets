"""Test the same chapel projections before and after closing three upper arrises."""
from pathlib import Path as P
import sys,json
if not __debug__:raise SystemExit('assertions required')
root,tools=[P(x).resolve()for x in sys.argv[1:3]]
pkg=P(__file__).resolve().parent
sys.path[:0]=list(map(str,[root/'generation/native',pkg/'recipe',pkg,tools,tools/'tools']))
from chapel_fit import tiers,zone
from grade_exposure import rows
from chapel_ten import *
from planeaudit import test
from surface import topology
from reveal_study import loose
def check(d):
    m=readmesh(d,K,2)
    values=tiers(d,True)
    values.update(edges=topology(m.p,m.t),loose=len(loose(m)[1]),planes=test(m))
    data=[]
    for cfg in [(551,16,(.2,1.,7.,19.,34.,58.,82.)),(1009,24,(25.,)),(1052,37,(1.1,7.7,13.,25.3,35.8,48.1,60.4))]:
        x,y=rows(d,K,2,*cfg)
        data.append(dict(raster=cfg[0],azimuths=cfg[1],elevation_deg=cfg[2],stats=y))
        print(d.name,cfg[0],y['above_1mm'],y['through_above_1mm'],flush=True)
    values.update(sights=data,edges_supplement=[zone(d,K,n,m,check=d.name=='after')for n,m in [(508,29),(917,31)]])
    return values
def verify(a,b):
    old,new=[check(d)for d in [a,b]]
    for name in ('tiers','masked','two_sided','lantern'):
        assert new[name]==old[name],name
    for v in new['sights']:assert not v['stats']['above_1mm']
    for v in new['edges_supplement']:
        assert set(v['edge_zone_per_axis_um'])<={'5','25'}
    assert not new['loose'] and new['edges']['open_edges']==old['edges']['open_edges']
    assert not any(v for k,v in new['edges'].items()if k!='open_edges')
    assert old['planes']['same']['count']==new['planes']['same']['count']==0
    first=lambda a:set((j,k)for _,j,k in a['planes']['opposed']['pairs'])
    # The old plane screen bins to 0.1 mm. The new apparent pairs
    # are separated in 3D in the source and on Blender reimport.
    delta=first(new)-first(old)
    assert len(delta)==6 and all(377<=i<j<389 for i,j in delta)
    m=readmesh(b,K,2)
    pairs=[]
    for f in (377,381,385):
        axis=1 if f==377 else 0
        spans=[]
        for s in (raw(b,K,2),m):
            x0=s.tri[f:f+2,:,axis];x1=s.tri[f+2:f+4,:,axis]
            q=float(x1.min()-x0.max())
            assert q>1.5e-5 and q<2.5e-5,(q,f)
            spans.append(q)
        pairs.append(dict(first_face=f,min_clearance_m=spans))
    new['separation']=pairs
    from edge_raw import explain
    for folder,r in [(a,old),(b,new)]:
        details=explain(folder)
        assert not details['after_mask_active']
        r['unmasked']=details
    x,y=[raw(d,K,2)for d in [a,b]]
    assert np.array_equal(x.q,y.q)and np.array_equal(x.t,y.t)
    assert np.array_equal(np.flatnonzero(np.any(x.tri!=y.tri,axis=(1,2))),np.arange(377,389))
    for d in (a,b):
        z=readmesh(d,K,2)
        assert np.max(abs(z.tri-(x if d==a else y).tri))<1.e-5
    changes=[n for n,h in j(a/'index.json')[K]['final'].items()if j(b/'index.json')[K]['final'][n]!=h]
    assert changes==[x.f.name]
    return json.loads(json.dumps(dict(previous=old,candidate=new,changes=changes),allow_nan=False))
result=verify(root/'before',root/'after')
if (pkg/'contact.json').exists():assert j(pkg/'contact.json')==result
else:savej(root/'contact.json',result)
# Directory names segregate the per-asset records, including 0.json and 1.json.
from hashlib import sha256
import json
known=j(pkg/'operation-digests.json')
records={}
for f in (root/'generation').glob('*/records/**/*.json'):
    rel=f.relative_to(root/'generation').as_posix().replace('/records/','/')
    ref=pkg/'operations'/rel
    assert j(f)==j(ref),rel
    records[rel]=sha256(ref.read_bytes()).hexdigest()
assert records==known
