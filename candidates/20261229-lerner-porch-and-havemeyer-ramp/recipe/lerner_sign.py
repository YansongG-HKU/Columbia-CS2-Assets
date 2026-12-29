"""Refit existing lettering to the unobstructed stone. Close the measured entrance half-cylinder."""
from return_map import *
from precision import overlap
from scipy.spatial import cKDTree
from surface import topology
from planeaudit import test
from reveal_study import loose
K='Columbia/LernerHall'
def slab(a):
    arc=a.groups[[1150,499,186][a.level]]
    plate=np.flatnonzero(np.max(abs(a.tri[:,:,1]+35.40),axis=1)<.00006)
    letters=np.flatnonzero(np.max(abs(a.tri[:,:,1]+35.43),axis=1)<.00006)
    assert len(arc)==24 and len(plate)==2 and len(letters)==(0 if a.level==2 else 180)
    return arc,plate,letters
def closed(t,eps=.00003):
    v=t.reshape(-1,3);idx=cKDTree(v).query_ball_point(v,eps)
    i=np.array([min(s)for s in idx]).reshape(-1,3)
    e=Counter(zip(i.ravel(),np.roll(i,-1,axis=1).ravel()))
    assert len(e)==len(t)*3 and all(c==1 and e[j,i]==1 for (i,j),c in e.items())
    return len(e)//2
def arc_lids(a,arc):
    # Close on the section chord. No extension to the building and no invented setback.
    u=a.tri[arc].reshape(-1,3);x=np.linspace(-np.pi,0.,13)
    lo,hi=bounds(u)
    r=np.c_[26.+2.*np.cos(x),-33.7+2.*np.sin(x)]
    def snap(z):
        h,i=cKDTree(u).query(np.c_[r,np.full(13,z)])
        assert h.max()<.00006
        return u[i]
    low,high=snap(lo[2]),snap(hi[2])
    assert abs(lo[2]-3.6)<.00006 and abs(hi[2]-18.2)<.00006
    top=np.array([high[[0,i,i+1]]for i in range(1,12)])
    bottom=np.array([low[[0,i+1,i]]for i in range(1,12)])
    rear=np.array([[low[0],high[0],high[-1]],[high[-1],low[-1],low[0]]])
    assert normal(top)[:,2].min()>.99999 and normal(bottom)[:,2].max()<-.99999 and normal(rear)[:,1].min()>.99999
    front=a.tri[arc,::-1]
    assert closed(np.vstack((front,rear,top,bottom)))==72
    return rear,top,bottom
def caps(ref,a,arc,tiles):
    shapes=arc_lids(a,arc)
    deck=ref.groups[615]
    n=normal(ref.tri[deck])
    T=[];Q=[]
    for t,axis,direction,tag,wh in zip(shapes,[1,2,2],[1,1,-1],['diameter','crown','base'],[[(24,40)],[(40,20)],[(40,20)]]):
        ids=deck[n[:,axis]*direction>.99999]
        assert len(ids)==2
        coord=[0,2]if axis==1 else [0,1]
        q=slot(ref,tiles,tag,t,uv_rect(t[:,:,coord]),ids,uv_rect(ref.tri[ids][:,:,coord]),wh)
        T.extend(t);Q.extend(q)
    return np.array(T),np.array(Q)
def reshape(a,F):
    text=a.tri[F].copy()
    lo,hi=bounds(text)
    assert np.max(abs(text[:,:,1]+35.43))<.00006
    text[:,:,[0,2]]=(text[:,:,[0,2]]-((hi+lo)/2.)[[0,2]])*.56+[23.14,4.05]
    text[:,:,1]=-35.43
    u=text.reshape(-1,3);v,idx=np.unique(np.round(u,5),axis=0,return_inverse=True)
    assert len(v)==200
    loop=idx.reshape(-1,3)
    e=Counter(zip(loop.ravel(),np.roll(loop,-1,axis=1).ravel()))
    assert max(e.values())==1
    # Use the actual two planes as limits of the relief. Back edge seats against stone.
    orig=np.array([u[np.where(idx.ravel()==i)[0][0]]for i in range(len(v))])
    x=[]
    for i,j in e:
        if (j,i) in e:continue
        A,B=orig[i],orig[j]
        C,D=A.copy(),B.copy();C[1]=D[1]=-35.40
        x.extend([[B,A,C],[C,D,B]])
    sides=np.array(x)
    assert len(sides)==400
    return text,sides
def glyphs(ref,F,text,sides,tiles):
    # Separate the former stacked tint islands into the actual non-overlapping word outline.
    p=uv_rect(text[:,:,[0,2]])
    front=slot(ref,tiles,'inscription',text,p,F,p,[(324,30)])
    for tp in ['f2','f4']:
        assert not overlap(front.astype(tp).astype('f8'))['pairs_gt_1e_minus_9']
    # The 200 short edges have their own cells. Reuse the material of the original extruded sign.
    pos=np.arange(len(sides)//2)
    origin=np.stack([pos%20,pos//20],axis=1)*4
    cell=(origin[:,None,:]+np.array([[1.,1.],[3.,1.],[3.,3.],[3.,3.],[1.,3.],[1.,1.]])).reshape(-1,3,2)/[80,40]
    def paint(u,v,M,w,h):
        assert (w,h)==(80,40)
        # The source letters are one tint with no side bump. Use the same encoded surface
        # colour and opacity, but a neutral tangent normal on the new, perpendicular returns.
        base=material(ref,F,np.full((len(F),3),1./3.),np.stack(([1,0,0],[0,0,1],[0,-1,0])))
        colors={}
        for role,c in base.items():
            val=np.rint(np.median(c,axis=0)).astype('u1')
            if role=='Normal':val[:3]=[128,128,255]
            colors[role]=np.tile(val,(len(u),1))
        return colors
    rim=tiles.add('edge-relief',sides,cell,[(80,40)],paint)
    return front,rim
def clean(a,plate):
    x=a.tri[plate][:,:,[0,2]]
    uv=a.q[plate].reshape(-1,2)
    A=np.c_[x.reshape(-1,2),np.ones(6)]
    R=np.linalg.lstsq(A,uv,rcond=None)[0]
    assert abs(A@R-uv).max()<.0000005
    # Stay inside the measured clear portion on the left. No sampling of the baked letter shadows.
    A[:,0]=21.63+(A[:,0]-21.5)*(1.75/8.3)
    assert 21.629<min(A[:,0])<21.631 and 23.379<max(A[:,0])<23.381
    return (A@R).reshape(-1,3,2)
def close(d,out):
    ref=asset(d,K,1);near=asset(d,K,0)
    tiles=Spare(ref,np.vstack([ref.q,near.q]),2048,5)
    arc,plate,F=slab(ref)
    text,sides=reshape(ref,F)
    Q,R=glyphs(ref,F,text,sides,tiles)
    lids,capq=caps(ref,ref,arc,tiles)
    for a in (near,ref):
        ring,face,letters=slab(a)
        A,B=reshape(a,letters)
        assert np.max(abs(A-text))<.00005 and np.max(abs(B-sides))<.00005
        own=np.vstack(arc_lids(a,ring))
        assert abs(own-lids).max()<.00006
        remove=np.r_[ring,face,letters]
        p=np.vstack([a.tri[ring,::-1],own,a.tri[face],A,B])
        q=np.vstack([a.q[ring,::-1],capq,clean(a,face),Q,R])
        n=np.vstack([-a.n[ring,::-1],flat(own),a.n[face],flat(A),flat(B)])
        assert not unsafe(q).any() and np.min(np.sum(n*flat(p),2))>.985
        sec=np.repeat([1,2,3,4,5],[len(ring),len(own),len(face),len(A),len(B)])
        op=a.write(out/'edits',remove,p,q,n,sections=sec,eps=1.e-7)
        savej(out/'records'/K/('porch-'+str(a.level)+'.json'),dict(arc=ring.tolist(),old_sign=desc(a.tri[letters]),
              new_sign=desc(A),relief_m=.03,closure=rounded(own),export=op))
        print(a.level,len(remove),len(p),op['after'],flush=True)
    savej(out/'records'/K/'entrance-charts.json',tiles.save(out/'edits'))
if __name__=='__main__':close(*map(P,sys.argv[1:3]))
