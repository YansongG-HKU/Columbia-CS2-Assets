"""Exact coverage checks on the original opaque parts. Do not claim that arbitrary open surfaces enclose space."""
from geo import *
from surface import topology
import shapely as sh
def convex_proof(a,ix,host,min_gap=0.):
    g=a.groups[host]
    assert not any(topology(a.p,a.t[g],1.e-5).values())
    hull=a.tri[g];n=normal(hull);off=(n*hull[:,0]).sum(1)
    assert (hull@n.T-off).max()<.00002
    t=a.tri[ix]
    dx=(t@n.T-off).max((1,2))
    assert dx.max()<=-min_gap+1.e-7,(host,ix,dx)
    return dict(host=int(host),members=list(map(int,ix)),clearance_mm=np.round(-dx*1.e3,6).tolist())
def containment(a,ix,host):
    # Intersect each projected triangle with all triangles on the closed shell.
    # Height differences are affine per intersection. All extrema are at ring vertices.
    m=a.tri[a.groups[host]]
    assert not any(topology(a.p,a.t[a.groups[host]],1.e-5).values())
    region=sh.polygons(m[:,:,:2]);n=normal(m)
    records=[]
    for i in ix:
        t=a.tri[i]
        poly=sh.Polygon(t[:,:2])
        assert poly.area>1.e-4
        pn=normal(t[None])[0]
        assert abs(pn[2])>.5
        lo,hi=[],[]
        for j in np.where(sh.intersects(region,poly))[0]:
            assert abs(n[j,2])>.0001,(i,j)
            u=sh.intersection(region[j],poly)
            p=sh.get_coordinates(u)
            def z(a,v):return a[2]-(p-a[:2])@v[:2]/v[2]
            gap=z(m[j,0],n[j])-z(t[0],pn)
            if n[j,2]>.1:hi.append((u,float(gap.min())))
            else:lo.append((u,float(-gap.max())))
        margins=[]
        for side in [lo,hi]:
            union=sh.union_all([v for v,e in side])
            assert union.symmetric_difference(poly).area<1.e-8
            zmin=min(e for v,e in side)
            assert zmin>.08
            margins.append(round(float(zmin)*1000.,5))
        records.append(dict(face=int(i),below_above_mm=margins))
    return dict(host=host,tests=records)
