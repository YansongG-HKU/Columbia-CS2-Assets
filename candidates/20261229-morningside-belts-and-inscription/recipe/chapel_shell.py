"""Chapel at viewing distance, in the local axes of the supplied model."""
from free_tile import *
from inside_caps import convex_proof
from building_parts import solid,planar,box,soup
from surface import topology
from visibility_street import exposure
K='Columbia/StPaulsChapel'
def op(a,ix,axis):
    return sh.union_all(sh.polygons(np.delete(a.tri[ix],axis,axis=2)),grid_size=.000001)
def cover(a,ix,host,axis,sign,plane):
    src=a.tri[ix]
    assert (sign*normal(src)[:,axis]>.999).all()and abs(src[:,:,axis]-plane).max()<.00001
    p=op(a,ix,axis)
    jj=np.where((-sign*normal(a.tri)[:,axis]>.999)&(abs(a.tri[:,:,axis]-plane).max(1)<.00001))[0]
    jj=np.intersect1d(jj,a.groups[host])
    q=op(a,jj,axis)
    assert len(jj) and p.difference(q).area<.0000001,(ix,jj,p.difference(q).area)
    return dict(subject=ix,plane_m=plane,coverage=jj.tolist(),area_m2=p.area)
def retire(a):
    cuts=[];proof=[];flush=[]
    def test(ix,h,gap=0.):
        proof.append(convex_proof(a,ix,h,gap))
        cuts.extend(ix)
    test([14,15,25,42,43,44,61,62,63,74,75,76],0)
    test(list(range(258,272)),0,.00499)
    test([126,127,138,139],140)
    test([174,175,186,187,198,199,210,211],140,.04999)
    for ix,h,axis,sign,plane in [([172,173,184,185,196,197,208,209],80,2,-1,1.),
                               ([82,83],12,1,1,-16.25)]:
        flush.append(cover(a,ix,h,axis,sign,plane));cuts.extend(ix)
    # A horizontal section at the start of the apse. The wing's front edge
    # moves out at the eave, its west and east roof facets rise towards it.
    apse=[218,219,234,235,250]
    t=a.tri[apse]; assert abs(t[:,:,1]-15.35).max()<.00001
    sec=op(a,apse,1)
    closed=a.groups[32]
    assert not any(topology(a.p,a.t[closed],1.e-5).values())
    edge=a.tri[closed];y=edge[:,:,1];u=np.roll(edge,-1,axis=1);v=np.roll(y,-1,axis=1)
    i,j=np.where((y<15.35-1.e-7)!=(v<15.35-1.e-7))
    q=edge[i,j]+(u[i,j]-edge[i,j])*((15.35-y[i,j])/(v[i,j]-y[i,j]))[:,None]
    w=sh.union_all(sh.linestrings(np.round(q[:,[0,2]].reshape(-1,2,2),6)),grid_size=.000001)
    sections=sh.get_parts(sh.polygonize(sh.get_parts(w)))
    assert len(sections)==1 and sec.difference(sections[0]).area<.000001,(sections,sec)
    cuts.extend(apse)
    # The finial's two bottom triangles fit inside the section defined by
    # the eight closed pitches. Verify against each plane, plus the lower ring.
    dome=a.tri[432:440];n=normal(dome)
    assert (n[:,2]>.1).all()
    base=a.tri[[448,449]]
    clearance=(n*dome[:,0]).sum(1)-base@n.T
    assert clearance.min()>.02 and base[:,:,2].min()>dome[:,:,2].min()
    cuts.extend([448,449])
    assert len(set(cuts))==55
    # At this LOD the porch is open only to -Y. The four rear-facing
    # column surfaces cannot see the exterior, even at an oblique angle.
    # Explicitly check all five boundaries of the porch behind the columns.
    c=[i+j for i in [166,178,190,202] for j in [0,1]]
    lo=np.array([-7.65,-20.66,1.]);hi=np.array([7.65,-16.25,8.15])
    fence=[]
    for axis,sign,h in [(0,-1,80),(0,1,80),(1,1,12),(2,-1,80),(2,1,140)]:
        edge=(hi if sign>0 else lo)[axis]
        p=sh.box(*np.r_[np.delete(lo,axis),np.delete(hi,axis)])
        ix=np.where((normal(a.tri)[:,axis]*sign<-.999999)&(abs(a.tri[:,:,axis]-edge).max(1)<.00001))[0]
        ix=np.intersect1d(ix,a.groups[h]);v=op(a,ix,axis)
        assert len(ix) and p.difference(v).area<.00001,(axis,sign,p,v,ix)
        fence.append(dict(axis=axis,side=sign,boundary=ix.tolist(),covered_m2=p.area))
    t=a.tri[c]
    assert (normal(t)[:,1]>.99999).all() and abs(t[:,:,1]+20.66).max()<.00001
    assert np.all((t[:,:,:2]>=lo[:2]-1.e-6)&(t[:,:,:2]<=hi[:2]+1.e-6))
    assert t[:,:,2].min()>=1.-1.e-6 and t[:,:,2].max()<10.45
    f,b=exposure(soup(a.tri),np.array(c),n=16,num=60)
    assert sum(f)+sum(b)==0,(f,b)
    cuts.extend(c)
    return cuts,dict(internal=proof,flush=flush,apse=apse,apse_m2=sec.area,section=sections[0].wkt,
                 cap_min_margin_m=float(clearance.min()),porch=dict(inside=c,sides=fence,exterior_hits=int(sum(f)+sum(b))))
def plate(axis,a,b,A,B,z,s):
    return planar([[[a,b],[A,b],[A,B]],[[A,B],[a,B],[a,b]]],z,axis,s)
def rim(i):
    y,Y=((-17.,-8.)if i%2==0 else (7.,21.))
    x,X=((-15.60,-13.)if i<2 else (13.,15.60))
    return x,X,y,Y
def cap():
    return solid([(-9.3,-22.05),(9.3,-22.05),(9.3,-16.25),(8.75,-16.25),
                      (8.75,-21.50),(-8.75,-21.50),(-8.75,-16.25),(-9.3,-16.25)],11.2,11.35)
if __name__=='__main__':
    cuts,p=retire(asset(P('v188'),K,2));print(len(cuts),p['cap_min_margin_m'],p['porch'])
