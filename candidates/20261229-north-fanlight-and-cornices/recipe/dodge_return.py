"""Restore the north door fanlight between the actual 10.95 wall and 10.96 rear of the lintel."""
from geo import *
from surface import Asset
from seat_attach import revise
from vertex_move import relocate
K='Columbia/DodgeHall'
def slot(d,l,a,w,out):
    assert a.k==K and l<2
    lens=Asset(d/'staged',d/'cache',K,j(d/'index.json')[K]['base'],l,'_Win')
    def select(m,low,high):
        group(m)
        hits=[s for s in m.groups.values()if abs(np.r_[bounds(m.tri[s])]-np.r_[low,high]).max()<.00003]
        assert len(hits)==1,(low,high)
        return hits[0]
    ix=select(lens,[-17.5,10.86,3.25],[-15.5,10.86,4.6])
    assert len(ix)==13 and (normal(lens.tri[ix])[:,1]>.99999).all()
    p=lens.p.copy();p[np.unique(lens.t[ix]),1]=10.9555
    # Same portal, door and lintel. The 5.5 mm reveal keeps 4.5 mm to the underside return.
    select(a,[-18.4,10.96,3.65],[-14.6,11.56,3.95])
    screen=select(a,[-16.54,10.82,3.25],[-16.46,10.90,4.4])
    mid=Mesh(a.p,a.t)
    flag=np.c_[np.linspace(-17.04,-15.96,37),np.full(37,11.02),np.full(37,4.125)]
    f,h,b=mid.cast(flag,np.broadcast_to([0.,-1.,0.],flag.shape))
    assert (f>=0).all()and (mid.n[f,1]>.99999).all() and abs(h-.07).max()<.00001
    x=a.p.copy();ii=np.unique(a.t[screen]);r=a.p[ii]
    # Keep the crown. The bottom of the mullion rests on the top of the lintel.
    x[ii,1]=np.where(r[:,1]<10.85,10.9615,10.9955)
    x[ii,2]=np.where(r[:,2]<4.,3.95,r[:,2])
    revise(a,x)
    rec=relocate(lens,p,out/'edits')
    return Mesh(p,lens.t),dict(motion=rec,bar=int(screen[0]),rear_mm=5.5,lintel_mm=4.5,aperture_body_samples=len(f))
