"""A common projection for the before/after windows, with and without culling on the opaque body."""
from geo import *
from window_delta import delta
from uv_match import canonical
from window_match import support
from edge_class import classify
def footprint(m,w,w1,N=768,num=16,angles=(.25,8,25,52,79)):
    x=[(q.p,q.t)for q in (m,w,w1)]
    out=[]
    for el in angles:
        for az in np.arange(num)*(360/num):
            p,g,r=project(x,az,el,N)
            z0,i0=raster(p[1],w.t,N,1);z1,i1=raster(p[2],w1.t,N,1)
            for flag in [0,1]:
                depth,_=raster(p[0],m.t,N,flag)
                ac=np.isfinite(z0)&(z0>depth+.0007);bc=np.isfinite(z1)&(z1>depth+.0007)
                out.append([float(az),float(el),flag,int(ac.sum()),int(bc.sum()),int((ac&~bc).sum()),int((bc&~ac).sum())])
    out=np.array(out)
    return {str(i):dict(views=len(out[i::2]),before=int(out[i::2,3].sum()),after=int(out[i::2,4].sum()),lost=int(out[i::2,5].sum()),gained=int(out[i::2,6].sum()),max_lost=int(out[i::2,5].max()),max_gained=int(out[i::2,6].max()))for i in [0,1]}
def verify(d,e,k,size=640,az=12):
    entry=j(d/'index.json')[k]['final']
    after=j(e/'index.json')[k]['final']
    changed=[n for n,h in entry.items()if after[n]!=h]
    assert all(n.endswith('_Win.fbx')for n in changed)
    rows=[]
    for l in range(3):
        b=readmesh(d,k,l);u=readmesh(d,k,l,'_Win');v=readmesh(e,k,l,'_Win')
        z=dict(uv_before=delta(readmesh(d,k,0,'_Win'),u),uv_after=delta(readmesh(e,k,0,'_Win'),v),
            sizes=[len(u.t),len(v.t)],backing=support(v,b))
        if not(np.array_equal(u.uv,v.uv)and np.array_equal(u.tri,v.tri)):
            z['raster']=footprint(b,u,v,N=size,num=az)
            print(k,l,z['sizes'],[(y['lost'],y['gained'],y['before'])for y in z['raster'].values()],flush=True)
        # No implicit acceptance of a changed window order, coverage, or missing backing.
        rows.append(z)
    result=dict(edited=changed,resolution=size,per_ring=az,layers=rows)
    return json.loads(json.dumps(result))
if __name__=='__main__':
 d,e,out=map(P,sys.argv[1:4])
 for k in sys.argv[4:] or j(e/'subset.json'):
    savej(out/(k+'.json'),verify(d,e,k,672,14))
