"""Conserve the facade and re-use the middle stone surfaces on the far entrance."""
from lerner_sign import *
from seat_attach import revise
def polar(t,c,r,N,arc=False):
    z=t[:,:,2]
    v=t[:,:,:2]-np.array(c)
    assert np.max(abs(np.linalg.norm(v,axis=-1)-r))<.00005
    theta=np.arctan2(v[:,:,1],v[:,:,0])
    if arc:
        theta=np.arccos(np.clip(-v[:,:,0]/r,-1.,1.))
        s=np.rint(theta/np.pi*N).astype(int)
    else:
        s=np.rint(theta/(2*np.pi)*N).astype(int)%N
        boundary=(s.max(1)-s.min(1)==N-1)
        s[boundary]=np.where(s[boundary]==0,N,s[boundary])
    assert (np.ptp(s,axis=1)==1).all()
    return np.stack((s/N,(z-z.min())/np.ptp(z)),axis=-1)
def axisbasis(T,Q):
    x,y=tangent_basis(T,Q,flat(T))
    return np.stack([x[:,0],y[:,0],normal(T)],axis=1)
def wrap(ref,donors,r,c,N,arc,t,tiles,tag,dst=None):
    # Transfer each stone sample in the angular frame of its own source facet.
    T=ref.tri[donors];Q=ref.q[donors]
    src=polar(T,c,r,N,arc)
    if dst is None:dst=polar(t,c,r,12,arc)
    def sample_ring(u,v,M,w,h):
        p=np.c_[u,v]
        samples=np.array([bary(np.broadcast_to(x,(len(p),3,2)),p)for x in src])
        face=samples.min(2).argmax(0)
        b=samples[face,np.arange(len(p))]
        assert b.min()>-.00007
        b=np.clip(b,0.,1.);b/=b.sum(1,keepdims=True)
        uv=np.einsum('ij,ijk->ik',b,Q[face])
        R=axisbasis(T,Q)[face];C=axisbasis(T,src)[face]
        data={}
        for role in ROLES:
            val=sample(np.asarray(Image.open(texture(ref,role))),uv,role)
            if role=='Normal':
                n=(val[:,:3]-127.5)/127.5
                n[:,2]=abs(n[:,2])
                local=np.einsum('ij,ijk,ilk->il',n,R,C)
                local[:,2]=np.maximum(.25,local[:,2])
                val[:,:3]=127.5*(1.+local/np.linalg.norm(local,axis=1)[:,None])
            data[role]=encode(val)
        return data
    return tiles.add(tag,t,dst,[(84,156)]if arc else [(60,72)],sample_ring)
def disk(a,g,ref,donor,tiles):
    t=a.tri[a.groups[g]];lo,hi=bounds(t)
    c=(lo[:2]+hi[:2])/2.;r=.9
    assert np.max(abs(np.linalg.norm(t[:,:,:2]-c,axis=2)-r))<.00004
    # The base remains the exact exported 16-sided bearing. Only the top
    # uses 14 stations. Both rings contain all four cardinal stations.
    bottom=a.groups[g][normal(t)[:,2]<-.99999]
    assert len(bottom)==14
    u=a.tri[bottom].reshape(-1,3)
    from scipy.spatial import cKDTree
    a0=np.arange(17)/16.
    a1=np.r_[np.arange(4)/16.,.25+np.arange(3)/12.,.5+np.arange(3)/12.,.75+np.arange(5)/16.]
    def ring(z,steps):
        return np.c_[c+r*np.c_[np.cos(steps*2.*np.pi),np.sin(steps*2.*np.pi)],np.full(len(steps),z)]
    d,pos=cKDTree(u).query(ring(lo[2],a0))
    assert max(d)<.00004
    low=u[pos];high=ring(hi[2],a1);high[-1]=high[0]
    i=j=0;tri=[];params=[]
    while i<16 or j<14:
        if j==14 or i<16 and a0[i+1]+a0[i]<=a1[j+1]+a1[j]:
            tri.append([low[i],low[i+1],high[j]])
            params.append([[a0[i],0.],[a0[i+1],0.],[a1[j],1.]])
            i+=1
        else:
            tri.append([low[i],high[j+1],high[j]])
            params.append([[a0[i],0.],[a1[j+1],1.],[a1[j],1.]])
            j+=1
    side=np.array(tri)
    n=np.zeros_like(side);n[:,:,:2]=(side[:,:,:2]-c)/r
    n/=np.linalg.norm(n,axis=2,keepdims=True)
    ind=ref.groups[donor];z=normal(ref.tri[ind])[:,2]
    middle=ind[abs(z)<.001]
    assert len(middle)==32
    sideq=wrap(ref,middle,r,c,16,False,side,tiles,'pier-'+str(g),np.array(params))
    T=list(side);Q=list(sideq);N=list(n)
    tri=np.array([high[[0,i,i+1]] for i in range(1,13)])
    ids=ind[z>.99999];assert len(ids)==14
    u=slot(ref,tiles,'top-'+str(g),tri,uv_rect(tri[:,:,:2]),ids,uv_rect(ref.tri[ids,:,:2]),[(25,25)])
    T.extend(tri);Q.extend(u);N.extend(flat(tri))
    assert closed(np.vstack([T,a.tri[bottom]]))==84
    return T,Q,N
def hidden(a):
    # Five narrowly offset front bands terminate on the wall. The other
    # two faces are the embedded back of the small flanking covers.
    from visibility_street import Wgrid
    ids=np.r_[368:370,376:378,384:386,392:394,400:402,460:462,472:474]
    cover=Mesh(a.p,a.t[:56])
    p=(Wgrid(57)@a.tri[ids]).reshape(-1,3)
    n=np.repeat(normal(a.tri[ids]),len(Wgrid(57)),axis=0)
    f,h,_=cover.cast(p-.005*n,n)
    assert (f>=0).all()and (cover.n[f]*n).sum(1).max()<-.999
    assert h.min()>.00197 and h.max()<.00502
    return ids
def floor(a):
    # Shorten only the bottom triangles in the two overlaps at the original crossing station.
    ids=np.array([10,17,22,38,43,49])
    p=a.tri[ids].copy()
    assert np.max(abs(p[:,:,2]))<.00004
    for y,base in [(13.1,13.3),(-11.4,-11.6)]:
        loc=np.abs(p[:,:,1]-y)<.00004
        p[:,:,1][loc]=a.tri[4,:,1][np.argmin(abs(a.tri[4,:,1]-base))]
        p[:,:,2][loc]=a.tri[4,:,2][np.argmin(abs(a.tri[4,:,1]-base))]
    assert np.max(normal(p)[:,2])<-.99999
    # Keep the three stations on the east upright collinear instead of overlapping by a few square mm.
    q=a.p.copy()
    delta=np.array([31.8,13.3,34.6])
    v=np.linalg.norm(q-delta,axis=1)<.00005
    assert 1<=v.sum()<32
    q[v,1]=a.tri[2,2,1]
    revise(a,q)
    return ids,p
def build(d,out):
    a=asset(d,K,2);ref=asset(d,K,1)
    arc,plate,letters=slab(a);oldarc,oldplate,_=slab(ref)
    ids,base=floor(a)
    suppressed=hidden(a)
    piers=np.r_[a.groups[66],a.groups[126]]
    cut=np.r_[piers[normal(a.tri[piers])[:,2]>-.99999],ids,arc,suppressed]
    kept=~np.isin(np.arange(len(a.t)),cut)
    tiles=Spare(a,a.q[kept],1024,5)
    T=list(base);Q=list(a.q[ids]);N=list(flat(base));G=list(ids)
    front=a.tri[arc,::-1]
    fq=wrap(ref,oldarc,2.,[26.,-33.7],12,True,front,tiles,'projection')
    lids,capq=caps(ref,a,arc,tiles)
    T.extend(front);T.extend(lids);Q.extend(fq);Q.extend(capq)
    N.extend(-a.n[arc,::-1]);N.extend(flat(lids))
    G.extend([1]*len(front)+[2]*len(lids))
    for g,donor in [(66,495),(126,497)]:
        t,q,n=disk(a,g,ref,donor,tiles)
        T.extend(t);Q.extend(q);N.extend(n);G.extend([g]*len(t))
    t=np.array(T);q=np.array(Q);n=np.array(N)
    print("ring",len(t)+sum(kept),np.min((flat(t)*n).sum(2)),np.where((flat(t)*n).sum(2).min(1)<.961)[0],flush=True)
    assert len(t)+sum(kept)==500 and np.min((flat(t)*n).sum(2))>.961
    u=np.vstack([a.q[kept],q])
    for dtype in ['f2','f4']:
        result=overlap(u.astype(dtype).astype('f8'))
        assert not result['pairs_gt_1e_minus_9'],result
    info=a.write(out/'edits',list(cut),t,q,n,sections=G,eps=1.e-8)
    data=tiles.save(out/'edits')
    savej(out/'records'/K/'far.json',dict(piers=[16,14],covered=suppressed.tolist(),largest_edge_sagitta_m=[.9*(1.-np.cos(np.pi/i))for i in [16,12]],
        covers=rounded(lids),base=rounded(base),atlas=data,export=info))
    print(info['after'],info['delta_bytes'],flush=True)
if __name__=='__main__':build(*map(P,sys.argv[1:3]))
