"""Repair the ten capitals, lantern and inscribed friezes using only their existing neighbours."""
from low_trim import *
from low_parts import tags,bounds,desc,readmesh,Wgrid
from geo import j,savej
from low_windows import layer,windows
from scipy.spatial import cKDTree
from precision import overlap
def part(g,k):
    return np.flatnonzero(g==k)
def capital(a):
    # Find each of the two scrolls on each abacus by its station, independently of face ordering.
    seq=[]
    for k,s in sorted(a.groups.items()):
        t=a.tri[s];lo,hi=bounds(t)
        if lo[2]>16.09 and hi[2]<16.78 and lo[1]<-18.7 and hi[1]<-18.69 and (abs(normal(t)).max(1)<.999999).any():
            seq.extend(s)
    return np.sort(seq)
def matching(a,b):
    aa,bb=map(capital,(a,b));G,H=map(group,(a,b))
    assert len(aa)==6800 and len(bb)==860,(len(aa),len(bb))
    x=a.tri[aa];u=b.tri[bb]
    old=cKDTree(x.reshape(-1,3))
    distances,_=old.query(u.reshape(-1,3))
    assert max(distances)<.00003
    # Compare source stations per column, not just the block bounds.
    stations=[]
    for cx in np.arange(-15.75,16.,3.5):
        ix=aa[abs(x.mean(1)[:,0]-cx)<1.26]
        iy=bb[abs(u.mean(1)[:,0]-cx)<1.26]
        assert len(ix)==680 and len(iy)==86
        for k in set(G[ix]):
            t=a.tri[a.groups[k]]
            assert not any(topology(t.reshape(-1,3),np.arange(t.size//3).reshape(-1,3),.00001).values())
        stations.append(dict(axis_x=float(cx),complete_groups=len(set(G[ix])),fragment_groups=len(set(H[iy]))))
    return aa,bb,dict(stations=stations,missing_primitives=len(aa)-len(bb),max_matching_distance_m=float(max(distances)))
def backed_letters(a,t):
    n=normal(a.tri)
    labels=tags(a.tri,(.001,))[0]
    on=np.unique(labels[a.tri[:,:,2].min(1)<.01])
    ix=np.flatnonzero(~np.isin(labels,on))
    x=a.tri[ix]
    assert len(ix)==1095 and (n[ix,1]<-.99999).all()
    # The model has two lines, 20 mm and 5 mm in front of different stone faces.
    base=np.where(x[:,:,1]<-20.,-20.15,-19.975)
    z=base-x[:,:,1]
    assert np.all(np.minimum(abs(z-.02),abs(z-.005))<.00001)
    m=soup(t)
    p=(Wgrid(8)@x).reshape(-1,3)
    direction=np.broadcast_to([0.,1.,0.],p.shape)
    f,h,_=m.cast(p,direction)
    err=np.max(abs((p[:,1]+h)-np.where(p[:,1]<-20.,-20.15,-19.975)))
    assert (f>=0).all()and err<.00001 and (m.n[f,1]<-.9999).all(),(int(sum(f<0)),err,float(m.n[f,1].max()),Counter(np.round(h,5).tolist()).most_common(5))
    # Use the directed edge of the front plane to return each exterior and counter edge.
    lut=np.unique(x.reshape(-1,3),axis=0,return_inverse=True)[1].reshape(-1,3)
    edges=np.stack([lut,np.roll(lut,-1,axis=1)],2).reshape(-1,2)
    pairs,ids,count=np.unique(np.sort(edges,axis=1),axis=0,return_index=True,return_counts=True)
    assert count.max()==2
    ii=ids[count==1];i,j=ii//3,ii%3
    L=x[i,j];R=x[i,(j+1)%3]
    l=L.copy();r=R.copy();l[:,1]=r[:,1]=base[i,j]
    ys=np.stack([R,L,l,r],axis=1)[:,[[0,1,2],[0,2,3]]].reshape(-1,3,3)
    old=a.q[ix]
    uq=(old[i,j]+old[i,(j+1)%3])*.5
    assert np.all(np.linalg.norm(L-R,axis=1)>.000001)
    return ix,ys,uq,dict(old_faces=len(ix),plate_count=len(set(labels[ix])),returns=len(ys),rays=len(p),max_backing_error_m=float(err),depths_mm=[5,20])
def lantern(a):
    # Complete the drum using existing lower and upper stations, with the opposite facet as material donor.
    k=(19509,11492)[a.level]
    s=a.groups[k];t=a.tri[s];u=a.q[s]
    n=normal(t);c=np.array([0.,9.,0.])
    pairs=defaultdict(list)
    def sector(x,N,center):
        z=x[:,:2]-center[:2]
        return (np.rint(np.arctan2(z[:,1],z[:,0])*N/(2*np.pi)).astype(int)%N).tolist()
    for j0 in np.flatnonzero(abs(n[:,2])<.1):
        i,h=sorted(set(sector(t[j0],16,c)))
        if h-i>1:i,h=h,i
        assert (i+1)%16==h
        pairs[i].append(j0)
    missing=[s0 for s0 in range(16)if len(pairs[s0])<2]
    assert len(missing)==3 and all(len(pairs[p])==0 for p in missing),[(p,len(pairs[p]))for p in missing]
    q=[];x=[];nn=[];g=[];drop=[];tree=cKDTree(t.reshape(-1,3))
    for j0 in missing:
        donors=np.array(pairs[(j0+8)%16])
        p0=t[donors]*[-1.,-1.,1.]+[0.,18.,0.]
        dist,ind=tree.query(p0)
        assert np.max(dist)<.00003
        y=t.reshape(-1,3)[ind]
        x.append(y);q.append(u[donors]);nn.append(a.n[s[donors]]*[-1.,-1.,1.]);g.extend([k]*2)
    shaft=np.vstack([t]+x)
    assert not any(topology(shaft.reshape(-1,3),np.arange(shaft.size//3).reshape(-1,3),.00001).values())
    # One damaged lantern support retains the complete octagonal lower ring.
    d=k-8;ref=k+5
    orig=a.tri[a.groups[d]];copy=a.tri[a.groups[ref]]
    center=lambda x:np.mean(np.array(bounds(x)),axis=0)
    delta=center(orig)-center(copy);new=copy+delta
    dev,ix=cKDTree(new.reshape(-1,3)).query(orig.reshape(-1,3))
    assert len(new)==28 and len(orig)==18 and np.max(dev)<.00003
    # Reuse the exact surviving 15 stations. The sole missing upper station is directly above the lower.
    s0=orig.reshape(-1,3);D,H=cKDTree(s0).query(new)
    assert len(np.unique(new[D>.0001],axis=0))==1
    new[D<.0001]=s0[H[D<.0001]]
    up=new[D>.0001]
    station=np.argmin(np.linalg.norm(s0[:,:2]-up[0,:2],axis=1))
    new[D>.0001]=np.r_[s0[station,:2],s0[:,2].max()]
    assert not any(topology(new.reshape(-1,3),np.arange(new.size//3).reshape(-1,3),.00001).values())
    x.append(new);q.append(a.q[a.groups[ref]]);nn.append(a.n[a.groups[ref]]);g.extend([d]*28)
    note=dict(missing_sectors=missing,post_donor_group=ref,post_group=d,matched_post_m=float(max(dev)),post_retained_stations=15,post_missing_stations=1)
    return a.groups[d],np.vstack(x),np.vstack(q),np.vstack(nn),np.array(g),note
