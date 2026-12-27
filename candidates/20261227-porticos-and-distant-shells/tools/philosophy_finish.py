"""Reconstruct the distant shell from the registered middle-tier features of Philosophy Hall."""
from shell_parts import *
from rays import Mesh
from window_match import data,support
from replace_mesh import rewrite
from review import save,j
from profile_fit import exterior,impacts
from pathlib import Path
import sys
K='Columbia/PhilosophyHall'
from morningside_steps import dual_stair,flight,lantern
def structure(mid):
    d=pieces((mid.p,mid.t))
    def section(w,y,z):
        return footprint_ring([[-w,5.35-y],[w,5.35-y],[w,5.35+y],[-w,5.35+y]],z)
    rings=[(22.75,9.55,0.),(22.75,9.55,.9),(22.60,9.4,.9),(22.60,9.4,6.4),
           (22.45,9.25,6.4),(22.45,9.25,26.),(23.55,10.35,26.8)]
    core=solid([section(*a)for a in rings])
    # The hipped roof and four paired chimney positions come from this exact export.
    parts=[d[23208],core,d[216]]
    for k in (236,260,284,308):
        a,b=d[k][0],d[k+12][0]
        parts.append(box([*b.min(0)[:2],a[:,2].min()],b.max(0)))
    parts+=[box([-24.,-10.,0.],[24.,-4.05,6.4])]
    for i in [-1,1]:
        x0,x1=sorted([1.60*i,24.*i])
        parts.append(box([x0,-10.,6.4],[x1,-9.55,7.4]))
        k=23242 if i==-1 else 23266
        a,b=d[k][0],d[k+12][0]
        parts.append(box(a.min(0),[*(a.max(0)[:2]),b[:,2].max()]))
    parts+=[flight(d,16610,-3.90),lantern(-4.,-5.5),lantern(4.,-5.5)]
    parts+=dual_stair(d[23338],38,6.4,-10.)
    return parts
def make(root,folder,out):
    stem=j(root/'index.json')[K]['base']
    mid,w=data(root/'cache',K,stem,1)
    parts=structure(mid)
    v,t=combine(parts);print('components',[len(m[1])for m in parts],len(t))
    origin=np.concatenate([np.full(len(m[1]),i)for i,m in enumerate(parts)])
    protect=np.isin(origin,[0,1,2,len(parts)-3])
    if len(t)>500:
        # Only occluded undersides of the added detail prisms may be discarded.
        a,b,c,d=exterior((v,t),864);win=impacts((v,t),w)
        inside=np.flatnonzero(((a+b+c+d+win)<1e-12)&~protect&(normal(v[t])[:,2]<-.99))
        print('hidden',len(inside))
        assert len(inside)>=len(t)-500
        v,t=subset(v,t,~np.isin(np.arange(len(t)),inside[:len(t)-500]))
    print(len(t),topology(v,t),support(w,Mesh(v,t)))
    assert len(t)<=500
    write_geo((v,t),folder/(K+'.npz'))
    # All coarse windows refer to the unchanged main UV field. Keep the exact
    # registered FBX vertices from LOD1, including arches and the three basement faces.
    nm=stem+'_LOD2_Win.fbx';cache=root/'cache'/K/(nm+'.npz')
    n=np.load(root/'cache'/K/(stem+'_LOD1_Win.fbx.npz'))['n'].astype('f8')
    save(out/'records'/(K+'_Win.json'),rewrite(root/'staged'/K/nm,cache,out/'edits'/K/nm,w.p,w.t,w.uv,n))
if __name__=='__main__':make(*map(Path,sys.argv[1:]))
