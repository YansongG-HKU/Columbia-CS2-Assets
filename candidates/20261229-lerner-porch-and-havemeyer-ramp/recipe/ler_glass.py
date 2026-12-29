"""Expose only the original clear aperture at each support. Coordinates in local metres."""
from lframes import *
from surface import Asset,flat,normal,write,digest
from proper_cuts import section
from glass_metrics import measure
from edge_class import group
import shapely as sh
from shapely.geometry import box
from guard8 import unsafe
def crop(a,w,out):
    l=a.level;g=group(w)
    ix=[27,28,474]+list(range(68,78)) if l!=2 else [371,840,951]
    m=Mesh(a.p,a.t)
    # Bodies that actually pass through each pane, not all bodies in front of it.
    row=crossings(a,Mesh(w.p,w.t));cover=defaultdict(list)
    for gid,(s,ind,b,M,dims,behind,front,ang,spread,windows)in row.items():
        for k in windows:
            if k not in ix:continue
            if behind<.00005 or front<.00005:continue
            cover[int(k)].append((s,gid))
    T=[];Q=[];drop=[];S=[];records=[]
    for i in ix:
        win=w.groups[i];q=w.q[win];t=w.tri[win]
        n=normal(t)[0]
        assert len(win)==2 and abs(n[1])>.99999 and np.ptp(t[:,:,1])<.000035
        c=t.mean((0,1));X=t[:,:,[0,2]]
        P0=np.c_[X.reshape(-1,2),np.ones(6)]
        M=np.linalg.lstsq(P0,q.reshape(-1,2),rcond=None)[0]
        assert abs(P0@M-q.reshape(-1,2)).max()<.00000012
        region=box(*np.r_[X.min((0,1)),X.max((0,1))])
        pieces=[];obs=[]
        for s,gid in cover[i]:
            v=a.tri[s]
            if len(s)>50:continue
            line=section(v,t,n,0.)
            if line.is_empty:continue
            x,z,u,b=line.bounds
            sign=-np.sign(n[1])
            # A face that runs all the way across the inside of the pane may have one
            # end excluded by clipping. Restore the measured bounds at that endpoint.
            if i in (27,28,474,371,840):
                lo,hi=bounds(v)
                if (hi[0]-lo[0])>.22 or hi[2]-lo[2]<2.8:continue
                assert abs(lo[2]-region.bounds[1])<.00004 and abs(hi[2]-region.bounds[3])<.00004
                slot=box(lo[0],lo[2]-.001,hi[0],hi[2]+.001)
            else:
                xl,xr=sorted([x*sign+c[0],u*sign+c[0]])
                zl=z+c[2];zh=b+c[2]
                assert abs(zh-zl-.097093)<.0001 or l==2
                if l==2:
                    assert abs(xl-region.bounds[0])<.00003 and abs(zl-region.bounds[1])<.00003
                    xl-=.001;zl-=.001
                slot=box(xl,zl,xr,zh)
            area=slot.intersection(region)
            if area.area<1.e-6:continue
            x,z,u,b=area.bounds
            if abs(x-region.bounds[0])<.000025:x=region.bounds[0]
            if abs(u-region.bounds[2])<.000025:u=region.bounds[2]
            if abs(z-region.bounds[1])<.000025:z=region.bounds[1]
            if abs(b-region.bounds[3])<.000025:b=region.bounds[3]
            # Each ray exits that exact opaque part on its way to the exterior.
            ex,ez=np.meshgrid(np.linspace(x+.00004,u-.00004,13),np.linspace(z+.00004,b-.00004,49))
            p=np.c_[ex.ravel(),np.full(ex.size,c[1]),ez.ravel()]
            body=Mesh(a.p,a.t[s]);f,h,jj=body.cast(p,np.broadcast_to(n,p.shape))
            assert (f>=0).all()and (body.n[f]@n).min()>.08,(l,i,gid,(f<0).sum(),(body.n[f]@n).min(),area.bounds)
            pieces.append(box(x,z,u,b))
            obs.append(dict(group=int(gid),bounds_m=[x,z,u,b],hits=len(p),minimum_cover_m=round(float(h.min()),6)))
        assert len(pieces)==(19 if i==474 and l==0 else 2 if i in (27,28,474,371,840)else 1),(l,i,len(pieces))
        aperture=region.difference(sh.union_all(pieces))
        faces=sh.get_parts(sh.constrained_delaunay_triangles(aperture))
        coords=sh.get_coordinates(faces).reshape(-1,4,2)[:,:3]
        assert sh.union_all(sh.polygons(coords)).symmetric_difference(aperture).area<1.e-7
        plane=np.stack([coords[:,:,0],np.full_like(coords[:,:,0],c[1]),coords[:,:,1]],axis=-1)
        rev=normal(plane)@n<0
        plane[rev]=plane[rev,::-1]
        uv=(np.c_[plane[:,:,[0,2]].reshape(-1,2),np.ones(3*len(plane))]@M).reshape(-1,3,2)
        before=uv.copy()
        if unsafe(uv).any():
            # One 21 mm notch quantizes to the same FP16 U value as the right edge.
            # Move its two inner UV corners just across the rounding midpoint, inwards.
            assert l in (0,1) and i==70 and unsafe(uv).sum()==2
            end=uv[:,:,0].max()
            select=(end-uv[:,:,0]>.00016)&(end-uv[:,:,0]<.00021)
            odd=np.float16(end);prev=np.nextafter(odd,np.float16(-1.))
            target=.55*float(prev)+.45*float(odd)
            assert float(np.float16(target))==float(prev)
            uv[:,:,0][select]=target
            assert np.max(np.abs(uv-before))<.00011
            assert uv[:,:,0].min()>=q[:,:,0].min()-.000001
        assert not unsafe(uv).any(),(l,i,int(unsafe(uv).sum()))
        drop.extend(win);T.extend(plane);Q.extend(uv);S.extend([i]*len(plane))
        records.append(dict(first=i,blocks=obs,max_delta_uv=round(float(abs(uv-before).max()),9),removed_m2=round(float(region.area-aperture.area),7),pieces=len(plane)))
    keep=~np.isin(np.arange(len(w.tri)),drop)
    xyz=np.vstack([w.tri[keep],T]);uv=np.vstack([w.q[keep],Q])
    mix=Mesh(xyz.reshape(-1,3),np.arange(3*len(xyz)).reshape(-1,3))
    after=classify(m,mix)
    print(l,'window',len(xyz),'cover',sum(q['removed_m2']for q in records),after,flush=True)
    assert after['interior_over_1mm']==0
    for typ in ('f2','f4'):
        diag=measure(uv.astype(typ).astype('f8'))
        assert not any(diag[k]for k in ('zero','small','intersections')),diag
    if out:
        q=w.write(out/'edits',drop,T,Q,flat(np.asarray(T)),sections=S,eps=1.e-8)
        savej(out/'records'/K/('openings-'+str(l)+'.json'),dict(changes=records,edges=after,export=q))
def run(d,out):
    for l in (2,1,0):
        a=asset(d,K,l);meta={};cut=set()
        if l!=2:
            meta['ribs']=other(a)
            assert len(meta['ribs'])==(17 if not l else 0)
            meta['bars']=bars(a,readmesh(d,K,l,'_Win'))
            print(l,meta['bars']['adjusted'],len(loose(Mesh(a.p,a.t))[1]),flush=True)
        w=Asset(d/'staged',d/'cache',K,j(d/'index.json')[K]['base'],l,'_Win')
        crop(a,w,out)
        if out and l!=2:
            if not l:
                # The prismatic rear faces moved parallel to themselves in revise().
                # Write the existing buffers, keeping every corner attribute untouched.
                f=out/'edits'/K/a.name
                assert not f.exists()
                write(a.root,a.version,f);meta['body_sha256']=digest(f)
            else:assert not meta['bars']['adjusted']and not meta['ribs']
            savej(out/'records'/K/('frames-'+str(l)+'.json'),meta)
if __name__=='__main__':run(P(sys.argv[1]),P(sys.argv[2])if len(sys.argv)>2 else None)
