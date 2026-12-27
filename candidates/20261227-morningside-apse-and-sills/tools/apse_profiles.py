import numpy as np
def radial(P,C,T):
    # Polar samples from inside the plan. C lies on the back chord.
    q=P-C
    da=np.arctan2(q[:,1],q[:,0])
    a=np.searchsorted(da,T).clip(1,len(q)-1)
    e=P[a]-P[a-1];u=np.stack([np.cos(T),np.sin(T)],axis=1)
    N=np.stack([e[:,1],-e[:,0]],axis=1)
    return (N*q[a]).sum(1)/(N*u).sum(1)
