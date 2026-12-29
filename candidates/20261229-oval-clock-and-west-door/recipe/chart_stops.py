"""Keep UV interpolation monotone after FP16 packing, without crossing any old chart boundary."""
import numpy as np
def fix_axis(x,lo,hi,radius=1):
    # Isotone choices of the nearest representable half interval. Only
    # interior breaks of a rectilinear chart may move, by at most one ULP.
    # Fold purely numerical jitter of an affine axis aligned chart.
    uniq,ids=np.unique(x,return_inverse=True)
    bins=np.cumsum(np.r_[0,np.diff(uniq)>1.5e-7])
    levels=np.arange(bins[-1]+1);iv=bins[ids.reshape(x.shape)]
    raw=np.array([np.mean(x[iv==i])for i in range(len(levels))])
    if len(raw)<2 or np.min(np.diff(raw))<2.e-7:return
    target=raw.astype('f4').astype('f2').view('u2').astype('i8')
    if np.all(np.diff(target)>0):return x.copy()
    if raw.min()<=0. or raw.max()>1.:return
    opts=target[:,None]+np.arange(-radius,radius+1)
    def half(T):return T.astype('u2').view('f2').astype('f8')
    lower=.5*(half(opts)+half(opts-1))
    upper=.5*(half(opts)+half(opts+1))
    small=np.nextafter(lower.astype('f4'),np.float32(np.inf)).astype('f8')
    large=np.nextafter(upper.astype('f4'),np.float32(-np.inf)).astype('f8')
    p=np.clip(raw[:,None],small,large)
    cost=np.square((p-raw[:,None])*1.e5)
    cost[(p<lo-1.e-7)|(p>hi+1.e-7)]=np.inf
    cost[((abs(raw-lo)<2.e-7)|(abs(raw-hi)<2.e-7))[:,None]&(opts!=target[:,None])]=np.inf
    paths=[]
    for i in range(1,len(raw)):
        z=np.where(opts[i-1,:,None]<opts[i,None,:],cost[i-1,:,None],np.inf)
        cost[i]+=z.min(axis=0);paths.append(z.argmin(axis=0))
    if not np.isfinite(cost[-1].min()):return
    order=[cost[-1].argmin()]
    for path in paths[::-1]:order.append(path[order[-1]])
    best=p[np.arange(len(raw)),order[::-1]]
    assert np.all(np.diff(best.astype('f4').astype('f2').astype('f8'))>0.)
    return best[iv]
def improve(U,q,radius=1):
    adj=U.copy()
    for i in range(2):
        vals=q[:,:,i]
        if np.min(vals)<0 or np.max(vals)>1.:return
        x=fix_axis(U[:,:,i],np.min(vals),np.max(vals),radius)
        if x is not None:adj[:,:,i]=x
    if np.max(abs(U-adj))>.0004883:return
    return adj
