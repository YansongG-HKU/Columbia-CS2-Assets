"""Restore image-bearing ornaments against their own extant stone or paired nearer mesh."""
from low_rejoin import *
from low_parts import cover
from scipy.spatial import cKDTree
def base(a):
    t,q,o,src,meta=only_overlap(a,True,1)
    return np.vstack([t,a.tri[src]]),np.vstack([q,a.q[src]]),np.vstack([flat(t),a.n[src]]),np.r_[o,group(a)[src]],meta
def returns(t,q,n,g,a):
    l=a.level
    pos=(16879,8910)[l]
    drop=[];entry=[]
    for k in range(pos,pos+96,12):
        I=part(g,k);J=part(g,k+6)
        top=I[normal(t[I])[:,2]>.999999]
        larger=J[normal(t[J])[:,2]>.999999]
        assert len(top)==len(larger)==2 and abs(t[top,0,2].mean()-t[larger,0,2].mean())<.00001
        poly=sh.union_all(sh.polygons(t[larger,:,:2]))
        assert poly.buffer(.00001).covers(sh.union_all(sh.polygons(t[top,:,:2])))
        drop.extend(top)
    # The rear of each keystone lies exactly at the plane of the drum.
    for j0 in range(4):
        k=(16975,9006)[l]+(203,191)[l]*j0
        v=np.array([[1.,0.,0.],[0.,1.,0.],[-1.,0.,0.],[0.,-1.,0.]])[j0]
        I=part(g,k+107)
        ix=I[(normal(t[I])@v)<-.99999]
        assert len(ix)==2,(k,len(ix))
        D=part(g,(16805,8836)[l])
        wall=t[D]
        idx=((normal(wall)@v)>.99999)&(abs((wall.mean(1)-[0.,9.,0.])@v-15.5)<.00002)
        r=wall[idx]
        assert np.max(abs((r-[0.,9.,0.])@v-15.5))<.00002
        xy=np.c_[np.roll(v,1) if j0%2==0 else np.roll(v,-1),[0.,0.,1.]]
        assert sh.union_all(sh.polygons(r@xy)).buffer(.00002).covers(sh.union_all(sh.polygons(t[ix]@xy)))
        drop.extend(ix)
        # Retain the existing contact at the spring line using the rectilinear sill's station.
        ind=(g==k)&(abs(t[:,:,2]-24.10)<.0001).any(1)
        e=t[ind].copy();e[:,:,2][abs(e[:,:,2]-24.10)<.0001]=24.10;t[ind]=e
    if not l:
        # Restore an independent central mullion front on each diagonal return.
        for k in range(17148,17148+203*4,203):
            I=part(g,k);assert len(I)==12
            c=t[I].mean((0,1));v=c-[0.,9.,c[2]]
            v/=np.linalg.norm(v)
            y=t[I]-c
            assert np.max(abs(y@v))<.04001
            t[I]+=np.sign(y@v)[:,:,None]*v*.002
            entry.append(k)
    keep=~np.isin(np.arange(len(t)),drop)
    return t[keep],q[keep],n[keep],g[keep],dict(removed=len(drop),half_depth_added_m=.002,diagonal_bars=entry)
def assemble(a,pair):
    l=a.level;t,q,n,g,info=base(a)
    t,q,n,g,info['cap_returns']=returns(t,q,n,g,a)
    drop,T,Q,N,G,info['lantern']=lantern(a)
    free=np.flatnonzero((normal(t)[:,1]<-.9999)&((np.max(abs(t[:,:,1]+20.17),1)<.00001)|(np.max(abs(t[:,:,1]+19.98),1)<.00001)))
    remove=list(np.unique(group(a)[drop]))
    bits=[]
    if l==1:
        aa,bb,info['capital']=matching(pair,a)
        remove.extend(np.unique(group(a)[bb]))
        bits.append((pair.tri[aa],pair.q[aa],pair.n[aa],-1-group(pair)[aa]))
        # Only five panels exist in the middle model. Reuse the projecting plaque of the top inscription.
        plate=pair.groups[16076];x=pair.tri[plate].round(4)
        use=normal(x)[:,1]<.9999
        bits.append((x[use],pair.q[plate][use],flat(x[use]),np.full(sum(use),-16077)))
    else:assert len(free)==1095
    keep=~np.isin(g,remove)&~np.isin(np.arange(len(t)),free)
    bits.extend([(t[keep],q[keep],n[keep],g[keep]),(T,Q,N,G)])
    x,u,v=[np.vstack(s)for s in list(zip(*bits))[:3]];G=np.concatenate([r[3]for r in bits])
    ids,letter,uq,info['inscription']=backed_letters(pair,x)
    x=np.vstack([x,pair.tri[ids],letter])
    u=np.vstack([u,pair.q[ids]])
    v=np.vstack([v,pair.n[ids],flat(letter)])
    G=np.r_[G,np.repeat(-888881,len(ids)),np.repeat(-888882,len(letter))]
    return x,u,v,G,uq,info
