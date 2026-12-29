"""Extract the library's existing rectilinear members and check all contributing faces."""
from low_parts import *
from planeaudit import test
def blocks(a):
    t=a.tri
    ok=np.max(abs(normal(t)),1)>.9999999
    groupid=group(a)
    other=np.unique(groupid[~ok])
    aligned=~np.isin(groupid,other)
    for k,s in a.groups.items():
        if aligned[k]and np.ptp(t[s].reshape(-1,3),axis=0).min()<.00003:aligned[s]=False
    return aligned
