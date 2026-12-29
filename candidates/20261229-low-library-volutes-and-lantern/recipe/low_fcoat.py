"""Retain the radial splits above the inner corners of the Low Library wings."""
from low_far import *
def coat(d,end=0.,ci=.10,swing=0.,adjust=False,drum=15.5):
    c=asset(d,K,2);g=group(c)
    t,g=survey(d,.10,.6,0.,23.7,drum)
    take=g!=1000
    raw=c.tri
    t=t[take];g=g[take]
    # Locally match the peg of the attic and the entablature.
    t[np.isin(g,[351,361,341,318])]=t[np.isin(g,[351,361,341,318])].round(4)
    m=(g==0)
    x=t[m];a,w,corner=crest()
    bevel=corner[:,None]*w*ci
    ext_axis=np.array([1,1,-1,0,0,-1,1,1,-1,0,0,-1])
    for i in np.flatnonzero(~corner):
        b=ext_axis[i];bevel[i,b]=w[i,b]*end;bevel[i,1-b]=w[i,1-b]*swing
    sel=x[:,:,2]>23.65
    i,k=cKDTree(a).query(x[sel,:2])
    x[sel,:2]=a[k]+bevel[k];x[sel,2]=23.95
    t[m]=x
    roof=raw[(group(c)==0)&(raw[:,:,2].min(1)>22.7)].round(4)
    high=roof[:,:,2]>23.9
    dd,k=cKDTree(a).query(roof[high,:2]);assert max(dd)<.001
    roof[high,:2]=a[k]+bevel[k]
    if adjust:
        # Fit inner edges of the low ring to the supporting shoulders.
        for j0 in (0,1):
            v=roof[:,:,j0]
            for f,b in ([(14.3,14.18),(-14.4,-14.32),(16.4,16.29),(-16.3,-16.21),(17.1,17.17),(-17.1,-17.19)]if j0==0 else [(-6.1,-6.18),(24.1,24.19),(23.4,23.25),(-5.3,-5.22)]):
                v[(~high)&(abs(v-f)<.0001)]=b
    return np.vstack([t,roof]),np.r_[g,np.repeat(1000,len(roof))]
