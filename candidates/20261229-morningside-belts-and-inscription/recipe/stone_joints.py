"""Covered horizontal interfaces on hall plinths, belt courses and cornices."""
from frames_rebate import *
from datum_surface import capture
from plane_clip import sign_ok
import shapely as sh
A='Penn/CollegeHall'
B='Columbia/EarlHall'
C='Columbia/FurnaldHall'
D='Columbia/HamiltonHall'
E='Columbia/StPaulsChapel'
def seats(m,l):
    t=m.tri;n=normal(t)
    # Keep the outer footprint intact. Subtract only underside caps on a fully
    # covered inner plane, with a separately retained continuous site slab.
    if m.k not in (A,C):return [],[]
    xmax,ymax=(44.,28.)if m.k==A else (32.,20.)
    bottom=np.flatnonzero((t[:,:,2].max(1)<-.049)&(n[:,2]<-.99999))
    assert len(bottom)==2 and np.allclose(abs(t[bottom,:,:2]),[xmax,ymax],atol=.00003)
    sel=(abs(t[:,:,2]).max(1)<.000014)&(n[:,2]<-.99999)
    assert (abs(t[sel,:,:2])<[xmax,ymax]).all()
    return np.flatnonzero(sel).tolist(),dict(site=[xmax,ymax],count=int(sel.sum()),area_m2=round(float(np.abs(np.linalg.det(t[sel,1:,:2]-t[sel,:1,:2])).sum()*.5),6))
def apply(d,out,k,l):
    m=raw(d,k,l)
    if l!=2 and k!=E:
        w=raw(d,k,l,'_Win')
        p,changes=measures(m,w)
        if k==B:
            # The south belt projects to exactly the plane of two lower panes.
            # Set it back eleven millimetres over the same width and height.
            vertices=np.unique(m.t[m.groups[18]])
            assert len(vertices)==8 and np.allclose(bounds(m.p[vertices]),[[-6.91,-14.86,5.2],[6.91,16.76,5.50]],atol=.00002)
            front=vertices[np.abs(m.p[vertices,1]+14.86)<.00002]
            assert len(front)==4 and (p[front]==m.p[front]).all()
            p[front,1]+=.011
            clearance=dict(front=front.tolist(),travel_mm=11)
        changed=(p!=m.p).any(1)
        assert np.min(np.sum(normal(p[m.t])*normal(m.tri),axis=-1))>1.-1.e-9
        m.raw[changed]=p[changed]@m.inv
        m.p=m.raw@m.R;m.tri=m.p[m.t]
    else:changes={}
    a,cut=seats(m,l)if l<2 else ([],[])
    rm,T,Q,N,keys,details,skipped=capture(m,np.flatnonzero(m.tri[:,:,2].max(1)>28.80) if k==E else a)if (l<2 or k==D) else ([],[],[],np.empty((0,3,3)),[],[],[])
    if len(T):assert sign_ok(np.asarray(Q))
    if not changes and not len(a)and not rm:return
    rec=m.write(out/'edits',np.r_[np.asarray(a,int),np.asarray(rm,int)],T,Q,N,keys,1.e-7)
    if l<2 and k==B:rec.update(belt=clearance)
    rec.update(covered=cut,bars=changes,trim=details,retained=skipped,omitted=a)
    print(k,l,rec['before'],rec['after'],len(changes),len(a),len(rm),len(T),round(sum(r['m2']for r in details),5),flush=True)
    assert not rec["after_topology"]["wrong_pair"]
    savej(out/'records'/k/(str(l)+'-body.json'),rec)
def alltiers(d,out,k):
    for l in [0,1,2]:apply(d,out,k,l)
if __name__=='__main__':
 for k in sys.argv[3:]:alltiers(P(sys.argv[1]),P(sys.argv[2]),k)
