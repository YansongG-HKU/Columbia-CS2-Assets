"""Use the measured portions that coincide with the three existing Uris roof tiers. Never alter the lot or the dated plant."""
from surface import *
from loft import footprint_ring,fill_ring,panel
from replace_mesh import rewrite
from review import j,save
from rays import Mesh
from glass_metrics import measure
from mesh_choice import mesh
from islands import Layout
import sys,shapely
K='Columbia/UrisHall'
# Rounded inward to the common, unobstructed part of the archived control and the imported deck.
limits=[[-21.31,-33.63,-16.63,-27.70,16.34],[15.70,-33.63,20.33,-27.23,16.35],[-25.10,6.94,23.76,12.84,11.17]]
def ring(x):
    a,b,c,d,h=x
    return np.array([[a,b],[c,b],[c,d],[a,d]])
def check_controls(path):
    s=Mesh(*mesh(path))
    s.tri[:,:,:2]-=np.asarray([.943463552222,-14.3739642442916])
    record=[]
    for row in limits:
        r=shapely.Polygon(ring(row));h=row[-1]
        xy=s.tri[(abs(s.tri[:,:,2]-h).max(1)<.001)&(s.n[:,2]>.999),:,:2]
        region=shapely.union_all(shapely.polygons(xy))
        assert region.contains(r)
        record.append(dict(implemented_bounds_and_level_m=row,implemented_m2=round(r.area,4),control_m2=round(region.area,4)))
    return record

def form(a,L):
    # Seal each roof wall to its actual deck loop. Only the touched horizontal faces are replaced.
    p=a.p.copy();q=[];t=[];norms=[];removed=[]
    src=Mesh(a.p,a.t,a.q)
    coords=[]
    def index(v):
        nonlocal p
        d=len(p);p=np.vstack([p,v]);return np.arange(d,len(p))
    def add(ids,target,side):
        ids=np.asarray(ids,int);tri=p[ids];new=L.uv(tri,side)
        if len(tri)==23:
            # Widen the UV returns closest to the arc's west edge. The geometry
            # stays at its measured positions. Bake via inverse barycentrics.
            chart=L.chart[-1]
            base=chart['normalized'].copy()
            x=tri[:,:,0];y=tri[:,:,1]
            left=np.isclose(x,-25.10)
            base[left,0]+=.012
            base[np.isclose(y,6.94),1]+=.008
            new+=(base-chart['normalized'])*(chart['side']/L.S)
            new=new.astype('f4').astype('f8')
            chart['normalized']=base
        q.append(new);t.append(ids)
        norms.append(flat(tri));coords.append((tri,src,a.n,target))
    G=next(g for g in a.groups.values() if abs(a.tri[g,:,1].max()-40.5)<.05)
    lit=a.level<2
    for current,footprints,h,side in [(a.groups[0],limits[:2],14.30,70 if lit else 14),(G,limits[2:],8.58,182 if lit else 98)]:
        sel=current[(a.tri[current,:,2].min(1)>8)&(normal(a.tri[current])[:,2]>.99999)]
        ids=np.unique(a.t[sel]);outer=shapely.union_all(shapely.polygons(a.tri[sel,:,:2]))
        assert len(ids)==len(sel)+2 and abs(a.tri[sel,:,2]-h).max()<.00002
        assert outer.geom_type=='Polygon' and not outer.interiors
        lookup={tuple(p[x,:2]):x for x in ids}
        targets=[]
        for row in footprints:
            poly=ring(row)
            assert outer.contains(shapely.Polygon(poly))
            base=index(footprint_ring(poly,h));high=index(footprint_ring(poly,row[-1]))
            targets.append((base,high))
            lookup.update({tuple(p[x,:2]):x for x in base})
        holes=[ring(x) for x in footprints]
        plane=shapely.Polygon(outer.exterior,holes)
        assert plane.is_valid
        faces=[]
        for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(plane)):
            indices=[lookup[tuple(v)] for v in shapely.get_coordinates(tri)[:3]]
            if normal(p[indices][None])[0,2]<0:indices=indices[::-1]
            faces.append(indices)
        assert len(faces)==len(sel)+6*len(holes)
        add(faces,sel,384 if lit else 192)
        removed.extend(sel)
        for low,high in targets:
            add(high[[[0,1,2],[0,2,3]]],sel,128 if lit else 64)
            for i in range(4):
                x=(i+1)%4
                add([[low[i],low[x],high[x]],[low[i],high[x],high[i]]],side,64 if lit else 32)
    H=np.ones(len(a.t),bool);H[removed]=False
    t=np.concatenate(t);q=np.concatenate(q);norms=np.concatenate(norms)
    for uv in [q,q.astype('f2').astype('f8')]:
        s=measure(uv)
        assert not s['small'] and not s['intersections'],s
        assert np.min(area2(uv))>0
    tt=np.vstack((a.t[H],t))
    QQ=np.concatenate([a.q[H],q]);NN=np.concatenate([a.n[H],norms])
    assert np.max(abs((a.tri[H])-p[tt[:H.sum()]]))<1e-12
    assert topology(p,tt)==topology(a.p,a.t),(topology(p,tt),topology(a.p,a.t))
    return (p,tt,QQ,NN),coords,dict(replaced_source_ids=[int(i) for i in removed],new_faces=len(t),added_uv=measure(q),added_uv_fp16=s)
def run(src,control,out):
    row=j(src/'index.json')[K]
    r=dict(registration=check_controls(control/'Columbia/UrisHall.npz'),body={},texture={})
    dest=out/'edits'/K
    for levels in [(0,1),(2,)]:
        assets=[Asset(src/'staged',src/'cache',K,row['base'],l) for l in levels]
        for a in assets:
            layout=Layout(assets,16,10)
            geo,items,info=form(a,layout)
            print('geo',a.name,len(geo[1]),[x['side'] for x in layout.chart],flush=True)
            if a.level in (0,2):
                canonical=geo[2][-info['new_faces']:]
                paint=(layout,items)
            else:assert np.allclose(canonical,geo[2][-info['new_faces']:],atol=1e-6)
            r['body'][a.name]=dict(changes=info,model=rewrite(a.f,src/'cache'/K/(a.name+'.npz'),dest/a.name,*geo))
        r['texture'][str(levels[0])]=paint[0].texture(paint[1],dest)
    save(out/'records'/(K+'.json'),r)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
