"""Recover the exposed side of the stair, stair rail ends, bases, capitals and the west fascia."""
from handrail import *
from visibility_street import Wgrid
from scipy.spatial import cKDTree
from seat_attach import revise
def under(a):
    # The rear end gable and the cheeks of the plinth terminate inside the main masonry.
    hide=[79,80,107,108,443,444,474,12,13,14,17,18,19]
    M=Mesh(a.p,a.t[a.groups[333]])
    slab=Mesh(a.p,a.t[a.groups[0]])
    skim=(Wgrid(67)@a.tri[hide]).reshape(-1,3)
    counts=[]
    for s,q in [(M,skim[skim[:,2]>.00004]),(slab,skim[skim[:,2]<=.00004])]:
        if not len(q):continue
        for dr in np.vstack([np.eye(3),-np.eye(3)]):
            f,h,_=s.cast(q,np.broadcast_to(dr,q.shape))
            ok=(f>=0)&(s.n[f]@dr>1.e-5)
            if dr[2]<0 and s is M:
                # The walls terminate on the top of the foundation slab.
                ids=f<0
                if ids.any():
                    j,t,_=slab.cast(q[ids],np.broadcast_to(dr,q[ids].shape))
                    ok[ids]=(j>=0)&(abs(q[ids,2]-t)<.000035)&(slab.n[j,2]>.99999)
            off=int(sum(~ok))
            counts.append([len(f),off])
            assert off==0,(dr,len(q),off)
    # End polygons of both columns project entirely into their respective capitals.
    for g,c in [(249,232),(304,287)]:
        ids=a.groups[g];ids=ids[normal(a.tri[ids])[:,2]>.99999]
        assert len(ids)==4
        t=a.tri[ids]
        lo,hi=bounds(a.tri[a.groups[c]])
        assert (t>lo+.005).all()and(t<hi-.005).all()
        hide.extend(map(int,ids))
    # The cap had a 4 mm mismatch at its return. Meet the exact rear
    # station of the block below. The block's hidden upper skin is then redundant.
    ids=np.unique(a.t[a.groups[145]])
    pos=ids[np.abs(a.p[ids,1]+18.25)<.00002]
    assert len(pos)>=4
    p=a.p.copy();p[pos,1]=a.tri[[180,181],:,1].max()
    assert np.max(abs(p-a.p))<.00401
    revise(a,p)
    top=a.tri[[180,181]];under=a.tri[[145,146]]
    assert np.ptp(np.r_[top[:,:,2].ravel(),under[:,:,2].ravel()])<.00003
    assert sh.union_all(sh.polygons(top[:,:,:2])).difference(sh.union_all(sh.polygons(under[:,:,:2])).buffer(.00002)).area<.000001
    hide.extend([180,181])
    return hide,counts
def build(d,out):
    a=asset(d,H,2);assert len(a.t)==499
    hide,counts=under(a)
    keep=~np.isin(np.arange(len(a.t)),hide)
    tiles=Spare(a,a.q[keep],1024,5)
    T=[];Q=[];G=[];added=[]
    def add(g,x,s,src,sizes,ids=None):
        ref=a.tri[src];n=normal(ref)[0]
        r=a.tri[a.groups[g]]
        axis=[u for u in range(3)if u!=x]
        b,e=bounds(r)
        # Build a rectangle on the exact original limits, including the mitred rail ends.
        pos=e[x] if s>0 else b[x]
        corners=np.unique(r.reshape(-1,3).round(5),axis=0)
        corners=corners[abs(corners[:,x]-pos)<.00003]
        if len(corners)==4 and g in (121,127):
            b,e=bounds(corners)
        def quad(b,e):
            q=np.tile(b,(4,1));q[:,x]=pos
            q[[1,2],axis[0]]=e[axis[0]];q[[2,3],axis[1]]=e[axis[1]]
            return q
        q=quad(b,e)
        dist,ij=cKDTree(r.reshape(-1,3)).query(q)
        q[dist<.00004]=r.reshape(-1,3)[ij[dist<.00004]]
        if g==155:
            p=a.tri[[175],::-1].copy();p[:,:,0]=b[0]
        else:
            p=q[[[0,1,2],[0,2,3]]] if ids is None else q[ids]
            if normal(p)[0,x]*s<0:p=p[:,::-1].copy()
        assert np.all(normal(p)[:,x]*s>.99999)
        # Keep each existing half in situ and restore only the missing half.
        if g in (328,240,295):
            matching=a.groups[g][normal(r)[:,x]*s>.99999]
            assert len(matching)==1
            assert sh.union_all(sh.polygons(np.vstack([p,a.tri[matching]])[:,:,axis])).area>np.prod((e-b)[axis])-.00001
        uv=uv_rect(p[:,:,axis]);coords=[j for j in range(3)if j!=abs(n).argmax()]
        dom=uv_rect(ref[:,:,coords])
        label='return-%s-%s-%s'%(g,x,s)
        Q.extend(slot(a,tiles,label,p,uv,src,dom,sizes))
        T.extend(p);G.extend([g]*len(p));added.append(dict(part=g,axis=x,sign=s,original=list(map(int,src)),faces=len(p)))
    # Rectangular reverse sides and the exact missing triangles.
    thin=[(4,54),(4,32),(4,20),(3,16)]
    short=[(7,7),(6,6),(5,5),(4,4)]
    add(328,0,1,[331,332],thin,[[0,1,2]])
    add(155,0,-1,[175],short)
    for g in (240,295):add(g,2,-1,[g+1,g+2],[(16,17),(14,14),(10,10),(8,8)],[[0,2,3]])
    for g in (220,320):add(g,2,-1,[g,g+1],short)
    add(188,2,-1,[188,189],[(79,14),(55,10),(47,9),(34,7),(21,4)])
    add(47,0,1,[49,50],thin)
    add(270,0,-1,[274,275],thin)
    add(276,0,1,[280,281],thin)
    for g in (121,127):
        for s in (-1,1):add(g,0,s,[109,110],short)
    T,Q=np.array(T),np.array(Q)
    assert len(hide)==23 and len(T)==24
    for typ in ('f4','f2'):
        r=overlap(np.vstack([a.q[keep],Q]).astype(typ).astype('f8'))
        assert not r['pairs_gt_1e_minus_9'],r
    rec=a.write(out/'edits',hide,T,Q,flat(T),sections=G,eps=1.e-8)
    mat=tiles.save(out/'edits')
    savej(out/'records'/H/'cornice.json',dict(rear_cornice_y_m=-18.246,covered=hide,coverage=counts,added=added,atlas=mat,export=rec))
    print(H,'recover',rec['after'],flush=True)
if __name__=='__main__':build(*map(P,sys.argv[1:3]))
