"""Restore both real rail sections without changing the 1024 square material size or flipping a face."""
from free_tile import *
from inside_caps import convex_proof,containment
from glass_metrics import measure
from surface import topology
from opaque_base import texture as source_color
K='Columbia/AveryHall'
def retire(a):
    # Four five-sided shafts. Both their horizontal ends are inside
    # the closed limestone capitals and pedestals. The upper ends of the
    # capitals in turn lie within the cornice.
    groups=[]
    for pos in range(4):
        start=398+16*pos
        groups.extend([(np.arange(start,start+3),292+12*pos),(np.arange(start+3,start+6),340+12*pos),
            ([350+12*pos,351+12*pos],452)])
    report=[convex_proof(a,ids,root,.00199)for ids,root in groups]
    cuts=[v for ids,h in groups for v in ids]
    # All nine roof structures reach below the external roof surface.
    ids=[i+r for i in range(32,140,12)for r in [0,6]]
    upper=containment(a,ids,0)
    cuts+=ids
    assert len(set(cuts))==50
    return cuts,dict(internal=report,sloped=upper)
def fill(a,t):
    # Rail colour is uniform on both actual primary maps. All secondary
    # maps are constant at these positions, including tangent-space normal.
    result={}
    for role in ROLES:
        img=np.asarray(Image.open(texture(a,role)))
        group0=a.groups[476]
        if role=='BaseColor':
            assert img.shape[2]==4
            v=encode(sample(img,a.q[group0].mean(1),role))
            assert (v[:,:3]==[96,100,96]).all()
            result[role]=np.array([96,100,96,255],dtype='u1')
        else:
            from visibility import Wgrid
            pts=(Wgrid(9)@a.q[np.r_[476:500]]).reshape(-1,2)
            samples=encode(sample(img,pts,role))
            assert (samples==samples[0]).all(),role
            result[role]=samples[0]
    return result
def build(d,out):
    a=asset(d,K,2)
    drop,proof=retire(a)
    for i in (476,488):drop.extend(a.groups[i])
    m=asset(d,K,1);b=asset(d,K,0)
    components=[651,657,663,669,675,681]
    tri=np.concatenate([m.tri[m.groups[i]] for i in components])
    other=np.concatenate([b.tri[b.groups[i+90]] for i in components])
    assert len(tri)==72 and abs(tri-other).max()<.00002
    for l,root in [(0,b),(1,m)]:
        im=np.asarray(Image.open(source_color(d,K,l)))
        for i in components:
            uv=root.q[root.groups[i+90*(1-l)]]
            assert (encode(sample(im,uv.mean(1),'BaseColor'))[:,:3]==[96,100,96]).all()
    used=np.delete(a.q,drop,axis=0)
    paint=fill(a,tri)
    charts=Spare(a,used,1024,guard=7)
    def colour(u,v,*args):return {k:np.tile(c,(len(u),1))for k,c in paint.items()}
    uv=[]
    for i in range(6):
        t=tri[12*i:12*i+12]
        # Independently orient each rectangular face in a metal-only guttered tile.
        q=np.empty((12,3,2));groups=defaultdict(list)
        for j,n in enumerate(normal(t)):groups[tuple(n.round(5))].append(j)
        assert len(groups)==6
        for j,(n,f)in enumerate(sorted(groups.items())):
            assert len(f)==2
            v=t[f]
            dirs=np.stack([v[0,1]-v[0,0],v[0,2]-v[0,1],v[0,0]-v[0,2]])
            axis=dirs[np.argsort(np.linalg.norm(dirs,axis=1))[1]]
            axis/=np.linalg.norm(axis)
            up=np.cross(normal(v)[0],axis)
            u=v@np.stack([axis,up]).T
            lo,hi=u.min((0,1)),u.max((0,1))
            h=np.clip((hi[1]-lo[1])/(hi[0]-lo[0])*2.5,.25,1.)
            q[f]=(((u-lo)/(hi-lo)*[.94,.90*h]+[.03,.05])+[j%2,j//2])/[2,3]
        uv.append(charts.add('rail '+str(i),t,q,[(w,w*3//4)for w in (112,88,72,64,48,40,32,24)],colour))
    new_q=np.vstack(uv)
    assert len(a.t)-len(drop)+len(tri)==498
    s=a.write(out/'edits',drop,tri,new_q,flat(tri),sections=np.repeat(components,12))
    proof.update(fbx=s,materials=charts.save(out/'edits'),from_mid=components)
    savej(out/'records'/K/'returns.json',proof)
    print(K,s['before'],s['after'],s['delta_bytes'],proof['materials']['charts'],flush=True)
if __name__=='__main__':build(*map(P,sys.argv[1:3]))
