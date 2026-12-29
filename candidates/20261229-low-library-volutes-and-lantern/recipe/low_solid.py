"""Match rectangular source patches before reconstructing the boundary. Each bounding box names one station."""
from low_blocks import *
from collections import defaultdict
def units(a):
    b=blocks(a);loc=np.flatnonzero(b)
    R=np.rint(a.tri[loc]*1e4).astype('i4')
    n=normal(a.tri[loc]).round().astype('i4')
    D=defaultdict(list)
    for i,r,lo,hi,t in zip(loc,R,R.min(1),R.max(1),n):
        D[tuple(np.r_[lo,hi,t])].append(i)
    return D,R,n,loc
