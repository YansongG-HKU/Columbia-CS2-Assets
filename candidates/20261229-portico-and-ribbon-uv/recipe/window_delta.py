"""Compare triplets, UV coverage, surface matches and physical exposure separately."""
from geo import *
from uv_match import canonical,domains
from scipy.spatial import cKDTree
from visibility import Wgrid
from visibility_street import directions
from window_match import corr,measures,support
import shapely as sh
def rows(uv):
 q=np.array(uv);idx=np.lexsort((q[:,:,1],q[:,:,0]),axis=1);f=q[np.arange(len(q))[:,None],idx,:]
 return list(map(bytes,f.astype('f4')))
def diffidx(a,b):
    aa=rows(a.uv);bb=rows(b.uv)
    assert len(set(aa))==len(aa) and len(set(bb))==len(bb)
    def choose(r,s):
        ref=set(s)
        return np.array([i for i,w in enumerate(r)if w not in ref],int)
    return choose(aa,bb),choose(bb,aa)
def indices(m,x):
 g=group(m);return {int(i):len(m.groups[i])for i in np.unique(g[x])}
def delta(a,b):
 # Counts in both directions with LOD0 as reference
 n,f=diffidx(a,b);s1=domains(a.uv[n]);s2=domains(b.uv[f])
 total=float(abs(sh.area(sh.polygons(a.uv))).sum())
 rec=dict(main=len(a.t),test=len(b.t),ordered=bool(np.array_equal(a.uv,b.uv)),missing=n.tolist(),extra=f.tolist(),
    main_groups=indices(a,n),test_groups=indices(b,f),fraction=float(sh.symmetric_difference(s1,s2).area/total),
    absent_m2=round(float(a.area[n].sum()),6),extra_m2=round(float(b.area[f].sum()),6))
 # Precision of mapping on physically comparable samples. No-match is kept separate.
 for source,target,d in [(a,b,'forward'),(b,a,'reverse')]:rec[d]=measures(source,target)
 if len(n) and len(f):
    p=a.tri[n].mean(1);w=b.tri[f].mean(1);dist,idx=cKDTree(w).query(p)
    rec['same_world']=int((dist<.0002).sum())
    rec['near_world']=int((dist<.10).sum())
    rec['unique']=len(np.unique(idx))
    rec['distance_p90']=round(float(np.quantile(dist,.9)),5)
 return rec
def run(root,k):
    main=readmesh(root,k,0,'_Win')
    if main is None:return []
    result=[]
    for l in (1,2):
        m=readmesh(root,k,l,'_Win')
        assert m is not None,k
        z=delta(main,m)
        if not z['ordered']:print(k,l,len(z['missing']),len(z['extra']),len(z['main_groups']),len(z['test_groups']),round(z['fraction']*100,4),z.get('same_world'),z.get('distance_p90'),flush=True)
        result.append(z)
    return result
if __name__=='__main__':
 root=P(sys.argv[1]);sel=sys.argv[2:] or j(root/'index.json')
 for k in sel:
    k=key(k);p=root/'uv_check'/(k+'.json')
    if not p.exists():savej(p,run(root,k))
