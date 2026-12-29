"""Seat stone landings at the correctly rounded course in the same archive, retaining existing charts."""
from geo import *
from seat_attach import revise
def align(d,k,out):
    a=asset(d,k,2);cut=set();x=[];Q=[];owner=[]
    m=a.p.copy();t=a.tri
    # Face-down assembly bottoms only, contained in the grade slab.
    z=t[:,:,2];n=normal(t)
    inside=(z.max(1)<.00002)&(z.min(1)>-.00055)&(n[:,2]<-.999999)
    idx=np.where(inside)[0]
    lo,hi=bounds(t)
    assert abs(lo[2]+.05)<.0001
    floors=(z.max(1)<-.04996)&(n[:,2]<-.999)
    lo,hi=bounds(t[floors])
    assert ((t[inside,:,:2]>=lo[:2]-.00001)&(t[inside,:,:2]<=hi[:2]+.00001)).all()
    assert floors.sum()==2 and abs(np.cross(t[floors,1]-t[floors,0],t[floors,2]-t[floors,0])[:,2]).sum()*.5>=np.prod((hi-lo)[:2])-.003
    cut.update(map(int,idx))
    if k=='Columbia/PupinHall':
        assert len(idx)==8
        for base in (428,440,464,476):
            lower=a.groups[base];upper=a.groups[base+12]
            points=np.unique(a.t[upper])
            level=float(t[lower,:,2].max())
            low=float(m[points,2].min())
            assert .00039<level-low<.00041
            side=points[m[points,2]<low+.00002]
            assert len(side)==4
            m[side,2]=level
    elif k=='Columbia/KentHall':
        assert not cut
        # Side returns partly run over the main cornice. Stop the flat
        # strips at the edge, without shortening either vertical wall.
        for faces in ([50,51],[54,55]):
            q=t[faces].copy()
            assert (n[faces,2]>.999999).all()
            mask=abs(q[:,:,1]-10.99)<.00002
            assert mask.sum()==3 and np.max(abs(q[:,:,2]-4.4))<.00003
            mark=t[22:24,:,1].max()
            assert abs(mark-11.15)<.00002
            q[:,:,1][mask]=mark
            x.extend(q);Q.extend(a.q[faces]);owner.extend([faces[0]]*2);cut.update(faces)
    elif k=='Columbia/LewisohnHall':
        assert len(idx)==10
        for axis,h,H in [(1,-9.9996,-10.),(2,6.3996,6.4)]:
            sel=abs(m[:,axis]-h)<.00002
            assert sel.any()
            m[sel,axis]+=(H-h)
    elif k=='Columbia/PhilosophyHall':assert len(idx)==8
    else:raise ValueError(k)
    # Snap only plane coordinates that are flat to within export precision.
    z=m[:,2]
    z[abs(z)<.000012]=0.
    count=int(np.any(m!=a.p,axis=1).sum())
    revise(a,m)
    x=np.asarray(x);Q=np.asarray(Q)
    rec=a.write(out/'edits',sorted(cut),x,Q,flat(x)if len(x)else [],sections=owner)
    savej(out/'records'/k/'ledge.json',dict(bottoms=idx.tolist(),cut=sorted(cut),changed_points=count,added=len(x),export=rec))
if __name__=='__main__':
 for k in ('Kent','Lewisohn','Philosophy'):
    align(P(sys.argv[1]),'Columbia/'+k+'Hall',P(sys.argv[2]))
