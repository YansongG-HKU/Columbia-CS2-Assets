"""Discard complete opaque rectangles only when a solid box fills the entire outboard prism."""
from geo import *
import shapely as sh
def solids(a,tolerance=1.e-7):
    small=[(key,t)for key,t in a.groups.items()if len(t)==12]
    if not small:return []
    ids=np.stack([v for key,v in small])
    T=a.tri[ids]
    lo=T.min((1,2));hi=T.max((1,2))
    N=normal(T.reshape(-1,3,3)).reshape(len(T),12,3)
    # Exact eight corner grid, paired opposing faces, matching orientation and area.
    mask=np.all(np.minimum(abs(T-lo[:,None,None]),abs(T-hi[:,None,None]))<tolerance,axis=(1,2,3))
    mask&=np.min(hi-lo,axis=1)>.0005
    mask&=np.all((np.abs(np.rint(N)).sum(1)==4),axis=1)
    mask&=np.all(np.rint(N).sum(1)==0,axis=1)
    D=T.mean(2)-.5*(lo+hi)[:,None]
    mask&=np.min(np.sum(D*N,axis=2),axis=1)>.0001
    key=((T>lo[:,None,None]+.0001)@np.array([1,2,4])).astype('i4')
    ed=np.stack([key,np.roll(key,1,axis=2)],axis=-1)
    pairs=8*ed[:,:,:,0]+ed[:,:,:,1]
    rev=8*ed[:,:,:,1]+ed[:,:,:,0]
    mask&=np.all(np.sort(pairs.reshape(len(T),-1))==np.sort(rev.reshape(len(T),-1)),axis=1)
    return np.c_[lo[mask],hi[mask]]
def hide(a,src,panes):
    data=solids(a)
    if not len(data):return set()
    cut=set()
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3
        boxes=sh.box(*data[:,[u,v,u+3,v+3]].T)
        tree=sh.STRtree(boxes)
        flat=[(key,d) for key,rows in panes.items()if key[0]==ax for d in rows]
        if not flat:continue
        rect=sh.box(*(np.array([d[-1]for key,d in flat])*.0001).T)
        ii,jj=tree.query(rect)
        idx=np.array([d[1][0]for key,d in flat],int)
        sign=np.array([key[1]for key,d in flat])
        value=a.tri[idx,0,ax]
        # Require at least 0.1 mm behind an outboard face. An exactly
        # flush butt joint (opposed faces) may be removed as a pair.
        mask=(data[jj,ax]<=value[ii]+1e-7)&(data[jj,ax+3]>=value[ii]-1e-7)
        mask&=np.where(sign[ii]>0,data[jj,ax+3]-value[ii],value[ii]-data[jj,ax])>.0001
        ii=ii[mask];jj=jj[mask]
        if not len(ii):continue
        real=a.tri[idx][:,:,[u,v]]
        lo=real.min(1);hi=real.max(1)
        winner=(lo[ii]>=data[jj][:,[u,v]]-1.e-7).all(1)&(hi[ii]<=data[jj][:,[u+3,v+3]]+1.e-7).all(1)
        for row in np.unique(ii[winner]):
            cut.update(flat[row][1][1])
    assert not cut&src
    return cut
