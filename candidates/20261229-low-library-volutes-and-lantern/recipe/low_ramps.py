"""Fit straight distant ramps to midpoints of measured steps, retaining both landing elevations."""
from low_far import np,normal
def ramps(t,g):
    t=t.copy()
    lo=g==274;t[lo]=t[lo].round(4)
    x,y,z=t.transpose(2,0,1)
    def station(v):return abs(y-v)<.0001
    # Match the centre of each of sixteen .15 m steps. The front apron is 30 mm above ground.
    y[lo[:,None]&station(-38.)&(z<.04)]=-38.-(.15/2-.03)*.375/.15
    y[lo[:,None]&station(-32.)&(z<2.41)]=-32.-.375/2.
    # The left rear end originally reaches behind the portico. Trim to its exposed strip only.
    cheek=g==318
    at=(cheek&(normal(t)[:,1]>.99))[:,None]&(x<-14.)&(z<2.41)
    assert at.sum()==1
    z[at]=6.06
    # Mirror the existing left outer wall across the central axis (two triangles per side).
    side=cheek&(abs(normal(t)[:,0])>.99)&(abs(abs(x)-14.4)<.0001).all(1)
    a=np.flatnonzero(side&(x[:,0]<0));b=np.flatnonzero(side&(x[:,0]>0))
    assert len(a)==2 and len(b)==3
    t[b[:2]]=t[a,::-1]*[-1.,1.,1.]
    # First and last centres of the 22-step flight. Respect the original 6.06 m deck.
    toe=-28.1-.357/2.
    rear=toe+.357*(6.06-2.40)/.1664
    y[cheek[:,None]&station(-28.1)&(z<2.41)]=toe
    y[cheek[:,None]&station(-20.25)&(abs(x)<13.11)&(z<6.1)]=rear
    # Land the incline inside the cheeks without advancing the stone deck on either side.
    p=np.array([[-13.1,rear,6.06],[13.1,rear,6.06],[14.4,-20.25,6.06],[-14.4,-20.25,6.06]])
    t[b[2]]=p[[0,1,2]]
    # Close the 10 mm slit behind the portico, seating its rear 5 mm inside the wall.
    y[np.isin(g,[341,351,361])[:,None]&station(-16.01)]=-15.995
    return np.vstack([t,p[None,[2,3,0]]]),np.r_[g,318]
