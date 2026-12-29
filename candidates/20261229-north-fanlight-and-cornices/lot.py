"""Separate lot samples from overhanging cornices. Uses the archived source footprint and a second fixed grid."""
from pathlib import Path as P
import sys
if not __debug__:raise SystemExit('assertions required')
root,tools=map(lambda x:P(x).resolve(),sys.argv[1:])
pkg=P(__file__).resolve().parent
sys.path[:0]=list(map(str,[root/'generation/native',pkg/'recipe',pkg,tools,tools/'tools']))
from grade_witness import *
K='Columbia/KentHall'
q=xy(-31.999,31.999,-15.999,15.999,z=-1.,n=587,m=389)
res={}
for label in ['before','after']:
    d=root/label
    lo,hi=bounds(readmesh(d,K,0).tri)
    full=xy(lo[0]+.001,hi[0]-.001,lo[1]+.001,hi[1]-.001,z=-1.,n=587,m=389)
    inside=(abs(full[:,0])<32.)&(abs(full[:,1])<16.)
    res[label]={}
    for l in range(3):
        a=readmesh(d,K,l)
        r={}
        base=a.tri[(abs(a.tri[:,:,2]+.05)<.00002).all(1)]
        assert len(base)==2
        r['extent_m']=np.round(bounds(base),6).tolist()
        assert np.allclose(bounds(base),[[-32.,-16.,-.05],[32.,16.,-.05]],rtol=0,atol=.00002)
        for key,p in [('full_inside',full[inside]),('full_outside',full[~inside]),('lot',q)]:
            s=shoot(a,p,np.array([0.,0.,1.]),cut=(-.05002,-.04998))
            if key=='full_outside':
                assert s['off_target']+s['miss']==s['n']and s['low']>23.
            else:assert s['off_target']==s['miss']==s['wrong_orientation']==0
            r[key]=s
        res[label][str(l)]=r
        print(label,l,r['lot']['n'],r['full_outside']['miss'],r['full_outside']['off_target'],flush=True)
if (pkg/'lot.json').exists():assert j(pkg/'lot.json')==res
else:savej(root/'lot.json',res)
