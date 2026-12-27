"""Pair consecutive treads at their mean elevation in the distant Fayerweather profile."""
from shell_parts import *
from profile_fit import exterior,impacts
from rays import Mesh
from mesh_choice import load_meshes
from window_match import support
from review import j,save
from pathlib import Path
import sys
K='Columbia/FayerweatherHall'
def adaptive(m):
    v,t=m
    z=round(v[:,2].max(),4);y,y1=[round(r,4) for r in (v[:,1].min(),v[:,1].max())]
    outer=round(v[:,0].max(),4);inner=1.50
    count=(len(t)-4)//16
    assert count==37
    def x(i):return outer-(outer-inner)*i/count
    # Keep the very first, middle and last treads. Group the others in pairs.
    indices=np.r_[0,1,np.arange(3,18,2),18,20,np.arange(22,37,2),37]
    assert np.diff(indices).max()==2 and len(indices)==21,indices
    line=[(-outer,0)]
    for q,r in zip(indices,indices[1:]):
        h=z*(q+r+1.)/(2*count)
        line+=[(-x(q),h),(-x(r),h)]
    full=np.array(line[:-1]+[(-a,b) for a,b in line[:-1][::-1]])
    a=np.c_[full[:,0],np.full(len(full),y),full[:,1]]
    b=a.copy();b[:,1]=y1
    return tris([panels(a,b)])
def main(ref,first,out):
    r=j(ref/'index.json')[K]
    old=load_meshes(ref/'cache',K,r,2)
    cur=load_meshes(first/'cache',K,r,2)
    d=pieces(cur[''])
    d[62]=adaptive(pieces(old[''])[84])
    v,t=combine(d.values())
    locked=np.concatenate([np.full(len(m[1]),k) for k,m in d.items()])
    total=len(t);win=Mesh(*old['_Win'])
    a,b,c,e=exterior((v,t),860);w=impacts((v,t),win)
    visible=10*a+500*b+100*c+80*e+1000*w
    removable=(visible==0)&(~np.isin(locked,[0,62,150,326]))
    tri=v[t]
    removable |= (visible==0)&(locked==62)&(normal(tri)[:,2]<-.999)&(abs(tri[:,:,2]).max(1)<.00005)
    sizes=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
    # Prefer omitting the smallest hidden surfaces. Protect all surfaces of
    # the stair profile itself and the window backings before considering removal.
    keep=np.ones(total,bool);eligible=np.flatnonzero(removable)
    print('available',len(eligible),'need',total-500,flush=True)
    assert len(eligible)>=total-500
    keep[eligible[np.argsort(sizes[eligible])[:total-500]]]=False
    revised=subset(v,t,keep);info=support(win,Mesh(*revised))
    print(info)
    write_geo(revised,out/(K+'.npz'))
    save(out/(K+'.json'),dict(after=info,hidden_removed=int((~keep).sum()),removed_area_m2=float(sizes[~keep].sum()*.5),removed=np.flatnonzero(~keep).tolist()))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
