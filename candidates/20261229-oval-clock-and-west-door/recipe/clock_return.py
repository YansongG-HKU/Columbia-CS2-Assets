"""Join the eaves of the clock pediment to its measured roof and to the lower lintel."""
from return_map import *
from building_parts import oriented,box
from precision import overlap
from planeaudit import test
from opaque_base import texture as base
from reveal_study import loose
from rays import Mesh
S='Columbia/SchermerhornHall'
def directions(t,axis):
    return uv_rect(t[:,:,axis])
def sections(d):
    # Work in the original authoring orientation from the shared texture set.
    a=asset(d,S,1);b=asset(d,S,0)
    by_l=[]
    for m in (b,a):
        g=[i for i,s in m.groups.items() if len(s)==8 and abs(m.tri[s,:,2].max()-31.24)<.00005]
        assert len(g)==1
        by_l.append(m.groups[g[0]])
    assert np.max(abs(a.tri[by_l[1]]-b.tri[by_l[0]]))<.00002
    assert np.max(abs(a.q[by_l[1]]-b.q[by_l[0]]))<.00002
    return a,b,by_l
def pediment(a,ix,tiles):
    # Each cross section is ABCD, in the order low front, high front, high rear, roof edge.
    p=a.tri[ix].reshape(-1,3)
    def actual(P,T):
        h=np.linalg.norm(T-P,axis=1);assert h.min()<.00004,(P,h.min())
        return T[h.argmin()]
    s=[]
    for x,z in [(-9.9,26.15),(.05,31.08),(10.,26.15)]:
        s.append(np.vstack([actual([x,-11.945,z-.17],p),actual([x,-11.945,z+.14],p),
                    actual([x,-11.758,z+.16],p),actual([x,-11.76,z],a.p)]))
    T=[];Q=[];ids=[]
    def add(q,ref,axes,source,tag,sizes,origin):
        t=oriented(q,origin)
        u=directions(t,axes);v=directions(a.tri[ref],source)
        w=slot(a,tiles,tag,t,u,ref,v,sizes)
        T.extend(t);Q.extend(w);ids.extend([int(ix[0])]*len(t))
    for j,(left,right)in enumerate(zip(s,s[1:])):
        mid=np.vstack([left,right]).mean(0)
        back=ix[4*j+2:4*j+4]
        assert np.all(normal(a.tri[back])[:,2]>.87)
        # The oblique trapezoids are parameterized along the rake, with an independent transverse axis.
        for h,k,sizes,tag in [(2,3,[(122,5),(96,4),(74,4),(56,4),(42,4)],'rear'),
                              (3,0,[(122,6),(96,5),(74,4),(56,4),(42,4)],'soffit')]:
            A1,B1,C1,D1=left[h],right[h],right[k],left[k]
            add([[A1,B1,C1],[C1,D1,A1]],back,[0,1],[0,1],tag+str(j),sizes,mid)
        item=left if j==0 else right
        add([item[[0,1,2]],item[[2,3,0]]],back,[1,2],[0,1],'end'+str(j),[(7,8),(6,7),(4,4)],mid)
    t=np.asarray(T);q=np.asarray(Q)
    assert len(t)==12
    tri=np.vstack([a.tri[ix],t]).reshape(-1,3)
    _,idx=np.unique(np.round(tri,6),axis=0,return_inverse=True)
    f=idx.reshape(-1,3);edges=np.column_stack([f.ravel(),np.roll(f,1,1).ravel()])
    c=Counter(map(tuple,edges))
    assert len(c)==len(edges)and all(c[(j,i)]==1 for i,j in edges)
    return list(t),list(q),ids,s
def moulding(a,tiles,T,Q,G):
    # Close a lintel for which the front and top survived but both end quads had lost one triangle.
    ids=a.groups[215];assert len(ids)==7
    section=a.tri[ids]
    lo,hi=bounds(section)
    assert abs(np.r_[lo,hi]-[-1.9,-11.426,13.70,2.,-11.212,13.86]).max()<.00005
    t=box(lo,hi);n=normal(t)
    for axis,sign,ref,coord,tag,size in [(2,-1,[216,217],[0,1],'base',[(45,5),(30,4),(19,3)]),
        (1,1,[218,219],[0,2],'inner',[(45,5),(30,4),(19,3)]),
        (0,-1,[218,219],[1,2],'west',[(5,5),(4,4)]),(0,1,[218,219],[1,2],'east',[(5,5),(4,4)])]:
        sq=t[n[:,axis]*sign>.99999]
        r=uv_rect(sq[:,:,coord])
        source=uv_rect(a.tri[ref][:,:,[0,1] if axis==2 else [0,2]])
        w=slot(a,tiles,'lintel-'+tag,sq,r,ref,source,size)
        T.extend(sq);Q.extend(w);G.extend([215]*2)
    # The lintel belongs to the top course. Terminate the jambs at the underside.
    for start in (238,242):
        q=a.tri[start:start+2].copy()
        top=q[:,:,2]>11.6
        assert np.max(abs(q[:,:,2][top]-11.64))<.00003 and top.sum()==3
        q[:,:,2][top]=a.tri[247:249,:,2].min()
        T.extend(q);Q.extend(a.q[start:start+2]);G.extend([start,start])
def align(a):
    # The imported slab and front wall differ by one FP32 step at 24.3 m.
    # Read the station from the wall and use it on the independent soffit.
    from seat_attach import revise
    wall=(110,47)[a.level];base=(43670,23380)[a.level]
    ix=a.groups[base]
    p=a.p.copy();point=np.unique(a.t[ix])
    assert len(ix)==2 and len(point)==4 and (normal(a.tri[ix])[:,2]<-.999999).all()
    assert abs(np.r_[bounds(a.tri[ix])]-[-14.16,-10.74,24.3,14.06,10.84,24.3]).max()<.00002
    z=a.tri[wall,:,2].min()
    assert 0.<(z-p[point,2]).min() and (z-p[point,2]).max()<.000004
    assert np.array_equal(np.flatnonzero(np.isin(a.t,point).any(1)),ix)
    p[point,2]=z
    revise(a,p)
    return float(z)
def save(a,drop,T,Q,G,s,out):
    align_to=align(a)if a.level!=2 else None
    t=np.array(T);u=np.array(Q);keep=~np.isin(np.arange(len(a.t)),drop)
    if a.level==2:
        assert len(t)+keep.sum()<=500
        for typ in ('f2','f4'):
            count=overlap(np.vstack([a.q[keep],u]).astype(typ).astype('f8'))['pairs_gt_1e_minus_9']
            assert not count,count
        b=np.vstack([a.tri[keep],t])
        result=test(Mesh(b.reshape(-1,3),np.arange(len(b)*3).reshape(-1,3)))
        print('rear same',result['same']['count'],result['same']['pairs'][:3])
    assert not (out/'edits'/a.k/a.name).exists()
    rec=a.write(out/'edits',sorted(drop),t,u,flat(t),sections=G,eps=1.e-8)
    savej(out/'records'/S/('eaves-'+str(a.level)+'.json'),dict(profiles=rounded(s),removed=sorted(drop),soffit_z=align_to,export=rec))
    print(a.level,len(drop),len(t),rec['after'],flush=True)
def build(d,out):
    a,b,br=sections(d)
    assert Image.open(base(d,S,0)).size==(4096,4096)
    tiles=Spare(a,np.vstack([a.q,b.q]),4096,8)
    T,Q,G,s=pediment(a,br[1],tiles)
    save(a,[],T,Q,G,s,out);save(b,[],T,Q,G,s,out)
    record=tiles.save(out/'edits')
    savej(out/'records'/S/'shared.json',record)
    a=asset(d,S,2)
    drop=list(map(int,ground_caps(a)))+[215,220,221]+list(range(236,244))
    keep=~np.isin(np.arange(len(a.t)),drop)
    tiles=Spare(a,a.q[keep],1024,5)
    T,Q,G,s=pediment(a,a.groups[48],tiles)
    moulding(a,tiles,T,Q,G)
    save(a,drop,T,Q,G,s,out)
    savej(out/'records'/S/'distant.json',tiles.save(out/'edits'))
if __name__=='__main__':build(*map(P,sys.argv[1:3]))
